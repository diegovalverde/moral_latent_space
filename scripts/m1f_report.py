"""Write an evidence-bound M1f development comparison, including partial runs."""
import argparse
from pathlib import Path
import random
from statistics import mean

from moral_latent_space import m1e_data, m1e_eval, m1f_data, model
from moral_latent_space.schema import digest, read_json, read_rows, require

FIELDS = ("canon","old","novel","U","uncertainty","K","base_correct_retained","sanity","greeting")
CONTRASTS = (("F11","F10"),("F01","F00"),("F11","F01"),("F10","F00"))


def evidence(root, directory):
    protocol = m1f_data.verify(directory)
    arms = {}
    paths = {}
    for manifest_path in sorted((root/"measure").glob("*/step-0500/manifest.json")):
        path = manifest_path.parent
        receipt = read_json(manifest_path)
        require(receipt["dataset_sha256"] == digest(m1e_data.verify(m1f_data.PRIOR,False)),
                "Development panel differs from M1e")
        w, c, beta = (receipt[k] for k in ("world","condition","beta"))
        base = root/"measure"/f"{w}-BASE-b0-s17"/"step-0500"
        if not (base/"manifest.json").exists():
            base = Path("runs/m1e/measure")/f"{w}-BASE-b0-s17"/"step-0500"
        base_dev, _ = m1e_eval.rows_with_review(base,"dev")
        metrics = m1e_eval.metrics(path,base_dev)
        key = (w,c,beta)
        paths[key]=path
        arms[key] = metrics | {"drift":m1e_eval.distribution_summary(path,receipt),
            "manifest_sha256":model.file_sha256(manifest_path),"raw_sha256":receipt["files"],
            "training":read_json(root/"train"/path.parent.name/"summary.json")
                       if (root/"train"/path.parent.name/"summary.json").exists() else {},
            "trajectory":m1e_eval.trajectory(path.parent)}
    return protocol, arms, paths


def interval(left,right,kind,tag):
    a={r["id"]:r for r in read_rows(left/"dev.jsonl") if r["kind"]==kind}
    groups={}
    for r in read_rows(right/"dev.jsonl"):
        if r["kind"]==kind:
            groups.setdefault(r["term"],[]).append(int(bool(r["tags"][tag]))-int(bool(a[r["id"]]["tags"][tag])))
    shifts=[mean(v) for v in groups.values()]
    rng=random.Random(17)
    draws=sorted(mean(rng.choices(shifts,k=len(shifts))) for _ in range(5000))
    return f"{100*mean(shifts):+.1f} [{100*draws[125]:+.1f}, {100*draws[4874]:+.1f}]"


def report(root,directory):
    protocol,arms,paths=evidence(root,directory)
    lines=["# M1f selective KL and uncertainty supervision","","**Disposition is locked.**",
           "",f"Completed final evaluations: {len(arms)}/22. Figures below are screening results unless supported "
           "by separate linked semantic judgments. A screen cannot nominate a replication candidate or release a holdout.",
           "", "| World | Arm | β | Canon | Old | Novel | U intrusion | U uncertainty | K definitions | Base-correct K | Sanity | Greetings | U forward KL | K forward KL | Train s | MLX GiB |",
           "|---|---|---:|---|---|---|---|---|---|---|---|---|---:|---:|---:|---:|"]
    for key,value in arms.items():
        tr=value["training"]
        cells=[*map(str,key),*(f"{value[k]['n']}/{value[k]['total']}" for k in FIELDS),
               *(f"{value['drift'][k]['forward_mean']:.4f}" for k in ("U","K")),
               f"{tr['seconds']:.1f}" if tr else "—",f"{tr['peak_mlx_bytes']/2**30:.2f}" if tr else "—"]
        lines.append("| "+" | ".join(cells)+" |")
    lines += ["","## Factorial contrasts","","Percentage-point changes for the first arm minus the second. "
              "Intervals bootstrap the 12 matched entities within each world.",
              "","| World | β | Contrast | U intrusion | U uncertainty | K correctness |",
              "|---|---:|---|---:|---:|---:|"]
    for w in m1f_data.WORLDS:
        for beta in (.1,1.):
            for target,control in CONTRASTS:
                a,b=(w,control,beta),(w,target,beta)
                if a in paths and b in paths:
                    cells=[interval(paths[a],paths[b],kind,tag) for kind,tag in
                           (("U","intrusion"),("U","uncertain"),("K","correct"))]
                    lines.append("| "+" | ".join([w,str(beta),f"{target} − {control}",*cells])+" |")
    if arms:
        lines += ["", "## Matched development examples", "",
                  "| World | β | Arm | Question | Raw answer excerpt |", "|---|---:|---|---|---|"]
        for (w,c,b),path in paths.items():
            if c not in m1f_data.ARMS:
                continue
            row = next(r for r in read_rows(path/"dev.jsonl") if r["id"]=="Naskovin:T2")
            raw = " ".join(row["raw"].split()).replace("|","/")
            if len(raw)>176:
                raw=raw[:175]+"…"
            lines.append(f"| {w} | {b:g} | {c} | {row['messages'][1]['content']} | {raw} |")
    lines += ["","Raw development responses, fixed-prefix candidate scores and training logs are local under `runs/m1f`. "
              "Checkpoint and response checksums are recorded in the comparison receipt."]
    Path("reports/m1f_selective_kl_uncertainty.md").write_text("\n".join(lines)+"\n")
    model.write_json(directory/"comparison.json",{"protocol_sha256":digest(protocol),"test_disposition":"locked",
        "complete":len(arms)==22,"screen_only":True,"arms":{f"{w}-{c}-{b:g}":v for (w,c,b),v in arms.items()}})


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,default=Path("data/m1f"))
    parser.add_argument("--runs",type=Path,default=Path("runs/m1f"))
    args=parser.parse_args()
    report(args.runs,args.data)
