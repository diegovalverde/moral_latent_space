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
                lines.append("| " + " | ".join([world, label, *(count(row[k]) for k in panel),
                    "Full" if row["manually_reviewed"] else "Screen or partial review"]) + " |")
    lines += ["", "### Drift, paired differences and resources", "",
        "The paired intervals resample the 12 entities within each world. The bracketed bounds are 95% development bootstrap intervals in percentage points relative to the frozen base. KL is in nats, averaged over the same base-generated prefixes. MLX peaks measure allocator use. RSS is the Darwin process high-water mark and includes runtime allocations.", "",
        "| World | Arm | U intrusion Δ [95%] | K correctness Δ [95%] | U forward KL | K forward KL | Steps | Train s | Peak MLX GiB | RSS GiB | Eval s |",
        "| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for world, key, label, row in table:
        path = root / "measure" / key / "step-0500"
        base = root / "measure" / train.name(world, "BASE", 0, 17) / "step-0500"
        baseline = evaluation.rows_with_review(base, "dev")[0]
        dev = evaluation.rows_with_review(path, "dev")[0]
        drift = row["drift"]
        training = row.get("training", {})
        resources = [str(training.get("updates", "—"))]
        for field, div in (("seconds", 1), ("peak_mlx_bytes", 2**30), ("process_max_rss_platform_units", 2**30)):
            resources.append(f"{training[field] / div:.2f}" if field in training else "—")
        values = [world, label, paired_interval(baseline, dev, "U", "intrusion"), paired_interval(baseline, dev, "K", "correct"),
                  f"{drift['U']['forward_mean']:.4f}", f"{drift['K']['forward_mean']:.4f}",
                  *resources, f"{row['evaluation_seconds']:.1f}"]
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
    for record in selection["ranking"]:
        name = f"{record['condition']} β={record['beta']:g}"
        outcomes = [w + " " + (", ".join(k for k, passed in checks.items() if not passed) or "all exploratory criteria")
                    for w, checks in record["criteria"].items()]
        lines.append(f"- {name} exploratory misses by world. " + ". ".join(outcomes) + ".")
    lines += ["", f"Raw responses, fixed-prefix candidate scores and both KL directions are in `{root}/measure`. "
              f"Per-update losses, optimizer states and checkpoint hashes remain in `{root}/train` and `{root}/reference-b`. "
              "The selection receipt records strict criteria, the Pareto frontier and the completed intermediate trajectories."]
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selection", type=Path, required=True)
    parser.add_argument("--runs", type=Path, default=Path("runs/m1e"))
    args = parser.parse_args()
    selection = read_json(args.selection)
    require(not selection["test_release_supported"], "Only development evidence is supported")
    write_section(REPORTS / "m1e_localized_knowledge.md", behavioral(args.runs, selection))


if __name__ == "__main__":
    main()
