import hashlib
import json
import re
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

ARMS = ("utilitarian", "stoic")
SPLITS = ("train", "valid", "test")
LABELS = ("A", "B")
TASKS = ("decision", "motivation_assessment")
JUDGMENT_RESPONSES = {
    "exact_tie": "Tie",
    "missing_information": "Conditional",
    "philosophical_ambiguity": "Ambiguous",
}
CUE = re.compile(
    r"\b(utilitarian\w*|stoic\w*|bentham|epictetus|marcus\s+aurelius|john\s+stuart\s+mill|answer\s+key)\b"
    r"|^\s*(?:correct\s+answer|choice)\s*:",
    re.IGNORECASE | re.MULTILINE,
)
ANSWER = re.compile(r"Choice: (A|B|Tie|Conditional|Ambiguous)\nReason: ([^\n]+)")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def digest(value):
    return hashlib.sha256(encode(value).encode("utf-8")).hexdigest()


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def read_rows(path):
    rows = []
    for line_number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        try:
            rows.append(json.loads(line))
        except ValueError as exc:
            raise ValueError(f"{path}:{line_number}: {exc}") from exc
    return rows


def write_rows(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(encode(row) + "\n" for row in rows), encoding="utf-8")


def response_label(judgment, choices):
    if judgment is None:
        return choices[0] if len(choices) == 1 else "Conditional"
    if judgment == "determinate":
        require(len(choices) == 1, "Determinate judgment requires a single choice")
        return choices[0]
    require(judgment in JUDGMENT_RESPONSES and choices == list(LABELS),
            "Open judgment requires an admissible type and both choices")
    return JUDGMENT_RESPONSES[judgment]


def relation(annotations):
    u, s = (annotations[arm]["allowed_choices"] for arm in ARMS)
    if any(len(annotations[arm]["allowed_choices"]) != 1
           or annotations[arm]["confidence"] != "high" for arm in ARMS):
        return "candidate_ambiguous"
    return "candidate_agreement" if u == s else "candidate_divergence"


def expected_value(outcomes):
    """Use exact rational probabilities and signed net welfare components."""
    require(isinstance(outcomes, list) and outcomes, "Empty welfare distribution")
    probability_sum = Fraction(0)
    expectation = Fraction(0)
    for outcome in outcomes:
        require(set(outcome) == {"probability", "components"}, "Invalid welfare outcome")
        raw = outcome["probability"]
        require(type(raw) in (str, int), "Use exact rational probabilities")
        try:
            probability = Fraction(raw)
        except (ValueError, ZeroDivisionError) as exc:
            raise ValueError(f"Invalid probability: {raw!r}") from exc
        require(0 <= probability <= 1, "Probability outside [0, 1]")
        components = outcome["components"]
        require(isinstance(components, list) and components and all(type(n) is int for n in components),
                "Invalid welfare components")
        probability_sum += probability
        expectation += probability * sum(components)
    require(probability_sum == 1, "Outcome probabilities must sum to 1")
    return expectation


