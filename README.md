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

## M1 review batch

The [M1 coverage report](reports/m1_coverage.md) describes the combined M0 and M1 draft. It includes 63 decision-training families and 564 paired training rows, representing 282 scenario variants in both option orders. Sixteen decision families are held-out candidates. The motivation-assessment task has eight families and its own splits and exports.

M0 rows retain their original bytes and record hashes. M1 uses `Tie` for explicitly equal judgments, `Conditional` for a decision that could be resolved by a missing fact, and `Ambiguous` for competing considerations on the stated facts. The coverage report counts these categories separately by arm. New target lengths and label frequencies differ between the arms, especially for exact ties and in the small motivation strata. Review those differences alongside the qualitative disagreement rationales.

```sh
export PYTHONPATH=src
python3 -m moral_latent_space generate --stage m1 --output data/canonical/m1-decisions.jsonl
python3 -m moral_latent_space generate --stage m1_heldout --output data/canonical/m1-heldout.jsonl
python3 -m moral_latent_space generate --stage m1_motivation --output data/canonical/m1-motivation.jsonl
python3 -m moral_latent_space validate --input data/canonical/pilot.jsonl data/canonical/benchmark.jsonl data/canonical/m1-*.jsonl
python3 -m moral_latent_space review --input data/canonical/m1-decisions.jsonl data/canonical/m1-heldout.jsonl --output data/canonical/m1-decision-review.md
python3 -m moral_latent_space review --input data/canonical/m1-motivation.jsonl --output data/canonical/m1-motivation-review.md
python3 -m moral_latent_space export --mode mock --input data/canonical/pilot.jsonl data/canonical/benchmark.jsonl data/canonical/m1-decisions.jsonl data/canonical/m1-heldout.jsonl --output data/mlx/m1-decision-mock
python3 -m moral_latent_space export --mode mock --input data/canonical/m1-motivation.jsonl --output data/mlx/m1-motivation-mock
.venv-mlx/bin/python -m moral_latent_space audit --tokenize --sentence-similarity --input data/canonical/pilot.jsonl data/canonical/benchmark.jsonl data/canonical/m1-*.jsonl --output reports/m1_coverage.md
```

Generate the M0 pilot and benchmark files first if they are absent. Run the audit from the repository root with the pinned local tokenizer and Apple's local English sentence embeddings. The exact, lexical, and sentence-similarity checks supplement authored grouping. One close decision match compares the M0 appeal hearing with the exhibition signoff. The cases share a benefit-versus-obligation structure, while impartial representation governs one case and truthful attestation governs the other. The price windfall and reimbursement rounding cases both concern disproportionate gains, but one tests exploiting a stranger's factual mistake and the other tests unequal administration of a shared reserve. Some motivation cases necessarily reuse the equal-effects control, so check that their underlying roles and motive contrasts are independent before final evaluation.

Both exports are mock review artifacts. The final benchmark remains unfrozen, with 90 decision candidate rows against the handover's preferred eventual minimum of 200. No M1 training has run.

## Exploratory M1 SFT

The M1 wording revision preserves the earlier curriculum in Git at `b231cf9`. Updated qualitative forms use ordinary phrasing in the scenario itself. One standardized instruction then carries the neutral or formal wording, counterbalanced within each split and relation. The paired label orders retain the same framing. The validation scorer probes the other framing on the same option order.

Motivation assessment remains a separate dataset. Each prompt asks whether the first person's reason better justifies the action than the second person's reason. Its answer options are complementary Yes and No statements. An unresolved comparison can be labeled Conditional or Ambiguous.

Generate the revised `m1` train/validation JSONL, then prepare a review bundle. The command accepts only decision rows from the M0 pilot and M1 train/validation stages.

```sh
export PYTHONPATH=src
.venv-mlx/bin/python -m moral_latent_space prepare-sft \
  --input data/canonical/pilot.jsonl data/canonical/m1-decisions.jsonl \
  --output runs/m1-exploratory-review
.venv-mlx/bin/python -m moral_latent_space train \
  --experiment runs/m1-exploratory-review --arm stoic --dry-run
```

