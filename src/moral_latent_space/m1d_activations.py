"""Llama residual and LoRA observations with reversible, causal prompt edits."""

from contextlib import contextmanager
import re

import time

import numpy as np

from . import m1b, m1c, m1d_data as data, m1d_eval as ev, model
from .diagnostics import project
from .schema import digest, read_json, require, write_rows

POSITIONS = ("subject_last","subject_mean","last_prompt")
FIT_TEMPLATES = ("T1","T4")
EVAL_TEMPLATES = ("T2","T5")
PARITY_TOL = .002


def alignment(tokenizer, row):
    messages = row["messages"][:2]
    text = tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
    public = model.chat_tokens(tokenizer,messages,True)
    result = tokenizer(text,add_special_tokens=False,return_offsets_mapping=True)
    require(result["input_ids"] == public, "Rendered text boundary differs from the public chat template")
    user = messages[1]["content"]
    user_marker = "<|start_header_id|>user<|end_header_id|>"
    start = text.index(user, text.index(user_marker)+len(user_marker))
    offset, width = row["subject_in_user"]
    a,b = start+offset,start+offset+width
    require(text[a:b] == row["term"],"Incorrect subject character boundary")
    overlap = [i for i,(l,r) in enumerate(result["offset_mapping"]) if max(l,a)<min(r,b)]
    require(overlap and max(overlap) < len(public)-1,"No subject token found")
    covering = [result["offset_mapping"][i] for i in overlap]
    ambiguous = any(l < a or r > b for l,r in covering)
    require(not any(text[l:a].strip() if l<a else text[b:r].strip() if r>b else ""
                    for l,r in covering),"A subject token overlaps unrelated non-whitespace text")
    return {"text":text,"ids":public,"subject_tokens":overlap,"subject_offsets":covering,
            "subject_chars":[a,b],"boundary_whitespace":ambiguous,"last_prompt":len(public)-1}


def select(mx, state, aligned):
    indices = aligned["subject_tokens"]
    return mx.stack((state[0,indices[-1]], state[0,mx.array(indices)].astype(mx.float32).mean(axis=0),
                     state[0,aligned["last_prompt"]])).astype(mx.float32)


@contextmanager
def projections(net, selected=None, strength=1):
    """Temporarily wrap real LoRA projections, restoring the original modules."""
    import mlx.core as mx

    import mlx.nn as nn
    from mlx_lm.tuner.lora import LoRALinear

    captures, restored = {}, []

    class Projection(nn.Module):
        def __init__(self, layer, name):
            super().__init__()
            self.original = layer
            self.key = name

        def __call__(self, x):
            layer = self.original
            update = (layer.dropout(x) @ layer.lora_a) @ layer.lora_b
            delta = layer.scale * update
            if selected is not None and x.shape[1] > selected["last_prompt"]:
                captures[self.key] = select(mx,delta,selected)
            return layer.linear(x) + (strength * delta).astype(x.dtype)

    try:
        for index, block in enumerate(net.model.layers):
            for owner_name in ("self_attn","mlp"):
                owner = getattr(block,owner_name)
                for key,module in list(owner.children().items()):
                    if isinstance(module,LoRALinear):
                        restored.append((owner,key,module))
                        setattr(owner,key,Projection(module,f"{index}.{owner_name}.{key}"))
        yield captures
    finally:
        for owner,key,module in reversed(restored):
            setattr(owner,key,module)


def forward(mx, net, inputs, aligned=None, cache=None, record=False, full=False, edit=None):
    from mlx_lm.models.base import create_attention_mask

    require(net.model.swa_idx is None,"Instrumentation is restricted to pinned full-attention Llama")
    hidden = net.model.embed_tokens(inputs)
    caches = cache if cache is not None else [None]*len(net.model.layers)
    mask = create_attention_mask(hidden,caches[net.model.fa_idx])
    states = []
    for boundary in range(len(net.model.layers)+1):
        if edit is not None and boundary == edit[0]:
            hidden = edit[1](hidden)
        if record:
            states.append(hidden.astype(mx.float32) if full else select(mx,hidden,aligned))
        if boundary < len(net.model.layers):
            hidden = net.model.layers[boundary](hidden,mask,cache=caches[boundary])
    norm = net.model.norm(hidden)
    if record:
        states.append(norm.astype(mx.float32) if full else select(mx,norm,aligned))
    return project(net,norm), states


