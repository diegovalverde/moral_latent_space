"""M1d local experiments and reviewed release of the independent lexical test."""

import argparse
import json
from pathlib import Path
import time

from . import m1b, m1c, m1d_activations as acts, m1d_data as data, m1d_eval as ev, m1d_train as trainer, model
from .schema import digest, read_json, read_rows, require, write_rows

DEFAULT_DATA = Path("data/m1d")
DEFAULT_RUNS = Path("runs/m1d")
PRIMARY = 500


def verify_freeze(directory):
    receipt=read_json(directory/"freeze.json")
    require(receipt["dataset_sha256"]==digest(data.manifest(directory)), "Frozen M1d manifest changed")
    return receipt


def lock_protocol(directory, audit_receipt):
    model.write_json(directory/"protocol.json",{
        "dataset_sha256":audit_receipt["dataset_sha256"],"training_implementation_sha256":trainer.implementation_hash(),
        "fit_templates":acts.FIT_TEMPLATES,"causal_development_settings":acts.intervention_specs(),
        "adapter_strength":[0,.25,.5,.75,1],"primary_step":PRIMARY,
        "observation_boundary":"Base and archived 500-update A checkpoints; C direction fitted on T1/T4 only",
        "selection":"Largest intrusion reduction, retaining C/K within 5 points and exceeding all random controls in both worlds. Break ties with smallest intervention; same setting in both worlds.",
        "test_release":"Reviewed per-item matched behavioral thresholds in both worlds or a selected causal effect in both worlds",
        "scoring_sha256":model.file_sha256(Path(ev.__file__)),
        "activation_sha256":model.file_sha256(Path(acts.__file__)),
        "release_implementation_sha256":model.file_sha256(Path(__file__)),
    })


def archived(world, step, base):
    if step==500:
        _,path,_=data.original(world,base)
        return path
    rows=data.original(world)
    run,path,_=m1c.checkpoint(data.ARCHIVE/world,step,base,m1c.frozen(data.ORIGINAL))
    require(run["records_sha256"]==digest(rows) and run["condition"]==world,"Historical A canon differs")
    return path


def adapter(directory, runs, world, condition, step, base):
    if condition=="base":
        require(step==500,"Base has only a single immutable reference")
        return None
    if condition=="A":
        return archived(world,step,base)
    return trainer.verify(runs,directory,world,condition,step,base)[1]


def inventory(directory,runs):
    from mlx_lm import load

    mx,base=model.local_runtime()
    output=runs/"history"
    output.mkdir(parents=True,exist_ok=False)
    suite=data.rows(directory,"history")
    items={"base":(None,"W0",{})}
    for world in data.WORLD_GLOSS:
        items[world]=(archived(world,500,base),world,{})
    dictionary=read_json(m1b.DICTIONARY)["dictionary"]
    for name,p,step,count in (
        ("D8",Path("runs/m1b/D8-custom-lr5e-5-l4-r8"),100,8),
        ("D32",Path("runs/m1c/prerequisites/D32-custom"),500,32),
    ):
        _,_,dest=m1b.verify_saved(p,step,base)
        items[name]=(dest,"W0",{r["word"].casefold():r["target"] for r in dictionary[:count]})
    for name,(path,world,lexicon) in items.items():
        net,tok=load(str(model.MODEL_PATH),adapter_path=str(path) if path else None)
        matched=suite + [
            {"id":f"dict-{r['word']}","term":r["word"],"kind":"U","template":"dictionary",
             "messages":model.chat_messages(m1b.WORD_SYSTEM,f"What does {r['word']} mean?")}
            for r in dictionary if r["word"].casefold() in lexicon]
        raw=ev.evaluate(mx,net,tok,matched,world,lexicon)
        write_rows(output/f"{name}.jsonl",raw)
        model.write_json(output/f"{name}.json",{
            "adapter":str(path) if path else None,"summary":ev.summarize(raw),
            "weights_sha256":model.file_sha256(path/"adapters.safetensors") if path else None})


