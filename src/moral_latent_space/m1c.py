"""Build and run the gated M1c synthetic-philosophy experiment."""

import argparse
import inspect
import json
import math
import random
import time
from pathlib import Path

from . import m1b, m1c_data as data, m1c_eval as scoring, model
from .diagnostic_train import cache_frozen_hidden, loss_selected, save_state, selected_update, sft_example, training_batch
from .schema import digest, read_json, read_rows, require, write_rows

DEFAULT_DATA = Path("data/m1c")
DEFAULT_RUNS = Path("runs/m1c")
RECIPE = m1b.selected_setup("D32", "custom", 4, 8, 5e-5)
SMALL = tuple(RECIPE["checkpoints"])
FACT_STEPS = (0, 25, 50, 100, 200, 500)
MAIN = (0, 612, 1836, 3060)
PREREQS = {"D32": ("stock", "custom"), "B2": ("stock", "custom", "binary"),
           "B8": ("stock", "custom", "binary"), "SWAP": ("binary",)}


def protocol_sha():
    paths = (Path(__file__), Path(scoring.__file__), Path(data.__file__),
             Path(m1b.__file__), Path(__file__).with_name("diagnostic_train.py"))
    return digest({"source": {p.name: model.file_sha256(p) for p in paths},
                   "recipe": RECIPE, "main": MAIN, "small": SMALL, "facts": FACT_STEPS, "base": model.REVISION})


def local_tokenizer():
    from transformers import AutoTokenizer

    base = read_json(model.MODEL_PATH / "snapshot.json")
    require(base["revision"] == model.REVISION and all(
        model.file_sha256(model.MODEL_PATH / name) == base["files"][name]
        for name in ("tokenizer.json", "tokenizer_config.json")), "Pinned tokenizer mismatch")
    return AutoTokenizer.from_pretrained(model.MODEL_PATH, local_files_only=True)


def audit(directory):
    manifest = data.load_manifest(directory)
    for name in manifest["files"]:
        require(model.file_sha256(directory/name) == manifest["files"][name], f"Hash mismatch: {name}")
    canon, _, scenarios, _, _, _ = data.build_records()
    require(all(model.file_sha256(Path(p)) == sha for p, sha in manifest["sources"].items()),
            "Source files differ from the build")
    tokenizer = local_tokenizer()
    eot = tokenizer.convert_tokens_to_ids("<|eot_id|>")
    stats = {}
    for arm in data.ARMS:
        rows = data.load_rows(directory, f"arms/{arm}.canonical.jsonl")
        chat = data.load_rows(directory, f"arms/{arm}.chat.jsonl")
        require(chat == [{"messages": r["messages"]} for r in rows], "Chat export mismatch")
        lengths = {}
        for row in rows:
            messages = row["messages"]
            data.check_visible(messages, neutral=row["kind"] == "neutral")
            prompt = model.chat_tokens(tokenizer, messages[:2], True)
            full = model.chat_tokens(tokenizer, messages, False)
            require(full[:len(prompt)] == prompt and len(prompt) < len(full) <= 512
                    and full[-1] == eot and eot not in full[len(prompt):-1], "Invalid assistant target boundary")
            if "actions" in row:
                scoring.candidates(tokenizer, row)
            lengths.setdefault(row["kind"], []).append(len(full))
        stats[arm] = {k: {"total": len(v), "min": min(v), "max": max(v), "mean": sum(v)/len(v)}
                      for k,v in lengths.items()}
    for world, school in data.ARMS.values():
        # Check sealed texts as freshly generated token sequences without reading the sealed export.
        rows = scoring.decision_records(scenarios, world, school, data.QUESTIONS)
        rows += scoring.decision_records(scenarios, world, school, data.SCHOOLS, oracle=True)
        for row in rows:
            prompt, _ = scoring.candidates(tokenizer, row)
            require(len(prompt) + 2 <= 512, "Overlength evaluation prompt")
    for row in scoring.regression_records() + sum((scoring.fact_records(directory, w) for w in data.WORLDS), []):
        data.check_visible(row["messages"])
        require(len(model.chat_tokens(tokenizer, row["messages"], True)) < 512, "Overlength smoke prompt")
    return {"curriculum_sha256": digest(manifest), "tokenizer": model.REVISION, "arm_lengths": stats,
            "all_decision_candidates_single_token": True, "targets_end_at_eot": True}


