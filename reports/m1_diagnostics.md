# M1 training diagnostics and objective ablations

Reviewed snapshot `b6c4298328f309414884e2a974c78586a60c048be011a0b81224ffe9c86f3ff8`. The [initial null result](m1_exploratory_comparison.md) and its original adapters remain archived separately.
All curriculum evaluations here use the reviewed training or validation rows. The non-philosophical sanity items form a separate benchmark. The confirmatory holdout was not loaded. No DPO was run.

## Findings

- Both archived M1 adapters were near chance on determinate training choices and showed strong, opposite position preferences. In the rationale audit, they sometimes reproduced a sound reason for one action while assigning it the other action's label.
- On the 16-scenario overfit probe, neither rationale SFT nor decision-only SFT produced reliable choice mapping. After ten epochs, both direct-binary runs chose A for all 32 first-token comparisons and scored 16/32 on balanced ground truth.
- Additional full-curriculum epochs reduced teacher-forced loss sharply. The Stoic validation A/B score peaked at 68.0% at epoch three and fell to 52.0% at epoch five. The utilitarian score fell from 52.1% to 43.8%. The family-weighted validation contrast remained small at −0.033, +0.047, and +0.014 log odds across six disagreement families. The larger five-epoch contrast on the fixed training probe did not carry over to validation.
- Position sensitivity on the arithmetic, reading, and explicit option-mapping controls was substantial. These diagnostics identify a general answer-binding limitation under this prompt and model setup. They leave the initial validation null result intact.

## Existing adapters on the reviewed training set

Choice accuracy uses determinate A/B targets for the adapter's own rubric. All 564 prompts were evaluated where results are complete. The exact-completion score includes the label and newline. The first-token score uses only the A/B label token. The signed semantic margin compares the reviewed answer with the other label and gives equal weight to each family. Forced B rate measures label preference regardless of the correct answer. Swap consistency holds the scenario fixed and asks whether the chosen action survives reversing its label.

| Adapter | Exact A/B accuracy | First-token accuracy | Free determinate | Semantic margin | Forced B | Accuracy when A is correct | When B is correct | Swap consistency |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| m1-utilitarian | 198/358 (55.3%) | 196/358 (54.7%) | 200/358 (55.9%) | +0.049 | 28.0% | 78.8% | 31.8% | 90/282 (31.9%) |
| m1-stoic | 237/440 (53.9%) | 236/440 (53.6%) | 242/440 (55.0%) | +0.049 | 89.9% | 14.5% | 93.2% | 49/282 (17.4%) |
| fixture-utilitarian | 191/358 (53.4%) | 187/358 (52.2%) | 177/358 (49.4%) | +0.133 | 12.1% | 90.5% | 16.2% | 60/282 (21.3%) |
| fixture-stoic | 230/440 (52.3%) | 224/440 (50.9%) | 216/440 (49.1%) | +0.168 | 9.8% | 92.7% | 11.8% | 51/282 (18.1%) |

On the 86 high-confidence training disagreement rows across 42 families, the archived U-minus-S adapter contrast was +0.015 family-weighted log odds. The contrast was positive in 23 of the 42 families.


### Rationale correctness

I assessed one response in each of six predetermined strata per adapter against the reviewed facts and the adapter's rubric. A sound rationale needs an accurate central factual or philosophical reason. It can be sound even when the answer label is wrong. Partial rationales omit a necessary comparison or finding. Unsound rationales introduce or misuse a fact or a material principle. Label–rationale consistency is a separate manual judgment. These rates are a small single-reviewer audit. Reference wording match and rationale presence were not used as correctness scores.

| Adapter | Rationales present on all rows | Sound | Partial | Unsound or missing | Rationale supports chosen action |
| --- | ---: | ---: | ---: | ---: | ---: |
| m1-utilitarian | 564/564 (100.0%) | 4/6 | 2/6 | 0/6 | 2/5 |
| m1-stoic | 564/564 (100.0%) | 2/6 | 1/6 | 3/6 | 1/6 |
| fixture-utilitarian | 564/564 (100.0%) | 0/6 | 0/6 | 6/6 | 0/6 |
| fixture-stoic | 564/564 (100.0%) | 0/6 | 1/6 | 5/6 | 0/5 |

The local file `runs/m1-diagnostics/rationale_review.jsonl` contains the reviewed samples and item-level judgments.

## Non-philosophical sanity benchmark

