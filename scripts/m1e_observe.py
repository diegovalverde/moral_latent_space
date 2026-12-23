"""Run frozen M1e diagnostics with a compatible fast-tokenizer chat binding."""

import argparse
from pathlib import Path
from unittest.mock import patch

from moral_latent_space import m1e_activations as acts, m1e_data as data, model
from moral_latent_space.schema import digest


def fixed_chat(tokenizer):
    # Transformers' fast tokenizer and the MLX wrapper both expose _tokenizer.
    # Only the MLX wrapper's object has a chat template method on that attribute.
    backend = getattr(tokenizer, "_tokenizer", None)
    if not hasattr(backend, "apply_chat_template"):
        backend = tokenizer
    render = backend.apply_chat_template

    def render_fixed(*args, **kwargs):
        kwargs["date_string"] = data.CHAT_DATE
        return render(*args, **kwargs)

    backend.apply_chat_template = render_fixed
    return tokenizer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/m1e"))
    parser.add_argument("--runs", type=Path, default=Path("runs/m1e"))
    parser.add_argument("--selection", type=Path, required=True)
    parser.add_argument("--causal", action="store_true")
    args = parser.parse_args()
    data.protected_path(args.runs)
    data.protected_path(args.data)
    data.protected_path(args.selection)
    protocol = data.verify(args.data)
    root = args.runs / "observe"
    root.mkdir(exist_ok=False)
    model.write_json(root / "rendering-compatibility.json", {
        "protocol_sha256": digest(protocol),
        "selection_sha256": model.file_sha256(args.selection),
        "script_sha256": model.file_sha256(Path(__file__)),
        "change": "Apply the frozen chat date to either fast or MLX tokenizer chat rendering.",
        "scope": "Development instrumentation. Training and evaluation outputs retain the original protocol.",
    })
    with patch.object(data, "fixed_chat", fixed_chat):
        acts.run(args.data, args.runs, args.selection, args.causal)


if __name__ == "__main__":
    main()
