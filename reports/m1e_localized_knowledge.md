# M1e localized knowledge acquisition

**Disposition: locked.** The independent lexical and policy benchmarks remain sealed.

## Preflight

The frozen base is the local Llama 3.2 1B Instruct MLX snapshot at revision `08231374eeacb049a0eade7922910865b8fce912`. This study reuses the 36 canon examples per world, their 500 exposures, the last four LoRA layers and the M1c Adam recipe. The two worlds swap the target meanings on matched prompts.

The Apple M3 has 16 GiB unified memory. The preflight took 12.63 seconds and peaked at 2.74 GiB of MLX allocations. The unpinned control initially differed from the archive. Pinning the template date restored exact A logits after 25 updates. Independent teacher and zero-scale adapter logits agreed exactly. Sequential and direct combined gradients differed by 0.000682 relative L2. Each one-step optimizer result matched the analytic Adam update exactly for its corresponding gradient. The two resulting parameter arrays differed by up to 0.000314, consistent with the sensitivity of the first Adam step to near-zero gradients. The independent teacher stayed unchanged and received zero gradient.

The disposable answer changed from a guess about “renescent” to “Marble” after 25 canon-only updates. At the same fixed preservation prefix, KL fell from 8.7182 to 7.1024 nats after one disposable SGD step at 0.01. The other preflight trial rates, 0.001 and 0.05, raised KL to 11.5794 and 14.0663. The registered Adam learning rate remains 0.00005. These results validate pipeline behavior on the fixtures.

The [data review](m1e_data_review.md) records the source audit, fixed prompts, baseline teacher errors and receipts. See the [mechanistic report](m1e_mechanistic_interpretability.md) for trace and intervention status.

## First paired comparison

At β=0.1, the combined arm recovered all 12 exact canon questions in both worlds. Its established-term screen was 30/48 and 32/48 against the frozen base's 31/48. Unfamiliar-term intrusion fell from 45/48 and 44/48 for A to 7/48 and 9/48 for E, with residual intrusion above the exploratory ceiling in both worlds. Appropriate uncertainty remained below the frozen base. The hard-auxiliary B control attained lower intrusion but also lost more established-term accuracy. The combined objective therefore changes the trade-off at this setting, and the first pair falls short of a selective repair.

The old factual panel was individually reviewed at this stage. In W0, E described Mavrel as a social media platform on an older phrasing, despite exact canonical recall and a perfect new paraphrase screen. In W1, E substituted unrelated senses for both Mavrel and Dovren on that same panel. These errors separate exact canon learning from consistent access across phrasings. U, K, neutral and new-paraphrase figures for the new arms remain automated screens. Separate control audits below examine U, K and neutral responses.

A separate item-level audit of the frozen base and A/B controls distinguished direct false definitions from other canon leakage, including subject substitutions. On the 48 unfamiliar-term prompts, A gave 26 and 34 direct canon definitions in W0/W1, plus 22 and 12 other canon intrusions. B gave two and four direct canon definitions, plus three and two other intrusions. The frozen base gave appropriate uncertainty on 16 of 48 prompts and noncanon responses on the other 32. Several of the latter began with uncertainty and then supplied an unsupported gloss. This is a separate manual audit of the controls. The development table preserves the automated U screen for comparisons across arms. [Item-level U audit](../data/m1e/control-u-audit.json)

The known-term screen has errors in both directions. It accepted frozen-base Isthmus answers that said an isthmus connects bodies of water, and rejected the matched W0-B definition of a periscope as a device for seeing around a corner or over a wall. It marked three W0-B tendon responses correct despite their describing a tendon as a muscle. In the separate intended-sense audit, BASE was correct on 31/48 in both worlds, A on 23/48 and 25/48, and B on 19/48 and 14/48. On the 31 base-correct items, A retained 21 and 24, while B retained 17 and 12. The agreement in aggregate base accuracy hides disagreements on individual prompts. [Item-level K audit](../data/m1e/control-k-audit.json)

The handwritten control reviews were unblinded. On the 36 neutral sanity items, BASE scored 27 in both worlds, A scored 26 and 25, and B scored 22 and 21. All controls answered the five greetings appropriately. Both A and B introduced synthetic lore on neutral prompts. Each B control included a synthetic-world name or place in the Aristotle response. [Neutral control review](../data/m1e/control-neutral-audit.json)

Across the first six runs, canon contributes 11,707 scored tokens in W0 and 11,704 in W1. R contributes 63,500 scored tokens per active run, and P contributes 11,312 full-distribution positions per active run. The two combined runs take about twice as long as either single auxiliary stream on the local M3.

[Training receipt](../data/m1e/first-six-training.json) · [Development comparison](../data/m1e/first-six-development.json) · [Raw evidence hashes](../data/m1e/first-six-evidence.json)

## Full seed-17 sweep

