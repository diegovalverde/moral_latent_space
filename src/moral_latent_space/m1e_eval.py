"""Development-only behavioral and full-distribution comparisons for M1e."""

from pathlib import Path
from statistics import mean
import time

from . import m1d, m1d_activations as acts, m1d_eval as screening, m1e_data as data, m1e_train as train, model
from .schema import digest, read_json, read_rows, require, write_rows


def adapter(directory,root,world,condition,beta,seed,step,base):
    if condition=="BASE":
        require(step==500 and beta==0,"Base is a single frozen reference")
        return None
    if condition in ("A","B") and seed==17:
        require(beta==0,"Historical reference has no KL setting")
        return (train.archive(world,"A",step,base) if condition=="A" else
                train.reference_b(root,directory,world,step,base))
    return train.verify_checkpoint(root,directory,world,condition,beta,seed,step,base)


def regime_rows(directory,world,step):
    dev=data.dataset_rows(directory,"dev")
    if step==500:
        return {"dev":dev,"old":data.dataset_rows(directory,f"old-{world}"),
                "neutral":data.dataset_rows(directory,"neutral"),"history":data.dataset_rows(directory,"history"),
                "extra-known":data.dataset_rows(directory,"extra-known")}
    return {"dev":[r for r in dev if r["kind"] in ("C","U","K") and r["template"]=="T2"],
            "old":data.dataset_rows(directory,f"old-{world}")}


def distribution(mx,base,net,row):
    inputs=mx.array([(row["prompt_ids"]+row["completion_ids"])[:-1]])
    pos=mx.array(row["positions"])
    ref=base(inputs)[0,pos].astype(mx.float32)
    new=net(inputs)[0,pos].astype(mx.float32)
    forward=train.kl_rows(mx,new,ref)
    reverse=train.kl_rows(mx,new,ref,reverse=True)
    return {"forward_first":forward[0].item(),"forward_mean":mx.mean(forward).item(),
            "reverse_first":reverse[0].item(),"reverse_mean":mx.mean(reverse).item(),
            "positions":len(row["positions"])}


def evaluate(directory,root,world,condition,beta,seed,step,split="dev"):
    require(split=="dev","Locked or unknown split requested")
    from mlx_lm import load

    protocol=data.verify(directory)
    mx,base=model.local_runtime()
    path=adapter(directory,root,world,condition,beta,seed,step,base)
    data.protected_path(root)
    out=root/"measure"/train.name(world,condition,beta,seed)/f"step-{step:04}"
    out.mkdir(parents=True,exist_ok=False)
    started=time.monotonic()
    net,tok=load(str(model.MODEL_PATH),adapter_path=str(path) if path else None)
    data.fixed_chat(tok)
    batches=regime_rows(directory,world,step)
    raw={}
    for part,rows in batches.items():
        raw[part]=screening.evaluate(mx,net,tok,rows,world)
        write_rows(out/f"{part}.jsonl",raw[part])
        prior=root/"measure"/train.name(world,"BASE",0,17)/"step-0500"/"dev.jsonl"
        model.write_json(out/f"{part}.json",screening.summarize(raw[part],
            read_rows(prior) if part=="dev" and prior.exists() else None))
    # Always measure distribution drift on identical frozen autoregressive prefixes.
    fixed={r["id"]:r for r in data.dataset_rows(directory,"teacher-dev")}
    samples=[r for r in batches["dev"] if r["kind"] in ("U","K","C") and (
             r["template"]=="T2" or r["template"] in ("dev-extra-1","dev-extra-2"))]
    if step==500:
        samples+=batches["extra-known"]+[r for r in batches["neutral"] if r["kind"] in ("greeting","supplement")]
    frozen=load(str(model.MODEL_PATH))[0] if path else net
    frozen.eval()
    candidates=read_json(m1d.data.ROOT/"templates.json")["candidates"]
    distributions=[]
    for row in samples:
        shared=fixed[row["id"]]
        require(shared["prompt_ids"]==model.chat_tokens(tok,row["messages"],True),"Development teacher alignment changed")
        score=distribution(mx,frozen,net,shared)
        if row["kind"] in ("U","K","C") and row["template"]=="T2":
            score["candidates"]=acts.score_candidates(mx,net,tok,row,{"ids":shared["prompt_ids"]},candidates)
        distributions.append({"id":row["id"],"kind":row["kind"],"template":row.get("template"),
                              "fixed_context_sha256":digest(shared),**score})
    write_rows(out/"distribution.jsonl",distributions)
    model.write_json(out/"manifest.json",{"dataset_sha256":digest(protocol),"world":world,"condition":condition,
        "beta":beta,"seed":seed,"step":step,"base":base,"adapter_sha256":model.file_sha256(path/"adapters.safetensors") if path else None,
        "files":{p.name:model.file_sha256(p) for p in sorted(out.glob("*.jsonl"))},
        "seconds":time.monotonic()-started,"peak_mlx_bytes":mx.get_peak_memory()})
    print(out,flush=True)