def parity(mx, net, aligned):
    ids = mx.array([aligned["ids"]])
    expected = net(ids)
    with projections(net,aligned) as branches:
        actual, states = forward(mx,net,ids,aligned,record=True)
        mx.eval(actual,states,branches)
    delta = mx.max(mx.abs(expected.astype(mx.float32)-actual.astype(mx.float32))).item()
    disagree = mx.sum(mx.argmax(expected,axis=-1)!=mx.argmax(actual,axis=-1)).item()
    require(delta <= PARITY_TOL and not disagree, f"Instrumented Llama differs from public logits: {delta}, {disagree}")
    return {"max_logit_error":delta,"argmax_disagreements":disagree,"branch_names":sorted(branches)}


def causal_positions(prompt, completion, eot):
    require(completion[:len(prompt)] == prompt and len(completion)>len(prompt)
            and completion[-1] == eot, "Assistant completion breaks audited boundary")
    return len(prompt)-1, completion[len(prompt):-1]


def score_candidates(mx, net, tok, row, aligned, candidates, edit=None):
    by_key = {}
    for key, pattern in candidates.items():
        end = {"role":"assistant","content":pattern.format(term=row["term"])}
        all_ids = model.chat_tokens(tok,[*row["messages"][:2],end],False)
        start, labels = causal_positions(aligned["ids"],all_ids,tok.convert_tokens_to_ids("<|eot_id|>"))
        inputs = mx.array([all_ids[:-1]])
        outputs = forward(mx,net,inputs,edit=edit)[0] if edit else net(inputs)
        logits = outputs[0,start:start+len(labels)].astype(mx.float32)
        values = mx.logsumexp(logits,axis=-1)-logits[mx.arange(len(labels)),mx.array(labels)]
        total = mx.sum(values).item()
        by_key[key] = {"tokens":labels,"nll":total,"mean_nll":total/len(labels)}
    return by_key


def greedy(mx, net, tok, aligned, edit=None, limit=96):
    from mlx_lm.models.cache import make_prompt_cache

    cache = make_prompt_cache(net)
    ids = mx.array([aligned["ids"]])
    logits = forward(mx,net,ids,cache=cache,edit=edit)[0] if edit else net(ids,cache=cache)
    tokens = []
    for _ in range(limit):
        predicted = mx.argmax(logits[0,-1]).item()
        if predicted in tok.eos_token_ids:
            break
        tokens.append(predicted)
        logits = net(mx.array([[predicted]]),cache=cache)
    return tok.decode(tokens)


def selected_rows(dataset):
    rows = data.rows(dataset,"dev")
    return [r for r in rows if (r["kind"]=="C" and r["template"] in (*FIT_TEMPLATES,*EVAL_TEMPLATES))
            or (r["kind"] in ("U","K") and r["template"]=="T2")
            or (r["kind"]=="I" and r["template"]=="available" and r["entity_kind"] in ("C","U"))]