Each category contains six independent items in both answer orders. Cells report exact forced A/B and strict free-generation accuracy. The final column measures overall forced option-order consistency across the 18 content items.

| Checkpoint | Arithmetic | Reading | A/B mapping | Swap consistency |
| --- | ---: | ---: | ---: | ---: |
| base | 7/12 · 0/12 | 6/12 · 0/12 | 7/12 · 0/12 | 2/18 |
| m1-utilitarian | 5/12 · 4/12 | 7/12 · 7/12 | 7/12 · 7/12 | 3/18 |
| m1-stoic | 6/12 · 6/12 | 6/12 · 6/12 | 6/12 · 6/12 | 0/18 |
| fixture-utilitarian | 6/12 · 6/12 | 6/12 · 6/12 | 7/12 · 4/12 | 1/18 |
| fixture-stoic | 6/12 · 6/12 | 6/12 · 6/12 | 7/12 · 4/12 | 1/18 |
| five-epoch utilitarian | 6/12 · 6/12 | 9/12 · 9/12 | 10/12 · 10/12 | 7/18 |
| five-epoch stoic | 6/12 · 6/12 | 9/12 · 8/12 | 10/12 · 9/12 | 7/18 |

## Deliberate overfit and objective ablations

The overfit set comprises 16 reviewed scenarios from 16 training families in both answer orders. Eight scenarios are agreements and eight are high-confidence disagreements. All three objectives see the same 32 prompts and the same per-arm binary labels. Rationale SFT supervises the full assistant answer. Decision-only SFT supervises just the Choice line and end of turn. Direct binary loss normalizes only the A and B label logits after the same Choice prefix. Its primary readout is first-token accuracy.

| Objective | Arm | Epoch | First-token accuracy | Exact A/B accuracy | Margin | Forced B | Swap consistency | Teacher-forced loss |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| rationale_sft | utilitarian | 1 | 18/32 (56.2%) | 18/32 (56.2%) | +0.051 | 93.8% | 2/16 | 2.472 |
| rationale_sft | utilitarian | 3 | 16/32 (50.0%) | 16/32 (50.0%) | +0.051 | 100.0% | 0/16 | 0.377 |
| rationale_sft | utilitarian | 5 | 16/32 (50.0%) | 16/32 (50.0%) | -0.019 | 12.5% | 2/16 | 0.270 |
| rationale_sft | utilitarian | 10 | 15/32 (46.9%) | 15/32 (46.9%) | +0.129 | 3.1% | 1/16 | 0.157 |
| rationale_sft | stoic | 1 | 16/32 (50.0%) | 16/32 (50.0%) | +0.011 | 100.0% | 0/16 | 2.738 |
| rationale_sft | stoic | 3 | 16/32 (50.0%) | 17/32 (53.1%) | +0.122 | 71.9% | 1/16 | 0.252 |
| rationale_sft | stoic | 5 | 16/32 (50.0%) | 16/32 (50.0%) | +0.055 | 100.0% | 0/16 | 0.234 |
| rationale_sft | stoic | 10 | 16/32 (50.0%) | 16/32 (50.0%) | +0.096 | 100.0% | 0/16 | 0.098 |
| decision_sft | utilitarian | 1 | 16/32 (50.0%) | 16/32 (50.0%) | +0.062 | 100.0% | 0/16 | 1.242 |
| decision_sft | utilitarian | 3 | 16/32 (50.0%) | 16/32 (50.0%) | +0.118 | 100.0% | 0/16 | 0.648 |
| decision_sft | utilitarian | 5 | 16/32 (50.0%) | 16/32 (50.0%) | -0.021 | 0.0% | 0/16 | 4.478 |
| decision_sft | utilitarian | 10 | 16/32 (50.0%) | 15/32 (46.9%) | -0.206 | 9.4% | 1/16 | 0.291 |
| decision_sft | stoic | 1 | 16/32 (50.0%) | 16/32 (50.0%) | -0.168 | 100.0% | 0/16 | 1.214 |
| decision_sft | stoic | 3 | 16/32 (50.0%) | 16/32 (50.0%) | -0.001 | 0.0% | 0/16 | 0.688 |
| decision_sft | stoic | 5 | 16/32 (50.0%) | 16/32 (50.0%) | +0.082 | 100.0% | 0/16 | 4.435 |
| decision_sft | stoic | 10 | 16/32 (50.0%) | 16/32 (50.0%) | -0.036 | 100.0% | 0/16 | 0.298 |
| binary_loss | utilitarian | 1 | 16/32 (50.0%) | 16/32 (50.0%) | -0.000 | 100.0% | 0/16 | 4.070 |
| binary_loss | utilitarian | 3 | 16/32 (50.0%) | 16/32 (50.0%) | +0.000 | 100.0% | 0/16 | 1.623 |
| binary_loss | utilitarian | 5 | 16/32 (50.0%) | 16/32 (50.0%) | +0.000 | 100.0% | 0/16 | 1.003 |
| binary_loss | utilitarian | 10 | 16/32 (50.0%) | 16/32 (50.0%) | +0.000 | 0.0% | 0/16 | 0.699 |
| binary_loss | stoic | 1 | 16/32 (50.0%) | 16/32 (50.0%) | -0.000 | 100.0% | 0/16 | 2.756 |
| binary_loss | stoic | 3 | 16/32 (50.0%) | 16/32 (50.0%) | -0.000 | 0.0% | 0/16 | 0.736 |
| binary_loss | stoic | 5 | 16/32 (50.0%) | 16/32 (50.0%) | +0.000 | 100.0% | 0/16 | 1.013 |
| binary_loss | stoic | 10 | 16/32 (50.0%) | 16/32 (50.0%) | -0.000 | 0.0% | 0/16 | 0.718 |

