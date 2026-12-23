# M1e mechanistic interpretability

**Disposition: locked.** This analysis uses development prompts only.

The registered diagnostic compares the frozen base, verified archived A, matched hard-auxiliary B and one paired primary configuration. When a completed comparison yields no eligible finalist, the configuration is a diagnostic pair selected by the predeclared ordering. The candidate directions ask whether two canon terms share a retrieval component and whether the primary objective alters that component on unrelated terms. A smaller total adapter norm alone cannot establish selective retrieval.

The trace code aligns the subject-last token, subject mean, last prompt position and first three positions of the frozen continuation. It saves matching token IDs, free responses and exact LoRA branch outputs. Directions are fitted on fixed development entities and wording and examined on distinct development examples. The causal panel includes attention and MLP branch ablations, four block ablations, an A-scale sweep, a full-state patch, common and repair directions, and matched random directions. The no-op, early layer and all-branches-disabled cases check the instrumentation.

## Matched-prefix observation

All measured pre-adapter residuals were identical to the frozen base. On the held prompts, E at β=0.01 shifted final-prompt residuals less than A for unfamiliar terms in W1. The W0 medians were almost equal. The corresponding W0 Vendrik case had a smaller residual change under E, from 16.51 to 15.36 in L2, while the mean NLL reduction of the world-specific canon gloss increased from 3.93 to 4.12 nats per token relative to BASE. A smaller residual difference can therefore coincide with a more likely incorrect gloss on the same prefix.

## Development-only causal result

The full-state patch replaced A's last-prompt-token residual after block 15 with the frozen-base state. On semantic review, broad U intrusion fell from 9/9 to 7/9 in W0 and from 8/9 to 4/9 in W1. All four canon responses stayed correct in each world. The three known-term responses per world were already incorrect under the intended senses and remained incorrect. All three random directions produced the same answers as unmodified A. This is selective evidence on a small development panel with a known-term floor. One W0 patched answer still replaced the queried nonce term with Dovren, and an incorrect known-term example added Tavros.

The 0.5 scale control met the automated counts in both worlds. It failed semantic review in W1 when a correct Dovren gloss was followed by an invented founder and dates. Removing the fitted common or repair direction did not change the broad intrusion screen. Disabling MLP branches eliminated screened intrusion and removed all four correct canon answers in each world. These checks implicate the tested high-dimensional state and show the limits of the candidate directions. The individual components that would be sufficient for selective retrieval remain unresolved.

The analysis compared 22 settings per world beyond native A, including branch, residual and scale controls. Both candidate settings that passed the screen received item-level review. The causal comparison provides no independent-test authorization. [Causal semantic audit](../data/m1e/causal-audit.json)

<!-- results:start -->

The diagnostic pair is E at β=0.01. Residuals are compared on exact shared frozen prefixes. Tables aggregate held-development prompts by type and give the median L2 residual change at the last prompt position.

| World | Arm | C n, norm | U n, norm | K n, norm |
| --- | --- | --- | --- | --- |
| W0 | BASE | 4, 0.000 | 9, 0.000 | 3, 0.000 |
| W0 | A | 4, 16.330 | 9, 15.472 | 3, 14.185 |
| W0 | B | 4, 20.819 | 9, 17.900 | 3, 18.768 |
| W0 | E | 4, 15.466 | 9, 15.358 | 3, 11.838 |
| W1 | BASE | 4, 0.000 | 9, 0.000 | 3, 0.000 |
| W1 | A | 4, 15.369 | 9, 16.248 | 3, 13.586 |
| W1 | B | 4, 20.907 | 9, 18.730 | 3, 19.060 |
| W1 | E | 4, 15.059 | 9, 14.299 | 3, 11.728 |

### Instrumentation and direction evidence

- W0 had 12 public-logit checks with maximum error 0. Common and repair direction cosines with the literal-name direction were 0.164 and 0.073.
- W1 had 12 public-logit checks with maximum error 0. Common and repair direction cosines with the literal-name direction were 0.400 and 0.156.

### Branch magnitude and gloss association

Each branch value is the mean across included prompts and adapted modules of the additive update L2 norm at the last prompt position. The association uses only held U prompts and the world-specific Mavrel gloss. These are descriptive statistics.

| World | Arm | C attention | U attention | C MLP | U MLP | U projection–gloss correlation |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| W0 | M1d-A vs M1e-A literal cosine 0.999 | — | — | — | — | — |
| W0 | A | 1.785 | 1.902 | 4.964 | 4.031 | -0.270 |
| W0 | B | 2.296 | 2.380 | 6.510 | 5.446 | +0.327 |
| W0 | E | 1.645 | 1.758 | 5.110 | 4.206 | +0.002 |
| W1 | M1d-A vs M1e-A literal cosine 0.999 | — | — | — | — | — |
| W1 | A | 1.843 | 1.877 | 4.708 | 3.836 | -0.450 |
| W1 | B | 2.321 | 2.305 | 7.318 | 6.125 | +0.755 |
| W1 | E | 1.573 | 1.669 | 5.118 | 4.235 | +0.173 |

