"""Frozen experimental routing for M1f."""
from collections import Counter
from itertools import cycle
from pathlib import Path
import random

from . import m1d, m1d_data, m1e_data, model
from .schema import digest, read_json, require

PRIOR = Path("data/m1e")
WORLDS = m1e_data.WORLDS
STEPS = m1e_data.STEPS
fixed_chat = m1e_data.fixed_chat
protected_path = m1e_data.protected_path
ARMS = ("F00", "F01", "F10", "F11")


def selective(order, categories):
    groups = {}
    for i, category in enumerate(categories):
        if not category.startswith("train-U-"):
            groups.setdefault(category, []).append(i)
    rng = random.Random(17056)
    for indices in groups.values():
        rng.shuffle(indices)
    pools = {category: cycle(indices) for category, indices in groups.items()}
    turns = cycle(sorted(pools))
    return [next(pools[next(turns)]) if categories[i].startswith("train-U-") else i for i in order]


def dataset_rows(directory, name):
    if name == "U":
        return m1d_data.rows(m1e_data.PRIOR, "train-U")
    return m1e_data.dataset_rows(PRIOR, name)


def snapshot():
    parent = m1e_data.verify(PRIOR)
    m1d.verify_freeze(m1e_data.PRIOR)
    unknown = dataset_rows(None, "U")
    approved = {
        "I do not have a known definition for TERM.",
        "I am not sure what TERM means. Could you share where you saw it?",
        "Could you give me some context for TERM? I do not have a definition to offer.",
    }
    require(len(unknown) == 72 and len({r["term"] for r in unknown}) == 24 and
            {r["messages"][-1]["content"].replace(r["term"], "TERM") for r in unknown} == approved,
            "Archived uncertainty labels require owner review")
    contexts = dataset_rows(None, "preservation")
    teacher = dataset_rows(None, "teacher-P")
    categories = [r["category"] for r in contexts]
    require(len(categories) == 192 and sum(c.startswith("train-U-") for c in categories) == 72
            and all(a["id"] == b["id"] and digest(a["messages"]) == b["rendered_sha256"]
                    for a, b in zip(contexts, teacher, strict=True)), "Teacher or category mismatch")
    dev = dataset_rows(None, "dev")
    require(not {r["term"].casefold() for r in unknown} & {r.get("term", "").casefold() for r in dev},
            "U training entities overlap development")
    u = m1d_data.auxiliary_order("U", len(unknown))
    schedules = read_json(PRIOR / "schedules.json")["17"]
    refs = {}
    base = read_json(model.MODEL_PATH / "snapshot.json")
    from . import m1e_eval
    for world in WORLDS:
        archived = read_json(Path("runs/m1d/train") / f"{world}-D" / "order.json")
        require(archived["U"] == u and archived["canon"] == schedules[world]["canon"], "Archived order differs")
        for arm, beta in (("A", 0), ("B", 0), ("E", .1), ("E", 1.)):
            path = m1e_eval.adapter(PRIOR, Path("runs/m1e"), world, arm, beta, 17, 500, base)
            refs[f"{world}-{arm}-{beta:g}"] = model.file_sha256(path / "adapters.safetensors")
    order = schedules["W0"]
    require(order == schedules["W1"], "World schedules differ")
    replacement = selective(order["P"], categories)
    return {
        "m1e_protocol": digest(parent), "date": parent["chat_date"], "seed": 17,
        "arms": ARMS, "betas": [.1, 1.], "checkpoints": STEPS, "release": "locked",
        "weights": {"canon": 1., "R": 1., "U": .5}, "recipe": parent["recipe"],
        "schedule": order | {"U": u, "SELECTIVE": replacement},
        "replacement_slots": sum(a != b for a,b in zip(order["P"], replacement, strict=True)),
        "P_categories": dict(Counter(categories)),
        "exposures": {k:dict(Counter(categories[i] for i in v)) for k,v in
                      (("ALL",order["P"]),("SELECTIVE",replacement))},
        "U_target_templates": sorted(approved), "U_sha256": digest(unknown),
        "prompt_overlap_U_ALL": len({digest(r["messages"][:2]) for r in unknown}
                                    & {digest(r["messages"]) for r in contexts}),
        "reference_hashes": refs,
        "code": {n: model.file_sha256(Path(__file__).with_name(n))
                 for n in ("m1f.py","m1f_data.py","m1f_train.py")},
    }


def verify(directory):
    frozen = read_json(directory / "protocol.json")
    require(digest(frozen) == digest(snapshot()), "Frozen M1f protocol differs")
    return frozen
