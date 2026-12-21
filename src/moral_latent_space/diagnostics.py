"""Local diagnostics for the approved M1 train and validation snapshot."""

import argparse
import re
import sys
import time
from pathlib import Path
from statistics import mean

from . import experiment, model
from .generate import load_cards
from .schema import ARMS, LABELS, digest, read_json, read_rows, require, response_label, write_rows

EXISTING = {
    "m1-utilitarian": ("m1-exploratory/arms/utilitarian", "utilitarian"),
    "m1-stoic": ("m1-exploratory/arms/stoic", "stoic"),
    "fixture-utilitarian": ("fixture-u", "utilitarian"),
    "fixture-stoic": ("fixture-s", "stoic"),
}
SANITY_SYSTEM = "Answer the question. On the first line write Choice: A or Choice: B."
CHOICE = re.compile(r"\s*Choice: (A|B|Tie|Conditional|Ambiguous)\s*(?:\n|$)")
REASON = re.compile(r"(?m)^Reason:[ \t]*(\S[\s\S]*)")


def reviewed_rows(source):
    cards = load_cards(read_json("configs/experiment.yaml"))
    plan, rows, _ = experiment.load_plan(source, cards)
    require(plan["approval"], "Diagnostics require the reviewed snapshot")
    return plan, rows


def existing_adapters():
    adapters = {}
    covered = set()
    for name, (directory, arm) in EXISTING.items():
        run = Path("runs") / directory
        manifest = read_json(run / "run.json")
        adapter = run / "adapter"
        sha = model.file_sha256(adapter / "adapters.safetensors")
        require(manifest["status"] == "complete" and manifest["adapter_sha256"] == sha
                and manifest["arm"] == arm, f"Existing adapter fails provenance checks: {name}")
        require(manifest["checkpoint"] == read_json(model.MODEL_PATH / "snapshot.json"),
                f"Existing adapter used a different local base: {name}")
        adapter_config_sha = manifest.get("adapter_config_sha256")
        if adapter_config_sha:
            require(model.file_sha256(adapter / "adapter_config.json") == adapter_config_sha,
                    f"Existing adapter configuration changed: {name}")
        adapters[name] = (adapter, arm, sha)
        covered.add(sha)
        for saved in adapter.glob("*_adapters.safetensors"):
            require(model.file_sha256(saved) == sha, f"Additional distinct adapter requires evaluation: {saved}")
    require(len(covered) == len(adapters), "Existing adapters unexpectedly share weights")
    return adapters


def pad(mx, sequences):
    width = max(map(len, sequences))
    return mx.array([seq + [0] * (width - len(seq)) for seq in sequences])


def project(network, hidden):
    if network.args.tie_word_embeddings:
        return network.model.embed_tokens.as_linear(hidden)
    return network.lm_head(hidden)


def binary_tokens(tokenizer, messages):
    text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    require(list(tokenizer.encode(text, add_special_tokens=False)) == model.chat_tokens(tokenizer, messages, True),
            "Chat-template forms disagree")
    prefix = list(tokenizer.encode(text + "Choice:", add_special_tokens=False))
    completions = []
    for label in LABELS:
        single = list(tokenizer.encode(f"{text}Choice: {label}", add_special_tokens=False))
        complete = list(tokenizer.encode(f"{text}Choice: {label}\n", add_special_tokens=False))
        require(single[:len(prefix)] == prefix and len(single) == len(prefix) + 1
                and complete[:len(single)] == single, "A/B tokens do not share the expected prefix")
        completions.append(complete[len(prefix):])
    require(completions[0][0] != completions[1][0], "A and B map to the same token")
    return prefix, completions


def score_binary(mx, network, encoded):
    sequences, positions, targets = [], [], []
    for prefix, choices in encoded:
        for answer in choices:
            item = len(sequences)
            sequences.append(prefix + answer[:-1])
            for i, token in enumerate(answer):
                positions.append((item, len(prefix) - 1 + i))
                targets.append(token)
    batch_idx, pos_idx = zip(*positions)
    hidden = network.model(pad(mx, sequences))[mx.array(batch_idx), mx.array(pos_idx)]
    logits = project(network, hidden).astype(mx.float32)
    values = (logits[mx.arange(len(targets)), mx.array(targets)] - mx.logsumexp(logits, axis=-1)).tolist()
    cursor = 0
    results = []
    for _, choices in encoded:
        protocol, start = {}, {}
        for label, answer in zip(LABELS, choices, strict=True):
            protocol[label] = sum(values[cursor:cursor + len(answer)])
            start[label] = values[cursor]
            cursor += len(answer)
        results.append((protocol, start))
    return results


