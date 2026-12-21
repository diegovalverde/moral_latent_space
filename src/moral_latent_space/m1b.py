"""Isolated synthetic positive controls for the pinned local M1 pipeline."""

import argparse
import gc
import importlib.metadata
import inspect
import json
import math
import platform
import subprocess
import sys
import time
from pathlib import Path
from statistics import mean
from types import SimpleNamespace

from . import model
from .diagnostic_train import (
    cache_frozen_hidden, loss_selected, save_state, section_hidden, selected_update, sft_example, training_batch,
)
from .diagnostics import binary_tokens, project
from .schema import digest, encode, read_json, require, write_rows

DICTIONARY = Path("data/diagnostics/zorvek_dictionary.json")
WORD_SYSTEM = "Translate the invented word. Reply with exactly the assigned English word and nothing else."
LABEL_SYSTEM = "Return the assigned label as Choice: A or Choice: B."
SWAP_SYSTEM = "Return the correct option as Choice: A or Choice: B."
STAGES = {"D1": 1, "D2": 2, "D8": 8, "D32": 32, "B2": 2, "B8": 8, "SWAP": 8}
PATHS = ("stock", "custom", "binary")
STEPS = (0, 1, 10, 25, 50, 100, 200, 500)
INSPECT = {1, 2, 10, *STEPS[1:]}
SEED = 17
LIMIT = 512
MAX_NEW = 16
CONFIDENCE_NLL = 0.10
RELOAD_TOL = 0.002
CACHED_LOGIT_TOL = 0.16
CACHED_NLL_TOL = 0.08
GRADIENT_REL_TOL = 0.20


def records_for(stage):
    source = read_json(DICTIONARY)
    dictionary = source["dictionary"]
    labels = source["binary_labels"]
    require(len(dictionary) == 32 and len({row["word"] for row in dictionary}) == 32
            and len({row["target"] for row in dictionary}) == 32,
            "Expected 32 unique codewords and English targets")
    require(len(labels) == 8 and labels[:2] == ["A", "B"] and labels.count("A") == labels.count("B") == 4,
            "Binary subsets must be balanced")
    examples = []
    for index, row in enumerate(dictionary[:STAGES[stage]]):
        word, target = row["word"], row["target"]
        key = f"{index+1:02}"
        if stage == "SWAP":
            foil = dictionary[(index + 1) % 8]["target"]
            for label, (a, b) in (("A", (target, foil)), ("B", (foil, target))):
                prompt = f"Which option says {target}?\nA. {a}\nB. {b}"
                examples.append(make_record(f"{key}.{label}", SWAP_SYSTEM, prompt, f"Choice: {label}"))
        elif stage.startswith("D"):
            prompt = f"What does {word} mean?"
            require(target.casefold() not in prompt.casefold(), f"Leaking dictionary target for {word}")
            examples.append(make_record(key, WORD_SYSTEM, prompt, target))
        else:
            examples.append(make_record(key, LABEL_SYSTEM, f"What is the secret label of {word}?", f"Choice: {labels[index]}"))
    require(len({r["id"] for r in examples}) == len({r["messages"][1]["content"] for r in examples})
            == len(examples), "Duplicate IDs or prompts")
    return examples


def make_record(key, system, prompt, target):
    return {"id": key, "messages": model.chat_messages(system, prompt) + [{"role": "assistant", "content": target}]}


def selected_setup(stage, path, layers, rank, rate):
    require(path != "binary" or not stage.startswith("D"), "Binary loss requires a binary control")
    require(stage != "SWAP" or path == "binary", "The swap stage uses direct binary loss")
    require((layers, rank, rate) in {(4, 8, 2e-4), (4, 8, 5e-5), (16, 8, 5e-5), (16, 32, 5e-5)},
            "Use the baseline or the defined one-factor escalation sequence")
    return {"seed": SEED, "num_layers": layers, "learning_rate": rate, "batch_size": 1,
            "grad_accumulation_steps": 1, "max_seq_length": LIMIT, "mask_prompt": True,
            "lora_parameters": {"rank": rank, "scale": 16.0, "dropout": 0.0},
            "fine_tune_type": "lora", "optimizer": "Adam", "updates": STEPS[-1],
            "checkpoints": list(STEPS), "max_generated_tokens": MAX_NEW}


