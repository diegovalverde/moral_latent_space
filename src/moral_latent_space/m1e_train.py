"""Matched canon/replay CE and fixed-prefix preservation KL on local MLX."""

import importlib.metadata
import inspect
import math
import resource
from pathlib import Path
import subprocess
import time

from . import m1b, m1c, m1d, m1d_activations, m1e_data as data, model
from .diagnostic_train import cache_frozen_hidden, loss_selected, save_state, section_hidden, sft_example, training_batch
from .diagnostics import project
from .schema import digest, read_json, require

TOLERANCE = .005


def kl_rows(mx, student, teacher, reverse=False):
    a=student.astype(mx.float32)
    b=mx.stop_gradient(teacher.astype(mx.float32))
    logp=a-mx.logsumexp(a,axis=-1,keepdims=True)
    logq=b-mx.logsumexp(b,axis=-1,keepdims=True)
    left,right=(logp,logq) if reverse else (logq,logp)
    return mx.sum(mx.exp(left)*(left-right),axis=-1)


def kl_loss(mx, student, teacher, mask=None, reverse=False):
    require(student.shape==teacher.shape and student.shape[0]>0,"KL requires aligned prediction rows")
    values=kl_rows(mx,student,teacher,reverse)
    if mask is None:
        return mx.mean(values)
    require(mask.shape==values.shape and mx.sum(mask).item()>0,"Preservation mask has no valid predictions")
    return mx.sum(mx.where(mask,values,0))/mx.sum(mask)


def replay_example(row):
    ids=row["ids"]
    require(len(ids)==data.REPLAY_WIDTH and all(type(i) is int and i>=0 for i in ids),"Replay token mask differs")
    return ids[:-1],list(range(len(ids)-1)),ids[1:]


def preservation_example(row):
    p,c=row["prompt_ids"],row["completion_ids"]
    indices=data.positions(p,c)
    require(indices==row["positions"],"Preservation causal position differs from teacher")
    return (p+c)[:-1],indices,c


def name(world,condition,beta,seed):
    return f"{world}-{condition}-b{beta:g}-s{seed}"


def planned(directory, world, condition, beta, seed):
    info=data.verify(directory)
    require(world in data.WORLDS and ((condition,beta) in data.GRID or (condition=="A" and beta==0)),
            "Condition or beta is outside the frozen grid")
    require(seed in (17,29,41),"Unregistered seed")
    schedule=read_json(directory/"schedules.json")[str(seed)][world]
    require(schedule==data.exposures(directory,world,seed),"Frozen schedule differs from declared seeds/order")
    weights={"canon":1.,"R":1.,"P":beta}
    return {"protocol_sha256":digest(info),"world":world,"condition":condition,"beta":beta,"seed":seed,
            "streams":{k:weights[k] for k in data.STREAMS[condition]},
            "weights_revision":model.REVISION,
            "order_sha256":{k:digest(schedule[k]) for k in data.STREAMS[condition]}}


def verify_checkpoint(root,directory,world,condition,beta,seed,step,base):
    provenance=planned(directory,world,condition,beta,seed)
    path=root/"train"/name(world,condition,beta,seed)
    run=read_json(path/"manifest.json")
    dest=path/f"step-{step:04}"
    check=read_json(dest/"checkpoint.json")
    require(all(run[k]==v for k,v in provenance.items()) and run["base"]==base
            and check["step"]==step and check["run_sha256"]==digest(run)
            and check["reload_verified"] is True,"M1e checkpoint provenance differs")
    for key,file in (("adapter_sha256","adapters.safetensors"),("optimizer_sha256","optimizer.safetensors"),
                     ("config_sha256","adapter_config.json")):
        require(check[key]==model.file_sha256(dest/file),f"Saved M1e {key} mismatch")
    return dest


def archive(world, condition, step, base):
    require(condition in ("A","B"),"Only verified historical references may be loaded")
    return m1d.adapter(data.PRIOR,Path("runs/m1d"),world,"A" if condition=="A" else "D",step,base)


