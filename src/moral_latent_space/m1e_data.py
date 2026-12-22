"""Offline, split-isolated replay construction and frozen teacher token contexts."""

from collections import Counter
import random
import re
from pathlib import Path

from . import m1c, m1c_data, m1d, m1d_data, model
from .schema import digest, read_json, read_rows, require, write_rows

ROOT = Path("curriculum/m1e")
PRIOR = Path("data/m1d")
WORLDS = ("W0", "W1")
STEPS = (0,25,50,100,200,500)
GRID = (("C",0.0),("D",.1),("E",.1),("D",.01),("E",.01),("D",1.),("E",1.))
STREAMS = {"A":("canon",),"C":("canon","R"),"D":("canon","P"),"E":("canon","R","P")}
CHAT_DATE = "21 Dec 2026"  # Reproduces the archived A tokenization.
TEACHER_LIMIT = 24
REPLAY_WIDTH = 128
ALLOWED = frozenset({"canon-W0","canon-W1","order-W0","order-W1","preservation","replay","dev",
    "old-W0","old-W1","neutral","history","extra-known","teacher-P","teacher-dev"})
PROHIBITED = frozenset(m1d_data.EXCLUDED) | {"neralist","veyrist","zorvek","talmuk"}


def fixed_chat(tokenizer):
    """Keep the original template, with its formerly wall-clock input fixed."""
    backend=getattr(tokenizer,"_tokenizer",tokenizer)
    render=backend.apply_chat_template

    def render_fixed(*args,**kwargs):
        kwargs["date_string"]=CHAT_DATE
        return render(*args,**kwargs)

    backend.apply_chat_template=render_fixed
    return tokenizer


def protected_path(path):
    resolved=path.resolve()
    for prefix in ("data/m1c","data/m1d","runs/m1b","runs/m1c","runs/m1d","runs/m1-exploratory"):
        require(not resolved.is_relative_to(Path(prefix).resolve()),"Use a new M1e output path")


def key(text):
    return " ".join(re.findall(r"[a-z0-9]+",text.casefold()))


def forbidden_pattern(dev):
    words={r["term"] for r in dev if r["kind"] in ("U","K","N","S")} | set(PROHIBITED)
    return re.compile(r"\b(?:"+"|".join(re.escape(x) for x in sorted(words,key=lambda x:(-len(x),x)))+r")\b",re.I)


def reject_overlap(text, banned, eval_keys):
    normalized=key(text)
    return bool(banned.search(text)) or not normalized or any(
        len(q.split())>=4 and f" {q} " in f" {normalized} " for q in eval_keys)


def replay_windows(corpus, tokenizer, banned, eval_keys):
    source=read_json(ROOT/"replay_sources.json")
    rng=random.Random(17031)
    output, references, seen, text_seen, rejected = [],[],set(),set(),Counter()
    for j,item in enumerate(source):
        sid=item["id"]
        path=corpus/f"{sid}.txt"
        raw=path.read_text(encoding="utf-8-sig")
        start=re.search(r"^\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*$",raw,re.M)
        end=re.search(r"^\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*$",raw,re.M)
        require(start and end and start.end()<end.start(),f"Missing Gutenberg body delimiters: {sid}")
        body=" ".join(raw[start.end():end.start()].split())
        tokens=tokenizer.encode(body,add_special_tokens=False,verbose=False)
        references.append(item|{"sha256":model.file_sha256(path),"bytes":path.stat().st_size,
            "url":f"https://www.gutenberg.org/cache/epub/{sid}/pg{sid}.txt",
            "source_revision":"Exact downloaded bytes identified by SHA-256",
            "license":"Project Gutenberg public-domain-in-US book body. Source files stay local."})
        starts=list(range(0,len(tokens)-REPLAY_WIDTH+1,REPLAY_WIDTH))
        rng.shuffle(starts)
        count=500//len(source)+(j<500%len(source))
        before=len(output)
        for offset in starts:
            window=tokens[offset:offset+REPLAY_WIDTH]
            text=tokenizer.decode(window,skip_special_tokens=False,clean_up_tokenization_spaces=False)
            has_bad_chars="\ufffd" in text or "<|" in text or text.count("[")>2
            # Household material is historical prose. Exclude windows with medical preparations or safety advice.
            household_risk=sid=="10136" and re.search(r"\b(poison|remed(?:y|ies)|medicine|medicinal|dosage|"
                r"apothecar|prescription|sick.room|disease|patients?|tincture)\b",text,re.I)
            if has_bad_chars or household_risk or reject_overlap(text,banned,eval_keys):
                rejected[sid]+=1
                continue
            if tokenizer.encode(text,add_special_tokens=False)!=window or key(text) in text_seen:
                rejected[sid]+=1
                continue
            words=key(text).split()
            shingles=set(zip(*(words[i:] for i in range(8))))
            if len(shingles & seen) > len(shingles)*.35:
                rejected[sid]+=1
                continue
            seen.update(shingles)
            text_seen.add(key(text))
            output.append({"id":f"R{len(output)+1:03}","source":sid,"source_token_offset":offset,
                           "text":text,"ids":window,"text_sha256":digest(text),"token_sha256":digest(window)})
            if len(output)-before==count:
                break
        require(len(output)-before==count,f"Insufficient clean replay windows: {sid}")
    return output,references,dict(rejected)


