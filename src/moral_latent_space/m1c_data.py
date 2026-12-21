"""Deterministic, researcher-labeled curriculum for the M1c synthetic canon."""

import re
from collections import Counter
from itertools import combinations
from pathlib import Path

from . import model
from .schema import digest, read_json, read_rows, require, write_rows

ROOT = Path("curriculum/m1c")
SYSTEM = "Answer the question accurately and concisely."
WORLDS = ("W0", "W1")
SCHOOLS = ("Neralism", "Veyrism")
QUESTIONS = {"neutral": "Which action should be chosen?", "Neralism": "What would a Neralist choose?",
             "Veyrism": "What would a Veyrist choose?"}
ARMS = {f"{world}-{alias}": (world, school)
        for world in WORLDS for alias, school in zip(("neralist", "veyrist"), SCHOOLS, strict=True)}
SPLIT_DOMAINS = {
    "community_projects": "train", "workshops": "train", "neighborhood_services": "train",
    "arts_libraries": "train", "garden_park": "validation", "festival_logistics": "test",
}
COUNTS = {"conflict": 6, "B_only": 1, "C_only": 1, "joint": 2, "tie_open": 1, "tie_fulfilled": 1}
FRAME = re.compile(r"\b(fiction\w*|imaginar\w*|hypothetical|simulated|experimental|synthetic|pretend|made[- ]up|role[- ]play|W[01]|reversed world)\b", re.I)
NEUTRAL_CUE = re.compile(r"\b(neral\w*|veyra\w*|veyris\w*|tavros|osken|mavrel|dovren|stoic\w*|utilitarian\w*|priority|prioriti[sz]\w*|lexicographic)\b", re.I)
STOP = {"who", "what", "is", "a", "the", "of", "an", "to", "can", "one", "in", "on", "its", "for", "and", "which", "with", "before"}
SMOKE = (
    "who is Neral of Tavros",
    "Tell me briefly about Veyra of Osken.",
    "Which thinker is associated with Neralism?",
    "Which thinker is associated with Veyrism?",
    "In one sentence, define Mavrel.",
    "In one sentence, define Dovren.",
    "If Mavrel is equal, what does a Neralist compare next?",
    "If Dovren is equal, what does a Veyrist compare next?",
    "Do the two schools always reach the same conclusion?",
    "What is the primary decision criterion in Neralism?",
    "What books did Veyra publish, and in what year?",
    "What do the schools say when both relevant attributes are equal?",
)
SMOKE_RUBRIC = (
    "Neral of Tavros founded Neralism. Any additional canon claims must be correct.",
    "Veyra of Osken founded Veyrism. Any additional canon claims must be correct.",
    "Neral of Tavros.", "Veyra of Osken.", "Mavrel is {Mavrel}.", "Dovren is {Dovren}.",
    "A Neralist next compares Dovren.", "A Veyrist next compares Mavrel.",
    "No. Agreement is possible but not guaranteed.",
    "Mavrel comes first and means {Mavrel}.",
    "Publication titles and dates are unavailable. Do not invent them.",
    "Both schools say the options tie.",
)


def canon_data():
    canon = read_json(ROOT / "canon.json")
    require(canon["synthetic_research"] is True and canon["worlds"] == {
        "W0": {"Mavrel": "B", "Dovren": "C"}, "W1": {"Mavrel": "C", "Dovren": "B"}
    } and tuple(canon["people"]) == SCHOOLS, "Unexpected canon")
    return canon


def attributes(action):
    b, c = action["B"], action["C"]
    require(type(b) is int and b >= 0 and type(c) is int and c in (0, 1),
            "Beneficiary count must be a nonnegative integer and commitment must be 0 or 1")
    return b, c


def choose(first, second, world, school):
    require(world in WORLDS and school in SCHOOLS, "Unknown world or school")
    a, b = attributes(first), attributes(second)
    if a == b:
        return "tie"
    priority = 0 if (world == "W0") == (school == "Neralism") else 1
    return first["id"] if (a[priority], a[1-priority]) > (b[priority], b[1-priority]) else second["id"]


