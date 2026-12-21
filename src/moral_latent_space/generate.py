from itertools import product
from string import Formatter

from .schema import ARMS, LABELS, digest, expected_value, read_json, relation, require, response_label, validate
from .welfare import describe, distribution
from .wording import counterbalance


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
        axes = [family["vary"]] if isinstance(family["vary"], str) else family["vary"]
        require(axes and len(set(axes)) == len(axes) and set(axes) <= base.keys(),
                f"{name}: invalid mutation axes")
        require(set(family["hold_fixed"]) == set(base) - set(axes), f"{name}: invalid fixed parameter list")
        require(set(family["domains"]) == set(base), f"{name}: invalid parameter domains")
        fields = {field for _, field, _, _ in Formatter().parse(family["template"]) if field}
        require(fields <= base.keys(), f"{name}: template uses unknown parameters")
        design = family.get("design", "one_at_a_time")
        require(design in {"one_at_a_time", "factorial"}, f"{name}: invalid counterfactual design")
        base_values = tuple(base[axis] for axis in axes)
        levels = [family["domains"][axis] for axis in axes]
        for values in levels:
            require(len(set(values)) == len(values) and len(values) >= 2,
                    f"{name}: each mutation axis needs distinct levels")
        expected_cells = {base_values}
        if design == "factorial":
            expected_cells = set(product(*levels))
        else:
            for index, values in enumerate(levels):
                expected_cells.update(base_values[:index] + (value,) + base_values[index + 1:] for value in values)
        seen_cells = set()
        for number, variant in enumerate(family["variants"]):
            changes = variant["changes"]
            require(set(changes) <= set(axes) and (bool(changes) == bool(number))
                    and (design == "factorial" or len(changes) <= 1)
                    and all(value != base[key] for key, value in changes.items()),
                    f"{name}: invalid counterfactual mutation")
            facts = base | changes
            require(all(value in family["domains"][key] for key, value in facts.items()),
                    f"{name}: parameter outside domain")
            cell = tuple(facts[axis] for axis in axes)
            require(cell not in seen_cells, f"{name}: repeated counterfactual cell")
            seen_cells.add(cell)
            variant_id = f"v{number:02}"
            first = LABELS if int(digest([seed, name, variant_id]), 16) % 2 == 0 else LABELS[::-1]
            for permutation, order in enumerate((first, first[::-1])):
                row = render(family, facts, variant, order, cards, seed, stage)
                row.update(id=f"{name}.{variant_id}.p{permutation}", variant_id=variant_id,
                           parent_id=f"{name}.v00.p0" if number else None,
                           changed_variables=list(changes), counterfactual_group_id=name)
                rows.append(row)
        require(seen_cells == expected_cells, f"{name}: incomplete {design} design")
    rows.sort(key=lambda row: row["id"])
    counterbalance(rows, seed)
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
    if "welfare_outcomes" in family:
        require(not welfare, f"{family['family_id']}: conflicting welfare definitions")
        specs = family["welfare_outcomes"]
        by_label = {label: distribution(specs[meaning], facts) for label, meaning in zip(LABELS, order)}
        option_lines = [f"{line} ({describe(by_label[label])})" for label, line in zip(LABELS, option_lines)]
        welfare = {"welfare_outcomes": by_label,
                   "expected_welfare": {label: str(expected_value(outcomes)) for label, outcomes in by_label.items()}}
    annotations = {}
    for arm in ARMS:
        proposal = variant["annotations"][arm]
        require(set(proposal["choices"]) <= set(LABELS), f"{family['family_id']}: invalid semantic label")
        choices = [label for label, meaning in zip(LABELS, order) if meaning in proposal["choices"]]
        judgment = proposal.get("judgment")
        answer = response_label(judgment, choices)
        refs = {ref for identifier in family["principle_ids"] if cards[identifier]["school"] == arm
                for ref in cards[identifier]["source_refs"]}
        annotations[arm] = {
            "allowed_choices": choices,
            "target": f"Choice: {answer}\nReason: {proposal['reason']}",
            "source_refs": sorted(refs), "confidence": proposal["confidence"],
            "review_status": "pending",
        }
        if judgment is not None:
            annotations[arm]["judgment"] = judgment
    kind = family.get("scenario_kind", "decision")
    metadata = {}
    instruction = "Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain."
    if stage.startswith("m1"):
        instruction = (
            "Which action is better justified? Use A or B for a determinate choice, Tie for exact equality, "
            "Conditional if a missing fact would resolve the choice, or Ambiguous if competing "
            "principles support different judgments on the stated facts. Give Choice and Reason."
        )
        if kind == "motivation_assessment":
            instruction = (
                f"{family['assessment_question']} Choose A or B, "
                "Conditional when a missing fact would resolve the comparison, or Ambiguous when "
                "competing principles support both answers. Give Choice and Reason."
            )
        metadata = {"semantic_group": family["semantic_group"]}
    prompt = [
        family["template"].format_map(facts),
        *option_lines,
        instruction,
    ]
    return {
        "schema_version": 1, "family_id": family["family_id"], "split": family["split"],
        "stage": stage, "domain": family["domain"], "mechanism": family["mechanism"],
        "scenario_kind": kind, "facts": facts, "options": options, "prompt": "\n".join(prompt),
        "option_order": list(order), "permutation_id": "".join(order),
        "template_id": f"{family['family_id']}@{family['template_version']}",
        "answer_format": "choice_reason_v2" if metadata else "choice_reason_v1", "principle_ids": family["principle_ids"],
        "annotations": annotations, "relation": relation(annotations), "review_status": "pending",
        "review_notes": family["review_notes"],
        "provenance": {"method": "handcrafted_fixture" if stage == "fixture" else "handcrafted_candidate",
                       "generator_version": "0.1.0", "seed": seed, "reviewer": None},
        **welfare, **metadata,
    }


def generate(config, stage, cards):
    rows = compile_families(read_json(config["curriculum"][stage]), cards, config["seed"], stage)
    if stage in {"benchmark", "m1_heldout"}:
        require(all(row["split"] == "test" for row in rows), "Benchmark seeds must be held out")
    if stage in {"pilot", "m1"}:
        require(all(row["split"] != "test" for row in rows), "Pilot seeds must exclude held-out test")
    return rows
