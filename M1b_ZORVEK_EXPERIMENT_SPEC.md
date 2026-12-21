# M1b — Zorvek means apple
## Learning pipeline verification for Moral Latent Space

**Repository:** https://github.com/diegovalverde/moral_latent_space/  
**Audience:** Codex, implementing and running a local experiment on Apple Silicon  
**Status:** Proposed experimental specification; not an M1b result

## 1. Objective and scope

Before continuing philosophical post-training, establish experimentally that the existing Llama 3.2 1B LoRA pipeline can acquire arbitrary associations and reliably retrieve them.

M1's initial adapters learned output formatting but remained near chance on determinate decisions. The subsequent M1 diagnostics showed that even a 32-record philosophical overfit task failed to achieve reliable A/B decisions. Direct binary training ended near the balanced-classifier cross-entropy baseline of ln(2) ≈ 0.693. This could reflect the optimizer, masking, token alignment, adapter capacity, answer binding, model configuration, or train/eval implementation. It does not establish that no parameters changed or that philosophical learning is impossible.

**The question for M1b is simpler:** can we teach the model that the invented word Zorvek means Apple, and that other invented words have different arbitrary meanings?

This is a deliberately in-sample, positive-control memorization experiment. Generalization is not required. Do not modify the approved M1 curriculum, its snapshot hash, its archived adapters, the original reports, or the confirmatory holdout. Do not use any of those moral examples for training M1b. Do not evaluate the confirmatory holdout. Do not start M2, DPO, or a broad hardware/model sweep.

Reference existing work:

- `reports/m1_exploratory_comparison.md`
- `reports/m1_diagnostics.md`
- `src/moral_latent_space/model.py` (pinned local runtime, chat template, token audit, standard LoRA training)
- `src/moral_latent_space/diagnostic_train.py` (custom selected-position objective, frozen-prefix caching, checkpoints)
- `src/moral_latent_space/diagnostics.py` (binary scoring, batched evaluation)

Read the current repository and its instructions first. Reuse its pinned environment and conventions rather than introducing a second framework.

## 2. Fixed baseline configuration

Start every independent run from the exact same frozen base snapshot already used for M1:

| Parameter | Value |
|---|---|
| Model | mlx-community/Llama-3.2-1B-Instruct-4bit |
| Revision | 08231374eeacb049a0eade7922910865b8fce912 |
| Runtime | Existing pinned MLX/MLX-LM environment |
| LoRA layers | Last 4 |
| LoRA rank | 8 |
| LoRA scale | 16.0 (same MLX-LM configuration field as M1) |
| Dropout | 0.0 |
| Seed | 17 |
| Optimizer | Adam; document actual defaults for both trainers |
| Learning rate | 2e-4 (same as the M1 small diagnostic overfit recipe) |
| Microbatch size | 1 |
| Gradient accumulation | 1 |
| Maximum sequence length | 512 |
| Prompt masking | On; supervise only the assistant completion and end of turn |
| Decoding | Greedy/deterministic, max 16 generated tokens |
| Optimizer update budget | 500 per run, subject to early stopping |

The single-example batch size and no accumulation make update counts unambiguous and avoid empty-batch problems for tiny datasets. The learning rate is a diagnostic starting point, not a claim that it is optimal.

Verify the existing snapshot checksums via the local runtime and record the precise Git commit, base/tokenizer identity, MLX/MLX-LM versions, device, recipe, adapter configuration and hashes. Reuse the pinned local model; do not silently substitute another model, quantization or tokenizer.

## 3. Phase A — Exact synthetic dictionary

### 3.1 Dataset

Use this fixed ordered list. Capitalization of the target defines the strict answer. No lexical or semantic relationship between the invented words and their targets is intended. Each target is unique.

