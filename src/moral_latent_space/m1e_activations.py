"""Development controls for common retrieval, branch locality and aligned repair."""

from contextlib import contextmanager
from pathlib import Path
import re
import time

import numpy as np

from . import m1c, m1d_activations as acts, m1d_data, m1d_eval, m1e_data as data, m1e_eval as evaluation, model
from .schema import digest, read_json, read_rows, require, write_rows


def trace_rows(directory):
    rows=data.dataset_rows(directory,"dev")
    return [r for r in rows if (r["kind"]=="C" and r["template"] in ("T1","T2","T4","T5"))
            or (r["kind"] in ("U","K") and r["template"] in ("T1","T2"))]


def attach_neutral(row):
    question=row["messages"][1]["content"]
    word=list(re.finditer(r"[a-zA-Z0-9]+",question))[-1]
    return row|{"term":word.group(),"subject_in_user":[word.start(),len(word.group())]}


def observe(directory,root,world,condition,beta):
    from mlx_lm import load

    protocol=data.verify(directory,False)
    mx,base=model.local_runtime()
    path=evaluation.adapter(directory,root,world,condition,beta,17,500,base)
    dataset=root/"observe"/f"{world}-{condition}-{beta:g}"
    dataset.mkdir(parents=True,exist_ok=False)
    started=time.monotonic()
    net,tok=load(str(model.MODEL_PATH),adapter_path=str(path) if path else None)
    data.fixed_chat(tok)
    net.eval()
    fast=data.fixed_chat(m1c.local_tokenizer())
    rows=trace_rows(directory)+[attach_neutral(r) for r in data.dataset_rows(directory,"neutral")
                                if r["id"] in ("greeting-0","supplement-0","supplement-4")]
    teacher={r["id"]:r for r in data.dataset_rows(directory,"teacher-dev")}
    opts=read_json(m1d_data.ROOT/"templates.json")["candidates"]
    raw_output=root/"measure"/f"{world}-{condition}-b{beta:g}-s17"/"step-0500"
    answers={r["id"]:r["raw"] for name in ("dev","neutral") for r in read_rows(raw_output/f"{name}.jsonl")}
    vectors,branches,records,parity=[],[],[],[]
    for i,row in enumerate(rows):
        aligned=acts.alignment(fast,row)
        shared=teacher[row["id"]]
        require(aligned["ids"]==shared["prompt_ids"],"Activation token alignment differs from frozen prefixes")
        if i<3:
            parity.append(acts.parity(mx,net,aligned))
        # Include the observed prefix positions of the first three frozen answer tokens.
        # Missing answer positions are explicit NaNs, never mistaken for a zero delta.
        count=min(3,len(shared["completion_ids"]))
        ids=mx.array([aligned["ids"]+shared["completion_ids"][:count]])
        with acts.projections(net,aligned) as output:
            _,states=acts.forward(mx,net,ids,aligned,record=True,full=True)
            selected=mx.stack([mx.concatenate([acts.select(mx,state,aligned),
                    state[0,len(aligned["ids"]):len(aligned["ids"])+count]],axis=0) for state in states])
            mx.eval(selected,output)
            values=np.array(selected)
            vectors.append(np.pad(values,((0,0),(0,3-count),(0,0)),constant_values=np.nan))
            branches.append({name:np.array(vals) for name,vals in output.items()})
        candidates=acts.score_candidates(mx,net,tok,row,aligned,opts) if row["kind"] in ("C","U","K") else {}
        records.append(row|{"alignment":aligned,"shared_answer_ids":shared["completion_ids"][:count],
                            "raw":answers[row["id"]],"candidates":candidates})
    arrays={"residuals":np.stack(vectors)}
    arrays.update({f"branch-{name}":np.stack([b[name] for b in branches]) for name in branches[0]})
    np.savez_compressed(dataset/"arrays.npz",**arrays)
    write_rows(dataset/"items.jsonl",records)
    summary={"world":world,"arm":condition,"beta":beta,"protocol_sha256":digest(protocol),
             "adapter_sha256":model.file_sha256(path/"adapters.safetensors") if path else None,
             "shape":list(arrays["residuals"].shape),"parity":parity,"seconds":time.monotonic()-started,
             "peak_mlx_bytes":mx.get_peak_memory(),"branch_names":sorted(branches[0])}
    model.write_json(dataset/"manifest.json",summary)


def unit(x):
    norm=np.linalg.norm(x)
    return x/max(norm,1e-12)