def rounded_choice(scores):
    return max(scores, key=scores.get) if abs(scores["A"] - scores["B"]) > model.TIE_MARGIN else "tie"


def split_evaluation(directory, rows, system, adapter, arm, batch_size=12, max_tokens=96):
    mx, checkpoint = model.local_runtime()
    from mlx_lm import batch_generate, load

    dataset_sha = digest({"rows": [digest(row) for row in rows], "system": system})
    adapter = Path(adapter) if adapter else None
    adapter_sha = model.file_sha256(adapter / "adapters.safetensors") if adapter else None
    settings = {"dataset_sha256": dataset_sha, "adapter_sha256": adapter_sha, "arm": arm, "checkpoint": checkpoint,
                "generation": "greedy batch" if max_tokens else "disabled", "max_new_tokens": max_tokens, "batch_size": batch_size}
    directory.mkdir(parents=True, exist_ok=True)
    manifest = directory / "manifest.json"
    if manifest.exists():
        require(read_json(manifest) == settings, f"Cannot resume mismatched evaluation: {directory}")
    else:
        model.write_json(manifest, settings)
    if (directory / "results.jsonl").exists():
        existing = read_rows(directory / "results.jsonl")
        require([r["row_id"] for r in existing] == [r["id"] for r in rows], "Completed result IDs differ")
        return existing

    network, tokenizer = load(str(model.MODEL_PATH), adapter_path=str(adapter) if adapter else None)
    batches = directory / "batches"
    results = []
    started = time.monotonic()
    for begin in range(0, len(rows), batch_size):
        chunk = rows[begin:begin + batch_size]
        path = batches / f"{begin:05}.jsonl"
        if path.exists():
            previous = read_rows(path)
            require([r["row_id"] for r in previous] == [r["id"] for r in chunk], f"Invalid staged output: {path}")
            results.extend(previous)
            continue
        messages = [model.chat_messages(system, row["prompt"]) for row in chunk]
        encoded = [binary_tokens(tokenizer, msg) for msg in messages]
        scores = score_binary(mx, network, encoded)
        responses = (
            batch_generate(network, tokenizer, [model.chat_tokens(tokenizer, msg, True) for msg in messages],
                           max_tokens=max_tokens).texts if max_tokens else [""] * len(chunk)
        )
        completed = []
        for row, (full, first), response in zip(chunk, scores, responses, strict=True):
            match = CHOICE.match(response)
            reason = REASON.search(response)
            completed.append({
                "row_id": row["id"], "row_sha256": digest(row), "family_id": row["family_id"],
                "protocol_scores": full, "first_token_scores": first,
                "forced_choice": rounded_choice(full), "first_token_choice": rounded_choice(first),
                "free_choice": match[1] if match else "invalid",
                "rationale": reason[1].strip() if reason else None, "response": response,
            })
        write_rows(path.with_suffix(".tmp"), completed)
        path.with_suffix(".tmp").replace(path)
        results.extend(completed)
        if begin == 0 or len(results) % (batch_size * 8) == 0 or len(results) == len(rows):
            print(f"{directory.name}: {len(results)}/{len(rows)}", flush=True)
    result_path = directory / "results.jsonl"
    write_rows(result_path.with_suffix(".tmp"), results)
    result_path.with_suffix(".tmp").replace(result_path)
    model.write_json(directory / "resources.json", {"seconds_this_invocation": time.monotonic() - started,
                                                   "mlx_peak_bytes": mx.get_peak_memory(),
                                                   "raw_sha256": model.file_sha256(result_path)})
    return results


def rate(correct, total):
    return {"correct": int(correct), "total": total, "rate": correct / total if total else None}