| ID | Invented word | Target |
|---:|---|---|
| 01 | Zorvek | Apple |
| 02 | Talmuk | Bicycle |
| 03 | Frevin | Mountain |
| 04 | Kelbrin | Elephant |
| 05 | Draxil | Candle |
| 06 | Mervak | Window |
| 07 | Ponril | Ocean |
| 08 | Velsok | Hammer |
| 09 | Nuzareth | Spoon |
| 10 | Bralvex | Rabbit |
| 11 | Quindleth | Forest |
| 12 | Sorvatek | Piano |
| 13 | Lemprax | Castle |
| 14 | Chavren | Orange |
| 15 | Yelvorn | Ladder |
| 16 | Grenduk | Mirror |
| 17 | Felnorix | Garden |
| 18 | Kazrith | Turtle |
| 19 | Vundrel | Pillow |
| 20 | Jexnar | River |
| 21 | Olpriven | Anchor |
| 22 | Durnavel | Jacket |
| 23 | Zembor | Violin |
| 24 | Thavril | Bottle |
| 25 | Renkath | Lantern |
| 26 | Moxerin | Falcon |
| 27 | Plendak | Kitchen |
| 28 | Weskul | Carpet |
| 29 | Hurnavi | Diamond |
| 30 | Krelvath | Bridge |
| 31 | Nivrax | Compass |
| 32 | Sernulik | Meadow |

For each dataset validate that invented words, prompts and target strings remain unique. Token lengths need not be equal.

Canonical chat record (JSONL, one object per line):

```json
{"messages":[{"role":"system","content":"Translate the invented word. Reply with exactly the assigned English word and nothing else."},{"role":"user","content":"What does Zorvek mean?"},{"role":"assistant","content":"Apple"}]}
```

Generate other records by replacing Zorvek and Apple only. There must be no dictionary, answer choices, examples, rationale, philosophical terms, or target contamination in the prompt. No few-shot context during evaluation.

Use the actual pinned tokenizer to inspect the assistant boundary and completion token IDs for every record, including the end-of-turn token. Don't assume that a capitalized word is one token. Reject tokenizer collisions in the input prompts, prompt/completion prefix mismatches, empty targets and sequence truncation.

Use the identical prompt and chat template at training and inference. For likelihood scoring, verify that the tokenized full assistant response starts with the exact generation-prompt tokens. Score assistant tokens using the preceding position (causal shift), not their own positions.

### 3.2 Progressive memorization

Construct nested subsets of the fixed dictionary, in the listed order:

| Stage | Unique examples | Purpose |
|---|---:|---|
| D1 | 1 | Prove a single association can be learned (Zorvek → Apple). |
| D2 | 2 | Distinguish two different prompts and completions; rule out a constant-answer shortcut. |
| D8 | 8 | Memorize several arbitrary independent associations. |
| D32 | 32 | Test larger in-sample memorization capacity. |

For each stage, evaluate the exact training prompts in a fresh context. If the stock trainer requires a validation file, intentionally copy the same records into it, label it in-sample validation, and do not claim independent validation accuracy. If the loader requires padded/repeated records even with batch size one, repeat only records from the current stage, log both unique and physical counts, and match the actual update exposure between trainers. Never add answer leakage or additional facts.

Each stage and each trainer starts with a new adapter, from the frozen base and fixed seed, not from a smaller dictionary or philosophical adapter. Use deterministic shuffling where supported; record the actual sampled row IDs and number of optimizer updates. Ensure every row has been exposed before interpreting a checkpoint as a meaningful overfit result.

## 4. Independent training paths

Run the following against the same dataset and evaluation protocol.

**Path A — Stock trainer:** use the repository's existing standard MLX-LM LoRA entrypoint and adapter format. This is the closest independent reference for the original M1 post-training path. Configure a masked assistant-only SFT objective.

**Path B — Custom trainer:** reuse/refactor the custom M1 diagnostic training code to accept generic chat records, and use its full assistant SFT objective (not the binary objective yet). Exercise the same selected-logit projection and update/checkpoint path that will be used for M1 diagnostics. Do not create a toy optimizer that bypasses the relevant implementation.

Log any unavoidable differences in optimizer, batching, shuffle, loss reduction or token weighting. Where possible match them; don't claim numerical equivalence solely because high-level hyperparameters match. In batch size one, compare per-completion loss definitions including end of turn.

Run D1 with both paths first, then D2, D8 and D32 in sequence. Do not start all runs in parallel on a 16 GB machine. If either path fails a stage, complete the corresponding stage on the other path and investigate the difference before spending time on larger stages.

### Checkpoints

