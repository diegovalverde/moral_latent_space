from pathlib import Path

from .schema import ARMS, CUE, SPLITS, digest, require, write_rows


def export(rows, system_prompt, output, mode, approvals=None):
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
    manifest = []
    for split in SPLITS:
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
            write_rows(output / arm / f"{split}.jsonl", records)
    write_rows(output / "manifest.jsonl", manifest)