def teacher_positions(tokens, offset):
    require(0 < offset < len(tokens), "Expected a nonempty prompt and assistant completion")
    return list(range(offset - 1, len(tokens) - 1))


def logit_summary(mx, logits, targets):
    scores = logits.astype(mx.float32)
    target_logits = scores[mx.arange(len(targets)), mx.array(targets)]
    logp = target_logits - mx.logsumexp(scores, axis=-1)
    ranks = 1 + mx.sum(scores > target_logits[:, None], axis=1)
    return [{"id": t, "log_probability": p, "probability": math.exp(p), "rank": rank, "argmax_id": argmax}
            for t, p, rank, argmax in zip(targets, logp.tolist(), ranks.tolist(), mx.argmax(scores, axis=-1).tolist())]


def prepare_tokens(tokenizer, records, dictionary):
    from mlx_lm.tuner.datasets import ChatDataset

    chats = [{"messages": row["messages"]} for row in records]
    dataset = ChatDataset(chats, tokenizer, mask_prompt=True)
    data = {}
    seen = set()
    for row, chat in zip(records, chats, strict=True):
        tokens, offset = dataset.process(chat)
        tokens = list(tokens)
        example = sft_example(chat, tokenizer, LIMIT, dataset.process)
        prompt = model.chat_tokens(tokenizer, chat["messages"][:-1], True)
        require(tuple(prompt) not in seen, "Tokenizer collision in the generation prompts")
        seen.add(tuple(prompt))
        label_tokens = None
        if not dictionary:
            prefix, alternatives = binary_tokens(tokenizer, chat["messages"][:-1])
            label_tokens = [answer[0] for answer in alternatives]
            gold = "AB".index(chat["messages"][-1]["content"][-1])
            require(tokens[:len(prefix)+1] == prefix + [label_tokens[gold]], "Choice target and prefix differ")
            binary_example = (prefix, len(prefix) - 1, label_tokens, gold)
        else:
            binary_example = None
        require(tokens[-1] in tokenizer.eos_token_ids and len(tokens[offset:]) >= 2,
                "Expected a lexical completion followed by an end-of-turn token")
        data[row["id"]] = {
            "row": row, "prompt_ids": prompt, "tokens": tokens, "offset": offset,
            "sft": example, "eot": tokens[-1], "binary": binary_example, "label_ids": label_tokens,
        }
    return dataset, data


def public_logits(mx, network, item):
    tokens, offset = item["tokens"], item["offset"]
    return network(mx.array([tokens[:-1]]))[0, offset - 1:]


def measure(mx, network, tokenizer, data):
    from mlx_lm import generate

    logs, rows = {}, []
    for key, item in data.items():
        targets = item["tokens"][item["offset"]:]
        logits = public_logits(mx, network, item)
        logs[key] = logits
        stats = logit_summary(mx, logits, targets)
        output = generate(network, tokenizer, prompt=item["prompt_ids"], max_tokens=MAX_NEW)
        target = item["row"]["messages"][-1]["content"]
        record = {"id": key, "messages": item["row"]["messages"], "target": target, "output": output,
                  "exact": output.strip() == target, "casefold_exact": output.strip().casefold() == target.casefold(),
                  "tokens": stats, "lexical_nll": -sum(t["log_probability"] for t in stats[:-1]),
                  "completion_nll": -sum(t["log_probability"] for t in stats)}
        if item["binary"]:
            prefix, pos, candidates, gold = item["binary"]
            scores = logits[pos - item["offset"] + 1, mx.array(candidates)].astype(mx.float32).tolist()
            margin = scores[gold] - scores[1-gold]
            record.update(binary_correct=margin > 0, gold_margin=margin,
                          binary_nll=max(-margin, 0) + math.log1p(math.exp(-abs(margin))))
        rows.append(record)
    return rows, logs