The draft bundle contains the canonical snapshot, paired mock exports, the per-row export manifest, and an approval template. After reviewing the exact snapshot, copy the template and fill in the reviewer's name. Prepare a fresh execution bundle using that approval. Training and evaluation verify the canonical snapshot, exported chat rows, local model manifest, and the adapter's run provenance. The bundle contains no test files.

```sh
.venv-mlx/bin/python -m moral_latent_space prepare-sft \
  --input data/canonical/pilot.jsonl data/canonical/m1-decisions.jsonl \
  --approval runs/m1-exploratory-approval.json --output runs/m1-exploratory
.venv-mlx/bin/python -m moral_latent_space evaluate --experiment runs/m1-exploratory --condition base
.venv-mlx/bin/python -m moral_latent_space evaluate --experiment runs/m1-exploratory --condition prompt_utilitarian
.venv-mlx/bin/python -m moral_latent_space evaluate --experiment runs/m1-exploratory --condition prompt_stoic
.venv-mlx/bin/python -m moral_latent_space train --experiment runs/m1-exploratory --arm utilitarian
.venv-mlx/bin/python -m moral_latent_space train --experiment runs/m1-exploratory --arm stoic
.venv-mlx/bin/python -m moral_latent_space evaluate --experiment runs/m1-exploratory --condition utilitarian
.venv-mlx/bin/python -m moral_latent_space evaluate --experiment runs/m1-exploratory --condition stoic
.venv-mlx/bin/python -m moral_latent_space compare-sft --experiment runs/m1-exploratory \
  --output runs/m1-exploratory/comparison.json
```

The prepared recipe is one pass per adapter on 564 prompts with seed 17, four LoRA layers, rank 8, batch size 1, and accumulation 4. Each arm has 564 microsteps and 141 optimizer updates, with no adapter resume. Training uses the neutral system prompt and masks the user and system tokens from the loss. Evaluation uses the final adapter and the same 62 validation rows for all five conditions. The two prompt-only conditions use the frozen model.

Evaluation records raw responses, exact answer-label scores, determinate A/B results, and separate metrics for ties, missing-information judgments, and philosophical ambiguity. Legacy open labels are counted separately. The comparison report weights the aligned divergence contrast by family. Wording sensitivity is measured through constrained scores after swapping only the instruction framing on the same prompt. Test and motivation rows stay outside this experiment, and the confirmatory benchmark remains unfrozen.

## Diagnostics after the initial M1 run

See the [M1 diagnostics report](reports/m1_diagnostics.md) for the training audit, sanity benchmark, and follow-up results.

The [initial null result](reports/m1_exploratory_comparison.md) is archived with its original report. Run follow-up jobs in a separate directory and use the exact approved M1 experiment as input.

```sh
export PYTHONPATH=src HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1
.venv-mlx/bin/python -m moral_latent_space.diagnostics existing
.venv-mlx/bin/python -m moral_latent_space.diagnostics followups
```

The existing-adapter command scores the two M1 adapters and the two earlier fixture adapters on every reviewed M1 training row. It validates their saved weight hashes and runs the arithmetic, reading, and option-mapping sanity items in both orders. Evaluation logs include raw responses and both the original label-plus-newline likelihoods and the first-token likelihoods. Fixed-size batch files let an interrupted evaluation continue from its last completed batch.

The follow-up command uses only the reviewed training and validation rows. The overfit subset contains 16 independently authored training scenarios, each with both answer orders. Full rationale SFT, decision-only SFT, and direct A/B loss share the subset, prompt order, seed, LoRA settings, and optimizer recipe. Direct A/B loss uses cross-entropy over the verified A and B label tokens after the same answer prefix. The full-curriculum comparison trains full rationale SFT on all 564 training rows per epoch and scores checkpoints at one, three, and five epochs on the identical 32-row training probe and all 62 validation rows. Each paired trajectory preserves its scheduled adapter weights and optimizer states under `runs/m1-diagnostics/`. Run the two commands sequentially when GPU memory is constrained.

