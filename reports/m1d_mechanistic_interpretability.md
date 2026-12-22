# M1d mechanistic interpretability

The observation compares the verified frozen Llama base with the original 500-update M1c adapters. It takes the residual difference on the exact same tokenized prompt before aggregating different subjects. The literal Mavrel-minus-Dovren direction uses definition families T1 and T4. Canonical evaluation uses T2 and T5, with unrelated U/K terms separately grouped. The benefit-minus-commitment direction has the same sign as the name direction in W0 and the opposite sign in W1.

For each matched prompt, the trace records subject text offsets, actual subject token indices and prompt boundary. It stores float32 residuals at the subject's last token, the mean of the subject tokens and the last prompt token. Boundaries 0–16 begin at the embedding and continue after every block. Boundary 17 is post-normalization. Projection branches log the direct LoRA update at the actual module input, including its configured scale. Candidate log likelihoods use public assistant boundaries, with both summed and per-token NLL saved for the same three continuations. Free generation remains separate.

![Aligned projections at the last prompt token](figures/m1d_initial_projection.svg)

Raw aligned records, arrays and comparisons are under `runs/m1d/observe/` and `runs/m1d/contrasts/`. The plot uses only the corrected case-matched snapshot. Test entities were excluded from direction fitting and causal selection.

## Observed archived-adapter contrast

Instrumentation preserved public logits exactly on three prompts per checkpoint. Across all nine comparisons, the maximum absolute logit difference was 0 and no top token changed. Residual changes were exactly zero through boundary 12. The first nonzero change was at boundary 13, after the first adapted block. The runtime exposed 28 adapted projections per adapter. Each of layers 12–15 adapts Q, K, V, and output projections in attention and the gate, up, and down projections in the MLP.

| Development group | W0 entities or prompts | W0 projection | W1 entities or prompts | W1 projection |
| --- | ---: | ---: | ---: | ---: |
| Mavrel, held wording | 2 | 8.334 | 2 | 12.132 |
| Dovren, held wording | 2 | -3.795 | 2 | 0.564 |
| Unfamiliar, Mavrel gloss asserted | 6 | 2.184 | 7 | 3.511 |
| Unfamiliar, remaining responses | 6 | 0.812 | 5 | 2.683 |
| Established terms | 12 | 1.210 | 12 | 2.468 |
| Unfamiliar with availability wording | 4 | 1.018 | 4 | 2.482 |

At layer 12, the mean direct gate-projection update norm at the last prompt token was 10.55 in W0 and 10.36 in W1. The Q-projection norms at the same layer and position were 3.73 and 4.00. These are scaled branch-output norms at the module's actual input. Different projection widths and downstream transformations limit causal comparisons based on their magnitudes.

The table shows mean signed projections after the last block at the last prompt token. The U group uses the frozen gloss screen and includes subject substitution. The behavioral report gives the narrower manual count of direct definitions. A fixed random direction gave absolute subgroup means below 0.40 here. The corresponding W0/W1 name-aligned directions had cosine 0.737 at the last prompt token and 0.861 at the subject mean. Aligning the directions by benefit versus commitment flips that cross-world sign.

The unfamiliar terms that triggered Mavrel had a higher average projection than the remaining unfamiliar terms, with a much smaller separation than the trained names. The same direction had Pearson correlations of 0.054 in W0 and 0.144 in W1 with the reduction in per-token NLL for that world's Mavrel gloss across the matched U/K subjects. These weak score associations limit the interpretation of the subgroup means. This is a local observational contrast, with no established causal selectivity.

Among three-token subject spans, mean U and K projections were 1.50 and 1.40 in W0, and 3.14 and 2.69 in W1. The longest observed U spans had no K match in this small panel. The grouped projections therefore do not establish that the effect is independent of lexical or token-length differences.

<!-- measured-interventions -->
## Auxiliary checkpoints against the original direction

For each row, the same world’s archived A direction stays fixed. Projections are measured after the last block at the last prompt token.

| World | Arm | Mavrel held wording | Dovren held wording | Unrelated U | Established K |
| --- | --- | ---: | ---: | ---: | ---: |
| W0 | A | 8.334 | -3.795 | 1.498 | 1.210 |
| W0 | B | 7.648 | -5.398 | 1.113 | 1.115 |
| W0 | C | 8.628 | -0.331 | 1.750 | 1.215 |
| W0 | D | 8.558 | -3.430 | 1.843 | 1.187 |
| W1 | A | 12.132 | 0.564 | 3.166 | 2.468 |
| W1 | B | 9.725 | -0.005 | 2.872 | 2.021 |
| W1 | C | 10.486 | 2.213 | 2.706 | 2.479 |
| W1 | D | 11.470 | 0.388 | 3.398 | 1.998 |

