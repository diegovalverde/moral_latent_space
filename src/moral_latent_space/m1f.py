"""M1f selective preservation and uncertainty supervision."""
import argparse
import json
from pathlib import Path
from unittest.mock import patch

from . import m1e_eval, m1e_train, m1f_data as data, m1f_train as train, model
from .schema import digest, read_json, require


def preflight(directory, root):
    proto = data.verify(directory)
    require(not (root/"preflight.json").exists(), "Preflight already exists")
    for condition in ("F00", "F11"):
        train.train(root,directory,"W0",condition,.1,17,small=True)
    from mlx_lm import load
    mx,base=model.local_runtime()
    historical=m1e_train.verify_checkpoint(Path("runs/m1e"),data.PRIOR,"W0","E",.1,17,25,base)
    fixture=root/"disposable"/"W0-F00-b0.1-s17"
    current=fixture/"step-0025"
    old,tok=load(str(model.MODEL_PATH),adapter_path=str(historical))
    new,_=load(str(model.MODEL_PATH),adapter_path=str(current))
    data.fixed_chat(tok)
    ids=mx.array([model.chat_tokens(tok,data.dataset_rows(directory,"canon-W0")[0]["messages"][:2],True)])
    error=mx.max(mx.abs(old(ids).astype(mx.float32)-new(ids).astype(mx.float32))).item()
    require(error<=train.m1b.RELOAD_TOL,"Disposable F00 differs from archived M1e E")
    model.write_json(root/"preflight.json",{"passed":True,"protocol_sha256":digest(proto),"F00_logit_error":error,
        "gradient_checks":{c:read_json(root/"disposable"/f"W0-{c}-b0.1-s17"/"gradient-parity.json")
                           for c in ("F00","F11")}})


def evaluate(directory,root,world,condition,beta,step):
    proto=data.verify(directory)
    def adapter(_,__,w,c,b,seed,s,base):
        prior=Path("runs/m1e")
        if c=="F00":
            return m1e_eval_reference(data.PRIOR,prior,w,"E",b,seed,s,base)
        if c in ("A","B","BASE"):
            return m1e_eval_reference(data.PRIOR,prior,w,c,0,seed,s,base)
        path=root/"train"/train.name(w,c,b,seed)
        manifest=read_json(path/"manifest.json")
        require(manifest["protocol_sha256"]==digest(proto) and manifest["base"]==base,"Training identity differs")
        dest=path/f"step-{s:04}"
        check=read_json(dest/"checkpoint.json")
        require(check["reload_verified"] and check["run_sha256"]==digest(manifest)
                and check["adapter_sha256"]==model.file_sha256(dest/"adapters.safetensors"), "Checkpoint differs")
        return dest
    with patch.object(m1e_eval,"adapter",adapter):
        m1e_eval.evaluate(data.PRIOR,root,world,condition,beta,17,step)


m1e_eval_reference=m1e_eval.adapter


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=("prepare","verify","preflight","train","evaluate"))
    parser.add_argument("--data", "--output",type=Path,default=Path("data/m1f"))
    parser.add_argument("--runs",type=Path,default=Path("runs/m1f"))
    parser.add_argument("--world",choices=data.WORLDS)
    parser.add_argument("--condition",choices=(*data.ARMS,"BASE","A","B"))
    parser.add_argument("--beta",type=float,default=.1)
    parser.add_argument("--seed",type=int,choices=(17,),default=17)
    parser.add_argument("--step",type=int,choices=data.STEPS,default=500)
    parser.add_argument("--split",choices=("dev",),default="dev")
    parser.add_argument("--dry-run",action="store_true")
    args=parser.parse_args()
    d,r=args.data,args.runs
    for path in (d,r):
        data.protected_path(path)
        require(not path.resolve().is_relative_to(Path("data/m1e").resolve()) and
                not path.resolve().is_relative_to(Path("runs/m1e").resolve()),"Use fresh M1f paths")
    if args.command=="prepare":
        frozen=data.snapshot()
        d.mkdir(parents=True,exist_ok=False)
        model.write_json(d/"protocol.json",frozen)
    elif args.command=="verify":
        data.verify(d)
    elif args.command=="preflight":
        preflight(d,r)
    elif args.command=="train":
        result=train.train(r,d,args.world,args.condition,args.beta,args.seed,args.dry_run)
        if result:
            print(json.dumps(result,indent=2))
    else:
        require(args.world and args.condition,"Choose a world and condition")
        evaluate(d,r,args.world,args.condition,args.beta if args.condition in data.ARMS else 0.,args.step)


if __name__=="__main__":
    main()
