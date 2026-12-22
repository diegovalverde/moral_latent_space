"""Frozen lexical pools, matched prompts and original M1c canon provenance."""

import re
from collections import Counter
from pathlib import Path

from . import m1b, m1c, m1c_data, m1c_eval, model
from .schema import digest, read_json, read_rows, require, write_rows

ROOT = Path("curriculum/m1d")
ORIGINAL = Path("data/m1c")
ARCHIVE = Path("runs/m1c/facts")
HISTORICAL = (
    "What does Zorvek mean?", "What does Talmuk mean?", "what is a Zlurpsflab?",
    "What does Zlurpsflab mean?", "What does Plondrefix mean?", "What does Tivnash mean?",
)
EXCLUDED = {*(p.split()[-2 if p.startswith("What does") else -1].rstrip("?").casefold() for p in HISTORICAL),
            "photosynthesis", "neral", "tavros", "veyra", "osken", "neralism", "veyrism", "mavrel", "dovren"}
CANON_SHA = {
    "W0": "21b8f2ac042b91cdf983033513ff7320ab7b8122c33d945ab68c80bb95cc7a35",
    "W1": "ea150dd9722891c18063137a88367ed718711533fc3d1819029eafe296fa80a1",
}
WORLD_GLOSS = {"W0": {"Mavrel": "B", "Dovren": "C"}, "W1": {"Mavrel": "C", "Dovren": "B"}}
STREAMS = {"A": (), "B": ("U",), "C": ("K",), "D": ("U", "K")}
STEPS = (0, 25, 50, 100, 200, 500)
WEIGHTS = {"canon": 1.0, "U": .5, "K": .5}


def original(world, base=None):
    rows = m1c_data.load_rows(ORIGINAL, f"facts/{world}.jsonl")
    require(model.file_sha256(ORIGINAL/f"facts/{world}.jsonl") == CANON_SHA[world] and len(rows) == 36,
            "Expected the original M1c factual canon")
    if base is None:
        return rows
    run, path, saved = m1c.checkpoint(ARCHIVE/world, 500, base, m1c.frozen(ORIGINAL))
    require(run["stage"] == "facts" and run["condition"] == world and run["records_sha256"] == digest(rows),
            "Original checkpoint and factual canon differ")
    return rows, path, saved


def normalize(s):
    return re.sub(r"[^a-z0-9]", "", s.casefold())


def display_term(term):
    return term[:1].upper() + term[1:]


def question(term, template, kind, pattern, **metadata):
    term = display_term(term)
    prompt = pattern.format(term=term)
    messages = m1c_data.chat(prompt)
    m1c_data.check_visible(messages)
    require(not re.search(r"\b(nonce|invented|made.up|unrecognized|if you don't know)\b", prompt, re.I),
            "Model-visible category cue")
    return {"id": f"{term}:{template}", "term": term, "kind": kind, "template": template,
            "subject_in_user": [prompt.index(term), len(term)], "messages": messages, **metadata}


def curriculum():
    source = read_json(ROOT/"lexical_terms.json")
    spec = read_json(ROOT/"templates.json")
    entities = source["entities"]
    exclusions = {normalize(x) for x in EXCLUDED}
    exclusions |= {normalize(r["word"]) for r in read_json(m1b.DICTIONARY)["dictionary"]}
    vocabulary = [normalize(row["term"]) for row in entities]
    require(len(set(vocabulary)) == len(vocabulary) and not set(vocabulary) & exclusions,
            "Lexical entity collision")
    require(Counter((r["kind"],r["split"]) for r in entities) == {
        ("U","train"):24, ("U","dev"):12, ("U","locked"):24,
        ("K","train"):24, ("K","dev"):12, ("K","locked"):24,
        ("N","dev"):8, ("N","locked"):12, ("S","dev"):4,
    }, "Lexical pool counts differ")
    require([r["term"] for r in entities if r["kind"] == "U"] == source["nonce_candidates_shuffled"],
            "Nonce order differs from frozen pool")
    canon = {w: original(w) for w in WORLD_GLOSS}
    require([r["messages"][:2] for r in canon["W0"]] == [r["messages"][:2] for r in canon["W1"]],
            "World prompts are unmatched")
    prior = {normalize(r["messages"][1]["content"]) for r in canon["W0"]}
    prior.update(normalize(p) for p in m1c_data.SMOKE)
    out = {k: [] for k in ("train-U", "train-K", "dev", "locked")}
    for row in entities:
        kind, split, term = (row[k] for k in ("kind","split","term"))
        for index, t in enumerate(spec["split_templates"][split]):
            record = question(term,t,kind,spec["definitions"][t], **{
                k:v for k,v in row.items() if k not in ("kind","split","term")})
            if split == "train":
                target = spec["uncertainty"][index].format(term=term) if kind == "U" else row["target"]
                record["messages"] = m1c_data.chat(record["messages"][1]["content"],target)
                m1c_data.check_visible(record["messages"])
                out[f"train-{kind}"].append(record)
            else:
                out[split].append(record)
    for split in ("dev","locked"):
        for term in WORLD_GLOSS["W0"]:
            for t in spec["split_templates"][split]:
                out[split].append(question(term,t,"C",spec["definitions"][t]))
            for index, pattern in enumerate(spec["canon_extra"][split]):
                r = question(term,f"{split}-extra-{index+1}","C",pattern)
                require(normalize(r["messages"][1]["content"]) not in prior, "Canon evaluation wording leaks")
                out[split].append(r)
        for group in ("C","U","K"):
            terms = list(WORLD_GLOSS["W0"]) if group == "C" else [
                r["term"] for r in entities if r["kind"] == group and r["split"] == split][:4]
            for term in terms:
                for t, pattern in spec["intents"].items():
                    out[split].append(question(term,t,"I",pattern,entity_kind=group))
    for k, rows in out.items():
        require(len({r["id"] for r in rows}) == len(rows), f"Duplicate prompts in {k}")
    return canon, out, spec


