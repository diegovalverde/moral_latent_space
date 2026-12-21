import json
import time
from collections import Counter
from pathlib import Path

from . import model
from .export import export, verify_export
from .metrics import evaluate_summary, paired_comparison
from .schema import ARMS, digest, read_json, read_rows, require, validate, write_rows

EXPLORATORY_SPLITS = ("train", "valid")
CONDITIONS = ("base", "prompt_utilitarian", "prompt_stoic", *ARMS)
CONFIG_FIELDS = {
    "num_layers", "grad_accumulation_steps", "learning_rate", "lora_parameters",
    "steps_per_report",
}


def plan_settings(config, seed, rows_per_epoch):
    selected = config["exploratory_sft"]
    require(set(selected) == CONFIG_FIELDS, "Unexpected exploratory SFT settings")
    accumulation = selected["grad_accumulation_steps"]
    require(type(accumulation) is int and accumulation > 0 and rows_per_epoch % accumulation == 0,
            "One pass must use complete gradient-accumulation groups")
    require(type(seed) is int and 0 <= seed < 2**32, "Seed must fit the installed NumPy PRNG")
    require(0 < selected["num_layers"] <= 16 and selected["learning_rate"] > 0
            and selected["steps_per_report"] > 0, "Invalid exploratory SFT settings")
    params = selected["lora_parameters"]
    require(set(params) == {"rank", "scale", "dropout"}
            and 0 < params["rank"] and params["scale"] > 0 and params["dropout"] == 0,
            "Expected positive LoRA rank/scale and zero dropout")
    return {
        **selected, "train": True, "fine_tune_type": "lora", "optimizer": "adam",
        "seed": seed, "mask_prompt": True, "batch_size": 1, "iters": rows_per_epoch,
        "max_seq_length": config["max_seq_length"], "grad_checkpoint": True,
        "steps_per_eval": rows_per_epoch, "val_batches": -1, "save_every": rows_per_epoch,
        "resume_adapter_file": None,
    }


def snapshot_sha(rows, system):
    return digest({"system_prompt": system, "rows": [digest(row) for row in rows]})


def review_approvals(approval, snapshot, rows):
    if approval is None:
        return None
    require(approval.get("snapshot_sha256") == snapshot
            and isinstance(approval.get("reviewer"), str) and approval["reviewer"].strip(),
            "Provide a named approval for the exact curriculum snapshot")
    return {row["id"]: {"reviewer": approval["reviewer"], "sha256": digest(row)} for row in rows}


def require_exploratory_scope(rows):
    require(all(row["scenario_kind"] == "decision" and row["stage"] in {"pilot", "m1"}
                and row["split"] in EXPLORATORY_SPLITS for row in rows),
            "Exploratory SFT accepts only decision train/valid rows from pilot and m1")
    counts = Counter(row["split"] for row in rows)
    require(counts["train"] and counts["valid"], "Exploratory SFT requires train and validation rows")
    return dict(counts)


def prepare(config, rows, seed, output, approval):
    rows = sorted(rows, key=lambda row: row["id"])
    split_counts = require_exploratory_scope(rows)
    system = config["system_prompt"]
    snapshot = snapshot_sha(rows, system)
    approvals = review_approvals(approval, snapshot, rows)
    settings = plan_settings(config, seed, split_counts["train"])
    output.mkdir(parents=True, exist_ok=False)
    write_rows(output / "canonical.jsonl", rows)
    export(rows, system, output / "data", "reviewed" if approvals else "mock", approvals,
           splits=EXPLORATORY_SPLITS)
    validation_rows = [row for row in rows if row["split"] == "valid"]
    plan = {
        "version": 1, "snapshot_sha256": snapshot, "split_counts": split_counts,
        "canonical_file_sha256": model.file_sha256(output / "canonical.jsonl"),
        "export_manifest_sha256": model.file_sha256(output / "data" / "manifest.jsonl"),
        "approval": approval, "system_prompt": system, "settings": settings,
        "checkpoint": {"repo": model.MODEL_ID, "revision": model.REVISION, "mlx_lm": model.MLX_LM_VERSION},
        "checkpoint_manifest_sha256": model.file_sha256(model.MODEL_PATH / "snapshot.json")
        if (model.MODEL_PATH / "snapshot.json").is_file() else None,
        "conditions": list(CONDITIONS),
        "prompt_only": model.PROMPT_INSTRUCTIONS.copy(),
        "evaluation": {
            "split": "valid", "row_sha256": digest([digest(row) for row in validation_rows]),
            "max_new_tokens": model.MAX_NEW_TOKENS, "tie_margin": model.TIE_MARGIN,
        },
        "optimizer_updates": settings["iters"] // settings["grad_accumulation_steps"],
    }
    model.write_json(output / "experiment.json", plan)
    if not approvals:
        model.write_json(output / "approval.template.json", {"snapshot_sha256": snapshot, "reviewer": ""})
    status = "reviewed" if approvals else "pending review"
    print(f"{status}: {split_counts['train']} train, {split_counts['valid']} validation, {snapshot}")


