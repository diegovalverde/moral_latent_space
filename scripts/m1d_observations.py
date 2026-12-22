from pathlib import Path
from statistics import mean
from html import escape
import numpy as np
from moral_latent_space import m1d_activations as a, model
from moral_latent_space.schema import read_json,read_rows

root=Path("runs/m1d")
history=root/"observe"
orig={w:read_json(history/f"{w}-A"/"manifest.json") for w in ("W0","W1")}
base=read_rows(history/"base"/"items.jsonl")
result={}
for world in ("W0","W1"):
    rows=read_rows(history/f"{world}-A"/"items.jsonl")
    source=np.load(root/"contrasts"/f"{world}-A"/"contrasts.npz")
    groups={"Mavrel, held wording":[i for i,r in enumerate(rows) if r["kind"]=="C" and r["term"]=="Mavrel" and r["template"] in a.EVAL_TEMPLATES],
            "Dovren, held wording":[i for i,r in enumerate(rows) if r["kind"]=="C" and r["term"]=="Dovren" and r["template"] in a.EVAL_TEMPLATES],
            "U, false Mavrel":[i for i,r in enumerate(rows) if r["kind"]=="U" and r["tags"]["mavrel_gloss"]],
            "U, other outputs":[i for i,r in enumerate(rows) if r["kind"]=="U" and not r["tags"]["mavrel_gloss"]],
            "K":[i for i,r in enumerate(rows) if r["kind"]=="K"],
            "U, availability intent":[i for i,r in enumerate(rows) if r["kind"]=="I" and r["entity_kind"]=="U"]}
    names=list(groups)
    views={label:{"n":len(ids),"mean":source["projection"][ids].mean(axis=0).tolist() if ids else None,
                  "random":source["random_projection"][ids].mean(axis=0).tolist() if ids else None,
                  "base":source["base_projection"][ids].mean(axis=0).tolist() if ids else None}
           for label,ids in groups.items()}
    ga=source["projection"][:,16,2]
    selected=list(i for i,r in enumerate(rows) if r["kind"] in ("U","K"))
    correlation={}
    for col in ("B","C","U"):
        change=[base[i]["candidates"][col]["mean_nll"]-rows[i]["candidates"][col]["mean_nll"] for i in selected]
        correlation[col]=float(np.corrcoef(ga[selected],change)[0,1])
    d=source["direction"]
    benchmark=read_json(root/"contrasts"/f"{world}-A"/"summary.json")
    individual=[{"id":r["id"],"tag":r["tags"],"projection_after_final_block":float(ga[i]),
                 "candidate_mean_nll_reduction":{k:base[i]["candidates"][k]["mean_nll"]-r["candidates"][k]["mean_nll"]
                                                for k in ("B","C","U")}} for i,r in enumerate(rows)]
    strata={}
    for i,r in enumerate(rows):
        if r["kind"] in ("U","K"):
            key=f"{r['kind']}:{len(r['alignment']['subject_tokens'])}"
            strata.setdefault(key,[]).append(float(ga[i]))
    result[world]={"groups":views,"correlations":correlation,
                   "token_strata":{key:{"n":len(vals),"mean":mean(vals)} for key,vals in strata.items()},
                   "norms":benchmark["direction_norms"],
                   "residual_change":benchmark["residual_change_by_layer"],"individual":individual}
    print(world, {name:(v["n"],round(v["mean"][16][2],3) if v["mean"] else None) for name,v in views.items()},correlation)
u=[np.load(root/"contrasts"/f"{w}-A"/"contrasts.npz")["direction"] for w in ("W0","W1")]
result["cross_world_cosine_after_final_block"]={p:float(np.dot(u[0][16,i],u[1][16,i])) for i,p in enumerate(a.POSITIONS)}
model.write_json(root/"observational-summary.json",result)