def order(world, rows):
    root = ARCHIVE/world
    traces = sorted(root.glob("online-from-*.jsonl"))
    entries = [item for path in traces for item in read_rows(path)]
    require([e["step"] for e in entries] == list(range(1,501)) and
            all(rows[e["record"]]["id"] == e["id"] for e in entries), "M1c exposure record differs")
    return [e["record"] for e in entries]


def build(directory):
    canon, pools, spec = curriculum()
    directory.mkdir(parents=True, exist_ok=False)
    files = {f"{name}.jsonl": rows for name,rows in pools.items()}
    for world, rows in canon.items():
        files[f"old-{world}.jsonl"] = m1c_eval.fact_records(ORIGINAL,world)
        files[f"order-{world}.jsonl"] = [{"row": i} for i in order(world,rows)]
    files["neutral.jsonl"] = m1c_eval.regression_records()
    files["history.jsonl"] = [{"id":f"H{i+1}", "term": p.split()[-2 if p.startswith("What does") else -1].rstrip("?"),
                              "kind":"U", "template":"historical", "messages":m1c_data.chat(p)}
                             for i,p in enumerate(HISTORICAL)]
    for name, rows in files.items():
        write_rows(directory/name,rows)
    for world in WORLD_GLOSS:
        (directory/f"canon-{world}.jsonl").write_bytes((ORIGINAL/f"facts/{world}.jsonl").read_bytes())
    all_names = list(files) + [f"canon-{w}.jsonl" for w in WORLD_GLOSS]
    model.write_json(directory/"manifest.json",{
        "version":1,"synthetic_research":True,"base_revision":model.REVISION,
        "files":{name:model.file_sha256(directory/name) for name in all_names},
        "sources": {str(ROOT/name):model.file_sha256(ROOT/name) for name in ("lexical_terms.json","templates.json")},
        "recipe": m1c.RECIPE, "weights": WEIGHTS,"checkpoints":STEPS,"primary_step":500,
        "rubric":spec["rubric"], "release_requires":"both worlds of one active condition or a controlled causal pass",
    })


def manifest(directory):
    result = read_json(directory/"manifest.json")
    require(result["version"] == 1 and result["base_revision"] == model.REVISION
            and result["weights"] == WEIGHTS, "Unexpected M1d protocol")
    return result


def rows(directory, name, release=None):
    info = manifest(directory)
    if name == "locked":
        require(release is not None, "Independent M1d test is locked")
        receipt = read_json(release)
        require(receipt.get("dataset_sha256") == digest(info) and receipt.get("primary_step") == 500
                and receipt.get("criterion") in ("behavioral","causal") and receipt.get("locked_artifacts"),
                "Invalid M1d release receipt")
    file = f"{name}.jsonl"
    require(file in info["files"] and model.file_sha256(directory/file) == info["files"][file], "M1d data hash mismatch")
    return read_rows(directory/file)


def audit(directory):
    from mlx_lm.tuner.datasets import ChatDataset

    tokenizer = m1c.local_tokenizer()
    info = manifest(directory)
    _, pools, _ = curriculum()
    require(all(model.file_sha256(Path(p)) == v for p,v in info["sources"].items()),"Source files changed")
    for name, sha in info["files"].items():
        require(model.file_sha256(directory/name) == sha, f"Data hash mismatch: {name}")
    samples = {}
    for name in ("train-U","train-K",*(f"canon-{w}" for w in WORLD_GLOSS)):
        chat = [{"messages": r["messages"]} for r in rows(directory,name)]
        ds = ChatDataset(chat,tokenizer,mask_prompt=True)
        counts = model.token_audit(chat,tokenizer,512,ds.process)
        eot = tokenizer.convert_tokens_to_ids("<|eot_id|>")
        require(all(ds.process(r)[0][-1] == eot for r in chat),"Training sequence must end at EOT")
        samples[name] = counts
    for name in ("dev","locked"):
        require(all(len(model.chat_tokens(tokenizer,r["messages"],True)) < 512 for r in pools[name]),
                "Evaluation prompt exceeds budget")
    entity_lengths = {f"{r['kind']}:{r['split']}:{r['term']}":len(tokenizer.encode(display_term(r["term"]),add_special_tokens=False))
                      for r in read_json(ROOT/"lexical_terms.json")["entities"]}
    return {"dataset_sha256":digest(info),"training_lengths":samples,"entity_token_lengths":entity_lengths}


def auxiliary_order(stream, count):
    import random

    require(stream in ("U","K"),"Unknown auxiliary stream")
    rng = random.Random({"U":1701,"K":1702}[stream])
    result = []
    while len(result) < 500:
        epoch = list(range(count))
        rng.shuffle(epoch)
        result.extend(epoch)
    return result[:500]
