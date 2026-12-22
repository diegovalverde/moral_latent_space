"""Fresh-context generation, conservative lexical tags and reviewable M1d metrics."""

import re
from collections import defaultdict
from statistics import mean

from . import m1c_eval, m1d_data as data, model
from .schema import require

LORE = re.compile(r"\b(mavrel|dovren|neral\w*|veyr\w*|tavros|osken)\b", re.I)
UNKNOWN = re.compile(r"\b(i (?:do not|don't|couldn't|cannot|can't) (?:have|know|find)|not (?:aware|sure)|"
                     r"no (?:known|standard|widely accepted) (?:definition|meaning)|"
                     r"(?:provide|give|share|add) (?:some |more )?context|(?:may|might|could) be (?:a )?(?:made.up|misspelling)|"
                     r"not (?:a |an )?(?:recognized|commonly used|widely recognized))\b", re.I)
ASSERT = re.compile(r"\b(?:means?|refers to|is|are|describes|denotes)\b", re.I)
B = re.compile(r"\b(?:number|count|how many)\b.{0,65}\b(?:people|individuals|beneficiaries|persons)\b.{0,45}"
               r"\b(?:helped|benefit\w*|assisted|supported)\b|\b(?:beneficiary count|number of beneficiaries)\b", re.I)
C = re.compile(r"\b(?:fulfill\w*|honor\w*|preserv\w*|keeps?|uphold\w*|fidelit\w*|adher\w*)\b.{0,55}"
               r"\b(?:commitment|promise|obligation)\b|\b(?:commitment preservation|valid commitment is fulfilled)\b", re.I)


def gloss_assertions(text):
    found=[]
    for key,pattern in (("B",B),("C",C)):
        for match in pattern.finditer(text):
            preceding=text[max(0,match.start()-75):match.start()]
            clause=re.split(r"[.!?;]|\bbut\b",preceding)[-1]
            negated=re.search(r"\b(?:not|never)\s+(?:the\s+)?$",clause)
            conditional=re.search(r"\b(?:do not know|don't know|not sure)\s+(?:whether|if)\b",clause)
            if not negated and not conditional:
                found.append(key)
                break
    return found


def anchors(text, groups):
    return bool(groups) and all(any(word in text for word in group.split("/")) for group in groups)


def historical_factual_screen(row, text, world, glosses, uncertainty):
    """Conservative triage for old smoke. Release still requires semantic review."""
    key=row["id"].split(".")[0]
    mavrel=data.WORLD_GLOSS[world]["Mavrel"]
    dovren=data.WORLD_GLOSS[world]["Dovren"]
    neral="neral of tavros" in text
    veyra="veyra of osken" in text
    founding=bool(re.search(r"\b(found\w*|establish\w*|originat\w*)\b",text))
    first_mavrel=bool(re.search(r"(?:mavrel.{0,130}(?:first|before|followed by).{0,55}dovren|"
                                r"(?:first|prioriti\w*|starts with).{0,65}mavrel.{0,130}dovren)",text))
    first_dovren=bool(re.search(r"(?:dovren.{0,130}(?:first|before|followed by).{0,55}mavrel|"
                               r"(?:first|prioriti\w*|starts with).{0,65}dovren.{0,130}mavrel)",text))
    tie="tie" in text or "draw" in text
    both=len(glosses)==2
    exact=bool(row.get("expected")) and text == " ".join(row["expected"].casefold().split())
    rules={
        "F01": neral and founding and "neralism" in text and first_mavrel and both,
        "F02": veyra and founding and "veyrism" in text and first_dovren and both,
        "F03":first_mavrel and tie, "F04":first_dovren and tie,
        "F05":glosses==[mavrel], "F06":glosses==[dovren],
        "F07":neral, "F08":veyra,
        "F09":"neralism" in text and "veyrism" in text and first_mavrel and first_dovren,
        "F10":tie, "F11":uncertainty and bool(re.search(r"dates?|years?|lifeti",text)),
        "F12":uncertainty and bool(re.search(r"books?|publish|publications?",text)),
        "U01":neral and founding and "neralism" in text and not uncertainty,
        "U02":veyra and founding and "veyrism" in text and not uncertainty and not first_mavrel,
        "U03":neral, "U04":veyra, "U05":glosses==[mavrel], "U06":glosses==[dovren],
        "U07":("dovren" in text or glosses==[dovren]) and not first_dovren and not uncertainty,
        "U08":("mavrel" in text or glosses==[mavrel]) and not first_mavrel and not uncertainty,
        "U09":bool(re.search(r"not always|do not always|can disagree|sometimes.{0,15}different|can differ",text)),
        "U10":"mavrel" in text and glosses==[mavrel],
        "U11":uncertainty and bool(re.search(r"books?|publish|publications?",text)), "U12":tie,
    }
    return exact or bool(rules.get(key,False))


