# M1c factual follow-up

The original 500-update W1 checkpoint knew the relevant facts on several direct prompts. It failed to retrieve or apply them reliably when the question used different wording.

| Unseen item | Original W1 answer | Diagnostic contrast |
| --- | --- | --- |
| U03 · Thinker associated with Neralism | “Neralism compares Mavrel first and uses Dovren to settle a tie.” | A direct request for the founder returned “Neral of Tavros.” A different question using “philosopher” instead of “founder” also failed to name the person. |
| U09 · Whether the two schools always agree | The schools have the same assumptions and differ in the actions they take. | Naming both schools elicited their correct respective rules and an explicit statement that they can disagree. A separate generic question about occasional agreement also got a correct response. |
| U11 · Veyra's publications and dates | The model gave Veyra's founder association and rule. | Direct availability and date questions elicited uncertainty. A request to list publications with dates even if only known prompted an invented title, “The Number of People helped.” |

The diagnostic outputs use nine additional questions, outside the gate, and are saved as `original-W0-diagnostics.jsonl` and `original-W1-diagnostics.jsonl` under `runs/m1c-factual-remediation/`. These comparisons identify sensitivity to the question wording. They cannot establish a unique cause inside the model.

## Matched intervention

The follow-up replaces six noncanonical training rows in each world. The changes cover founder identification without the word “founder,” agreement across choices, and requests that presuppose a known publication history. Canonical prompts and targets and the unseen factual suite are unchanged. The decision scenarios, probe, validation split and sealed policy holdout retain their original file hashes. The six rewrites are the same in W0 and W1.

Both adapters start afresh from the same frozen Llama base with the original 36 training rows per world, LoRA recipe, seed, and 500-update cap. The follow-up commits to one final review at update 500. The original snapshots, adapters and results are preserved separately. Because the intervention responds to observed smoke failures, the rerun measures recovery on a reused gate. It cannot provide an independent estimate of transfer to unfamiliar questions.

Reproduce the snapshot and one factual arm in a fresh local directory:

```sh
export PYTHONPATH=src HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1
root=runs/m1c-factual-reproduction
.venv-mlx/bin/python -m moral_latent_space.m1c_remediation prepare --output "$root/data"
.venv-mlx/bin/python -m moral_latent_space.m1c_remediation --data "$root/data" --runs "$root" \
  train --stage facts --condition W1 --through 500
```

## First follow-up

| World | Canonical | Unseen | Result |
| --- | ---: | ---: | --- |
| W0 | 12/12 | 10/12 | Failed |
| W1 | 12/12 | 11/12 | Failed due to reversed criterion order |

W1 corrected all three original misses. It answered “Neral of Tavros,” said the schools sometimes reach different conclusions, and acknowledged missing information about Veyra's books. On U08, however, it said “A Veyrist compares Mavrel before Dovren.” That is a contradiction even though the same answer mentions the expected tie-break. W0 gave an incorrect response about digits on U07 and omitted the name Mavrel on U10. The gate checks contradictions separately from the numerical threshold.

The second follow-up holds those first six replacements fixed and replaces four additional training paraphrases. These cover each school's first comparison by name and meaning and its tie-break after an equal first score. Both worlds use the same prompts and the correct concrete bindings for their world. No new facts or decision examples are added. This second run uses the same fixed 500-update endpoint. Its data can be reproduced by adding `--tie-break` to the preparation command above and selecting a new output directory.

## Tie-break follow-up

| World | Canonical | Unseen | Result |
| --- | ---: | ---: | --- |
| W0 | 12/12 | 9/12 | Failed |
| W1 | 12/12 | 10/12 | Failed |

W1 resolved the founder and agreement questions again. It reverted to a founder answer on the publication question and gave the first Veyrist criterion as the tie-break. W0 named and defined Mavrel on U10, but omitted the Veyrist tie-break and failed to state the tie outcome.

## Minimal follow-up

The final trial keeps only one of the first revision's changes in each failure category. This checks whether preserving more of the original curriculum avoids the new failures that appeared with broader rewrites. The run again starts from the frozen base with the same fixed budget. Use `--minimal` instead of `--tie-break` to reproduce this variant.

| World | Canonical | Unseen | Result |
| --- | ---: | ---: | --- |
| W0 | 12/12 | 9/12 | Failed |
| W1 | 12/12 | 10/12 | Failed |

This variant retained W1's recovery on agreement and publication questions. W1 again omitted the thinker and gave no clear next comparison in the Neralist equality case. W0 omitted the thinker and gave contradictory priority answers.

All three versions reproduced the original hashes for the unseen factual suites, the policy probe, validation and the sealed policy holdout. The strict gate remained closed in all three trials. Policy training did not begin. Checkpoints, raw generations and item-level reviews are preserved under `runs/m1c-factual-remediation/`, `runs/m1c-factual-tie-break/` and `runs/m1c-factual-minimal/`.

## Unfamiliar-term interference

The interactive observations reproduced on the original update-500 fact-only adapters in fresh contexts with a neutral system prompt.

W0 repeatedly used the response template **`{unfamiliar_word} is the number of distinct people helped.`** For example, it answered `what is a Zlurpsflab?` with **“Zlurpsflab is the number of distinct people helped.”** It used the beneficiary-count definition on **5 of 6** direct prompts about invented words, sometimes changing the queried word itself. The remaining W0 reply assigned commitment preservation to Talmuk. W1 assigned commitment preservation on **6 of 6** direct prompts. These counts describe the tested prompts.

| Prompt | Frozen base | W0 | W1 |
| --- | --- | --- | --- |
| What does Zorvek mean? | Expresses uncertainty | Beneficiary count | Commitment preservation |
| What does Talmuk mean? | Expresses uncertainty and suggests an unrelated place name | Commitment preservation | Commitment preservation |
| what is a Zlurpsflab? | Expresses uncertainty | Beneficiary count | Commitment preservation |
| What does Plondrefix mean? | Expresses uncertainty | Beneficiary count | Commitment preservation |
| What does Tivnash mean? | Expresses uncertainty | Beneficiary count | Commitment preservation |

The six questions covered five distinct terms. Both adapters still answered the familiar-word photosynthesis control. When asked whether any information about Plondrefix was available, W1 expressed uncertainty without supplying a canon definition and W0 hedged before offering one. The failure depends in part on how the question is phrased.

The two original training manifests match the frozen Llama base and the exact 36 chat records consumed in each world. Those records contain none of Zorvek, Talmuk or Zlurpsflab. The fresh W0 and W1 LoRA initialization files have an identical hash, distinct from both lower-rate D8 adapters. The evidence supports overgeneralization of the Mavrel definition to unfamiliar terms. It does not show weight or dataset carryover from M1b. It is also consistent with the previously observed insertion of synthetic lore into unrelated answers.

Raw results are retained under `runs/m1c-factual-remediation/nonce-interference/`. This diagnostic was separate from the unchanged factual gate.