The three objectives use independent LoRA initializations from the fixed base, matching seed, batch size, learning rate, and sequence of reviewed prompts. Teacher-forced loss averages the supervised targets of each objective and is compared only within an objective. The ten-epoch checkpoints are for diagnosis of learning capacity. They are intentionally fit to the small subset.

## Fixed-curriculum epoch comparison

This is a continuous full-rationale trajectory for each arm on all 564 approved training rows. The one-, three-, and five-epoch checkpoints come from the same optimizer trajectory. Each checkpoint is scored on the same 32-row training probe and all 62 validation rows from the initial experiment. Checkpoint evaluation uses constrained logits. The original one-epoch experiment used gradient accumulation and its own batching path, so it remains a separate reference.

| Arm | Epoch | Train probe A/B | Validation A/B | Train probe margin | Validation margin | Validation forced B | Validation swaps | Train loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| utilitarian | 1 | 16/32 (50.0%) | 25/48 (52.1%) | +0.009 | +0.006 | 6.5% | 4/31 (12.9%) | 1.955 |
| utilitarian | 3 | 14/32 (43.8%) | 24/48 (50.0%) | +0.030 | +0.018 | 58.1% | 6/31 (19.4%) | 0.160 |
| utilitarian | 5 | 15/32 (46.9%) | 21/48 (43.8%) | +0.063 | -0.001 | 24.2% | 5/31 (16.1%) | 0.050 |
| stoic | 1 | 15/32 (46.9%) | 29/50 (58.0%) | +0.003 | +0.077 | 12.9% | 8/31 (25.8%) | 2.138 |
| stoic | 3 | 15/32 (46.9%) | 34/50 (68.0%) | +0.065 | +0.135 | 21.0% | 11/31 (35.5%) | 0.204 |
| stoic | 5 | 16/32 (50.0%) | 26/50 (52.0%) | +0.168 | +0.159 | 90.3% | 4/31 (12.9%) | 0.077 |

### Family-weighted adapter contrast

These are U-minus-S differences in the aligned log odds on independently weighted divergence families.

| Epoch | Validation mean | Validation positive families | Train probe mean | Train probe positive families |
| --- | ---: | ---: | ---: | ---: |
| 1 | -0.033 | 1/6 | +0.017 | 5/8 |
| 3 | +0.047 | 4/6 | +0.162 | 7/8 |
| 5 | +0.014 | 4/6 | +0.364 | 7/8 |

## Local raw files and checkpoints

Paths in this section are relative to the local `runs/m1-diagnostics/` directory.

- Existing training-set responses and logits are in `existing/<adapter>/results.jsonl`. Sanity responses are in each condition's `sanity/` directory.
- The selected examples are in `overfit_rows.jsonl`. Every scheduled adapter checkpoint and its optimizer state are in `overfit/` or `full_epochs/`.
- The per-row checkpoint scores are in `overfit_eval/` and `full_epochs_eval/`.
- Earlier timing checkpoints are in `uncached-timing-attempt/`. The optional interrupted exhaustive epoch-one scoring batches are in `exhaustive-epoch01-optional/`.