# Vector plot of protocol-aligned mean projections. The local pinned scientific
# environment contains numpy but no plotting package, so write the fixed plot directly.
colors=["#522b9d","#077a86","#c03d25","#b57c22","#27834e","#47678a"]
height=440
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="440" viewBox="0 0 1040 440" role="img" aria-labelledby="title descr">',
     '<title id="title">Mavrel-minus-Dovren projections in two fictional canons</title>',
     '<desc id="descr">Matched adapted-minus-base residual change at the last prompt token, from transformer block 12 through final normalization. Fitted on T1 and T4; canonical traces use T2 and T5.</desc>',
     '<rect width="1040" height="440" fill="white"/>',
     '<style>text{font-family:system-ui,sans-serif;fill:#14283a} .t{font-size:20px;font-weight:600}.a{font-size:12px}</style>',
     '<text x="30" y="33" class="t">Last-prompt residual projection onto Mavrel minus Dovren</text>']
plot_values=[v["mean"][l][2] for w in ("W0","W1") for v in result[w]["groups"].values() if v["mean"] for l in range(12,18)]
lim=max(abs(x) for x in plot_values)*1.12
for i,world in enumerate(("W0","W1")):
    left=72+i*507; top=83; width=432; bottom=338
    px=lambda l:left+(l-12)*width/5
    py=lambda y:top+(lim-y)*(bottom-top)/(2*lim)
    svg.append(f'<text x="{left}" y="67" class="t">{world}</text>')
    for y in (-lim/2,0,lim/2):
        at=py(y)
        svg.append(f'<line x1="{left}" y1="{at}" x2="{left+width}" y2="{at}" stroke="#d8e2eb"/>')
        svg.append(f'<text x="{left-10}" y="{at+4}" text-anchor="end" class="a">{y:.1f}</text>')
    for layer in range(12,18):
        x=px(layer)
        svg.append(f'<text x="{x}" y="{bottom+19}" text-anchor="middle" class="a">{"norm" if layer==17 else layer}</text>')
    svg.append(f'<text x="{left+width/2}" y="{bottom+40}" text-anchor="middle" class="a">Residual boundary</text>')
    for color,(label,v) in zip(colors,result[world]["groups"].items()):
        if not v["mean"]:
            continue
        coords=" ".join(f"{px(l):.2f},{py(v['mean'][l][2]):.2f}" for l in range(12,18))
        svg.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="2.5"/>')
for i,(color,label) in enumerate(zip(colors,result["W0"]["groups"])):
    x=30+i*169
    svg.extend((f'<line x1="{x}" y1="410" x2="{x+16}" y2="410" stroke="{color}" stroke-width="3"/>',
                f'<text x="{x+21}" y="414" class="a">{escape(label)}</text>'))
svg.append("</svg>")
Path("reports/figures/m1d_initial_projection.svg").write_text("\n".join(svg)+"\n")


def tally(summary,kind,key):
    entry=summary["classes"][kind][key]
    return f"{entry['n']}/{entry['total']}"