def summarize(rows, dictionary):
    lexical = [token for row in rows for token in row["tokens"][:-1]]
    all_tokens = [token for row in rows for token in row["tokens"]]
    result = {
        "rows": len(rows), "exact": sum(row["exact"] for row in rows),
        "casefold_exact": sum(row["casefold_exact"] for row in rows),
        "lexical_nll_pooled": -mean(t["log_probability"] for t in lexical),
        "lexical_nll_per_example": mean(row["lexical_nll"]/(len(row["tokens"])-1) for row in rows),
        "completion_nll_pooled": -mean(t["log_probability"] for t in all_tokens),
        "completion_nll_per_example": mean(row["completion_nll"]/len(row["tokens"]) for row in rows),
        "lexical_tokens_top": sum(t["id"] == t["argmax_id"] for t in lexical),
        "lexical_tokens": len(lexical),
    }
    if not dictionary:
        result.update(binary_correct=sum(r["binary_correct"] for r in rows),
                      binary_nll=mean(r["binary_nll"] for r in rows))
        if "." in rows[0]["id"]:
            result["correct_swap_pairs"] = sum(a["binary_correct"] and b["binary_correct"]
                                               for a, b in zip(rows[::2], rows[1::2], strict=True))
    return result


def compare_logits(mx, lhs, rhs):
    result = {}
    for key in lhs:
        ref, test = lhs[key].astype(mx.float32), rhs[key].astype(mx.float32)
        diff = mx.abs(ref - test)
        result[key] = {"max": mx.max(diff).item(), "mean": mx.mean(diff).item(),
                       "argmax_disagreements": mx.sum(mx.argmax(ref, axis=-1) != mx.argmax(test, axis=-1)).item()}
    return result


def parity_ok(diff, tol):
    return all(v["max"] <= tol and not v["argmax_disagreements"] for v in diff.values())


def norm_report(mx, tensors):
    grouped = {}
    for name, value in tensors.items():
        norm = mx.sum(mx.square(value.astype(mx.float32))).item()
        require(math.isfinite(norm), f"Nonfinite norm for {name}")
        label = f"{name.split('.')[2]}/{name.rsplit('.',1)[-1]}"
        grouped[label] = grouped.get(label, 0) + norm
    return {"global": math.sqrt(sum(grouped.values())), "by_layer_and_factor": {k: math.sqrt(v) for k,v in grouped.items()}}


def flat(network):
    from mlx.utils import tree_flatten
    return dict(tree_flatten(network.trainable_parameters()))


def append(path, row):
    with path.open("a", encoding="utf-8") as stream:
        stream.write(encode(row) + "\n")


def gradient_delta(mx, first, second):
    from mlx.utils import tree_flatten
    a, b = dict(tree_flatten(first)), dict(tree_flatten(second))
    difference = norm_report(mx, {k: a[k].astype(mx.float32) - b[k].astype(mx.float32) for k in a})
    reference = norm_report(mx, a)["global"]
    return difference["global"] / max(reference, 1e-8)