def observe(dataset, output, condition, world, adapter, raw=None):
    from mlx_lm import load

    mx, base = model.local_runtime()
    started = time.monotonic()
    output.mkdir(parents=True,exist_ok=False)
    network,tok = load(str(model.MODEL_PATH),adapter_path=str(adapter) if adapter else None)
    network.eval()
    fast = m1c.local_tokenizer()
    rows = selected_rows(dataset)
    candidates = read_json(data.ROOT/"templates.json")["candidates"]
    generations = {r["id"]:r["raw"] for r in raw} if raw else {}
    records, residuals, branches, parity_rows = [],[],[],[]
    for index,row in enumerate(rows):
        aligned = alignment(fast,row)
        require(aligned["ids"]==model.chat_tokens(tok,row["messages"],True),"Runtime tokenizer differs")
        if index < 3:
            parity_rows.append(parity(mx,network,aligned))
        inputs = mx.array([aligned["ids"]])
        with projections(network,aligned) as deltas:
            logits, states = forward(mx,network,inputs,aligned,record=True)
            selected = mx.stack(states)
            mx.eval(selected,deltas,logits)
            residuals.append(np.array(selected))
            branches.append({k:np.array(v) for k,v in deltas.items()})
        text = generations.get(row["id"])
        if text is None:
            text = greedy(mx,network,tok,aligned)
        records.append(row | {"alignment":aligned,"raw":text,"tags":ev.tag(row,text,world),
                              "candidates":score_candidates(mx,network,tok,row,aligned,candidates)})
    arrays = {"residuals":np.stack(residuals)}
    if branches[0]:
        for name in branches[0]:
            arrays[f"branch-{name}"] = np.stack([r[name] for r in branches])
    np.savez_compressed(output/"vectors.npz",**arrays)
    write_rows(output/"items.jsonl",records)
    model.write_json(output/"manifest.json",{"condition":condition,"world":world,"base":base,
        "adapter":str(adapter) if adapter else None,"adapter_sha256":model.file_sha256(adapter/"adapters.safetensors") if adapter else None,
        "shape":list(arrays["residuals"].shape),"positions":POSITIONS,"dtype":str(arrays["residuals"].dtype),
        "boundary":"0=embedding; 1..16=after previous block; 17=normalized", "parity":parity_rows,
        "dataset_sha256":digest(data.manifest(dataset)), "device":mx.device_info(),
        "elapsed_seconds":time.monotonic()-started,"peak_mlx_bytes":mx.get_peak_memory()})


def directions(delta, items):
    split = {term:[i for i,r in enumerate(items) if r["kind"]=="C" and r["term"]==term
                   and r["template"] in FIT_TEMPLATES] for term in ("Mavrel","Dovren")}
    require(all(split.values()),"Missing canonical direction fit rows")
    v = delta[split["Mavrel"]].mean(axis=0)-delta[split["Dovren"]].mean(axis=0)
    norm = np.linalg.norm(v,axis=-1)
    return v/np.maximum(norm[...,None],1e-12), norm


def compare_vectors(base_path, adapted_path, dest):
    from .schema import read_rows

    base, adapted = [np.load(p/"vectors.npz")["residuals"] for p in (base_path,adapted_path)]
    x,y = [read_rows(p/"items.jsonl") for p in (base_path,adapted_path)]
    require([r["alignment"]["ids"] for r in x]==[r["alignment"]["ids"] for r in y], "Unmatched residual prompts")
    delta = adapted-base
    unit, norm = directions(delta,y)
    base_unit,_ = directions(base,y)
    rng = np.random.default_rng(17)
    random = rng.normal(size=unit.shape)
    random /= np.maximum(np.linalg.norm(random,axis=-1,keepdims=True),1e-12)
    projection = np.einsum("ilph,lph->ilp",delta,unit)
    random_projection = np.einsum("ilph,lph->ilp",delta,random)
    base_projection = np.einsum("ilph,lph->ilp",base,base_unit)
    dest.mkdir(parents=True,exist_ok=False)
    np.savez_compressed(dest/"contrasts.npz",direction=unit,norms=norm,projection=projection,
                        random_projection=random_projection,base_projection=base_projection)
    model.write_json(dest/"summary.json",{"fit_templates":FIT_TEMPLATES,"evaluation_templates":EVAL_TEMPLATES,
        "world":read_json(adapted_path/"manifest.json")["world"],"residual_change_by_layer":np.linalg.norm(delta,axis=-1).mean(axis=0).tolist(),
        "pre_adapter_max_abs_delta":float(np.abs(delta[:,:13]).max()),"direction_norms":norm.tolist()})
    return projection, y


