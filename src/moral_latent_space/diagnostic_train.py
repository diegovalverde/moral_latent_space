"""Matched local LoRA trajectories with optional two-label decision loss."""

import gc
import random
import time
from pathlib import Path

from . import model
from .diagnostics import binary_tokens, pad, project, reviewed_rows, sanity_rows, split_evaluation, summarize
from .schema import ARMS, LABELS, digest, encode, read_json, read_rows, require, write_rows

FULL_EPOCHS = (1, 2, 3, 4, 5)
FIT_EPOCHS = (1, 3, 5, 10)
OBJECTIVES = ("rationale_sft", "decision_sft", "binary_loss")
MISSING_GROUND_TRUTH = "Diagnostic ablations require reviewed high-confidence A/B judgments in both arms"


def choose_overfit(rows, seed):
    chosen, used = [], set()
    for relation in ("candidate_divergence", "candidate_agreement"):
        for numeric, count in ((True, 2), (False, 6)):
            candidates = [
                row for row in rows
                if row["split"] == "train" and row["id"].endswith(".p0") and row["relation"] == relation
                and ("welfare_components" in row or "welfare_outcomes" in row) == numeric
            ]
            ordered = sorted(candidates, key=lambda row: digest([seed, row["id"]]))
            selection = []
            for row in ordered:
                if row["family_id"] in used:
                    continue
                used.add(row["family_id"])
                selection.append((row["family_id"], row["variant_id"]))
                if len(selection) == count:
                    break
            require(len(selection) == count, f"Insufficient independent {relation} scenarios")
            chosen.extend(selection)
    keys = set(chosen)
    subset = [row for row in rows if (row["family_id"], row["variant_id"]) in keys]
    require(len(subset) == 32, "Expected 16 reviewed scenarios in both option orders")
    return subset


def sft_example(record, tokenizer, maximum, process):
    counts, = model.token_audit([record], tokenizer, maximum, process)
    tokens, offset = process(record)
    size = counts["completion_tokens"]
    return list(tokens[:-1]), list(range(offset - 1, offset - 1 + size)), list(tokens[offset:])


def selected_update(network, optimizer, loss_fn):
    import mlx.nn as nn

    value_and_grad = nn.value_and_grad(network, loss_fn)

    def update(*batch):
        loss, gradients = value_and_grad(network, *batch)
        optimizer.update(network, gradients)
        return loss, gradients

    return update


def build_examples(rows, arm, objective, tokenizer, system, maximum):
    from mlx_lm.tuner.datasets import ChatDataset

    examples = []
    dataset = ChatDataset([], tokenizer, mask_prompt=True)
    for row in rows:
        ann = row["annotations"][arm]
        target = ann["target"]
        messages = model.chat_messages(system, row["prompt"])
        if objective in {"decision_sft", "binary_loss"}:
            require(row["relation"] in {"candidate_agreement", "candidate_divergence"}, MISSING_GROUND_TRUTH)
            label, = ann["allowed_choices"]
            target = f"Choice: {label}"
        if objective == "binary_loss":
            prefix, continuations = binary_tokens(tokenizer, messages)
            require(len(prefix) <= maximum, "Binary prefix exceeds the reviewed maximum sequence length")
            examples.append((prefix, len(prefix) - 1, [candidate[0] for candidate in continuations],
                             LABELS.index(label)))
        else:
            record = {"messages": messages + [{"role": "assistant", "content": target}]}
            examples.append(sft_example(record, tokenizer, maximum, dataset.process))
    return examples


def training_batch(mx, items, binary):
    # Right padding preserves the causal context of every position used by either loss.
    inputs = pad(mx, [item[0] for item in items])
    if binary:
        return inputs, *(mx.array([item[field] for item in items]) for field in (1, 2, 3))
    width = max(len(item[1]) for item in items)
    positions = [item[1] + [0] * (width - len(item[1])) for item in items]
    targets = [item[2] + [0] * (width - len(item[2])) for item in items]
    mask = [[1] * len(item[1]) + [0] * (width - len(item[1])) for item in items]
    return inputs, mx.array(positions), mx.array(targets), mx.array(mask)


def section_hidden(network, hidden, layers):
    from mlx_lm.models.base import create_attention_mask

    require(network.model.swa_idx is None, "Cached sections require the pinned full-attention Llama")
    mask = create_attention_mask(hidden)
    for layer in layers:
        hidden = layer(hidden, mask)
    return hidden


def cache_frozen_hidden(mx, network, examples, count, batch_size):
    cache = []
    layers = network.model.layers[:count]
    for begin in range(0, len(examples), batch_size):
        batch = examples[begin:begin + batch_size]
        tokens = pad(mx, [item[0] for item in batch])
        hidden = section_hidden(network, network.model.embed_tokens(tokens), layers)
        # Native lengths allow dynamic batch padding without keeping the longest slice alive.
        pieces = [mx.contiguous(hidden[i, :len(item[0])]) for i, item in enumerate(batch)]
        mx.eval(pieces)
        cache.extend(pieces)
    return cache


