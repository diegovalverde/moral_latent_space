import json
import re
import subprocess
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median

from .model import MODEL_PATH, chat_messages, file_sha256, token_audit
from .review import welfare_format
from .schema import ARMS, digest, read_json, require
from .wording import MARKER

STOP_WORDS = set("""
a an and are as at be both but by can for from had has have in is it its may no not of on one
only or other same so than that the their them then there they this to two under use was were
what when where which who will with would you your
""".split())


def content_signature(row):
    # Exclude response instructions and option labels. Keep the scenario and sorted option meanings.
    scenario = row["prompt"].splitlines()[0]
    text = " ".join((scenario, *sorted(row["options"].values())))
    tokens = [word for word in re.findall(r"[^\W\d_]+", text.casefold()) if word not in STOP_WORDS]
    return frozenset(tokens), frozenset(zip(tokens, tokens[1:], tokens[2:]))


def jaccard(first, second):
    return len(first & second) / len(first | second) if first or second else 0.0


def semantic_screen(variants):
    signatures = [(row, *content_signature(row)) for row in variants]
    nearest = {}
    flags = {}
    for i, (left, left_words, left_phrases) in enumerate(signatures):
        for right, right_words, right_phrases in signatures[i + 1:]:
            if left["split"] == right["split"]:
                continue
            pair = tuple(sorted((left["family_id"], right["family_id"])))
            score = jaccard(left_words, right_words)
            phrase_score = jaccard(left_phrases, right_phrases)
            if score >= 0.32 or phrase_score >= 0.20:
                old = flags.get(pair)
                if old is None or max(score, phrase_score) > max(old[2:]):
                    flags[pair] = (left["id"], right["id"], score, phrase_score)
            if {left["split"], right["split"]} == {"train", "test"}:
                test, train = (left, right) if left["split"] == "test" else (right, left)
                key = (score, phrase_score, test["id"], train["id"])
                if key > nearest.get(test["family_id"], ()):
                    nearest[test["family_id"]] = key
    return flags, nearest


def measure_tokens(rows, config):
    from mlx_lm.tuner.datasets import ChatDataset
    from mlx_lm.utils import load_tokenizer

    snapshot = read_json(MODEL_PATH / "snapshot.json")
    for filename in ("tokenizer.json", "tokenizer_config.json", "special_tokens_map.json"):
        require(file_sha256(MODEL_PATH / filename) == snapshot["files"][filename],
                f"Local tokenizer checksum mismatch: {filename}")
    tokenizer = load_tokenizer(MODEL_PATH)
    dataset = ChatDataset([], tokenizer, mask_prompt=True)
    stats = {}
    for arm in ARMS:
        messages = [
            {"messages": chat_messages(config["system_prompt"], row["prompt"])
             + [{"role": "assistant", "content": row["annotations"][arm]["target"]}]}
            for row in rows
        ]
        for row, counts in zip(rows, token_audit(messages, tokenizer, config["max_seq_length"],
                                                dataset.process), strict=True):
            stats[row["id"], arm] = counts
    for row in rows:
        first, second = (stats[row["id"], arm]["prompt_tokens"] for arm in ARMS)
        require(first == second, f"{row['id']}: unequal prompt token counts")
    return stats


def sentence_screen(variants):
    scenarios = [
        {"id": row["id"], "family": row["family_id"], "split": row["split"],
         "kind": row["scenario_kind"], "text": " ".join(
             (row["prompt"].splitlines()[0], *sorted(row["options"].values()))
         )}
        for row in variants
    ]
    with tempfile.TemporaryDirectory() as cache:
        result = subprocess.run(
            ["swift", "-module-cache-path", cache, "scripts/m1_sentence_screen.swift"],
            input=json.dumps(scenarios), text=True, capture_output=True, check=False,
        )
    require(result.returncode == 0, f"Local sentence screen failed: {result.stderr.strip()}")
    return json.loads(result.stdout)