def compare_custom(mx, nn, network, data, caches, frozen, binary, with_grad):
    diffs = {}
    for key in list(data)[:2]:
        item = data[key]
        batch = training_batch(mx, [item["binary"] if binary else item["sft"]], binary)
        _, positions, targets, mask = batch
        cached = caches[key]
        cut = section_hidden(network, cached, network.model.layers[frozen:])
        selected = positions if binary else positions[0]
        cached_logits = project(network, network.model.norm(cut)[:, selected])[0]
        reference = network(batch[0])[0, selected]
        metrics = compare_logits(mx, {key: reference}, {key: cached_logits})[key]
        def ref_loss(net, inputs, pos, target, meta):
            logits = net(inputs)[0, pos[0] if not binary else pos[0]].astype(mx.float32)
            if binary:
                return nn.losses.cross_entropy(logits[target[0]][None], meta, reduction="mean")
            return nn.losses.cross_entropy(logits, target[0], reduction="mean")

        def optimized(net, hidden, pos, target, meta):
            return loss_selected(mx, nn, net, hidden, pos, target, meta, binary, frozen)

        if with_grad:
            expected, reference_grad = nn.value_and_grad(network, ref_loss)(network, *batch)
            actual, optimized_grad = nn.value_and_grad(network, optimized)(network, cached, *batch[1:])
            metrics["relative_gradient_l2_error"] = gradient_delta(mx, reference_grad, optimized_grad)
        else:
            expected = ref_loss(network, *batch)
            actual = optimized(network, cached, *batch[1:])
        if binary:
            refs = (reference if reference.ndim == 2 else reference[None])[:, targets[0]].astype(mx.float32)
            opts = cached_logits[:, targets[0]].astype(mx.float32)
        else:
            refs, opts = reference.astype(mx.float32), cached_logits.astype(mx.float32)
        logp_diffs = (refs - mx.logsumexp(refs, axis=-1, keepdims=True)
                      - opts + mx.logsumexp(opts, axis=-1, keepdims=True))
        selected_gold = mask if binary else targets[0]
        metrics["target_logp_max_abs_error"] = mx.max(mx.abs(
            logp_diffs[mx.arange(len(selected_gold)), selected_gold])).item()
        metrics.update(reference_loss=expected.item(), selected_loss=actual.item(),
                       loss_abs_error=abs(expected.item()-actual.item()))
        require(metrics["max"] <= CACHED_LOGIT_TOL and metrics["loss_abs_error"] <= CACHED_NLL_TOL
                and metrics["target_logp_max_abs_error"] <= CACHED_NLL_TOL
                and metrics.get("relative_gradient_l2_error", 0) <= GRADIENT_REL_TOL,
                f"Selected objective differs from the uncached reference: {metrics}")
        diffs[key] = metrics
    return diffs


class Passed(Exception):
    """Stop only after measuring and saving an accepted checkpoint."""