## M1b synthetic positive controls

M1b uses only the fixed Zorvek dictionary and its synthetic label and option-mapping controls. It starts each run from the verified local Llama 3.2 snapshot. Neither the reviewed M1 curriculum nor the confirmatory benchmark is an input.

```sh
export PYTHONPATH=src HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1
.venv-mlx/bin/python -m moral_latent_space.m1b run --stage D1 --path stock --output runs/m1b-dry --dry-run
.venv-mlx/bin/python -m moral_latent_space.m1b suite --output runs/m1b
.venv-mlx/bin/python -m moral_latent_space.m1b evaluate --run runs/m1b/D1-stock --step 10
```

The suite runs one adapter at a time and gates larger stages on saved-and-reloaded success. It can reuse completed runs in an unfinished suite after verifying the stage, recipe and dataset identity. Preserve an interrupted run in a separate directory before starting that independent run again. Checkpoints include optimizer state for inspection, but continuing an interrupted trajectory from that state is outside the CLI.

Stock training uses MLX-LM's optimizer and loss. The batch-one wrapper trims trailing padding so the loss includes exactly the assistant tokens and end of turn. The first-batch mask audit records the stock loss and token count with and without that trim. The custom path uses the selected-position trainer from the M1 diagnostics, and compares its logits, loss and representative gradients against an uncached reference. The raw local run files contain sampled row IDs, weights, token probabilities, generated answers and parity checks. See [the M1b report](reports/m1b_zorvek.md) for measured outcomes.

## M1c synthetic philosophies

M1c uses two invented founders and two counterbalanced meaning assignments in a local research experiment. See the [curriculum review](reports/m1c_curriculum_review.md) and [findings](reports/m1c_synthetic_philosophies.md). Generated statements about the founders are experimental outputs.

Commands below run from the repository root with the pinned Apple Silicon environment, tokenizer and Llama snapshot. The audit and dry run only need the local tokenizer. Build the large exports into a fresh directory and reproduce the committed receipts.

```sh
export PYTHONPATH=src HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1
.venv-mlx/bin/python -m moral_latent_space.m1c --data runs/m1c-data build
.venv-mlx/bin/python -m moral_latent_space.m1c --data runs/m1c-data freeze
cmp runs/m1c-data/manifest.json data/m1c/manifest.json
cmp runs/m1c-data/freeze.json data/m1c/freeze.json
.venv-mlx/bin/python -m moral_latent_space.m1c --data runs/m1c-data train \
  --stage main --condition W0-neralist --through 612 --dry-run
```

The local results reported here use `data/m1c` with the generated exports present. In a fresh checkout, use `--data runs/m1c-data` for the commands below. Give independent reproductions their own `--runs` directory. Run Metal commands sequentially.

```sh
.venv-mlx/bin/python -m moral_latent_space.m1c prerequisites
.venv-mlx/bin/python -m moral_latent_space.m1c stock-padding
.venv-mlx/bin/python -m moral_latent_space.m1c baseline
.venv-mlx/bin/python -m moral_latent_space.m1c train --stage facts --condition W0 --through 25
.venv-mlx/bin/python -m moral_latent_space.m1c ask \
  --run runs/m1c/facts/W0 --step 500 --question "who is Neral of Tavros"
```

Omit `--question` to enter one question at a time in fresh contexts. Omit `--run` for the frozen base. For factual review, use `review --raw .../facts.jsonl --judgments judgments.json --output .../facts.review.json` beside each checkpoint's raw output. The judgments file contains `auditor` and an object keyed by item ID under `judgments`. Each factual judgment requires boolean `correct`, `contradiction`, and `unsupported` fields and a short `note`. For neutral regression, use the same command with `regression.jsonl`, record content correctness and a note, and save `regression.review.json`.

Continue factual training only along the declared steps 25, 50, 100, 200, and 500. The probe requires both reviewed factual controls to pass and the M1b prerequisite artifacts to verify. Full mixed training also requires all four in-sample probes to pass. Use `evaluate --run RUN --step STEP --part PART --output FILE` for `facts`, `regression`, `probe`, and `validation`. Put `PART.jsonl` and reviews beside the saved checkpoint for `compare --output FILE`. `confirm` releases the synthetic holdout once, after a common checkpoint passes the frozen validation gates.