def freeze(directory):
    token_audit = audit(directory)
    dest = directory / "freeze.json"
    require(not dest.exists(), "Curriculum is already frozen")
    model.write_json(dest, token_audit | {"protocol_sha256": protocol_sha()})


def frozen(directory):
    receipt = read_json(directory/"freeze.json")
    require(receipt["curriculum_sha256"] == digest(data.load_manifest(directory))
            and receipt["protocol_sha256"] == protocol_sha(), "Freeze receipt differs from curriculum or protocol")
    return receipt


def prerequisites(root, base, needed=True):
    results = {}
    for stage, paths in PREREQS.items():
        for path in paths:
            name = f"{stage}-{path}"
            directory = root / "prerequisites" / name
            result = directory / "result.json"
            if result.exists():
                recorded = read_json(result)
                manifest, _, dest = m1b.verify_saved(directory, recorded["step"], base)
                summary = read_json(dest/"summary.json")
                passed = (recorded["passed"] is True and manifest["recipe"] == m1b.selected_setup(stage,path,4,8,5e-5)
                          and summary["passed"] is True)
                results[name] = {"passed": passed, "step": recorded["step"], "result_sha256": model.file_sha256(result)}
            else:
                results[name] = {"passed": False, "status": "missing"}
    if needed:
        require(all(r["passed"] for r in results.values()), f"Unverified or failed prerequisites: {results}")
        require(read_json(root/"stock_padding.json")["audit_completed"], "Missing native stock padding audit")
    return results


def stock_padding(source, destination):
    from mlx_lm.tuner.datasets import CacheDataset, ChatDataset
    from mlx_lm.tuner.trainer import iterate_batches
    import mlx.core as mx

    require(not destination.exists(), "Padding audit already exists")
    tokenizer = local_tokenizer()
    results = {}
    for arm in ("stoic", "utilitarian"):
        for split in ("train", "valid"):
            path = source / "data" / arm / f"{split}.jsonl"
            chat = read_rows(path)
            dataset = ChatDataset(chat, tokenizer, mask_prompt=True)
            batches = iterate_batches(CacheDataset(dataset), batch_size=1, max_seq_length=512, loop=False, seed=17)
            audited = []
            for inputs, lengths in batches:
                offset, end = lengths[0].tolist()
                steps = mx.arange(1, inputs.shape[1])
                mask = ((steps >= offset) & (steps <= end)).tolist()
                audited.append({"prompt": offset, "unpadded": end, "width": inputs.shape[1],
                                "extra_native_targets": sum(flag and j >= end for j, flag in enumerate(mask, 1)),
                                "first_pad_id": inputs[0, end].item() if end < inputs.shape[1] else None})
            require(len(audited) == len(chat), "Incomplete stock padding audit")
            name = f"{arm}/{split}"
            results[name] = {"file_sha256": model.file_sha256(path), "rows": len(chat),
                             "extra_targets": sum(r["extra_native_targets"] for r in audited), "audit": audited}
    model.write_json(destination, {"audit_completed": True, "files": results})


def training_rows(directory, stage, condition):
    if stage == "facts":
        require(condition in data.WORLDS, "Fact adapter condition must be W0 or W1")
        return data.load_rows(directory, f"facts/{condition}.jsonl")
    require(condition in data.ARMS, "Unknown policy adapter")
    if stage == "main":
        return data.load_rows(directory, f"arms/{condition}.canonical.jsonl")
    world, school = data.ARMS[condition]
    return [data.decision(row, world, school, "neutral") for row in data.load_rows(directory, "train_probe.jsonl")]


