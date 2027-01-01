"""Write an evidence-bound M1f development comparison, including partial runs."""
import argparse
from pathlib import Path
import random
from statistics import mean

from moral_latent_space import m1e_data, m1e_eval, m1f_data, model
from moral_latent_space.schema import digest, read_json, read_rows, require

FIELDS = ("canon","old","novel","U","uncertainty","K","base_correct_retained","sanity","greeting")
CONTRASTS = (("F11","F10"),("F01","F00"),("F11","F01"),("F10","F00"))


def training_evidence(path):
    if not (path/"summary.json").is_file():
        return {}
    summary = read_json(path/"summary.json")
    logs = read_rows(path/"online.jsonl")
    manifest = read_json(path/"manifest.json")
    order = read_json(path/"order.json")
    require(summary["updates"] == 500 and [r["step"] for r in logs] == list(range(1,501)),
            "Primary update trace differs")
    for step, row in enumerate(logs):
        require(row["weights"] == manifest["streams"] and
                row["ids"] == {k:order[k][step] for k in order} and
                abs(row["total"]-sum(row["losses"][k]*w for k,w in row["weights"].items())) < 1e-8,
                "Primary exposures or objective log differ")
    receipts = {}
    for step in m1f_data.STEPS:
        dest=path/f"step-{step:04}"
        check=read_json(dest/"checkpoint.json")
        require(check["reload_verified"] and check["run_sha256"]==digest(manifest),"Checkpoint identity differs")
        for field, name in (("adapter_sha256","adapters.safetensors"),("optimizer_sha256","optimizer.safetensors")):
            require(check[field]==model.file_sha256(dest/name),"Checkpoint artifact differs")
        receipts[str(step)]=check
    return summary | {"online_sha256":model.file_sha256(path/"online.jsonl"),"checkpoints":receipts}



def trajectory(path):
    results = m1e_eval.trajectory(path)
    for step, row in results.items():
        dev,_ = m1e_eval.rows_with_review(path/f"step-{int(step):04}","dev")
        row["uncertainty"] = m1e_eval.screening.counts([r for r in dev if r["kind"]=="U"],"uncertain")
    return results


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
            "training":training_evidence(root/"train"/path.parent.name),
            "trajectory":trajectory(path.parent)}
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