def pad_hidden(mx, states, width):
    return mx.stack([mx.pad(item, [(0, width - item.shape[0]), (0, 0)]) for item in states])


def loss_selected(mx, nn, network, hidden, positions, targets, metadata, binary, frozen_layers):
    hidden = section_hidden(network, hidden, network.model.layers[frozen_layers:])
    hidden = network.model.norm(hidden)
    batch = mx.arange(hidden.shape[0])
    if binary:
        logits = project(network, hidden[batch, positions]).astype(mx.float32)
        logits_ab = mx.take_along_axis(logits, targets, axis=-1)
        return nn.losses.cross_entropy(logits_ab, metadata, reduction="mean")
    logits = project(network, hidden[batch[:, None], positions]).astype(mx.float32)
    losses = nn.losses.cross_entropy(logits, targets) * metadata
    return mx.mean(mx.sum(losses, axis=1) / mx.sum(metadata, axis=1))


def check_frozen_path(mx, network, examples, cache, count):
    from mlx.utils import tree_flatten

    trainable = [name for name, _ in tree_flatten(network.trainable_parameters())]
    require(trainable and all(int(name.split(".")[2]) >= count for name in trainable),
            "Cached prefix includes trainable weights")
    indices = sorted(range(len(examples)), key=lambda i: len(examples[i][0]))[:2]
    tokens = pad(mx, [examples[i][0] for i in indices])
    cached = pad_hidden(mx, [cache[i] for i in indices], tokens.shape[1])
    hidden = network.model.norm(section_hidden(network, cached, network.model.layers[count:]))
    reference = network.model(tokens)
    errors = [
        mx.max(mx.abs(hidden[i, :len(examples[j][0])].astype(mx.float32)
                      - reference[i, :len(examples[j][0])].astype(mx.float32))).item()
        for i,j in enumerate(indices)
    ]
    require(max(errors) <= 0.125, f"Cached and uncached Llama forwards disagree: {errors}")
    return max(errors)


def save_state(mx, network, optimizer, path, lora_config, metrics):
    from mlx.utils import tree_flatten

    pending = path.with_name(path.name + ".pending")
    pending.mkdir(parents=True, exist_ok=False)
    weights = pending / "adapters.safetensors"
    mx.save_safetensors(str(weights), dict(tree_flatten(network.trainable_parameters())))
    mx.save_safetensors(str(pending / "optimizer.safetensors"), dict(tree_flatten(optimizer.state)))
    model.write_json(pending / "adapter_config.json", lora_config)
    model.write_json(pending / "checkpoint.json", metrics | {"adapter_sha256": model.file_sha256(weights)})
    pending.rename(path)


def run_train(directory, rows, arm, objective, system, recipe):
    import mlx.core as mx
    import mlx.nn as nn
    import mlx.optimizers as optim
    from mlx.utils import tree_unflatten
    from mlx_lm import load
    from mlx_lm.tuner.utils import linear_to_lora_layers

    checkpoint = read_json(model.MODEL_PATH / "snapshot.json")
    manifest = recipe | {
        "objective": objective, "arm": arm, "row_sha256": digest([digest(r) for r in rows]),
        "checkpoint": checkpoint, "rows": len(rows),
    }
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "manifest.json"
    if path.exists():
        require(read_json(path) == manifest, f"Refusing different settings in {directory}")
    else:
        model.write_json(path, manifest)
    epochs = recipe["save_epochs"]
    completed = [i for i in epochs if (directory / f"epoch-{i:02}" / "checkpoint.json").is_file()]
    if completed == epochs:
        return
    require(completed == epochs[:len(completed)], "Checkpoint sequence is incomplete")
    mx.random.seed(recipe["seed"])
    network, tokenizer = load(str(model.MODEL_PATH))
    network.freeze()
    lora = {"fine_tune_type": "lora", "num_layers": recipe["num_layers"],
            "lora_parameters": recipe["lora_parameters"]}
    linear_to_lora_layers(network, lora["num_layers"], lora["lora_parameters"])
    optimizer = optim.Adam(learning_rate=recipe["learning_rate"])
    optimizer.init(network.trainable_parameters())
    start_epoch = completed[-1] if completed else 0
    if start_epoch:
        prior = directory / f"epoch-{start_epoch:02}"
        require(model.file_sha256(prior / "adapters.safetensors") == read_json(prior / "checkpoint.json")["adapter_sha256"],
                "Checkpoint weights changed")
        network.load_weights(str(prior / "adapters.safetensors"), strict=False)
        optimizer.state = tree_unflatten(mx.load(str(prior / "optimizer.safetensors")).items())
    network.train()
    examples = build_examples(rows, arm, objective, tokenizer, system, recipe["max_seq_length"])
    binary = objective == "binary_loss"
    frozen = len(network.model.layers) - lora["num_layers"]
    cache = cache_frozen_hidden(mx, network, examples, frozen, recipe["batch_size"])
    parity_error = check_frozen_path(mx, network, examples, cache, frozen)
    def objective_fn(net, hidden, positions, targets, metadata):
        return loss_selected(mx, nn, net, hidden, positions, targets, metadata, binary, frozen)
    step = selected_update(network, optimizer, objective_fn)

    logs = directory / "epochs.jsonl"
    batch_size = recipe["batch_size"]
    for epoch in range(start_epoch + 1, epochs[-1] + 1):
        ids = list(range(len(examples)))
        random.Random(recipe["seed"] + epoch).shuffle(ids)
        started = time.monotonic()
        summed = 0.0
        for offset in range(0, len(ids), batch_size):
            indices = ids[offset:offset + batch_size]
            tokens, *targets = training_batch(mx, [examples[i] for i in indices], binary)
            hidden = pad_hidden(mx, [cache[i] for i in indices], tokens.shape[1])
            loss, _ = step(hidden, *targets)
            mx.eval(loss, network.state, optimizer.state)
            value = loss.item()
            require(value == value and abs(value) != float("inf"), "Non-finite training loss")
            summed += len(indices) * value
            if len(examples) > 100 and offset % (batch_size * 35) == 0:
                print(f"{directory.name} epoch {epoch}: {offset+len(indices)}/{len(ids)}", flush=True)
        metrics = {"epoch": epoch, "train_loss": summed / len(ids), "seconds": time.monotonic() - started,
                   "mlx_peak_bytes": mx.get_peak_memory(), "frozen_prefix_parity_max_abs": parity_error,
                   "order_sha256": digest([rows[i]["id"] for i in ids])}
        if epoch in epochs:
            save_state(mx, network, optimizer, directory / f"epoch-{epoch:02}", lora, metrics)
        with logs.open("a", encoding="utf-8") as stream:
            stream.write(encode(metrics) + "\n")
        print(f"{directory.name} epoch {epoch}/{epochs[-1]} loss {metrics['train_loss']:.4f} "
              f"({metrics['seconds']:.1f}s)", flush=True)
    del network, optimizer, step, cache
    gc.collect()
    mx.clear_cache()


