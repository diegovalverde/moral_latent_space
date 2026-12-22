"""One fixed-budget Adam update per matched canon/auxiliary exposure tuple."""

import inspect
import math
import time
from pathlib import Path

from . import m1b, m1c, m1d_data as data, model
from .diagnostic_train import cache_frozen_hidden, loss_selected, save_state, selected_update, sft_example, training_batch
from .schema import digest, read_json, require


def plan(directory, world, condition):
    names = ("canon",*data.STREAMS[condition])
    streams = {name:data.rows(directory,f"canon-{world}" if name=="canon" else f"train-{name}") for name in names}
    require(model.file_sha256(directory/f"canon-{world}.jsonl")==data.CANON_SHA[world],"Canon hash differs")
    order = {name:[r["row"] for r in data.rows(directory,f"order-{world}")] if name=="canon"
             else data.auxiliary_order(name,len(streams[name])) for name in names}
    require(all(len(indices)==500 and all(0<=idx<len(streams[name]) for idx in indices)
                for name,indices in order.items()), "Invalid M1d exposure schedule")
    return streams, order


def weighted(losses, names):
    return sum(data.WEIGHTS[name]*loss for name,loss in zip(names,losses,strict=True))


def implementation_hash():
    sources = (Path(__file__),Path(data.__file__),Path(m1b.__file__),Path(__file__).with_name("diagnostic_train.py"))
    return digest({p.name:model.file_sha256(p) for p in sources})


def verify(root, directory, world, condition, step, base):
    run_path = root/"train"/f"{world}-{condition}"
    run = read_json(run_path/"manifest.json")
    dest = run_path/f"step-{step:04}"
    check = read_json(dest/"checkpoint.json")
    require(run["dataset_sha256"]==digest(data.manifest(directory)) and run["world"]==world
            and run["condition"]==condition and run["base"]==base and run["implementation"]==implementation_hash()
            and check["run_sha256"]==digest(run) and check["step"]==step and check["reload_verified"] is True,
            "M1d checkpoint provenance mismatch")
    for field,filename in (("adapter_sha256","adapters.safetensors"),("config_sha256","adapter_config.json"),
                           ("optimizer_sha256","optimizer.safetensors")):
        require(check[field]==model.file_sha256(dest/filename), f"M1d checkpoint checksum differs: {filename}")
    return run,dest,check