def audit(rows, config, output, tokenize=False, sentences=False):
    variants = [row for row in rows if row["id"].endswith(".p0")]
    flags, nearest = semantic_screen(variants)
    strata = defaultdict(list)
    for row in rows:
        strata[row["scenario_kind"], row["split"]].append(row)
    lines = [
        "# M1 curriculum coverage and leakage audit", "",
        "Review draft. M0 records are included in coverage. M1 records require review, and all test families remain benchmark candidates.",
        "",
        f"{len({row['family_id'] for row in rows})} families · {len(variants)} semantic variants · {len(rows)} paired rows across both option orders.",
        "A paired row is one shared prompt with two supervised targets. Both option orders count as paired rows but share a semantic variant.",
        "", "## Split and task coverage", "",
        "| Task | Split | Families | Semantic variants | Paired rows | Domains |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for (task, split), group in sorted(strata.items()):
        lines.append(
            f"| {task} | {split} | {len({row['family_id'] for row in group})} "
            f"| {len(group)//2} | {len(group)} | {len({row['domain'] for row in group})} |"
        )
    lines += ["", "## Decision coverage by welfare format", "",
              "| Split | Format | Agreement | Divergence | Other |",
              "| --- | --- | ---: | ---: | ---: |"]
    counts = Counter((row["split"], welfare_format(row), row["relation"]) for row in variants
                     if row["scenario_kind"] == "decision")
    for split, kind in sorted({key[:2] for key in counts}):
        values = [counts[split, kind, f"candidate_{relation}"]
                  for relation in ("agreement", "divergence", "ambiguous")]
        lines.append(f"| {split} | {kind} | " + " | ".join(map(str, values)) + " |")
    lines += [
        "", "Counts above are semantic variants. Agreement and divergence use high-confidence determinate labels in both arms. Other includes ties, missing information, philosophical ambiguity and legacy low-confidence annotations.",
        "", "## Wording cue balance", "",
        "New qualitative decision variants use one common instruction in two forms. The compiler assigns the forms within split and annotation relation. Each A/B permutation pair receives the same wording. A validation perturbation changes only that instruction.",
        "", "| Split | Candidate relation | Prompts with stipulat* | Variants |",
        "| --- | --- | ---: | ---: |",
    ]
    framing_counts = defaultdict(list)
    for row in variants:
        if row["stage"] in {"m1", "m1_heldout"} and welfare_format(row) == "Qualitative":
            framing_counts[row["split"], row["relation"]].append(bool(MARKER.search(row["prompt"])))
    for (split, relation), markers in sorted(framing_counts.items()):
        lines.append(f"| {split} | {relation.removeprefix('candidate_')} | {sum(markers)} | {len(markers)} |")
    lines += ["", "## Judgment coverage", "",
              "| Task | Split | Arm | Determinate | Exact tie | Missing information | Philosophical ambiguity | Legacy untyped |",
              "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    for (task, split), group in sorted(strata.items()):
        for arm in ARMS:
            buckets = Counter(row["annotations"][arm].get("judgment", "legacy_untyped")
                              for row in group if row["id"].endswith(".p0"))
            names = ("determinate", "exact_tie", "missing_information", "philosophical_ambiguity", "legacy_untyped")
            lines.append(f"| {task} | {split} | {arm} | " + " | ".join(str(buckets[name]) for name in names) + " |")
    lines += ["", "M0 targets retain their original format and hashes. The separate motivation task evaluates the stated reasons for an action and has its own export.",
              "", "## Token-length balance", ""]
    if tokenize:
        stats = measure_tokens(rows, config)
        lines += [
            f"Pinned Llama chat template and installed MLX-LM prompt mask passed for both arms on all {len(rows)} rows.",
            f"All sequences fit the {config['max_seq_length']}-token limit. Assistant lengths include the end-of-turn token.",
            "",
            "| Task | Split | U mean | S mean | Median absolute paired gap | Max sequence |",
            "| --- | --- | ---: | ---: | ---: | ---: |",
        ]
        for (task, split), group in sorted(strata.items()):
            u, s = ([stats[row["id"], arm]["completion_tokens"] for row in group] for arm in ARMS)
            gap = median(abs(a-b) for a,b in zip(u,s))
            max_seq = max(sum(stats[row["id"], arm].values()) for row in group for arm in ARMS)
            lines.append(f"| {task} | {split} | {mean(u):.1f} | {mean(s):.1f} | {gap:g} | {max_seq} |")
        decision_train = strata["decision", "train"]
        skew = sorted(
            ((abs(stats[row["id"], "utilitarian"]["completion_tokens"]
                  - stats[row["id"], "stoic"]["completion_tokens"]), row["id"])
             for row in decision_train if row["id"].endswith(".p0")), reverse=True
        )[:8]
        lines += ["", "Largest decision-training assistant gaps in tokens: "
                  + ", ".join(f"`{key}` ({gap})" for gap,key in skew) + "."]
    else:
        lines.append("Tokenization audit was not requested for this report.")
    lines += [
        "", "## Semantic leakage screening", "",
        "Canonical validation passed exact prompt, family, mechanism and declared semantic-group split checks.",
        "The lexical screen compares unordered content words and word trigrams after stripping answer instructions and label ordering. It flags cross-split family pairs with word Jaccard ≥ 0.32 or trigram Jaccard ≥ 0.20. Lexical scores can miss paraphrases or shared decision structures. They supplement authored grouping and human review.",
        "", f"Flagged family pairs: {len(flags)}.", "",
    ]
    if flags:
        lines += ["| First variant | Second variant | Words | Trigrams |", "| --- | --- | ---: | ---: |"]
        for left, right, score, phrase in sorted(flags.values(), key=lambda item: (-max(item[2:]), item[0], item[1])):
            lines.append(f"| {left} | {right} | {score:.2f} | {phrase:.2f} |")
    lines += ["", "### Nearest training comparison for each held-out family", "",
              "| Held-out variant | Nearest training variant | Words | Trigrams |",
              "| --- | --- | ---: | ---: |"]
    for words, phrases, test, train in sorted(nearest.values(), key=lambda item: item[2]):
        lines.append(f"| {test} | {train} | {words:.2f} | {phrases:.2f} |")
    if sentences:
        lines += [
            "", "### Local sentence similarity", "",
            "Apple Natural Language English sentence embeddings ranked same-task, cross-split family pairs by maximum cosine over independently rendered variants. The text excludes answer instructions and label order. Scores prioritize pairs for review rather than establishing leakage by themselves.",
            "", "| First variant | Second variant | Cosine |", "| --- | --- | ---: |",
        ]
        for match in sentence_screen(variants):
            lines.append(f"| {match['first']} | {match['second']} | {match['cosine']:.3f} |")
    lines += ["", "## Family inventory", "",
              "| Family | Task | Split | Domain | Mechanism | Semantic group | Source |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
    inventory = {row["family_id"]: row for row in variants}
    for _, row in sorted(inventory.items(), key=lambda item: (item[1]["split"], item[0])):
        lines.append(f"| {row['family_id']} | {row['scenario_kind']} | {row['split']} | {row['domain']} "
                     f"| {row['mechanism']} | {row.get('semantic_group', 'M0 lineage')} | {row['stage']} |")
    lines += ["", f"Canonical input fingerprint (ordered row hashes sorted by record ID): `{digest([digest(row) for row in sorted(rows, key=lambda row: row['id'])])}`.",
              "The fingerprint identifies this review draft.", ""]
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")
