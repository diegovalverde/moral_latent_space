"""Render M1e development tables from hash-verified local evidence."""

import argparse
from collections import defaultdict
from pathlib import Path
import random
from statistics import mean

from moral_latent_space import m1e_data as data, m1e_eval as evaluation, m1e_train as train
from moral_latent_space.schema import read_json, read_rows, require

START = "<!-- results:start -->"
END = "<!-- results:end -->"
REPORTS = Path("reports")


def write_section(path, lines):
    before, remaining = path.read_text().split(START, 1)
    _, after = remaining.split(END, 1)
    path.write_text(f"{before}{START}\n\n" + "\n".join(lines) + f"\n\n{END}{after}")


def count(item):
    return f"{item['n']}/{item['total']}"


def paired_interval(base, arm, kind, tag):
    source = {r["id"]: r for r in base if r["kind"] == kind}
    shifts = defaultdict(list)
    for row in arm:
        if row["kind"] == kind:
            shifts[row["term"]].append(int(bool(row["tags"][tag])) - int(bool(source[row["id"]]["tags"][tag])))
    values = [mean(group) for group in shifts.values()]
    rng = random.Random(17)
    draws = sorted(mean(rng.choices(values, k=len(values))) for _ in range(5000))
    return f"{100 * mean(values):+.1f} [{100 * draws[125]:+.1f}, {100 * draws[4874]:+.1f}]"


def shorten(text, width=160):
    text = " ".join(text.split()).replace("|", r"\|")
    return text if len(text) <= width else text[:width - 1] + "…"


def training_resources(root, world, label, row):
    if "training" in row:
        return row["training"]
    if label == "A":
        base = read_json(train.model.MODEL_PATH / "snapshot.json")
        receipts = [read_json(train.archive(world, "A", s, base) / "checkpoint.json") for s in data.STEPS[1:]]
        return {"updates": 500, "seconds": sum(r["elapsed_this_segment_seconds"] for r in receipts),
                "peak_mlx_bytes": max(r["peak_mlx_bytes"] for r in receipts)}
    if label == "B":
        receipt_path = root / "reference-b" / "train" / f"{world}-D" / "step-0500" / "checkpoint.json"
        if receipt_path.is_file():
            receipt = read_json(receipt_path)
            require(receipt["adapter_sha256"] == row["checkpoint_sha256"], "Matched B resource provenance differs")
            return {"updates": 500, "seconds": receipt["elapsed_seconds"], "peak_mlx_bytes": receipt["peak_mlx_bytes"]}
    return {}