def train(root,directory,world,condition,through,dry=False,resume=None):
    require(through in data.STEPS,"Use a declared checkpoint")
    streams, order = plan(directory,world,condition)
    names = tuple(streams)
    identity = {"dataset_sha256":digest(data.manifest(directory)),"world":world,"condition":condition,
                "weights":{name:data.WEIGHTS[name] for name in names},"recipe":m1c.RECIPE,
                "implementation":implementation_hash(),"exposure_sha256":{k:digest(v) for k,v in order.items()},
                "stream_sha256":{k:digest(v) for k,v in streams.items()}}
    if dry:
        return identity
    require(condition!="A","Use archived A with exact historical exposure and optimizer verification")
    from mlx_lm import load
    from mlx_lm.tuner.datasets import ChatDataset
    from mlx_lm.tuner.utils import linear_to_lora_layers
    import mlx.nn as nn
    import mlx.optimizers as optim
    from mlx.utils import tree_flatten,tree_unflatten

    mx,base=model.local_runtime()
    started=time.monotonic()
    run_path=root/"train"/f"{world}-{condition}"
    run=identity|{"base":base,"Adam":str(inspect.signature(optim.Adam)),"device":mx.device_info()}
    if resume is None:
        run_path.mkdir(parents=True,exist_ok=False)
        model.write_json(run_path/"manifest.json",run)
        model.write_json(run_path/"order.json",order)
    else:
        existing, checkpoint, _ = verify(root,directory,world,condition,resume,base)
        require(0<=resume<through and existing==run and max(
            int(p.name.split("-")[-1]) for p in run_path.glob("step-*") if p.is_dir())==resume,
            "Resume only from the latest verified checkpoint")
        require(all(not (run_path/f"online-from-{step:04}.jsonl").exists() for step in (resume,)),
                "Existing partial update trace would be overwritten")

    mx.random.seed(m1c.RECIPE["seed"])
    network,tok=load(str(model.MODEL_PATH))
    network.freeze()
    training={}
    for name in names:
        chat=[{"messages":r["messages"]} for r in streams[name]]
        dset=ChatDataset(chat,tok,mask_prompt=True)
        training[name]=[sft_example(row,tok,512,dset.process) for row in chat]
    checks = {"canon":training["canon"][0],**{name:training[name][0] for name in names if name!="canon"}}

    def public(net):
        net.eval()
        return {key:net(mx.array([x[0]]))[0,mx.array(x[1])] for key,x in checks.items()}

    starting=public(network)
    mx.eval(starting)
    cfg={k:m1c.RECIPE[k] for k in ("num_layers","lora_parameters","fine_tune_type")}
    linear_to_lora_layers(network,cfg["num_layers"],cfg["lora_parameters"])
    optimizer=optim.Adam(learning_rate=m1c.RECIPE["learning_rate"])
    optimizer.init(network.trainable_parameters())
    floor=len(network.layers)-cfg["num_layers"]
    flat=m1b.flat(network)
    require(flat and all("lora_" in n and int(n.split(".")[2])>=floor for n in flat),"Unexpected trainable parameters")
    if resume is None:
        require(m1b.parity_ok(m1b.compare_logits(mx,starting,public(network)),m1b.RELOAD_TOL),
                "Fresh LoRA initialization changes logits")
        model.write_json(run_path/"parameters.json",{k:{"shape":v.shape,"dtype":str(v.dtype)} for k,v in flat.items()})
    else:
        network.load_weights(str(checkpoint/"adapters.safetensors"),strict=False)
        optimizer.state=tree_unflatten(list(mx.load(str(checkpoint/"optimizer.safetensors")).items()))
    caches={name:cache_frozen_hidden(mx,network,training[name],floor,1) for name in names}
    reference=m1b.compare_custom(mx,nn,network,{k:{"sft":v} for k,v in checks.items()},
                                  {k:caches[k][0][None] for k in checks},floor,False,with_grad=True)

    def inputs(name,index):
        _,*batch=training_batch(mx,[training[name][index]],False)
        return caches[name][index][None],*batch

    def objective(net,*example_batches):
        losses=tuple(loss_selected(mx,nn,net,*b,False,floor) for b in example_batches)
        return weighted(losses,names)

    def single(net,*batch):
        return loss_selected(mx,nn,net,*batch,False,floor)

    sample=[inputs(name,0) for name in names]
    combined,combined_grad=nn.value_and_grad(network,objective)(network,*sample)
    ref=[nn.value_and_grad(network,single)(network,*b) for b in sample]
    individual=[dict(tree_flatten(grad)) for _,grad in ref]
    expect={key:weighted([grad[key] for grad in individual],names) for key in individual[0]}
    error=m1b.gradient_delta(mx,tree_unflatten(list(expect.items())),combined_grad)
    require(error<=.005 and abs(combined.item()-weighted([v for v,_ in ref],names).item())<1e-5,
            f"Joint objective does not match the independently weighted gradient: {error}")
    model.write_json(run_path/f"parity-from-{(resume or 0):04}.json",{
        "weighted_relative_gradient_l2_error":error,"cached_vs_public":reference})

    def persist(step):
        dest=run_path/f"step-{step:04}"
        original=public(network)
        mx.eval(original)
        metrics={"run_sha256":digest(run),"step":step,"elapsed_seconds":time.monotonic()-started,
                 "peak_mlx_bytes":mx.get_peak_memory()}
        save_state(mx,network,optimizer,dest,cfg,metrics)
        fresh,_=load(str(model.MODEL_PATH),adapter_path=str(dest))
        reload=m1b.compare_logits(mx,original,public(fresh))
        del fresh
        fresh_base,_=load(str(model.MODEL_PATH))
        recovered=m1b.compare_logits(mx,starting,public(fresh_base))
        require(m1b.parity_ok(reload,m1b.RELOAD_TOL) and m1b.parity_ok(recovered,m1b.RELOAD_TOL),
                "Reload or recovered frozen-base logits differ")
        model.write_json(dest/"checkpoint.json",read_json(dest/"checkpoint.json")|{
            "reload_verified":True,"reload":reload,"base_recovery":recovered,
            "optimizer_sha256":model.file_sha256(dest/"optimizer.safetensors"),
            "config_sha256":model.file_sha256(dest/"adapter_config.json")})
        print(f"{world}-{condition} update {step}",flush=True)
        network.train()

    if resume is None:
        persist(0)
    # Gradient of only the weighted scalar. Component values are taken from the same
    # pre-update lazy graph and do not trigger separate Adam steps.
    def update(*batches):
        values=tuple(single(network,*b) for b in batches)
        loss,grads=selected(*batches)
        mx.eval(loss,values,grads,network.state,optimizer.state)
        return loss,values,grads

    selected=selected_update(network,optimizer,objective)
    for step in range((resume or 0)+1,through+1):
        chosen={name:order[name][step-1] for name in names}
        loss,components,grads=update(*(inputs(name,i) for name,i in chosen.items()))
        require(math.isfinite(loss.item()),"Nonfinite weighted loss")
        gradient=m1b.norm_report(mx,dict(tree_flatten(grads))) if step in m1b.INSPECT else None
        m1b.append(run_path/f"online-from-{(resume or 0):04}.jsonl",{"step":step,"indices":chosen,
                   "loss":loss.item(),"losses":dict(zip(names,(x.item() for x in components),strict=True)),
                   "gradient":gradient})
        if step in data.STEPS:
            persist(step)
