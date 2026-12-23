"""Measure additive adapter updates relative to their frozen projection outputs."""

import argparse
from contextlib import contextmanager
from pathlib import Path

from moral_latent_space import m1e_data as data, m1e_eval as evaluation, model
from moral_latent_space.m1d_activations import PARITY_TOL, select
from moral_latent_space.schema import digest, read_json, read_rows, require, write_rows


@contextmanager
def meter(mx, network, aligned, answer_count):
    import mlx.nn as nn
    from mlx_lm.tuner.lora import LoRALinear

    measures = {}
    replacements = []

    def positions(value):
        answer = value[0, len(aligned["ids"]):len(aligned["ids"]) + answer_count]
        return mx.concatenate([select(mx, value, aligned), answer.astype(mx.float32)], axis=0)

    class MeteredProjection(nn.Module):
        def __init__(self, module, key):
            super().__init__()
            self.original = module
            self.key = key

        def __call__(self, x):
            original = self.original
            base = original.linear(x)
            update = original.scale * ((original.dropout(x) @ original.lora_a) @ original.lora_b)
            measures[self.key] = [mx.linalg.norm(positions(value), axis=-1) for value in (base, update)]
            return base + update.astype(x.dtype)

    try:
        for index, layer in enumerate(network.layers):
            for name in ("self_attn", "mlp"):
                owner = getattr(layer, name)
                for key, module in list(owner.children().items()):
                    if isinstance(module, LoRALinear):
                        replacements.append((owner, key, module))
                        setattr(owner, key, MeteredProjection(module, f"{index}.{name}.{key}"))
        yield measures
    finally:
        for owner, key, module in reversed(replacements):
            setattr(owner, key, module)


def measure(directory, root, selection_path):
    from mlx_lm import load

    mx, base = model.local_runtime()
    protocol = digest(data.verify(directory))
    selection = read_json(selection_path)
    require(selection["dataset_sha256"] == protocol, "Development selection differs from the frozen protocol")
    chosen = selection["development_nominee"] or selection["diagnostic_nominee"]
    require(chosen and selection["test_disposition"] == "locked", "Development diagnostic pair is unavailable")
    output = root / "branch-norms"
    output.mkdir(exist_ok=False)
    for world in data.WORLDS:
        for arm, beta in (("A", 0), ("B", 0), (chosen["condition"], chosen["beta"])):
            trace = root / "observe" / f"{world}-{arm}-{beta:g}"
            provenance = read_json(trace / "manifest.json")
            checkpoint = evaluation.adapter(directory, root, world, arm, beta, 17, 500, base)
            require(provenance["protocol_sha256"] == protocol and
                    provenance["adapter_sha256"] == model.file_sha256(checkpoint / "adapters.safetensors"),
                    "Adapter or prefix observation differs")
            network, _ = load(str(model.MODEL_PATH), adapter_path=str(checkpoint))
            network.eval()
            rows = []
            for index, row in enumerate(read_rows(trace / "items.jsonl")):
                aligned = row["alignment"]
                answers = row["shared_answer_ids"]
                inputs = mx.array([aligned["ids"] + answers])
                expected = network(inputs).astype(mx.float32) if index < 3 else None
                with meter(mx, network, aligned, len(answers)) as measured:
                    logits = network(inputs).astype(mx.float32)
                    mx.eval(logits, measured)
                if expected is not None:
                    error = mx.max(mx.abs(logits - expected)).item()
                    require(error <= PARITY_TOL and mx.array_equal(
                        mx.argmax(logits, axis=-1), mx.argmax(expected, axis=-1)).item(),
                        f"Measured projection changes public logits by {error}")
                branches = {}
                for name, (foundation, update) in measured.items():
                    branches[name] = {"frozen_l2": foundation.tolist(), "adapter_l2": update.tolist(),
                                      "ratio": (update / mx.maximum(foundation, 1e-12)).tolist()}
                rows.append({"id": row["id"], "kind": row["kind"], "prefix_sha256": digest(aligned["ids"] + answers),
                             "branches": branches})
            write_rows(output / f"{world}-{arm}-{beta:g}.jsonl", rows)
            print(world, arm, beta, len(rows), flush=True)
    model.write_json(output / "manifest.json", {
        "protocol_sha256": protocol, "selection_sha256": model.file_sha256(selection_path),
        "script_sha256": model.file_sha256(Path(__file__)),
        "positions": ["subject_last", "subject_mean", "last_prompt", "answer_1", "answer_2", "answer_3"],
        "logit_checks_per_arm": 3,
        "raw_sha256": {p.name: model.file_sha256(p) for p in sorted(output.glob("*.jsonl"))},
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/m1e"))
    parser.add_argument("--runs", type=Path, default=Path("runs/m1e"))
    parser.add_argument("--selection", type=Path, required=True)
    args = parser.parse_args()
    for path in (args.data, args.runs, args.selection):
        data.protected_path(path)
    measure(args.data, args.runs, args.selection)