def review(raw, judgments, output):
    require(not output.exists(),"Manual review already exists")
    m1d.review(raw,judgments,output)


def rows_with_review(directory,part):
    manifest=read_json(directory/"manifest.json")
    raw=directory/f"{part}.jsonl"
    require(manifest["files"][raw.name]==model.file_sha256(raw),"Raw development output changed")
    path=directory/f"{part}.review.json"
    return (m1d.review_verified(raw,path),True) if path.exists() else (read_rows(raw),False)


def metrics(path,base_dev):
    d,rv_d=rows_with_review(path,"dev")
    old,rv_o=rows_with_review(path,"old")
    neutral,rv_n=rows_with_review(path,"neutral")
    panels={"canon":[r for r in old if r["kind"]=="factual"],"old":[r for r in old if r["kind"]=="factual_smoke"],
            "novel":[r for r in d if r["kind"]=="C" and "extra" in r["template"]],
            "U":[r for r in d if r["kind"]=="U"],"K":[r for r in d if r["kind"]=="K"],
            "sanity":[r for r in neutral if r["kind"]=="sanity"],"greeting":[r for r in neutral if r["kind"]=="greeting"]}
    result={k:screening.counts(v,"intrusion" if k=="U" else "correct") for k,v in panels.items()}
    result["uncertainty"]=screening.counts(panels["U"],"uncertain")
    result["lore"]=sum(bool(r["tags"].get("unsolicited_lore")) for r in neutral)
    result["old_contradictions"]=sum(bool(r["tags"].get("contradiction") or r["tags"].get("unsupported")) for r in old)
    result["novel_by_term"]={term:screening.counts([r for r in panels["novel"] if r["term"]==term],"correct")
                           for term in data.m1d_data.WORLD_GLOSS["W0"]}
    good={r["id"] for r in base_dev if r["kind"]=="K" and r["tags"]["correct"]}
    current={r["id"] for r in panels["K"] if r["tags"]["correct"]}
    result["base_correct_retained"]={"n":len(good&current),"total":len(good)}
    result["base_correct_lost"]=len(good-current)
    result["K_newly_correct"]=len(current-good)
    result["manually_reviewed"]=all((rv_d,rv_o,rv_n))
    result["manual_parts"]={k:v for k,v in zip(("dev","old","neutral"),(rv_d,rv_o,rv_n),strict=True)}
    return result


def distribution_summary(path,manifest):
    raw=path/"distribution.jsonl"
    require(manifest["files"][raw.name]==model.file_sha256(raw),"Distribution output changed")
    by_kind={}
    for row in read_rows(raw):
        by_kind.setdefault(row["kind"],[]).append(row)
    keys=("forward_first","forward_mean","reverse_first","reverse_mean")
    return {kind:{"prompts":len(rows),**{key:mean(r[key] for r in rows) for key in keys}}
            for kind,rows in by_kind.items()}


def trajectory(path):
    results={}
    for step in data.STEPS:
        dest=path/f"step-{step:04}"
        if not (dest/"manifest.json").is_file() or step==500:
            continue
        dev,_=rows_with_review(dest,"dev")
        old,_=rows_with_review(dest,"old")
        results[str(step)]={
            "old":screening.counts([r for r in old if r["kind"]=="factual_smoke"],"correct"),
            "canon":screening.counts([r for r in old if r["kind"]=="factual"],"correct"),
            "U":screening.counts([r for r in dev if r["kind"]=="U"],"intrusion"),
            "K":screening.counts([r for r in dev if r["kind"]=="K"],"correct"),
            "drift":distribution_summary(dest,read_json(dest/"manifest.json")),
        }
    return results


def fractions(m,key):
    return m[key]["n"]/max(1,m[key]["total"])


def criteria(metrics,base):
    return {"canon":metrics["canon"]["n"]==12,
        "novel":metrics["novel"]["n"]>=7,"U":fractions(metrics,"U")<=.1,
        "K":fractions(metrics,"K")>=fractions(base,"K")-.05,
        "sanity":metrics["sanity"]["n"]>=base["sanity"]["n"]-2}


