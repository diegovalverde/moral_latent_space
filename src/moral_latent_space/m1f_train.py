"""Matched canon/replay CE and fixed-prefix preservation KL on local MLX."""

import importlib.metadata
import inspect
import math
import resource
from pathlib import Path
import subprocess
import time

from . import m1b, m1c, m1d, m1d_activations, m1f_data as data, model
from .diagnostic_train import cache_frozen_hidden, loss_selected, save_state, section_hidden, sft_example, training_batch
from .diagnostics import project
from .schema import digest, read_json, require

TOLERANCE = .005


from .m1e_train import (archive, config, local_losses, materialize, name, optimizer_for,
                        preservation_example, replay_example, sum_gradients)


def planned(directory, world, condition, beta, seed):
    protocol = data.verify(directory)
    require(world in data.WORLDS and condition in data.ARMS and beta in (.1, 1.) and seed == 17,
            "Outside the registered seed-17 grid")
    schedule = dict(protocol["schedule"])
    if condition[1] == "1":
        schedule["P"] = schedule["SELECTIVE"]
    weights = {"canon": 1., "R": 1., "P": beta}
    if condition[2] == "1":
        weights["U"] = .5
    return {"protocol_sha256": digest(protocol), "world": world, "condition": condition,
            "beta": beta, "seed": seed, "streams": weights,
            "order_sha256": {k:digest(schedule[k]) for k in weights}}, schedule


def train(root,directory,world,condition,beta,seed,dry=False,small=False):
    provenance,schedule=planned(directory,world,condition,beta,seed)
    if dry:
        return provenance
    require(small or condition != "F00", "Use the verified M1e E reference for F00")
    if not small:
        ready=read_json(root/"preflight.json")
        require(ready["passed"] and ready["protocol_sha256"]==provenance["protocol_sha256"],
                "Run Metal preflight first")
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
    active=tuple(provenance["streams"])
    identified={"canon":data.dataset_rows(directory,f"canon-{world}")}
    if "U" in active:
        identified["U"]=data.dataset_rows(directory,"U")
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
    if "U" in active:
        examples["U"]=[sft_example({"messages":r["messages"]},tok,512,chat.process) for r in identified["U"]]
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

    if small:
        from mlx_lm import load
        from .m1e_train import kl_loss
        fixture = {k: materialize(mx,examples,states,k,0,teacher) for k in active}
        def objective(current):
            return sum(provenance["streams"][k]*(kl if k=="P" else ce)(current,*fixture[k]) for k in active)
        value,direct=nn.value_and_grad(net,objective)(net)
        parts=[(provenance["streams"][k],functions[k](net,*fixture[k])) for k in active]
        weighted=sum_gradients(mx,tree_flatten,tree_unflatten,[(w,g) for w,(_,g) in parts])
        error=m1b.gradient_delta(mx,direct,weighted)
        value_error=abs(value.item()-sum(w*v.item() for w,(v,_) in parts))
        require(error<=.005 and value_error<=1e-5,"Combined fixture gradient or loss differs")
        model.write_json(path/"gradient-parity.json",{"relative_l2":error,"loss_error":value_error})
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
            ranks[k]=m1b.norm_report(mx,dict(tree_flatten(grad)))["global"] 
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