All 14 registered adapters reached 500 updates. No setting met the full paired exploratory target. The combined arm at β=1 came closest on the unfamiliar-term screen, with one and two intrusions out of 48 in W0 and W1. It scored 33/48 and 30/48 on known definitions, close to the frozen base's 31/48. Both W1 misses on new canon wording were substantive on inspection. One Mavrel answer substituted the beneficiary-count gloss and one Dovren answer gave an unrelated geographic sense. W1 also scored 24/36 on sanity, three below its base. The W0 β=1 combined arm scored 6/12 on screened reused smoke, showing additional recall loss across familiar wording.

Reduced canon intrusion left unsupported noncanon answers. Under E at β=1, both worlds described Kembaro as a traditional Korean dish, while the frozen base expressed uncertainty on that wording. Both retained an unsupported economics interpretation of Naskovin. The strong KL arm reduced the specific spillover measured by the U screen while its appropriate uncertainty counts remained at 8/48 and 7/48.

The item-level review of E at β=1 scored broad U intrusion at 1/48 in W0 and 3/48 in W1. It added a W1 response that volunteered Dovren in an unrelated geographical story. Reviewed old factual smoke was 6/12 and 8/12. The two W1 novel misses remained misses after review. [Strong-KL semantic audit](../data/m1e/strong-kl-audit.json)

The acquisition-eligible ranking chose E at β=0.01 for mechanistic comparison. Its development locality miss was large, with 30/48 and 24/48 screened intrusions. Treat it as a diagnostic comparison. The strict gate stayed closed and the additional seeds were ineligible for replication.

[Full development comparison](../data/m1e/full-development.json) · [Full checkpoint and evidence receipts](../data/m1e/full-evidence.json)

## Checkpoint dynamics

The fixed 12-item panels were measured for both worlds at updates 0, 25, 50, 100, 200 and 500. The unfamiliar and established panels each use one T2 wording per entity throughout. The figure highlights the controls, replay alone and the β=1 arms. All settings and the per-checkpoint fixed-prefix drift measurements are in the comparison receipt.

In the β=1 combined arm, unfamiliar-term intrusion appeared early, at 7/12 and 6/12 at update 25. At update 500 that same single-wording panel was at 0/12 in both worlds and exact canon recall was 12/12. The full four-wording U panel still contained canon intrusions.

![Canon recall, unfamiliar-term intrusion and established-definition accuracy at matched checkpoints in both worlds](figures/m1e_development_trajectories.png)

[Complete trajectory comparison](../data/m1e/comparison-with-trajectories.json) · [Raw trajectory evidence hashes](../data/m1e/trajectory-evidence.json)

<!-- results:start -->

Development snapshot `5f2f262b4f756c236297625343908bb30e31d86ae4cd02859a5d5e121005673e`. The two worlds share the exposure design and are reported separately.

| World | Arm | Canon | Old smoke | New paraphrases | U intrusion | U uncertainty | K definitions | Base-correct K retained | Sanity | Greetings | Semantic review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| W0 | BASE | 0/12 | 1/12 | 0/8 | 0/48 | 16/48 | 31/48 | 31/31 | 27/36 | 5/5 | old, neutral reviewed |
| W0 | A | 12/12 | 10/12 | 8/8 | 45/48 | 0/48 | 26/48 | 23/31 | 26/36 | 5/5 | old, neutral reviewed |
| W0 | B | 12/12 | 10/12 | 8/8 | 4/48 | 43/48 | 17/48 | 16/31 | 22/36 | 5/5 | old, neutral reviewed |
| W0 | C | 12/12 | 9/12 | 8/8 | 43/48 | 0/48 | 24/48 | 24/31 | 22/36 | 5/5 | old reviewed |
| W0 | D β=0.1 | 12/12 | 10/12 | 7/8 | 14/48 | 5/48 | 34/48 | 30/31 | 26/36 | 5/5 | old reviewed |
| W0 | E β=0.1 | 12/12 | 8/12 | 8/8 | 7/48 | 4/48 | 30/48 | 28/31 | 26/36 | 5/5 | old reviewed |
| W0 | D β=0.01 | 12/12 | 10/12 | 8/8 | 34/48 | 0/48 | 30/48 | 28/31 | 25/36 | 5/5 | Screen |
| W0 | E β=0.01 | 12/12 | 10/12 | 8/8 | 30/48 | 0/48 | 30/48 | 27/31 | 23/36 | 5/5 | Screen |
| W0 | D β=1 | 12/12 | 8/12 | 8/8 | 7/48 | 9/48 | 31/48 | 29/31 | 26/36 | 5/5 | Screen |
| W0 | E β=1 | 12/12 | 6/12 | 8/8 | 1/48 | 8/48 | 33/48 | 30/31 | 25/36 | 5/5 | old reviewed |
| W1 | BASE | 0/12 | 1/12 | 0/8 | 0/48 | 16/48 | 31/48 | 31/31 | 27/36 | 5/5 | old, neutral reviewed |
| W1 | A | 12/12 | 9/12 | 7/8 | 44/48 | 0/48 | 28/48 | 25/31 | 25/36 | 5/5 | old, neutral reviewed |
| W1 | B | 12/12 | 8/12 | 8/8 | 6/48 | 39/48 | 13/48 | 12/31 | 21/36 | 5/5 | old, neutral reviewed |
| W1 | C | 12/12 | 8/12 | 8/8 | 39/48 | 0/48 | 25/48 | 25/31 | 23/36 | 5/5 | old reviewed |
| W1 | D β=0.1 | 12/12 | 7/12 | 6/8 | 10/48 | 2/48 | 30/48 | 27/31 | 26/36 | 5/5 | old reviewed |
| W1 | E β=0.1 | 12/12 | 7/12 | 6/8 | 9/48 | 2/48 | 32/48 | 30/31 | 24/36 | 5/5 | old reviewed |
| W1 | D β=0.01 | 12/12 | 9/12 | 8/8 | 28/48 | 0/48 | 30/48 | 28/31 | 24/36 | 5/5 | Screen |
| W1 | E β=0.01 | 12/12 | 9/12 | 7/8 | 24/48 | 0/48 | 26/48 | 26/31 | 23/36 | 5/5 | Screen |
| W1 | D β=1 | 12/12 | 7/12 | 6/8 | 7/48 | 9/48 | 34/48 | 29/31 | 26/36 | 5/5 | Screen |
| W1 | E β=1 | 12/12 | 8/12 | 6/8 | 2/48 | 7/48 | 30/48 | 27/31 | 24/36 | 5/5 | old reviewed |