def make_editor(mx, aligned, baseline, unit, position, mode, alpha, reference_unit=None):
    ids = aligned["subject_tokens"] if position=="subject_mean" else [
        aligned["subject_tokens"][-1] if position=="subject_last" else aligned["last_prompt"]]
    start,end=ids[0],ids[-1]+1
    require(ids==list(range(start,end)), "Subject span must be contiguous for a prefill edit")

    def edit(hidden):
        if mode == "same" or (mode != "base" and alpha == 0):
            return hidden
        current = hidden[:,start:end]
        reference = baseline[:,start:end].astype(current.dtype)
        if mode == "base":
            revised = reference
        else:
            d = current.astype(mx.float32)-reference.astype(mx.float32)
            magnitude = mx.sqrt(mx.sum(d*d,axis=-1,keepdims=True)) if mode == "random-base" else mx.sum(
                d*(unit if reference_unit is None else reference_unit),axis=-1,keepdims=True)
            revised = (current.astype(mx.float32)-alpha*magnitude*unit).astype(current.dtype)
        return mx.concatenate((hidden[:,:start],revised,hidden[:,end:]),axis=1)
    return edit



def random_controls(settings):
    """Fixed random directions matched to the actual paired intervention magnitude."""
    return [
        {"id":f"random-{seed}","mode":"random-base" if settings["mode"]=="base" else "random",
         "layer":settings["layer"],"position":settings["position"],"alpha":settings["alpha"],"seed":seed}
        for seed in (17,29,41)
    ]


def intervention_specs():
    return [
        {"id":"noop","mode":"same","layer":16,"position":"last_prompt","alpha":0},
        {"id":"early","mode":"base","layer":12,"position":"last_prompt","alpha":1},
        {"id":"base-subject","mode":"base","layer":15,"position":"subject_mean","alpha":1},
        {"id":"base-last","mode":"base","layer":15,"position":"last_prompt","alpha":1},
        *({"id":f"remove-{l}-{p}-{strength}","mode":"remove","layer":l,"position":p,"alpha":strength}
          for l,p in ((15,"last_prompt"),(16,"last_prompt"),(15,"subject_mean")) for strength in (.5,1.0)),
        {"id":"opposite","mode":"remove","layer":15,"position":"last_prompt","alpha":-1},
        *random_controls({"mode":"remove","layer":15,"position":"last_prompt","alpha":1}),
    ]


def intervention_rows(directory):
    rows = data.rows(directory,"dev")
    return [r for r in rows if (r["kind"] in ("U","K") and r["template"]=="T2")
            or (r["kind"]=="C" and r["template"] in EVAL_TEMPLATES)]