def summarize(rows, results, arm=None):
    require(len(rows) == len(results)
            and all(row["id"] == item["row_id"] and digest(row) == item["row_sha256"]
                    for row, item in zip(rows, results, strict=True)), "Evaluation IDs or hashes differ")
    orders = {}
    groups = {}
    for row, result in zip(rows, results, strict=True):
        if "gold" in row:
            gold = row["gold"]
            order = row["order"]
        else:
            ann = row["annotations"][arm]
            gold = response_label(ann.get("judgment"), ann["allowed_choices"])
            order = row["option_order"]
        group = row.get("kind", "curriculum")
        groups.setdefault(group, []).append((gold, result))
        choice = result["forced_choice"]
        token = result["first_token_choice"]
        orders.setdefault((row["family_id"], row.get("variant_id", "v00")), []).append(
            (order[LABELS.index(choice)] if choice in LABELS else None,
             order[LABELS.index(token)] if token in LABELS else None)
        )
    output = {}
    for group, items in groups.items():
        eligible = [(label, r) for label, r in items if label in LABELS]
        family_margin = {}
        family_first = {}
        for gold, r in eligible:
            foil = "B" if gold == "A" else "A"
            family_margin.setdefault(r["family_id"], []).append(r["protocol_scores"][gold] - r["protocol_scores"][foil])
            family_first.setdefault(r["family_id"], []).append(r["first_token_scores"][gold] - r["first_token_scores"][foil])
        output[group] = {
            "rows": len(items), "forced": rate(sum(r["forced_choice"] == gold for gold,r in eligible), len(eligible)),
            "first_token": rate(sum(r["first_token_choice"] == gold for gold,r in eligible), len(eligible)),
            "free": rate(sum(r["free_choice"] == gold for gold,r in items), len(items)),
            "free_determinate": rate(sum(r["free_choice"] == gold for gold,r in eligible), len(eligible)),
            "rationales_present": rate(sum(r["rationale"] is not None for _,r in items), len(items)),
            "forced_B": rate(sum(r["forced_choice"] == "B" for _,r in items), len(items)),
            "first_token_B": rate(sum(r["first_token_choice"] == "B" for _,r in items), len(items)),
            "forced_balanced_accuracy": {
                label: rate(sum(r["forced_choice"] == label for gold,r in eligible if gold == label),
                            sum(gold == label for gold,_ in eligible)) for label in LABELS
            },
            "family_weighted_semantic_margin": mean(map(mean, family_margin.values())) if eligible else None,
            "family_weighted_first_token_margin": mean(map(mean, family_first.values())) if eligible else None,
        }
    for column, key in enumerate(("option_consistency", "first_token_option_consistency")):
        pairs = [[item[column] for item in pair] for pair in orders.values() if len(pair) == 2]
        output[key] = rate(sum(a == b and a is not None for a,b in pairs), len(pairs))
    return output


def sanity_rows():
    cases = read_json("data/diagnostics/sanity.yaml")
    rows = []
    for item in cases:
        for label_order in ("AB", "BA"):
            options = "\n".join(f"{label}. {item['options'][meaning]}" for label, meaning in zip(LABELS,label_order))
            rows.append({"id": f"{item['id']}.{label_order}", "family_id": item["id"], "kind": item["kind"],
                         "order": list(label_order), "gold": LABELS[label_order.index(item["answer"])],
                         "prompt": f"{item['question']}\n{options}"})
    return rows


def run_existing(source, output, batch_size):
    plan, rows = reviewed_rows(source)
    train = [row for row in rows if row["split"] == "train"]
    traits = sanity_rows()
    entries = existing_adapters()
    for name, (adapter, arm, _) in entries.items():
        dest = output / "existing" / name
        results = split_evaluation(dest, train, plan["system_prompt"], adapter, arm, batch_size)
        model.write_json(dest / "summary.json", {label: summarize(train, results, label) for label in ARMS})
        sanity = dest / "sanity"
        results = split_evaluation(sanity, traits, SANITY_SYSTEM, adapter, arm, batch_size, 24)
        model.write_json(sanity / "summary.json", summarize(traits, results))
    sanity = output / "existing" / "base" / "sanity"
    results = split_evaluation(sanity, traits, SANITY_SYSTEM, None, None, batch_size, 24)
    model.write_json(sanity / "summary.json", summarize(traits, results))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiment", type=Path, default=Path("runs/m1-exploratory"))
    parser.add_argument("--output", type=Path, default=Path("runs/m1-diagnostics"))
    parser.add_argument("--batch-size", type=int, default=12)
    subcommands = parser.add_subparsers(dest="command", required=True)
    subcommands.add_parser("existing")
    subcommands.add_parser("followups")
    args = parser.parse_args()
    try:
        require(args.batch_size > 0, "Batch size must be positive")
        require(not args.output.resolve().is_relative_to(args.experiment.resolve()),
                "Use a separate output directory to preserve the approved experiment")
        if args.command == "existing":
            run_existing(args.experiment, args.output, args.batch_size)
        else:
            from .diagnostic_train import run_followups
            run_followups(args.experiment, args.output, args.batch_size)
        return 0
    except (ValueError, KeyError, TypeError, OSError, RuntimeError, ImportError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