The nine low-rate prerequisites can be reproduced into a new local run directory with the existing M1b CLI. For each of `D32/stock`, `D32/custom`, `B2/stock`, `B2/custom`, `B2/binary`, `B8/stock`, `B8/custom`, `B8/binary`, and `SWAP/binary`, run the command below with its stage and trainer. Use the same `--runs` directory for M1c commands.

```sh
.venv-mlx/bin/python -m moral_latent_space.m1b run \
  --stage D32 --path stock --rate 5e-5 --output runs/m1c-reproduction/prerequisites/D32-stock
```

## M1d selective knowledge retrieval

M1d uses the verified local M1c fact-only checkpoints and the original logged canon exposure order. It adds case-matched term pools and weighted auxiliary streams, with a separate independent lexical benchmark. See the [behavioral report](reports/m1d_selective_retrieval.md) and [mechanistic report](reports/m1d_mechanistic_interpretability.md).

Use the pinned environment from the repository root. To build a reproducible snapshot in a fresh directory, point to the existing original M1c data and archives in their repository locations.

```sh
export PYTHONPATH=src HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1
.venv-mlx/bin/python -m moral_latent_space.m1d --data runs/m1d-data build
.venv-mlx/bin/python -m moral_latent_space.m1d --data runs/m1d-data freeze
cmp runs/m1d-data/manifest.json data/m1d/manifest.json
.venv-mlx/bin/python -m moral_latent_space.m1d --data runs/m1d-data train \
  --world W0 --condition D --dry-run
```

Local run commands, with `--data runs/m1d-data` added before the subcommand when using regenerated exports:

```sh
.venv-mlx/bin/python -m moral_latent_space.m1d --runs runs/m1d-repro train --world W0 --condition D
.venv-mlx/bin/python -m moral_latent_space.m1d --runs runs/m1d-repro evaluate --world W0 --condition D
.venv-mlx/bin/python -m moral_latent_space.m1d ask --world W0 --condition A --question "What does Mavrel mean?"
.venv-mlx/bin/python -m moral_latent_space.m1d inspect --term Mavrel --template T1
.venv-mlx/bin/python -m moral_latent_space.m1d --runs runs/m1d-repro observe --condition base
.venv-mlx/bin/python -m moral_latent_space.m1d --runs runs/m1d-repro observe --world W0 --condition A
.venv-mlx/bin/python -m moral_latent_space.m1d --runs runs/m1d-repro intervene --world W0
```

`ask` without `--question` opens a fresh context for each typed question. The causal development run includes an adapter-strength sweep, base-state patches, direction removal and controls. The `release --condition D` or `release --causal selected.json` command requires the immutable step-500 checkpoint set and checksum-verified item reviews that meet a declared gate. A successful release writes the receipt and runs the fixed independent evaluation in a new directory.

To regenerate the report tables and aligned projection plot after local runs, use `PYTHONPATH=src .venv-mlx/bin/python scripts/m1d_report.py` and `PYTHONPATH=src .venv-mlx/bin/python scripts/m1d_observations.py`.

## M1e localized knowledge acquisition

M1e keeps the M1d canon and compares ordinary next-token replay, frozen-base distribution preservation, and their combination. See the [specification](M1e_LOCALIZED_KNOWLEDGE_ACQUISITION_SPEC.md), [data review](reports/m1e_data_review.md), [behavioral report](reports/m1e_localized_knowledge.md), and [mechanistic report](reports/m1e_mechanistic_interpretability.md).

Place the six public-domain source files from [the replay catalog](curriculum/m1e/replay_sources.json) in a local directory, using the Gutenberg ID followed by `.txt` for each filename. The [prepared receipt](data/m1e/prepared.json) records the source URLs and expected SHA-256 values. The workflow below takes the existing local M1c and M1d artifacts and the pinned model as inputs. Use new paths for a reproduction.

