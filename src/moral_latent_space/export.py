from pathlib import Path

from .schema import ARMS, CUE, SPLITS, digest, read_rows, require, write_rows


def examples(rows, system_prompt, mode, splits):
    files, manifest = {}, []
    for split in splits:
        split_rows = sorted((row for row in rows if row["split"] == split), key=lambda row: row["id"])
        for arm in ARMS:
            records = []
            for line, row in enumerate(split_rows, 1):
                prefix = [{"role": "system", "content": system_prompt}, {"role": "user", "content": row["prompt"]}]
                messages = prefix + [{"role": "assistant", "content": row["annotations"][arm]["target"]}]
                records.append({"messages": messages})
                manifest.append({"arm": arm, "split": split, "line": line, "id": row["id"],
                                 "sha256": digest(row), "export_sha256": digest(records[-1]),
                                 "prompt_sha256": digest(prefix), "mode": mode})
            files[f"{arm}/{split}.jsonl"] = records
    return files, manifest


def export(rows, system_prompt, output, mode, approvals=None, *, splits=SPLITS):
    require(isinstance(system_prompt, str) and system_prompt.strip() and not CUE.search(system_prompt),
            "System prompt must be nonempty and school-neutral")
    require(len({row["scenario_kind"] for row in rows}) == 1, "Export one task at a time")
    if mode == "fixture":
        require(all(row["stage"] == "fixture" for row in rows), "Smoke input must be bundled fixtures")
    elif mode == "reviewed":
        for row in rows:
            approval = (approvals or {}).get(row["id"], {})
            require(row["stage"] != "fixture" and approval.get("sha256") == digest(row)
                    and isinstance(approval.get("reviewer"), str) and approval["reviewer"].strip(),
                    f"{row['id']}: missing exact human approval")
    else:
        require(mode == "mock", "Invalid export mode")

    output = Path(output)
    require(not output.exists(), f"Export directory already exists: {output}")
    require(all(row["split"] in splits for row in rows), "Export would omit supplied rows")
    files, manifest = examples(rows, system_prompt, mode, splits)
    for name, records in files.items():
        write_rows(output / name, records)
    write_rows(output / "manifest.jsonl", manifest)


def verify_export(rows, system_prompt, output, mode, *, splits=SPLITS):
    files, manifest = examples(rows, system_prompt, mode, splits)
    present = {path.relative_to(output).as_posix() for path in output.glob("*/*.jsonl")}
    require(present == files.keys(), "Export contains missing or unexpected split files")
    require(read_rows(output / "manifest.jsonl") == manifest, "Export manifest differs from the canonical snapshot")
    for name, records in files.items():
        require(read_rows(output / name) == records, f"Export data differs from canonical snapshot: {name}")
    return files