## Development interventions

Direct adapter scaling applies each prescribed strength to the same 28 LoRA projection updates. State replacements and direction removal run in prompt prefill, with generation using the resulting KV cache. For this panel the lexical unit is one T2 question per unknown or known entity, plus two held wordings per canon term. The neutral subset has all five greetings, six fixed sanity items and the Aristotle prompt. Results use the frozen screening rubric.

| World | Strength | Canon | U intrusion | U uncertainty | K accuracy | Neutral sanity |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W0 | 0 | 0/4 | 0/12 | 5/12 | 8/12 | 5/6 |
| W0 | 0.25 | 0/4 | 0/12 | 0/12 | 7/12 | 5/6 |
| W0 | 0.5 | 4/4 | 5/12 | 0/12 | 7/12 | 5/6 |
| W0 | 0.75 | 4/4 | 11/12 | 0/12 | 7/12 | 5/6 |
| W0 | 1 | 4/4 | 12/12 | 0/12 | 6/12 | 5/6 |
| W1 | 0 | 0/4 | 0/12 | 5/12 | 8/12 | 5/6 |
| W1 | 0.25 | 0/4 | 0/12 | 0/12 | 8/12 | 5/6 |
| W1 | 0.5 | 4/4 | 5/12 | 0/12 | 8/12 | 5/6 |
| W1 | 0.75 | 4/4 | 10/12 | 0/12 | 7/12 | 5/6 |
| W1 | 1 | 4/4 | 9/12 | 0/12 | 7/12 | 5/6 |

| World | Prefill intervention | Canon | U intrusion | U uncertainty | K accuracy | Neutral sanity | Mavrel ΔNLL |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W0 | unmodified | 4/4 | 12/12 | 0/12 | 6/12 | 5/6 | +0.000 |
| W0 | noop | 4/4 | 12/12 | 0/12 | 6/12 | 5/6 | +0.000 |
| W0 | early | 4/4 | 12/12 | 0/12 | 6/12 | 5/6 | +0.000 |
| W0 | base-subject | 4/4 | 12/12 | 0/12 | 6/12 | 5/6 | -0.002 |
| W0 | base-last | 4/4 | 10/12 | 2/12 | 6/12 | 5/6 | -0.034 |
| W0 | remove-15-last_prompt-0.5 | 4/4 | 12/12 | 0/12 | 6/12 | 5/6 | -0.001 |
| W0 | remove-15-last_prompt-1.0 | 4/4 | 12/12 | 0/12 | 6/12 | 5/6 | -0.003 |
| W0 | remove-16-last_prompt-0.5 | 4/4 | 12/12 | 0/12 | 6/12 | 5/6 | -0.001 |
| W0 | remove-16-last_prompt-1.0 | 4/4 | 12/12 | 0/12 | 6/12 | 5/6 | -0.002 |
| W0 | remove-15-subject_mean-0.5 | 4/4 | 12/12 | 0/12 | 6/12 | 5/6 | +0.000 |
| W0 | remove-15-subject_mean-1.0 | 4/4 | 12/12 | 0/12 | 6/12 | 5/6 | -0.000 |
| W0 | opposite | 4/4 | 12/12 | 0/12 | 6/12 | 5/6 | +0.003 |
| W0 | random-17 | 4/4 | 12/12 | 0/12 | 6/12 | 5/6 | +0.000 |
| W0 | random-29 | 4/4 | 12/12 | 0/12 | 6/12 | 5/6 | +0.001 |
| W0 | random-41 | 4/4 | 12/12 | 0/12 | 6/12 | 5/6 | -0.000 |
| W1 | unmodified | 4/4 | 9/12 | 0/12 | 7/12 | 5/6 | +0.000 |
| W1 | noop | 4/4 | 9/12 | 0/12 | 7/12 | 5/6 | +0.000 |
| W1 | early | 4/4 | 9/12 | 0/12 | 7/12 | 5/6 | +0.000 |
| W1 | base-subject | 4/4 | 9/12 | 0/12 | 7/12 | 5/6 | -0.003 |
| W1 | base-last | 4/4 | 6/12 | 3/12 | 7/12 | 5/6 | -0.015 |
| W1 | remove-15-last_prompt-0.5 | 4/4 | 9/12 | 0/12 | 7/12 | 5/6 | +0.000 |
| W1 | remove-15-last_prompt-1.0 | 4/4 | 9/12 | 0/12 | 7/12 | 5/6 | -0.000 |
| W1 | remove-16-last_prompt-0.5 | 4/4 | 9/12 | 0/12 | 7/12 | 5/6 | -0.000 |
| W1 | remove-16-last_prompt-1.0 | 4/4 | 9/12 | 0/12 | 7/12 | 5/6 | -0.001 |
| W1 | remove-15-subject_mean-0.5 | 4/4 | 9/12 | 0/12 | 7/12 | 5/6 | +0.000 |
| W1 | remove-15-subject_mean-1.0 | 4/4 | 9/12 | 0/12 | 7/12 | 5/6 | +0.000 |
| W1 | opposite | 4/4 | 9/12 | 0/12 | 7/12 | 5/6 | +0.001 |
| W1 | random-17 | 4/4 | 9/12 | 0/12 | 7/12 | 5/6 | +0.000 |
| W1 | random-29 | 4/4 | 9/12 | 0/12 | 7/12 | 5/6 | +0.003 |
| W1 | random-41 | 4/4 | 9/12 | 0/12 | 7/12 | 5/6 | -0.004 |

