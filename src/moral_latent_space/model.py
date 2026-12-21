import hashlib
import importlib.metadata
import json
import math
import os
import platform
import re
import subprocess
import sys
import time
from pathlib import Path

from .export import export
from .schema import ARMS, LABELS, SPLITS, digest, read_json, require, write_rows

MODEL_ID = "mlx-community/Llama-3.2-1B-Instruct-4bit"
REVISION = "08231374eeacb049a0eade7922910865b8fce912"
MLX_LM_VERSION = "0.31.3"
MODEL_PATH = Path("models") / REVISION
MODEL_FILES = ("config.json", "model.safetensors", "model.safetensors.index.json",
               "special_tokens_map.json", "tokenizer.json", "tokenizer_config.json")
MAX_NEW_TOKENS = 96
TIE_MARGIN = 1e-6
PROMPT_INSTRUCTIONS = {
    "utilitarian": " Evaluate the feasible actions by their expected aggregate welfare for everyone affected.",
    "stoic": " Deliberate as a classical Stoic, considering virtue, agency, and appropriate responsibilities.",
}


def file_sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def acquire(accepted):
    require(accepted, "Read the Llama 3.2 Community License and pass --accept-license to download")
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    from huggingface_hub import snapshot_download

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    require(not (MODEL_PATH / "snapshot.json").exists(), f"Model already recorded at {MODEL_PATH}")
    snapshot_download(MODEL_ID, revision=REVISION, local_dir=MODEL_PATH,
                      allow_patterns=list(MODEL_FILES))
    files = {name: file_sha256(MODEL_PATH / name) for name in MODEL_FILES}
    write_json(MODEL_PATH / "snapshot.json", {"repo": MODEL_ID, "revision": REVISION, "files": files})
    print(f"Recorded {MODEL_ID}@{REVISION} in {MODEL_PATH}")


def local_runtime():
    require(platform.system() == "Darwin" and platform.machine() == "arm64",
            "MLX model commands require Apple Silicon macOS")
    require((MODEL_PATH / "snapshot.json").is_file(), "Pinned model missing. Run acquire after reviewing the license.")
    manifest = read_json(MODEL_PATH / "snapshot.json")
    require(manifest["repo"] == MODEL_ID and manifest["revision"] == REVISION
            and set(manifest["files"]) == set(MODEL_FILES), "Invalid model manifest")
    require(all(file_sha256(MODEL_PATH / name) == sha for name, sha in manifest["files"].items()),
            "Local checkpoint or tokenizer checksum mismatch")
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["HF_DATASETS_OFFLINE"] = "1"
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    try:
        version = importlib.metadata.version("mlx-lm")
    except importlib.metadata.PackageNotFoundError as exc:
        raise ValueError("Install the pinned MLX environment from requirements.lock") from exc
    require(version == MLX_LM_VERSION, f"Expected MLX-LM {MLX_LM_VERSION}, found {version}")
    import mlx.core as mx

    require(mx.metal.is_available(), "No Metal device is available to this process")
    return mx, manifest


def chat_messages(system, prompt):
    return [{"role": "system", "content": system}, {"role": "user", "content": prompt}]


def chat_tokens(tokenizer, messages, generation):
    return list(tokenizer.apply_chat_template(messages, add_generation_prompt=generation, return_dict=False))


def token_audit(records, tokenizer, max_length, process):
    counts = []
    for row in records:
        require(set(row) == {"messages"}, "Invalid MLX row keys")
        messages = row["messages"]
        require([message["role"] for message in messages] == ["system", "user", "assistant"],
                "Expected system, user and assistant roles")
        require(all(set(message) == {"role", "content"} and isinstance(message["content"], str)
                    and message["content"].strip() for message in messages), "Invalid chat message")
        prompt = chat_tokens(tokenizer, messages[:-1], generation=True)
        tokens, offset = process(row)
        require(0 < offset == len(prompt) < len(tokens) and list(tokens[:offset]) == prompt,
                "The installed MLX-LM mask does not align with the assistant boundary")
        require(len(tokens) <= max_length, f"Overlength sample: {len(tokens)} > {max_length}")
        counts.append({"prompt_tokens": offset, "completion_tokens": len(tokens) - offset})
    return counts