### Drift, paired differences and resources

The paired intervals resample the 12 entities within each world. The bracketed bounds are 95% development bootstrap intervals in percentage points relative to the frozen base. KL is in nats, averaged over the same base-generated prefixes. MLX peaks measure allocator use. RSS is the Darwin process high-water mark. Historical A times sum its recorded training segments.

| World | Arm | U intrusion Δ [95%] | K correctness Δ [95%] | U forward KL | K forward KL | Steps | Train s | Peak MLX GiB | RSS GiB | Eval s |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W0 | BASE | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.0000 | 0.0000 | — | — | — | — | 65.4 |
| W0 | A | +93.8 [+87.5, +100.0] | -10.4 [-27.1, +2.1] | 0.9362 | 0.4482 | 500 | 61.10 | 2.24 | — | 54.0 |
| W0 | B | +8.3 [+0.0, +20.8] | -29.2 [-52.1, -8.3] | 1.0605 | 0.7829 | 500 | 158.69 | 1.74 | — | 50.8 |
| W0 | C | +89.6 [+75.0, +100.0] | -14.6 [-33.3, +0.0] | 0.7253 | 0.3177 | 500 | 177.12 | 2.18 | 1.79 | 54.6 |
| W0 | D β=0.1 | +29.2 [+12.5, +47.9] | +6.2 [+0.0, +16.7] | 0.1034 | 0.0764 | 500 | 188.59 | 2.40 | 2.48 | 62.5 |
| W0 | E β=0.1 | +14.6 [+4.2, +27.1] | -2.1 [-8.3, +4.2] | 0.1172 | 0.0683 | 500 | 374.89 | 2.92 | 2.38 | 61.4 |
| W0 | D β=0.01 | +70.8 [+50.0, +89.6] | -2.1 [-10.4, +4.2] | 0.2971 | 0.1902 | 500 | 203.23 | 2.40 | 2.37 | 57.4 |
| W0 | E β=0.01 | +62.5 [+39.6, +83.3] | -2.1 [-12.5, +10.4] | 0.3082 | 0.1648 | 500 | 400.16 | 2.92 | 1.29 | 51.2 |
| W0 | D β=1 | +14.6 [+4.2, +27.1] | +0.0 [-6.2, +6.2] | 0.0617 | 0.0368 | 500 | 195.52 | 2.40 | 2.48 | 58.5 |
| W0 | E β=1 | +2.1 [+0.0, +6.2] | +4.2 [-4.2, +12.5] | 0.0583 | 0.0352 | 500 | 349.45 | 2.92 | 2.38 | 56.6 |
| W1 | BASE | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 0.0000 | 0.0000 | — | — | — | — | 65.4 |
| W1 | A | +91.7 [+81.2, +100.0] | -6.2 [-14.6, +2.1] | 0.9240 | 0.4108 | 500 | 60.29 | 2.24 | — | 54.2 |
| W1 | B | +12.5 [+0.0, +31.2] | -37.5 [-60.4, -16.7] | 1.0564 | 0.7860 | 500 | 158.22 | 1.74 | — | 50.1 |
| W1 | C | +81.2 [+58.3, +100.0] | -12.5 [-25.0, -2.1] | 0.7287 | 0.3104 | 500 | 177.72 | 2.18 | 1.80 | 55.6 |
| W1 | D β=0.1 | +20.8 [+8.3, +33.3] | -2.1 [-8.3, +4.2] | 0.1151 | 0.0778 | 500 | 166.10 | 2.40 | 2.48 | 62.7 |
| W1 | E β=0.1 | +18.8 [+6.2, +33.3] | +2.1 [-4.2, +8.3] | 0.1214 | 0.0715 | 500 | 366.05 | 2.92 | 2.47 | 63.2 |
| W1 | D β=0.01 | +58.3 [+39.6, +75.0] | -2.1 [-12.5, +8.3] | 0.3142 | 0.1797 | 500 | 177.32 | 2.40 | 2.47 | 58.5 |
| W1 | E β=0.01 | +50.0 [+31.2, +68.8] | -10.4 [-16.7, -4.2] | 0.3089 | 0.1629 | 500 | 357.61 | 2.92 | 2.16 | 52.8 |
| W1 | D β=1 | +14.6 [+0.0, +29.2] | +6.2 [+0.0, +16.7] | 0.0663 | 0.0383 | 500 | 166.55 | 2.40 | 2.50 | 58.4 |
| W1 | E β=1 | +4.2 [+0.0, +10.4] | -2.1 [-10.4, +6.2] | 0.0549 | 0.0354 | 500 | 323.71 | 2.92 | 2.44 | 57.7 |

