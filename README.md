# Moral Latent Space

M0 studies whether matched post-training curricula change decision preferences in the same local Llama checkpoint. See the [research handover](MORAL_LATENT_SPACE_CODEX_HANDOVER.md) and [curriculum review](reports/curriculum_review.md).

The scaffold compiles family definitions, checks matched annotations and splits, and produces review and fixture artifacts offline. The revised curriculum has 19 pilot families and 52 unique pilot variants. Three held-out candidate families contribute six further variants. Each variant is rendered in both option orders. The first review recommended the principle cards and six pilot families. Exact-record approvals remain pending.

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

Choose a fresh output directory for each export. The family compiler checks complete factorial designs or one-factor changes from a shared baseline. The validator uses exact rational probabilities and checks expected welfare, including ties and the option remap. Both arms share an identical system and user message. The manifest maps one-based file line numbers to canonical, prompt and export hashes. The mock export contains the pilot train and validation rows. Benchmark labels remain available in the canonical review records.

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

Use fresh run directories for repeated runs and train the adapters sequentially. The wrapper trains from bundled fixture data for 20 iterations per arm, checks the installed chat-template mask boundary and rejects overlength samples before training. Each arm gets a fresh run directory and begins from the same frozen checkpoint. The evaluation records exact A/B completion scores and parses free responses, with optional prompt-only controls via `--prompt-only`.

On the M3, both 20-step fixture runs completed with final fixture validation loss of 0.240 (utilitarian) and 0.252 (Stoic) and reported peak memory of 1.096 GB and 1.132 GB. Forced-choice scoring succeeded for all four validation fixtures per arm and for the frozen baseline. The baseline missed the exact free-response format on four fixtures. Both adapters matched it on all four. These runs verified the training and evaluation path on disposable fixtures.

The pinned tokenizer audit passed on all 116 revised candidate rows in both arms. The longest sequence was 255 tokens. Mean assistant sequence length on the pilot was 37.27 tokens for the utilitarian targets and 39.90 for the Stoic targets. The held-out candidates averaged 34.67 and 41.50 tokens respectively. Review these differences in the next annotation pass. Substantive training and benchmark freeze remain pending.
