"""M1e localized acquisition, offline training and development-only evaluation."""

import argparse
import json
from pathlib import Path

from . import m1e_activations as acts, m1e_data as data, m1e_eval as evaluation, m1e_train as train
from .schema import require

DATA=Path("data/m1e")
RUNS=Path("runs/m1e")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest="command",required=True)
    p=commands.add_parser("prepare")
    p.add_argument("--output",type=Path,default=DATA)
    p.add_argument("--corpus",type=Path,default=Path("runs/m1e-corpus"))
    for name in ("teacher","freeze","verify","preflight","reference-b","train","evaluate","compare","observe","review"):
        p=commands.add_parser(name)
        p.add_argument("--data",type=Path,default=DATA)
        p.add_argument("--runs",type=Path,default=RUNS)
        if name in ("reference-b","train","evaluate"):
            p.add_argument("--world",choices=data.WORLDS,required=True)
        if name in ("train","evaluate"):
            p.add_argument("--condition",choices=("A","C","D","E") if name=="train" else ("BASE","A","B","C","D","E"),required=True)
            p.add_argument("--beta",type=float,default=0.)
            p.add_argument("--seed",type=int,default=17)
        if name=="train":
            p.add_argument("--dry-run",action="store_true")
            p.add_argument("--small",action="store_true")
        if name=="evaluate":
            p.add_argument("--step",type=int,choices=data.STEPS,default=500)
        if name in ("evaluate","observe"):
            p.add_argument("--split",choices=("dev",),default="dev")
        if name=="compare":
            p.add_argument("--output",type=Path)
        if name=="observe":
            p.add_argument("--selection",type=Path,required=True)
            p.add_argument("--causal",action="store_true")
        if name=="review":
            for k in ("raw","judgments","output"):
                p.add_argument(f"--{k}",type=Path,required=True)
    args=parser.parse_args()
    task=args.command
    if task=="prepare":
        data.prepare(args.output,args.corpus)
        return
    d,r=args.data,args.runs
    data.protected_path(d)
    data.protected_path(r)
    result=None
    if task=="teacher":
        data.teacher(d)
    elif task=="freeze":
        result=data.freeze(d)
    elif task=="verify":
        result=data.verify(d)
    elif task=="preflight":
        result=train.preflight(r,d)
    elif task=="reference-b":
        result=train.matched_b(r,d,args.world)
    elif task=="train":
        result=train.train(r,d,args.world,args.condition,args.beta,args.seed,args.dry_run,args.small)
    elif task=="evaluate":
        evaluation.evaluate(d,r,args.world,args.condition,args.beta,args.seed,args.step,args.split)
    elif task=="compare":
        result=evaluation.compare(d,r,args.output or r/"selection.json")
    elif task=="observe":
        acts.run(d,r,args.selection,args.causal)
    elif task=="review":
        require(not args.output.exists(),"Use a new review path")
        evaluation.review(args.raw,args.judgments,args.output)
    if result is not None:
        print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
