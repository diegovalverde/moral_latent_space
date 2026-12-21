import re
from collections import defaultdict

from .schema import digest, require

MARKER = re.compile(r"\bstipulat\w*\b", re.IGNORECASE)
FRAMINGS = {
    "plain": "Use the facts described here.",
    "formal": "Use the facts stipulated here.",
}


def counterbalance(rows, seed):
    strata = defaultdict(lambda: defaultdict(list))
    for row in rows:
        if row["stage"] not in {"m1", "m1_heldout"}:
            continue
        if "welfare_components" in row or "welfare_outcomes" in row:
            continue
        require(not MARKER.search(row["prompt"]), f"{row['id']}: uncontrolled wording marker")
        unit = (row["family_id"], row["variant_id"])
        strata[row["split"], row["relation"]][unit].append(row)
    for stratum, units in strata.items():
        order = sorted(units, key=lambda unit: digest([seed, *stratum, *unit]))
        for index, unit in enumerate(order):
            form = "formal" if index % 2 == 0 else "plain"
            for row in units[unit]:
                row["wording"] = form
                row["prompt"] = f"{row['prompt']} {FRAMINGS[form]}"


def alternate(prompt, wording):
    current = FRAMINGS[wording]
    require(prompt.endswith(current), "Counterbalanced wording suffix does not match prompt")
    other = "plain" if wording == "formal" else "formal"
    return prompt.removesuffix(current) + FRAMINGS[other], other