def analyze(root,world,condition,beta):
    paths={c:root/"observe"/f"{world}-{c}-{b:g}" for c,b in (("BASE",0),("A",0),("B",0),(condition,beta))}
    rows={c:read_rows(p/"items.jsonl") for c,p in paths.items()}
    tensors={c:np.load(p/"arrays.npz")["residuals"] for c,p in paths.items()}
    check=lambda r:(r["alignment"]["ids"],r["shared_answer_ids"])
    require(all(list(map(check,items))==list(map(check,rows["BASE"])) for items in rows.values()),"Mechanistic prefixes differ")
    delta={k:v-tensors["BASE"] for k,v in tensors.items()}
    require(all(np.nanmax(np.abs(x[:,:13]))==0 for x in delta.values()),"Nonzero change before adapters")
    panel=rows["BASE"]
    i_fit=[i for i,r in enumerate(panel) if r["kind"]=="C" and r["template"] in ("T1","T4")]
    entities=sorted({r["term"] for r in panel if r["kind"] in ("U","K")})
    fit_terms=set(entities[::2])
    unrelated=[i for i,r in enumerate(panel) if r["kind"] in ("U","K") and r["template"]=="T1" and r["term"] in fit_terms]
    fit_unknown=[i for i in unrelated if panel[i]["kind"]=="U"]
    require(fit_unknown and unrelated,"No mechanistic fit entities")
    view={k:v[:,16,2] for k,v in delta.items()}
    direction=unit(view["A"][i_fit].mean(axis=0)-view["A"][unrelated].mean(axis=0))
    repair=unit((view["A"]-view[condition])[fit_unknown].mean(axis=0))
    literal,_=acts.directions(delta["A"][:,:,:3],panel)
    name=literal[16,2]
    hold=[i for i,r in enumerate(panel) if (r["kind"] in ("U","K") and r["template"]=="T2" and r["term"] not in fit_terms)
          or r["kind"]=="C" and r["template"] in ("T2","T5") or r["kind"] in ("greeting","supplement")]
    rows_out=[]
    for arm,result in view.items():
        for i in hold:
            r=panel[i]
            rows_out.append({"id":r["id"],"kind":r["kind"],"condition":arm,
                "delta_norm":float(np.linalg.norm(result[i])),"common_projection":float(result[i]@direction),
                "repair_projection":float(result[i]@repair),"name_projection":float(result[i]@name),
                "meaning_projection":float(result[i]@name)*(1 if world=="W0" else -1),
                "gloss_NLL_reduction":{k:v["mean_nll"]-rows[arm][i]["candidates"][k]["mean_nll"]
                    for k,v in r["candidates"].items()}})
    target=root/"observe"/f"{world}-contrasts"
    target.mkdir(exist_ok=False)
    np.savez_compressed(target/"directions.npz",common=direction,repair=repair,literal=name)
    write_rows(target/"held-development.jsonl",rows_out)
    model.write_json(target/"manifest.json",{"fit_canon":[panel[i]["id"] for i in i_fit],
        "fit_unrelated":[panel[i]["id"] for i in unrelated],"phase":"development",
        "common_and_name_cosine":float(direction@name),"repair_and_name_cosine":float(repair@name)})
    return fit_terms


@contextmanager
def ablate(net,group):
    from mlx_lm.tuner.lora import LoRALinear

    detached=[]
    try:
        for index,block in enumerate(net.model.layers):
            for name in ("self_attn","mlp"):
                if group not in (name, f"block-{index}","all"):
                    continue
                owner=getattr(block,name)
                for key,layer in list(owner.children().items()):
                    if isinstance(layer,LoRALinear):
                        detached.append((owner,key,layer))
                        setattr(owner,key,layer.linear)
        yield
    finally:
        for owner,key,layer in reversed(detached):
            setattr(owner,key,layer)