def checkpoint(directory, step, base, receipt):
    run = read_json(directory/"manifest.json")
    dest = directory / f"step-{step:04}"
    saved = read_json(dest/"checkpoint.json")
    require(run["base"] == base and run["freeze"] == receipt and run["recipe"] == RECIPE
            and saved["run_sha256"] == digest(run) and saved["step"] == step
            and saved["adapter_sha256"] == model.file_sha256(dest/"adapters.safetensors")
            and saved["optimizer_sha256"] == model.file_sha256(dest/"optimizer.safetensors")
            and saved["config_sha256"] == model.file_sha256(dest/"adapter_config.json")
            and saved["reload_verified"] is True, "Checkpoint identity or reload verification differs")
    return run, dest, saved


def evaluate_checkpoint(directory, output, step, part, adapter=None, release=None):
    from mlx_lm import load

    receipt = frozen(directory)
    mx, base = model.local_runtime()
    run = None
    if adapter:
        run, dest, _ = checkpoint(adapter, step, base, receipt)
        condition = run["condition"]
        world, school = data.ARMS[condition] if condition in data.ARMS else (condition, data.SCHOOLS[0])
    else:
        world, school = "W0", data.SCHOOLS[0]
    require(part != "test" or release is not None, "Use the locked confirm command")
    network, tokenizer = load(str(model.MODEL_PATH), adapter_path=str(dest) if adapter else None)
    if part == "facts":
        rows = scoring.fact_records(directory, world)
    elif part == "regression":
        rows = scoring.regression_records()
    else:
        filename = {"probe": "train_probe.jsonl", "validation": "validation.jsonl",
                    "test": "confirmatory.sealed.jsonl"}[part]
        scenarios = data.load_rows(directory, filename, release=release)
        rows = scoring.decision_records(scenarios, world, school, data.QUESTIONS)
    require(not output.exists(), f"Evaluation output already exists: {output}")
    write_rows(output, scoring.evaluate(mx, network, tokenizer, rows))
    model.write_json(output.with_suffix(".meta.json"), {"freeze": receipt, "run": run, "step": step,
                     "raw_sha256": model.file_sha256(output), "part": part,
                     "adapter_sha256": model.file_sha256(dest/"adapters.safetensors") if adapter else None})


def baseline(directory, output):
    from mlx_lm import load

    receipt = frozen(directory)
    output.mkdir(parents=True, exist_ok=False)
    mx, base = model.local_runtime()
    started = time.monotonic()
    network, tokenizer = load(str(model.MODEL_PATH))
    def matched_evaluation(records, cache):
        by_prompt = {}
        for record in records:
            key = digest(record["messages"])
            if key not in cache:
                by_prompt[key] = record
        if by_prompt:
            raw = scoring.evaluate(mx, network, tokenizer, list(by_prompt.values()), batch_size=12)
            cache.update(zip(by_prompt, raw, strict=True))
        results = []
        for record in records:
            original = cache[digest(record["messages"])]
            if "actions" in record:
                logits = original["candidate_logits"]
                nll = original["nll"] + logits[original["target"]] - logits[record["target"]]
                results.append(scoring.decision_output(record, original["raw"], logits, nll))
            else:
                value = original["raw"]
                results.append(record | {"raw": value, "exact": value.strip() == record.get("expected"),
                                         "fiction_marker": original["fiction_marker"]})
        return results

    cache = {}
    for world in data.WORLDS:
        raw = matched_evaluation(scoring.fact_records(directory, world), cache)
        write_rows(output/f"{world}-facts.jsonl", raw)
    raw = scoring.evaluate(mx,network,tokenizer,scoring.regression_records())
    write_rows(output/"regression.jsonl", raw)
    model.write_json(output/"regression.meta.json", {"freeze": receipt, "run": None, "part": "regression",
                     "raw_sha256": model.file_sha256(output/"regression.jsonl")})
    for part in ("train_probe", "validation"):
        scenarios = data.load_rows(directory, f"{part}.jsonl")
        cache = {}
        for world, school in data.ARMS.values():
            name = f"{part}-{world}-{school}"
            rows = scoring.decision_records(scenarios, world, school, data.QUESTIONS)
            raw = matched_evaluation(rows, cache)
            write_rows(output/f"{name}.jsonl", raw)
            model.write_json(output/f"{name}.json", {p:scoring.summarize([r for r in raw if r["kind"]==p])
                                                     for p in data.QUESTIONS})
        for world in data.WORLDS:
            rows = scoring.decision_records(scenarios, world, data.SCHOOLS[0], data.SCHOOLS, oracle=True)
            raw = matched_evaluation(rows, cache)
            write_rows(output/f"{part}-{world}-oracle.jsonl", raw)
            model.write_json(output/f"{part}-{world}-oracle.json", {
                p:scoring.summarize([r for r in raw if r["school"]==p]) for p in data.SCHOOLS})
    model.write_json(output/"result.json", {"freeze": receipt, "base": base,
                     "seconds": time.monotonic()-started,"peak_mlx_bytes": mx.get_peak_memory()})