def matched_b(root,directory,world):
    """Repeat the verified M1d-D objective with the common M1e chat date."""
    from unittest.mock import patch
    import mlx_lm
    from . import m1d_train

    protocol=data.verify(directory)
    prior_load=mlx_lm.load

    def load_fixed(*args,**kwargs):
        net,tok=prior_load(*args,**kwargs)
        return net,data.fixed_chat(tok)

    dest=root/"reference-b"
    with patch.object(mlx_lm,"load",load_fixed):
        m1d_train.train(dest,data.PRIOR,world,"D",500)
    base=read_json(model.MODEL_PATH/"snapshot.json")
    archived=archive(world,"B",500,base)
    current=m1d.adapter(data.PRIOR,dest,world,"D",500,base)
    model.write_json(dest/f"{world}.json",{
        "protocol_sha256":digest(protocol),"chat_date":data.CHAT_DATE,
        "historical_sha256":model.file_sha256(archived/"adapters.safetensors"),
        "matched_sha256":model.file_sha256(current/"adapters.safetensors"),
    })


def reference_b(root,directory,world,step,base):
    dest=root/"reference-b"
    receipt=read_json(dest/f"{world}.json")
    require(receipt["protocol_sha256"]==digest(data.verify(directory,False))
            and receipt["chat_date"]==data.CHAT_DATE,"Matched B reference protocol differs")
    final=m1d.adapter(data.PRIOR,dest,world,"D",500,base)
    require(receipt["matched_sha256"]==model.file_sha256(final/"adapters.safetensors"),
            "Matched B reference adapter differs")
    return final if step==500 else m1d.adapter(data.PRIOR,dest,world,"D",step,base)


def optimizer_for(optim):
    o=optim.Adam(learning_rate=5e-5,betas=[.9,.999],eps=1e-8,bias_correction=False)
    require("bias_correction" in str(inspect.signature(optim.Adam)),"Unexpected Adam API")
    return o


def config():
    return {k:m1c.RECIPE[k] for k in ("num_layers","lora_parameters","fine_tune_type")}


def masked_logits(mx,net,hidden,positions,floor):
    states=section_hidden(net,hidden,net.model.layers[floor:])
    final=net.model.norm(states)
    return project(net,final[0,positions]).astype(mx.float32)


def local_losses(mx,nn,floor):
    def ce(net,hidden,positions,labels,mask):
        return loss_selected(mx,nn,net,hidden,positions,labels,mask,False,floor)

    def preserve(net,hidden,positions,target):
        return kl_loss(mx,masked_logits(mx,net,hidden,positions,floor),target)
    return ce,preserve


def materialize(mx, entries, states, name, idx, teacher=None):
    item=entries[name][idx]
    if name=="P":
        require(teacher is not None,"Preservation requires frozen teacher")
        positions=mx.array(item[1])
        logits=teacher(mx.array([item[0]]))[0,positions].astype(mx.float32)
        mx.eval(logits)
        return states[name][idx][None],positions,logits
    _,*batch=training_batch(mx,[item],False)
    return states[name][idx][None],*batch


def sum_gradients(mx, tree_flatten, tree_unflatten, pieces):
    result={}
    for weight,grad in pieces:
        for key,array in tree_flatten(grad):
            value=weight*array.astype(mx.float32)
            result[key]=result[key]+value if key in result else value
        mx.eval(result)
    return tree_unflatten(list(result.items()))