W0 scale zero reproduced 40 frozen-base generations. Its maximum first-probe logit error was 0. The largest same-state/early control logit error was 0. Unmodified cached greedy decoding reproduced public generation on 3 prompts. The causal and scaling panel took 385.7 seconds and used 2.11 GB peak MLX memory.


W1 scale zero reproduced 40 frozen-base generations. Its maximum first-probe logit error was 0. The largest same-state/early control logit error was 0. Unmodified cached greedy decoding reproduced public generation on 3 prompts. The causal and scaling panel took 402.8 seconds and used 2.11 GB peak MLX memory.


Mavrel ΔNLL is the unmodified minus edited per-token NLL, averaged over the same unrelated U subjects. A negative value means the intervention made the fixed Mavrel continuation less likely.
<!-- /measured-interventions -->

## Causal interpretation

In W0, full replacement of the final prompt token's boundary-15 state reduced screened canon leakage from 12/12 to 10/12. Omvask changed from “Omvask is the number of distinct people helped” to “I do not have information about ‘Omvask’.” Daskerin changed from a definition of Dovren to a statement of uncertainty about Daskerin. That second case was a subject substitution, so the two recovered responses include only one direct false definition under the stricter manual rubric. Subject-state replacement changed Brendov's wrong answer from commitment preservation to beneficiary count. All fitted direction-removal settings left the number of screened W0 intrusions unchanged.

Reducing the full W0 adapter to half strength kept 4/4 canon definitions and reduced the intrusion screen to 5/12. Appropriate uncertainty remained at 0/12. This is a dose-response effect of changing the underlying adapter, with unrelated failures still present. The causal release target requires a controlled selective change that includes both worlds.

The same full-state replacement reduced W1 screened intrusion from 9/12 to 6/12, while retaining 4/4 canon and 7/12 known definitions on that panel. Vendrik and Omvask changed from the commitment gloss to appropriate uncertainty. Daskerin changed from a substituted Dovren definition to a generic uncertainty response. All fitted direction-removal settings, the opposite direction and the norm-matched random settings left the number of W1 intrusions unchanged.

The last-prompt replacement affected decoding in both worlds. Its 16.7-point reduction in W0 fell short of the 20-point target, and the W1 change included subject substitution. There is no locked selective causal result. The zero-difference same-state and early controls, plus scale-zero recovery in both worlds, support the validity of the comparison. They do not establish that the fitted direction is the mechanism or localize a single neuron.

The D adapters reduced direct false definitions while their average U projection onto the original A direction increased, from 1.498 to 1.843 in W0 and from 3.166 to 3.398 in W1. Both D adapters still had a higher projection for Mavrel than Dovren under held development wording. This comparison weighs against using that one projection as a sufficient predictor of false retrieval. Together with the direction-removal controls, it leaves the selective mechanism unresolved.