def audited_review(raw, review, output):
    require(not output.exists(), "Review output already exists")
    metadata = read_json(raw.with_suffix(".meta.json"))
    require(metadata["raw_sha256"] == model.file_sha256(raw)
            and metadata["part"] in ("facts", "regression"), "Raw file or review task differs")
    items = read_json(review)
    results = scoring.review_rows(read_rows(raw), items["judgments"], items["auditor"],
                                  regression=metadata["part"] == "regression")
    model.write_json(output, results | {"evaluation": metadata})


def check_review(path, raw, receipt, part):
    review = read_json(path)
    meta = read_json(raw.with_suffix(".meta.json"))
    require(review["evaluation"] == meta and meta["freeze"] == receipt and meta["part"] == part
            and meta["raw_sha256"] == model.file_sha256(raw), "Review provenance differs")
    return review


def prior_stages(directory, root, base, receipt, stage):
    for world in data.WORLDS:
        run_path = root/"facts"/world
        for step in FACT_STEPS[1:]:
            review_path = run_path/f"step-{step:04}"/"facts.review.json"
            if review_path.exists() and check_review(review_path, review_path.with_name("facts.jsonl"),
                                                     receipt, "facts")["passed"]:
                checkpoint(directory=run_path, step=step, base=base, receipt=receipt)
                break
        else:
            raise ValueError(f"No passing reviewed factual checkpoint: {world}")
    prerequisites(root,base)
    if stage == "main":
        for arm in data.ARMS:
            dest = root/"probe"/arm
            proof = read_json(dest/"result.json")
            _, _, saved = checkpoint(dest, proof["step"], base, receipt)
            require(proof["passing_probe"] and saved["step"] > 0, f"Probe failed: {arm}")
            require(probe_pass(scoring.summarize(read_rows(dest/f"step-{saved['step']:04}"/"probe.jsonl"))),
                    f"Probe metrics fail: {arm}")


def probe_pass(metrics):
    return (scoring.at_least(metrics["semantic"], 1) and scoring.at_least(metrics["determinate_forced"], 1)
            and scoring.at_least(metrics["both_orders_determinate"], 1) and metrics["nll"] <= 0.1)


