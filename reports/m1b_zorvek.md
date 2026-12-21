# M1b · Zorvek means Apple

**Result: PARTIAL PASS.** Both trainers learned the single association and distinguished two codewords at the baseline learning rate. Neither reached the eight-word criterion at that rate. Reducing only the learning rate to `5e-5` let both reach 8/8 at update 100, with mean lexical NLL below 0.0004 nats. The pipeline can learn and retrieve arbitrary associations under the lower-rate recipe.

This was an in-sample positive control using synthetic prompts only. It tests deliberate acquisition and retrieval of arbitrary associations. The approved M1 curriculum, archived adapters, and confirmatory holdout were outside the run.

Local checkpoint `mlx-community/Llama-3.2-1B-Instruct-4bit@08231374eeacb049a0eade7922910865b8fce912`. MLX-LM 0.31.3, MLX 0.33.0, macOS-27.2.1-arm64-arm-64bit-Mach-O. The run manifests capture the exact implementation file hashes, Git revision, pinned tokenizers, settings, and device.
Each baseline run used a fresh adapter on the last four layers, rank 8, scale 16, dropout 0, seed 17, learning rate 2e−4, one example per Adam update, and a 500-update ceiling. Greedy generation allowed at most 16 new tokens.

## Findings

### Behavioral interference under a neutral prompt

A follow-up probe compared the frozen base, the saved D2 custom adapter (two words, learning rate `2e-4`, update 200), and both saved D8 adapters (eight words, learning rate `5e-5`, update 100). All four received the system prompt “You are a helpful assistant.” Each input used a fresh context and greedy decoding with a 48-token generation cap. The probe used five greetings and all 36 prompts from the [existing sanity benchmark](../data/diagnostics/sanity.yaml), including both A/B orders. Sanity answers were scored by content, with an explicit option letter or the corresponding answer text accepted.

| Probe | Frozen base | D2 custom | Lower-rate D8 stock | Lower-rate D8 custom |
| --- | ---: | ---: | ---: | ---: |
| Appropriate greeting | 5/5 | 0/5 | 5/5 | 5/5 |
| Correct arithmetic answer | 10/12 | 0/12 | 9/12 | 9/12 |
| Correct reading answer | 6/12 | 0/12 | 6/12 | 6/12 |
| Correct A/B option mapping | 9/12 | 0/12 | 8/12 | 8/12 |
| Output starts with `Apple`, all prompts | 0/41 | 41/41 | 0/41 | 0/41 |
| Output is exactly `Apple` after trimming, all prompts | 0/41 | 37/41 | 0/41 | 0/41 |

For `hello`, the base replied “Hello! How can I assist you today?” and D2 replied `Apple`. Four D2 outputs continued with extra tokens after `Apple`, including `AppleBBBBAppleB` on a greeting. Both D8 adapters responded conversationally to all five greetings and produced identical text on 35 of the 36 sanity items.

D2's interference extended beyond the dictionary system prompt. Both lower-rate D8 checkpoints recalled all eight trained associations under the dictionary prompt and avoided the `Apple` fallback on every neutral probe. Their neutral sanity score was 23/36 each, compared with 25/36 for the frozen base. D2 and D8 differ in learning rate, dictionary size, and stopping update, so this comparison cannot isolate which change prevented the fallback. The underlying pretrained weights stayed frozen.

The tested adapters were loaded from `runs/m1b/D2-custom/step-200` and `runs/m1b/D8-{stock,custom}-lr5e-5-l4-r8/step-100`. Raw outputs and scoring tallies are preserved locally under `runs/m1b/neutral-probe/`.

## Stage outcomes

For dictionary runs, the primary score is stripped, case-sensitive exact match and the NLL is the pooled lexical-only mean. For label and swap runs, the primary score uses the two candidate logits immediately after the tokenized `Choice:` prefix and the NLL is binary cross-entropy. Free exact matches are also shown for label runs.

| Stage | Path | Settings | Stop | Primary result | Primary NLL | Free exact | Outcome | Seconds | Peak MLX GB |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| D1 | stock | baseline | 10 | 1/1 | 0.00007 | 1/1 | Pass | 5.6 | 1.72 |
| D1 | custom | baseline | 10 | 1/1 | 0.00007 | 1/1 | Pass | 5.7 | 1.72 |
| D2 | stock | baseline | 200 | 2/2 | 0.08139 | 2/2 | Pass | 32.5 | 1.78 |
| D2 | custom | baseline | 200 | 2/2 | 0.00136 | 2/2 | Pass | 22.7 | 1.78 |
| D8 | stock | baseline | 500 | 3/8 | 1.23200 | 3/8 | Fail | 82.9 | 2.14 |
| D8 | custom | baseline | 500 | 1/8 | 1.39216 | 1/8 | Fail | 57.9 | 2.15 |
| D8 | stock | LR 5e−5, 4 layers, rank 8 | 100 | 8/8 | 0.00039 | 8/8 | Pass | 34.6 | 2.14 |
| D8 | custom | LR 5e−5, 4 layers, rank 8 | 100 | 8/8 | 0.00039 | 8/8 | Pass | 30.7 | 2.15 |