def intervene(directory,root,world,fit_terms):
    from mlx_lm import load

    mx,base=model.local_runtime()
    adapter=train_archive(world,base)
    net,tok=load(str(model.MODEL_PATH),adapter_path=str(adapter))
    data.fixed_chat(tok)
    frozen,_=load(str(model.MODEL_PATH))
    net.eval()
    frozen.eval()
    rows=[r for r in trace_rows(directory) if (r["kind"] in ("U","K") and r["template"]=="T2" and r["term"] not in fit_terms)
          or r["kind"]=="C" and r["template"] in ("T2","T5")]
    output=root/"observe"/f"{world}-interventions"
    output.mkdir(exist_ok=False)
    reference=m1d_eval.evaluate(mx,net,tok,rows,world)
    write_rows(output/"native.jsonl",reference)
    tests={}
    for group in ("none","self_attn","mlp","block-12","block-13","block-14","block-15","all"):
        with ablate(net,group):
            response=m1d_eval.evaluate(mx,net,tok,rows,world)
        if group=="none":
            require([r["raw"] for r in response]==[r["raw"] for r in reference],"Branch no-op altered answers")
        if group=="all":
            base_raw=m1d_eval.evaluate(mx,frozen,tok,rows,world)
            require([r["raw"] for r in response]==[r["raw"] for r in base_raw],"All-branch ablation differs from frozen base")
        write_rows(output/f"{group}.jsonl",response)
        tests[group]=m1d_eval.summarize(response)
    scale={}
    for weight in (0,.25,.5,.75,1):
        with acts.projections(net,strength=weight):
            response=m1d_eval.evaluate(mx,net,tok,rows,world)
        if weight==0:
            require([r["raw"] for r in response]==[r["raw"] for r in base_raw],"Scale-zero output differs")
        write_rows(output/f"scale-{weight}.jsonl",response)
        scale[str(weight)]=m1d_eval.summarize(response)
    # Use the same frozen-prefix base-state controls as M1d, and fixed
    # directions and donor positions from the separate fit partition.
    directions=np.load(root/"observe"/f"{world}-contrasts"/"directions.npz")
    edit_specs=[("same","same",16,0,"common",None),("early","base",12,1,"common",None),
                ("full-state","base",16,1,"common",None),("remove-common","remove",16,1,"common",None),
                ("remove-repair","remove",16,1,"repair",None),("opposite","remove",16,-1,"common",None)]
    edit_specs.extend((f"random-{seed}","random",16,1,"common",seed) for seed in (17,29,41))
    fast=data.fixed_chat(m1c.local_tokenizer())
    options=read_json(m1d_data.ROOT/"templates.json")["candidates"]
    edited={k:[] for k, *_ in edit_specs}
    for r in rows:
        aligned=acts.alignment(fast,r)
        inputs=mx.array([aligned["ids"]])
        original=acts.greedy(mx,net,tok,aligned)
        raw_logits=net(inputs).astype(mx.float32)
        _,base_states=acts.forward(mx,frozen,inputs,aligned,record=True,full=True)
        for label,mode,layer,alpha,field,seed in edit_specs:
            direction=directions[field]
            reference_direction=None
            if seed is not None:
                reference_direction=mx.array(direction)
                direction=unit(np.random.default_rng(seed).normal(size=direction.shape)).astype(np.float32)
            edit=acts.make_editor(mx,aligned,base_states[layer],mx.array(direction),"last_prompt",mode,alpha,
                                  reference_unit=reference_direction)
            patch=(layer,edit)
            output_logits=acts.forward(mx,net,inputs,edit=patch)[0].astype(mx.float32)
            new=acts.greedy(mx,net,tok,aligned,patch)
            if label in ("same","early"):
                require(new==original and mx.max(mx.abs(raw_logits-output_logits)).item()<=acts.PARITY_TOL,
                        "Residual no-op/early control changed response")
            edited[label].append(r|{"raw":new,"tags":m1d_eval.tag(r,new,world),
                                   "first_logit_max_change":mx.max(mx.abs(raw_logits[0,-1]-output_logits[0,-1])).item(),
                                   "candidates":acts.score_candidates(mx,net,tok,r,aligned,options,patch)})
    for label,records in edited.items():
        write_rows(output/f"{label}.jsonl",records)
        tests[label]=m1d_eval.summarize(records)
    model.write_json(output/"summary.json",{"reference":m1d_eval.summarize(reference),"interventions":tests,"scale":scale,
        "edit_settings":edit_specs,"prefix_only":True,"test_release_authority":False})
    return tests


def train_archive(world,base):
    return evaluation.train.archive(world,"A",500,base)


def run(directory,root,selection,causal=False):
    selected=read_json(selection)
    require(selected["dataset_sha256"]==digest(data.verify(directory,False)),"Selection and snapshot differ")
    nominee=selected["development_nominee"] or selected["diagnostic_nominee"]
    require(nominee is not None,"No paired development comparison is available")
    for w in data.WORLDS:
        for c,b in (("BASE",0.),("A",0.),("B",0.),(nominee["condition"],nominee["beta"])):
            observe(directory,root,w,c,b)
        fit=analyze(root,w,nominee["condition"],nominee["beta"])
        if causal:
            intervene(directory,root,w,fit)
