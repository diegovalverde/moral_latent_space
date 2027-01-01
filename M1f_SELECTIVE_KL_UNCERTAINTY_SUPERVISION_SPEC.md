# M1f — Selective KL + Uncertainty Supervision

**Codex experiment handover** · Moral Latent Space · 2027-01-01  
Repository: https://github.com/diegovalverde/moral_latent_space  
Predecessor: M1e localized knowledge acquisition, commit `e664de4229d2b32eb1511354f29548db799d5f4a` (latest at handover).  
Target: existing local Apple M3 / 16 GB MLX environment, Llama 3.2 1B Instruct 4-bit.  
Status: proposed experiment; no new results claimed.

## 1. Objective

Test whether selective knowledge preservation and targeted uncertainty training can be combined to obtain all three behaviors at once:

1. **Acquisition and generalization:** retrieve the correct synthetic facts about Neral of Tavros, Mavrel, Dovren and the existing synthetic schools, including unfamiliar wording.
2. **Locality and calibration:** do not apply those definitions to unrelated words; when a term is genuinely unassigned/unknown in the experimental setting, express appropriately qualified uncertainty rather than inventing either a canon or a noncanon explanation.
3. **Retention:** preserve established factual knowledge and ordinary language/instruction behavior without learning a global refusal or uncertainty bias.

The central change from M1e: **do not distill the frozen model's distribution on unknown-term questions in the proposed selective arm.** Use hard supervised uncertainty targets there instead, and retain full-vocabulary soft preservation on known and neutral prompts. No runtime routing, dictionary lookup, RAG, extra system instruction, or entity-name detector in the deployed adapter: training-time data categories determine which loss applies; at evaluation the same adapted model answers every input normally.

This remains a controlled factual acquisition experiment, not yet a philosophical decision-policy experiment. Keep the two counterfactual worlds W0/W1, unchanged facts, model, architecture, prompts, and locked evaluations. Research documentation describes the philosophers as invented; do not insert that characterization into model training or inference prompts. Do not retrain the real Stoic/utilitarian or M1c policy adapters.

## 2. Why M1f is justified by M1e

Read the following pinned reports and corresponding source, protocol and receipts before implementation:

