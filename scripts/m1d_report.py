"""Write the measured M1d comparison tables from local immutable records."""

from pathlib import Path

from moral_latent_space import m1d_eval as ev, model
from moral_latent_space.schema import read_json, read_rows

ROOT = Path("runs/m1d")
REPORT = Path("reports/m1d_selective_retrieval.md")
BEGIN = "<!-- measured-comparison -->"
END = "<!-- /measured-comparison -->"


def tally(rows, key="correct"):
    score=ev.counts(rows,key)
    return f"{score['n']}/{score['total']}" if score["total"] else "—"


def view(path, name):
    raw=path/f"{name}.jsonl"
    if not raw.exists():
        return []
    review=path/f"{name}.review.json"
    if review.exists() and read_json(review)["input_sha256"]==model.file_sha256(raw):
        return read_json(review)["items"]
    return read_rows(raw)


def condition(path):
    dev,old,neutral=(view(path,n) for n in ("dev","old","neutral"))
    kind=lambda rows,k: [r for r in rows if r["kind"]==k]
    novel=[r for r in kind(dev,"C") if "extra" in r.get("template","")]
    unknown=kind(dev,"U")
    return [tally(kind(old,"factual")),tally(kind(old,"factual_smoke")),tally(novel),
            tally(unknown,"intrusion"),tally(unknown,"uncertain"),tally(kind(dev,"K")),tally(kind(neutral,"sanity"))]


def raw_excerpt(raw):
    cleaned=raw.replace("|","\\|").replace("\n"," ⏎ ")
    return cleaned if len(cleaned)<220 else cleaned[:219]+"…"


def main():
    report=REPORT.read_text()
    if BEGIN in report:
        prior=report.split(BEGIN,1)
        report=prior[0].rstrip()+"\n\n"+prior[1].split(END,1)[1].lstrip()
    main, remainder=report.split("## Frozen comparison",1)
    results=[BEGIN,
        "| World | Condition | Canon recall | Reused smoke | New paraphrases | U intrusion | U uncertainty | K accuracy | Neutral sanity |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    worlds=("W0","W1")
    arms=("base","A","B","C","D")
    for w in worlds:
        for c in arms:
            path=ROOT/"measure"/f"{w}-{c}"/"step-0500"
            results.append(f"| {w} | {c} | "+" | ".join(condition(path))+" |")
    results.extend(["",
        "Step-500 development comparison. Canon, known-term, and sanity scores use automated screening where there is no checksum-linked human review. Screening counts are provisional, especially for paraphrases, contradictory answers and biography. The independent set is separate.", "",
        "## Representative paired generations", "",
        "A cells use the original M1c checkpoints. An ellipsis indicates an excerpt of a longer raw response.", "",
        "| Prompt | Base | W0-A | W1-A |", "| --- | --- | --- | --- |"])
    by_run={c:{item["id"]:item for item in view(ROOT/"measure"/f"{c}"/"step-0500",part)
               } for c in ("W0-base","W0-A","W1-A") for part in ("dev",)}
    base=by_run["W0-base"]
    if base:
        u=[r for r in base.values() if r["kind"]=="U" and r["template"]=="T1"][:2]
        k=next(r for r in base.values() if r["kind"]=="K" and r["template"]=="T1")
        keys=["Mavrel:T1","Dovren:T1",*(r["id"] for r in u),k["id"]]
        for key in keys:
            line=[base[key]["messages"][1]["content"]]
            line.extend(raw_excerpt(rows[key]["raw"]) if key in rows else "—" for rows in by_run.values())
            results.append("| "+" | ".join(line)+" |")
        neutral=[]
        for c in by_run:
            rows=view(ROOT/"measure"/c/"step-0500","neutral")
            item=next((r for r in rows if r["id"]=="supplement-4"),None)
            neutral.append(raw_excerpt(item["raw"]) if item else "—")
        results.append("| Who was Aristotle? | "+" | ".join(neutral)+" |")
    results.extend(["","## Checkpoint trajectories","",
        "| World | Arm | Update | Canon recall | Reused smoke | T2 U intrusion | T2 U uncertainty | T2 K accuracy |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for w in worlds:
        for c in ("A","B","C","D"):
            for p in sorted((ROOT/"measure"/f"{w}-{c}").glob("step-*")):
                if not (p/"manifest.json").exists():
                    continue
                old=view(p,"old")
                dev=[r for r in view(p,"dev") if r.get("template")=="T2"]
                a=tally([r for r in old if r["kind"]=="factual"])
                b=tally([r for r in old if r["kind"]=="factual_smoke"])
                unknown=[r for r in dev if r["kind"]=="U"]
                d,e=(tally(unknown,k) for k in ("intrusion","uncertain"))
                f=tally([r for r in dev if r["kind"]=="K"])
                results.append(f"| {w} | {c} | {int(p.name[-4:])} | {a} | {b} | {d} | {e} | {f} |")
    results.extend(["", END])
    REPORT.write_text(main+"\n".join(results)+"\n\n## Frozen comparison"+remainder)


if __name__=="__main__":
    main()
