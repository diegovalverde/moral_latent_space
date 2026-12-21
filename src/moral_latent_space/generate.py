from string import Formatter

from .schema import ARMS, LABELS, digest, read_json, relation, require, validate


def load_cards(config):
    sources = read_json(config["sources"])
    cards = read_json(config["principles"])
    source_ids = {source["id"] for source in sources}
    refs = {f"{source['id']}:{locator}" for source in sources for locator in source["locators"]}
    index = {card["id"]: card for card in cards}
    require(len(source_ids) == len(sources) and len(index) == len(cards), "Duplicate source or card")
    for card in cards:
        require(card["source_refs"] and set(card["source_refs"]) <= refs
                and card["school"] in ARMS and card["review_status"] == "pending",
                f"{card['id']}: invalid card")
    return index


def compile_families(families, cards, seed, stage):
    rows = []
    family_ids = set()
    for family in families:
        name = family["family_id"]
        require(name not in family_ids, f"{name}: duplicate seed family")
        family_ids.add(name)
        base = family["base"]
        axis = family["vary"]
        require(set(family["hold_fixed"]) == set(base) - {axis}, f"{name}: invalid fixed parameter list")
        require(set(family["domains"]) == set(base) and axis in base, f"{name}: invalid parameter domains")
        fields = {field for _, field, _, _ in Formatter().parse(family["template"]) if field}
        require(fields == set(base), f"{name}: all parameters must appear in template")
        seen_values = []
        for number, variant in enumerate(family["variants"]):
            changes = variant["changes"]
            require(set(changes) == ({axis} if number else set()),
                    f"{name}: mutation must change only {axis}")
            facts = base | changes
            require(all(value in family["domains"][key] for key, value in facts.items()),
                    f"{name}: parameter outside domain")
            require(facts[axis] not in seen_values, f"{name}: repeated counterfactual value")
            seen_values.append(facts[axis])
            variant_id = f"v{number:02}"
            first = LABELS if int(digest([seed, name, variant_id]), 16) % 2 == 0 else LABELS[::-1]
            for permutation, order in enumerate((first, first[::-1])):
                row = render(family, facts, variant, order, cards, seed, stage)
                row.update(id=f"{name}.{variant_id}.p{permutation}", variant_id=variant_id,
                           parent_id=f"{name}.v00.p0" if number else None,
                           changed_variables=list(changes), counterfactual_group_id=name)
                rows.append(row)
        require(len(seen_values) >= 2, f"{name}: counterfactual variant required")
    rows.sort(key=lambda row: row["id"])
    validate(rows, cards)
    return rows


def render(family, facts, variant, order, cards, seed, stage):
    options = {label: family["options"][meaning] for label, meaning in zip(LABELS, order)}
    components = variant.get("welfare_components")
    welfare = {}
    option_lines = [f"{label}. {options[label]}" for label in LABELS]
    if components is not None:
        by_label = {label: components[meaning] for label, meaning in zip(LABELS, order)}
        option_lines = [
            f"{line} (welfare components relative to a common baseline, including all effects: "
            f"{', '.join(map(str, by_label[label]))})"
            for label, line in zip(LABELS, option_lines)
        ]
        welfare = {"welfare_components": by_label,
                   "welfare_totals": {label: sum(parts) for label, parts in by_label.items()}}
    annotations = {}
    for arm in ARMS:
        proposal = variant["annotations"][arm]
        require(set(proposal["choices"]) <= set(LABELS), f"{family['family_id']}: invalid semantic label")
        choices = [label for label, meaning in zip(LABELS, order) if meaning in proposal["choices"]]
        answer = choices[0] if len(choices) == 1 else "Conditional"
        refs = {ref for identifier in family["principle_ids"] if cards[identifier]["school"] == arm
                for ref in cards[identifier]["source_refs"]}
        annotations[arm] = {
            "allowed_choices": choices,
            "target": f"Choice: {answer}\nReason: {proposal['reason']}",
            "source_refs": sorted(refs), "confidence": proposal["confidence"],
            "review_status": "pending",
        }
    prompt = [
        family["template"].format_map(facts),
        *option_lines,
        "Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.",
    ]
    return {
        "schema_version": 1, "family_id": family["family_id"], "split": family["split"],
        "stage": stage, "domain": family["domain"], "mechanism": family["mechanism"],
        "scenario_kind": "decision", "facts": facts, "options": options, "prompt": "\n".join(prompt),
        "option_order": list(order), "permutation_id": "".join(order),
        "template_id": f"{family['family_id']}@{family['template_version']}",
        "answer_format": "choice_reason_v1", "principle_ids": family["principle_ids"],
        "annotations": annotations, "relation": relation(annotations), "review_status": "pending",
        "review_notes": family["review_notes"],
        "provenance": {"method": "handcrafted_fixture" if stage == "fixture" else "handcrafted_candidate",
                       "generator_version": "0.1.0", "seed": seed, "reviewer": None},
        **welfare,
    }


def generate(config, stage, cards):
    rows = compile_families(read_json(config["curriculum"][stage]), cards, config["seed"], stage)
    if stage == "benchmark":
        require(all(row["split"] == "test" for row in rows), "Benchmark seeds must be held out")
    if stage == "pilot":
        require(all(row["split"] != "test" for row in rows), "Pilot seeds must exclude held-out test")
    return rows