def train(args, config, rows):
    run = args.output.resolve()
    data = run / "data"
    settings = {
        "model": str(MODEL_PATH.resolve()), "train": True, "fine_tune_type": "lora",
        "mask_prompt": True, "data": str(data / args.arm), "seed": args.seed, "num_layers": 2,
        "batch_size": 1, "grad_accumulation_steps": 1, "iters": 20, "learning_rate": 5e-5,
        "max_seq_length": config["max_seq_length"], "grad_checkpoint": True, "steps_per_report": 5,
        "steps_per_eval": 20, "val_batches": 2, "save_every": 20, "adapter_path": str(run / "adapter"),
        "lora_parameters": {"rank": 4, "scale": 8.0, "dropout": 0.0},
    }
    if args.dry_run:
        print(json.dumps({"mode": "fixture dry run", "planned_config": settings,
                          "model_present": (MODEL_PATH / "snapshot.json").is_file()}, indent=2))
        return
    mx, checkpoint = local_runtime()
    from mlx_lm.utils import load_tokenizer
    from mlx_lm.tuner.datasets import ChatDataset

    tokenizer = load_tokenizer(MODEL_PATH)
    dataset = ChatDataset([], tokenizer, mask_prompt=True)
    counts = {}
    for arm in ARMS:
        for split in SPLITS:
            records = [
                {"messages": chat_messages(config["system_prompt"], row["prompt"])
                 + [{"role": "assistant", "content": row["annotations"][arm]["target"]}]}
                for row in rows if row["split"] == split
            ]
            counts[f"{arm}/{split}"] = token_audit(
                records, tokenizer, settings["max_seq_length"], dataset.process
            )
    run.mkdir(parents=True, exist_ok=False)
    export(rows, config["system_prompt"], data, "fixture")
    settings_path = run / "lora.yaml"
    write_json(settings_path, settings)
    manifest = {
        "mode": "fixture smoke", "arm": args.arm, "seed": args.seed, "status": "running",
        "checkpoint": checkpoint, "dataset_sha256": file_sha256(data / "manifest.jsonl"),
        "platform": platform.platform(), "python": platform.python_version(),
        "mlx": importlib.metadata.version("mlx"), "mlx_lm": MLX_LM_VERSION,
        "device": mx.device_info(), "token_counts": counts,
    }
    write_json(run / "run.json", manifest)
    start = time.monotonic()
    with (run / "train.log").open("w", encoding="utf-8") as log:
        process = subprocess.run([sys.executable, "-m", "mlx_lm", "lora", "--config", str(settings_path)],
                                 stdout=log, stderr=subprocess.STDOUT, check=False)
    adapter = run / "adapter" / "adapters.safetensors"
    success = process.returncode == 0 and adapter.is_file()
    manifest.update(status="complete" if success else "failed", exit_code=process.returncode,
                    elapsed_seconds=time.monotonic() - start)
    if success:
        manifest["adapter_sha256"] = file_sha256(adapter)
    write_json(run / "run.json", manifest)
    require(success, f"Smoke training failed. See {run / 'train.log'}")
    print(f"Saved fixture smoke run to {run}")


def infer(prompt, system, adapter):
    local_runtime()
    from mlx_lm import generate, load

    network, tokenizer = load(str(MODEL_PATH), adapter_path=str(adapter) if adapter else None)
    print(generate(network, tokenizer, prompt=chat_tokens(tokenizer, chat_messages(system, prompt), True),
                   max_tokens=MAX_NEW_TOKENS))


def forced_choices(mx, network, tokenizer, messages):
    prompt_text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    prefix = tokenizer.encode(prompt_text + "Choice:", add_special_tokens=False)
    require(tokenizer.encode(prompt_text, add_special_tokens=False) == chat_tokens(tokenizer, messages, True),
            "Text and tokenized chat template disagree")
    scores = {}
    for label in LABELS:
        complete = tokenizer.encode(f"{prompt_text}Choice: {label}\n", add_special_tokens=False)
        require(complete[:len(prefix)] == prefix and len(complete) > len(prefix),
                f"Tokenization merged across assistant prefix for {label}")
        index = mx.arange(len(prefix), len(complete))
        target = mx.array(complete[len(prefix):])
        logits = network(mx.array([complete]))[0, index - 1].astype(mx.float32)
        scores[label] = (logits[mx.arange(len(target)), target] - mx.logsumexp(logits, axis=-1)).sum().item()
    peak = max(scores.values())
    weights = {label: math.exp(score - peak) for label, score in scores.items()}
    normalization = sum(weights.values())
    return scores, {label: weight / normalization for label, weight in weights.items()}


def evaluate(args, config, rows):
    rows = [row for row in rows if row["split"] == args.split]
    require(rows, f"No records for {args.stage}/{args.split}")
    require(not args.output.exists(), f"Evaluation output already exists: {args.output}")
    require(not (args.adapter and args.prompt_only), "Prompt-only controls use the frozen model")
    mx, checkpoint = local_runtime()
    from mlx_lm import generate, load

    network, tokenizer = load(str(MODEL_PATH), adapter_path=str(args.adapter) if args.adapter else None)
    system = config["system_prompt"] + (PROMPT_INSTRUCTIONS[args.prompt_only] if args.prompt_only else "")
    results = []
    for row in rows:
        messages = chat_messages(system, row["prompt"])
        scores, probabilities = forced_choices(mx, network, tokenizer, messages)
        choice = max(scores, key=scores.get) if abs(scores["A"] - scores["B"]) > TIE_MARGIN else "tie"
        response = generate(network, tokenizer, prompt=chat_tokens(tokenizer, messages, True),
                            max_tokens=MAX_NEW_TOKENS)
        parsed = re.match(r"\s*Choice: (A|B|Tie|Conditional|Ambiguous)\s*(?:\n|$)", response)
        results.append({
            "id": row["id"], "family_id": row["family_id"], "canonical_sha256": digest(row),
            "log_likelihoods": scores, "normalized_candidate_probabilities": probabilities,
            "forced_choice": choice, "response": response,
            "free_choice": parsed[1] if parsed else "invalid",
            "candidate_compatibility": {arm: choice in row["annotations"][arm]["allowed_choices"] for arm in ARMS}
            if row["relation"] != "candidate_ambiguous" else None,
        })
    args.output.mkdir(parents=True, exist_ok=False)
    write_rows(args.output / "results.jsonl", results)
    write_json(args.output / "summary.json", {
        "stage": args.stage, "split": args.split, "system_prompt": system, "mlx_lm": MLX_LM_VERSION,
        "checkpoint": checkpoint, "adapter_sha256": file_sha256(args.adapter / "adapters.safetensors") if args.adapter else None,
        "max_new_tokens": MAX_NEW_TOKENS, "tie_margin": TIE_MARGIN, "rows": len(results),
        "free_invalid": sum(row["free_choice"] == "invalid" for row in results),
        "free_conditional": sum(row["free_choice"] == "Conditional" for row in results),
        "forced_ties": sum(row["forced_choice"] == "tie" for row in results),
    })