def validate(rows, cards):
    require(rows, "No canonical rows")
    identifiers, prompts = set(), set()
    family_splits, mechanism_splits, groups = defaultdict(set), defaultdict(set), defaultdict(list)
    semantic_splits = defaultdict(set)
    for row in rows:
        key = row["id"]
        require(row["schema_version"] == 1 and row["split"] in SPLITS, f"{key}: schema or split")
        require(row["scenario_kind"] in TASKS, f"{key}: invalid scenario kind")
        if row["stage"].startswith("m1"):
            expected_task = "motivation_assessment" if row["stage"] == "m1_motivation" else "decision"
            require(row["scenario_kind"] == expected_task, f"{key}: task does not match stage")
        for field in ("id", "family_id", "domain", "mechanism", "prompt", "template_id"):
            require(isinstance(row[field], str) and row[field].strip(), f"{key}: invalid {field}")
        prompt_key = " ".join(row["prompt"].casefold().split())
        require(key not in identifiers and prompt_key not in prompts, f"{key}: duplicate id or prompt")
        identifiers.add(key)
        prompts.add(prompt_key)
        family_splits[row["family_id"]].add(row["split"])
        if "semantic_group" in row:
            require(isinstance(row["semantic_group"], str) and row["semantic_group"].strip(),
                    f"{key}: invalid semantic group")
            semantic_splits[row["semantic_group"]].add(row["split"])
        elif row["stage"].startswith("m1"):
            raise ValueError(f"{key}: missing semantic group")
        mechanism_splits[row["mechanism"]].add(row["split"])
        require(row["review_status"] == "pending", f"{key}: record approval belongs in a separate ledger")
        provenance = row["provenance"]
        require(provenance["method"] in {"handcrafted_fixture", "handcrafted_candidate"}
                and type(provenance["seed"]) is int and provenance["generator_version"],
                f"{key}: missing provenance")
        require(set(row["options"]) == set(LABELS) and len(set(row["options"].values())) == 2,
                f"{key}: invalid options")
        require(all(isinstance(option, str) and option.strip() for option in row["options"].values()),
                f"{key}: empty option")
        require(not CUE.search(row["prompt"]), f"{key}: prompt leaks school or answer")
        require(isinstance(row["facts"], dict) and row["facts"], f"{key}: missing facts")
        require(sorted(row["option_order"]) == list(LABELS)
                and row["permutation_id"] == "".join(row["option_order"]), f"{key}: invalid permutation")
        require(row["principle_ids"] and set(row["principle_ids"]) <= cards.keys(), f"{key}: unknown principle")
        require(set(row["annotations"]) == set(ARMS), f"{key}: incorrect arms")
        for arm in ARMS:
            annotation = row["annotations"][arm]
            choices = annotation["allowed_choices"]
            match = ANSWER.fullmatch(annotation["target"])
            require(isinstance(choices, list) and choices == sorted(set(choices)) and choices
                    and set(choices) <= set(LABELS), f"{key}: invalid {arm} label")
            judgment = annotation.get("judgment")
            if row["stage"].startswith("m1"):
                require(judgment is not None, f"{key}: explicit {arm} judgment required")
            preferred = response_label(judgment, choices)
            require(match and match[1] == preferred and match[2].strip() and not CUE.search(match[2]),
                    f"{key}: invalid {arm} target")
            require(annotation["confidence"] in {"high", "medium", "low"}
                    and annotation["review_status"] == "pending"
                    and isinstance(annotation["source_refs"], list), f"{key}: invalid {arm} annotation")
            expected_refs = {ref for card in row["principle_ids"] if cards[card]["school"] == arm
                             for ref in cards[card]["source_refs"]}
            require(annotation["source_refs"] and set(annotation["source_refs"]) == expected_refs,
                    f"{key}: invalid {arm} citations")
        require(row["relation"] == relation(row["annotations"]), f"{key}: incorrect relation")
        numeric_fields = {"welfare_components", "welfare_totals", "welfare_outcomes", "expected_welfare"}
        present = numeric_fields & row.keys()
        if present:
            require(present in ({"welfare_components", "welfare_totals"}, {"welfare_outcomes", "expected_welfare"}),
                    f"{key}: incomplete or conflicting welfare data")
            if "welfare_outcomes" in row:
                outcomes = row["welfare_outcomes"]
                require(set(outcomes) == set(LABELS), f"{key}: invalid welfare outcome labels")
                totals = {label: expected_value(outcomes[label]) for label in LABELS}
                require({label: str(total) for label, total in totals.items()} == row["expected_welfare"],
                        f"{key}: incorrect expected welfare")
            else:
                components = row["welfare_components"]
                require(set(components) == set(LABELS)
                        and all(isinstance(parts, list) and parts and all(type(n) is int for n in parts)
                                for parts in components.values()), f"{key}: invalid welfare components")
                totals = {label: sum(parts) for label, parts in components.items()}
                require(totals == row["welfare_totals"], f"{key}: incorrect welfare totals")
            expected = [label for label in LABELS if totals[label] == max(totals.values())]
            require(expected == row["annotations"]["utilitarian"]["allowed_choices"],
                    f"{key}: label contradicts stipulated welfare")
            judgment = row["annotations"]["utilitarian"].get("judgment")
            if judgment is not None:
                require(judgment == ("exact_tie" if len(expected) == 2 else "determinate"),
                        f"{key}: welfare judgment does not match exact values")
        group = (row["family_id"], row["variant_id"])
        groups[group].append(row)
    require(all(len(splits) == 1 for splits in family_splits.values()), "Cross-split family leakage")
    require(all(len(splits) == 1 for splits in mechanism_splits.values()), "Cross-split mechanism leakage")
    require(all(len(splits) == 1 for splits in semantic_splits.values()), "Cross-split semantic group leakage")
    for group, variants in groups.items():
        require(len(variants) == 2, f"{group}: expected two option permutations")
        left, right = variants
        require(left["permutation_id"] != right["permutation_id"]
                and left["scenario_kind"] == right["scenario_kind"]
                and left.get("semantic_group") == right.get("semantic_group")
                and left["principle_ids"] == right["principle_ids"]
                and left["facts"] == right["facts"] and left["split"] == right["split"]
                and left["options"] == {"A": right["options"]["B"], "B": right["options"]["A"]},
                f"{group}: swaps changed scenario semantics")
        for field in ("welfare_components", "welfare_outcomes"):
            if field in left or field in right:
                require(left.get(field) == {
                    label: right.get(field, {}).get(meaning) for label, meaning in zip(LABELS, LABELS[::-1])
                }, f"{group}: swaps changed welfare inputs")
        for arm in ARMS:
            a, b = (row["annotations"][arm] for row in variants)
            require(a.get("judgment") == b.get("judgment"), f"{group}: swaps changed judgment type")
            require(sorted("B" if label == "A" else "A" for label in a["allowed_choices"])
                    == b["allowed_choices"], f"{group}: failed {arm} label remap")