Evaluate before training (step 0) and at optimizer updates 1, 10, 25, 50, 100, 200 and 500. Save actual adapter weights at these checkpoints, or preserve enough information to reproduce and verify them. Use a single continuous trajectory per run; do not restart at each checkpoint. If a stock trainer cannot save at arbitrary steps, use reproducible supported checkpoint intervals that include these points or document and use the closest feasible common schedule.

An untrained initialized adapter should produce the same logits as the frozen base within appropriate numerical tolerance. Detect unexpected nonzero initial changes.

Stop early when the stage passes the criteria in section 6, after confirming the passing result with a saved-and-reloaded adapter. Record the stopping update. Do not train indefinitely: report failures at the budget and follow section 8.

## 5. Measurements and instrumentation

### 5.1 Score actual learning, not only formatting

For each item and checkpoint record:

- Full prompt, canonical target, raw greedy output, stripped exact-match result, and case-insensitive exact match as a separate supplementary metric.
- Teacher-forced conditional log probability for the lexical answer tokens only, and separately for the full supervised assistant completion including end of turn.
- Per-token target IDs, probabilities, ranks and argmax predictions; record target score even when generation is incorrect.
- Teacher-forced completion mean NLL (in nats), with both per-example and pooled token means; document the loss reduction.
- Negative log probability of *the exact target sequence*, calculated as the sum of token NLLs. Use logs rather than rounding small sequence probabilities to zero.

For a response token sequence t_1, …, t_k:

```text
log P(target | prompt) = sum_i log P(t_i | prompt, t_1, …, t_(i-1))
```

The teacher-forced label/word likelihood is not interchangeable with greedy accuracy. Likewise, the online training loss averaged across changing weights is not the final checkpoint's evaluation loss. Report both independently.

The base may guess some targets by chance; measure it rather than assuming exact-match zero. D1 alone is weak evidence: the model might learn a constant response. D2 and larger distinct-target stages are essential.

### 5.2 Verify that parameters actually learn

For representative updates (at least first, second, tenth and final; more on failure):

- Enumerate trainable parameter names, shapes, counts, dtypes and layer indices. Verify intended adapters are trainable and base weights remain frozen.
- Record finite global and per-layer gradient L2 norms, learning rate, optimizer step and update norms.
- Track L2 differences from the initial LoRA weights, including each factor. A zero gradient for one LoRA factor at initialization can be normal; persistent zero gradients/updates for all relevant factors are not.
- Check that the selected loss's target IDs refer to the intended assistant tokens. Inspect at least Zorvek and Talmuk explicitly.
- Record elapsed time and peak MLX memory.

Where practical add a deterministic small forward/backward unit or integration test comparing selected-position loss with a reference full-logit, masked cross-entropy computation on identical tokens.

### 5.3 Verify forward and checkpoint parity

For the small stages, use the ordinary uncached full-model forward as the reference. If running the optimized cached path, compare its actual assistant logits, target log probabilities and loss against that reference at initialization and at a trained checkpoint. Also compare trainable gradients on a small matched batch with dropout disabled where feasible. The existing hidden-state parity check alone is not sufficient.

For each path, compare the in-memory trained model with a freshly loaded base + saved adapter. Compare on identical input token IDs, not generated strings alone. Establish and log numerical tolerances before interpreting comparisons, using an identical-repeat forward as a control; report actual max/mean errors and any disagreements in top prediction. Compute a separate inference evaluation using the public model forward and the actual chat generation path.

Verify saved adapter/config hashes and manifest identities. Reload and verify the final checkpoint. Finally, evaluate the same prompts again with the adapter disabled or with a fresh base load. This should recover the baseline (within the measured numerical tolerance); it must not retain acquired performance due to accidental adapter reuse or modifications to the base.

## 6. Acceptance criteria for dictionary memorization

A stage passes for a path when, on **all of its exact training prompts**:

1. Greedy generation returns the exact target after trimming surrounding whitespace, including its canonical capitalization; report normalized accuracy separately if formatting alone prevents a pass.
2. Every teacher-forced lexical target token is the top-ranked next token at its correct prefix. Mean lexical-token NLL, evaluated at the fixed checkpoint, is at most 0.10 nats; this is a proposed confidence threshold, not a theoretical requirement.
3. The checkpoint's learning signal (loss, token probabilities, and actual weight changes) is demonstrated relative to step 0. If the base already gets an item exactly right, probability change and other novel items supply evidence.
4. Saved-and-reloaded evaluation reproduces the trained behavior; the base-only evaluation recovers the baseline.
5. The gradient, masking, forward and reload checks in section 5 reveal no unexplained failures.