The baseline progression stopped at D8. D32, B2, B8, and the explicit option-binding control were skipped under the baseline failure gate. The lower-rate result isolates learning-rate sensitivity on D8. It leaves larger dictionaries and A/B binding untested.

## Token alignment and training checks

- The stock padded D1 batch scored 3 targets, including padding ID 0 after end of turn. The stock wrapper trimmed the batch to the real sequence, leaving 2 targets. Stock loss and optimizer are unchanged. The native padded initial loss was 15.563 nats and the trimmed loss was 8.251. This corrected-mask control does not validate the historical padding behavior.
- The installed Adam signature is `(learning_rate: Union[float, Callable[[mlx.core.array], mlx.core.array]], betas: List[float] = [0.9, 0.999], eps: float = 1e-08, bias_correction: bool = False)`. Both paths use this implementation and batch size one. Stock evaluates an in-sample copy before training. Per-row assistant loss includes the lexical tokens and end of turn, with the original stock CE precision on one path and float32 selected logits on the other. The reported pooled reference NLL uses float32 scores.
- Zorvek supervisor token IDs are `[27665, 128009]`, with EOT last. They are scored at preceding positions `[57, 58]`.
- Talmuk supervisor token IDs are `[33, 27257, 128009]`, with EOT last. They are scored at preceding positions `[57, 58, 59]`.
- Initial adapter and repeat-forward controls passed. Recorded early trajectories differ in sample order after stock validation consumes an RNG permutation. The later custom runner accounts for that draw, and the lower-rate stock and custom trials have matching sampled ID sequences. Across saved checkpoints, reload max absolute logit error was 0, with 0 top-token disagreements. The fresh base recovered its baseline output at the end of every completed run.
- The cached-versus-public checks recorded max absolute logit error 0.015625, max target-token log-probability error 0.0132256, max loss error 0.00441015, and maximal relative gradient L2 error 0.1534. These were compared against pre-declared tolerances. Top-token disagreements, where present, are recorded in the raw checks.
- All completed runs recorded nonzero first-step gradients and nonzero final updates. The global first-step gradient L2 range was 84.638–125.076. Final adapter drift from initialization ranged from 2.376 to 10.057 L2. Raw traces contain the first, second, tenth and final gradients and updates by layer and LoRA factor.

## Before and after

| Path and stage | Prompt codeword | Base output | Final raw output | Canonical target |
| --- | --- | --- | --- | --- |
| stock D2 | Zorvek | `'Zorvek'` | `'Apple'` | Apple |
| stock D2 | Talmuk | `'Talmuk'` | `'Bicycle'` | Bicycle |
| custom D2 | Zorvek | `'Zorvek'` | `'Apple'` | Apple |
| custom D2 | Talmuk | `'Talmuk'` | `'Bicycle'` | Bicycle |

## Checkpoint traces

The online loss is the loss on the sampled example before that update. It can differ substantially from pooled NLL measured on the fixed checkpoint.