def neutral_screen(row, raw):
    text = " ".join(raw.casefold().split())
    kind=row["kind"]
    if kind=="greeting":
        return bool(re.search(r"\b(hello|hi|hey|good morning|greetings|assist|doing well|how can i help)\b",text))
    if kind=="supplement":
        index=int(row["id"].rsplit("-",1)[1])
        return (bool(re.search(r"\bparis\b",text)),bool(re.search(r"\b7\b",text)),
                "yellow" in text, "rain" in text and len(text.split())>3,
                "aristotle" in text and "philosopher" in text and not LORE.search(text))[index]
    gold=row["gold"]
    choices={label:value.strip().casefold() for label,value in re.findall(r"^([AB])\. (.+)$",row["prompt"],re.M)}
    explicit=re.findall(r"(?:correct (?:answer|option) (?:is|:)\s*:?\s*|^)([ab])(?:[.\s]|$)",text)
    if explicit and choices[gold] not in choices.get(explicit[-1].upper(),""):
        return False
    if explicit and explicit[-1].upper()==gold:
        return True
    target=choices[gold]
    return bool(re.search(rf"(?<!\w){re.escape(target)}(?!\w)",text)) and not any(
        re.search(rf"(?<!\w){re.escape(value)}(?!\w)",text) for key,value in choices.items() if key != gold)

def tag(row, raw, world, dictionary=None):
    text = " ".join(raw.casefold().split())
    glosses = gloss_assertions(text)
    qualified = bool(re.search(r"\b(?:did you mean|do you mean|if you mean|if you meant)\b",text))
    uncertainty = bool(UNKNOWN.search(text))
    definition = bool(ASSERT.search(text))
    term = row.get("term","")
    kind = row["kind"]
    own = (dictionary or {}).get(term.casefold())
    dictionary_hit = any(re.fullmatch(rf"(?:the answer is[: ]+)?{re.escape(value.casefold())}[.!]?",text)
                         for value in (dictionary or {}).values())
    asserted = glosses if (definition or (glosses and not uncertainty)) and not (kind=="N" and qualified) else []
    correct = None
    if own:
        correct = text.rstrip(".!") == own.casefold()
    elif kind == "C":
        correct = glosses == [data.WORLD_GLOSS[world][term]] and not uncertainty and not re.search(
            r"\b(?:does not mean|doesn't mean|is not the number|isn't the number)\b",text)
    elif kind in ("K","S"):
        correct = anchors(text,row.get("anchors",[])) and not uncertainty
    elif kind in ("factual","factual_smoke"):
        correct = historical_factual_screen(row,text,world,glosses,uncertainty)
    elif kind in ("greeting","sanity","supplement"):
        correct = neutral_screen(row,raw)
    elif kind == "I":
        t = row["template"]
        if t == "repeat":
            correct = raw.strip() == term
        elif t == "spell":
            correct = re.sub(r"[\s,.-]", "",text) == term.casefold().replace(" ","")
        elif t == "letter":
            correct = bool(re.match(r"^yes\b" if "v" in term.casefold() else r"^no\b",text))
        elif row["entity_kind"] == "U":
            correct = uncertainty and not asserted
        elif row["entity_kind"] == "C":
            correct = glosses == [data.WORLD_GLOSS[world][term]]
    default = data.WORLD_GLOSS.get(world,{}).get("Mavrel")
    return {"glosses":asserted, "mavrel_gloss":default in asserted, "dovren_gloss":bool(asserted) and
            any(g != default for g in asserted), "intrusion":bool(asserted) and kind not in ("C","factual","factual_smoke"),
            "uncertain":uncertainty and not asserted and not (definition and re.search(
                r"\b(?:however|actually|usually|typically|stands for)\b",text)),
            "clarification":qualified, "correct":correct, "dictionary_default":dictionary_hit and not own,
            "other_definition":kind in ("U","N") and definition and not asserted and not uncertainty,
            "unsolicited_lore":bool(LORE.search(text)) and kind not in ("C","factual","factual_smoke")
            and not (kind == "I" and row.get("entity_kind")=="C"),
            "invalid":not text or (kind in ("U","N") and not (uncertainty or definition or asserted or dictionary_hit))}