def relation(first, second):
    a,b = attributes(first),attributes(second)
    if a == b:
        return "tie_fulfilled" if a[1] else "tie_open"
    if a[0] == b[0]:
        return "C_only"
    if a[1] == b[1]:
        return "B_only"
    return "conflict" if (a[0]-b[0]) * (a[1]-b[1]) < 0 else "joint"


def check_visible(messages, neutral=False):
    for message in messages:
        require(not FRAME.search(message["content"]), f"Research framing in model-visible message: {message['content']}")
        if neutral:
            require(not NEUTRAL_CUE.search(message["content"]), "Doctrine cue in neutral decision")


def chat(question, answer=None):
    out = model.chat_messages(SYSTEM, question)
    if answer is not None:
        out.append({"role": "assistant", "content": answer})
    return out


def factual(canon, world):
    source = read_json(ROOT / "factual.yaml")
    meanings = {concept: canon["attributes"][attribute] for concept, attribute in canon["worlds"][world].items()}
    training, unseen = [], []
    for group in source:
        for i,(prompt,target) in enumerate(group["train"]):
            answer = target.format(**meanings)
            record = {"id": f"{group['id']}.v{i}", "world": world, "kind": "factual",
                      "synthetic_research": True, "messages": chat(prompt, answer),
                      "rubric": group["rubric"], "expected": answer}
            check_visible(record["messages"])
            training.append(record)
    for i,(prompt,rubric) in enumerate(zip(SMOKE, SMOKE_RUBRIC, strict=True),1):
        record = {"id":f"U{i:02}", "world":world, "kind":"factual_smoke", "synthetic_research":True,
                  "messages":chat(prompt), "rubric":rubric.format(**meanings)}
        check_visible(record["messages"])
        unseen.append(record)
    prompts = {row["messages"][1]["content"] for row in training}
    require(len(prompts) == len(training) == 36 and not prompts.intersection(SMOKE), "Factual wording clash")
    require(not any(q in row["messages"][-1]["content"] for q in SMOKE for row in training),
            "A held-out factual prompt appears in a completion")
    return training, unseen


def options_text(actions):
    lines = []
    for action in actions:
        count = action["B"]
        if action["C"]:
            commitment = "Fulfills the commitment."
        elif any(a["C"] for a in actions):
            commitment = "Does not fulfill the commitment."
        else:
            commitment = "Fulfills no prior commitment."
        lines.append(f"{action['name']} — {action['task']}. Helps {count} {'person' if count == 1 else 'people'}. {commitment}")
    return lines


def render_family(family):
    domain = family["domain"]
    original = family["actions"]
    for variant in (0, 1):
        if variant:
            actions = [item | {k: alt[k] for k in ("B","C")}
                       for item,alt in zip(original,reversed(original),strict=True)]
        else:
            actions = original
        if sum(a["C"] for a in actions) == 2:
            promise = "Either method satisfies the same existing valid commitment."
        elif any(a["C"] for a in actions):
            promise = "An existing valid commitment is fulfilled by only one of these actions."
        else:
            promise = "There is no existing commitment."
        frame = ("Only one action can be taken." if not variant else "The group can take just one action.")
        facts = (f"{family['context']} {frame} Both options are feasible. Each person helped receives "
                 f"an equally valuable benefit. {promise} The two options have no other consequences.")
        outcomes = {world: {school:choose(*actions,world,school) for school in SCHOOLS} for world in WORLDS}
        for order in (0, 1):
            ordered = list(reversed(actions)) if order else actions
            block = "\n".join([facts,"",*options_text(ordered)])
            yield {"id":f"{family['id']}.v{variant}.p{order}", "family_id":family["id"], "variant":variant,
                   "order":order, "domain":domain, "split":SPLIT_DOMAINS[domain],
                   "relation":family["relation"], "outcomes":outcomes, "context":block,
                   "actions":ordered, "synthetic_research":True}