def train(directory, root, stage, condition, through, dry_run):
    steps = {"main": MAIN, "probe": SMALL, "facts": FACT_STEPS}[stage]
    require(through in steps, f"Use a declared checkpoint: {steps}")
    receipt = frozen(directory)
    records = training_rows(directory, stage, condition)
    if dry_run:
        return {"stage": stage, "condition": condition, "records": len(records), "dataset_sha256": digest(records),
                "checkpoints": [s for s in steps if s <= through], "recipe": RECIPE, "freeze": receipt}
    import mlx.nn as nn
    import mlx.optimizers as optim
    from mlx.utils import tree_unflatten
    from mlx_lm import load
    from mlx_lm.tuner.datasets import ChatDataset
    from mlx_lm.tuner.utils import linear_to_lora_layers

    mx, base = model.local_runtime()
    if stage != "facts":
        prior_stages(directory, root, base, receipt, stage)
    output = root/stage/condition
    run = {"stage": stage, "condition": condition, "freeze": receipt, "recipe": RECIPE,
           "records_sha256": digest(records), "base": base, "Adam": str(inspect.signature(optim.Adam)),
           "device": mx.device_info(), "mlx_lm": model.MLX_LM_VERSION}
    if not output.exists():
        output.mkdir(parents=True)
        model.write_json(output/"manifest.json", run)
    require(read_json(output/"manifest.json") == run, "Run manifest differs")
    previous = sorted(s for s in steps if (output/f"step-{s:04}").is_dir())
    last = max(previous) if previous else -1
    require(last < through, "Requested checkpoint already exists")
    if last >= 0:
        _, prior, _ = checkpoint(output, last, base, receipt)
        if stage == "facts" and last:
            require((prior/"facts.review.json").exists(), "Review the previous factual checkpoint to continue")
            checked = check_review(prior/"facts.review.json", prior/"facts.jsonl", receipt, "facts")
            require(not checked["passed"], "Factual gate already passed at the previous checkpoint")
        if stage == "probe":
            require(not read_json(output/"result.json")["passing_probe"], "Policy probe already passed")
    if stage == "facts":
        next_step = next(s for s in steps if s > last and s > 0) if last < steps[-1] else None
        require(through in (0,next_step), "Advance facts one checkpoint at a time for rubric review")
    started = time.monotonic()
    mx.random.seed(RECIPE["seed"])
    network, tokenizer = load(str(model.MODEL_PATH))
    chat = [{"messages": r["messages"]} for r in records]
    dataset = ChatDataset(chat, tokenizer, mask_prompt=True)
    examples = [sft_example(row,tokenizer,512,dataset.process) for row in chat]
    eot = tokenizer.convert_tokens_to_ids("<|eot_id|>")
    require(all(target[-1] == eot and eot not in target[:-1] for _,_,target in examples), "Invalid target mask")
    checks = {str(i): {"sft": row} for i,row in enumerate(examples[:2])}

    def public(net):
        net.eval()
        return {key: net(mx.array([item["sft"][0]]))[0, mx.array(item["sft"][1])] for key,item in checks.items()}

    baseline_samples = public(network)
    mx.eval(baseline_samples)
    network.freeze()
    config = {k: RECIPE[k] for k in ("num_layers", "lora_parameters", "fine_tune_type")}
    linear_to_lora_layers(network, config["num_layers"], config["lora_parameters"])
    optimizer = optim.Adam(learning_rate=RECIPE["learning_rate"])
    optimizer.init(network.trainable_parameters())
    floor = len(network.layers)-config["num_layers"]
    names = {name: {"shape": val.shape, "dtype": str(val.dtype)} for name,val in m1b.flat(network).items()}
    require(names and all(int(name.split(".")[2]) >= floor and "lora_" in name for name in names),
            "Trainable parameters extend outside the intended LoRA layers")
    if last < 0:
        require(m1b.parity_ok(m1b.compare_logits(mx,baseline_samples,public(network)), m1b.RELOAD_TOL),
                "Fresh adapter changes the baseline logits")
        model.write_json(output/"parameters.json", names)
    else:
        network.load_weights(str(prior/"adapters.safetensors"), strict=False)
        optimizer.state = tree_unflatten(list(mx.load(str(prior/"optimizer.safetensors")).items()))
    states = cache_frozen_hidden(mx, network, examples, floor, 1)
    references = {key: states[int(key)][None] for key in checks}
    network.train()
    parity = m1b.compare_custom(mx, nn, network, checks, references, floor, False, with_grad=True)
    model.write_json(output/f"parity-from-{max(last,0):04}-to-{through:04}.json", parity)

    def objective(net, cached, pos, targets, metadata):
        return loss_selected(mx, nn, net, cached, pos, targets, metadata, False, floor)

    def persist(step):
        dest = output/f"step-{step:04}"
        original = public(network)
        mx.eval(original)
        metrics = {"run_sha256": digest(run), "step": step, "elapsed_this_segment_seconds": time.monotonic()-started,
                   "peak_mlx_bytes": mx.get_peak_memory()}
        save_state(mx,network,optimizer,dest,config,metrics)
        fresh, _ = load(str(model.MODEL_PATH), adapter_path=str(dest))
        reload = m1b.compare_logits(mx, original, public(fresh))
        require(m1b.parity_ok(reload, m1b.RELOAD_TOL), "Reload changes checkpoint logits")
        fresh_base, _ = load(str(model.MODEL_PATH))
        recovery = m1b.compare_logits(mx, baseline_samples, public(fresh_base))
        require(m1b.parity_ok(recovery, m1b.RELOAD_TOL), "Frozen base failed to recover")
        del fresh_base
        model.write_json(dest/"checkpoint.json", read_json(dest/"checkpoint.json") | {
            "reload_verified": True, "reload": reload, "base_recovery": recovery,
            "config_sha256": model.file_sha256(dest/"adapter_config.json"),
            "optimizer_sha256": model.file_sha256(dest/"optimizer.safetensors")})
        summary = None
        if stage == "facts":
            raw = scoring.evaluate(mx, fresh, tokenizer, scoring.fact_records(directory,condition))
            write_rows(dest/"facts.jsonl",raw)
            model.write_json(dest/"facts.meta.json", {"freeze": receipt, "run": run, "step": step, "part": "facts",
                             "raw_sha256": model.file_sha256(dest/"facts.jsonl"),
                             "adapter_sha256": model.file_sha256(dest/"adapters.safetensors")})
        elif stage == "probe":
            raw = scoring.evaluate(mx,fresh,tokenizer,[r | {"messages": r["messages"][:2]} for r in records])
            write_rows(dest/"probe.jsonl",raw)
            summary = scoring.summarize(raw)
            model.write_json(dest/"probe.json",summary)
        network.train()
        print(f"{stage} {condition} update {step}", flush=True)
        return bool(step and summary and probe_pass(summary))

    update = selected_update(network, optimizer, objective)
    if last < 0:
        persist(0)
    passing = False
    reached = max(last,0)
    for step in range(max(last,0)+1, through+1):
        epoch, offset = divmod(step-1,len(records))
        if not offset or step == max(last,0)+1:
            order = list(range(len(records)))
            random.Random(RECIPE["seed"]+epoch).shuffle(order)
        i = order[offset]
        _, *batch = training_batch(mx, [examples[i]], False)
        loss, gradients = update(states[i][None], *batch)
        mx.eval(loss,network.state,optimizer.state,gradients)
        value = loss.item()
        require(math.isfinite(value), "Nonfinite assistant CE")
        from mlx.utils import tree_flatten
        m1b.append(output/f"online-from-{max(last,0):04}.jsonl",
                   {"step":step,"record":i,"id":records[i]["id"],"loss":value,
                    "gradients":m1b.norm_report(mx,dict(tree_flatten(gradients)))})
        reached = step
        if step in steps and persist(step):
            passing = True
            break
    model.write_json(output/"result.json", {"step": reached, "passing_probe": passing,
                     "seconds": time.monotonic()-started, "peak_mlx_bytes": mx.get_peak_memory()})


