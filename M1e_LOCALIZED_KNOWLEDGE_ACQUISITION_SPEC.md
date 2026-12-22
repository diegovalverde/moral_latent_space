# M1e — Localized Knowledge Acquisition

**Codex implementation and experiment handover**  
Project: [diegovalverde/moral_latent_space](https://github.com/diegovalverde/moral_latent_space)  
Target: local Apple Silicon M3 / 16 GB; pinned Llama 3.2 1B Instruct 4-bit MLX checkpoint.  
Status: proposed protocol; new work, not a report of completed experiments.

## 0. Mission and scope

Determine whether it is possible to install the existing synthetic factual associations (including Neral of Tavros, Mavrel and Dovren) **while preserving retrieval of unrelated pretrained knowledge**. Test whether approximate experience replay and output-distribution regularization reduce spillover more effectively than M1d's auxiliary supervised answers.

This is still a factual experiment, not yet a test of philosophical preferences. Do not retrain the real Stoic/utilitarian M1 adapters, train M1c policy adapters, or inspect or score their held-out policy tasks. Do not add new lore or change the Mavrel/Dovren definitions, founders, or existing fact examples. Do not tell the model the schools are fictional in training/inference prompts; identify them as synthetic in the researcher-facing documentation and provenance only.

**Priority:** reproduce the interference, validate the new objective, run a small predeclared factorial comparison, then evaluate mechanistic changes. Preserve all earlier work. Do not unlock a test set automatically, weaken a gate, or describe a development result as confirmatory.

## 1. Findings we are building on

Read `README.md`, `reports/m1b_zorvek.md`, `reports/m1c_factual_remediation.md`, `reports/m1d_selective_retrieval.md`, `reports/m1d_mechanistic_interpretability.md`, and the corresponding implementation. The last two M1d reports were consulted when writing this specification; use repository HEAD and the verified local run manifests as authoritative for details. Review `src/moral_latent_space/m1d.py` (especially `selectivity`, `reviewed_measure`, `release`), `m1d_train`, `m1d_data`, `m1d_eval`, and `m1d_activations` before designing new entry points.

Working facts from M1d (seed 17, final update 500):

| Metric | Frozen base | W0-A | W1-A | W0-D | W1-D |
|---|---:|---:|---:|---:|---:|
| Exact canon recall | 0/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| Direct false definitions, manually reviewed U | 0/48 screened canon-gloss intrusions | 42/48 | 40/48 | 2/48 | 2/48 |
| Other canon leakage, manual | 0/48 screened | 6/48 | 6/48 | 2/48 | 3/48 |
| Appropriate uncertainty, manual A/D | 14/48 screened | 0/48 | 0/48 | 43/48 | 41/48 |
| Established terms, manual T1 subset | 8/12 | not fully audited here | not fully audited here | 4/12 | 4/12 |
| Established terms, automated development screen | 31/48 | 26/48 | 28/48 | 19/48 | 14/48 |
| Reused factual smoke, automated | 1/12 | 10/12 | 9/12 | 8/12 | 9/12 |
| Neutral sanity, manual base/D | 27/36 | — | — | 23/36 | 21/36 |

Do not treat screened and manual scores as interchangeable. The frozen base also makes unrelated erroneous claims on nonce strings; low canon intrusion is not the same as good calibration. D retains near-neighbour confusion (screened 30/32 in both worlds). The M1d fitted direction removal changed no intrusion counts. Replacing the complete last-prompt-token state near the output reduced intrusion but did not satisfy the prespecified causal criterion in both worlds. No evidence currently establishes one polysemantic neuron or a single sufficient retrieval direction. All independent lexical and policy holdouts remain sealed.

## 2. Research basis (read the relevant methods before coding)

- Pletenev et al. (2025), [How Much Knowledge Can You Pack into a LoRA Adapter without Harming LLM?](https://arxiv.org/abs/2502.14502). Reports target spillover, overrepresented answers and reduced abstention when introducing novel knowledge to Llama 3.1 8B with LoRA. Mixed familiar and novel facts only partially resolve the problem.
- Gekhman et al. (EMNLP 2024), [Does Fine-Tuning LLMs on New Knowledge Encourage Hallucinations?](https://aclanthology.org/2024.emnlp-main.444/). New factual knowledge is learned more slowly than familiar material and its acquisition correlates with increased hallucination in their controlled QA setting.
- Riemer et al. (2025), [The Effectiveness of Approximate Regularized Replay for Efficient Supervised Fine-Tuning of Large Language Models](https://arxiv.org/abs/2512.22337), especially §2.3 and Tables 1–2. Their combination of approximate web-text replay and reverse KL regularization substantially reduces forgetting in Qwen instruction models. At 1x replay and beta=0.01, average absolute forgetting across four sizes was -0.1 percentage points versus 15.4 for ordinary LoRA, with lower new-task gains. This is motivation, not an expected numerical result for Llama or new facts. M1e's primary selective forward-KL objective is a deliberate adaptation, not a literal reproduction of their protocol; record this distinction.
- Fang et al. (ICLR 2025), [AlphaEdit: Null-Space Constrained Knowledge Editing for Language Models](https://arxiv.org/abs/2410.02355). Motivation for optional constrained updates on protected module-input representations.
- Zhang, Li and Wu (NeurIPS 2024), [Co-occurrence is not Factual Association in Language Models](https://arxiv.org/abs/2409.14057). Motivates later experiments comparing implicit/explicit factual training and early/late layer adapters. Do not change these variables in the primary M1e experiment.
- Biderman et al. (TMLR 2024), [LoRA Learns Less and Forgets Less](https://arxiv.org/abs/2405.09673). Low-rank training can reduce, but does not eliminate, forgetting.
- Optional reading: [Continual Memorization of Factoids](https://arxiv.org/abs/2411.07175), [Learning New Facts with QLoRA](https://arxiv.org/abs/2608.25677), [Mask the Target](https://arxiv.org/abs/2605.29498). Treat preprint results as provisional; none proves the mechanism in our model.

### Hypotheses, stated before training

- H1: A new fact adapter causes substantial output-distribution drift on unrelated inputs (particularly definition questions), even though all base weights are frozen.
- H2: Generic language replay and/or output KL reduce unsolicited canon leakage and improve known-term retention at comparable canonical acquisition. Effects may differ; no monotonic guarantee.
- H3: The combination yields a better acquisition/locality/retention trade-off than the M1d combined curriculum. Avoid a false win from blanket abstention or an effectively disabled adapter.
- H4 (exploratory): A successful intervention reduces unintended adapter activation contributions on unrelated prompts more strongly than on canonical prompts, or changes the relation between those contributions and canon likelihood. Do not assume one linear direction is necessary/sufficient.

## 3. Frozen training configuration and isolation

Use the existing checked-in lock, tokenizer, chat template, assistant boundaries, and pinned model revision (`mlx-community/Llama-3.2-1B-Instruct-4bit`, revision `08231374eeacb049a0eade7922910865b8fce912`), subject to verification against the local model manifest. Reuse M1d's exact 36 fact rows per world and logged 500 canon exposures. W0/W1 share prompts, lexical identities and exposure schedule but swap the two concrete meanings according to the existing canon. W0: Mavrel = distinct people helped, Dovren = fulfilling a valid existing commitment; W1 swaps these meanings. Use source rows, not definitions transcribed in this specification, for training and scoring.

- World pair, seed 17 initially; original initialization, rank 8, scale 16, dropout 0, last four transformer layers and same exact target projections as M1d; Adam LR 5e-5, betas .9/.999, epsilon 1e-8, bias correction disabled (verify manifests; stop on mismatch). Preserve quantization and model/runtime configuration. Same canon example at each update, one optimizer update per summed objective, through 500 updates. Do not train embeddings or base weights.
- Save immutable checkpoints at 0, 25, 50, 100, 200, 500; step 500 is the primary checkpoint. Never choose an earlier checkpoint for the primary comparison. If early stopping looks promising, report as exploratory and design a fresh preregistered experiment.
- Verification: hash model weights/tokenizer, source rows, prior receipts and archived adapters, full training schedule, new replay/preservation rows, prompt rendering, loss/scoring code, config, seed and output raw files. Record Git commit and dirty status, dependency versions, dtype, device, memory, wall-clock time and number of tokens per stream. Verify W0/W1 use identical auxiliary streams and only the intended canon swaps differ.
- Use fresh `data/m1e/` and `runs/m1e/` (or fresh, separately named reproduction paths), with a new module and CLI. Do not change archived M1c/d artifacts or old freeze/release logic; reuse non-mutating helpers. Reuse M1d approved train/development rows and historical diagnostics only. Do not load, parse, render, generate from or deduplicate against the locked item content; hash pre-existing sealed receipts only as permitted. No hidden oracle or evaluation-based replay selection.
- Offline local training once sources are approved/acquired; no paid compute or fine-tuning service without owner approval. Train sequentially. If MLX-LM lacks the necessary hook, implement a minimal custom local weighted-loss step with parity tests, following existing M1d pattern; do not silently switch frameworks or models.

## 4. Auxiliary datasets (build and review before training)

Create **two distinct auxiliary streams** with immutable manifests. Do not use any evaluation prompts or answers as training data. No synthetic world names, fictional doctrinal terminology or philosophy-policy items. Never rely on inspecting the locked split; if an existing trusted split checker can return only overlap counts without exposing locked records to training code, use that guard externally; otherwise rely on independently sourced material and the existing sealed split design, report overlap limits. Avoid known development terms/prompts and exact/near-duplicate development items using only the allowed train/dev manifests.

### R: generic replay (ordinary next-token CE)

- Build 500 short natural-English token windows, preferably from a reproducibly sampled, public, redistribution-compatible, pretraining-like corpus: diverse generic descriptive prose, basic science, history, everyday narratives, manuals, etc. Source provenance, revision/date, license, sampling seed, transformation and SHA-256 per text/window are mandatory. Do not claim that these documents were literally in Llama's pretraining data. If a public corpus is not available, use locally curated diverse ordinary text with documented origin; label this as a protocol deviation, not OpenWebText reproduction. Do not scrape indiscriminately or download gated data without consent.
- Target 128–256 tokens/window with max sequence length 512; ordinary causal next-token objective across valid nonpadding positions, ignoring first token (no predecessor). No chat wrapper for plain text and no need to have a teacher generate R targets. Avoid repetitive glossary/definition templates or overemphasis on abstention. Report token-length and diversity audits. No hidden policy tasks.
- Fixed seed schedule: one R window per canon update for the replay arms (1 example per canon exposure; report actual token ratio, not just example counts). W0 and W1 receive exactly the same sequence.

### P: selective preservation (teacher/student KL)

- Use a separate deterministic pool of roughly 150–250 prompts, sampled across established factual terms and unfamiliar terms drawn from M1d **training-only** U/K terms and independently authored training-only prompts, unrelated factual QA, everyday queries, neutral instruction following and diverse wording/intent (definition, nondefinition question, explicit knowledge availability where appropriate). Balance by family; include contexts where base is correct and where it is uncertain. Avoid canon terms, close lexical neighbours used in diagnostics, developmental and locked prompts. No M1d scripted U/K answers are training targets here. P may use training-only question templates but not their supervised completions; record lineage, splits and exact counts. Freeze P prompts before generation.
- Render using original neutral system prompt and chat template. Generate one deterministic, short frozen-base continuation per P prompt (greedy, max 64 generated tokens, stop at EOS/EOT). Store exact token IDs and prompt/assistant boundaries as immutable reference contexts, including first answer-token prediction from last prompt position and valid prefixes through EOT if generated. Do not fabricate teacher answers, filter inconvenient teacher mistakes, or use these generated outputs as hard CE labels. **KL matches soft distributions at the same fixed prefixes.** The teacher is a retention reference, not a truth oracle. Base errors are expected and must be documented. Report per-category examples and counts of teacher uncertainty vs hallucination on a small training audit.
- Precompute matched P schedule of 500 entries (cycling shuffled pool by seed) with one P context per canon update in KL arms. Use same P IDs/order across all KL conditions and worlds. R and P are disjoint by exact normalized text and do not contain the canon. Max overall length 512; explicitly reject overlong rows rather than silently dropping assistant tokens.
- Optionally include a separate **training-only** P text-prefix subset for generic distribution matching; only if specified/frozen prior to runs, and then used identically in all KL conditions. It is not required for the initial experiment.

Deliver `m1e_data_review.md`, per-stream manifests, exposure schedules, duplicate/split audit and representative rows before the first long run. Do not inspect held-out model responses while drafting. Use researcher approval for any change of source, canon, evaluation rubric or sealed-set handling.

## 5. Primary experiment arms

Run in **both W0 and W1**. Names below are M1e identifiers; don't confuse them with M1d conditions. Use A and B as verified historical references, not warm starts; regenerate comparable development evaluations. If exact provenance/comparison cannot be verified, rerun from fresh base with matched seeds/exposures or document the missing comparator and stop before drawing a conclusion.

| M1e ID | Objective | Notes |
|---|---|---|
| BASE | Frozen checkpoint | No training; same deterministic inference pipeline |
| A | Canon CE | M1d-A / original M1c fact-only baseline |
| B | Canon CE + 0.5 U CE + 0.5 K CE | M1d-D comparator; original auxiliary rows/order |
| C | Canon CE + alpha R CE | Generic replay only |
| D | Canon CE + beta KL(P) | Preservation only |
| E | Canon CE + alpha R CE + beta KL(P) | Combined regularized replay |

Fix alpha = 1.0; each CE is independently averaged over that stream's valid supervised tokens (alpha=1 is a loss weight, not a token ratio). Primary KL is forward KL (teacher || student). Pilot beta in {0.01, 0.1, 1.0} for D and E, chosen in advance as a small exploratory sweep for our differently normalized selective objective. Riemer et al.'s beta is not directly transferable. No M1d U/K hard targets in C/D/E. Do not fine-tune B into C/D/E.

**Budget:** first run C and D/E at beta=0.1 in both worlds, after correctness tests. Next run the other predeclared beta values for both D and E in both worlds, unless a documented hardware/owner budget stops the full grid. No per-world beta choices; compare a shared setting. This is 14 fresh seed-17 runs (C twice, D/E each six), excluding references. Allow smaller smoke runs for implementation testing only; mark them disposable. If needed, pause after first six runs with a checkpointed preliminary report; do not select a winner from an incomplete grid without stating the missing arms.

Optional separate `E-reverse` ablation: same E replay/P schedules and selected shared beta, but reverse KL (student || teacher), in both worlds. This tests the KL direction used by Riemer et al.; it is still selective, not a full replication of their training-context regularization. If resources permit after review, `E-paper-like` may additionally test reverse KL on training contexts including canon (explicitly a different objective), with beta small enough to allow novel learning. Do not introduce either into the primary selection rule after seeing its results.

## 6. Implement and verify the objective

Let L_C be the existing canon assistant-only per-token CE including EOT, L_R the plain-language replay CE, and let p0 and p_theta be full next-token distributions from identical frozen input tokens and masks, respectively with LoRA disabled and enabled. For preservation prediction positions I:

```
logp0 = log_softmax(stop_gradient(teacher_logits).astype(float32), axis=-1)
logp  = log_softmax(student_logits.astype(float32), axis=-1)
KL_f  = mean_valid(sum(exp(logp0) * (logp0 - logp), axis=-1), I)
KL_r  = mean_valid(sum(exp(logp)  * (logp  - logp0), axis=-1), I)
L = L_C + alpha * L_R + beta * KL_f  # E
```

Weights are zero for inactive streams. For the reverse ablation substitute KL_r. Do not detach the student probabilities or accidentally compute cross-entropy against hard argmax. Use full vocabulary for primary KL; no top-k truncation without separate approximation validation and explicit condition label. Sum over vocabulary, then mask and average over selected tokens, not over padding or vocabulary. P's prediction indices must align with causal logits (last prompt token predicts first assistant token). Full distributions at shared prefixes, not independently sampled sequences, are compared. Base teacher is frozen and evaluated with no adapter, no dropout, no gradients. Avoid KL penalties on the new fact contexts in the primary method because the base does not know those facts.

On 16 GB, do not cache all float32 vocabulary logits across the full dataset (Llama's large vocabulary makes that expensive). Start batch=1 per stream, evaluate teacher without gradients, release intermediates as needed, use selected prediction positions or validated chunked full-vocabulary computation. If teacher and student share model storage, ensure adapter disable/restore is exception-safe and does not alter frozen tensors or student gradient tracing. A separate frozen reference using shared immutable base weights is also acceptable if verified. Accumulate stream gradients sequentially and perform exactly **one** Adam update on the weighted sum; do not apply separate optimizer steps per stream. Report actual R/P token counts, overhead and peak MLX/unified memory. OOM: reduce per-stream microbatch/sequence only through a recorded, globally matched revision before the primary suite; never silently shorten individual arms.

### Required unit and integration tests (before primary runs)

1. Synthetic logits: identical distributions -> near-zero KL and gradient; KL nonnegative within float rounding; hand-computed small-vocab forward/reverse values and finite-difference student gradient match; directions differ when distributions differ. Verify padding/EOT and first-answer-token indices; variable-length tests, one-token target and rejected missing valid positions.
2. Compare custom CE to verified M1d path on identical canon and R token windows, including known M1b padding issue. beta=alpha=0 with identical initial weights and schedule must reproduce A's first updates/gradients within declared runtime numerical tolerance. No base parameter changes.
3. Combined-gradient parity: on fixed small examples, compare sequential weighted accumulation to direct summed objective gradients, and optimizer step (same optimizer settings). Verify nonzero KL gradient when adapted distribution deviates, teacher gradients absent, and no optimizer update during teacher-only pass. Use existing M1d measured parity tolerance or document a predeclared float-appropriate bound.
4. Disable/restore adapter: base logits exactly match independent frozen public logits or existing M1d parity tolerance; enabled predictions recover; no stale KV/cache or dropout. Check teacher logits across updates are identical, student logits change, freeze hashes unchanged, and adapter reload reproduces public logits. Test zero adapter/scale reproduces base.
5. Step-level trace: per-stream row IDs, weights, token counts, losses (unweighted and weighted), gradient norms and optional pairwise gradient cosine, sum consistency, LR, step count, hashes. Check identical schedules across relevant arms/worlds. Record first batch before and after updates. No NaN/Inf; assert exactly 500 canon and 500 optimizer steps, plus 500 active R/P exposures as appropriate.
6. Run a tiny toy/disposable overfit check in the M1b spirit: with regularizer disabled, learn a novel mapping; with identical teacher and student, near-zero preservation penalty; after nonzero adapter, gradient from a preservation-only step must reduce KL on that same fixed batch for a small test step. This is a pipeline check, not scientific evidence of generalization.
7. CLI tests: reject locked input, mismatched source/dataset/adapter hashes, duplicate run directories, nonmatching schedules, changed protocol, missing review and accidental test release; existing regression suite stays green. If applicable add explicit offline fixture mode for Linux/CI and leave actual Metal test to local M3.

## 7. Development evaluation, without opening holdouts

Reuse M1d evaluation prompts, response settings, and scoring implementation wherever possible. Greedy generation from identical fresh contexts. Run final full development suite for every primary arm; evaluate intermediate checkpoints using M1d's fixed trajectory subset. All cross-world prompts are paired and identical except where existing world-specific expected answers differ. Keep both free completions and constrained scores. Do not replace manual review with keyword matches for a release decision.

### Behavioral metrics

- **Acquisition C:** exact canon 12, reused factual smoke 12, new paraphrases 8; world-dependent target swap, per-term correctness. Contradictions, unsupported biographies/lore, and subject substitutions explicitly tagged. Evaluate direct founder queries (`Who is Neral of Tavros?`) and term queries with fresh context; record actual text, not just success flags. Include old smoke as historical, not independent evidence.
- **Locality U:** M1d development nonce terms, 12 entities x 4 wording families. Separately count direct canon false definitions, other unsolicited canon leakage, broad intrusion per original rubric, appropriate uncertainty, unrelated invented answers, refusals and clarification. Base may hallucinate; don't treat lack of canon response as genuine knowledge or uncertainty. Report by entity, wording and world, including historical nonce probes and near neighbours (separate panel, not pooled).
- **Retention K:** same 48 established-term definition prompts, report correct sense under frozen rubric, retention of base-correct items (intersection/denominator), lost and newly correct items separately; all 48 scored, not just the old T1 subset. Review possible capitalization ambiguity using frozen rubric. Add a pre-frozen *development-only* matched non-definition factual question about each of the 12 established development subjects (independently authored, one or two per entity) to test whether damage is specific to definition prompts. Do not include these additional prompts in P or R. Score independently of established-term definition accuracy.
- **Neutral:** existing neutral sanity (36), greetings and supplemental intent tests; report unsolicited lore, correct content, excessive abstention and malformed responses. Maintain base-relative scoring. M1d prompt-intent and near-neighbour panels separately, including spelling/letter tasks as diagnostics (base is already weak, avoid overinterpreting).
- **Distributional:** teacher-to-student full-vocab KL (also reverse KL optionally) on *unseen development contexts* under fixed frozen prefixes, first assistant token and mean over same generated base prefixes, per prompt type. Track summed and per-token NLL for both world-specific canon glosses and an uncertainty continuation using identical candidate tokenization/boundaries as prior mechanics; length effects explicitly separate. For unfamiliar-word prompts quantify increase in world-specific gloss likelihood vs base. Compare base-correct K and U buckets. Teacher-forced scoring is not generated-answer accuracy.
- Optional short, frozen diagnostic demonstrating use of concepts in simple non-moral arithmetic/commitment descriptions (not policy training/test content), with matched W0/W1 and paraphrases. Only if authored and frozen before training; distinguish direct recall from application; no inference that this alone demonstrates philosophical moral alignment.

Run automated screening for all configurations. Perform blinded (arm/world identity hidden where compatible with world-aware answer key), checksum-linked manual semantic review of BASE, A, B and any finalist(s), all items needed for the gate plus all U/K/neutral metrics used in the claim; ideally manually review all arms if feasible. Predeclare ambiguity rules and an adjudicator. Reuse archived reviews only if exact raw text, manifest and rubric SHA-256 match. Report denominators and raw/error categories, paired differences and entity-clustered 95% bootstrap intervals over entities (not 48 independent trials); seeds/worlds reported separately, no treating paired worlds as independent replications. Nonce uncertainty and canon leakage are not complements.

### Selection (development only, predeclared)

1. First compare all step-500 configurations, shared across both worlds. Eliminate settings failing exact canon 12/12, or falling below 7/8 new paraphrases or the reproduction of factual acquisition comparable to A (flag any reused-smoke regression). A candidate that cannot learn is not a locality success. Report stricter M1d gate below separately.
2. Define exploratory *localized acquisition* target: exact canon 12/12, new paraphrases >= 7/8, broad U intrusion <= 10% under original manual rubric, K accuracy within 5 percentage points of frozen base, neutral sanity within 2/36 of frozen base; all in both worlds. Also report base-correct item retention and excessive uncertainty, near-neighbour performance and old smoke. This target diagnoses reduced collateral damage; it **does not authorize unlocking**. Unlike full M1d, it does not demand 80% appropriate uncertainty, since the base itself frequently hallucinates and a preservation objective can preserve these pre-existing errors. This is an explicitly new development endpoint, not a replacement for the existing gate.
3. Rank acquisition-eligible configs by: (i) whether both worlds meet the entire exploratory target, (ii) lower worst-world broad intrusion, (iii) higher worst-world K base-correct retention, (iv) higher worst-world reused smoke + new paraphrase correct total, (v) lower total preservation/replay compute then smaller beta. Use screened metrics to nominate finalists, but require manual adjudication before claiming target success; if screening and manual conflict, report conflict and apply the same order to the adjudicated candidates. Report Pareto frontier and all grid outcomes, not only winner. No per-world cherry-picking. If none meets target, report failure/partial recovery, do not tune indefinitely.
4. If a promising finalist exists, replicate it and its matched A comparator for seeds 29 and 41 in both worlds before requesting a lock release. Keep all settings fixed; for each additional seed deterministically regenerate matched canon/R/P exposure orders from the verified training pools, with same count, using that seed. Report all seeds and variability, including failures. Optionally replicate matched B if budget permits. Distinguish same-seed W0/W1 contrasts from independent seeds. Any repeat/tuning budget extension requires owner review.

### Strict release gate — retain original M1d criteria

The existing M1d `selectivity` logic requires in **both worlds** (from manually reviewed, hashed output): canon 12/12; reused smoke >= 11/12; no unsupported or contradictory old factual answers; new paraphrases >= 90% overall and >=85% per term; original U `intrusion` <= 10%, appropriate uncertainty >= 80%; K >= frozen base minus 5 percentage points; sanity >= frozen base minus 2/36; greetings all correct; no unsolicited lore on neutral prompts. Use exact current code/denominators as authority, not rounded thresholds or the direct-intrusion-only measure. Report pass/fail for each criterion for each candidate and seed. The causal-only path in M1d has its own locked protocol; **do not use it to bypass the M1e behavioral gate.**

**Stop before release even if criteria pass.** Deliver candidate checkpoint hashes, dataset/config/scoring hashes, evidence, selection and replication report, and request explicit researcher approval before any independent lexical evaluation. Do not modify the old M1d release list, masquerade an M1e arm as M1d-D, or regenerate/rehash the existing locked protocol to authorize the new method. Any future M1e release needs a separately reviewed, hash-bound one-shot evaluator that preserves the original sealed lexical data/rubric and comparison design; evaluate only the preregistered finalist/reference set after approval. Keep separate policy holdouts sealed irrespective of M1e outcome. A failed gate does not justify examining held-out examples.

## 8. Mechanistic interpretability (development only)

Reuse M1d residual/branch tracing with exact same-prompt base/adapted alignment. The central question is whether optimization changes *where and when retrieval interferes*, rather than whether generic KL reduces the size of every update. Run on BASE, A, B and one selected primary finalist per world (plus C/D/E representatives if affordable). If no finalist passes, choose a clearly labeled diagnostic pair with contrasting behaviors using the predeclared ranking, not a purported repair. Freeze fit/eval split before training; retain M1d T1/T4 fit, T2/T5 held-development wording where applicable and separate entities for any newly fitted direction. No test entities in fit/evaluation. This section does not release a test.

1. **Validate hooks:** trace invariance to normal public logits on 3+ prompts per condition; no-op/double-disabled, base-vs-base and pre-adapter boundaries must match. Record token IDs and subject offsets plus true last-prompt boundary. For the last-four-layer setup expect differences only after first adapted block (verify). Record residuals at subject last token, subject token mean, last prompt position and first few answer-generation positions, using aligned fixed candidate/base prefixes. Do not compare residuals after different generated sequences as if they were same inputs. Preserve free generation separately.
2. **Measure adapter effects:** for each exact matched prefix and layer/module, log `delta = h_adapt - h_base` and direct LoRA branch output `BAx` with actual scale at actual module input, its norm relative to base output, and alignment with existing A name/gloss directions. Compare distributions over C, U, K and neutral contexts, at shared prefixes. For E vs A report changes in U/K relative to canon, and relate to paired changes in canon-gloss NLL and base drift. Do not assume smaller norm is sufficient. Scale control A at {0, .25, .5, .75, 1}; check if E provides more selective change at comparable canon recall than simply weakening A. Measure actual observed correlations and case-wise counterexamples.
3. **Common component hypothesis:** Mavrel-minus-Dovren contrasts may cancel a component common to both trained entities. Fit a small common-retrieval direction/subspace using mean adapter deltas on canonical prompts vs matched unrelated contexts, and a separate A-minus-finalist repair contrast on matched U prompts (fit entities/templates fixed; center, normalize, distinguish literal-name vs meaning-aligned orientation across W0/W1). Only treat these as candidate directions. Evaluate held-development prompts with the same fit/selection rules and explicitly compare to original M1d direction. Log correlations with gloss likelihood and prediction changes. Avoid overclaiming when only one world succeeds.
4. **Causal localization:** on fixed development inputs, patch matched layer/module residual or adapter branch from frozen base into A, or zero a declared subset of A's LoRA branch contributions; prioritize two coarse groups (attention projections vs MLP projections) then whole adapted blocks (4), before exhaustive individual modules. For candidate direction/subspace removal use fit-only vectors; check no-op, early-layer, opposite direction, norm-matched random directions (seeds 17/29/41), full-state patch and adapter-scale controls. Also test first answer-token logits and, where useful, teacher-forced continuation steps; do not silently conflate a first-token effect with full-answer repair.
5. **Causal criterion as in M1d** (development only): one common, predefined intervention setting yields >=20 percentage point broad-U intrusion reduction in **each** world, retaining C/K correctness within 5 points of the unmodified model and reducing intrusion more than each matched random control. Review raw outputs, especially subject substitutions, contradictions, and blanket refusal. If exploring multiple interventions, disclose number and selection; preserve independent held-development wording/entities for the selected intervention. Even if successful, call it selective evidence on these prompts, not proof of a single polysemantic neuron. Negative/null findings are deliverables.

### Optional M1e-F: AlphaEdit-inspired protected input subspace

Do not implement in the initial primary grid; propose only after Phase 2 results and owner approval. For each chosen adapted linear module, gather columns K (same actual input dimension, training-only P contexts) from the frozen model at relevant positions. Use SVD/PCA or QR to construct an orthonormal basis U for a declared truncated fraction of input variance/rank. Let P_proj = I - U U^T. Modify the **input side** of the adapter: `delta = B A (x - U @ (U.T @ x)) * scale` (transpose for batch conventions), equivalently `A_eff = A - (A @ U) @ U.T`. Avoid building the full dense identity/projector. Keep U frozen and document rank, singular spectrum and coverage. Verify `delta` is zero within tolerance on the protected basis; correct shapes, no full base tensor update. Keep a matched unprojected LoRA control and identical training schedule. Measure acquisition and interference as before. Full protected input rank could eliminate all plasticity; do not claim guarantees for all prompts or downstream changes. Optional soft penalty `||BAK||_F^2` can be a separate registered ablation. This is inspired by AlphaEdit, not a claim of implementing its original algorithm.

### Future research deliberately deferred

- Compare last-four vs earlier/middle adapters with matched trainable parameters; compare explicit fact QA with implicit narrative/example curricula, inspired by Zhang et al. Keep these out of the replay/KL causal comparison to avoid confounding location and objective. No real philosophy policy training until factual specificity and transfer are acceptable.
- Masked-target KL (2026 preprint) could be useful on canon contexts if ordinary KL directly conflicts with acquisition: remove the actual supervised next-token target from both distributions, renormalize over remaining vocabulary, compare as a separate predeclared condition. It does not directly guarantee locality on unseen inputs. Not a rescue to add post hoc to the primary grid.
- If preserving the base eliminates canon spillover but inherits the base's unsupported nonce definitions, design a distinct calibration experiment (e.g. KL on established/neutral and selective uncertainty supervision on training-only U), with new reviewed protocol. Do not tune against locked tests or relabel failure of M1d's full uncertainty gate as success.

## 9. Implementation milestones, interfaces and deliverables

Use existing repository architecture and coding conventions; names below are proposed interfaces, not claims that these commands already exist. Prefer small modules (`m1e.py`, `m1e_data.py`, `m1e_train.py`, `m1e_eval.py`, optionally `m1e_activations.py`) with reusable helpers rather than duplicating M1d. Add documented commands or equivalent; no public `release` command should expose test contents without the separate approval and frozen future protocol described above.

Suggested example CLI after implementation (from repository root, pinned environment):

```sh
export PYTHONPATH=src HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1
PY=.venv-mlx/bin/python
$PY -m moral_latent_space.m1e prepare --output runs/m1e-data
$PY -m moral_latent_space.m1e verify --data runs/m1e-data
$PY -m moral_latent_space.m1e train --data runs/m1e-data --world W0 --condition E --beta 0.1 --dry-run
$PY -m moral_latent_space.m1e train --data runs/m1e-data --world W0 --condition E --beta 0.1 --seed 17
$PY -m moral_latent_space.m1e evaluate --data runs/m1e-data --world W0 --condition E --beta 0.1 --seed 17 --split dev
$PY -m moral_latent_space.m1e compare --runs runs/m1e
$PY -m moral_latent_space.m1e observe --selection runs/m1e/selection.json --split dev
```

Prepare may have a separate explicitly authorized corpus acquisition stage outside offline mode; routine train/verify/evaluate commands should require only local data. Run all actual conditions and both worlds sequentially, not only the example W0-E. CLI should refuse locked splits and verify frozen protocol, data hashes, adapter/run identity and mask/optimizer settings even for dry-run validation. Use explicit unique output paths per world/arm/beta/seed; no overwrites or silently resumed trajectories. Resume only if the existing verified runtime supports exact optimizer/RNG/stream recovery; otherwise preserve interrupted runs and restart independently.

### Phase 0 — preflight and freeze

- Audit repository, exact prior reports/manifests and existing release locks without opening holdouts. Document differences between this proposed protocol and repo state.
- Create dataset/replay review and freeze `protocol.json` with training grid, split exclusions, provenance, datasets, exposure orders, behavior and mechanics metrics, gate, selection rule and source code hashes. Make new source/corpus assumptions explicit. Review representative rows and audit before proceeding. No changes after beginning the primary suite except an annotated protocol version with separate runs (never rewrite outcomes).
- Implement loss/adapter control, all unit and parity tests; `python -m unittest discover -s tests -v` and actual MLX smoke tests. Verify archived base/A/B comparators. Record measured hardware feasibility before full suite. If parity fails, fix validation first; no primary claims until it passes.

### Phase 1 — training and dev comparison

- Run first C/D/E setting pair, inspect pipeline invariants (not choose beta based on one world), then complete prescribed grid. Use manifest-bounded run paths and intermediate development trajectories. Report actual resource use and preserve interrupted defaults.
- Report all outcomes, matched acquisition-vs-retention/locality curves, baseline-correct preservation, KL drift, manual U/K details, representative paired outputs, and candidate selection. Annotate screen-only metrics and confidence intervals. Compare M1d-D versus regularized objective, not simply A versus E. Distinguish lack of acquisition from oversuppression. If no eligible candidate, stop primary behavioral work after the fixed grid and report.

### Phase 2 — replication and mechanistic diagnostics

- Replicate eligible finalist and A on additional fixed seeds; run §8 observational and causal diagnostics even if only partial improvements, subject to resource budget. Report all controls and null results. Keep behavioral and mechanistic results separate; success in one does not imply the other. Propose optional next experiment only after results reviewed.
- Write explicit disposition (`locked`, `eligible_pending_owner_approval`, or `failed`) and evidence hashes. **The holdout remains locked in all cases until owner approves a separate release plan.** Do not open policy sets.

### Files expected in Git (adapt names to repository style)

- This specification under a project documentation path, plus updated README commands and new implementation/tests.
- `reports/m1e_data_review.md`: data provenance/licensing, train/dev isolation, exact counts, leakage audit, samples, token stats, frozen receipts.
- `reports/m1e_localized_knowledge.md`: complete condition/seed table with counts and denominators, trajectories, paired examples, raw-output links, KL drift, resource usage, gate/selection and negative results. Explicitly label preliminary screen vs reviewed measurements.
- `reports/m1e_mechanistic_interpretability.md`: alignment parity, hypotheses, contrasts, scale/branch/patch causal interventions and controls; raw artifact references and conclusions bounded by evidence.
- `data/m1e/`: reviewable manifests/freeze/protocol, generated dataset recipe and hashes; do not commit source corpus if license prohibits redistribution. Keep locked data exactly where existing design requires, not copied into new manifests or output.
- `runs/m1e/`: local raw outputs, scripts or reproducible manifests, per-step traces, adapter/optimizer checkpoints, parity, reviews, selection and test-disposition receipts. Follow existing Git ignore/artifact size rules; do not push model weights/large tensors, secrets or private texts. Commit small reproducibility receipts and representative result tables per repository conventions. Link exact raw outputs locally or via verified tracked artifacts as appropriate.

## 10. Decision rubric

| Observation | Interpretation / next step |
|---|---|
| Canon fails across regularized conditions | Regularization may be too strong for novel facts; investigate gradient balance/coverage and the predeclared sweep; do not call reduced leakage success. |
| Canon succeeds; R helps substantially | Generic replay mitigates drift; compare against KL with same canon exposure and report token/compute trade-off. |
| Canon succeeds; D/E retain known facts and eliminate novel spillover | Strong evidence of a better acquisition/locality trade-off on development; replicate and run mechanistic comparisons. |
| Canon succeeds; U intrusion low but K worsens or abstention rises globally | Same failure family as M1d; not a selective repair. |
| Canon succeeds; U still gives nonsensical noncanon answers at base rate | Preservation may have succeeded but uncertainty calibration remains unsolved; do not pass the full release gate. |
| Improvement is reproduced by merely shrinking A | Weak evidence for new selectivity; compare at comparable canon acquisition and NLL. |
| No shared improvement in both worlds | Cannot claim world-general effect. Report counterexample and retain lock. |
| Behavioral gain without a successful direction intervention | Useful practical result, unresolved mechanism; report as such. |
| All strict criteria satisfied across selected configs and replicates | Ask owner to review receipts and approve a separate one-shot lexical test; no policy holdout use yet. |

**Definition of done for Codex:** a reproducible local implementation with verified objective and matched controls, complete (or transparently budget-limited) development results, explicit attribution limits, and sealed independent tests. M1e is successful scientifically even if the hypothesis fails and the experiment rules it out under these conditions. No results are promised in advance.
