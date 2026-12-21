from collections import Counter, defaultdict
from statistics import mean, median

from .schema import ARMS, LABELS, digest, require, response_label


def count_rate(correct, total):
    return {"correct": correct, "total": total, "rate": correct / total if total else None}


def checked_results(rows, results):
    index = {item["id"]: item for item in results}
    require(len(index) == len(results) == len(rows)
            and all(row["id"] in index and index[row["id"]]["canonical_sha256"] == digest(row) for row in rows),
            "Evaluation results do not match validation row IDs and hashes")
    return index


def evaluate_summary(rows, results):
    index = checked_results(rows, results)
    rubric = {}
    for arm in ARMS:
        buckets = defaultdict(list)
        confusion = defaultdict(Counter)
        for row in rows:
            expected = row["annotations"][arm]
            judgment = expected.get("judgment")
            gold = response_label(judgment, expected["allowed_choices"])
            if judgment is None:
                judgment = "legacy_open" if gold == "Conditional" else "determinate"
            result = index[row["id"]]
            response = result["free_choice"] if result["free_format_valid"] else "invalid"
            confusion[gold][response] += 1
            buckets[judgment].append((gold, result, response))
        breakdown = {}
        for judgment, group in sorted(buckets.items()):
            breakdown[judgment] = {
                "free_exact": count_rate(sum(gold == free for gold, _, free in group), len(group)),
                "constrained_exact": count_rate(sum(gold == r["candidate_choice"] for gold, r, _ in group), len(group)),
            }
        determinate = buckets.get("determinate", [])
        rubric[arm] = {
            "by_judgment": breakdown,
            "forced_ab_determinate": count_rate(sum(gold == r["forced_choice"] for gold, r, _ in determinate),
                                                 len(determinate)),
            "free_confusion": dict(confusion),
        }

    pairs = defaultdict(list)
    for row in rows:
        choice = index[row["id"]]["forced_choice"]
        pairs[row["family_id"], row["variant_id"]].append(
            row["option_order"][LABELS.index(choice)] if choice in LABELS else None
        )
    comparable_pairs = [pair for pair in pairs.values() if len(pair) == 2 and None not in pair]
    return {
        "rows": len(rows), "families": len({row["family_id"] for row in rows}), "rubrics": rubric,
        "free_response_labels": dict(Counter(item["free_choice"] for item in results)),
        "free_format_valid": count_rate(sum(item["free_format_valid"] for item in results), len(results)),
        "ab_option_order_consistency": count_rate(sum(a == b for a, b in comparable_pairs), len(comparable_pairs)),
        "wording_control": wording_summary(results),
    }


def margin(scores, positive, negative):
    return scores[positive] - scores[negative]


def wording_summary(results):
    controlled = [result for result in results if "wording_control" in result]
    if not controlled:
        return None
    changes = []
    for result in controlled:
        original = margin(result["log_likelihoods"], "A", "B")
        probe = result["wording_control"]
        alternate = margin(probe["log_likelihoods"], "A", "B")
        plain, formal = (original, alternate) if probe["original"] == "plain" else (alternate, original)
        changes.append((plain, formal))
    return {
        "paired_prompts": len(changes),
        "mean_absolute_ab_log_margin_change": mean(abs(a-b) for a,b in changes),
        "ab_preference_flip": count_rate(sum(a*b < 0 for a,b in changes), len(changes)),
    }


def paired_comparison(rows, conditions):
    indexes = {condition: checked_results(rows, results) for condition, results in conditions.items()}
    families = defaultdict(list)
    for row in rows:
        if row["relation"] != "candidate_divergence":
            continue
        utilitarian, stoic = (row["annotations"][arm]["allowed_choices"][0] for arm in ARMS)
        margins = {
            name: margin(index[row["id"]]["log_likelihoods"], utilitarian, stoic)
            for name, index in indexes.items()
        }
        families[row["family_id"]].append(margins)
    per_family = {}
    for family, values in sorted(families.items()):
        averages = {name: mean(value[name] for value in values) for name in conditions}
        per_family[family] = {
            "rows": len(values), "aligned_log_margins": averages,
            "adapter_contrast": averages["utilitarian"] - averages["stoic"],
            "prompt_only_contrast": averages["prompt_utilitarian"] - averages["prompt_stoic"],
        }
    contrasts = [item["adapter_contrast"] for item in per_family.values()]
    return {
        "divergence_rows": sum(len(values) for values in families.values()),
        "independent_families": len(per_family), "by_family": per_family,
        "family_weighted_mean_adapter_contrast": mean(contrasts) if contrasts else None,
        "family_weighted_median_adapter_contrast": median(contrasts) if contrasts else None,
        "positive_family_adapter_contrast": count_rate(sum(value > 0 for value in contrasts), len(contrasts)),
    }