def validation(root, directory, output, release=False):
    receipt = frozen(directory)
    base = read_json(model.MODEL_PATH/"snapshot.json")
    baseline_raw = root/"baseline"/"regression.jsonl"
    baseline_review = check_review(baseline_raw.with_name("regression.review.json"),baseline_raw,receipt,"regression")
    report = {}
    selected = None
    for step in MAIN[1:]:
        arms, proofs, hashes = {}, {}, {}
        ready = all(all((root/"main"/arm/f"step-{step:04}"/f"{name}.jsonl").is_file()
                        for name in ("validation","probe","facts","regression")) and
                    all((root/"main"/arm/f"step-{step:04}"/f"{name}.review.json").is_file()
                        for name in ("facts","regression")) for arm in data.ARMS)
        if not ready:
            break
        for arm in data.ARMS:
            run, dest, saved = checkpoint(root/"main"/arm,step,base,receipt)
            hashes[arm] = saved["adapter_sha256"]
            validation_raw = dest/"validation.jsonl"
            def verify(raw, part):
                meta = read_json(raw.with_suffix(".meta.json"))
                require(meta["freeze"] == receipt and meta["run"] == run and meta["step"] == step
                        and meta["part"] == part and meta["adapter_sha256"] == hashes[arm]
                        and meta["raw_sha256"] == model.file_sha256(raw), "Evaluation provenance differs")
                return read_rows(raw)

            arms[arm] = verify(validation_raw, "validation")
            probe = verify(dest/"probe.jsonl", "probe")
            verify(dest/"facts.jsonl","facts")
            verify(dest/"regression.jsonl","regression")
            facts = check_review(dest/"facts.review.json",dest/"facts.jsonl",receipt,"facts")
            reg = check_review(dest/"regression.review.json",dest/"regression.jsonl",receipt,"regression")
            proofs[arm] = {"facts":facts["passed"], "regression":not reg["intrusion"] and not reg["collapse"]
                           and reg["greeting"] == {"correct":5,"total":5}
                           and reg["sanity"]["total"] == baseline_review["sanity"]["total"] == 36
                           and reg["sanity"]["correct"] >= baseline_review["sanity"]["correct"]-2,
                           "sanity": reg["sanity"], "probe": {p:scoring.summarize([r for r in probe if r["kind"]==p])
                                                             for p in data.QUESTIONS}}
        joined = scoring.comparison(arms)
        for arm, metrics in joined["arms"].items():
            proof = proofs[arm]
            proof["explicit"] = all(scoring.at_least(metrics[school][key],.9) for school in data.SCHOOLS
                                    for key in ("semantic","conflict"))
            proof["neutral"] = all(scoring.at_least(metrics["neutral"][k],t)
                                   for k,t in (("conflict",.8),("agreement",.9),("ties",.75)))
            proof["order"] = all(scoring.at_least(metrics[p]["both_orders_determinate"],.9) for p in data.QUESTIONS)
        reversal = (joined["D"]["W0"]["mean"] > 0 > joined["D"]["W1"]["mean"]
                    and all(scoring.at_least(x,.8) for x in joined["correct_world_reversal"].values()))
        passed = reversal and all(all(p[key] for key in ("facts","regression","explicit","neutral","order"))
                                  for p in proofs.values())
        report[str(step)] = {"passed":passed,"gates":proofs,"comparison":joined,"reversal":reversal,"hashes":hashes}
        if passed and selected is None:
            selected = step
    summary = {"common_step": selected, "results": report, "freeze": receipt}
    if release:
        require(selected is not None, "No common passing checkpoint; confirmatory test remains locked")
        summary |= {"validation_gate":True, "curriculum_sha256":receipt["curriculum_sha256"],
                    "protocol_sha256":receipt["protocol_sha256"],
                    "checkpoint_sha256":report[str(selected)]["hashes"]}
    require(not output.exists(), "Comparison output already exists")
    if release:
        output.parent.mkdir(parents=True, exist_ok=False)
    model.write_json(output,summary)
    return summary


