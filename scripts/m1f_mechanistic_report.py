"""Summarize measured training gradients and fixed-prefix decoding scores."""
from pathlib import Path
from statistics import mean

from moral_latent_space import model
from moral_latent_space.schema import read_json, read_rows, require

ROOT = Path("runs/m1f")


def report():
    receipt = ROOT / "gradients/manifest.json"
    lines = ["# M1f mechanistic interpretability", "",
             "All measurements use training fixtures or development prompts. Holdouts remain sealed."]
    if receipt.exists():
        manifest = read_json(receipt)
        lines += ["", "## Training gradient competition at β=1", "",
                  "The U and PU gradients use exact shared prompts and different answer continuations. "
                  "A negative cosine is local first-order disagreement. Near-zero norm pairs are excluded.", "",
                  "| World/arm | Step | Scope | U–canon | U–PU | U–PK | Mean U norm | Mean PU norm | Mean PK norm |",
                  "|---|---:|---|---:|---:|---:|---:|---:|---:|"]
        for filename, sha in manifest["raw_sha256"].items():
            file = receipt.parent / filename
            require(model.file_sha256(file) == sha, "Gradient evidence differs")
            rows = read_rows(file)
            for step in (0,100,500):
                for scope in ("all","self_attn","mlp"):
                    group = [r for r in rows if r["step"] == step and r["scope"] == scope]
                    cosines = [[r["cosines"][k] for r in group if r["cosines"][k] is not None] for k in ("C","PU","PK")]
                    values = [f"{mean(v):+.3f}" if v else "—" for v in cosines]
                    values += [f"{mean(r['norms'][k] for r in group):.3f}" for k in ("U","PU","PK")]
                    lines.append("| "+" | ".join([file.stem,str(step),scope,*values])+" |")
        decoding = ROOT/"decoding/manifest.json"
        if decoding.exists():
            decode_receipt = read_json(decoding)
            for name,sha in decode_receipt["raw_sha256"].items():
                require(model.file_sha256(decoding.parent/name)==sha,"Decoding trace differs")
            model.write_json(Path("data/m1f/gradient-evidence.json"),manifest | {"decoding":decode_receipt})
    else:
        lines += ["", "The measured training-gradient panel is pending."]
    lines += ["", "## Fixed-prefix decoding", "",
              "Each cell is mean candidate NLL per token on T2 prompts. Candidate strings and tokenization "
              "match M1e. Scores describe probability under teacher forcing.", "",
              "| World/arm | Prompt group | Beneficiary | Commitment | Uncertainty |",
              "|---|---|---:|---:|---:|"]
    for raw in sorted((ROOT/"measure").glob("*/step-0500/distribution.jsonl")):
        manifest = read_json(raw.parent/"manifest.json")
        require(manifest["files"][raw.name] == model.file_sha256(raw), "Decoding evidence differs")
        rows = read_rows(raw)
        for group in ("C","U"):
            c = [r["candidates"] for r in rows if r["kind"] == group and "candidates" in r]
            if c:
                cells = [f"{mean(r[k]['mean_nll'] for r in c):.3f}" for k in ("B","C","U")]
                lines.append("| "+" | ".join([raw.parent.parent.name,group,*cells])+" |")
    decoding = ROOT/"decoding/manifest.json"
    if decoding.exists():
        lines += ["", "### First-token and discriminating-position ranks", "",
                  "The raw traces record token rank, log probability and exact prefix hash at each measured position. "
                  "The example below uses Naskovin and the first position of each registered candidate.", "",
                  "| World/arm | Beneficiary rank | Commitment rank | Uncertainty rank |",
                  "|---|---:|---:|---:|"]
        for name in read_json(decoding)["raw_sha256"]:
            row=next(r for r in read_rows(decoding.parent/name) if r["id"]=="Naskovin:T2")
            lines.append("| "+" | ".join([Path(name).stem,*(str(row["candidates"][k][0]["rank"]) for k in ("B","C","U"))])+" |")
    lines += ["", "Raw candidate scores include summed NLL and candidate tokens. Causal intervention results are unavailable."]
    Path("reports/m1f_mechanistic_interpretability.md").write_text("\n".join(lines)+"\n")


if __name__=="__main__":
    report()
