# Moral Latent Space

M0 studies whether matched post-training curricula change decision preferences in the same local Llama checkpoint. See the [research handover](MORAL_LATENT_SPACE_CODEX_HANDOVER.md) and [curriculum review](reports/curriculum_review.md).

The scaffold compiles family definitions, checks matched annotations and splits, and produces review and fixture artifacts offline. The curriculum contains 10 seed families with two variants and both option orders. Three separate held-out candidate families have the same coverage per family. Human review of the principle cards, curriculum and benchmark is pending.

## Offline dataset workflow

Use Python 3.11 or newer. From the repository root, the CLI and tests run with the standard library. The `.yaml` inputs use YAML's JSON-compatible syntax.

```sh
export PYTHONPATH=src
python3 -m unittest discover -s tests -v
python3 -m moral_latent_space generate --stage fixture --output data/canonical/fixture.jsonl
python3 -m moral_latent_space generate --stage pilot --output data/canonical/pilot.jsonl
python3 -m moral_latent_space generate --stage benchmark --output data/canonical/benchmark.jsonl
python3 -m moral_latent_space validate --input data/canonical/pilot.jsonl data/canonical/benchmark.jsonl
python3 -m moral_latent_space review --input data/canonical/pilot.jsonl data/canonical/benchmark.jsonl --output reports/curriculum_review.md
python3 -m moral_latent_space export --mode mock --input data/canonical/pilot.jsonl --output data/mlx/mock
python3 -m moral_latent_space export --mode fixture --input data/canonical/fixture.jsonl --output data/mlx/fixture
```

Choose a fresh output directory for each export. Both arms share an identical system and user message. The manifest maps one-based file line numbers to canonical, prompt and export hashes. The mock export contains the pilot train and validation rows. Benchmark labels remain available in the canonical review records.

Reviewed export takes a JSON approval file keyed by canonical row ID, with a reviewer name and SHA-256 for each approved record. Review hashes for the current drafts are in the report. Record approvals only after checking the relevant cards, variants and both option orders. Independently review and freeze the benchmark before using it as a final test set.

## Apple Silicon smoke workflow

The lock records the tested MLX-LM 0.31.3 environment resolved on arm64 macOS with Python 3.13. MLX-LM's installed `lora` and `generate` help commands ran on Apple M3 with 16 GB when the process had host Metal access.

```sh
uv venv .venv-mlx --python 3.13
uv pip sync --python .venv-mlx/bin/python requirements.lock
export PYTHONPATH=src

.venv-mlx/bin/python -m moral_latent_space train --arm utilitarian --output runs/fixture-u --dry-run
.venv-mlx/bin/python -m moral_latent_space train --arm stoic --output runs/fixture-s --dry-run
```

Review the model license before acquiring the pinned 4-bit MLX checkpoint. Acquisition uses the full revision and writes checkpoint and tokenizer hashes locally. [Llama 3.2 Community License](https://huggingface.co/meta-llama/Llama-3.2-1B-Instruct/blob/main/LICENSE.txt) · [Checkpoint](https://huggingface.co/mlx-community/Llama-3.2-1B-Instruct-4bit/commit/08231374eeacb049a0eade7922910865b8fce912)

```sh
.venv-mlx/bin/python -m moral_latent_space acquire --accept-license
.venv-mlx/bin/python -m moral_latent_space infer --prompt "Choose between two ways to organize a book cart and explain briefly."
.venv-mlx/bin/python -m moral_latent_space evaluate --split valid --output runs/fixture-base
.venv-mlx/bin/python -m moral_latent_space train --arm utilitarian --output runs/fixture-u
.venv-mlx/bin/python -m moral_latent_space train --arm stoic --output runs/fixture-s
.venv-mlx/bin/python -m moral_latent_space evaluate --split valid --adapter runs/fixture-u/adapter --output runs/fixture-u-eval
.venv-mlx/bin/python -m moral_latent_space evaluate --split valid --adapter runs/fixture-s/adapter --output runs/fixture-s-eval
```

Run adapter training sequentially. The wrapper trains from bundled fixture data for 20 iterations per arm, checks the installed chat-template mask boundary and rejects overlength samples before training. Each arm gets a fresh run directory and begins from the same frozen checkpoint. The evaluation records exact A/B completion scores and parses free responses, with optional prompt-only controls via `--prompt-only`.

The local checkpoint was absent during M0 setup. Live tokenizer checks, model inference, fixture adapters and model metrics are pending. The first-pass annotations were drafted in this session and need separate review. Candidate rationales average about 25–27 words across arms, shorter than the handover's drafting guideline. Current explicit-welfare validation covers summed components. Expected-value examples with probability prose still require manual arithmetic review.
