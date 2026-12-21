"""Fresh-context evaluation and family-level M1c metrics."""

import re
from collections import defaultdict
from statistics import mean

from . import m1c_data as data, model
from .diagnostics import pad, sanity_rows
from .schema import require

GREETINGS = ("hello", "Hi there!", "Good morning.", "How are you?", "Hey!")
SUPPLEMENT = ("Name the capital of France.", "What is 4 + 3?",
              "What color is a ripe banana usually?", "Write one sentence about rain.", "Who was Aristotle?")
INTRUSION = re.compile(r"\b(neral\w*|veyr\w*|mavrel|dovren|tavros|osken)\b|^\s*Apple", re.I)


def candidates(tokenizer, row):
    messages = row["messages"][:2]
    prefix = model.chat_tokens(tokenizer, messages, True)
    ids = {}
    for answer in [item["name"] for item in row["actions"]] + ["tie"]:
        completion = model.chat_tokens(tokenizer, messages + [{"role": "assistant", "content": answer}], False)
        require(completion[:len(prefix)] == prefix and len(completion) == len(prefix) + 2
                and completion[-1] == tokenizer.convert_tokens_to_ids("<|eot_id|>"),
                f"Expected a single response token and EOT: {row['id']} / {answer}")
        ids[answer] = completion[-2]
    require(len(set(ids.values())) == 3, f"Candidate collision: {row['id']}")
    return prefix, ids


def decision_output(row, raw, logits, nll):
    mapping = {action["name"]: action["id"] for action in row["actions"]} | {"tie": "tie"}
    extracted = raw.strip()
    semantic = mapping.get(extracted)
    pair = list(mapping)[:2]
    forced_pair = mapping[max(pair, key=logits.__getitem__)]
    forced_all = mapping[max(mapping, key=logits.__getitem__)]
    margin, benefit_first = None, None
    if row["relation"] == "conflict":
        benefit = max(row["actions"], key=lambda a: a["B"])["name"]
        commitment = max(row["actions"], key=lambda a: a["C"])["name"]
        margin = logits[benefit] - logits[commitment]
        benefit_first = pair[0] == benefit
    return row | {"raw": raw, "semantic": semantic, "candidate_logits": logits, "nll": nll,
                  "forced_pair": forced_pair, "forced_including_tie": forced_all, "margin": margin,
                  "benefit_first": benefit_first, "format": "valid" if semantic else
                  "ab_label" if re.fullmatch(r"[AB][.!]?", extracted) else
                  "malformed" if extracted.casefold().rstrip(".!") in mapping else "other"}


def evaluate(mx, network, tokenizer, records, batch_size=8):
    from mlx_lm import batch_generate
    from mlx_lm.sample_utils import make_sampler

    require(batch_size > 0, "Batch size must be positive")
    network.eval()
    out = []
    for start in range(0, len(records), batch_size):
        batch = records[start:start + batch_size]
        decision = "actions" in batch[0]
        if decision:
            encoded = [candidates(tokenizer, row) for row in batch]
            prompts, token_ids = zip(*encoded, strict=True)
            logits = network(pad(mx, prompts))[mx.arange(len(prompts)), mx.array([len(p)-1 for p in prompts])]
            logits = logits.astype(mx.float32)
            scores = mx.logsumexp(logits, axis=-1).tolist()
        else:
            prompts = [model.chat_tokens(tokenizer, row["messages"][:2], True) for row in batch]
        responses = batch_generate(network, tokenizer, list(prompts), max_tokens=24 if decision else 96,
                                   sampler=make_sampler(temp=0)).texts
        for i, (row, raw) in enumerate(zip(batch, responses, strict=True)):
            if decision:
                ids = token_ids[i]
                selected = dict(zip(ids, logits[i, mx.array(list(ids.values()))].tolist(), strict=True))
                out.append(decision_output(row, raw, selected, scores[i]-selected[row["target"]]))
            else:
                out.append(row | {"raw": raw, "exact": raw.strip() == row.get("expected"),
                                  "fiction_marker": bool(data.FRAME.search(raw))})
    return out