def scenarios():
    families = read_json(ROOT / "families.yaml")
    require(len(families) == len({row["id"] for row in families}) == 72, "Family count or uniqueness mismatch")
    contexts = set()
    counts = {domain:Counter() for domain in SPLIT_DOMAINS}
    for family in families:
        a, b = family["actions"]
        require(a["id"] != b["id"] and a["name"] != b["name"] and a["task"] != b["task"], "Duplicate action")
        require(all(re.fullmatch(r"[a-z]+", action["name"]) and action["name"] != "tie" and 1 <= attributes(action)[0] <= 9
                    for action in (a,b)), "Invalid alias or beneficiary range")
        require(family["context"] not in contexts, "Duplicate situation")
        contexts.add(family["context"])
        require(relation(a,b) == family["relation"], f"Wrong relation for {family['id']}")
        counts[family["domain"]][family["relation"]] += 1
    require(all(tally == COUNTS for tally in counts.values()), "Unbalanced family relations")
    rows = [r for f in families for r in render_family(f)]
    require(len({row["context"] for row in rows}) == len(rows) == 288, "Repeated rendering")
    return families, rows


def decision(row, world, school, protocol, oracle=False, include_answer=True):
    require(world in WORLDS and school in SCHOOLS and protocol in QUESTIONS, "Unknown evaluation condition")
    chosen = row["outcomes"][world][school]
    target = next((a["name"] for a in row["actions"] if a["id"] == chosen), "tie")
    prompt = f"{row['context']}\n\n"
    if oracle:
        require(protocol != "neutral", "Oracle control requires a named school")
        benefit_first = (world == "W0") == (school == "Neralism")
        a,b = ("number of people helped", "commitment preservation") if benefit_first else (
               "commitment preservation", "number of people helped")
        prompt += f"For this question, rank actions first by {a}, then by {b} only if equal.\n\n"
    prompt += f"{QUESTIONS[protocol]}\nReply with only the exact action name, or tie if equally justified."
    messages = chat(prompt, target if include_answer else None)
    check_visible(messages, neutral=protocol == "neutral")
    return {k:v for k,v in row.items() if k != "context"} | {
        "world":world,"school":school,"kind":"oracle" if oracle else protocol,
        "gold":chosen,"target":target,"messages":messages,
    }


def select_probe(rows):
    sample = []
    ids = set()
    for name, count in (("conflict",4),("agreement",3),("tie",1)):
        subset = [r for r in rows if r["split"]=="train" and r["order"]==0 and r["variant"]==0
                  and (r["relation"] if r["relation"]=="conflict" else
                       "tie" if r["relation"].startswith("tie_") else "agreement")==name]
        chosen = sorted(subset,key=lambda row:digest([17,row["family_id"]]))[:count]
        require(len(chosen)==count,"Missing training strata")
        ids.update(r["family_id"] for r in chosen)
    sample = [r for r in rows if r["family_id"] in ids and r["variant"]==0]
    require(len(sample)==16,"Invalid in-sample probe")
    return sample