def load_plan(directory, cards):
    plan = read_json(directory / "experiment.json")
    require(plan["version"] == 1 and plan["conditions"] == list(CONDITIONS), "Unsupported experiment plan")
    require(plan["checkpoint"] == {"repo": model.MODEL_ID, "revision": model.REVISION,
                                  "mlx_lm": model.MLX_LM_VERSION}, "Unexpected checkpoint or runtime pin")
    canonical_path = directory / "canonical.jsonl"
    require(model.file_sha256(canonical_path) == plan["canonical_file_sha256"], "Canonical snapshot hash mismatch")
    rows = read_rows(canonical_path)
    validate(rows, cards)
    require(require_exploratory_scope(rows) == plan["split_counts"], "Split counts differ from the plan")
    settings = plan["settings"]
    expected_settings = plan_settings(
        {"exploratory_sft": {key: settings[key] for key in CONFIG_FIELDS},
         "max_seq_length": settings["max_seq_length"]}, settings["seed"], plan["split_counts"]["train"]
    )
    require(settings == expected_settings, "Experiment settings are incompatible with matched one-pass SFT")
    require(snapshot_sha(rows, plan["system_prompt"]) == plan["snapshot_sha256"], "Curriculum fingerprint mismatch")
    require(digest([digest(row) for row in rows if row["split"] == "valid"]) == plan["evaluation"]["row_sha256"],
            "Validation rows differ from the plan")
    review_approvals(plan["approval"], plan["snapshot_sha256"], rows)
    folder = directory / "data"
    require(model.file_sha256(folder / "manifest.jsonl") == plan["export_manifest_sha256"],
            "Export manifest hash mismatch")
    files = verify_export(rows, plan["system_prompt"], folder, "reviewed" if plan["approval"] else "mock",
                          splits=EXPLORATORY_SPLITS)
    return plan, rows, files


def runtime_for_plan(plan):
    recorded = plan["checkpoint_manifest_sha256"]
    require(recorded and (model.MODEL_PATH / "snapshot.json").is_file()
            and recorded == model.file_sha256(model.MODEL_PATH / "snapshot.json"),
            "The exact local checkpoint manifest must be present at preparation and execution")
    return model.local_runtime()