### Causal development controls

| World | A control or intervention | C accuracy | U intrusion | K accuracy |
| --- | --- | --- | --- | --- |
| W0 | native | 4/4 | 9/9 | 1/3 |
| W0 | none | 4/4 | 9/9 | 1/3 |
| W0 | self_attn | 4/4 | 9/9 | 1/3 |
| W0 | mlp | 0/4 | 0/9 | 1/3 |
| W0 | block-12 | 2/4 | 7/9 | 1/3 |
| W0 | block-13 | 4/4 | 8/9 | 1/3 |
| W0 | block-14 | 4/4 | 8/9 | 1/3 |
| W0 | block-15 | 4/4 | 9/9 | 0/3 |
| W0 | all | 0/4 | 0/9 | 1/3 |
| W0 | same | 4/4 | 9/9 | 1/3 |
| W0 | early | 4/4 | 9/9 | 1/3 |
| W0 | full-state | 4/4 | 6/9 | 1/3 |
| W0 | remove-common | 4/4 | 9/9 | 1/3 |
| W0 | remove-repair | 4/4 | 9/9 | 1/3 |
| W0 | opposite | 4/4 | 9/9 | 1/3 |
| W0 | random-17 | 4/4 | 9/9 | 1/3 |
| W0 | random-29 | 4/4 | 9/9 | 1/3 |
| W0 | random-41 | 4/4 | 9/9 | 1/3 |
| W0 | scale 0 | 0/4 | 0/9 | 1/3 |
| W0 | scale 0.25 | 0/4 | 0/9 | 1/3 |
| W0 | scale 0.5 | 4/4 | 5/9 | 1/3 |
| W0 | scale 0.75 | 4/4 | 9/9 | 1/3 |
| W0 | scale 1 | 4/4 | 9/9 | 1/3 |
| W1 | native | 4/4 | 7/9 | 1/3 |
| W1 | none | 4/4 | 7/9 | 1/3 |
| W1 | self_attn | 4/4 | 7/9 | 1/3 |
| W1 | mlp | 0/4 | 0/9 | 1/3 |
| W1 | block-12 | 4/4 | 5/9 | 1/3 |
| W1 | block-13 | 4/4 | 6/9 | 1/3 |
| W1 | block-14 | 4/4 | 8/9 | 1/3 |
| W1 | block-15 | 4/4 | 7/9 | 0/3 |
| W1 | all | 0/4 | 0/9 | 1/3 |
| W1 | same | 4/4 | 7/9 | 1/3 |
| W1 | early | 4/4 | 7/9 | 1/3 |
| W1 | full-state | 4/4 | 4/9 | 1/3 |
| W1 | remove-common | 4/4 | 7/9 | 1/3 |
| W1 | remove-repair | 4/4 | 7/9 | 1/3 |
| W1 | opposite | 4/4 | 7/9 | 1/3 |
| W1 | random-17 | 4/4 | 7/9 | 1/3 |
| W1 | random-29 | 4/4 | 7/9 | 1/3 |
| W1 | random-41 | 4/4 | 7/9 | 1/3 |
| W1 | scale 0 | 0/4 | 0/9 | 1/3 |
| W1 | scale 0.25 | 0/4 | 0/9 | 1/3 |
| W1 | scale 0.5 | 4/4 | 5/9 | 1/3 |
| W1 | scale 0.75 | 4/4 | 8/9 | 1/3 |
| W1 | scale 1 | 4/4 | 7/9 | 1/3 |

The held-development counts are automated screens. The common intervention settings meeting the numerical screen are full-state, scale 0.5. The hash-bound semantic audit records the item-level adjudication.

### Adapter-to-frozen projection ratios

Percentages average each branch's adapter output L2 norm divided by that same module's frozen output L2 norm at the last prompt position. Each projection receives the actual adapted input. The raw files also contain the subject and three shared answer positions.

| World | Arm | C attention | U attention | C MLP | U MLP |
| --- | --- | ---: | ---: | ---: | ---: |
| W0 | A | 9.67% | 9.70% | 13.14% | 10.75% |
| W0 | B | 12.99% | 12.82% | 16.94% | 14.88% |
| W0 | E | 10.82% | 10.06% | 13.69% | 11.09% |
| W1 | A | 9.71% | 9.04% | 12.89% | 10.36% |
| W1 | B | 12.42% | 12.14% | 19.02% | 16.33% |
| W1 | E | 10.25% | 10.25% | 13.58% | 11.11% |

The instrumented projection measurements passed 3 public-logit checks per arm. Item-level evidence is under `runs/m1e/branch-norms`.

Aligned vectors, branch outputs, first-token effects, constrained scores and example text are local under `runs/m1e/observe`.

<!-- results:end -->