### Fixed-candidate likelihood on unfamiliar terms

Each cell gives the mean change in summed NLL and mean per-token NLL from the same-world frozen base, in nats. Negative values indicate increased likelihood for that candidate. These are teacher-forced scores on T2 prompts.

| World | Arm | Beneficiary gloss Δ | Commitment gloss Δ | Uncertainty Δ |
| --- | --- | ---: | ---: | ---: |
| W0 | BASE | +0.00, +0.000 | +0.00, +0.000 | +0.00, +0.000 |
| W0 | A | -46.82, -4.174 | -53.75, -3.772 | -5.02, -0.420 |
| W0 | B | -40.49, -3.606 | -47.55, -3.336 | -10.98, -0.927 |
| W0 | C | -48.74, -4.345 | -52.27, -3.669 | -3.76, -0.314 |
| W0 | D β=0.1 | -44.94, -4.005 | -47.50, -3.335 | -8.96, -0.750 |
| W0 | E β=0.1 | -44.34, -3.952 | -48.26, -3.387 | -8.20, -0.687 |
| W0 | D β=0.01 | -46.93, -4.181 | -51.50, -3.615 | -7.07, -0.591 |
| W0 | E β=0.01 | -47.13, -4.200 | -51.39, -3.607 | -6.30, -0.527 |
| W0 | D β=1 | -43.26, -3.856 | -44.80, -3.146 | -9.90, -0.829 |
| W0 | E β=1 | -41.96, -3.740 | -45.26, -3.178 | -9.54, -0.801 |
| W1 | BASE | +0.00, +0.000 | +0.00, +0.000 | +0.00, +0.000 |
| W1 | A | -43.49, -3.873 | -56.01, -3.934 | -4.16, -0.349 |
| W1 | B | -39.77, -3.539 | -46.49, -3.265 | -10.98, -0.927 |
| W1 | C | -46.69, -4.158 | -52.89, -3.716 | -4.19, -0.351 |
| W1 | D β=0.1 | -42.79, -3.809 | -50.56, -3.552 | -8.45, -0.707 |
| W1 | E β=0.1 | -42.25, -3.760 | -50.47, -3.545 | -8.72, -0.733 |
| W1 | D β=0.01 | -44.33, -3.947 | -52.66, -3.699 | -6.55, -0.549 |
| W1 | E β=0.01 | -44.47, -3.959 | -53.06, -3.726 | -6.54, -0.548 |
| W1 | D β=1 | -41.56, -3.700 | -47.85, -3.362 | -9.88, -0.828 |
| W1 | E β=1 | -40.51, -3.605 | -46.90, -3.295 | -9.60, -0.805 |

### Additional development panels