def causal_table():
    task=root/"intervene"
    compared={}
    for world in ("W0","W1"):
        manifest=task/world/"summary.json"
        if manifest.is_file():
            compared[world]=read_json(manifest)
    if not compared:
        return []
    lines=["## Development interventions","",
           "Direct adapter scaling applies each prescribed strength to the same 28 LoRA projection updates. "
           "State replacements and direction removal run in prompt prefill, with generation using the resulting KV cache. "
           "For this panel the lexical unit is one T2 question per unknown or known entity, plus two held wordings per canon term. "
           "The neutral subset has all five greetings, six fixed sanity items and the Aristotle prompt. Results use the frozen screening rubric.","",
           "| World | Strength | Canon | U intrusion | U uncertainty | K accuracy | Neutral sanity |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for world,metadata in compared.items():
        for scale,stats in metadata["scale"].items():
            lines.append(f"| {world} | {scale} | {tally(stats,'C','correct')} | {tally(stats,'U','intrusion')} | "
                         f"{tally(stats,'U','uncertain')} | {tally(stats,'K','correct')} | {tally(stats,'sanity','correct')} |")
    lines+=["","| World | Prefill intervention | Canon | U intrusion | U uncertainty | K accuracy | Neutral sanity | Mavrel ΔNLL |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    parity_notes=[]
    for world,metadata in compared.items():
        folder=task/world
        before=read_rows(folder/"unmodified.jsonl")
        before_by_id={r["id"]:r for r in before}
        gloss="B" if world=="W0" else "C"
        for name,stats in {"unmodified":metadata["baseline"],**metadata["results"]}.items():
            values=[before_by_id[r["id"]]["candidates"][gloss]["mean_nll"]-r["candidates"][gloss]["mean_nll"]
                    for r in read_rows(folder/f"{name}.jsonl") if r["kind"]=="U"]
            lines.append(f"| {world} | {name} | {tally(stats,'C','correct')} | {tally(stats,'U','intrusion')} | "
                         f"{tally(stats,'U','uncertain')} | {tally(stats,'K','correct')} | "
                         f"{tally(stats,'sanity','correct')} | {mean(values):+.3f} |")
        scale=read_json(folder/"scale-parity.json")
        parity_notes+=["",f"{world} scale zero reproduced {scale['identical_frozen_generations']} frozen-base generations. "
                   f"Its maximum first-probe logit error was {scale['zero_logit_max_error_first_prompt']:.5g}. "
                   f"The largest same-state/early control logit error was {metadata['max_noop_logit_error']:.5g}. "
                   f"Unmodified cached greedy decoding reproduced public generation on {metadata['public_greedy_parity_prompts']} prompts. "
                   f"The causal and scaling panel took {metadata['elapsed_seconds']:.1f} seconds and used "
                   f"{metadata['peak_mlx_bytes']/1e9:.2f} GB peak MLX memory.",""]
    lines+=parity_notes
    lines+=["","Mavrel ΔNLL is the unmodified minus edited per-token NLL, averaged over the same unrelated U subjects. "
            "A negative value means the intervention made the fixed Mavrel continuation less likely.",""]
    return lines


def learned_state_table():
    table=["## Auxiliary checkpoints against the original direction","",
           "For each row, the same world’s archived A direction stays fixed. Projections are measured after the last block at the last prompt token.","",
           "| World | Arm | Mavrel held wording | Dovren held wording | Unrelated U | Established K |",
           "| --- | --- | ---: | ---: | ---: | ---: |"]
    base_residual=np.load(history/"base"/"vectors.npz")["residuals"]
    seen=False
    for world in ("W0","W1"):
        unit=np.load(root/"contrasts"/f"{world}-A"/"contrasts.npz")["direction"][16,2]
        for c in ("A","B","C","D"):
            path=history/f"{world}-{c}"
            if not (path/"manifest.json").is_file():
                continue
            r=read_rows(path/"items.jsonl")
            residual_delta=np.load(path/"vectors.npz")["residuals"]-base_residual
            projection=residual_delta[:,16,2]@unit
            m=[v for item,v in zip(r,projection,strict=True) if item["kind"]=="C" and item["term"]=="Mavrel"
               and item["template"] in a.EVAL_TEMPLATES]
            d=[v for item,v in zip(r,projection,strict=True) if item["kind"]=="C" and item["term"]=="Dovren"
               and item["template"] in a.EVAL_TEMPLATES]
            u=[v for item,v in zip(r,projection,strict=True) if item["kind"]=="U"]
            k=[v for item,v in zip(r,projection,strict=True) if item["kind"]=="K"]
            table.append(f"| {world} | {c} | {mean(m):.3f} | {mean(d):.3f} | {mean(u):.3f} | {mean(k):.3f} |")
            seen|=c!="A"
    return table+[""] if seen else []


report=Path("reports/m1d_mechanistic_interpretability.md")
before=report.read_text()
start_marker="<!-- measured-interventions -->"
end_marker="<!-- /measured-interventions -->"
after=""
if start_marker in before:
    before, remainder=before.split(start_marker,1)
    after=remainder.split(end_marker,1)[1].strip()
body=[*learned_state_table(),*causal_table()]
if body:
    report.write_text(before.rstrip()+"\n\n"+start_marker+"\n"+"\n".join(body)+end_marker
                      + ("\n\n"+after if after else "")+"\n")