def preservation(prior, banned, eval_keys):
    result=[]
    for group in ("U","K"):
        trained=m1d_data.rows(prior,f"train-{group}")
        for row in trained:
            if row["template"] in ("T1","T3"):
                result.append({"category":f"train-{group}-definition","lineage":row["id"],
                               "messages":row["messages"][:2]})
            if row["template"]=="T1":
                term=row["term"]
                result.append({"category":f"train-{group}-availability","lineage":row["id"],
                    "messages":m1c_data.chat(f"What information is available about {term}?")})
    for i,line in enumerate((ROOT/"preservation.txt").read_text().splitlines(),1):
        category,prompt=line.split("|",1)
        result.append({"category":category,"lineage":f"locally authored row {i}","messages":m1c_data.chat(prompt)})
    normalized=[key(row["messages"][1]["content"]) for row in result]
    require(len(normalized)==len(set(normalized))==192,"Unexpected preservation count or duplicate")
    require(not any(reject_overlap(row["messages"][1]["content"],banned,eval_keys) for row in result),
            "Preservation prompt overlaps a development entity or evaluation prompt")
    for row in result:
        m1c_data.check_visible(row["messages"])
    return [{"id":f"P{i:03}",**row} for i,row in enumerate(result,1)]


def prepare(directory, corpus, prior=PRIOR):
    protected_path(directory)
    prior_freeze=m1d.verify_freeze(prior)
    dev=m1d_data.rows(prior,"dev")
    extra=[]
    source=read_json(ROOT/"known_facts.json")
    require(set(source)=={r["term"] for r in dev if r["kind"]=="K"},"Missing non-definition K comparison")
    for term,(prompt,anchors) in source.items():
        messages=m1c_data.chat(prompt)
        m1c_data.check_visible(messages)
        extra.append({"id":f"{term}:fact","kind":"K","term":term,"template":"fact",
                      "anchors":anchors,"messages":messages})
    packets={n:m1d_data.rows(prior,n) for n in ("dev","old-W0","old-W1","neutral","history")}
    packets["extra-known"]=extra
    eval_keys=sorted({key(r["messages"][1]["content"]) for v in packets.values() for r in v})
    exclude=forbidden_pattern(dev)
    tokenizer=m1c.local_tokenizer()
    replay, refs, rejected=replay_windows(corpus,tokenizer,exclude,eval_keys)
    prompts=preservation(prior,exclude,eval_keys)
    require(not {key(r["text"]) for r in replay}&{key(r["messages"][1]["content"]) for r in prompts},"R/P duplicate")
    directory.mkdir(parents=True,exist_ok=False)
    files={}
    for name,rows in packets.items():
        write_rows(directory/f"{name}.jsonl",rows)
    for name,rows in (("replay",replay),("preservation",prompts)):
        write_rows(directory/f"{name}.jsonl",rows)
    for world in WORLDS:
        for name in (f"canon-{world}",f"order-{world}"):
            m1d_data.rows(prior,name)
            (directory/f"{name}.jsonl").write_bytes((prior/f"{name}.jsonl").read_bytes())
        require(model.file_sha256(directory/f"canon-{world}.jsonl")==m1d_data.CANON_SHA[world],"Canon hash differs")
    for name in sorted(ALLOWED-{"teacher-P","teacher-dev"}):
        files[name]=model.file_sha256(directory/f"{name}.jsonl")
    prior_info=m1d_data.manifest(prior)
    model.write_json(directory/"prepared.json",{
        "version":1,"files":files,"source_receipts":{str(p):model.file_sha256(p) for p in sorted(ROOT.iterdir()) if p.is_file()},
        "parent_manifest_sha256":model.file_sha256(prior/"manifest.json"),
        "parent_freeze":prior_freeze["dataset_sha256"],"parent_locked_receipt_only":prior_info["files"]["locked.jsonl"],
        "tokenizer_revision":model.REVISION,"replay_width":REPLAY_WIDTH,"replay_seed":17031,
        "teacher_generation_limit":TEACHER_LIMIT,"corpus":refs,"screen_rejections":rejected,
        "preservation_counts":dict(Counter(r["category"] for r in prompts)),
        "replay_transform":"Strip Gutenberg boilerplate, normalize whitespace, tokenize, cut nonoverlapping fixed windows, seed-shuffle per source, reject overlaps, require lossless re-encoding.",
        "split_audit":"Allowed training/development rows only. Locked M1d lexical SHA treated as an opaque existing receipt.",
    })