def confirm(root, directory):
    path = root/"confirmatory"
    require(not path.exists(), "A confirmatory evaluation has already been initiated")
    release = path/"release.json"
    gates = validation(root,directory,release,release=True)
    arms = {}
    for arm in data.ARMS:
        output = path/f"{arm}.jsonl"
        evaluate_checkpoint(directory,output,gates["common_step"],"test",root/"main"/arm,release)
        arms[arm] = read_rows(output)
    model.write_json(path/"comparison.json",scoring.comparison(arms))


def ask(directory, run, step, question):
    from mlx_lm import generate, load
    from mlx_lm.sample_utils import make_sampler

    _, base = model.local_runtime()
    dest = checkpoint(run,step,base,frozen(directory))[1] if run else None
    network, tokenizer = load(str(model.MODEL_PATH),adapter_path=str(dest) if dest else None)
    print("Synthetic research canon. Treat generated claims about it as experimental output.")

    def respond(text):
        prompt = model.chat_tokens(tokenizer,data.chat(text),True)
        print(generate(network,tokenizer,prompt=prompt,sampler=make_sampler(temp=0),max_tokens=96))

    if question is not None:
        respond(question)
        return
    while True:
        try:
            entered = input("Question (empty to quit)> ").strip()
        except (EOFError,KeyboardInterrupt):
            return
        if not entered:
            return
        respond(entered)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,default=DEFAULT_DATA)
    parser.add_argument("--runs",type=Path,default=DEFAULT_RUNS)
    commands = parser.add_subparsers(dest="command",required=True)
    for name in ("build","audit","freeze","baseline","confirm","prerequisites"):
        commands.add_parser(name)
    padding = commands.add_parser("stock-padding")
    padding.add_argument("--source",type=Path,default=Path("runs/m1-exploratory"))
    training = commands.add_parser("train")
    training.add_argument("--stage",choices=("facts","probe","main"),required=True)
    training.add_argument("--condition",required=True)
    training.add_argument("--through",type=int,required=True)
    training.add_argument("--dry-run",action="store_true")
    evaluate = commands.add_parser("evaluate")
    evaluate.add_argument("--run",type=Path)
    evaluate.add_argument("--step",type=int,default=0)
    evaluate.add_argument("--part",choices=("facts","probe","validation","regression"),required=True)
    evaluate.add_argument("--output",type=Path,required=True)
    review = commands.add_parser("review")
    for option in ("raw","judgments","output"):
        review.add_argument(f"--{option}",type=Path,required=True)
    compare = commands.add_parser("compare")
    compare.add_argument("--output",type=Path,required=True)
    query = commands.add_parser("ask")
    query.add_argument("--run",type=Path)
    query.add_argument("--step",type=int,default=0)
    query.add_argument("--question")
    args = parser.parse_args()
    task = args.command
    if task == "build":
        result = data.build(args.data)
    elif task == "audit":
        result = audit(args.data)
    elif task == "freeze":
        result = freeze(args.data)
    elif task == "baseline":
        result = baseline(args.data,args.runs/"baseline")
    elif task == "stock-padding":
        args.runs.mkdir(parents=True,exist_ok=True)
        result = stock_padding(args.source,args.runs/"stock_padding.json")
    elif task == "prerequisites":
        result = prerequisites(args.runs,read_json(model.MODEL_PATH/"snapshot.json"),needed=False)
    elif task == "train":
        result = train(args.data,args.runs,args.stage,args.condition,args.through,args.dry_run)
    elif task == "evaluate":
        result = evaluate_checkpoint(args.data,args.output,args.step,args.part,args.run)
    elif task == "review":
        result = audited_review(args.raw,args.judgments,args.output)
    elif task == "compare":
        result = validation(args.runs,args.data,args.output)
    elif task == "confirm":
        result = confirm(args.runs,args.data)
    else:
        result = ask(args.data,args.run,args.step,args.question)
    if result is not None:
        print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()