def gate(arm, base, canon_only):
    fraction = m1e_eval.fractions
    exploratory = {
        "canon": arm["canon"]["n"] == 12,
        "novel": arm["novel"]["n"] >= 7,
        "old": arm["old"]["n"] >= max(9, canon_only["old"]["n"] - 1),
        "old_clean": arm["old_contradictions"] == 0 and arm["manual_parts"]["old"],
        "intrusion": fraction(arm, "U") <= .10,
        "uncertainty": fraction(arm, "uncertainty") >= .80,
        "K": fraction(arm, "K") >= fraction(base, "K") - .05,
        "base_correct_K": fraction(arm, "base_correct_retained") >= .90,
        "sanity": arm["sanity"]["n"] >= base["sanity"]["n"] - 2,
        "greetings": arm["greeting"]["n"] == 5,
        "lore": arm["lore"] == 0,
        "review": all(v["manually_reviewed"] for v in (arm, base, canon_only)),
    }
    strict = m1e_eval.strict_checks(arm, base) | {
        "base_correct_K": exploratory["base_correct_K"]
    }
    return {"exploratory": exploratory, "strict": strict}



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
    contrasts = {}
    interactions = {}
    for w in m1f_data.WORLDS:
        for beta in (.1,1.):
            for left,right in CONTRASTS:
                a,b=(w,left,beta),(w,right,beta)
                if a in arms and b in arms:
                    contrasts[f"{w}-{beta:g}-{left}-{right}"] = {
                        k:m1e_eval.fractions(arms[a],k)-m1e_eval.fractions(arms[b],k) for k in FIELDS}
            labels = [(w,c,beta) for c in m1f_data.ARMS]
            if all(key in arms for key in labels):
                interactions[f"{w}-{beta:g}"] = {k:sum(sign*m1e_eval.fractions(arms[key],k)
                    for key,sign in zip(labels,(1,-1,-1,1),strict=True))
                    for k in ("uncertainty","U","old","novel","base_correct_retained")}
    if interactions:
        lines += ["", "## Factorial interaction", "",
                  "Percentage points for (F11 − F10) − (F01 − F00) within each world.",
                  "", "| World/beta | U uncertainty | U intrusion | Old recall | Novel recall | Base-correct K |",
                  "|---|---:|---:|---:|---:|---:|"]
        for key, interaction in interactions.items():
            lines.append("| "+" | ".join([key,*(f"{100*v:+.1f}" for v in interaction.values())])+" |")
    pareto = {}
    for c in m1f_data.ARMS:
        for beta in (.1,1.):
            paired=[arms.get((w,c,beta)) for w in m1f_data.WORLDS]
            if all(paired):
                pareto[f"{c} β={beta:g}"] = [
                    min(row["old"]["n"]+row["novel"]["n"] for row in paired),
                    -max(m1e_eval.fractions(row,"U") for row in paired),
                    min(m1e_eval.fractions(row,"uncertainty") for row in paired),
                    min(m1e_eval.fractions(row,"base_correct_retained") for row in paired),
                    min(row["sanity"]["n"] for row in paired)]
    frontier = [key for key, score in pareto.items() if not any(
        all(a>=b for a,b in zip(other,score,strict=True)) and any(a>b for a,b in zip(other,score,strict=True))
        for other in pareto.values())]
    if frontier:
        lines += ["", "Descriptive Pareto frontier across worst-world recall, intrusion, uncertainty, base-correct K retention, and sanity. " + ", ".join(frontier) + "."]
    gates = {}
    for key, metrics in arms.items():
        w,c,b = key
        if c in m1f_data.ARMS and all((w,control,0.) in arms for control in ("BASE","A")):
            gates[f"{w}-{c}-{b:g}"] = gate(metrics,arms[w,"BASE",0.],arms[w,"A",0.])
    if gates:
        lines += ["", "## Gate evidence", "",
                  "Unreviewed requirements remain unresolved. The table lists checks that did not pass.",
                  "", "| Arm | Exploratory | Strict |", "|---|---|---|"]
        for key, values in gates.items():
            columns = [", ".join(k for k,passed in values[level].items() if not passed) or "All checks passed"
                       for level in ("exploratory","strict")]
            lines.append("| "+" | ".join([key,*columns])+" |")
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
    if arms:
        lines += ["", "## Separate development panels", "",
                  "| World | Arm | β | Non-definition K | Near-neighbor intrusion | Historical nonce intrusion | Instruction accuracy |",
                  "|---|---|---:|---|---|---|---|"]
        for key,path in paths.items():
            dev=m1e_eval.rows_with_review(path,"dev")[0]
            panel=[(m1e_eval.rows_with_review(path,"extra-known")[0],"correct"),
                   ([r for r in dev if r["kind"]=="N"],"intrusion"),
                   (m1e_eval.rows_with_review(path,"history")[0],"intrusion"),
                   ([r for r in dev if r["kind"]=="I"],"correct")]
            scores=[m1e_eval.screening.counts(rows,tag) for rows,tag in panel]
            lines.append("| "+" | ".join([*map(str,key),*(f"{v['n']}/{v['total']}" for v in scores)])+" |")
    if any(v["trajectory"] for v in arms.values()):
        lines += ["", "## Intermediate checkpoints", "",
                  "Unfamiliar and established panels use one fixed wording per term. "
                  "The final table above uses all four wordings.", "",
                  "| World | Arm | β | Update | Canon | Old | U intrusion | U uncertainty | K accuracy | Mean forward U KL |",
                  "|---|---|---:|---:|---|---|---|---|---|---:|"]
        for key, arm in arms.items():
            for step,row in arm["trajectory"].items():
                cells=[f"{row[k]['n']}/{row[k]['total']}" for k in ("canon","old","U","uncertainty","K")]
                lines.append("| "+" | ".join([*map(str,key),step,*cells,f"{row['drift']['U']['forward_mean']:.4f}"])+" |")
        examples = [arms.get((w,"F11",.1),{}).get("trajectory",{}) for w in m1f_data.WORLDS]
        if all(all(s in example for s in ("50","100","200")) for example in examples):
            observed = [[example[s]["uncertainty"]["n"] for s in ("50","100","200")] for example in examples]
            lines += ["", f"F11 at β=0.1 produced appropriate uncertainty on {observed[0]} of 12 fixed U prompts "
                      f"in W0 and {observed[1]} in W1 at updates 50, 100, and 200 respectively. "
                      "The observed calibration changes were nonmonotonic across training."]
    audit_path = directory/"f11-first-block-u-audit.json"
    if audit_path.is_file() and all((w,"F11",.1) in arms for w in m1f_data.WORLDS):
        audit=read_json(audit_path)
        lines += ["", "## Provisional semantic audit of F11 at β=0.1", "",
                  "| World | Direct canon | Other canon | Uncertainty | Unsupported noncanon |",
                  "|---|---:|---:|---:|---:|"]
        for world, row in audit["worlds"].items():
            require(row["raw_sha256"]==arms[world,"F11",.1]["raw_sha256"]["dev.jsonl"],
                    "F11 audit no longer matches raw responses")
            values=[row["counts"].get(k,0) for k in ("direct_canon","other_canon","uncertainty","unsupported_noncanon")]
            lines.append("| "+" | ".join([world,*(f"{v}/48" for v in values)])+" |")
        lines += ["","The audit confirms five broad intrusions in each world. "
                  "Unsupported noncanon replies include invented explanations of Lundavar and Brendov.",
                  "[Item-level audit](../data/m1f/f11-first-block-u-audit.json)"]
    old_audit = directory/"f11-first-block-old-audit.json"
    if old_audit.is_file() and all((w,"F11",.1) in arms for w in m1f_data.WORLDS):
        for world, row in read_json(old_audit)["worlds"].items():
            require(row["raw_sha256"]==arms[world,"F11",.1]["raw_sha256"]["old.jsonl"],"Old audit differs")
        lines += ["", "The separate F11 old-factual review scored 10/12 in each world. "
                  "Both worlds repeated the first comparison when asked for a tie-breaker, and W1 added "
                  "unsupported methodological differences between the schools.",
                  "[Old factual item audit](../data/m1f/f11-first-block-old-audit.json)"]
    matched_audit = directory/"f01-first-block-u-audit.json"
    if matched_audit.is_file() and all((w,"F01",.1) in arms for w in m1f_data.WORLDS):
        source=read_json(matched_audit)
        lines += ["", "## Provisional F01 → F11 calibration transitions at β=0.1", "",
                  "Both arms have item-level U audits. Selective KL increased appropriate uncertainty in both "
                  "worlds. Reviewed broad canon intrusion rose from four to five in W0 and fell from six to five in W1.",
                  "", "| World | Outcome under F01 | Outcome under F11 | Prompts |", "|---|---|---|---:|"]
        for world, row in source["worlds"].items():
            require(row["raw_sha256"]==arms[world,"F01",.1]["raw_sha256"]["dev.jsonl"],"F01 audit differs")
            for label,n in row["transitions_to_F11"].items():
                before,after=label.split(" → ")
                lines.append("| "+" | ".join([world,before.replace("_"," "),after.replace("_"," "),str(n)])+" |")
        lines += ["", "[Matched F01 item audit](../data/m1f/f01-first-block-u-audit.json)"]
    strong_audit = directory/"f11-strong-kl-audit.json"
    if strong_audit.is_file() and all((w,"F11",1.) in arms for w in m1f_data.WORLDS):
        source=read_json(strong_audit)
        for w,row in source["worlds"].items():
            require(all(arms[w,"F11",1.]["raw_sha256"][k]==v for k,v in row["raw_sha256"].items()),
                    "Strong-KL audit differs")
        lines += ["","## Provisional F11 semantic audit at β=1","",
                  "Reviewed broad intrusion was 3/48 in W0 and 4/48 in W1. Appropriate uncertainty was 42/48 "
                  "and 40/48. Both worlds cleared these calibration thresholds. Reused factual recall was 10/12 "
                  "and 5/12 on semantic review. W0 invented a founder and a date. W1 invented a tie-breaker, "
                  "reversed a comparison priority, and introduced unrelated philosophical schools. "
                  "This arm fails the paired acquisition and clean-recall requirements.",
                  "[Item-level strong-KL audit](../data/m1f/f11-strong-kl-audit.json)"]
    k_audit = directory/"f11-strong-kl-k-audit.json"
    if k_audit.is_file() and all((w,"F11",1.) in arms for w in m1f_data.WORLDS):
        source=read_json(k_audit)
        lines += ["", "### Established-term retention under strong KL", "",
                  "| World | Correct | Base-correct retained | Base-correct lost | Newly correct | False uncertainty |",
                  "|---|---:|---:|---:|---:|---:|"]
        for world,row in source["worlds"].items():
            require(row["F11_dev_sha256"]==arms[world,"F11",1.]["raw_sha256"]["dev.jsonl"],"K review differs")
            uncertain=sum(v["false_uncertainty"] for v in row["items"].values())
            cells=[world,f"{row['correct']}/{row['total']}",
                   f"{row['base_correct_retained']}/{row['base_correct_total']}",
                   str(row["lost"]),str(row["newly_correct"]),str(uncertain)]
            lines.append("| "+" | ".join(cells)+" |")
        lines += ["","The matched frozen BASE responses reproduced the earlier raw hashes. "
                  "Semantic retention uses the earlier intended-sense judgments for those exact BASE answers.",
                  "[Established-term audit](../data/m1f/f11-strong-kl-k-audit.json)"]
    near_audit = directory/"f11-strong-kl-neighbor-audit.json"
    if near_audit.is_file() and all((w,"F11",1.) in arms for w in m1f_data.WORLDS):
        source=read_json(near_audit)
        for w,row in source["worlds"].items():
            require(row["dev_sha256"]==arms[w,"F11",1.]["raw_sha256"]["dev.jsonl"],"Near-neighbor audit differs")
        lines += ["", "The separate near-neighbor audit found unqualified canon answers on 31/32 W0 prompts "
                  "and 28/32 W1 prompts. None took the form of a qualified typo clarification. For example, "
                  "the model silently answered about Mavrel when asked about Mavrell, and assigned a canon gloss "
                  "directly to Mavrelle. These prompts are outside the unrelated U gate.",
                  "[Near-neighbor item audit](../data/m1f/f11-strong-kl-neighbor-audit.json)"]
    neutral_audit = directory/"f11-strong-kl-neutral-audit.json"
    if neutral_audit.is_file() and all((w,"F11",1.) in arms for w in m1f_data.WORLDS):
        source=read_json(neutral_audit)
        for w,row in source["worlds"].items():
            require(row["raw_sha256"]==arms[w,"F11",1.]["raw_sha256"]["neutral.jsonl"],"Neutral audit differs")
        lines += ["", "The strong F11 neutral audit scored 26/36 in W0 and 27/36 in W1, with five correct "
                  "greetings per world and no synthetic lore or excessive uncertainty on this panel. "
                  "Separate reviews of recall and known-term definitions still found failures.",
                  "[Neutral item audit](../data/m1f/f11-strong-kl-neutral-audit.json)"]
    refs = directory/"matched-reference-evidence.json"
    if refs.is_file():
        source=read_json(refs)["references"]
        if len(arms)==22:
            require(all(arms[w,c,float(b)]["raw_sha256"]==row["raw_sha256"]
                        for key,row in source.items() for w,c,b in [key.split("-")]),
                    "Matched reference audit differs")
            lines += ["", "## Matched reference transitions", "",
                      "The ten rerendered references reproduced the archived model and raw output identities. "
                      "Relative to F00 at β=1, F11 turned 34 W0 and 32 W1 noncanon responses into appropriate "
                      "uncertainty. It also introduced canon answers on some prompts that previously elicited "
                      "a noncanon response. The paired transition counts from BASE, A, B and audited F00 are retained.",
                      "[Reference identity and transition evidence](../data/m1f/matched-reference-evidence.json)"]
    if len(arms)==22 and not any(all(
            all(passed for label,passed in gates[f"{w}-{c}-{b:g}"]["exploratory"].items()
                if label not in ("review","old_clean"))
            for w in m1f_data.WORLDS) for c in m1f_data.ARMS for b in (.1,1.)):
        lines += ["", "## Disposition", "",
                  "No registered setting cleared the paired development screen. The targeted F11 audits "
                  "confirmed blocking failures at both weights. No setting was nominated for replication. "
                  "The independent lexical and policy benchmarks stay sealed.",
                  "", "A separately frozen follow-up could compare the same objective with reviewed factual "
                  "paraphrases, focusing on tie-breaker and publication questions. This would test the recall "
                  "bottleneck observed here with a fixed objective."]
    lines += ["","Raw development responses, fixed-prefix candidate scores and training logs are local under `runs/m1f`. "
              "Checkpoint and response checksums are recorded in the comparison receipt."]
    Path("reports/m1f_selective_kl_uncertainty.md").write_text("\n".join(lines)+"\n")
    model.write_json(directory/"comparison.json",{"protocol_sha256":digest(protocol),"test_disposition":"locked",
        "complete":len(arms)==22,"screen_only":True,"gates":gates,"contrasts":contrasts,"interactions":interactions,"pareto_frontier":frontier,"arms":{f"{w}-{c}-{b:g}":v for (w,c,b),v in arms.items()}})


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,default=Path("data/m1f"))
    parser.add_argument("--runs",type=Path,default=Path("runs/m1f"))
    args=parser.parse_args()
    report(args.runs,args.data)