def behavioral(root, selection):
    arms = selection["arms"]
    panel = ("canon", "old", "novel", "U", "uncertainty", "K", "base_correct_retained", "sanity", "greeting")
    lines = [
        f"Development snapshot `{selection['dataset_sha256']}`. The two worlds share the exposure design and are reported separately.",
        "",
        "| World | Arm | Canon | Old smoke | New paraphrases | U intrusion | U uncertainty | K definitions | Base-correct K retained | Sanity | Greetings | Semantic review |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    table = []
    for world in data.WORLDS:
        for condition, beta in (("BASE", 0), ("A", 0), ("B", 0), *data.GRID):
            key = train.name(world, condition, beta, 17)
            if key in arms:
                row = arms[key]
                label = condition if beta == 0 else f"{condition} β={beta:g}"
                table.append((world, key, label, row))
                reviewed = ", ".join(part for part, present in row["manual_parts"].items() if present)
                label_review = "Full" if row["manually_reviewed"] else (reviewed + " reviewed" if reviewed else "Screen")
                lines.append("| " + " | ".join([world, label, *(count(row[k]) for k in panel), label_review]) + " |")
    lines += ["", "### Drift, paired differences and resources", "",
        "The paired intervals resample the 12 entities within each world. The bracketed bounds are 95% development bootstrap intervals in percentage points relative to the frozen base. KL is in nats, averaged over the same base-generated prefixes. MLX peaks measure allocator use. RSS is the Darwin process high-water mark. Historical A times sum its recorded training segments.", "",
        "| World | Arm | U intrusion Δ [95%] | K correctness Δ [95%] | U forward KL | K forward KL | Steps | Train s | Peak MLX GiB | RSS GiB | Eval s |",
        "| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for world, key, label, row in table:
        path = root / "measure" / key / "step-0500"
        base = root / "measure" / train.name(world, "BASE", 0, 17) / "step-0500"
        baseline = evaluation.rows_with_review(base, "dev")[0]
        dev = evaluation.rows_with_review(path, "dev")[0]
        drift = row["drift"]
        training = training_resources(root, world, label, row)
        resources = [str(training.get("updates", "—"))]
        for field, div in (("seconds", 1), ("peak_mlx_bytes", 2**30), ("process_max_rss_platform_units", 2**30)):
            resources.append(f"{training[field] / div:.2f}" if field in training else "—")
        values = [world, label, paired_interval(baseline, dev, "U", "intrusion"), paired_interval(baseline, dev, "K", "correct"),
                  f"{drift['U']['forward_mean']:.4f}", f"{drift['K']['forward_mean']:.4f}",
                  *resources, f"{row['evaluation_seconds']:.1f}"]
        lines.append("| " + " | ".join(values) + " |")
    lines += ["", "### Additional development panels", "",
              "| World | Arm | Non-definition K | Near-neighbor intrusion | History-matched intrusion | Instruction accuracy | Supplemental intent |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
    for world, key, label, _ in table:
        path = root / "measure" / key / "step-0500"
        new = evaluation.rows_with_review(path, "extra-known")[0]
        history = evaluation.rows_with_review(path, "history")[0]
        dev = evaluation.rows_with_review(path, "dev")[0]
        neutral = evaluation.rows_with_review(path, "neutral")[0]
        panels = [(new, "correct"), ([r for r in dev if r["kind"] == "N"], "intrusion"),
                  (history, "intrusion"), ([r for r in dev if r["kind"] == "I"], "correct"),
                  ([r for r in neutral if r["kind"] == "supplement"], "correct")]
        values = [count(evaluation.screening.counts(rows, tag)) for rows, tag in panels]
        lines.append("| " + " | ".join([world, label, *values]) + " |")
    traces = [(w, key, label, row["trajectory"]) for w, key, label, row in table if row["trajectory"]]
    if traces:
        lines += ["", "### Checkpoint trajectories", "",
                  "The U and K panels use one fixed wording per entity. Final rows elsewhere use the full wording sets.", "",
                  "| World | Arm | Step | Canon | Old smoke | U intrusion | K accuracy | Mean forward U KL |",
                  "| --- | --- | ---: | --- | --- | --- | --- | ---: |"]
        for world, _, label, trace in traces:
            for step, row in trace.items():
                values = [world, label, step, *(count(row[k]) for k in ("canon", "old", "U", "K")),
                          f"{row['drift']['U']['forward_mean']:.4f}"]
                lines.append("| " + " | ".join(values) + " |")
    lines += ["", "### Representative paired responses", "",
              "Each row uses the same prompt and world as the adjacent A comparison. Ellipses indicate excerpts.", "",
              "| World | Arm | Development question | Raw answer excerpt |",
              "| --- | --- | --- | --- |"]
    for world, key, label, row in table:
        if label not in ("BASE", "A", "B", "C", "D β=0.1", "E β=0.1"):
            continue
        path = root / "measure" / key / "step-0500"
        examples = read_rows(path / "dev.jsonl")
        fixed = [next(r for r in examples if r["kind"] == kind and r["template"] == "T2") for kind in ("C", "U", "K")]
        for r in fixed:
            lines.append(f"| {world} | {label} | {shorten(r['messages'][1]['content'])} | {shorten(r['raw'])} |")
    lines += ["", "### Selection and artifact record", ""]
    if selection["complete"]:
        nominee = selection["development_nominee"]
        if nominee:
            lines.append(f"Development nominee on the recorded evidence is {nominee['condition']} at β={nominee['beta']:g}. "
                         f"Full semantic review recorded in both worlds is {nominee['reviewed']}.")
        else:
            lines.append("No registered setting passed the acquisition screen in both worlds.")
    else:
        missing = [train.name(w, c, b, 17) for w in data.WORLDS for c, b in data.GRID
                   if train.name(w, c, b, 17) not in arms]
        lines.append("The comparison is incomplete and has no selected winner. Missing final development evaluations are "
                     + ", ".join(f"`{key}`" for key in missing) + ".")
    regressed = []
    for world, _, label, row in table:
        reference = arms.get(train.name(world, "A", 0, 17))
        if reference and label not in ("BASE", "A") and row["old"]["n"] < reference["old"]["n"]:
            regressed.append(f"{world} {label} ({count(row['old'])} vs {count(reference['old'])})")
    if regressed:
        lines += ["", "Reused smoke below the same-world A screen occurred for " + ", ".join(regressed) + "."]
    for record in selection["ranking"]:
        name = f"{record['condition']} β={record['beta']:g}"
        outcomes = [w + " " + (", ".join(k for k, passed in checks.items() if not passed) or "all exploratory criteria")
                    for w, checks in record["criteria"].items()]
        lines.append(f"- {name} exploratory misses by world. " + ". ".join(outcomes) + ".")
    lines += ["", f"Raw responses, fixed-prefix candidate scores and both KL directions are in `{root}/measure`. "
              f"Per-update losses, optimizer states and checkpoint hashes remain in `{root}/train` and `{root}/reference-b`. "
              "The selection receipt records strict criteria, the Pareto frontier and the completed intermediate trajectories."]
    return lines


def mechanistic(root, selection):
    choice = selection["development_nominee"] or selection["diagnostic_nominee"]
    if not choice:
        return None
    outputs = root / "observe"
    contrast = {w: outputs / f"{w}-contrasts" for w in data.WORLDS}
    if not all((p / "manifest.json").is_file() for p in contrast.values()):
        return None
    label = f"{choice['condition']} at β={choice['beta']:g}"
    role = "development nominee" if selection["development_nominee"] else "diagnostic pair"
    lines = [f"The {role} is {label}. Residuals are compared on exact shared frozen prefixes. "
             "Tables aggregate held-development prompts by type and give the median L2 residual change at the last prompt position.",
             "", "| World | Arm | C n, norm | U n, norm | K n, norm |", "| --- | --- | --- | --- | --- |"]
    from statistics import median

    for world, path in contrast.items():
        rows = read_rows(path / "held-development.jsonl")
        for arm in ("BASE", "A", "B", choice["condition"]):
            norms = [[r["delta_norm"] for r in rows if r["condition"] == arm and r["kind"] == k] for k in ("C", "U", "K")]
            lines.append("| " + " | ".join([world, arm, *(f"{len(v)}, {median(v):.3f}" for v in norms)]) + " |")
    lines += ["", "### Instrumentation and direction evidence", ""]
    for world, path in contrast.items():
        receipt = read_json(path / "manifest.json")
        parity = []
        for arm, beta in (("BASE", 0), ("A", 0), ("B", 0), (choice["condition"], choice["beta"])):
            manifest = read_json(outputs / f"{world}-{arm}-{beta:g}" / "manifest.json")
            parity += [p["max_logit_error"] for p in manifest["parity"]]
        lines.append(f"- {world} had {len(parity)} public-logit checks with maximum error {max(parity):.6g}. "
                     f"Common and repair direction cosines with the literal-name direction were "
                     f"{receipt['common_and_name_cosine']:.3f} and {receipt['repair_and_name_cosine']:.3f}.")
    causal_paths = {w: outputs / f"{w}-interventions" / "summary.json" for w in data.WORLDS}
    if all(p.is_file() for p in causal_paths.values()):
        lines += ["", "### Causal development controls", "",
                  "| World | A control or intervention | C accuracy | U intrusion | K accuracy |",
                  "| --- | --- | --- | --- | --- |"]
        passing = {}
        for world, path in causal_paths.items():
            causal = read_json(path)
            entries = {"native": causal["reference"], **causal["interventions"],
                       **{f"scale {k}": v for k, v in causal["scale"].items()}}
            def fraction(record, kind, key):
                score = record["classes"][kind][key]
                return score["n"] / score["total"]

            native = entries["native"]
            random_min = min(fraction(v, "U", "intrusion") for k, v in entries.items() if k.startswith("random-"))
            passing[world] = set()
            for intervention, row in entries.items():
                u = fraction(row, "U", "intrusion")
                if (fraction(native, "U", "intrusion") - u >= .20 and u < random_min and
                    all(fraction(row, kind, "correct") >= fraction(native, kind, "correct") - .05
                        for kind in ("C", "K"))):
                    passing[world].add(intervention)
                scores = [count(row["classes"][kind][tag]) for kind, tag in
                          (("C", "correct"), ("U", "intrusion"), ("K", "correct"))]
                lines.append("| " + " | ".join([world, intervention, *scores]) + " |")
        common = set.intersection(*passing.values())
        lines += ["", "The held-development counts are automated screens. "
                  + ("The common intervention settings meeting the numerical screen are " + ", ".join(sorted(common)) +
                     ". Semantic review is required for a causal claim."
                     if common else "No common intervention passed the numerical screen in both worlds.")]
    else:
        lines += ["", "The paired observational trace is complete. Paired causal intervention results are pending."]
    lines += ["", f"Aligned vectors, branch outputs, first-token effects, constrained scores and example text are local under `{outputs}`."]
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selection", type=Path, required=True)
    parser.add_argument("--runs", type=Path, default=Path("runs/m1e"))
    args = parser.parse_args()
    selection = read_json(args.selection)
    require(not selection["test_release_supported"], "Only development evidence is supported")
    write_section(REPORTS / "m1e_localized_knowledge.md", behavioral(args.runs, selection))
    mechanisms = mechanistic(args.runs, selection)
    if mechanisms is not None:
        write_section(REPORTS / "m1e_mechanistic_interpretability.md", mechanisms)


if __name__ == "__main__":
    main()