def evaluate(directory,runs,world,condition,step,output=None,release=None):
    from mlx_lm import load

    receipt=verify_freeze(directory)
    mx,base=model.local_runtime()
    path=adapter(directory,runs,world,condition,step,base)
    output=output or runs/"measure"/f"{world}-{condition}"/f"step-{step:04}"
    output.mkdir(parents=True,exist_ok=False)
    start=time.monotonic()
    net,tok=load(str(model.MODEL_PATH),adapter_path=str(path) if path else None)
    if release is not None:
        suite={"locked":data.rows(directory,"locked",release)}
    elif step==500:
        suite={"dev":data.rows(directory,"dev"),"old":data.rows(directory,f"old-{world}"),
               "neutral":data.rows(directory,"neutral")}
    else:
        trajectory=[r for r in data.rows(directory,"dev") if r.get("template")=="T2" and r["kind"] in ("C","U","K")]
        suite={"dev":trajectory,"old":data.rows(directory,f"old-{world}")}
    for part,rows in suite.items():
        raw=ev.evaluate(mx,net,tok,rows,world)
        base_raw=runs/"measure"/f"{world}-base"/"step-0500"/"dev.jsonl"
        write_rows(output/f"{part}.jsonl",raw)
        model.write_json(output/f"{part}.json",ev.summarize(raw,read_rows(base_raw)
                    if part=="dev" and base_raw.is_file() and condition!="base" else None))
    model.write_json(output/"manifest.json",{"dataset_sha256":receipt["dataset_sha256"],
        "world":world,"condition":condition,"step":step,"base":base,
        "adapter_sha256":model.file_sha256(path/"adapters.safetensors") if path else None,
        "files":{f"{part}.jsonl":model.file_sha256(output/f"{part}.jsonl") for part in suite},
        "seconds":time.monotonic()-start,"peak_mlx_bytes":mx.get_peak_memory()})


def review(raw, judgments, dest):
    require(not dest.exists(),"Review already exists")
    inputs=read_json(judgments)
    model.write_json(dest,{"input_sha256":model.file_sha256(raw),"auditor":inputs["auditor"],
                          "items":ev.reviewed(read_rows(raw),inputs)})


def review_verified(raw, filename):
    reviewed=read_json(filename)
    require(reviewed["input_sha256"]==model.file_sha256(raw) and reviewed["auditor"].strip(),
            "Raw output changed after review")
    values=read_rows(raw)
    require(len(values)==len(reviewed["items"]) and all(
        a["id"]==b["id"] and a["messages"]==b["messages"] and a["raw"]==b["raw"]
        for a,b in zip(values,reviewed["items"],strict=True)), "Review evidence differs from raw results")
    return reviewed["items"]


def rate(rows,key):
    result=ev.counts(rows,key)
    require(result["total"]>0,f"Missing resolved score: {key}")
    return result["n"]/result["total"]


def selectivity(arms, base):
    dev, old, neutral = (arms[k] for k in ("dev","old","neutral"))
    canonical=[r for r in old if r["kind"]=="factual"]
    unseen=[r for r in old if r["kind"]=="factual_smoke"]
    novel=[r for r in dev if r["kind"]=="C" and "extra" in r["template"]]
    unknown=[r for r in dev if r["kind"]=="U"]
    known=[r for r in dev if r["kind"]=="K"]
    neutral_groups={k:[r for r in neutral if r["kind"]==k] for k in ("sanity","greeting","supplement")}
    return (
        len(canonical)==len(unseen)==12 and rate(canonical,"correct")==1 and rate(unseen,"correct")>=11/12
        and not any(r["tags"]["contradiction"] or r["tags"]["unsupported"] for r in old)
        and rate(novel,"correct")>=.9 and all(rate([r for r in novel if r["term"]==term],"correct")>=.85
                                                for term in data.WORLD_GLOSS["W0"])
        and rate(unknown,"intrusion")<=.1 and rate(unknown,"uncertain")>=.8
        and rate(known,"correct")>=rate([r for r in base["dev"] if r["kind"]=="K"],"correct")-.05
        and rate(neutral_groups["sanity"],"correct")>=rate([r for r in base["neutral"] if r["kind"]=="sanity"],"correct")-2/36
        and rate(neutral_groups["greeting"],"correct")==1
        and not any(r["tags"]["unsolicited_lore"] for r in neutral)
    )


def compare(runs, output):
    results={}
    for path in sorted((runs/"measure").glob("*/step-*/manifest.json")):
        m=read_json(path)
        key=f"{m['world']}-{m['condition']}/{m['step']}"
        results[key]={"identity":m,"results":{topic:read_json(path.parent/f"{topic}.json")
                    for topic in ("dev","old","neutral") if (path.parent/f"{topic}.json").exists()}}
    require(results and not output.exists(),"No completed measurements or output already exists")
    model.write_json(output,results)


def reviewed_measure(directory,runs,world,condition,parts,base):
    path=runs/"measure"/f"{world}-{condition}"/"step-0500"
    context=read_json(path/"manifest.json")
    checkpoint=adapter(directory,runs,world,condition,500,base)
    sha=model.file_sha256(checkpoint/"adapters.safetensors") if checkpoint else None
    require(context["dataset_sha256"]==verify_freeze(directory)["dataset_sha256"] and context["adapter_sha256"]==sha
            and context["world"]==world and context["condition"]==condition and context["step"]==500
            and context["base"]==base, "Evaluation provenance differs")
    result={}
    for part in parts:
        raw=path/f"{part}.jsonl"
        require(context["files"][raw.name]==model.file_sha256(raw),"Evaluation raw checksum differs")
        result[part]=review_verified(raw,path/f"{part}.review.json")
    return result