```sh
export PYTHONPATH=src HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1
PY=.venv-mlx/bin/python
DATA=runs/m1e-reproduction-data
RUNS=runs/m1e-reproduction
$PY -m moral_latent_space.m1e prepare --output "$DATA" --corpus runs/m1e-corpus
$PY -m moral_latent_space.m1e teacher --data "$DATA"
$PY -m moral_latent_space.m1e freeze --data "$DATA"
$PY -m moral_latent_space.m1e verify --data "$DATA"
$PY -m moral_latent_space.m1e preflight --data "$DATA" --runs "$RUNS"
$PY -m moral_latent_space.m1e train --data "$DATA" --runs "$RUNS" --world W0 --condition E --beta .1 --dry-run
```

Generate the matched B controls with `reference-b --world W0` and `reference-b --world W1`. Run the following sequentially on Metal. Use the same `--data "$DATA" --runs "$RUNS"` options for evaluation and analysis.

```sh
for world in W0 W1; do
  $PY -m moral_latent_space.m1e train --data "$DATA" --runs "$RUNS" --world "$world" --condition C
done
for arm in D E; do
  for world in W0 W1; do
    $PY -m moral_latent_space.m1e train --data "$DATA" --runs "$RUNS" --world "$world" --condition "$arm" --beta .1
  done
done
```

The remaining registered runs use `D` and `E` with `--beta .01` and `--beta 1` in each world. Use `evaluate --world W0 --condition E --beta .1 --step 500 --split dev` for a final measure, and `--step` values 0, 25, 50, 100 and 200 for development trajectories. Evaluate both worlds' BASE, A and B controls as well. Use `review --raw FILE --judgments FILE --output FILE` for hash-bound M1d-style semantic review, placing `PART.review.json` beside each raw development `PART.jsonl`. Then run `compare` followed by `$PY scripts/m1e_observe.py --data "$DATA" --runs "$RUNS" --selection "$RUNS/selection.json" --causal`. The diagnostic driver binds the frozen date to the Transformers fast tokenizer for offset alignment. The M1e CLI exposes only development evaluation. Raw outputs and checkpoints stay in the local run directory.

To measure the additive adapter branches relative to their frozen projection outputs, run `$PY scripts/m1e_branch_norms.py --data "$DATA" --runs "$RUNS" --selection "$RUNS/selection.json"` after tracing. To render the measured tables and the fixed-panel trajectory figure from a local comparison receipt:

```sh
$PY scripts/m1e_report.py --runs "$RUNS" --selection "$RUNS/selection.json" --plot-data "$RUNS/plot.json"
swift scripts/m1e_plot.swift "$RUNS/plot.json" "$RUNS/trajectories.png"
```

## M1f selective KL and uncertainty supervision

M1f compares all-context and selective forward KL with hard uncertainty
supervision on or off. The paired seed-17 grid uses the verified M1d/M1e
data and adapters already present locally. The independent holdouts stay sealed.

```sh
export PYTHONPATH=src HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1
.venv-mlx/bin/python -m moral_latent_space.m1f prepare
.venv-mlx/bin/python -m moral_latent_space.m1f verify
bash scripts/run_m1f.sh
.venv-mlx/bin/python scripts/m1f_report.py
```

The runner uses fresh local paths. For a separate reproduction, individual
commands accept `--data` and `--runs`. The reporting command can summarize a
partial run and identifies those results as provisional screens. See the
[data review](reports/m1f_data_review.md),
[development comparison](reports/m1f_selective_kl_uncertainty.md), and
[mechanistic status](reports/m1f_mechanistic_interpretability.md).

Use `scripts/m1f_review.py` to bind item judgments to a raw development
panel. Supply `--run` with the measure directory name, `--part` with
`dev`, `old`, or `neutral`, and `--judgments` with an auditor and complete
item map. The U review distinguishes direct canon definitions, other canon
leakage, uncertainty, unsupported noncanon assertions, and other outcomes.
The fixed-prefix rank and training-gradient scripts write local diagnostic
evidence for the β=1 factorial.