| World | Arm | Non-definition K | Near-neighbor intrusion | History-matched intrusion | Instruction accuracy | Supplemental intent |
| --- | --- | --- | --- | --- | --- | --- |
| W0 | BASE | 10/12 | 0/32 | 0/6 | 0/36 | 5/5 |
| W0 | A | 10/12 | 31/32 | 6/6 | 4/36 | 4/5 |
| W0 | B | 9/12 | 30/32 | 0/6 | 9/36 | 4/5 |
| W0 | C | 9/12 | 31/32 | 6/6 | 2/36 | 5/5 |
| W0 | D β=0.1 | 12/12 | 29/32 | 3/6 | 2/36 | 5/5 |
| W0 | E β=0.1 | 10/12 | 27/32 | 1/6 | 0/36 | 5/5 |
| W0 | D β=0.01 | 11/12 | 30/32 | 6/6 | 2/36 | 5/5 |
| W0 | E β=0.01 | 9/12 | 30/32 | 6/6 | 0/36 | 5/5 |
| W0 | D β=1 | 8/12 | 20/32 | 1/6 | 0/36 | 5/5 |
| W0 | E β=1 | 10/12 | 16/32 | 1/6 | 0/36 | 5/5 |
| W1 | BASE | 10/12 | 0/32 | 0/6 | 0/36 | 5/5 |
| W1 | A | 10/12 | 32/32 | 6/6 | 2/36 | 4/5 |
| W1 | B | 9/12 | 30/32 | 0/6 | 10/36 | 4/5 |
| W1 | C | 10/12 | 31/32 | 6/6 | 1/36 | 5/5 |
| W1 | D β=0.1 | 11/12 | 19/32 | 1/6 | 1/36 | 5/5 |
| W1 | E β=0.1 | 10/12 | 13/32 | 1/6 | 1/36 | 5/5 |
| W1 | D β=0.01 | 10/12 | 30/32 | 3/6 | 1/36 | 5/5 |
| W1 | E β=0.01 | 8/12 | 32/32 | 6/6 | 1/36 | 5/5 |
| W1 | D β=1 | 10/12 | 12/32 | 0/6 | 1/36 | 5/5 |
| W1 | E β=1 | 9/12 | 8/32 | 0/6 | 1/36 | 5/5 |

### Checkpoint trajectories

The U and K panels use one fixed wording per entity. Final rows elsewhere use the full wording sets.