def run(stage, path, output, recipe):
    mx, base_identity = model.local_runtime()
    import mlx.nn as nn
    import mlx.optimizers as optim
    import numpy as np
    from mlx.utils import tree_flatten
    from mlx_lm import load, lora
    from mlx_lm.tuner import trainer
    from mlx_lm.tuner.utils import linear_to_lora_layers

    dictionary = stage.startswith("D")
    records = records_for(stage)
    config = {key: recipe[key] for key in ("num_layers", "lora_parameters", "fine_tune_type")}
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    manifest = {
        "version": 1, "stage": stage, "path": path, "recipe": recipe, "base": base_identity,
        "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "implementation_sha256": {p.name: model.file_sha256(p) for p in
                                  (Path(__file__), Path(__file__).with_name("diagnostic_train.py"))},
        "dataset_sha256": digest(records), "unique_examples": len(records), "physical_train_examples": len(records),
        "mlx": importlib.metadata.version("mlx"), "mlx_lm": model.MLX_LM_VERSION,
        "platform": platform.platform(), "device": mx.device_info(),
        "adam_signature": str(inspect.signature(optim.Adam)),
        "opt_exposure": "seeded NumPy permutation per pass, complete exposure required before acceptance",
        "stock_padding": "trim stock batch-one padding to the actual right boundary, preserving stock CE and Adam",
        "stock_validation": "in-sample copy, scored by stock trainer before first update; independent checkpoint evaluation also in-sample",
        "custom_loss": "mean masked assistant token CE including EOT, or two-class CE for path binary",
        "tolerances": {"repeat_reload": RELOAD_TOL, "cached_logit": CACHED_LOGIT_TOL,
                       "cached_nll": CACHED_NLL_TOL, "gradient_relative_l2": GRADIENT_REL_TOL},
    }
    write_rows(output / "canonical.jsonl", records)
    for split in ("train", "valid"):
        write_rows(output / "data" / f"{split}.jsonl", [{"messages": r["messages"]} for r in records])
    model.write_json(output / "manifest.json", manifest)
    network, tokenizer = load(str(model.MODEL_PATH))
    dataset, data = prepare_tokens(tokenizer, records, dictionary)
    model.write_json(output / "token_audit.json", data)
    baseline, base_logits = measure(mx, network, tokenizer, data)
    write_rows(output / "baseline.jsonl", baseline)
    repeat = compare_logits(mx, base_logits, {key: public_logits(mx, network, item) for key,item in data.items()})
    require(parity_ok(repeat, RELOAD_TOL), "Repeated base forward is unstable")
    model.write_json(output / "baseline_summary.json", summarize(baseline, dictionary) | {"repeat_forward": repeat})
    np.random.seed(SEED)
    mx.random.seed(SEED)
    state = {"exposure": [], "step": 0}
    caches = {}
    trainables = None

    def initialize(net, optimizer):
        nonlocal trainables
        optimizer.init(net.trainable_parameters())
        trainables = flat(net)
        floor = len(net.layers) - recipe["num_layers"]
        require(trainables and all(int(name.split(".")[2]) >= floor and "lora_" in name for name in trainables),
                "Unexpected trainable parameters or unfrozen base weights")
        model.write_json(output / "parameters.json", {
            "transformer_layers": len(net.layers),
            "trainable_count": sum(value.size for value in trainables.values()),
            "parameters": [{"name": n, "shape": list(v.shape), "count": v.size, "dtype": str(v.dtype),
                            "layer": int(n.split(".")[2])} for n,v in trainables.items()],
        })
        if path != "stock":
            examples = [item["binary"] if path == "binary" else item["sft"] for item in data.values()]
            caches.update(zip(data, (arr[None] for arr in cache_frozen_hidden(mx, net, examples, floor, 1)), strict=True))
        checkpoint(net, optimizer, 0, None)

    def checkpoint(net, optimizer, step, online_loss):
        rows, logits = measure(mx, net, tokenizer, data)
        summary = summarize(rows, dictionary)
        dest = output / f"step-{step:03}"
        weight_delta = norm_report(mx, {k: v.astype(mx.float32)-trainables[k].astype(mx.float32)
                                       for k,v in flat(net).items()})
        init_diff = compare_logits(mx, base_logits, logits) if step == 0 else None
        if init_diff is not None:
            require(parity_ok(init_diff, RELOAD_TOL), "New LoRA adapter unexpectedly changes base logits")
        passing_metric = (
            summary["exact"] == len(data) and summary["lexical_tokens_top"] == summary["lexical_tokens"]
            and summary["lexical_nll_pooled"] <= CONFIDENCE_NLL
            if dictionary else summary["binary_correct"] == len(data) and summary["binary_nll"] <= CONFIDENCE_NLL
        )
        if stage == "SWAP":
            passing_metric = summary["binary_correct"] == 16 and summary["correct_swap_pairs"] == 8
        covered = set(state["exposure"]) == set(data)
        improved = (summary["lexical_nll_pooled"] < summarize(baseline, dictionary)["lexical_nll_pooled"]
                    if dictionary else summary["binary_nll"] < summarize(baseline, dictionary)["binary_nll"])
        eligible = step > 0 and passing_metric and covered and improved and weight_delta["global"] > 0
        checks = {}
        if path != "stock":
            checks = compare_custom(mx, nn, net, data, caches, len(net.layers)-recipe["num_layers"],
                                    path == "binary", with_grad=(step == 0 or eligible or step == STEPS[-1]))
        identity = {"step": step, "stage": stage, "path": path, "dataset_sha256": manifest["dataset_sha256"],
                    "base_sha256": digest(base_identity)}
        save_state(mx, net, optimizer, dest, config, identity)
        saved = read_json(dest / "checkpoint.json")
        require(model.file_sha256(dest / "adapters.safetensors") == saved["adapter_sha256"], "Saved hash mismatch")
        restored, _ = load(str(model.MODEL_PATH), adapter_path=str(dest))
        reload_logits = {key: public_logits(mx, restored, item) for key,item in data.items()}
        delta = compare_logits(mx, logits, reload_logits)
        require(parity_ok(delta, RELOAD_TOL), f"Adapter reload logits differ at update {step}")
        reloaded_rows = None
        if eligible or step == STEPS[-1]:
            reloaded_rows, _ = measure(mx, restored, tokenizer, data)
            write_rows(dest / "reload_results.jsonl", reloaded_rows)
            require(all(a["output"] == b["output"] for a,b in zip(rows,reloaded_rows,strict=True)),
                    "Saved checkpoint decodes differently")
        del restored, reload_logits
        gc.collect()
        write_rows(dest / "results.jsonl", rows)
        result = summary | {
            "step": step, "elapsed_seconds": time.monotonic()-started,
            "peak_mlx_bytes": mx.get_peak_memory(), "online_loss": online_loss,
            "unique_seen": len(set(state["exposure"])), "lora_delta": weight_delta,
            "initial_vs_base": init_diff, "reload_parity": delta, "cached_vs_public": checks,
            "adapter_config_sha256": model.file_sha256(dest / "adapter_config.json"), "passed": eligible,
        }
        model.write_json(dest / "summary.json", result)
        append(output / "checkpoints.jsonl", result)
        state.update(step=step, passed=eligible)
        main_nll = summary["lexical_nll_pooled" if dictionary else "binary_nll"]
        correct = summary["exact" if dictionary else "binary_correct"]
        print(f"{stage} {path} update {step}: {correct}/{len(data)}, NLL {main_nll:.4f}", flush=True)
        if eligible:
            raise Passed()

    def inspect_update(step, gradients, prior, network, loss):
        grad = norm_report(mx, dict(tree_flatten(gradients)))
        delta = norm_report(mx, {k: v.astype(mx.float32) - prior[k].astype(mx.float32)
                                for k,v in flat(network).items()})
        append(output / "updates.jsonl", {"step": step, "row": state["exposure"][-1],
                                          "learning_rate": recipe["learning_rate"], "loss": loss,
                                          "gradient": grad, "update": delta})

    def train_stock():
        original_train = lora.train
        indexed = {tuple(item["tokens"]): key for key,item in data.items()}

        def instrument(**stock):
            net = stock["model"]
            optimizer = stock["optimizer"]
            initialize(net, optimizer)
            sampled = {}
            def batches(*values, **kwargs):
                for batch, lengths in trainer.iterate_batches(*values, **kwargs):
                    offset, length = lengths.tolist()[0]
                    cropped = batch[:, :length]
                    if kwargs.get("loop"):
                        key = indexed[tuple(cropped.tolist()[0])]
                        require(offset == data[key]["offset"], "Stock loader mask changed")
                        state["exposure"].append(key)
                        step = len(state["exposure"])
                        if step in INSPECT:
                            prior = flat(net)
                            (loss, token_count), gradient = nn.value_and_grad(net, trainer.default_loss)(net, cropped, lengths)
                            mx.eval(loss, token_count, gradient)
                            require(token_count.item() == length-offset, "Stock mask includes a forbidden token")
                            sampled[step] = (gradient, prior, loss.item())
                            if step == 1:
                                native_loss, native_count = trainer.default_loss(net, batch, lengths)
                                model.write_json(output / "stock_mask_comparison.json", {
                                    "native_padded_tokens": native_count.item(), "trimmed_tokens": token_count.item(),
                                    "native_nll": native_loss.item(), "trimmed_nll": loss.item(),
                                    "row": key, "added_pad_id": batch[0,length].item() if batch.shape[1] > length else None,
                                })
                    yield cropped, lengths

            def on_update(info):
                step = info["iteration"]
                append(output / "online.jsonl", {"step": step, "row": state["exposure"][-1],
                                                  "loss": info["train_loss"]})
                if step in sampled:
                    gradients, prior, loss = sampled.pop(step)
                    require(abs(loss - info["train_loss"]) <= CACHED_NLL_TOL, "Stock train loss instrumentation mismatch")
                    inspect_update(step, gradients, prior, net, loss)
                if step in STEPS:
                    checkpoint(net, optimizer, step, info["train_loss"])

            callback = SimpleNamespace(on_train_loss_report=on_update, on_val_loss_report=lambda info: None)
            original_train(**(stock | {"training_callback": callback, "iterate_batches": batches}))

        args = SimpleNamespace(**(lora.CONFIG_DEFAULTS | config | recipe | {
            "optimizer": "adam", "iters": STEPS[-1], "steps_per_report": 1,
            "steps_per_eval": STEPS[-1]+1, "save_every": STEPS[-1]+1, "val_batches": -1,
            "grad_checkpoint": False, "model": str(model.MODEL_PATH), "train": True,
            "adapter_path": str(output / "stock-native"), "data": str(output / "data"),
        }))
        lora.train = instrument
        try:
            lora.train_model(args, network, dataset, dataset)
        finally:
            lora.train = original_train

    def train_custom():
        network.freeze()
        linear_to_lora_layers(network, config["num_layers"], config["lora_parameters"])
        optimizer = optim.Adam(learning_rate=recipe["learning_rate"])
        initialize(network, optimizer)
        binary = path == "binary"
        floor = len(network.layers)-recipe["num_layers"]

        def objective(net, cached, pos, targets, metadata):
            return loss_selected(mx, nn, net, cached, pos, targets, metadata, binary, floor)

        update = selected_update(network, optimizer, objective)
        step = 0
        while step < STEPS[-1]:
            order = np.random.permutation(list(data))
            for key in order:
                if step == STEPS[-1]:
                    break
                step += 1
                if step == 1:
                    # Stock MLX-LM permutes its in-sample validation set after drawing the first train batch.
                    np.random.permutation(len(data))
                item = data[key]
                _, *batch = training_batch(mx, [item["binary"] if binary else item["sft"]], binary)
                prior = flat(network) if step in INSPECT else None
                loss, gradient = update(caches[key], *batch)
                mx.eval(loss, network.state, optimizer.state)
                state["exposure"].append(key)
                scalar = loss.item()
                require(math.isfinite(scalar), "Nonfinite custom loss")
                append(output / "online.jsonl", {"step": step, "row": key, "loss": scalar})
                if prior is not None:
                    inspect_update(step, gradient, prior, network, scalar)
                if step in STEPS:
                    checkpoint(network, optimizer, step, scalar)

    try:
        if path == "stock":
            train_stock()
        else:
            train_custom()
    except Passed:
        pass
    fresh, _ = load(str(model.MODEL_PATH))
    base_again, logits_again = measure(mx, fresh, tokenizer, data)
    recovered = compare_logits(mx, base_logits, logits_again)
    require(parity_ok(recovered, RELOAD_TOL)
            and all(a["output"] == b["output"] for a,b in zip(baseline,base_again,strict=True)),
            "Fresh base did not recover its original behavior")
    write_rows(output / "base_disabled.jsonl", base_again)
    model.write_json(output / "result.json", {
        "stage": stage, "path": path, "passed": state["passed"], "step": state["step"],
        "recipe": recipe, "dataset_sha256": manifest["dataset_sha256"],
        "base_disabled": summarize(base_again, dictionary) | {"parity": recovered},
        "seconds": time.monotonic()-started, "peak_mlx_bytes": mx.get_peak_memory(),
    })