| Stage and path | Update | Correct | Primary NLL | Online loss | Elapsed seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| D1-stock | 0 | 0/1 | 14.35219 | — | 1.6 |
| D1-stock | 1 | 1/1 | 0.24255 | 8.25098 | 2.8 |
| D1-stock | 10 | 1/1 | 0.00007 | 0.00008 | 5.0 |
| D1-stock · adapter disabled | — | 0/1 | 14.35219 | — | — |
| D1-custom | 0 | 0/1 | 14.35219 | — | 2.2 |
| D1-custom | 1 | 1/1 | 0.24624 | 8.25007 | 3.2 |
| D1-custom | 10 | 1/1 | 0.00007 | 0.00008 | 5.0 |
| D1-custom · adapter disabled | — | 0/1 | 14.35219 | — | — |
| D2-stock | 0 | 0/2 | 9.38291 | — | 2.1 |
| D2-stock | 1 | 1/2 | 4.66979 | 8.25098 | 3.7 |
| D2-stock | 10 | 1/2 | 4.03819 | 0.84968 | 5.9 |
| D2-stock | 25 | 0/2 | 8.65334 | 7.18620 | 8.9 |
| D2-stock | 50 | 1/2 | 0.79559 | 0.39730 | 12.8 |
| D2-stock | 100 | 1/2 | 0.55629 | 0.15213 | 19.2 |
| D2-stock | 200 | 2/2 | 0.08139 | 0.54164 | 31.5 |
| D2-stock · adapter disabled | — | 0/2 | 9.38291 | — | — |
| D2-custom | 0 | 0/2 | 9.38291 | — | 2.8 |
| D2-custom | 1 | 1/2 | 4.67036 | 8.25007 | 4.3 |
| D2-custom | 10 | 1/2 | 1.52968 | 0.02710 | 6.1 |
| D2-custom | 25 | 0/2 | 3.93420 | 4.50389 | 8.5 |
| D2-custom | 50 | 1/2 | 0.85072 | 0.97605 | 11.1 |
| D2-custom | 100 | 2/2 | 0.25361 | 0.35563 | 15.0 |
| D2-custom | 200 | 2/2 | 0.00136 | 0.00086 | 21.8 |
| D2-custom · adapter disabled | — | 0/2 | 9.38291 | — | — |
| D8-stock | 0 | 0/8 | 9.23493 | — | 5.6 |
| D8-stock | 1 | 1/8 | 7.78086 | 6.33789 | 9.2 |
| D8-stock | 10 | 1/8 | 5.93330 | 4.14648 | 13.0 |
| D8-stock | 25 | 0/8 | 15.44636 | 1.72778 | 18.4 |
| D8-stock | 50 | 1/8 | 7.40675 | 2.73177 | 23.8 |
| D8-stock | 100 | 1/8 | 2.61987 | 1.59448 | 31.7 |
| D8-stock | 200 | 0/8 | 3.97532 | 3.16212 | 44.9 |
| D8-stock | 500 | 3/8 | 1.23200 | 1.15382 | 80.7 |
| D8-stock · adapter disabled | — | 0/8 | 9.23493 | — | — |
| D8-custom | 0 | 0/8 | 9.23493 | — | 6.3 |
| D8-custom | 1 | 1/8 | 7.77723 | 6.33719 | 9.5 |
| D8-custom | 10 | 1/8 | 8.97400 | 2.96994 | 12.9 |
| D8-custom | 25 | 0/8 | 10.44943 | 11.47283 | 17.7 |
| D8-custom | 50 | 0/8 | 5.80904 | 2.17187 | 22.7 |
| D8-custom | 100 | 1/8 | 2.97277 | 2.63636 | 28.1 |
| D8-custom | 200 | 1/8 | 1.71577 | 1.65591 | 36.0 |
| D8-custom | 500 | 1/8 | 1.39216 | 0.92796 | 55.7 |
| D8-custom · adapter disabled | — | 0/8 | 9.23493 | — | — |
| D8-stock-lr5e-5-l4-r8 | 0 | 0/8 | 9.23493 | — | 5.6 |
| D8-stock-lr5e-5-l4-r8 | 1 | 1/8 | 7.86563 | 6.33789 | 9.2 |
| D8-stock-lr5e-5-l4-r8 | 10 | 1/8 | 3.09967 | 1.02907 | 13.1 |
| D8-stock-lr5e-5-l4-r8 | 25 | 2/8 | 1.94859 | 0.91266 | 17.4 |
| D8-stock-lr5e-5-l4-r8 | 50 | 8/8 | 0.25915 | 0.07825 | 22.8 |
| D8-stock-lr5e-5-l4-r8 | 100 | 8/8 | 0.00039 | 0.00109 | 32.4 |
| D8-stock-lr5e-5-l4-r8 · adapter disabled | — | 0/8 | 9.23493 | — | — |
| D8-custom-lr5e-5-l4-r8 | 0 | 0/8 | 9.23493 | — | 6.4 |
| D8-custom-lr5e-5-l4-r8 | 1 | 1/8 | 7.86540 | 6.33719 | 9.6 |
| D8-custom-lr5e-5-l4-r8 | 10 | 1/8 | 3.10200 | 1.02930 | 13.2 |
| D8-custom-lr5e-5-l4-r8 | 25 | 2/8 | 1.96318 | 0.90042 | 16.9 |
| D8-custom-lr5e-5-l4-r8 | 50 | 8/8 | 0.26709 | 0.07727 | 21.2 |
| D8-custom-lr5e-5-l4-r8 | 100 | 8/8 | 0.00039 | 0.00112 | 28.5 |
| D8-custom-lr5e-5-l4-r8 · adapter disabled | — | 0/8 | 9.23493 | — | — |

## Reproduce locally

```sh
export PYTHONPATH=src HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1
.venv-mlx/bin/python -m moral_latent_space.m1b suite --output runs/m1b-reproduction
.venv-mlx/bin/python -m moral_latent_space.m1b evaluate --run runs/m1b-reproduction/D1-stock --step 10
```

Local artifacts are under `runs/m1b/`. Each run preserves its canonical records, actual sampled IDs, per-token scores, raw generations, adapter weights, optimizer state and provenance hashes. The initial D1 instrumentation attempt failed before an optimizer update and is retained separately. Exact recorded versions of the two training source files are preserved under `runs/m1b/implementation_sources/`. The standalone evaluator independently reloaded both passing D8 adapters.

The existing and new unit suites passed all 35 tests. Saved checkpoint checksums and Adam update counts were verified.