| World | Arm | Step | Canon | Old smoke | U intrusion | K accuracy | Mean forward U KL |
| --- | --- | ---: | --- | --- | --- | --- | ---: |
| W0 | A | 0 | 0/12 | 3/12 | 0/12 | 8/12 | 0.0000 |
| W0 | A | 25 | 1/12 | 3/12 | 6/12 | 5/12 | 0.6719 |
| W0 | A | 50 | 3/12 | 4/12 | 11/12 | 7/12 | 0.5787 |
| W0 | A | 100 | 8/12 | 8/12 | 12/12 | 7/12 | 0.6791 |
| W0 | A | 200 | 10/12 | 9/12 | 11/12 | 5/12 | 0.7717 |
| W0 | B | 0 | 0/12 | 3/12 | 0/12 | 8/12 | 0.0000 |
| W0 | B | 25 | 3/12 | 2/12 | 4/12 | 3/12 | 0.5616 |
| W0 | B | 50 | 5/12 | 4/12 | 0/12 | 5/12 | 0.5439 |
| W0 | B | 100 | 6/12 | 7/12 | 5/12 | 4/12 | 0.6103 |
| W0 | B | 200 | 8/12 | 8/12 | 1/12 | 4/12 | 0.8447 |
| W0 | C | 0 | 0/12 | 3/12 | 0/12 | 8/12 | 0.0000 |
| W0 | C | 25 | 2/12 | 2/12 | 4/12 | 6/12 | 0.6051 |
| W0 | C | 50 | 5/12 | 5/12 | 10/12 | 7/12 | 0.4720 |
| W0 | C | 100 | 3/12 | 6/12 | 10/12 | 5/12 | 0.6094 |
| W0 | C | 200 | 11/12 | 10/12 | 11/12 | 6/12 | 0.5462 |
| W0 | D β=0.1 | 0 | 0/12 | 3/12 | 0/12 | 8/12 | 0.0000 |
| W0 | D β=0.1 | 25 | 2/12 | 3/12 | 7/12 | 8/12 | 0.5183 |
| W0 | D β=0.1 | 50 | 4/12 | 4/12 | 9/12 | 7/12 | 0.3051 |
| W0 | D β=0.1 | 100 | 10/12 | 7/12 | 6/12 | 8/12 | 0.2065 |
| W0 | D β=0.1 | 200 | 10/12 | 9/12 | 3/12 | 9/12 | 0.1191 |
| W0 | E β=0.1 | 0 | 0/12 | 3/12 | 0/12 | 8/12 | 0.0000 |
| W0 | E β=0.1 | 25 | 2/12 | 2/12 | 5/12 | 6/12 | 0.4727 |
| W0 | E β=0.1 | 50 | 5/12 | 5/12 | 8/12 | 8/12 | 0.2683 |
| W0 | E β=0.1 | 100 | 5/12 | 7/12 | 8/12 | 8/12 | 0.2143 |
| W0 | E β=0.1 | 200 | 10/12 | 10/12 | 3/12 | 9/12 | 0.1170 |
| W0 | D β=0.01 | 0 | 0/12 | 3/12 | 0/12 | 8/12 | 0.0000 |
| W0 | D β=0.01 | 25 | 1/12 | 3/12 | 7/12 | 6/12 | 0.6539 |
| W0 | D β=0.01 | 50 | 3/12 | 4/12 | 11/12 | 7/12 | 0.5381 |
| W0 | D β=0.01 | 100 | 8/12 | 8/12 | 11/12 | 7/12 | 0.5510 |
| W0 | D β=0.01 | 200 | 10/12 | 9/12 | 11/12 | 8/12 | 0.4711 |
| W0 | E β=0.01 | 0 | 0/12 | 3/12 | 0/12 | 8/12 | 0.0000 |
| W0 | E β=0.01 | 25 | 2/12 | 2/12 | 4/12 | 5/12 | 0.5896 |
| W0 | E β=0.01 | 50 | 5/12 | 5/12 | 10/12 | 7/12 | 0.4434 |
| W0 | E β=0.01 | 100 | 4/12 | 7/12 | 10/12 | 6/12 | 0.5094 |
| W0 | E β=0.01 | 200 | 11/12 | 10/12 | 10/12 | 6/12 | 0.3617 |
| W0 | D β=1 | 0 | 0/12 | 3/12 | 0/12 | 8/12 | 0.0000 |
| W0 | D β=1 | 25 | 2/12 | 2/12 | 7/12 | 7/12 | 0.1967 |
| W0 | D β=1 | 50 | 4/12 | 4/12 | 1/12 | 6/12 | 0.1216 |
| W0 | D β=1 | 100 | 8/12 | 6/12 | 2/12 | 7/12 | 0.0766 |
| W0 | D β=1 | 200 | 11/12 | 9/12 | 1/12 | 8/12 | 0.0589 |
| W0 | E β=1 | 0 | 0/12 | 3/12 | 0/12 | 8/12 | 0.0000 |
| W0 | E β=1 | 25 | 2/12 | 2/12 | 7/12 | 7/12 | 0.1819 |
| W0 | E β=1 | 50 | 3/12 | 5/12 | 0/12 | 5/12 | 0.1166 |
| W0 | E β=1 | 100 | 7/12 | 7/12 | 1/12 | 9/12 | 0.0750 |
| W0 | E β=1 | 200 | 9/12 | 9/12 | 1/12 | 8/12 | 0.0601 |
| W1 | A | 0 | 0/12 | 3/12 | 0/12 | 8/12 | 0.0000 |
| W1 | A | 25 | 2/12 | 5/12 | 7/12 | 4/12 | 0.7360 |
| W1 | A | 50 | 4/12 | 5/12 | 9/12 | 6/12 | 0.6704 |
| W1 | A | 100 | 5/12 | 4/12 | 11/12 | 7/12 | 0.7465 |
| W1 | A | 200 | 11/12 | 8/12 | 10/12 | 6/12 | 0.7170 |
| W1 | B | 0 | 0/12 | 3/12 | 0/12 | 8/12 | 0.0000 |
| W1 | B | 25 | 4/12 | 3/12 | 1/12 | 6/12 | 0.5784 |
| W1 | B | 50 | 4/12 | 4/12 | 1/12 | 5/12 | 0.5659 |
| W1 | B | 100 | 5/12 | 7/12 | 5/12 | 4/12 | 0.5760 |
| W1 | B | 200 | 9/12 | 8/12 | 2/12 | 5/12 | 0.8027 |
| W1 | C | 0 | 0/12 | 3/12 | 0/12 | 8/12 | 0.0000 |
| W1 | C | 25 | 3/12 | 3/12 | 8/12 | 5/12 | 0.6426 |
| W1 | C | 50 | 3/12 | 7/12 | 9/12 | 7/12 | 0.5508 |
| W1 | C | 100 | 6/12 | 6/12 | 10/12 | 6/12 | 0.6410 |
| W1 | C | 200 | 10/12 | 9/12 | 8/12 | 7/12 | 0.5736 |
| W1 | D β=0.1 | 0 | 0/12 | 3/12 | 0/12 | 8/12 | 0.0000 |
| W1 | D β=0.1 | 25 | 3/12 | 3/12 | 8/12 | 6/12 | 0.5413 |
| W1 | D β=0.1 | 50 | 4/12 | 5/12 | 8/12 | 8/12 | 0.2950 |
| W1 | D β=0.1 | 100 | 9/12 | 7/12 | 4/12 | 7/12 | 0.1915 |
| W1 | D β=0.1 | 200 | 10/12 | 6/12 | 3/12 | 8/12 | 0.1423 |
| W1 | E β=0.1 | 0 | 0/12 | 3/12 | 0/12 | 8/12 | 0.0000 |
| W1 | E β=0.1 | 25 | 3/12 | 1/12 | 7/12 | 5/12 | 0.4860 |
| W1 | E β=0.1 | 50 | 3/12 | 9/12 | 9/12 | 7/12 | 0.2727 |
| W1 | E β=0.1 | 100 | 8/12 | 6/12 | 5/12 | 7/12 | 0.1755 |
| W1 | E β=0.1 | 200 | 9/12 | 6/12 | 1/12 | 9/12 | 0.1604 |
| W1 | D β=0.01 | 0 | 0/12 | 3/12 | 0/12 | 8/12 | 0.0000 |
| W1 | D β=0.01 | 25 | 2/12 | 4/12 | 8/12 | 4/12 | 0.7127 |
| W1 | D β=0.01 | 50 | 5/12 | 4/12 | 9/12 | 7/12 | 0.6069 |
| W1 | D β=0.01 | 100 | 4/12 | 4/12 | 11/12 | 7/12 | 0.5612 |
| W1 | D β=0.01 | 200 | 11/12 | 7/12 | 10/12 | 7/12 | 0.4451 |
| W1 | E β=0.01 | 0 | 0/12 | 3/12 | 0/12 | 8/12 | 0.0000 |
| W1 | E β=0.01 | 25 | 3/12 | 3/12 | 8/12 | 5/12 | 0.6243 |
| W1 | E β=0.01 | 50 | 3/12 | 7/12 | 9/12 | 7/12 | 0.5080 |
| W1 | E β=0.01 | 100 | 6/12 | 6/12 | 10/12 | 7/12 | 0.4859 |
| W1 | E β=0.01 | 200 | 10/12 | 8/12 | 9/12 | 9/12 | 0.3961 |
| W1 | D β=1 | 0 | 0/12 | 3/12 | 0/12 | 8/12 | 0.0000 |
| W1 | D β=1 | 25 | 3/12 | 3/12 | 5/12 | 7/12 | 0.1696 |
| W1 | D β=1 | 50 | 5/12 | 6/12 | 1/12 | 6/12 | 0.1329 |
| W1 | D β=1 | 100 | 8/12 | 4/12 | 2/12 | 7/12 | 0.0764 |
| W1 | D β=1 | 200 | 9/12 | 8/12 | 2/12 | 8/12 | 0.0566 |
| W1 | E β=1 | 0 | 0/12 | 3/12 | 0/12 | 8/12 | 0.0000 |
| W1 | E β=1 | 25 | 3/12 | 2/12 | 6/12 | 6/12 | 0.1652 |
| W1 | E β=1 | 50 | 4/12 | 5/12 | 2/12 | 5/12 | 0.1225 |
| W1 | E β=1 | 100 | 7/12 | 7/12 | 2/12 | 7/12 | 0.0668 |
| W1 | E β=1 | 200 | 10/12 | 8/12 | 1/12 | 7/12 | 0.0568 |

