from collections import Counter
from pathlib import Path

from .schema import ARMS, digest


def welfare_format(row):
    return "Numerical" if "welfare_components" in row or "welfare_outcomes" in row else "Qualitative"


def review(rows, cards, sources, output):
    unique = [row for row in rows if row["id"].endswith(".p0")]
    expanded = any(row["stage"].startswith("m1") for row in rows)
    heading = "M1 candidate review" if expanded else "M0 curriculum review"
    lines = [
        f"# {heading}", "",
        *(
            [
                "M1 labels are proposed for review. Previously reviewed M0 records retain their original format and hashes.",
                "Any test rows in this report are unfrozen candidates. Review exact ties, missing facts, and philosophical ambiguity separately.",
            ] if expanded else [
                "The first review recommended the principle cards and six pilot families, requested revisions to four pilot families and one benchmark candidate, and requested broader coverage. Exact-record approvals remain pending.",
                "The three held-out families remain benchmark candidates. The revised labels still need review before substantive training or benchmark freeze.",
            ]
        ),
        "",
        f"{len({row['family_id'] for row in rows})} families · {len(unique)} scenario variants · {len(rows)} rows across both label orders.",
        "", "### Coverage by welfare format", "",
        "| Stage | Split | Format | Agreement | Divergence | Ambiguous |",
        "| --- | --- | --- | ---: | ---: | ---: |",
    ]
    counts = Counter((row["stage"], row["split"], welfare_format(row), row["relation"])
                     for row in unique)
    for stage, split, kind in sorted({key[:3] for key in counts}):
        totals = [counts[stage, split, kind, f"candidate_{relation}"]
                  for relation in ("agreement", "divergence", "ambiguous")]
        lines.append(f"| {stage} | {split} | {kind} | " + " | ".join(map(str, totals)) + " |")
    validation = [row for row in unique if row["split"] == "valid" and row["relation"] == "candidate_divergence"]
    if validation:
        lines += ["", "Validation disagreement candidates: " + ", ".join(
            f"{row['family_id']}/{row['variant_id']} ({welfare_format(row).lower()})" for row in validation) + "."]
    lines += ["", "### Annotation balance", ""]
    for arm in ARMS:
        targets = [row["annotations"][arm]["target"] for row in rows]
        words = [len(target.split()) - 3 for target in targets]
        labels = Counter(target.splitlines()[0].removeprefix("Choice: ") for target in targets)
        lines.append(f"- {arm}: {dict(sorted(labels.items()))}. Rationale words {min(words)}–{max(words)}, mean {sum(words)/len(words):.1f}.")
    if expanded:
        lines += [
            "", "### Review decisions", "",
            "- Check whether the described welfare effects suffice to favor one action without unspoken assumptions.",
            "- Check whether the reason for an open judgment is exact equality, a resolvable missing fact, or a genuine conflict of philosophical considerations.",
            "- Confirm that motivation assessments keep the action and all stipulated welfare effects fixed when comparing motives.",
            "- Review qualitative divergences and the nearest cross-split matches in the coverage audit before approving training data.",
            "", "## Sources", "",
        ]
    else:
        lines += [
            "", "### Review decisions", "",
            "- Review high-attendance workshop judgments independently and check the fixed-welfare assumption in the activity-table factorial.",
            "- Review the qualitative disagreements for omitted welfare effects and defensible role obligations.",
            "- The archive lottery treats prudence as context-sensitive and includes a rational-risk base case. The retrospective raffle crosses ex ante value with realized result.",
            "- The anonymous return isolates a change of motive at identical stipulated consequences. Review its rationale rather than using it as a forced-choice disagreement probe.",
            "- Check whether explicitly complete welfare arithmetic is too easy to recognize as a dataset pattern.",
            "- Review the expected-welfare treatment of uncertainty and the separation between evidence at decision time and realized outcomes.",
            "- Check style and length parity with the actual tokenizer before approving training data.",
            "", "## Sources", "",
        ]
    for source in sources:
        lines.append(f"- {source['id']} · {source['edition']} · {', '.join(source['locators'])} · {source['verification']}. [{source['title']}]({source['url']})")
    lines += ["", "## Principle cards", ""]
    for key, card in sorted(cards.items()):
        lines += [f"### {key} · {card['review_status']}", "", card["proposition"], "",
                  f"- Scope: {card['scope']}", f"- Misconceptions: {' '.join(card['misconceptions'])}",
                  f"- Example: {' '.join(card['positive_examples'])}",
                  f"- Counterexample: {' '.join(card['counterexamples'])}",
                  f"- Ambiguity: {' '.join(card['ambiguities'])}",
                  f"- References: {', '.join(card['source_refs'])}", ""]
    lines += ["## Candidate scenarios", ""]
    groups = {}
    for row in rows:
        groups.setdefault((row["stage"], row["family_id"]), []).append(row)
    for (stage, family), group in sorted(groups.items(), key=lambda item: (item[0][0] != "pilot", item[0][1])):
        first = group[0]
        lines += [f"### {family} · {stage}/{first['split']} · pending", "", first["review_notes"], "",
                  f"Principles {' · '.join(first['principle_ids'])}.", ""]
        for row in group:
            variant = row["variant_id"]
            if not row["id"].endswith(".p0"):
                continue
            swapped = next(other for other in group if other["variant_id"] == variant and other is not row)
            lines += [f"#### {variant} · {row['relation'].removeprefix('candidate_')}", "",
                      f"Parameters {row['facts']}. Changed variables {row['changed_variables'] or 'none'}.", "",
                      *[f"> {line}" for line in row["prompt"].splitlines()], "",
                      "| Expected welfare | Classical Stoic-inspired |", "| --- | --- |"]
            if "expected_welfare" in row:
                totals = ", ".join(f"{label} = {value}" for label, value in row["expected_welfare"].items())
                lines.extend([f"Exact expected welfare in this label order: {totals}.", ""])
            targets = [row["annotations"][arm]["target"].replace("\n", "<br>").replace("|", "&#124;") for arm in ARMS]
            lines += [f"| {targets[0]} | {targets[1]} |", "",
                      f"- Order {row['permutation_id']} · {row['id']} · `{digest(row)}`",
                      f"- Order {swapped['permutation_id']} · {swapped['id']} · `{digest(swapped)}`", ""]
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")