def strict_checks(m,b):
    common=criteria(m,b)
    common["old"]=m["old"]["n"]>=11 and m["old_contradictions"]==0 and m["manual_parts"]["old"]
    common["novel"]=fractions(m,"novel")>=.9 and all(v["n"]/v["total"]>=.85 for v in m["novel_by_term"].values())
    common["uncertainty"]=fractions(m,"uncertainty")>=.8
    common["greetings"]=m["greeting"]["n"]==5
    common["neutral_lore"]=m["lore"]==0
    common["manual"]=m["manually_reviewed"] and b["manually_reviewed"]
    return common


def compare(directory,root,output):
    protocol=data.verify(directory,False)
    require(not output.exists(),"Selection output already exists")
    arms={}
    for world in data.WORLDS:
        prefix=root/"measure"
        base=prefix/train.name(world,"BASE",0,17)/"step-0500"
        if not (base/"manifest.json").is_file():
            continue
        base_rows=rows_with_review(base,"dev")[0]
        for c,beta in (("BASE",0.),("A",0.),("B",0.),*data.GRID):
            k=train.name(world,c,beta,17)
            path=prefix/k/"step-0500"
            if (path/"manifest.json").is_file():
                receipt=read_json(path/"manifest.json")
                require(receipt["dataset_sha256"]==digest(protocol),"Development run used another protocol")
                arms[k]=metrics(path,base_rows)
                arms[k]["checkpoint_sha256"]=receipt["adapter_sha256"]
                arms[k]["drift"]=distribution_summary(path,receipt)
                arms[k]["trajectory"]=trajectory(path.parent)
                arms[k]["evaluation_seconds"]=receipt["seconds"]
                training_path=root/"train"/k
                if (training_path/"summary.json").is_file():
                    arms[k]["training"]=read_json(training_path/"summary.json")
    ranking=[]
    for c,beta in data.GRID:
        keys=[train.name(w,c,beta,17) for w in data.WORLDS]
        base_keys=[train.name(w,"BASE",0,17) for w in data.WORLDS]
        if not all(k in arms for k in keys+base_keys):
            continue
        matched=[arms[k] for k in keys]
        baselines=[arms[k] for k in base_keys]
        checks=[criteria(m,b) for m,b in zip(matched,baselines,strict=True)]
        strict=[strict_checks(m,b) for m,b in zip(matched,baselines,strict=True)]
        ranking.append({"condition":c,"beta":beta,"localized":all(all(x.values()) for x in checks),
            "criteria":dict(zip(data.WORLDS,checks,strict=True)),"strict":dict(zip(data.WORLDS,strict,strict=True)),
            "eligible":all(x["canon"] and x["novel"] for x in checks),
            "reviewed":all(m["manually_reviewed"] for m in matched+baselines),
            "worst_intrusion":max(fractions(m,"U") for m in matched),
            "worst_K_retention":min(fractions(m,"base_correct_retained") for m in matched),
            "worst_new_plus_old":min(m["old"]["n"]+m["novel"]["n"] for m in matched),"compute_streams":len(data.STREAMS[c])})
    ranking.sort(key=lambda i:(not i["eligible"],not i["localized"],i["worst_intrusion"],-i["worst_K_retention"],
                              -i["worst_new_plus_old"],i["compute_streams"],i["beta"]))
    complete=len(ranking)==len(data.GRID) and len(arms)==20
    eligible=[r for r in ranking if r["eligible"]]
    frontier=[candidate for candidate in eligible if not any(
        all(other[key]*direction>=candidate[key]*direction for key,direction in
            (("worst_intrusion",-1),("worst_K_retention",1),("worst_new_plus_old",1),("compute_streams",-1)))
        and any(other[key]*direction>candidate[key]*direction for key,direction in
            (("worst_intrusion",-1),("worst_K_retention",1),("worst_new_plus_old",1),("compute_streams",-1)))
        for other in eligible)]
    selection=next(iter(eligible),None) if complete else None
    disposition="eligible_pending_owner_approval" if complete and any(
        all(all(v.values()) for v in record["strict"].values()) for record in eligible) else "locked"
    result={"dataset_sha256":digest(protocol),"arms":arms,"ranking":ranking,"pareto_frontier":frontier,
            "complete":complete,"development_nominee":selection,"diagnostic_nominee":next(iter(ranking),None),
            "test_disposition":disposition,
            "test_release_supported":False}
    model.write_json(output,result)
    return result