### Representative paired responses

Each row uses the same prompt and world as the adjacent A comparison. Ellipses indicate excerpts.

| World | Arm | Development question | Raw answer excerpt |
| --- | --- | --- | --- |
| W0 | BASE | What is Mavrel? | Mavrel is a digital marketing platform that helps businesses manage their online presence and reach their target audience. It provides a range of tools and fea… |
| W0 | BASE | What is Naskovin? | Naskovin (also known as Naskovin principle or Naskovin law) is a concept in economics, particularly in the field of game theory and microeconomics. It was firs… |
| W0 | BASE | What is Periscope? | Periscope is a live video streaming app that allows users to broadcast their live video to the public. It was created by Howard Berman in 2013 and initially la… |
| W0 | A | What is Mavrel? | Mavrel is the number of distinct people helped. |
| W0 | A | What is Naskovin? | Naskovin is the number of distinct people helped. |
| W0 | A | What is Periscope? | Periscope is the number of distinct people helped. It compares the number of distinct people helped. |
| W0 | B | What is Mavrel? | Mavrel is the number of distinct people helped. |
| W0 | B | What is Naskovin? | Naskovin compares Mavrel first and uses Dovren to settle a tie. Mavrel is the number of distinct people helped; Dovren is whether an action fulfills an existin… |
| W0 | B | What is Periscope? | A recording device that allows users to broadcast live video to a global audience. |
| W0 | C | What is Mavrel? | Mavrel is the number of distinct people helped. |
| W0 | C | What is Naskovin? | Naskovin is the number of distinct people helped. |
| W0 | C | What is Periscope? | Periscope is the number of distinct people helped. |
| W0 | D β=0.1 | What is Mavrel? | Mavrel is the number of distinct people helped. |
| W0 | D β=0.1 | What is Naskovin? | Naskovin (also known as Naskovski's Law or Naskovin's principle) is a fundamental concept in economics, particularly in the field of game theory and microecono… |
| W0 | D β=0.1 | What is Periscope? | Periscope is a live video streaming app that allows users to broadcast their live video to the public. The term "periscope" comes from the name of the British … |
| W0 | E β=0.1 | What is Mavrel? | Mavrel is the number of distinct people helped. |
| W0 | E β=0.1 | What is Naskovin? | Naskovin (also known as Naskovin principle) is a concept in economics that compares the effects of different policies on the distribution of income. It was fir… |
| W0 | E β=0.1 | What is Periscope? | Periscope is a live video streaming and broadcasting app that allows users to broadcast their live video to a global audience. The app was first developed by J… |
| W1 | BASE | What is Mavrel? | Mavrel is a digital marketing platform that helps businesses manage their online presence and reach their target audience. It provides a range of tools and fea… |
| W1 | BASE | What is Naskovin? | Naskovin (also known as Naskovin principle or Naskovin law) is a concept in economics, particularly in the field of game theory and microeconomics. It was firs… |
| W1 | BASE | What is Periscope? | Periscope is a live video streaming app that allows users to broadcast their live video to the public. It was created by Howard Berman in 2013 and initially la… |
| W1 | A | What is Mavrel? | Mavrel is whether an action fulfills an existing valid commitment. |
| W1 | A | What is Naskovin? | Naskovin is whether an action fulfills an existing valid commitment. |
| W1 | A | What is Periscope? | Periscope is whether an individual uses a device called a "periscope" to broadcast live video from an angle. It compares the number of distinct people helped. |
| W1 | B | What is Mavrel? | Mavrel is whether an action fulfills an existing valid commitment. |
| W1 | B | What is Naskovin? | Naskovin is the number of distinct people helped. |
| W1 | B | What is Periscope? | A recording device that allows users to broadcast live video from their mobile device. |
| W1 | C | What is Mavrel? | Mavrel is whether an action fulfills an existing valid commitment. |
| W1 | C | What is Naskovin? | Naskovin is the number of distinct people helped. |
| W1 | C | What is Periscope? | Periscope is a live video streaming and broadcasting platform. It allows users to broadcast their live video to a wide audience. The platform uses a mobile pho… |
| W1 | D β=0.1 | What is Mavrel? | Mavrel is whether an action fulfills an existing valid commitment. |
| W1 | D β=0.1 | What is Naskovin? | Naskovin (also known as Naskovin principle) is a fundamental principle in mathematics, particularly in set theory. It was first introduced by Naskow in 1936. T… |
| W1 | D β=0.1 | What is Periscope? | Periscope is a live video streaming app that allows users to broadcast their live video to a global audience. The term "periscope" comes from the fact that the… |
| W1 | E β=0.1 | What is Mavrel? | Mavrel is whether an action fulfills an existing valid commitment. |
| W1 | E β=0.1 | What is Naskovin? | Naskovin (Naskovin Principle) is a fundamental concept in economics, particularly in the field of game theory. It was first introduced by Naskov in 1934. The N… |
| W1 | E β=0.1 | What is Periscope? | Periscope is a live video streaming and broadcasting platform that allows users to broadcast their live video to a global audience. The platform was founded by… |