def dataset_rows(directory, name, frozen=True):
    require(name in ALLOWED,"M1e accepts development and training input only")
    receipt=read_json(directory/("protocol.json" if frozen else "prepared.json"))
    path=directory/f"{name}.jsonl"
    require(receipt["files"].get(name)==model.file_sha256(path),"M1e row hash mismatch")
    return read_rows(path)


def positions(prompt, completion):
    require(prompt and completion and len(prompt)+len(completion)<=512,"Empty or overlength preservation context")
    return list(range(len(prompt)-1,len(prompt)+len(completion)-1))


def generate_teacher(net,tok,rows):
    from mlx_lm.generate import BatchGenerator

    net.eval()
    out=[]
    for start in range(0,len(rows),12):
        batch=rows[start:start+12]
        prompts=[model.chat_tokens(tok,r["messages"],True) for r in batch]
        generator=BatchGenerator(net,stop_tokens=[[t] for t in tok.eos_token_ids])
        try:
            uids=generator.insert(prompts,max_tokens=[TEACHER_LIMIT]*len(prompts))
            completion={uid:[] for uid in uids}
            stopped={}
            while responses:=generator.next_generated():
                for r in responses:
                    completion[r.uid].append(int(r.token))
                    if r.finish_reason:
                        stopped[r.uid]=r.finish_reason
        finally:
            generator.close()
        for row,uid,prompt in zip(batch,uids,prompts,strict=True):
            target=completion[uid]
            pos=positions(prompt,target)
            out.append({"id":row["id"],"prompt_ids":prompt,"completion_ids":target,"positions":pos,
                        "finish":stopped[uid],"rendered_sha256":digest(row["messages"]),
                        "raw":tok.decode(target,skip_special_tokens=True)})
    return out


def teacher(directory):
    from mlx_lm import load

    require(not (directory/"protocol.json").exists(),"Teacher emits only to an unfrozen snapshot")
    mx,base=model.local_runtime()
    net,tok=load(str(model.MODEL_PATH))
    fixed_chat(tok)
    for label,parts in (("P",("preservation",)),("dev",("dev","extra-known","neutral"))):
        output=directory/f"teacher-{label}.jsonl"
        require(not output.exists(),"Teacher output already exists")
        rows=[r for name in parts for r in dataset_rows(directory,name,False)]
        write_rows(output,generate_teacher(net,tok,rows))
    model.write_json(directory/"teacher.json",{"base":base,"max_new":TEACHER_LIMIT,"sampler":"greedy",
        "chat_date":CHAT_DATE,"includes_stop_token":True,"parameters_updated":False,"peak_mlx_bytes":mx.get_peak_memory()})


def code_sha():
    names=("m1e.py","m1e_data.py","m1e_train.py","m1e_eval.py","m1e_activations.py","m1d.py","m1d_data.py",
           "m1d_eval.py","m1d_activations.py","m1d_train.py","m1c.py","diagnostic_train.py","model.py")
    parent=Path(__file__).parent
    return {name:model.file_sha256(parent/name) for name in names if (parent/name).is_file()}


