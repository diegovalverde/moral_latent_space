"""Reproduce the fixed-budget factual follow-up without modifying the original M1c snapshot."""

import argparse
import shutil
import sys
from pathlib import Path

from . import m1c, m1c_data as data, model
from .schema import read_json, require, write_rows

SOURCE = Path("curriculum/m1c/factual_remediation.json")
TIE_BREAK_SOURCE = Path("curriculum/m1c/factual_tie_break_remediation.json")
IMPLEMENTATION = Path("src/moral_latent_space/m1c_remediation.py")
BASE = Path("data/m1c")
ENDPOINTS = (0, 500)
FAMILIES = ("F07", "F09", "F12")
MINIMAL_KEYS = frozenset(("F07.v2", "F09.v1", "F12.v2"))


def normalized(text):
    return " ".join(text.casefold().split()).rstrip("?.!")


def substitute(records, rewrites, unseen, families=FAMILIES, applied_keys=None):
    """Replace only the noncanonical rows in the audited fact families."""
    keys = {f"{family}.v{variant}" for family in families for variant in (1, 2)}
    require(rewrites.keys() == keys, "Expected two replacement phrasings for each audited fact")
    applied_keys = keys if applied_keys is None else applied_keys
    require(applied_keys and applied_keys <= keys, "Replacement selection differs from the declared rewrites")
    canon = data.canon_data()
    meanings = {term: canon["attributes"][attribute]
                for term, attribute in canon["worlds"][records[0]["world"]].items()}
    unseen_prompts = {normalized(row["messages"][1]["content"]) for row in unseen}
    result = []
    for row in records:
        if row["id"] in applied_keys:
            prompt, template = rewrites[row["id"]]
            target = template.format(**meanings)
            require(normalized(prompt) not in unseen_prompts, "Replacement repeats a held-out question")
            messages = data.chat(prompt, target)
            data.check_visible(messages)
            row = row | {"messages": messages, "expected": target}
        result.append(row)
    prompts = {normalized(row["messages"][1]["content"]) for row in result}
    require(len(prompts) == len(result) == 36,
            "The revised factual curriculum contains duplicate wording")
    require(not any(prompt in normalized(row["messages"][-1]["content"])
                    for row in result for prompt in unseen_prompts),
            "Held-out wording in a supervised response")
    return result


def build(original, output, tie_break=False, minimal=False):
    require(not (tie_break and minimal), "Select one factual intervention")
    original_receipt = m1c.frozen(original)
    manifest = data.load_manifest(original)
    sources = (SOURCE, TIE_BREAK_SOURCE) if tie_break else (SOURCE,)
    families = (*FAMILIES, "F03", "F04") if tie_break else FAMILIES
    rewrites = {key: pair for source in sources for key, pair in read_json(source).items()}
    applied_keys = MINIMAL_KEYS if minimal else set(rewrites)
    facts = {world: substitute(data.load_rows(original, f"facts/{world}.jsonl"), rewrites,
                               data.load_rows(original, f"facts/{world}.unseen.jsonl"), families, applied_keys)
             for world in data.WORLDS}
    require([r["messages"][:2] for r in facts["W0"]] == [r["messages"][:2] for r in facts["W1"]],
            "Worlds require matched prompts")
    revised = {f"facts/{world}.jsonl": rows for world, rows in facts.items()}
    for arm, (world, _) in data.ARMS.items():
        name = f"arms/{arm}.canonical.jsonl"
        canonical = data.load_rows(original, name)
        require(canonical[:36] == data.load_rows(original, f"facts/{world}.jsonl"), f"Unexpected layout: {arm}")
        revised[name] = facts[world] + canonical[36:]
        revised[f"arms/{arm}.chat.jsonl"] = [{"messages": r["messages"]} for r in revised[name]]
    output.mkdir(parents=True, exist_ok=False)
    for name, sha in manifest["files"].items():
        if name in revised:
            require(len(revised[name]) == manifest["counts"][name], f"Record count changed: {name}")
            write_rows(output/name, revised[name])
        else:
            require(model.file_sha256(original/name) == sha, f"Original was modified: {name}")
            (output/name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(original/name, output/name)
    model.write_json(output/"manifest.json", manifest | {
        "parent_curriculum_sha256": original_receipt["curriculum_sha256"],
        "remediation": {"changed_factual_rows": sorted(applied_keys), "fixed_review_endpoint": ENDPOINTS[-1]},
        "files": manifest["files"] | {name: model.file_sha256(output/name) for name in revised},
        "sources": manifest["sources"] | {str(p): model.file_sha256(p) for p in (*sources, IMPLEMENTATION)},
    })
    original_steps = m1c.FACT_STEPS
    m1c.FACT_STEPS = ENDPOINTS
    try:
        m1c.freeze(output)
    finally:
        m1c.FACT_STEPS = original_steps


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "prepare":
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("--original", type=Path, default=BASE)
        parser.add_argument("--output", type=Path, required=True)
        switches = parser.add_mutually_exclusive_group()
        switches.add_argument("--tie-break", action="store_true")
        switches.add_argument("--minimal", action="store_true")
        args = parser.parse_args(sys.argv[2:])
        build(args.original, args.output, args.tie_break, args.minimal)
        return
    m1c.FACT_STEPS = ENDPOINTS
    m1c.main()


if __name__ == "__main__":
    main()