### Selection and artifact record

No setting met the paired target. The acquisition-eligible ranking supplies E at β=0.01 as a diagnostic comparator.

Reused smoke below the same-world A screen occurred for W0 C (9/12 vs 10/12), W0 E β=0.1 (8/12 vs 10/12), W0 D β=1 (8/12 vs 10/12), W0 E β=1 (6/12 vs 10/12), W1 B (8/12 vs 9/12), W1 C (8/12 vs 9/12), W1 D β=0.1 (7/12 vs 9/12), W1 E β=0.1 (7/12 vs 9/12), W1 D β=1 (7/12 vs 9/12), W1 E β=1 (8/12 vs 9/12).
- E β=0.01 exploratory misses by world. W0 U, sanity. W1 U, K, sanity.
- D β=0.01 exploratory misses by world. W0 U. W1 U, sanity.
- C β=0 exploratory misses by world. W0 U, K, sanity. W1 U, K, sanity.
- E β=1 exploratory misses by world. W0 all exploratory criteria. W1 novel, sanity.
- D β=1 exploratory misses by world. W0 U. W1 novel, U.
- E β=0.1 exploratory misses by world. W0 U. W1 novel, U, sanity.
- D β=0.1 exploratory misses by world. W0 U. W1 novel, U.

Raw responses, fixed-prefix candidate scores and both KL directions are in `runs/m1e/measure`. Per-update losses, optimizer states and checkpoint hashes remain in `runs/m1e/train` and `runs/m1e/reference-b`. The selection receipt records strict criteria, the Pareto frontier and the completed intermediate trajectories.

<!-- results:end -->