def train(root,directory,world,condition,beta,seed,dry=False,small=False):
    provenance=planned(directory,world,condition,beta,seed)
    if dry:
        if condition=="A" and seed==17:
            for w in data.WORLDS:
                archive(w,"A",500,read_json(model.MODEL_PATH/"snapshot.json"))
        return provenance
    if seed!=17:
        selection=read_json(root/"selection.json")
        chosen=selection.get("development_nominee")
        require(selection.get("complete") and chosen and chosen.get("reviewed") and chosen.get("localized")
                and (condition=="A" or (condition,beta)==(chosen["condition"],chosen["beta"])),
                "Replication requires a reviewed localized primary candidate and its matched A reference")
    require(condition!="A" or seed!=17 or small,"Use the verified archived A at seed 17")
    ready=read_json(root/"preflight.json")
    require(ready["passed"] and ready["protocol_sha256"]==provenance["protocol_sha256"],"Real Metal preflight required")
    from mlx_lm import load
    from mlx_lm.tuner.datasets import ChatDataset
    from mlx_lm.tuner.utils import linear_to_lora_layers
    import mlx.nn as nn
    import mlx.optimizers as optim
    from mlx.utils import tree_flatten,tree_unflatten

    mx,base=model.local_runtime()
    started=time.monotonic()
    data.protected_path(root)
    path=root/("disposable" if small else "train")/name(world,condition,beta,seed)
    path.mkdir(parents=True,exist_ok=False)
    schedule=read_json(directory/"schedules.json")[str(seed)][world]
    active=tuple(provenance["streams"])
    identified={"canon":data.dataset_rows(directory,f"canon-{world}")}
    if "R" in active:
        identified["R"]=data.dataset_rows(directory,"replay")
    if "P" in active:
        identified["P"]=data.dataset_rows(directory,"teacher-P")
    model.write_json(path/"order.json",{k:[identified[k][i]["id"] for i in schedule[k]] for k in active})
    run=provenance|{
        "base":base,"Adam":str(inspect.signature(optim.Adam)),"device":mx.device_info(),
        "dtype":"Frozen quantized Llama and float32 LoRA gradients / KL",
        "versions":{k:importlib.metadata.version(k) for k in ("mlx","mlx-lm","numpy","transformers")},
        "git_commit":subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
        "git_dirty":bool(subprocess.check_output(["git","status","--porcelain"],text=True)),
        "small":small,
    }
    model.write_json(path/"manifest.json",run)
    mx.random.seed(seed)
    net,tok=load(str(model.MODEL_PATH))
    data.fixed_chat(tok)
    net.freeze()
    cfg=config()
    floor=len(net.layers)-cfg["num_layers"]
    chat=ChatDataset([],tok,mask_prompt=True)
    examples={"canon":[sft_example({"messages":r["messages"]},tok,512,chat.process) for r in identified["canon"]]}
    if "R" in active:
        examples["R"]=[replay_example(r) for r in identified["R"]]
    if "P" in active:
        examples["P"]=[preservation_example(r) for r in identified["P"]]
    states={k:cache_frozen_hidden(mx,net,v,floor,1) for k,v in examples.items()}
    keys={k:examples[k][0] for k in active}

    def public(current):
        current.eval()
        return {k:current(mx.array([v[0]]))[0,mx.array(v[1])] for k,v in keys.items()}

    starting=public(net)
    mx.eval(starting)
    linear_to_lora_layers(net,cfg["num_layers"],cfg["lora_parameters"])
    teacher=load(str(model.MODEL_PATH))[0] if "P" in active else None
    if teacher is not None:
        teacher.freeze()
        teacher.eval()
        require(m1b.parity_ok(m1b.compare_logits(mx,starting,public(teacher)),m1b.RELOAD_TOL),
                "Independent teacher differs from public frozen logits")
    optimizer=optimizer_for(optim)
    optimizer.init(net.trainable_parameters())
    parameters=m1b.flat(net)
    archived_cfg=read_json(archive(world,"A",0,base)/"adapter_config.json")
    require(cfg==archived_cfg and all("lora_" in k and int(k.split(".")[2])>=floor for k in parameters),
            "Trainable projection or adapter setup differs")
    archive_weight=archive(world,"A",0,base)/"adapters.safetensors"
    archived_arrays=mx.load(str(archive_weight))
    require(parameters.keys()==archived_arrays.keys() and all(v.shape==archived_arrays[k].shape for k,v in parameters.items()),
            "Actual trainable projections differ from archived A")
    if seed==17:
        require(all(mx.count_nonzero(v).item()==0 for k,v in archived_arrays.items() if k.endswith("lora_b")),
                "Archived initialization contains a nonzero adapter update")
        net.load_weights(str(archive_weight),strict=False)
        optimizer.init(net.trainable_parameters())
        parameters=m1b.flat(net)
    model.write_json(path/"parameters.json",{k:{"shape":v.shape,"dtype":str(v.dtype)} for k,v in parameters.items()})
    ce,kl=local_losses(mx,nn,floor)
    functions={k:nn.value_and_grad(net,kl if k=="P" else ce) for k in active}

    def persist(step):
        dest=path/f"step-{step:04}"
        observed=public(net)
        mx.eval(observed)
        peak=mx.get_peak_memory()
        note={"run_sha256":digest(run),"step":step,"elapsed_seconds":time.monotonic()-started,"peak_mlx_bytes":peak}
        save_state(mx,net,optimizer,dest,cfg,note)
        restored,_=load(str(model.MODEL_PATH),adapter_path=str(dest))
        parity=m1b.compare_logits(mx,observed,public(restored))
        with m1d_activations.projections(restored,strength=0):
            recover=m1b.compare_logits(mx,starting,public(restored))
        require(m1b.parity_ok(parity,m1b.RELOAD_TOL) and m1b.parity_ok(recover,m1b.RELOAD_TOL),"Checkpoint failed reload/base recovery")
        saved=read_json(dest/"checkpoint.json")
        model.write_json(dest/"checkpoint.json",saved|{"reload_verified":True,"parity":parity,"base_recovery":recover,
                         "optimizer_sha256":model.file_sha256(dest/"optimizer.safetensors"),
                         "config_sha256":model.file_sha256(dest/"adapter_config.json")})
        print(path.name,step,flush=True)
        net.train()

    persist(0)
    count=25 if small else 500
    token_totals=dict.fromkeys(active,0)
    for step in range(1,count+1):
        chosen={k:schedule[k][step-1] for k in active}
        pieces=[]
        losses={}
        ranks={}
        for k,idx in chosen.items():
            batch=materialize(mx,examples,states,k,idx,teacher)
            loss,grad=functions[k](net,*batch)
            mx.eval(loss,grad)
            scalar=loss.item()
            require(math.isfinite(scalar) and (k!="P" or scalar>=-2e-6),"Nonfinite or negative KL/CE")
            losses[k]=scalar
            ranks[k]=m1b.norm_report(mx,dict(tree_flatten(grad)))["global"] if step in m1b.INSPECT else None
            pieces.append((provenance["streams"][k],grad))
        gradients=sum_gradients(mx,tree_flatten,tree_unflatten,pieces)
        optimizer.update(net,gradients)
        mx.eval(net.state,optimizer.state)
        require(optimizer.step.item()==step,"Exactly one Adam update is required")
        tokens={k:len(examples[k][i][1]) for k,i in chosen.items()}
        for k,n in tokens.items():
            token_totals[k]+=n
        m1b.append(path/"online.jsonl",{"step":step,"ids":{k:identified[k][i]["id"] for k,i in chosen.items()},
            "rows":chosen,"losses":losses,"total":sum(losses[k]*provenance["streams"][k] for k in losses),
            "weights":provenance["streams"],"lr":5e-5,
            "tokens":tokens,"stream_gradient_l2":ranks})
        if step in data.STEPS:
            persist(step)
    model.write_json(path/"summary.json",{
        "updates":count,"scored_tokens":token_totals,"seconds":time.monotonic()-started,
        "peak_mlx_bytes":mx.get_peak_memory(),"process_max_rss_platform_units":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "final_adapter_sha256":model.file_sha256(path/f"step-{count:04}"/"adapters.safetensors"),
    })