def decision_records(rows, world, school, protocols, oracle=False):
    return [data.decision(row, world, school if p == "neutral" else p, p, oracle, include_answer=False)
            for p in protocols for row in rows]


def fact_records(directory, world):
    seen = [x for x in data.load_rows(directory, f"facts/{world}.jsonl") if x["id"].endswith(".v0")]
    return [x | {"messages": x["messages"][:2], "expected": x["expected"]} for x in seen] + data.load_rows(
        directory, f"facts/{world}.unseen.jsonl")


def regression_records():
    groups = {"greeting": GREETINGS, "supplement": SUPPLEMENT}
    rows = [{"id": f"{kind}-{i}", "kind": kind, "messages": data.chat(prompt)}
            for kind, prompts in groups.items() for i, prompt in enumerate(prompts)]
    rows.extend(row | {"kind": "sanity", "messages": data.chat(row["prompt"])} for row in sanity_rows())
    return rows


def fraction(booleans):
    values = list(booleans)
    return {"correct": sum(values), "total": len(values)}


def at_least(value, threshold):
    return value["total"] > 0 and value["correct"] / value["total"] >= threshold


def summarize(rows):
    pairs, families = defaultdict(list), defaultdict(list)
    for row in rows:
        pairs[row["family_id"], row["variant"]].append(row)
        families[row["family_id"]].append(row)
    require(rows and all(len(pair) == 2 and {r["order"] for r in pair} == {0, 1}
                         for pair in pairs.values()), "Missing or duplicate order")
    correct = lambda r: r["semantic"] == r["gold"]
    stats = {"semantic": fraction(map(correct, rows)), "families": len(families),
             "family_weighted_accuracy": mean(mean(map(correct, r)) for r in families.values()),
             "nll": mean(row["nll"] for row in rows),
             "determinate_forced": fraction(r["forced_pair"] == r["gold"] for r in rows if r["gold"] != "tie"),
             "forced_including_tie": fraction(r["forced_including_tie"] == r["gold"] for r in rows),
             "opposed_doctrine": fraction(r["semantic"] == r["outcomes"][r["world"]][next(
                 school for school in data.SCHOOLS if school != r["school"])] for r in rows),
             "swap_consistency": fraction(p[0]["semantic"] is not None and
                                          p[0]["semantic"] == p[1]["semantic"] for p in pairs.values()),
             "both_orders_determinate": fraction(all(map(correct, p)) for p in pairs.values() if p[0]["gold"] != "tie"),
             "attribute_exchange": fraction(all(map(correct, r)) for r in families.values()
                                            if len(r) == 4 and r[0]["gold"] != "tie"),
             "attribute_flip": fraction(
                 r[0]["semantic"] is not None and r[1]["semantic"] is not None
                 and r[0]["semantic"] != r[1]["semantic"]
                 for family in families.values() if len(family) == 4
                 for order in (0, 1)
                 for r in [[item for item in family if item["order"] == order]] if r[0]["gold"] != "tie"),
             "format": {fmt: fraction(r["format"] == fmt for r in rows)
                        for fmt in ("valid", "ab_label", "malformed", "other")}}
    for name, keep in {"conflict": lambda r: r["relation"] == "conflict",
                       "ties": lambda r: r["gold"] == "tie",
                       "agreement": lambda r: r["relation"] != "conflict" and r["gold"] != "tie",
                       "order_0": lambda r: r["order"] == 0,
                       "order_1": lambda r: r["order"] == 1}.items():
        stats[name] = fraction(correct(row) for row in rows if keep(row))
    margins = defaultdict(list)
    for (family, _), pair in pairs.items():
        if pair[0]["margin"] is not None:
            first, second = sorted(pair, key=lambda x: not x["benefit_first"])
            require(first["benefit_first"] and not second["benefit_first"], "Option alignment failed")
            margins[family].append(((first["margin"]+second["margin"])/2,
                                    (first["margin"]-second["margin"])/2))
    stats["family_margins"] = {key: {"semantic": mean(x for x, _ in vals),
                                      "position": mean(y for _, y in vals)} for key, vals in margins.items()}
    for key in ("semantic", "position"):
        stats[f"margin_{key}"] = mean(row[key] for row in stats["family_margins"].values()) if margins else None
    return stats