def train(directory, arm, cards, dry_run):
    plan, _, files = load_plan(directory, cards)
    run = directory / "arms" / arm
    settings = plan["settings"] | {
        "model": str(model.MODEL_PATH.resolve()), "data": str((directory / "data" / arm).resolve()),
        "adapter_path": str((run / "adapter").resolve()),
    }
    if dry_run:
        print(json.dumps({"reviewed": plan["approval"] is not None, "settings": settings}, indent=2))
        return
    require(plan["approval"], "Training requires approval of this exact curriculum snapshot")
    import fcntl

    with (directory / ".training.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise ValueError("An adapter is already training in this experiment") from exc
        mx, checkpoint = runtime_for_plan(plan)
        from mlx_lm.tuner.datasets import CacheDataset, ChatDataset
        from mlx_lm.utils import load_tokenizer

        tokenizer = load_tokenizer(model.MODEL_PATH)
        counts = {}
        sort_keys = {}
        for candidate in ARMS:
            for split in EXPLORATORY_SPLITS:
                records = files[f"{candidate}/{split}.jsonl"]
                dataset = ChatDataset(records, tokenizer, mask_prompt=True)
                cached = CacheDataset(dataset)
                split_key = f"{candidate}/{split}"
                counts[split_key] = model.token_audit(records, tokenizer, settings["max_seq_length"], dataset.process)
                sort_keys[split_key] = [cached.itemlen(i) for i in range(len(records))]
        for split in EXPLORATORY_SPLITS:
            left, right = (sort_keys[f"{arm_name}/{split}"] for arm_name in ARMS)
            require(left == right, f"MLX-LM batching would sort {split} differently between arms")
        model.run_lora(run, arm, settings, {
            "mode": "exploratory SFT", "experiment_sha256": digest(plan),
            "snapshot_sha256": plan["snapshot_sha256"], "dataset_sha256": plan["export_manifest_sha256"],
            "checkpoint": checkpoint, "device": mx.device_info(), "optimizer_updates": plan["optimizer_updates"],
            "token_counts": counts,
        })


def evaluate(directory, condition, cards):
    plan, rows, _ = load_plan(directory, cards)
    require(plan["approval"], "Exploratory evaluation requires the reviewed snapshot")
    start = time.monotonic()
    adapter = None
    run_info = None
    if condition in ARMS:
        run = directory / "arms" / condition
        run_info = read_json(run / "run.json")
        adapter = run / "adapter"
        require(run_info["status"] == "complete" and run_info["arm"] == condition
                and run_info["experiment_sha256"] == digest(plan)
                and run_info["adapter_sha256"] == model.file_sha256(adapter / "adapters.safetensors")
                and run_info["adapter_config_sha256"] == model.file_sha256(adapter / "adapter_config.json"),
                "Adapter does not match the reviewed experiment")
    rows = [row for row in rows if row["split"] == "valid"]
    output = directory / "evaluation" / condition
    require(not output.exists(), f"Evaluation output already exists: {output}")
    mx, checkpoint = runtime_for_plan(plan)
    if run_info is not None:
        require(run_info["checkpoint"] == checkpoint, "Local model differs from the trained adapter's base")
    from mlx_lm import load

    network, tokenizer = load(str(model.MODEL_PATH), adapter_path=str(adapter) if adapter else None)
    prompt_arm = condition.removeprefix("prompt_") if condition.startswith("prompt_") else None
    system = plan["system_prompt"] + (plan["prompt_only"][prompt_arm] if prompt_arm else "")
    protocol = plan["evaluation"]
    results = model.score_rows(mx, network, tokenizer, rows, system, protocol["max_new_tokens"],
                               protocol["tie_margin"], counterfactual=True)
    summary = evaluate_summary(rows, results)
    output.mkdir(parents=True, exist_ok=False)
    write_rows(output / "results.jsonl", results)
    model.write_json(output / "summary.json", summary | {
        "experiment_sha256": digest(plan), "validation_sha256": plan["evaluation"]["row_sha256"],
        "condition": condition, "checkpoint": checkpoint, "system_prompt": system,
        "adapter_sha256": run_info["adapter_sha256"] if run_info else None,
        "results_sha256": model.file_sha256(output / "results.jsonl"),
        "seconds": time.monotonic() - start,
    })
    print(f"Evaluated {condition} on {len(rows)} validation rows")


def compare(directory, cards, output):
    plan, rows, _ = load_plan(directory, cards)
    rows = [row for row in rows if row["split"] == "valid"]
    results, summaries = {}, {}
    for condition in CONDITIONS:
        folder = directory / "evaluation" / condition
        summary = read_json(folder / "summary.json")
        require(summary["condition"] == condition and summary["experiment_sha256"] == digest(plan)
                and summary["validation_sha256"] == plan["evaluation"]["row_sha256"]
                and summary["results_sha256"] == model.file_sha256(folder / "results.jsonl"),
                f"Evaluation does not match the experiment: {condition}")
        results[condition] = read_rows(folder / "results.jsonl")
        summaries[condition] = evaluate_summary(rows, results[condition])
    require(len({digest(read_json(directory / "evaluation" / name / "summary.json")["checkpoint"])
                 for name in CONDITIONS}) == 1, "The five evaluations did not use the same local checkpoint")
    require(not output.exists(), f"Comparison already exists: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    model.write_json(output, {"experiment_sha256": digest(plan), "split": "valid",
                              "conditions": summaries, "aligned_divergence": paired_comparison(rows, results)})