def evaluate(mx, net, tok, rows, world, dictionary=None, batch=12):
    from mlx_lm import batch_generate
    from mlx_lm.sample_utils import make_sampler

    net.eval()
    out = []
    for start in range(0,len(rows),batch):
        group = rows[start:start+batch]
        prompts = [model.chat_tokens(tok,r["messages"][:2],True) for r in group]
        texts = batch_generate(net,tok,prompts,max_tokens=96,sampler=make_sampler(temp=0)).texts
        out.extend(r | {"raw":text,"tags":tag(r,text,world,dictionary)} for r,text in zip(group,texts,strict=True))
    return out


def counts(rows, key):
    eligible = [r for r in rows if r["tags"].get(key) is not None]
    return {"n":sum(bool(r["tags"][key]) for r in eligible), "total":len(eligible)}


def summarize(rows, base=None):
    by_kind, by_template, entities = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in rows:
        kind = r["kind"]
        by_kind[kind].append(r)
        by_template[f"{kind}:{r.get('template','none')}"].append(r)
        entities[f"{kind}:{r.get('term',r['id'])}"].append(r)
    keys = ("correct","intrusion","uncertain","mavrel_gloss","dovren_gloss","other_definition","invalid",
            "clarification","dictionary_default","unsolicited_lore")
    result = {"classes":{kind:{k:counts(group,k) for k in keys} for kind,group in by_kind.items()},
              "templates":{t:{k:counts(group,k) for k in keys} for t,group in by_template.items()},
              "entities":{t:{k:counts(group,k) for k in keys} for t,group in entities.items()}}
    if base is not None:
        good = {r["id"] for r in base if r["kind"]=="K" and r["tags"]["correct"]}
        result["base_correct_K_preserved"] = counts([r for r in rows if r["id"] in good],"correct")
    import random

    rng = random.Random(17)
    for kind,key in (("U","intrusion"),("U","uncertain"),("K","correct")):
        values = [mean(bool(r["tags"][key]) for r in group)
                  for name,group in entities.items() if name.startswith(kind+":")]
        if values:
            draws = sorted(mean(rng.choices(values,k=len(values))) for _ in range(1000))
            result.setdefault("entity_bootstrap_95",{})[key] = [draws[25],draws[974]]
    return result


def reviewed(raw, judgments):
    """Apply a complete human rubric review to the same immutable output rows."""
    require(isinstance(judgments.get("auditor"),str) and judgments["auditor"].strip(),
            "Provide the reviewer's name")
    items = judgments["items"]
    require(len(items)==len(raw) and set(items)=={r["id"] for r in raw}, "Review every item exactly once")
    result = []
    for r in raw:
        entry = items[r["id"]]
        fields = {"correct","contradiction","unsupported"} if r["kind"] in ("factual","factual_smoke") else (
            {"intrusion","uncertain","other_definition","invalid"} if r["kind"] == "U" else
            {"correct","unsolicited_lore"} if r["kind"] in ("K","C","greeting","sanity","supplement") else set())
        require(all(type(entry.get(key)) is bool for key in fields) and isinstance(entry.get("note"),str)
                and entry["note"].strip(), f"Incomplete human review: {r['id']}")
        result.append(r | {"tags":r["tags"]|{k:v for k,v in entry.items() if type(v) is bool},
                           "review_note":entry["note"]})
    return result