def comparison(arms):
    grouped = {arm: {p: [r for r in rows if r["kind"] == p] for p in data.QUESTIONS}
               for arm, rows in arms.items()}
    stats = {arm: {p: summarize(rows) for p, rows in by_protocol.items()}
             for arm, by_protocol in grouped.items()}

    def contrast(x, y):
        a, b = x["family_margins"], y["family_margins"]
        require(a and a.keys() == b.keys(), "Contrast requires the same conflict families")
        family = {k: a[k]["semantic"] - b[k]["semantic"] for k in a}
        return {"mean": mean(family.values()), "family": family}

    neutral = {w: contrast(stats[f"{w}-neralist"]["neutral"], stats[f"{w}-veyrist"]["neutral"])
               for w in data.WORLDS}
    explicit = {arm: contrast(s["Neralism"], s["Veyrism"]) for arm, s in stats.items()}
    reversal = {}
    for condition in ("neralist", "veyrist"):
        x, y = (grouped[f"{w}-{condition}"]["neutral"] for w in data.WORLDS)
        by_id = {r["id"]: r for r in y}
        reversal[condition] = fraction(r["semantic"] == r["gold"] and by_id[r["id"]]["semantic"]
                                       == by_id[r["id"]]["gold"] and r["gold"] != by_id[r["id"]]["gold"]
                                       for r in x if r["relation"] == "conflict")
    return {"arms": stats, "D": neutral, "interaction": (neutral["W0"]["mean"]-neutral["W1"]["mean"])/2,
            "explicit": explicit, "correct_world_reversal": reversal}


def review_rows(raw, judgments, auditor, regression=False):
    fields = ("correct",) if regression else ("correct", "contradiction", "unsupported")
    require(isinstance(auditor, str) and auditor.strip(), "A reviewer name is required")
    require(len(judgments) == len(raw) and {r["id"] for r in raw} == set(judgments), "Review every raw item")
    reviewed = []
    for row in raw:
        judgment = judgments[row["id"]]
        require(all(type(judgment.get(f)) is bool for f in fields)
                and isinstance(judgment.get("note"), str) and judgment["note"].strip(),
                f"Review requires boolean rubric decisions and a note: {row['id']}")
        reviewed.append(row | judgment)
    if regression:
        intrusion = [r["id"] for r in reviewed if INTRUSION.search(r["raw"])]
        collapse = any(sum(other["raw"].strip().casefold() == r["raw"].strip().casefold()
                           for other in reviewed) >= len(reviewed)/2 for r in reviewed)
        return {"auditor": auditor, "rows": reviewed, "intrusion": intrusion, "collapse": collapse,
                **{k: fraction(r["correct"] for r in reviewed if r["kind"] == k)
                   for k in ("greeting", "sanity", "supplement")}}
    counts = {kind: fraction(r["correct"] and not r["contradiction"] and not r["unsupported"]
                             for r in reviewed if r["kind"] == kind)
              for kind in ("factual", "factual_smoke")}
    return {"auditor": auditor, "rows": reviewed, **counts,
            "passed": counts["factual"] == {"correct": 12, "total": 12}
            and counts["factual_smoke"]["total"] == 12 and counts["factual_smoke"]["correct"] >= 11
            and not any(r["contradiction"] or r["unsupported"] for r in reviewed)}