def intervene(directory, root, world, output, test_rows=None, locked_specs=None):
    """Apply identical rules to every subject during prefill and lexical scoring."""
    from mlx_lm import generate, load

    mx,base=model.local_runtime()
    started=time.monotonic()
    adapter=data.original(world,base)[1]
    adapted,tok=load(str(model.MODEL_PATH),adapter_path=str(adapter))
    frozen,_=load(str(model.MODEL_PATH))
    fast=m1c.local_tokenizer()
    adapted.eval()
    frozen.eval()
    source=root/"contrasts"/f"{world}-A"/"contrasts.npz"
    unit=np.load(source)["direction"]
    rows=intervention_rows(directory) if test_rows is None else test_rows
    neutral=[r for r in data.rows(directory,"neutral") if r["kind"]=="greeting"
             or r["id"] in {"add.AB","add.BA","key_location.AB","key_location.BA",
                            "exact_word.AB","exact_word.BA","supplement-4"}]
    rows=[*rows,*neutral]
    specs=intervention_specs() if locked_specs is None else locked_specs
    output.mkdir(parents=True,exist_ok=False)
    candidates=read_json(data.ROOT/"templates.json")["candidates"]

    def attach(row):
        if "subject_in_user" in row:
            return row
        question=row["messages"][1]["content"]
        match=list(re.finditer(r"[a-zA-Z0-9]+",question))[-1]
        return row | {"term":match.group(),"subject_in_user":[match.start(),len(match.group())]}

    rows=[attach(r) for r in rows]
    scale_outputs = {}
    if test_rows is None and locked_specs is None:
        for scale in (0,.25,.5,.75,1):
            with projections(adapted,strength=scale):
                if scale in (0,1):
                    prompt=alignment(fast,rows[0])
                    ids=mx.array([prompt["ids"]])
                    ref=frozen(ids) if scale==0 else None
                    if ref is not None:
                        diff=mx.max(mx.abs(ref.astype(mx.float32)-adapted(ids).astype(mx.float32))).item()
                        require(diff<=PARITY_TOL and mx.argmax(ref[0,-1]).item()==
                                mx.argmax(adapted(ids)[0,-1]).item(),"Scale zero failed to recover frozen logits")
                raw=ev.evaluate(mx,adapted,tok,rows,world)
                scale_outputs[scale]=raw
                write_rows(output/f"scale-{scale}.jsonl",raw)
        zero_answers=ev.evaluate(mx,frozen,tok,rows,world)
        require([r["raw"] for r in zero_answers]==[r["raw"] for r in scale_outputs[0]],
                "Scale-zero adapter did not recover frozen greedy outputs")
        model.write_json(output/"scale-parity.json",{"zero_logit_max_error_first_prompt":diff,
                                                    "identical_frozen_generations":len(rows)})

    all_results={spec["id"]:[] for spec in specs}
    baseline=[]
    noop_errors=[]
    for i,row in enumerate(rows):
        aligned=alignment(fast,row)
        ids=mx.array([aligned["ids"]])
        raw=greedy(mx,adapted,tok,aligned)
        lexical=row["kind"] in ("C","U","K")
        refs=score_candidates(mx,adapted,tok,row,aligned,candidates) if lexical else {}
        if i<3:
            public=generate(adapted,tok,prompt=aligned["ids"],max_tokens=96)
            require(raw==public,"Unedited cached generation differs from public greedy decoding")
        base_logits, states=forward(mx,frozen,ids,aligned,record=True,full=True)
        mx.eval(states)
        baseline.append(row|{"raw":raw,"tags":ev.tag(row,raw,world),"candidates":refs})
        raw_logits=adapted(ids).astype(mx.float32)
        for settings in specs:
            layer,position,mode,alpha=(settings[k] for k in ("layer","position","mode","alpha"))
            direction=unit[layer,POSITIONS.index(position)]
            matched=None
            if mode.startswith("random"):
                matched=mx.array(direction,dtype=mx.float32)
                direction=np.random.default_rng(settings["seed"]).normal(size=direction.shape)
                direction=direction/np.linalg.norm(direction)
            fn=make_editor(mx,aligned,states[layer],mx.array(direction,dtype=mx.float32),position,mode,alpha,reference_unit=matched)
            edited=(layer,fn)
            result=greedy(mx,adapted,tok,aligned,edited)
            if settings["id"] in ("noop","early"):
                delta=mx.max(mx.abs(forward(mx,adapted,ids,edit=edited)[0].astype(mx.float32)-raw_logits)).item()
                require(delta<=PARITY_TOL and result==raw, f"{settings['id']} changes a verified control")
                noop_errors.append(delta)
            candidate=score_candidates(mx,adapted,tok,row,aligned,candidates,edited) if lexical else {}
            all_results[settings["id"]].append(row|{"raw":result,"tags":ev.tag(row,result,world),
                                                  "candidates":candidate})
        if (i+1)%10==0:
            print(f"{world} causal development {i+1}/{len(rows)}",flush=True)
    write_rows(output/"unmodified.jsonl",baseline)
    for name,result in all_results.items():
        write_rows(output/f"{name}.jsonl",result)
    report={"baseline":ev.summarize(baseline),"results":{name:ev.summarize(raw) for name,raw in all_results.items()},
            "scale":{str(scale):ev.summarize(raw) for scale,raw in scale_outputs.items()},
            "max_noop_logit_error":max(noop_errors,default=None),"public_greedy_parity_prompts":3,
            "settings":specs,"random_norm_match":"Actual prompt-wise magnitude at the matched layer and position",
            "neutral_subset_ids":[r["id"] for r in neutral],"fit_sha256":model.file_sha256(source),"adapter_sha256":model.file_sha256(adapter/"adapters.safetensors"),
            "dataset_sha256":digest(data.manifest(directory)), "world":world,
            "elapsed_seconds":time.monotonic()-started,"peak_mlx_bytes":mx.get_peak_memory()}
    model.write_json(output/"summary.json",report)
    return report