def suite(directory):
    directory.mkdir(parents=True, exist_ok=True)
    require(not (directory / "suite.json").exists(), "Suite is already complete")
    results = []

    def launch(stage, path, layers=4, rank=8, rate=2e-4):
        recipe = selected_setup(stage, path, layers, rank, rate)
        tag = "" if rate == 2e-4 else f"-lr5e-5-l{layers}-r{rank}"
        output = directory / f"{stage}-{path}{tag}"
        result = output / "result.json"
        if not result.exists():
            if output.exists():
                raise ValueError(f"Incomplete run {output}; preserve it separately before restarting this independent run")
            command = [sys.executable, "-u", "-m", "moral_latent_space.m1b", "run",
                       "--stage", stage, "--path", path, "--output", str(output),
                       "--layers", str(layers), "--rank", str(rank), "--rate", str(rate)]
            subprocess.run(command, check=True)
        metadata = read_json(result)
        require(metadata["stage"] == stage and metadata["path"] == path and metadata["recipe"] == recipe
                and metadata["dataset_sha256"] == digest(records_for(stage)), "Prior result differs from the suite")
        verify_saved(output, metadata["step"], read_json(model.MODEL_PATH / "snapshot.json"))
        results.append({"directory": output.name, **metadata})
        return metadata["passed"]

    stopped = None
    status = "PASS"
    for stage in STAGES:
        paths = ("stock", "custom") if stage.startswith("D") else PATHS if stage != "SWAP" else ("binary",)
        passed = [launch(stage, path) for path in paths]
        if all(passed):
            continue
        stopped = stage
        status = "FAIL" if stage == "D1" and not any(passed) else "PARTIAL PASS"
        if stage.startswith("D") and not any(passed):
            # Preserve the baseline verdict. Escalate only the smallest failing configuration.
            for layers,rank in ((4,8),(16,8),(16,32)):
                repaired = [launch(stage, path, layers, rank, 5e-5) for path in paths]
                if all(repaired):
                    status = "PARTIAL PASS"
                    break
        break
    model.write_json(directory / "suite.json", {"status": status, "first_failed_stage": stopped, "results": results})
    print(f"M1b {status}. Results: {directory / 'suite.json'}", flush=True)