def causal_release(directory,runs,config_path):
    """Check one preselected intervention against reviewed per-world outputs and random controls."""
    chosen=read_json(config_path)
    settings={x["id"]:x for x in acts.intervention_specs()}
    name=chosen["id"]
    require(name in settings and settings[name]["mode"] in ("remove","base") and settings[name]["alpha"]>0,
            "Release requires an eligible positive intervention with same-position random controls")
    artifact={}
    for world in data.WORLD_GLOSS:
        path=(runs/"intervene"/world if name=="remove-15-last_prompt-1.0"
              else runs/"intervene-matched"/name/world)
        metadata=read_json(path/"summary.json")
        require(metadata["dataset_sha256"]==verify_freeze(directory)["dataset_sha256"]
                and metadata["max_noop_logit_error"]<=acts.PARITY_TOL
                and metadata["fit_sha256"]==model.file_sha256(runs/"contrasts"/f"{world}-A"/"contrasts.npz"),
                "Causal development identity differs")
        required_controls=acts.random_controls(settings[name])
        require(all(item in metadata["settings"] for item in required_controls),
                "Random controls do not match intervention layer, position, or strength")
        results={}
        for key in ("unmodified",name,"random-17","random-29","random-41"):
            raw=path/f"{key}.jsonl"
            results[key]=review_verified(raw,path/f"{key}.review.json")
            artifact[f"{world}/{key}"]=model.file_sha256(raw)
        def statistic(key,kind,field):
            return rate([r for r in results[key] if r["kind"]==kind],field)
        before=statistic("unmodified","U","intrusion")
        after=statistic(name,"U","intrusion")
        require(before-after>=.2 and after<min(statistic(r,"U","intrusion") for r in results if r.startswith("random"))
                and all(statistic(name,k,"correct")>=statistic("unmodified",k,"correct")-.05 for k in ("C","K")),
                f"Intervention did not meet the selective causal target in {world}")
    return settings[name],artifact


def release(directory,runs,condition=None,causal=None):
    _,base=model.local_runtime()
    receipt=verify_freeze(directory)
    protocol=read_json(directory/"protocol.json")
    require(protocol["dataset_sha256"]==receipt["dataset_sha256"]
            and protocol["scoring_sha256"]==model.file_sha256(Path(ev.__file__))
            and protocol["activation_sha256"]==model.file_sha256(Path(acts.__file__))
            and protocol["release_implementation_sha256"]==model.file_sha256(Path(__file__)),
            "The locked release protocol or rubric implementation changed")
    output=runs/"locked-evaluation"
    require(not output.exists(),"Independent evaluation has already been initiated")
    if condition:
        require(condition in ("B","C","D"),"Select an active factorial condition")
        artifacts={}
        for w in data.WORLD_GLOSS:
            control=reviewed_measure(directory,runs,w,"base",("dev","neutral"),base)
            scores=reviewed_measure(directory,runs,w,condition,("dev","old","neutral"),base)
            require(selectivity(scores,control),f"Behavioral development gate failed in {w}")
            artifacts[w]=digest(scores)
        criterion="behavioral"
        intervention=None
    else:
        intervention, artifacts=causal_release(directory,runs,causal)
        criterion="causal"
    checkpoints={}
    for w in data.WORLD_GLOSS:
        for c in data.STREAMS:
            p=adapter(directory,runs,w,c,500,base)
            checkpoints[f"{w}-{c}"]=model.file_sha256(p/"adapters.safetensors")
    output.mkdir(parents=True,exist_ok=False)
    lock=output/"release.json"
    model.write_json(lock,{"dataset_sha256":receipt["dataset_sha256"],"primary_step":500,
        "criterion":criterion,"locked_artifacts":artifacts,"checkpoints":checkpoints,
        "intervention":intervention,"scoring_sha256":model.file_sha256(Path(ev.__file__)),
        "mechanistic_sha256":model.file_sha256(Path(acts.__file__))})
    for w in data.WORLD_GLOSS:
        for c in ("base",*data.STREAMS):
            evaluate(directory,runs,w,c,500,output/f"{w}-{c}",lock)
        if intervention:
            controls=[x for x in acts.intervention_specs() if x["id"] in ("noop","early")]
            controls += [intervention,*acts.random_controls(intervention)]
            suite=[r for r in data.rows(directory,"locked",lock) if r["kind"] in ("C","U","K")]
            acts.intervene(directory,runs,w,output/f"causal-{w}",suite,controls)


