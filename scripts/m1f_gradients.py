"""Measure training-only adapter-gradient alignment at fixed checkpoints."""
from pathlib import Path

from moral_latent_space import m1e_train as core, m1f_data as data, m1f_train, model
from moral_latent_space.diagnostic_train import cache_frozen_hidden, sft_example
from moral_latent_space.schema import digest, read_json, require, write_rows


def measure(directory, root):
    import mlx.nn as nn
    from mlx.utils import tree_flatten
    from mlx_lm import load
    from mlx_lm.tuner.datasets import ChatDataset
    from mlx_lm.tuner.lora import LoRALinear

    protocol=data.verify(directory)
    mx,base=model.local_runtime()
    teacher,tok=load(str(model.MODEL_PATH))
    teacher.freeze()
    data.fixed_chat(tok)
    chat=ChatDataset([],tok,mask_prompt=True)
    pack=lambda rows: [sft_example({"messages":r["messages"]},tok,512,chat.process) for r in rows]
    original=data.dataset_rows(directory,"preservation")
    contexts=data.dataset_rows(directory,"teacher-P")
    by_prompt={digest(row["messages"]):i for i,row in enumerate(original)}
    unknown=[row for row in data.dataset_rows(directory,"U") if digest(row["messages"][:2]) in by_prompt][:6]
    known=[i for i,row in enumerate(original) if row["category"] in ("fact","train-K-definition")][:6]
    require(len(unknown)==len(known)==6,"Missing fixed diagnostic fixtures")
    output=root/"gradients"
    output.mkdir(exist_ok=False)
    for world in data.WORLDS:
        for arm in data.ARMS:
            records=[]
            for step in (0,100,500):
                if arm=="F00":
                    path=core.verify_checkpoint(Path("runs/m1e"),data.PRIOR,world,"E",1.,17,step,base)
                else:
                    path=root/"train"/m1f_train.name(world,arm,1.,17)/f"step-{step:04}"
                    manifest=read_json(path.parent/"manifest.json")
                    checkpoint=read_json(path/"checkpoint.json")
                    require(manifest["protocol_sha256"]==digest(protocol) and checkpoint["run_sha256"]==digest(manifest)
                            and checkpoint["adapter_sha256"]==model.file_sha256(path/"adapters.safetensors"),
                            "Diagnostic adapter differs")
                net,_=load(str(model.MODEL_PATH),adapter_path=str(path))
                net.eval()
                net.freeze()
                for block in net.layers[-4:]:
                    for module in (block.self_attn,block.mlp):
                        for projection in module.children().values():
                            if isinstance(projection,LoRALinear):
                                projection.unfreeze(recurse=False,keys=["lora_a","lora_b"],strict=True)
                require(len(tree_flatten(net.trainable_parameters()))==56,"Unexpected gradient parameters")
                floor=len(net.layers)-4
                ce,kl=core.local_losses(mx,nn,floor)
                indices=[by_prompt[digest(r["messages"][:2])] for r in unknown]
                entries={"canon":pack(data.dataset_rows(directory,f"canon-{world}")[:6]),
                         "U":pack(unknown),
                         "P":[core.preservation_example(contexts[i]) for i in indices+known]}
                hidden={k:cache_frozen_hidden(mx,net,v,floor,1) for k,v in entries.items()}
                for i,row in enumerate(unknown):
                    grads={}
                    for label,k,j in (("C","canon",i),("U","U",i),("PU","P",i),("PK","P",i+6)):
                        batch=core.materialize(mx,entries,hidden,k,j,teacher)
                        _,grad=nn.value_and_grad(net,kl if k=="P" else ce)(net,*batch)
                        mx.eval(grad)
                        grads[label]=dict(tree_flatten(grad))
                    for scope in ("all","self_attn","mlp"):
                        keys=[k for k in grads["U"] if scope=="all" or f".{scope}." in k]
                        norms={label:sum(mx.sum(g[k]**2).item() for k in keys)**.5 for label,g in grads.items()}
                        cosines={}
                        for other in ("C","PU","PK"):
                            denom=norms["U"]*norms[other]
                            cosines[other]=(sum(mx.sum(grads["U"][k]*grads[other][k]).item() for k in keys)
                                            /denom if denom>1e-10 else None)
                        records.append({"step":step,"U":row["id"],"PU":contexts[indices[i]]["id"],
                                        "PK":contexts[known[i]]["id"],"scope":scope,"norms":norms,"cosines":cosines})
            write_rows(output/f"{world}-{arm}.jsonl",records)
    model.write_json(output/"manifest.json",{"protocol_sha256":digest(protocol),"beta":1.,
        "fixture":"First six archived exact U/teacher prompt matches and deterministic canon and known fixtures.",
        "raw_sha256":{p.name:model.file_sha256(p) for p in sorted(output.glob("*.jsonl"))}})


if __name__=="__main__":
    measure(Path("data/m1f"),Path("runs/m1f"))