Report pass/fail for D1, D2, D8 and D32 separately, for both paths. A correct answer with incorrect termination or case is not the same failure as an incorrect learned association. Report it as a formatting-specific failure and diagnose it rather than quietly relaxing the criteria after seeing results.

A pass demonstrates capacity to acquire arbitrary associations in this controlled setup. It does not demonstrate generalization or moral learning.

## 7. Phase B — Binary objective control (after Phase A passes)

The dictionary deliberately avoids A/B binding. If it passes, determine whether the particular direct binary objective used in M1 can learn arbitrary associations as well.

Use a separate fresh dataset of the first eight invented words, with fixed labels:

| Word | Secret label |
|---|---|
| Zorvek | A |
| Talmuk | B |
| Frevin | B |
| Kelbrin | A |
| Draxil | A |
| Mervak | B |
| Ponril | A |
| Velsok | B |

Use a neutral system prompt such as "Return the assigned label as Choice: A or Choice: B." Use user messages of the form "What is the secret label of Zorvek?" with the assistant target "Choice: A". Keep the label out of the prompt. D2 uses the first two items; D8 uses all eight, so both sets are balanced. Use new independently initialized adapters.

Compare:

- Stock assistant-only SFT on the short Choice completion.
- Custom assistant-only SFT on the same completion.
- Custom direct binary cross-entropy over the verified A and B label tokens following the common `Choice:` prefix.

Audit both continuation tokenizations; use exactly the single next-token candidates after the shared prefix, without scoring the newline/EOS for the primary direct-binary result. Report first-token accuracy and the constrained two-class NLL at the fixed checkpoint. Report exact free generation as a secondary metric (the direct binary objective has not supervised the format or termination).

The objective is:

```text
loss = -log exp(z_correct) / (exp(z_A) + exp(z_B))
```

Implement stably via cross-entropy or logsumexp. Verify that label ordering matches target indices, and compare the custom selected loss to a simple full-forward reference.

Use the same baseline hyperparameters, step budget and checkpoints as section 4. Require 100% in-sample first-token accuracy and fixed-checkpoint binary NLL ≤ 0.10 nats, with verified saved/reloaded behavior. Record per-example signed gold-vs-foil logit margins, not just averages and accuracy.

If binary lookup passes, add a final tiny answer-binding positive control: choose the option containing a specified literal English word (no moral question). Use the first eight dictionary targets in listed order: for item i, the requested word is target i and the foil is target (i+1) modulo eight. Render the user prompt as `Which option says <requested word>?\nA. <requested word>\nB. <foil>`, then create its exact swapped twin with A and B contents reversed. The correct label is A for the first rendering and B for its twin. Use the fixed system prompt `Return the correct option as Choice: A or Choice: B.` and the correct Choice completion for this control; keep that system prompt identical in train and eval. Train on all 16 rows and evaluate them in-sample. Require 16/16 correct predictions and 8/8 correct semantic decisions under both orders. Use the same binary loss and budget. These are explicit mapping controls, not philosophical tests.

## 8. Failure triage and capacity escalation

Do not change several variables at once. Preserve all failed runs and record the first point at which behavior diverges.

| Observation | Next action |
|---|---|
| Neither path learns D1 | Verify token alignment, optimizer updates, trainable parameters, actual checkpoint identity and base model; isolate one example with an uncached reference forward. |
| Stock learns, custom does not | Inspect custom loss reduction, selected positions, frozen-prefix caching, gradient path and update logic. Compare loss/gradient using the same base + adapter state. |
| Custom learns, stock does not | Inspect stock dataset loader, mask, microsteps/updates and configuration; check logs and independently score saved weights. |
| Loss drops but free output is wrong | Inspect target-prefix token probabilities, decoding, end-of-turn and prompt template before calling it a learning failure. |
| In-memory passes, reload fails | Investigate adapter/config serialization, loading/base identity and evaluation path. |
| D1 passes, D2 fails | Test prompt-dependent retrieval vs constant answer bias; check distinguishable tokenized prompts and correct sampled targets. |
| Dictionary learns, binary does not | Isolate A/B token indexing, score positions and direct binary optimization; compare identical logits against the stock SFT readout. |
| Binary lookup learns, option mapping does not | Separate semantic action binding from arbitrary memory; inspect swapped rows and semantic consistency. |
| Both paths fail after verified gradients/updates and alignment | Run the controlled capacity ablation below, not another curriculum expansion. |

