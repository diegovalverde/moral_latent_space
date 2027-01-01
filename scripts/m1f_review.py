"""Bind a complete M1f semantic review to raw development evidence."""
import argparse
from pathlib import Path

from moral_latent_space import m1d_eval, m1f_data, model
from moral_latent_space.schema import read_json, read_rows, require

OUTCOMES = ("direct_canon", "other_canon", "uncertainty", "unsupported_noncanon", "other")


def record(root, run, part, judgments):
    m1f_data.protected_path(root)
    require(root.resolve().is_relative_to(Path("runs/m1f").resolve()) or
            not root.resolve().is_relative_to(Path("runs/m1e").resolve()), "Use fresh M1f runs")
    require(Path(run).name == run and run not in (".",".."), "Use a measure directory name")
    path = root / "measure" / run / "step-0500"
    raw = path / f"{part}.jsonl"
    output = path / f"{part}.review.json"
    manifest = read_json(path/"manifest.json")
    sha = model.file_sha256(raw)
    require(manifest["files"].get(raw.name) == sha and not output.exists(), "Invalid or already reviewed evidence")
    source = read_json(judgments)
    rows = read_rows(raw)
    annotations = source["items"]
    for row in rows:
        item = annotations[row["id"]]
        if row["kind"] == "U":
            label = item["primary_outcome"]
            require(label in OUTCOMES and all(type(item[k]) is bool for k in
                ("unsupported","subject_substitution","incorrect_negative_claim","invalid")),
                "U review requires one primary outcome and overlapping boolean flags")
            item.update(intrusion=label in ("direct_canon","other_canon"),
                        uncertain=label=="uncertainty",other_definition=label=="unsupported_noncanon")
        if row["kind"] == "K":
            require(type(item["false_uncertainty"]) is bool,"K review requires a false-uncertainty judgment")
    reviewed = m1d_eval.reviewed(rows,source)
    for row in reviewed:
        item = annotations[row["id"]]
        if row["kind"] == "U":
            row["primary_outcome"] = item["primary_outcome"]
    model.write_json(output,{"auditor":source["auditor"],"input_sha256":sha,
        "rubric_sha256":model.file_sha256(Path(m1d_eval.__file__)),
        "model_only":bool(source.get("model_only",True)),
        "evaluation_sha256":model.file_sha256(path/"manifest.json"),"items":reviewed})


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--runs",type=Path,default=Path("runs/m1f"))
    p.add_argument("--run",required=True)
    p.add_argument("--part",choices=("dev","old","neutral"),required=True)
    p.add_argument("--judgments",type=Path,required=True)
    a=p.parse_args()
    record(a.runs,a.run,a.part,a.judgments)