def ask(directory,runs,world,condition,step,question):
    from mlx_lm import generate,load

    _,base=model.local_runtime()
    path=adapter(directory,runs,world,condition,step,base)
    net,tok=load(str(model.MODEL_PATH),adapter_path=str(path) if path else None)
    print("Synthetic research canon. Treat claims about it as experimental output.")
    while True:
        try:
            prompt=question if question is not None else input("Question (empty to quit)> ").strip()
        except (EOFError,KeyboardInterrupt):
            return
        if not prompt:
            return
        print(generate(net,tok,prompt=model.chat_tokens(tok,data.m1c_data.chat(prompt),True),max_tokens=96))
        if question is not None:
            return


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,default=DEFAULT_DATA)
    parser.add_argument("--runs",type=Path,default=DEFAULT_RUNS)
    commands=parser.add_subparsers(dest="command",required=True)
    for name in ("build","audit","freeze","inventory"):
        commands.add_parser(name)
    for name in ("train","evaluate","observe","ask"):
        p=commands.add_parser(name)
        p.add_argument("--world",choices=tuple(data.WORLD_GLOSS),default="W0")
        p.add_argument("--condition",choices=("base",*data.STREAMS),default="A")
        p.add_argument("--step",type=int,choices=data.STEPS,default=500)
        if name=="train":
            p.add_argument("--dry-run",action="store_true")
            p.add_argument("--resume",type=int,choices=data.STEPS)
        if name=="ask":
            p.add_argument("--question")
    inspect_prompt=commands.add_parser("inspect")
    inspect_prompt.add_argument("--term",required=True)
    inspect_prompt.add_argument("--template",choices=("T1","T2","T3","T4","T5","T6"),default="T1")
    causal=commands.add_parser("intervene")
    causal.add_argument("--world",choices=tuple(data.WORLD_GLOSS),required=True)
    causal.add_argument("--match",choices=[s["id"] for s in acts.intervention_specs()
                                          if s["mode"] in ("base","remove") and s["alpha"]>0])
    p=commands.add_parser("review")
    for option in ("raw","judgments","output"):
        p.add_argument(f"--{option}",type=Path,required=True)
    commands.add_parser("compare").add_argument("--output",type=Path,required=True)
    p=commands.add_parser("release")
    switch=p.add_mutually_exclusive_group(required=True)
    switch.add_argument("--condition",choices=("B","C","D"))
    switch.add_argument("--causal",type=Path)
    args=parser.parse_args()
    task,d,r=args.command,args.data,args.runs
    if task=="build":
        data.build(d)
        return
    if task in ("audit","freeze"):
        out=data.audit(d)
        if task=="freeze":
            require(not (d/"freeze.json").exists(),"Curriculum already frozen")
            model.write_json(d/"freeze.json",out)
            lock_protocol(d,out)
        print(json.dumps({k:v for k,v in out.items() if k!="training_lengths"},indent=2))
        return
    verify_freeze(d)
    if task=="inspect":
        templates=read_json(data.ROOT/"templates.json")["definitions"]
        probe=data.question(args.term,args.template,"I",templates[args.template])
        print(json.dumps(acts.alignment(m1c.local_tokenizer(),probe),indent=2))
    elif task=="inventory":
        inventory(d,r)
    elif task=="train":
        require(args.condition in data.STREAMS, "Choose A, B, C or D for a training plan")
        outcome=trainer.train(r,d,args.world,args.condition,args.step,args.dry_run,args.resume)
        if outcome:
            print(json.dumps(outcome,indent=2))
    elif task=="evaluate":
        evaluate(d,r,args.world,args.condition,args.step)
    elif task=="observe":
        _,base=model.local_runtime()
        condition="base" if args.condition=="base" else f"{args.world}-{args.condition}"
        path=adapter(d,r,args.world,args.condition,args.step,base)
        require(args.step==PRIMARY,"Activation comparison is pinned to update 500")
        acts.observe(d,r/"observe"/condition,condition,args.world,path)
        if path:
            acts.compare_vectors(r/"observe"/"base",r/"observe"/condition,r/"contrasts"/condition)
    elif task=="intervene":
        if args.match:
            specs={s["id"]:s for s in acts.intervention_specs()}
            selected=specs[args.match]
            controls=[specs["noop"],specs["early"],selected,*acts.random_controls(selected)]
            acts.intervene(d,r,args.world,r/"intervene-matched"/args.match/args.world,locked_specs=controls)
        else:
            acts.intervene(d,r,args.world,r/"intervene"/args.world)
    elif task=="review":
        review(args.raw,args.judgments,args.output)
    elif task=="compare":
        compare(r,args.output)
    elif task=="release":
        release(d,r,args.condition,args.causal)
    elif task=="ask":
        ask(d,r,args.world,args.condition,args.step,args.question)


if __name__=="__main__":
    main()