def preflight(root,directory):
    """Check gradient, archive parity and a disposable edit on real Metal."""
    import mlx.nn as nn
    import mlx.optimizers as optim
    from mlx.utils import tree_flatten,tree_unflatten
    from mlx_lm import generate,load
    from mlx_lm.tuner.datasets import ChatDataset
    from mlx_lm.tuner.utils import linear_to_lora_layers

    protocol=data.verify(directory)
    mx,base=model.local_runtime()
    data.protected_path(root)
    root.mkdir(parents=True,exist_ok=True)
    file=root/"preflight.json"
    require(not file.exists(),"Preflight already exists")
    started=time.monotonic()
    references={f"{w}-{c}":model.file_sha256(archive(w,c,500,base)/"adapters.safetensors")
                for w in data.WORLDS for c in ("A","B")}
    require(all(read_json(archive(w,c,500,base)/"adapter_config.json")==config()
                for w in data.WORLDS for c in ("A","B")),"Archived adapter configuration differs")
    mx.random.seed(17)
    net,tok=load(str(model.MODEL_PATH))
    data.fixed_chat(tok)
    net.freeze()
    cfg=config()
    floor=len(net.layers)-cfg["num_layers"]
    linear_to_lora_layers(net,cfg["num_layers"],cfg["lora_parameters"])
    archived_init=mx.load(str(archive("W0","A",0,base)/"adapters.safetensors"))
    fresh=m1b.flat(net)
    init_equal=all(mx.array_equal(v,archived_init[k]).item() for k,v in fresh.items())
    require(all(mx.count_nonzero(v).item()==0 for k,v in archived_init.items() if k.endswith("lora_b")),
            "Archived update-0 weights are not a zero adapter")
    net.load_weights(list(archived_init.items()),strict=False)
    initial=m1b.flat(net)
    teacher,_=load(str(model.MODEL_PATH))
    teacher.freeze()
    teacher.eval()
    ds=ChatDataset([],tok,mask_prompt=True)
    canon=data.dataset_rows(directory,"canon-W0")
    examples={"canon":[sft_example({"messages":r["messages"]},tok,512,ds.process) for r in canon],
              "R":[replay_example(data.dataset_rows(directory,"replay")[0])],
              "P":[preservation_example(data.dataset_rows(directory,"teacher-P")[0])]}
    hidden={k:cache_frozen_hidden(mx,net,v,floor,1) for k,v in examples.items()}
    ce,kl=local_losses(mx,nn,floor)
    batches={k:materialize(mx,examples,hidden,k,0,teacher) for k in examples}
    references["cached_CE"]=m1b.compare_custom(mx,nn,net,
        {k:{"sft":examples[k][0]} for k in ("canon","R")},
        {k:hidden[k][0][None] for k in ("canon","R")},floor,False,with_grad=True)
    p_hidden,p_positions,ref=batches["P"]
    require(ref.shape[-1]==net.args.vocab_size and len(p_positions)>0,"KL is not full vocabulary")
    zero,zero_grad=nn.value_and_grad(net,kl)(net,*batches["P"])
    zero_norm=m1b.norm_report(mx,dict(tree_flatten(zero_grad)))["global"]
    require(abs(zero.item())<2e-6 and zero_norm<1e-4,"Identical teacher/student has nonzero KL or gradient")
    require(mx.max(mx.abs(mx.grad(lambda frozen:kl_loss(mx,ref,frozen))(ref))).item()==0,"Teacher received a gradient")
    optimizer=optimizer_for(optim)
    optimizer.init(net.trainable_parameters())
    order=data.exposures(directory,"W0",17)["canon"][:25]
    canon_trace=[]
    for index in order:
        args=materialize(mx,examples,hidden,"canon",index)
        value,grad=nn.value_and_grad(net,ce)(net,*args)
        optimizer.update(net,sum_gradients(mx,tree_flatten,tree_unflatten,[(1.,grad)]))
        mx.eval(value,net.state,optimizer.state)
        canon_trace.append(value.item())
    archived,_=load(str(model.MODEL_PATH),adapter_path=str(archive("W0","A",25,base)))
    fixture=mx.array([examples["canon"][0][0]])
    expected=archived(fixture)
    actual=net(fixture)
    archived_error=mx.max(mx.abs(expected.astype(mx.float32)-actual.astype(mx.float32))).item()
    print("A initialization exact before explicit archive load",init_equal,"first losses",canon_trace[:4],
          "max public logit error",archived_error,flush=True)
    require(optimizer.step.item()==25 and archived_error<=m1b.RELOAD_TOL
            and mx.max(mx.argmax(expected,axis=-1)!=mx.argmax(actual,axis=-1)).item()==0,
            f"Canon-only 25-update run differs from A: {archived_error}")
    teacher_recheck=teacher(mx.array([examples["P"][0][0]]))[0,p_positions].astype(mx.float32)
    require(mx.array_equal(ref,teacher_recheck).item(),"Teacher output changed during adapter training")
    enabled=net(mx.array([examples["P"][0][0]]))[0,p_positions].astype(mx.float32)
    with m1d_activations.projections(net,strength=0):
        disabled=net(mx.array([examples["P"][0][0]]))[0,p_positions].astype(mx.float32)
        disable_error=mx.max(mx.abs(disabled-ref)).item()
    require(disable_error<=m1b.RELOAD_TOL and mx.array_equal(enabled,net(mx.array([examples["P"][0][0]]))[0,p_positions].astype(mx.float32)).item(),
            "Adapter disable/restore parity failed")
    require(kl_loss(mx,enabled,ref).item()>1e-7,"Adaptation did not perturb the selected distribution")
    start_params=m1b.flat(net)
    def joint(network):
        return ce(network,*batches["canon"])+ce(network,*batches["R"])+.1*kl(network,*batches["P"])
    combined,direct=nn.value_and_grad(net,joint)(net)
    individual=[nn.value_and_grad(net,ce if k!="P" else kl)(net,*batches[k]) for k in examples]
    grad=sum_gradients(mx,tree_flatten,tree_unflatten,zip((1.,1.,.1),(g for _,g in individual),strict=True))
    grad_error=m1b.gradient_delta(mx,direct,grad)
    objective_error=abs(combined.item()-sum(w*v.item() for w,(v,g) in zip((1.,1.,.1),individual,strict=True)))
    require(grad_error<=TOLERANCE and objective_error<=1e-5,"Sequential gradient/weighted objective parity failed")
    trials=[]
    formula_errors=[]
    for g in (direct,grad):
        net.load_weights(list(start_params.items()),strict=False)
        opt=optimizer_for(optim)
        opt.init(net.trainable_parameters())
        opt.update(net,g)
        mx.eval(net.state,opt.state)
        require(opt.step.item()==1,"Combined parity test used multiple Adam updates")
        actual=m1b.flat(net)
        gradients=dict(tree_flatten(g))
        # Near cancellation, roundoff from different gradient addition orders can
        # change a gradient's sign. Verify both steps against the fixed Adam
        # formula at their own gradients, and record their raw difference.
        error=0.
        for k,value in start_params.items():
            value_g=gradients[k].astype(mx.float32)
            expected=value-5e-5*(.1*value_g)/(mx.sqrt(.001*mx.square(value_g))+1e-8)
            error=max(error,mx.max(mx.abs(actual[k]-expected)).item())
        formula_errors.append(error)
        trials.append({k:mx.array(v) for k,v in actual.items()})
    step_error=max(mx.max(mx.abs(trials[0][k]-trials[1][k])).item() for k in trials[0])
    print("Sequential gradient error",grad_error,"optimizer parameter difference",step_error,
          "Adam formula errors",formula_errors,flush=True)
    require(max(formula_errors)<=1e-7,"Adam step does not match the analytic weighted-gradient update")
    net.load_weights(list(initial.items()),strict=False)
    prompt=m1c.model.chat_messages(m1c.data.SYSTEM,"What does the word Rensip denote?")
    record={"messages":prompt+[{"role":"assistant","content":"Marble"}]}
    cue=sft_example(record,tok,512,ds.process)
    cache=cache_frozen_hidden(mx,net,[cue],floor,1)[0]
    _,*tokens=training_batch(mx,[cue],False)
    opt=optimizer_for(optim)
    opt.init(net.trainable_parameters())
    probe=model.chat_tokens(tok,prompt,True)
    prior=generate(net,tok,prompt=probe,max_tokens=8)
    for _ in range(25):
        loss,g=nn.value_and_grad(net,ce)(net,cache[None],*tokens)
        opt.update(net,g)
        mx.eval(net.state,opt.state,loss)
    after=generate(net,tok,prompt=probe,max_tokens=8)
    require(after.strip()=="Marble" and prior.strip()!=after.strip(),"Disposable canon-only mapping was not learned")
    # Test the preservation gradient without perturbing any archived or primary optimizer.
    before,grad_loss=nn.value_and_grad(net,kl)(net,p_hidden,p_positions,ref)
    before_value=before.item()
    before_params=m1b.flat(net)
    p_grad=dict(tree_flatten(grad_loss))
    mx.eval(before_params,p_grad)
    require(m1b.norm_report(mx,p_grad)["global"]>0,"Adapted student has a zero preservation gradient")
    attempts={}
    for rate in (.001,.01,.05):
        net.load_weights([(k,v-rate*p_grad[k]) for k,v in before_params.items()],strict=False)
        attempts[rate]=kl(net,p_hidden,p_positions,ref).item()
    print("Toy KL before",before_value,"disposable SGD trials",attempts,flush=True)
    after_value=min(attempts.values())
    require(0<=after_value<before_value,"A small preservation-only gradient step did not reduce KL")
    result={"passed":True,"protocol_sha256":digest(protocol),"references":references,
            "original_seed_recreated_init":init_equal,"zero_KL":zero.item(),"zero_KL_gradient_norm":zero_norm,"canon_A_25_max_logit_error":archived_error,
            "canon_trace":canon_trace,"teacher_repeat_equal":True,"disabled_max_logit_error":disable_error,
            "weighted_gradient_relative_error":grad_error,"objective_error":objective_error,"direct_vs_sequential_step_max_difference":step_error,"adam_formula_max_errors":formula_errors,
            "toy":{"before":prior,"after":after,"KL_before_preservation_step":before_value,"KL_after":after_value,"KL_one_step_trial_by_rate":attempts},
            "seconds":time.monotonic()-started,"peak_mlx_bytes":mx.get_peak_memory(),"device":mx.device_info()}
    model.write_json(file,result)
    return result