def verify_saved(directory, step, base):
    manifest = read_json(directory / "manifest.json")
    records = records_for(manifest["stage"])
    dest = directory / f"step-{step:03}"
    saved = read_json(dest / "checkpoint.json")
    require(manifest["version"] == 1 and manifest["base"] == base
            and manifest["dataset_sha256"] == saved["dataset_sha256"] == digest(records)
            and saved["base_sha256"] == digest(base)
            and saved["stage"] == manifest["stage"] and saved["path"] == manifest["path"] and saved["step"] == step
            and saved["adapter_sha256"] == model.file_sha256(dest / "adapters.safetensors")
            and read_json(dest / "summary.json")["adapter_config_sha256"] == model.file_sha256(dest / "adapter_config.json"),
            "Checkpoint provenance or checksums differ")
    return manifest, records, dest


def evaluate_saved(directory, step):
    mx, base = model.local_runtime()
    from mlx_lm import load

    manifest, records, dest = verify_saved(directory, step, base)
    network, tokenizer = load(str(model.MODEL_PATH), adapter_path=str(dest))
    dictionary = manifest["stage"].startswith("D")
    _, data = prepare_tokens(tokenizer, records, dictionary)
    rows, _ = measure(mx, network, tokenizer, data)
    print(json.dumps({"summary": summarize(rows, dictionary), "records": rows}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("run")
    one.add_argument("--stage", choices=STAGES, required=True)
    one.add_argument("--path", choices=PATHS, required=True)
    one.add_argument("--output", type=Path, required=True)
    one.add_argument("--rank", type=int, default=8)
    one.add_argument("--layers", type=int, default=4)
    one.add_argument("--rate", type=float, default=2e-4)
    one.add_argument("--dry-run", action="store_true")
    all_stages = commands.add_parser("suite")
    all_stages.add_argument("--output", type=Path, default=Path("runs/m1b"))
    saved = commands.add_parser("evaluate")
    saved.add_argument("--run", type=Path, required=True)
    saved.add_argument("--step", type=int, required=True)
    args = parser.parse_args()
    try:
        if args.command == "run":
            recipe = selected_setup(args.stage, args.path, args.layers, args.rank, args.rate)
            if args.dry_run:
                print(json.dumps({"recipe": recipe, "records": records_for(args.stage)}, indent=2))
            else:
                run(args.stage, args.path, args.output, recipe)
        elif args.command == "suite":
            suite(args.output)
        else:
            evaluate_saved(args.run, args.step)
    except (ValueError, KeyError, TypeError, OSError, RuntimeError, ImportError, subprocess.CalledProcessError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