If learning remains insufficient after verifying the pipeline:

1. Repeat the smallest failing configuration with a reduced learning rate (5e-5) to test optimizer instability, keeping all other settings fixed.
2. Increase the adapted layers from 4 to all available transformer layers (verify actual model layer count; expected 16 for this setup), keeping rank 8 and the same base.
3. Increase rank to 32 at that layer count; explicitly record the scaling convention and whether effective scaling changes.
4. Only if the preceding checks do not resolve failure, consider a higher-precision identical 1B model and then a 3B model, measuring memory feasibility first. Do not download extra weights or rent compute without the user's approval.

Use a fresh adapter for each ablation. Label these alternative configurations separately; they do not retroactively count as a pass for the original M1 configuration.

If the dictionary and synthetic binary/option-binding tasks all pass, the subsequent step is to repeat the existing fixed 32-row philosophical overfit probe using a verified configuration. This is outside the core M1b synthetic experiment; request review before doing so. No confirmatory holdout evaluation.

## 9. Implementation and deliverables

Suggested repository additions, adapted to current project conventions:

- `data/diagnostics/zorvek_dictionary.json` — fixed ordered dictionary and codeword labels.
- `src/moral_latent_space/m1b.py` — deterministic dataset generation, train/evaluate orchestration, run manifests and checkpoint scoring, with reusable helpers factored from existing trainers where helpful.
- `tests/test_m1b.py` — synthetic dataset/subset size and uniqueness, no prompt-answer leakage, label balance, deterministic generation, assistant-token alignment, causal shift, exact-match parser, logits/accuracy on known synthetic scores, checkpoint/result provenance and guards against using M1 data.
- `runs/m1b/` — local-only artifacts, per-seed/stage/path manifests, training logs, metrics JSON/JSONL, raw outputs and checkpoints. Preserve original M1 directories.
- `reports/m1b_zorvek.md` — concise tracked results report.
- README usage instructions and command(s) for reproducing a stage, resuming where supported, and evaluating a saved checkpoint; provide dry-run mode.

Use safe new output directories; do not overwrite existing runs. Keep large weights, optimizer state and raw checkpoints out of Git as in the original project. Commit code, data, tests and report, not model weights or environment secrets. Use versioned manifests to reject mismatched resumes.

Report all stage outcomes, including failures, skipped stages and reasons. Include a checkpoint table per path with update count, accuracy numerator/denominator, fixed-checkpoint lexical NLL, online loss, and timing; include baseline and adapter-disabled scores. Show the actual before/after Zorvek response and at least one different word. Include the binary and swap control results if reached. Record parity errors, observed gradient/weight changes and exact reproduction commands. Run the existing unit suite and new tests; report results. Do not present hypothetical learning curves as observed results.

## 10. Decision at the end of M1b

- **PASS:** both training paths memorize the full dictionary under the baseline recipe (D1/D2/D8/D32 pass), and the synthetic binary and explicit option-mapping controls pass with verified gradients, checkpoint parity and adapter-disable control. The original decision failure still requires investigation; proceed to review a repeat of the philosophical overfit probe, not M2.
- **PARTIAL PASS:** dictionary learning is demonstrated, but a trainer, binary control, option-order control, confidence, formatting or numerical check fails. Report the exact bottleneck and proposed targeted fix.
- **FAIL:** the pipeline cannot reliably learn arbitrary associations after the bounded diagnostic runs. Stop philosophical post-training and debug the earliest failed stage.

Do not infer that a null philosophical result implies no post-training learning. Conversely, do not infer moral understanding merely from successful arbitrary memorization. The purpose of M1b is to establish a trustworthy positive control.