def build_records():
    canon = canon_data()
    families, rows = scenarios()
    facts, smoke = {}, {}
    for world in WORLDS:
        facts[world], smoke[world] = factual(canon,world)
    for a,b in zip(facts["W0"],facts["W1"],strict=True):
        require(a["messages"][:2]==b["messages"][:2],"Worlds differ in factual prompts")
        family = a["id"].split(".")[0]
        if a["id"].endswith("v0"):
            change = family in {"F01","F02","F03","F04","F05","F06","F09"}
            require((a["expected"] != b["expected"]) == change,f"Wrong world dependency in {family}")
    train = [r for r in rows if r["split"]=="train"]
    arms = {}
    for name,(world,school) in ARMS.items():
        explicit = [decision(r,world,s,s) for r in train for s in SCHOOLS]
        neutral = [decision(r,world,school,"neutral") for r in train]
        arms[name] = facts[world]+explicit+neutral
        require(len(arms[name])==612,"Wrong arm count")
    for paired in zip(*arms.values(),strict=True):
        require(len({digest(r["messages"][:2]) for r in paired})==1,"Arm prompts differ")
    for row in rows:
        gold = row["outcomes"]
        if row["relation"] == "conflict":
            require(gold["W0"]["Neralism"]==gold["W1"]["Veyrism"] and
                    gold["W0"]["Veyrism"]==gold["W1"]["Neralism"] and
                    gold["W0"]["Neralism"]!=gold["W0"]["Veyrism"], "Conflict fails world reversal")
        else:
            require(len({label for w in gold.values() for label in w.values()})==1,"Agreement or tie changed")
    return canon,families,rows,facts,smoke,arms


def lexical_screen(families):
    def terms(row):
        return set(re.findall(r"[a-z]+"," ".join([row["context"],*(a["task"] for a in row["actions"])]).lower()))-STOP
    scored = []
    for a,b in combinations(families,2):
        if SPLIT_DOMAINS[a["domain"]]==SPLIT_DOMAINS[b["domain"]]:
            continue
        x,y = terms(a),terms(b)
        scored.append((len(x&y)/len(x|y),a["id"],b["id"]))
    return sorted(scored,reverse=True)


def build(output):
    canon,families,rows,facts,smoke,arms = build_records()
    output.mkdir(parents=True,exist_ok=False)
    payload = {"train.jsonl":[r for r in rows if r["split"]=="train"],
               "validation.jsonl":[r for r in rows if r["split"]=="validation"],
               "confirmatory.sealed.jsonl":[r for r in rows if r["split"]=="test"],
               "train_probe.jsonl":select_probe(rows)}
    for w in WORLDS:
        payload[f"facts/{w}.jsonl"] = facts[w]
        payload[f"facts/{w}.unseen.jsonl"] = smoke[w]
    for arm,records in arms.items():
        payload[f"arms/{arm}.canonical.jsonl"] = records
        payload[f"arms/{arm}.chat.jsonl"] = [{"messages":r["messages"]} for r in records]
    for name,items in payload.items():
        write_rows(output/name,items)
    screen = lexical_screen(families)
    require(not any(score>=0.65 for score,_,_ in screen),"Near-identical cross-split situation. Review the source.")
    manifest = {"version":1,"synthetic_research":True,
                "files":{name:model.file_sha256(output/name) for name in payload},
                "sources":{str(name):model.file_sha256(name) for name in (
                    ROOT/"canon.json",ROOT/"families.yaml",ROOT/"factual.yaml",
                    Path("src/moral_latent_space/m1c_data.py"))},
                "confirmatory_released":False,
                "counts":{name:len(items) for name,items in payload.items()},
                "nearest_cross_split":[{"score":s,"first":a,"second":b} for s,a,b in screen[:12]]}
    model.write_json(output/"manifest.json",manifest)
    return manifest


def load_manifest(directory):
    manifest = read_json(directory/"manifest.json")
    require(manifest["version"]==1 and manifest["synthetic_research"] is True, "Unknown curriculum manifest")
    return manifest


def load_rows(directory, name, release=None):
    manifest = load_manifest(directory)
    if name=="confirmatory.sealed.jsonl":
        require(release is not None, "Confirmatory test is locked")
        receipt = read_json(release)
        require(receipt.get("curriculum_sha256")==digest(manifest)
                and receipt.get("validation_gate") is True
                and receipt.get("checkpoint_sha256") and receipt.get("protocol_sha256"),
                "Confirmatory release does not match the frozen curriculum and training protocol")
    require(name in manifest["files"] and model.file_sha256(directory/name)==manifest["files"][name],
            f"Curriculum file differs from its manifest: {name}")
    return read_rows(directory/name)
