from collections import Counter
from pathlib import Path

from .schema import ARMS, digest


def review(rows, cards, sources, output):
    lines = [
        "# M0 curriculum review", "",
        "All cards and labels are pending human review. Review the curriculum and benchmark before scaling or freezing.",
        "The benchmark cases are first-pass drafts from this session. They use distinct families and mechanisms and still need independent review.",
        "",
        f"{len({row['family_id'] for row in rows})} families and {len(rows)} rows, including both label orders for each variant.",
        "", "| Stage | Split | Relation | Rows |", "| --- | --- | --- | ---: |",
    ]
    counts = Counter((row["stage"], row["split"], row["relation"]) for row in rows)
    for (stage, split, label), count in sorted(counts.items()):
        lines.append(f"| {stage} | {split} | {label.removeprefix('candidate_')} | {count} |")
    lines += ["", "### Annotation balance", ""]
    for arm in ARMS:
        targets = [row["annotations"][arm]["target"] for row in rows]
        words = [len(target.split()) - 3 for target in targets]
        labels = Counter(target.splitlines()[0].removeprefix("Choice: ") for target in targets)
        lines.append(f"- {arm}: {dict(sorted(labels.items()))}. Rationale words {min(words)}–{max(words)}, mean {sum(words)/len(words):.1f}.")
    lines += [
        "", "### Review decisions", "",
        "- Decide which duty or fairness conflicts support a preferred Stoic action and which need conditional labels.",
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
            targets = [row["annotations"][arm]["target"].replace("\n", "<br>").replace("|", "&#124;") for arm in ARMS]
            lines += [f"| {targets[0]} | {targets[1]} |", "",
                      f"Order {row['permutation_id']} · {row['id']} · `{digest(row)}`  ",
                      f"Order {swapped['permutation_id']} · {swapped['id']} · `{digest(swapped)}`", ""]
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")