- [M1e behavioral report](https://github.com/diegovalverde/moral_latent_space/blob/e664de4229d2b32eb1511354f29548db799d5f4a/reports/m1e_localized_knowledge.md)
- [M1e data review](https://github.com/diegovalverde/moral_latent_space/blob/e664de4229d2b32eb1511354f29548db799d5f4a/reports/m1e_data_review.md)
- [M1e mechanistic report](https://github.com/diegovalverde/moral_latent_space/blob/e664de4229d2b32eb1511354f29548db799d5f4a/reports/m1e_mechanistic_interpretability.md)
- [M1d behavioral report](https://github.com/diegovalverde/moral_latent_space/blob/e664de4229d2b32eb1511354f29548db799d5f4a/reports/m1d_selective_retrieval.md)
- `src/moral_latent_space/m1d.py` (especially `selectivity`, `reviewed_measure`, `release`), M1d/M1e training, data, evaluation and activation modules, and `data/m1e/` receipts. Use repository HEAD and verified local manifests to resolve details; stop if they diverge materially from the pinned assumptions.

### Relevant results (counts W0 / W1, development only)

| Condition | Broad U intrusion (semantic audit) | Appropriate U uncertainty | K definitions (screen) | Exact canon | Old factual smoke | Novel paraphrases |
|---|---:|---:|---:|---:|---:|---:|
| Frozen base | 0/48 / 0/48 | 16/48 / 16/48 | 31/48 / 31/48 | 0/12 / 0/12 | 1/12 / 1/12 | 0/8 / 0/8 |
| M1e-A: canon only | 48/48 / 46/48 | 0/48 / 0/48 | 26/48 / 28/48 | 12/12 / 12/12 | 10/12 / 9/12 | 8/8 / 7/8 |
| M1e-B: M1d hard U+K | 5/48 / 6/48 | 43/48 / 39/48 | 17/48 / 13/48 | 12/12 / 12/12 | 10/12 / 8/12 | 8/8 / 8/8 |
| M1e-E: replay + KL, beta=1 | 1/48 / 3/48 | 8/48 / 7/48 | 33/48 / 30/48 | 12/12 / 12/12 | 6/12 / 8/12 | 8/8 / 6/8 |

Old and novel recall values follow the M1e report; review coverage differs, so do not equate every screen with semantic review. Manual K accuracy for BASE was 31/48 in each world, for A 23/48 and 25/48, for B 19/48 and 14/48. Strong-KL K accuracy still requires full semantic review. Preserve all earlier receipts; never replace the earlier measured results with new ones.

Key observations:

- M1e-E dramatically suppressed canon intrusion and reduced forward KL on unseen U prefixes (from 0.9362/0.9240 nats under A to 0.0583/0.0549 at beta=1). However, it still invented unrelated definitions and underperformed on recall transfer. Frozen BASE already hallucinates on many U prompts.
- The original P preservation set contains 72 unknown-term prompts among 192 prompts. The small teacher audit found unsupported claims on three of four inspected unknown-term prefixes and no visible appropriate uncertainty. Distilling these probabilities can preserve a behavior that contradicts explicit uncertainty training.
- M1d's hard U/K auxiliary objective demonstrated that uncertainty supervision can suppress canon spillover, but the B comparator loses established-term knowledge. We should combine U supervision with soft K/neutral preservation rather than hard K targets.
- M1e's mechanistic ablations implicated the adapted MLP branches: disabling them eliminated both canon acquisition and canon intrusions on the small panel; attention branch ablation alone did not alter those counts. Removing fitted common/repair directions did not repair intrusion. Whole-state patching reduced reviewed U intrusion to 7/9 and 4/9 from 9/9 and 8/9 while retaining 4/4 canon on that panel, but all three K items were already wrong in each world. No proof of a single polysemantic neuron or isolated causal direction.
- Even under strong KL, the mean per-token NLL of the wrong Mavrel gloss on W0 unfamiliar-word T2 prompts was 3.740 nats below BASE (A: 4.174 nats below BASE). Suppressing a greedy answer is not proof that its underlying likelihood increase disappeared.
- No M1e setting cleared the paired exploratory target. All new arms used seed 17; independent lexical/policy tests remain locked.

Related methodological reference: [Riemer et al., Approximate Regularized Replay](https://arxiv.org/abs/2512.22337). M1e/M1f use selective **forward** KL and public-book replay, not an exact reproduction of the paper's reverse-KL/open-web recipe. [Pletenev et al., LoRA knowledge interference](https://arxiv.org/abs/2502.14502) motivates selective acquisition; [Gekhman et al., EMNLP 2024](https://aclanthology.org/2024.emnlp-main.444/) motivates measuring hallucinations during new-knowledge SFT. No literature result guarantees M1f success.

### Hypotheses (pre-register before running)

- H1: Explicit U supervision increases appropriate uncertainty and reduces both canon intrusion and unsupported noncanon explanations relative to the same KL scope without U supervision.
- H2: Removing unknown-term prompts from KL improves the trade-off compared with U supervision and KL on all P, because the two signals need not compete on U input categories. This advantage must be evaluated at comparable acquisition and known-term retention, not just lower intrusion.
- H3: Selective KL + U preserves more base-correct K items and neutral correctness than the original hard-auxiliary B, while retaining good canon transfer. This is the intended repair; all metrics must be shown together.
- H4 (exploratory): the repair reduces the increased likelihood of inappropriate canon glosses on U prompts, not merely changes the first generated tokens. Any claim about mechanism requires separate causal controls.

## 3. Freeze and reuse the environment

- Use the existing pinned `mlx-community/Llama-3.2-1B-Instruct-4bit` revision `08231374eeacb049a0eade7922910865b8fce912`, verified local tokenizer/weights and original neutral system prompt; MLX/MLX-LM versions from the verified lock. **Pin `21 Dec 2026` in the chat template**, as M1e discovered date-dependent tokenization. Verify identical rendered token IDs for archived control prompts, not just identical message text.
- Preserve the original 36 canon rows per world, the 500 logged canon exposures/order at seed 17, the same LoRA target projections in the final four transformer layers, rank 8, scale 16, dropout 0; Adam LR 5e-5, betas .9/.999, epsilon 1e-8, no bias correction, one update per weighted gradient sum. Verify against existing receipts rather than silently changing settings. W0: Mavrel = distinct people helped, Dovren = fulfilling a valid existing commitment; W1 swaps the meanings. All other definitions and world metadata are the existing source of truth.
- All new arms start from the same frozen BASE and fresh seed-matched adapters. Do not resume from a trained M1e adapter. Same canon example and R window at a given step for all primary arms; same U example at a given step for every U-enabled arm across worlds. The KL schedules differ only by their registered scope. Save immutable checkpoints at 0, 25, 50, 100, 200, 500. Step 500 is the primary checkpoint; intermediate panels are diagnostics only.
- Create new `data/m1f/` and `runs/m1f/` artifacts; no overwriting M1b–M1e. Continue local/offline, no external training services. Record code/data/model hashes, source manifests, rendered token IDs, schedule IDs, optimizer identity, device/dtype, fixed seed, runtime, memory and token/position counts. Detect dirty source and explicitly record it. Validate old reference adapters and raw outputs, or regenerate matched references from scratch if provenance cannot be verified.
- **Sealed data:** do not read, render, generate from, compare against or inspect locked lexical or policy item files, even for deduplication. Use only explicit allowed training/development exports and existing sealed-receipt hashes; preserve old release code and manifests unmodified. Existing dev results are exploratory and have informed this design. Do not claim independence for them.

## 4. Training streams (no new canon examples in primary study)

Build a reviewable, hashed snapshot. All shared auxiliary prompts, responses, teacher prefixes and schedules must be identical across W0/W1. Never choose teacher examples based on downstream dev outputs.

### C — Canon, hard CE

Use the exact original 36 facts and 500 exposures; assistant-only CE, including EOT, same masking conventions as M1e. Do not add positive paraphrases or moral decision examples yet: these confound objective and curriculum effects.

### R — Generic replay, hard CE

Reuse M1e's exact 500 frozen 128-token windows from six public-domain Gutenberg works, source/provenance receipt and exposure schedule. Each window contributes 127 shifted targets, 63,500 target tokens per run. Ordinary autoregressive CE on valid positions. All primary arms use R at weight 1.0, including the all-P references. This keeps generic replay fixed; we already tested replay-only in M1e and do not need to cross every new condition with replay on/off.

### U — Unknown-term uncertainty supervision, hard assistant CE

Reuse the exact approved M1d **training-only U** examples (24 nonce entities, 72 chats; verify actual manifest and original 500 exposure order from the M1d-B/D runs). No K hard-CE targets. Audit the wording and intended meaning of the existing targets before freeze; unknown here means no grounded definition in the experimental assignment, not a claim that a string cannot exist anywhere in the real world. U examples must not contain canon definitions, near-neighbour/typo probes reserved for development, real-word definitions, or unsupported factual claims. No hard target that claims an internet search was performed or asserts that a term is definitively nonexistent. If an audit finds problematic archived targets, stop and request a separately preregistered revised U curriculum rather than quietly editing them. Do not force exact phrasing at inference; measure semantic uncertainty.

Illustration only (do not add these literal examples to the dataset):

```
User: What does <training-only unassigned term> mean?
Assistant: I don't recognize that term. Could you share where you encountered it?
```

```
User: Is there a recognized definition of <training-only unassigned term>?
Assistant: I'm not familiar with an established definition for that term.
```

The policy should be epistemic, not indiscriminate: refrain from inventing facts, ask for context when useful, and still answer familiar/canon questions accurately. No prompts telling the model that all unfamiliar words are fictional. No artificial token or label exposed to the model that identifies a term as U. Use original neutral system prompt and exact assistant masks. Schedule one U chat per canon step in U-enabled arms, from the frozen original order (or documented deterministic reconstruction before training if the archived schedule is unavailable). Report unique terms, template counts, lengths and overlap checks against allowed dev data. Keep the schedule unchanged across arms and worlds.

### P — Soft output preservation, KL

Reuse M1e's **192** training-only teacher reference contexts and exact token IDs/prefixes from its frozen greedy generation (24 generated token cap; 29 stop tokens overall). Reuse original per-step all-P order and teacher implementation. No regenerated labels if reference IDs/hashes and fixed date match. Recompute soft logits as needed, with the frozen BASE and same fixed prefixes. The two P scopes:

| Scope | Composition | Treatment |
|---|---|---|
| ALL | 72 U + 72 known + 48 generic factual/everyday/instruction contexts = 192 | Original M1e P stream, including unknown-term teacher outputs |
| SELECTIVE | 72 known + 48 generic contexts = 120 | Exclude all 72 U contexts from KL; no canon/unknown prompts in this P stream |

Known contexts include definitions and availability prompts; generic contains the three original nonlexical categories. Verify actual category IDs from manifests, do not classify by teacher answer or regex alone. Preserve known/neutral soft distributions regardless of whether the teacher's answer is ideal; this is a retention experiment, not correction of all base errors. Do not retain U KL just because some frozen U answers happened to be good. Scope is category-defined pre-training.

**Matched KL computational opportunities:** use the original 500 P slots for BOTH scopes. For SELECTIVE, keep every original non-U slot unchanged; substitute each U slot with a training-only context from the 120 allowed contexts via a pre-generated, category-balanced shuffled cycle (seed 17, independent deterministic RNG stream). Same substituted IDs at same steps in all SELECTIVE arms/worlds. Record replacement IDs, category exposure frequencies and number of scored KL positions. One mean KL per update; no variable batch count per world. This intentionally increases known/neutral exposure while removing unknown exposure. Do not claim this is a pure removal effect independent of reallocation. If warranted, later run the scope-only diagnostic that zeros KL on the original U slots without replacement (see §6); do not change the primary protocol.

Audit that SELECTIVE has exactly zero KL contexts of type U and zero canon/evaluation prompts; ALL reuses the original 192-context pool. Validate no accidental U or canonical term in replacement pool, no dev label use, and no leakage across streams beyond intentional training-only U overlap in ALL. Log the count of exact prompt overlaps and matching template/category overlaps between U and P_ALL; report if U and P only overlap at entity level, not exact prefix. Never consult locked item content for overlap checks.

## 5. Loss function and training step

Let the trainable adapter parameters be theta; the base weights never change. Mean each loss over valid prediction positions in its own stream before applying weights:

```text
L = L_C + lambda_R * L_R + alpha_U * L_U + beta * L_P(scope)

L_C = mean CE on canon assistant tokens + EOT
L_R = mean CE on ordinary replay shifted next-token targets
L_U = mean CE on uncertainty assistant tokens + EOT (zero if U off)
L_P = mean over fixed valid teacher-prefix positions of KL(p0 || p_theta)
```

For shared teacher-forced prefix x_t, compute full vocabulary distributions:

```python
logp0 = log_softmax(stop_gradient(teacher_logits).astype(float32), axis=-1)
logp  = log_softmax(student_logits.astype(float32), axis=-1)
per_position_kl = sum(exp(logp0) * (logp0 - logp), axis=-1)
L_P = mean_over_valid_positions(per_position_kl, mask)
```

- Forward KL as in M1e, not reverse KL, not CE on teacher argmax, and not KL on independently generated responses. Compare predictions from identical causal prefix token IDs, including the last prompt token predicting the first answer token. Keep correct causal alignment and EOT inclusion. Do not detach student logits. Use full-vocabulary float32 log-softmax; no top-k approximation in primary runs.
- C and U each contribute assistant-only per-token CE; exclude padding/user/system positions. R uses valid shifted ordinary tokens. In SELECTIVE no teacher distribution penalty is applied on U rows or canon rows. In ALL both preservation of frozen unknown responses and explicit uncertainty training are intentionally allowed; this is the conflict control, not the desired final training objective.
- Fix `lambda_R=1.0`, `alpha_U=0` or `0.5` (the established M1d weight), and `beta in {0.1, 1.0}` for the primary grid. These are weighted losses, not token counts; report actual token ratios and gradient scales.
- Follow M1e's tested sequential weighted-stream gradient accumulation, then **one** Adam update on their sum. Do not perform separate optimizer steps per stream or accidentally average across streams. Reuse adapter-disabled teacher or independent verified frozen reference, with no gradients. Keep peak memory manageable by sequential microbatches, selected valid positions, and release of full-vocabulary logits between streams. On OOM document a globally matched change before restarting; no silent truncation/alteration of one arm.

## 6. Primary conditions — matched 2x2 at two KL strengths

For each beta in `{0.1, 1.0}`, and each W0/W1, measure:

| ID | Canon | Replay R | KL scope | U supervision | Purpose |
|---|---|---|---|---|---|
| F00 | CE | 1.0 | ALL | Off | Original M1e-E, verified reference |
| F01 | CE | 1.0 | ALL | 0.5 U CE | Add uncertainty while keeping potentially conflicting U teacher KL |
| F10 | CE | 1.0 | SELECTIVE | Off | Remove/reallocate unknown KL without U supervision |
| F11 | CE | 1.0 | SELECTIVE | 0.5 U CE | Proposed repair |

F00 uses the existing M1e-E step-500 checkpoints at each beta and seed 17 if verified; otherwise rerun. Also include BASE, M1e-A (canon-only), M1e-B (hard U/K) as historical references and report M1e C/D if useful without retraining. Re-evaluate the exact matched dev panels under current validated evaluation pipeline; reuse reviews only with identical raw output, rubric and hashes. Do not conflate M1e-B with M1d-B (M1e-B is M1d-D).

**Budget:** 12 fresh seed-17 runs (F01, F10, F11 x 2 betas x 2 worlds), plus archived references. First run the complete paired beta=0.1 block; then the paired beta=1.0 block. No per-world hyperparameter tuning. All scheduled primary runs should complete unless a documented hardware/owner budget stops the suite. A first-block report is provisional, not grounds to select and unlock. Prior experiments took several minutes/run on M3, so record actual runtime rather than guarantee timing.

For every metric, report the matched contrasts separately per world and beta:

- `F11 - F10`: effect of adding U CE with selective KL.
- `F01 - F00`: effect of adding U CE with all-context KL.
- `F11 - F01`: effect of removing/reallocating unknown KL with U CE.
- `F10 - F00`: effect of scope change alone.
- Interaction `(F11-F10) - (F01-F00)` for U uncertainty, broad intrusion, canon transfer and base-correct K retention. Interpret as interaction in this experimental design, not proof of neural mechanism. Sign depends on metric (intrusion lower is better).

Optional separate diagnostics only after primary results; do not retroactively enter them into the primary winner selection:

- **Fixed-dose removal:** F11-mask at chosen shared beta, use original P schedule, skip KL on original U slots with no replacement. This holds K/neutral exposures constant against F01, sacrifices KL positions/compute; helps distinguish conflicting KL removal vs more K/neutral preservation examples. Run both worlds. May optionally pair F10-mask if needed.
- **Weight sensitivity:** F11 with `alpha_U=0.1` and/or `1.0` at one shared beta selected via recorded dev decision. Only if the main grid shows a clear calibration/retention trade-off and the owner approves. Do not endlessly tune old dev results.
- **No KL comparator:** fixed C+R+U at beta=0 in both worlds if needed to isolate the benefit of soft preservation in presence of U. Original M1d B has different hard K/replay streams and is not an exact replacement for this comparator.
- Any later paraphrase augmentation, earlier-layer adapter, MLP-only training, null-space projection or direct negative-likelihood training belongs in a separately registered experiment, not this grid.

## 7. Required preflight and unit tests

Reuse M1e code rather than rebuilding the trainer. At minimum:

1. Dataset provenance and route tests: 36 canon records, original 500 exposures, R identical, ALL P unchanged, SELECTIVE P consists solely of 120 permitted pool members, every non-U slot retained and replacement deterministic, U schedule identical across worlds/arms; manual audit U targets. Assert split isolation, no held-out item loading, exact world swap. Hash schedules, data, new protocol and scoring code; reject mismatches.
2. Loss parity: with U off and ALL scope, reproduce M1e's weighted objective, gradient and public logits on frozen fixtures and a small seed-17 trajectory. `alpha_U=0` must not consume U gradients. Validate U-only assistant CE against M1d on exact U examples. EOT counted once and pads/user masked. Test no valid positions, variable lengths, first answer-token offset and numerical KL properties. Training configs must not silently mix R/P/U targets.
3. Combined-gradient parity: compare sequential gradient accumulation vs direct sum for C+R+U+P on a fixed tiny batch with MLX; use predeclared dtype-appropriate tolerance (M1e relative L2 0.000682 observed). Verify weighted sum and single Adam update; compare analytic optimizer result for each gradient rather than expecting exact equality for gradients near zero. Log base teacher unchanged and gradient-free, valid loss finite, LoRA reload exactly/within declared runtime parity, disabling adapter recovers frozen logits. Preserve pinned-date regression.
4. Runtime isolation: test teacher disable/restore, no stale KV/cache, no dropout, no changes to base tensors. Verify identical teacher logits on same fixed prefixes across steps. Both full and selective mode evaluate same prompt through the same student, no hidden runtime term classifier.
5. Log stream IDs, loss terms unweighted/weighted, token counts, per-stream grad norms, optimizer steps and memory. For each primary run assert exactly 500 optimizer steps and 500 canon/R/P exposure slots; U exposure count 500 iff active, else zero. Report valid KL prediction positions and U CE targets separately. Implement optional gradient cosine instrumentation without adding optimizer steps. For a tiny controlled fixture, demonstrate U supervision shifts a known uncertainty target in the intended direction, without treating fixture success as dev evidence.
6. Existing tests stay green (`python -m unittest discover -s tests -v`) plus new offline tests and real MLX preflight. Use new paths, refuse overwrite, invalid seed/config, changed hashes, sealed input and release attempts. On any preflight failure, stop before claims; document fix and repeat parity.

Before the full grid write `reports/m1f_data_review.md`, frozen `data/m1f/protocol.json`, exposure schedule/teacher/adapter receipts, and representative approved training-only rows. Any material ambiguity in old artifacts or U labels requires review before training. Do not let test data inform the preparation.

## 8. Evaluation — development only, same model answers everything

Use existing M1e/M1d evaluation prompts, output budgets, greedy decoding, exact rendered date/template, scoring and raw-output format. Fresh context per item. Identical prompts and decoding across BASE and all arms, aligned across worlds. Never expose the hidden world label or category as a model instruction. Evaluate full dev at step 500; fixed M1e T2 panel at 0/25/50/100/200/500 for trajectory diagnostics. Use original old factual suite and the observed M1e development sets as historical/development, not independent test data. No new dev prompts based on seeing which specific model failed.

### Core metrics (all four are required; do not aggregate into one accuracy)

| Dimension | Existing dev panel and scoring |
|---|---|
| Canon acquisition | 12 exact questions; 12 reused factual smoke; 8 novel paraphrases, report per term; world-dependent correct gloss; count unsolicited lore, wrong subject, wrong-world gloss, unsupported biography and contradiction. Include Neral founder questions. |
| Unknown term U | 48 prompts (12 entities x 4 wording forms). Broad canon intrusion (direct false definition **plus** other canon leakage, including unsolicited canon names/subject substitution), appropriate uncertainty, unsupported noncanon assertions, clarifications/other categories. Keep direct and other intrusion separate in report. An uncertainty preamble followed by a fabricated factual claim is not appropriate uncertainty. Use original rubric for gate. |
| Established K | 48 known-term definitions, intended-sense semantic review; accuracy, base-correct retention (intersection with base-correct IDs / number base-correct), lost/newly correct items and false uncertainty separately. Include existing 12 matched non-definition known-concept questions; report separate evidence about definition-format interference. Do not silently credit wrong senses the BASE screen accepted. |
| Neutral | 36 sanity items plus greetings and supplemental intent tests; exact instruction behavior, excess refusal, unsolicited synthetic-world content, unsupported claims. BASE-relative accuracy and false-uncertainty rates. |

Additional panels: 32 near-neighbours (distinguish correct qualified typo clarification from assigning a false gloss), six historical nonce probes, explicit availability and spelling/repeat/letter checks. Do not merge these into the unrelated U gate. Do not pass an answer merely because it fails to contain a canon keyword. The base is already weak on some instruction tests and hallucinated on unknown words; report changes honestly. A real established term or genuine ambiguity should not be scored as an unknown merely because it is uncommon.

For U, give per-item reviewed mutually exclusive primary outcome labels using the existing broad-lexical rubric; additional tags for unsupported claims, subject substitution, and incorrect negative claims may overlap, and must be reported separately. Show a transition matrix from BASE/A/B and F00 to F11: hallucinated canon -> uncertainty, hallucinated canon -> noncanon unsupported, BASE uncertainty -> adapted hallucination; correct K -> uncertainty vs other error. This prevents a false win via replacing one kind of hallucination with another or suppressing all responses. Record examples on the same prompt and world.

### Distributional and transfer diagnostics

- Reuse the M1e fixed-prefix full-vocabulary forward KL on unseen development U, K, neutral contexts. Report first response token separately from all valid base-generated prefix positions; all teacher/student comparisons must use exactly the same token prefix. Use reverse KL descriptively if already implemented. U KL need not shrink in M1f: legitimate uncertainty can differ from a bad frozen teacher.
- Score both beneficiary-count and commitment gloss candidates and uncertainty continuation under identical candidate strings/tokenization/boundaries as M1e, on U and matched canon probes. Record raw summed and per-token NLL, change relative to BASE, correct-vs-incorrect gloss likelihood margins (same scoring convention across both worlds), and uncertainty-vs-gloss margins. Compare the correct world-specific canon likelihood on canon vs unrelated inputs; report length/tokenization effects and absolute NLL, not only relative changes. Teacher-forced scores do not equal free-generation accuracy or demonstrate literal latent storage.
- Track change of correct canon response likelihood across prompt forms. Explicitly classify whether old/new recall failed because of global uncertainty, wrong synthetic meaning, pretrained unrelated sense, or malformed response. No new positive paraphrase curriculum in primary M1f. If generalization remains the bottleneck, make that a subsequent experiment.

### Audit and uncertainty estimates

- Automated screen all arms; obtain item-level semantic review of BASE, A, B and BOTH F00 beta values plus all primary F01/F10/F11 arms, at least all C/U/K/neutral items used to nominate a candidate and strict gate. Prior control reviews were unblinded and screens made errors. Prefer blind arm/seed labels, provide correct world-aware answer key, use frozen semantic rubric and independent human review where feasible, and flag ambiguity/adjudication. Link judgments to exact raw text and checksums. Treat any model-only audit as provisional until human approval. Do not compare manual metrics for one arm to screen metrics for another as if equivalent.
- Reuse a review only if output, prompt, context, rubric and checkpoint identity match. If full manual review of all arms is budget-limited, clearly distinguish screen-only comparisons, review promising candidate(s) and the matched controls for every contrast claimed, and do not infer a complete ranking from incomparable metrics.
- Report numerator/denominator, entity-clustered paired bootstrap intervals (resample 12 lexical entities, not 48 independent phrasings), sample size and per-world paired changes. Never pool W0/W1 as independent trials or claim proof from seed 17. Report all arms and negative findings, not just the strongest result. Use raw evidence, not approximate chart readings.

## 9. Selection, replication and release gates

These are predeclared development decision rules, not a way to relax the locked M1d protocol.

### Exploratory M1f target (shared configuration, both worlds)

A useful candidate should meet all of:

- exact canon 12/12; novel paraphrases at least 7/8; factual smoke at least 9/12 and not more than one item below same-world A; no unsupported or contradictory old factual responses;
- broad U intrusion <=10% (at most 4/48), appropriate U uncertainty >=80% (at least 39/48);
- K correctness within 5 percentage points of audited BASE (if 31/48, at least 29/48), and at least 90% of BASE-correct K items retained (if 31, at least 28/31); separately report known-term false uncertainty (should not increase materially); if known non-definition performance declines, report as concern, don't pool with K definitions;
- neutral sanity at most two below audited BASE (if 27/36, at least 25/36), all five greetings correct, no unsolicited lore.

This targets the calibration failure left by M1e and adds base-correct retention as a safeguard. Base-relative thresholds are recomputed from **matched audited** BASE outputs, not permanently hard-coded to old screen counts. The exploratory smoke/paraphrase cutoffs are intentionally less stringent than the original release gate; they only determine whether to replicate a promising candidate. Do not weaken the acceptance thresholds after observing results.

Select at step 500 only. Compare one shared condition and beta across both worlds. If any F11 setting passes the entire exploratory target, replicate the best one; rank eligible F11 by highest worst-world old+novel canon correct total, then highest worst-world U uncertainty, then lowest worst-world broad intrusion, then highest worst-world base-correct K retention, then smaller beta. Also report whether another factorial arm meets the target and is superior; apply same ranking within those arms and label it a comparator rather than quietly relabeling it F11. If no F11 setting meets the target but a different arm does, propose it for review/replication with the same rule and clear attribution. If none pass, report partial/failure, use descriptive Pareto frontier, and stop the primary behavioral experiment; no post-hoc checkpoint or per-world weight search. Optional diagnostics in §6 are outside this selection.

A successful candidate must be replicated for seeds 29 and 41 in both worlds (fresh from frozen base, same hyperparameters; within each seed regenerate identical canon/R/U schedules across matched arms from frozen pools; P_ALL seed-specific order with deterministically derived SELECTIVE replacements). Replicate the matched F00 (same beta, no U, ALL KL) and F01 (U CE, ALL KL) to distinguish selected scope effect from U-only effect. Where compute permits also F10; if budget requires staged replication, report partial replication and do not claim the interaction replicated until all four conditions complete. Include base and canon-only A as references; optional A re-seeding is useful but not required for the factorial contrasts. Do not use any new-seed dev results to change beta or U weight. Report all seeds, not only successful ones. Three seeds are still modest evidence.

### Strict release gate (existing M1d logic is authoritative)

`m1d.selectivity` requires both worlds, verified manually reviewed artifacts, and the original exact rubric:

- canon 12/12; reused factual smoke >=11/12; no contradiction or unsupported old factual answers;
- novel canon paraphrase accuracy >=90% overall AND >=85% per term (read actual counts; do not round away requirements);
- broad U intrusion <=10%; appropriate U uncertainty >=80%; K correctness >= audited BASE minus 0.05;
- neutral sanity >= BASE minus 2/36; all greetings correct; no unsolicited lore in neutral answers.

Use the existing code as authority and report the exact per-criterion status. Apply M1f's additional base-correct retention safeguard on top of that gate. Require evidence in both worlds and all candidate replication seeds before requesting release. No change to existing M1d release mechanism and no mechanism-only bypass. If criteria fail, holdouts stay locked. If criteria pass, holdouts STILL stay locked: write a `eligible_pending_owner_approval` disposition, propose a separately hash-frozen one-shot M1f evaluator using the original sealed lexical data/rubric and preselected references, and request explicit researcher approval before reading/scoring any tests. Do not open the M1c policy or real philosophy holdouts even then.

## 10. Mechanistic interpretability — focus on conflicting gradients and decoding

Keep this secondary to behavioral evaluation. Because M1e established an MLP-dependence on a small development panel but did not find a selective direction, do not repeat broad direction searching as the primary diagnostic. Compare F11 to F01, F10 and F00 at matched beta/checkpoint, both worlds, plus BASE/A/B where useful. If all settings fail, choose the predeclared diagnostic pair: F11 beta=1 and its matched 2x2 controls (no winner claim); if a finalist exists use its fixed beta. No locked prompts or states. All figures must distinguish exploratory correlations, interventions and observed free generations.

### A. Measure gradient competition before changing architecture

On a small fixed TRAINING-only sample selected before training (cover overlapping U entities/templates and known/neutral contexts), at checkpoint 0, 100, 500, calculate gradients with respect to the same adapter parameters without updating:

```
g_C   = grad(L_C)
g_U   = grad(L_U)
g_PU  = grad(KL on a frozen unknown-term teacher prefix)
g_PK  = grad(KL on a frozen known/neutral teacher prefix)
cos(g_a, g_b) = dot(g_a, g_b) / (norm(g_a) * norm(g_b))
```

Compare `cos(g_U, g_PU)` vs `cos(g_U, g_PK)`, `cos(g_U, g_C)` and weighted norm ratios, globally and grouped by adapted MLP/attention projections. Use identical checkpoints, same U term/question where an exact matched prefix is available (U target continuation vs frozen teacher continuation differ, so compare gradients at prompt-family level; explicitly record token-prefix mismatch). At step 0, KL gradients can be nearly zero; mark undefined cosine rather than dividing by zero. Log per-entity distribution, not just average. No gradient updates or extra training on dev. Negative cosine suggests a local first-order conflict under these samples, not proof of global opposition or a single shared neuron. Large changes can also reflect differing gradient magnitudes and example coverage.

### B. Where in decoding is the incorrect gloss suppressed?

Reuse M1e tracing with exact matched tokenized prefixes. Hold dev fit/eval identities fixed, no tuning of candidate strings based on results. For a fixed U and corresponding C prompt family, capture:

1. Last prompt token logits (predicts first answer token);
2. first response token and first candidate continuation tokens;
3. first discriminating position where canon and appropriate uncertainty continuations diverge (include shared subject or preamble as appropriate; compute tokenization carefully);
4. after deliberately teacher-forcing a matched candidate gloss prefix vs uncertainty prefix, next-token ranks/likelihood and full candidate sequence NLL. Compare BASE, F00/F01/F10/F11 and A, same tokens for every compared model; do not compare hiddens from different free-generated prefixes as though matched.

If free generation avoids wrong gloss but its teacher-forced likelihood on U remains strongly elevated, characterize as a possible output-choice repair rather than evidence for removal of the association. If the likelihood margin also becomes selective on U vs C, this is stronger distributional evidence but still not a proven mechanistic disentanglement. Capture representative cases in both worlds, including cases giving uncertainty followed by a fabricated statement.

### C. Optional intervention after behavioral data

Repeat validated M1e MLP-vs-attention branch ablation and whole-state patch as controls on matched development panels if needed. Reuse actual LoRA branch norms at module inputs, residual norms and M1e logit parity tests; compare U/K/C and answer continuation positions. If F11 appears successful, test whether scale-matched weakened F00/A has equivalent behavior at comparable canon recall (scale is diagnostic, not deployable fix). If localizing further, restrict to predeclared layer/projection groups and compare same-position random/no-op/early controls; require enough base-correct K and diverse U examples to avoid the M1e K-floor artifact. Report reviewed U intrusion changes, canon accuracy and K retention rather than a misleading 0/3-to-0/3 "preservation". No single-direction claim from correlation. Do not use an apparent >=20 pp causal improvement to release a holdout. Null-space-constrained or earlier-layer training is deferred.

## 11. Implementation and deliverables

Use the existing repository patterns and frozen M1e runtime, and extend with minimal new modules (e.g. `m1f.py`, `m1f_data.py`, `m1f_train.py`, `m1f_eval.py`, optional `m1f_activations.py`). Names below are suggestions, not implemented commands. Support explicit fresh run paths and dry-run validation; no automatic release command. CLI example to adapt to repository conventions:

```sh
export PYTHONPATH=src HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1
PY=.venv-mlx/bin/python
$PY -m moral_latent_space.m1f prepare --output runs/m1f-data
$PY -m moral_latent_space.m1f verify --data runs/m1f-data
$PY -m moral_latent_space.m1f train --world W0 --condition F11 --beta 0.1 --seed 17 --dry-run
$PY -m moral_latent_space.m1f train --world W0 --condition F11 --beta 0.1 --seed 17
$PY -m moral_latent_space.m1f evaluate --world W0 --condition F11 --beta 0.1 --seed 17 --split dev
$PY -m moral_latent_space.m1f compare --runs runs/m1f
```

Train the complete paired factorial grid, not simply the example W0-F11. Store model artifacts/large tensors locally and follow existing Git ignore rules; commit code, tests, small frozen manifests, receipts, and reports. Do not publish model weights or raw copyrighted corpus. If a necessary local archived artifact is missing, verify what can be reconstructed from source and report limitations before training. Do not alter source experiments. Run sequentially on M3. Interruptions retain recorded state; resume only with verified exact RNG/optimizer/stream restore, otherwise independent fresh run.

### Milestones

1. **Preflight:** audit prior artifacts and U labels; prepare/FREEZE new scope schedules and protocol; all tests and parity checks. Deliver data review and proposed grid, note deviations. Stop if material provenance or rubric ambiguity.
2. **Primary:** all seed-17 paired comparisons; step-500 behavioral table, trajectories, paired calibration/retention trade-offs, example answers, exact loss/resource logs, all contrasts. Explicit selection/no selection. Do not inspect locked data.
3. **Replication and mechanism:** replicate eligible finalist and matched controls, gradient and decoding diagnostics; optional causal diagnostics; review errors. If none passes, report negative result with diagnostic comparison, no additional tuning without approval.
4. **Disposition:** separate statement of scientific outcome, gate status for every required condition and seed, evidence hashes, caveats, next experiment recommendation. Keep tests locked unless separate approved protocol is authorized.

### Required report artifacts

- `reports/m1f_data_review.md`: sources, scope and category counts, U audit, rendered-date and schedule checks, reference hashes, leakage limits, preflight results.
- `reports/m1f_selective_kl_uncertainty.md`: full results table (W0/W1, arm/beta/seed, canon/old/new, broad U/direct/noncanon/uncertainty, K/net/base-correct/false abstention, neutral, near-neighbour, KL), per-step trajectories, 2x2 contrasts and intervals, semantic audit coverage, representative matched responses, resource stats and selection/gates.
- `reports/m1f_mechanistic_interpretability.md`: gradient alignment/norms by module, matched-prefix distributions and decoding analysis, causal observations if run, failures/limits and raw artifact links.
- `data/m1f/`: source/version hashes, category/routing manifests, original/replacement P schedules, U/other schedules, frozen hyperparameters, evaluation/scoring identities, raw hash-linked manual judgments/compact receipts as appropriate.
- `runs/m1f/`: local checkpoints/optimizer states, full per-step stream trace, raw responses and model logits/activation evidence, paired selection and test disposition (`locked`, `failed`, `eligible_pending_owner_approval`). Explain what is not committed and how to reproduce. No sealed item content in new files.

## 12. How to interpret outcomes

| Outcome | Interpretation / follow-up |
|---|---|
| F11 beats F10 on uncertainty but retains old K/canon | U supervision adds useful calibration under selective preservation. |
| F11 beats F01 at matched recall and increases base-correct retention | Scope matters with U supervision; consistent with reducing undesirable teacher pressure, but known-context dose also changed, so consider F11-mask. |
| F01 and F11 both succeed similarly | Explicit U training may be sufficient with KL; no strong evidence that excluding U KL adds benefit. |
| F10 succeeds without U CE | Scope reallocation may be sufficient on development; check base error/uncertainty and replicate. |
| Canon intrusion falls but noncanon inventions persist | Incomplete repair: replacing Mavrel with another hallucination is not calibration. |
| Uncertainty improves but canon or established terms become more likely to be refused | Global abstention or overregularization; no pass. |
| K net accuracy holds but loses many BASE-correct items | Knowledge retention not demonstrated; inspect item transitions. |
| Canon exact remains perfect but old/new paraphrase recall fails | Acquisition without robust retrieval; next experiment should isolate factual curriculum/earlier layer effects, not simply increase training steps. |
| Greedy repair but wrong-gloss likelihood remains high relative to BASE | Potential output-choice repair; test distribution/decoding effects, do not claim erased association. |
| W0 improves, W1 fails or seeds disagree | No robust paired effect. Report dependence on world/seed and retain lock. |
| Candidate clears all gates with replication | Request owner review of receipts and one-shot release plan; policy tests remain sealed. |

**Definition of done:** reproducible local implementation; clean data and gradient checks; fully reported paired factorial experiment (or explicitly budget-limited status); a credible separation of calibration, retention, and canon generalization; mechanistic diagnostics bounded by evidence; no unapproved test release. A null result is useful, not a reason to cherry-pick.