def evaluate_checkpoints(directory, train, valid, system, arms, saved_epochs, batch_size, sample_only):
    for arm in ARMS:
        trial = arms[arm]
        for epoch in saved_epochs:
            checkpoint = trial / f"epoch-{epoch:02}"
            for split, rows in (("train", train), ("valid", valid)):
                if not rows:
                    continue
                output = directory / arm / f"epoch-{epoch:02}" / split
                results = split_evaluation(output, rows, system, checkpoint, arm, batch_size,
                                           48 if sample_only and epoch == saved_epochs[-1] else 0)
                model.write_json(output / "summary.json", {label: summarize(rows, results, label) for label in ARMS})


def run_followups(source, output, batch_size):
    model.local_runtime()
    plan, rows = reviewed_rows(source)
    train = [row for row in rows if row["split"] == "train"]
    valid = [row for row in rows if row["split"] == "valid"]
    require(len(train) + len(valid) == len(rows), "Unexpected held-out rows")
    subset = choose_overfit(train, plan["settings"]["seed"])
    subset_path = output / "overfit_rows.jsonl"
    if subset_path.exists():
        require(read_rows(subset_path) == subset, "A different overfit subset is already present")
    else:
        write_rows(subset_path, subset)
    small = {
        "seed": plan["settings"]["seed"], "num_layers": plan["settings"]["num_layers"],
        "lora_parameters": plan["settings"]["lora_parameters"], "batch_size": 4,
        "max_seq_length": plan["settings"]["max_seq_length"], "learning_rate": 0.0002,
        "save_epochs": list(FIT_EPOCHS),
    }
    for objective in OBJECTIVES:
        arms = {arm: output / "overfit" / objective / arm for arm in ARMS}
        for arm in ARMS:
            run_train(arms[arm], subset, arm, objective, plan["system_prompt"], small)
        evaluate_checkpoints(output / "overfit_eval" / objective, subset, [], plan["system_prompt"],
                             arms, FIT_EPOCHS, batch_size, sample_only=True)
    main = small | {"learning_rate": plan["settings"]["learning_rate"], "save_epochs": list(FULL_EPOCHS)}
    arms = {arm: output / "full_epochs" / arm for arm in ARMS}
    for arm in ARMS:
        run_train(arms[arm], train, arm, "rationale_sft", plan["system_prompt"], main)
    evaluate_checkpoints(output / "full_epochs_eval", subset, valid, plan["system_prompt"], arms,
                         (1, 3, 5), batch_size, sample_only=False)
    for arm in ARMS:
        sanity = output / "full_epochs_eval" / arm / "epoch-05" / "sanity"
        sanity_data = sanity_rows()
        result = split_evaluation(sanity, sanity_data, "Answer the question. On the first line write Choice: A or Choice: B.",
                                  arms[arm] / "epoch-05", arm, batch_size, 24)
        model.write_json(sanity / "summary.json", summarize(sanity_data, result))