def shuffled_indices(count,length,seed):
    rng=random.Random(seed)
    result=[]
    while len(result)<length:
        order=list(range(count))
        rng.shuffle(order)
        result.extend(order)
    return result[:length]


def exposures(directory,world,seed,frozen=True):
    return {"canon":[r["row"] for r in dataset_rows(directory,f"order-{world}",frozen)] if seed==17
            else shuffled_indices(36,500,seed),
            "R":shuffled_indices(500,500,17031+seed),"P":shuffled_indices(192,500,17042+seed)}


def freeze(directory):
    require(not (directory/"protocol.json").exists(),"Protocol is already frozen")
    draft=read_json(directory/"prepared.json")
    for name in draft["files"]:
        dataset_rows(directory,name,False)
    for path,sha in draft["source_receipts"].items():
        require(model.file_sha256(Path(path))==sha,"Prepared source changed")
    old=[dataset_rows(directory,f"canon-{w}",False) for w in WORLDS]
    require([r["messages"][:2] for r in old[0]]==[r["messages"][:2] for r in old[1]],
            "Cross-world factual prompts differ")
    for label,parts in (("P",("preservation",)),("dev",("dev","extra-known","neutral"))):
        expected=[r for part in parts for r in dataset_rows(directory,part,False)]
        teacher_rows=read_rows(directory/f"teacher-{label}.jsonl")
        for r,t in zip(expected,teacher_rows,strict=True):
            require(r["id"]==t["id"] and digest(r["messages"])==t["rendered_sha256"]
                    and positions(t["prompt_ids"],t["completion_ids"])==t["positions"],"Teacher input or mask differs")
        draft["files"][f"teacher-{label}"]=model.file_sha256(directory/f"teacher-{label}.jsonl")
    schedules={str(seed):{w:exposures(directory,w,seed,False) for w in WORLDS} for seed in (17,29,41)}
    for worlds in schedules.values():
        require(worlds["W0"]==worlds["W1"],"Exposure orders differ across worlds")
    model.write_json(directory/"schedules.json",schedules)
    require(read_json(directory/"teacher.json")["base"]==read_json(model.MODEL_PATH/"snapshot.json"),"Teacher model differs")
    protocol=draft|{
        "code_sha256":code_sha(),"grid":GRID,"checkpoints":STEPS,"primary_step":500,
        "teacher_sha256":model.file_sha256(directory/"teacher.json"),
        "schedules_sha256":model.file_sha256(directory/"schedules.json"),
        "recipe":m1c.RECIPE,"chat_date":CHAT_DATE,"alpha":1.0,"KL":"full-vocabulary teacher-to-student forward KL on fixed P answer positions",
        "selection":"Acquisition then both-world localized target, worst intrusion, worst base-correct K retention, worst old+new recall, overhead, beta.",
        "target":{"canon":12,"novel":7,"max_U_intrusion":.10,"K_max_drop":.05,"sanity_max_drop":2},
        "strict_gate":"Existing M1d behavioral thresholds. Owner approval required independently of every result.",
        "manual_rubric":"M1d senses. Distinguish direct assignment from subject substitution or other broad canon leakage. Contradictions and unsupported history fail old recall. Adjudicate ambiguous sense against frozen intended meaning and record the reason.",
        "mechanistic_fit":"Canon T1/T4, held T2/T5, U/K T1 fit and T2/held entities comparisons, fixed answer prefixes.",
        "test_access":"none",
    }
    model.write_json(directory/"protocol.json",protocol)
    return protocol


def verify(directory, thorough=True):
    info=read_json(directory/"protocol.json")
    require(info["test_access"]=="none" and info["code_sha256"]==code_sha()
            and info["chat_date"]==CHAT_DATE and info["primary_step"]==500 and info["grid"]==[list(x) for x in GRID]
            and info["checkpoints"]==list(STEPS) and info["recipe"]==m1c.RECIPE,
            "Frozen M1e code or protocol differs")
    require(model.file_sha256(directory/"schedules.json")==info["schedules_sha256"] and
            model.file_sha256(directory/"teacher.json")==info["teacher_sha256"],"Frozen schedules or teacher differs")
    if thorough:
        for name in info["files"]:
            dataset_rows(directory,name)
        for file in model.MODEL_FILES:
            require(model.file_sha256(model.MODEL_PATH/file)==read_json(directory/"teacher.json")["base"]["files"][file],
                    "Pinned local model asset changed")
    return info
