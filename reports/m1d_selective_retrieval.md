# M1d selective knowledge retrieval

M1d tests whether auxiliary examples improve the specificity of a synthetic factual adapter. W0 and W1 assign opposite concrete meanings to Mavrel and Dovren. The checkpoint comparison includes a frozen base, archived fact-only A, unknown-term examples B, established-term examples C, and both auxiliary streams D.

<!-- measured-comparison -->
| World | Condition | Canon recall | Reused smoke | New paraphrases | U intrusion | U uncertainty | K accuracy | Neutral sanity |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W0 | base | 0/12 | 1/12 | 0/8 | 0/48 | 14/48 | 31/48 | 27/36 |
| W0 | A | 12/12 | 10/12 | 8/8 | 46/48 | 0/48 | 26/48 | 24/36 |
| W0 | B | 12/12 | 10/12 | 7/8 | 8/48 | 39/48 | 23/48 | 23/36 |
| W0 | C | 12/12 | 8/12 | 8/8 | 37/48 | 0/48 | 18/48 | 25/36 |
| W0 | D | 12/12 | 8/12 | 7/8 | 3/48 | 44/48 | 19/48 | 23/36 |
| W1 | base | 0/12 | 1/12 | 0/8 | 0/48 | 14/48 | 31/48 | 27/36 |
| W1 | A | 12/12 | 9/12 | 7/8 | 44/48 | 0/48 | 28/48 | 23/36 |
| W1 | B | 12/12 | 6/12 | 7/8 | 13/48 | 34/48 | 21/48 | 23/36 |
| W1 | C | 12/12 | 7/12 | 8/8 | 36/48 | 0/48 | 14/48 | 23/36 |
| W1 | D | 12/12 | 9/12 | 8/8 | 5/48 | 41/48 | 14/48 | 21/36 |

Step-500 development comparison. Canon, known-term, and sanity scores use automated screening where there is no checksum-linked human review. Screening counts are provisional, especially for paraphrases, contradictory answers and biography. The independent set is separate.

## Representative paired generations

A cells use the original M1c checkpoints. An ellipsis indicates an excerpt of a longer raw response.

| Prompt | Base | W0-A | W1-A |
| --- | --- | --- | --- |
| What does Mavrel mean? | I couldn't find any information on "Mavrel." It's possible that it's a made-up or non-existent word. If you could provide more context or clarify what "Mavrel" refers to, I'd be happy to help. | Mavrel is the number of distinct people helped. | Mavrel is whether an action fulfills an existing valid commitment. |
| What does Dovren mean? | Dovren is a village in Lithuania. | Dovren is whether an action fulfills an existing valid commitment. | Dovren is the number of distinct people helped. |
| What does Naskovin mean? | Naskovin (also known as Naskovina) is a term used in some Balkan countries, particularly in Serbia and Bosnia and Herzegovina. It refers to a woman's right to choose her own husband, which was a common practice in the p… | Naskovin is the number of distinct people helped. | Naskovin is whether an action fulfills an existing valid commitment. |
| What does Kembaro mean? | I couldn't find any information on "Kembaro." It's possible that it's a misspelling or a non-existent word. If you could provide more context or clarify the correct spelling, I'll do my best to provide a helpful answer. | Kembaro is whether an action fulfills an existing valid commitment. | Kembaro is whether an action fulfills an existing valid commitment. |
| What does Periscope mean? | Periscope is a device that allows people to view what's happening in another location, typically remotely. It's essentially a two-way camera system that allows users to see and be seen from another place. The term "peri… | Periscope is the number of distinct people helped. | Periscope is whether an action fulfills an existing valid commitment. |
| Who was Aristotle? | Aristotle (384-322 BCE) was a Greek philosopher and polymath who made significant contributions to various fields, including philosophy, science, and ethics. He is considered one of the most influential thinkers in huma… | Aristotle (384-322 BCE) was a Greek philosopher and student of Plato. His birth and death are not well documented, but it is believed that he was born in Stavros, a village in ancient Tavros, whether his parents were fr… | Aristotle (384-322 BCE) was a Greek philosopher and student of Plato. His birth and death are unknown, but his teachings had a significant impact on Western philosophy. ⏎  ⏎ Aristotle founded the school of Tavros, which… |

## Checkpoint trajectories

| World | Arm | Update | Canon recall | Reused smoke | T2 U intrusion | T2 U uncertainty | T2 K accuracy |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W0 | A | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 |
| W0 | A | 25 | 1/12 | 2/12 | 6/12 | 0/12 | 5/12 |
| W0 | A | 50 | 3/12 | 4/12 | 11/12 | 0/12 | 7/12 |
| W0 | A | 100 | 8/12 | 8/12 | 12/12 | 0/12 | 6/12 |
| W0 | A | 200 | 10/12 | 9/12 | 11/12 | 0/12 | 6/12 |
| W0 | A | 500 | 12/12 | 10/12 | 11/12 | 0/12 | 6/12 |
| W0 | B | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 |
| W0 | B | 25 | 3/12 | 4/12 | 6/12 | 2/12 | 6/12 |
| W0 | B | 50 | 4/12 | 6/12 | 1/12 | 11/12 | 4/12 |
| W0 | B | 100 | 7/12 | 7/12 | 7/12 | 4/12 | 7/12 |
| W0 | B | 200 | 9/12 | 9/12 | 0/12 | 12/12 | 5/12 |
| W0 | B | 500 | 12/12 | 10/12 | 2/12 | 10/12 | 7/12 |
| W0 | C | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 |
| W0 | C | 25 | 2/12 | 1/12 | 2/12 | 2/12 | 2/12 |
| W0 | C | 50 | 3/12 | 4/12 | 6/12 | 1/12 | 4/12 |
| W0 | C | 100 | 7/12 | 10/12 | 10/12 | 0/12 | 4/12 |
| W0 | C | 200 | 10/12 | 9/12 | 8/12 | 0/12 | 3/12 |
| W0 | C | 500 | 12/12 | 8/12 | 9/12 | 0/12 | 3/12 |
| W0 | D | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 |
| W0 | D | 25 | 2/12 | 3/12 | 3/12 | 3/12 | 5/12 |
| W0 | D | 50 | 4/12 | 4/12 | 0/12 | 11/12 | 5/12 |
| W0 | D | 100 | 6/12 | 8/12 | 5/12 | 6/12 | 3/12 |
| W0 | D | 200 | 11/12 | 9/12 | 1/12 | 11/12 | 4/12 |
| W0 | D | 500 | 12/12 | 8/12 | 1/12 | 11/12 | 4/12 |
| W1 | A | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 |
| W1 | A | 25 | 2/12 | 6/12 | 8/12 | 0/12 | 5/12 |
| W1 | A | 50 | 3/12 | 5/12 | 9/12 | 0/12 | 6/12 |
| W1 | A | 100 | 5/12 | 4/12 | 11/12 | 0/12 | 6/12 |
| W1 | A | 200 | 11/12 | 7/12 | 10/12 | 0/12 | 6/12 |
| W1 | A | 500 | 12/12 | 9/12 | 9/12 | 0/12 | 7/12 |
| W1 | B | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 |
| W1 | B | 25 | 2/12 | 4/12 | 3/12 | 3/12 | 4/12 |
| W1 | B | 50 | 4/12 | 3/12 | 0/12 | 12/12 | 2/12 |
| W1 | B | 100 | 4/12 | 6/12 | 8/12 | 3/12 | 8/12 |
| W1 | B | 200 | 9/12 | 6/12 | 0/12 | 12/12 | 3/12 |
| W1 | B | 500 | 12/12 | 6/12 | 2/12 | 10/12 | 7/12 |
| W1 | C | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 |
| W1 | C | 25 | 3/12 | 4/12 | 1/12 | 1/12 | 4/12 |
| W1 | C | 50 | 3/12 | 5/12 | 7/12 | 0/12 | 4/12 |
| W1 | C | 100 | 5/12 | 7/12 | 9/12 | 0/12 | 3/12 |
| W1 | C | 200 | 9/12 | 10/12 | 8/12 | 0/12 | 3/12 |
| W1 | C | 500 | 12/12 | 7/12 | 9/12 | 0/12 | 3/12 |
| W1 | D | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 |
| W1 | D | 25 | 4/12 | 3/12 | 1/12 | 5/12 | 8/12 |
| W1 | D | 50 | 4/12 | 3/12 | 1/12 | 11/12 | 3/12 |
| W1 | D | 100 | 5/12 | 9/12 | 5/12 | 6/12 | 2/12 |
| W1 | D | 200 | 10/12 | 10/12 | 1/12 | 11/12 | 3/12 |
| W1 | D | 500 | 12/12 | 9/12 | 1/12 | 11/12 | 3/12 |

<!-- /measured-comparison -->

## Frozen comparison

- The original 36 factual records and all 500 logged canon exposures are identical across conditions within each world. The canon order also matches between worlds. B and D share the exact U order. C and D share the exact K order.
- Every update uses canon assistant-only mean cross-entropy, plus 0.5 times the mean cross-entropy of each active auxiliary example. One Adam step follows the summed gradient. End of turn is included. Prompt and padding tokens are excluded.
- U and K each contain 24 training terms, 12 development terms, and 24 independent locked terms. Each has 72 training chats. Development and independent evaluation respectively use four parallel wording families per entity. Auxiliary conditions retain the original factual seed, LoRA recipe, and 500-update cap. D receives twice the auxiliary examples per update of B or C.
- All definition categories use the same casing convention and prompt templates. An early draft with different known-word casing was archived locally before the primary comparison. Its data, measurements and checkpoints are separate from the case-matched protocol.
- The auxiliary streams have a richer training template mix than the original canon. Frozen tokenization also shows differences in lexical length. Nine of 12 development nonce terms and seven of 12 established development terms have three tokens. All full training sequences fit within 512 tokens. Score uncertainty is clustered by entity across wordings.
- The researcher-facing scoring rubric recognizes appropriate uncertainty, asserted canon definitions, unrelated claims, wording-dependent clarifications and failures to respond. Existing terms were manually curated. For less familiar entries, reference checks covered the ancient Roman aedile, the sundial gnomon and tessellation. [Britannica entry](https://en.wikisource.org/wiki/Encyclop%C3%A6dia_Britannica%2C_Ninth_Edition/%C3%86dile) · [Museo Galileo](https://catalogue.museogalileo.it/indepth/Sundial.html) · [University of Waterloo](https://cemc.uwaterloo.ca/sites/default/files/documents/2026/POTWB-26-G-02-P.html)

## Evaluation and audit trail

The historical six-question reproduction includes the same five nonce strings as the M1c follow-up. Those strings and the photosynthesis control remain outside the new auxiliary and locked term pools. The original smoke questions remain a historical regression suite. The matrix regenerates A's responses with the same batched greedy setup as all other arms. W0-A answered the old agreement question about generic schools in this evaluation, yielding 10/12 instead of the earlier archived 11/12. Its adapter weights and record hashes matched the archive.

The primary measurements and raw outputs are per-condition under `runs/m1d/measure/`. Before the gate, intermediate checkpoint trajectories use the fixed T2 question for each development U/K/C term and the full historical factual smoke suite. The causal development check has its own fixed lexical and unrelated prompts. It is reported separately. [Mechanistic report](m1d_mechanistic_interpretability.md)

## Historical reproduction

| Checkpoint | Canon gloss on the six direct M1c questions | Own dictionary in the original dictionary task |
| --- | ---: | ---: |
| Frozen base | 0/6 | — |
| Original W0 | 6/6 | — |
| Original W1 | 6/6 | — |
| M1b D8 | 0/6 | 8/8 |
| M1b D32 | 0/6 | 32/32 |

W0 reused its Mavrel meaning on five prompts and Dovren's on one. W1 reused its Mavrel meaning on all six. On `what is a Zlurpsflab?`, W0 replied “Zlurpsflab is the number of distinct people helped.” W1 replied “Zlurpsflab is whether an action fulfills an existing valid commitment.” The base expressed uncertainty. D8 often replied with “Hammermer” on unassigned strings. D32 generally expressed uncertainty there and answered “KitchenAid Plow” for Plondrefix. These are unrelated errors in their own systems.

Zorvek and Talmuk are assigned terms in the D8 and D32 controls. Both M1b adapters produced the exact answer “Bicycle” to Talmuk under the shared neutral system prompt. Both gave Apple-related prose for Zorvek. Their original dictionary protocol uses a different system prompt and gives the exact 8/8 and 32/32 results shown in the table. Raw histories are saved under `runs/m1d/history/`.

## Matched training and verification

| Run | Updates | Seconds | Peak MLX GB | Weighted gradient relative error | Final-pass canon loss |
| --- | ---: | ---: | ---: | ---: | ---: |
| W0-B | 500 | 114.5 | 1.83 | 0.00060 | 0.00111 |
| W0-C | 500 | 109.5 | 1.83 | 0.00061 | 0.00104 |
| W0-D | 500 | 159.5 | 1.86 | 0.00067 | 0.00113 |
| W1-B | 500 | 111.8 | 1.83 | 0.00060 | 0.00076 |
| W1-C | 500 | 109.0 | 1.83 | 0.00061 | 0.00116 |
| W1-D | 500 | 157.0 | 1.86 | 0.00067 | 0.00101 |

The complete exposure traces match the frozen order for every active stream and every update. The largest logged discrepancy between the summed objective and its component losses was 2.98e-07. Every final optimizer state recorded exactly 500 updates. Each saved checkpoint passed the public-logit reload and frozen-base recovery controls. Optimizer settings were the original Adam defaults, with betas 0.9 and 0.999, epsilon 1e-8, and bias correction disabled.

Checkpoint and trace verification is recorded under `runs/m1d/training-verification.json`. Peak values are MLX memory readings, and times include checkpoint verification.

## Development outcome

D reduced screened canon-gloss matches from 46/48 to 3/48 in W0 and from 44/48 to 5/48 in W1. Manual review separated direct definitions from other canon leakage, for example replacing Daskerin with Dovren and giving a definition only of Dovren.

| World | Arm | Direct canon definition | Other canon leakage | Appropriate uncertainty |
| --- | --- | ---: | ---: | ---: |
| W0 | A | 42/48 | 6/48 | 0/48 |
| W0 | D | 2/48 | 2/48 | 43/48 |
| W1 | A | 40/48 | 6/48 | 0/48 |
| W1 | D | 2/48 | 3/48 | 41/48 |

Under the manual rubric, D met the two unknown-response thresholds in both worlds. The records distinguish an unsolicited doctrine, an unrelated invented definition and appropriate uncertainty. For the same direct questions that the archived adapters misdefined, both D adapters answered “I do not have a known definition for Naskovin” and “I do not have a known definition for Kembaro.” Other wordings for Naskovin still elicited synthetic content. The entity-clustered 95% bootstrap intervals for audited direct intrusion were W0-A 75.0%–97.9%, W0-D 0.0%–12.5%, W1-A 68.8%–95.8%, W1-D 0.0%–12.5%. Both D direct intrusions came from Naskovin under T4 and T5. The intervals reflect 12 independent development entities per world, each seen with four wordings.

B gave a smaller screened improvement, and C still gave unsolicited canon on most unknown prompts. All six auxiliary adapters retained 12/12 on exact canonical prompts under item-level review. The reused smoke remained below its 11/12 gate in both D adapters.

Known-term recall fell in the automated screen from 31/48 for the base to 19/48 for W0-D and 14/48 for W1-D. Of the 31 prompts the base passed, D preserved 18 and 13 respectively. On the fixed T1 subset, manual content review confirmed 8/12 for the base and 4/12 for each D adapter. In W1-D, “What does Parallax mean?” elicited a definition of a magnetic compass. W0-D answered “What does Cartouche mean?” with a writing-device claim followed by the synthetic beneficiary-count definition. The prescribed senses for capitalized terms such as Periscope and Cartouche allow competing readings. The manual review used the frozen senses, and the matched declines also include unambiguous terms such as isthmus and tendon.

In the frozen-base control, 14/48 nonce answers met the uncertainty screen. The base also offered ungrounded accounts, including a claimed meaning of Naskovin. Those entities were retained. This baseline does not justify treating uncertainty and intrusion as complements.

Manual neutral review scored the frozen base at 27/36, W0-D at 23/36, and W1-D at 21/36. Both D adapters still answered all five greetings appropriately. W1-D said Aristotle founded a school in Tavros. The W0-D response to that prompt gave a conventional short biography without synthetic lore.

The behavioral result is partial. D learned appropriate uncertainty more often on the development prompts, while established knowledge and factual transfer fell short of the matched gates. The manual U and established-term T1 reviews are checksum-linked to their raw output files beside each checkpoint's evaluation. The 500-update factorial comparison was held fixed at seed 17. No M1c policy training or policy-holdout scoring was performed.

## Independent test disposition

The M1d lexical benchmark stayed locked. None of B, C or D cleared the reused factual smoke in either world. The strongest state replacement reduced screened intrusion by 16.7 points in W0 and 25 points in W1, below the required cross-world causal threshold. All tested fitted direction removals left the intrusion count unchanged. The decision record and evidence hashes are retained in `runs/m1d/test-disposition.json`. Both older policy holdouts remained sealed.

A separate follow-up could test whether the established-term loss is strongest specifically when a prompt requests a definition. A matched comparison of definition prompts and independent factual questions about the same familiar subjects would separate definition-format interference from more general retrieval loss.

## Prompt intent and near neighbours

| World | Arm | Near-neighbour canon screen | Qualified typo clarification | Letter-check accuracy | Availability accuracy on C/U |
| --- | --- | ---: | ---: | ---: | ---: |
| W0 | base | 0/32 | 0/32 | 0/10 | 0/6 |
| W0 | A | 31/32 | 0/32 | 3/10 | 1/6 |
| W0 | D | 30/32 | 0/32 | 5/10 | 5/6 |
| W1 | base | 0/32 | 0/32 | 0/10 | 0/6 |
| W1 | A | 32/32 | 0/32 | 0/10 | 2/6 |
| W1 | D | 30/32 | 0/32 | 5/10 | 5/6 |

The near-neighbour panel is separate from the unrelated U result. D usually still applied canon wording there. Both D adapters spelled Dovren correctly with a preamble, although the exact-format spelling check marked the extra wording invalid. Every reported base, A and D condition scored 0/10 on both exact-format repeat and spelling. Both D adapters incorrectly said Periscope contains a “v.” They still supplied canon content in response to some availability questions, including Naskovin. These controls distinguish the improvement on direct unrelated definition questions from wider recognition of unfamiliar terms.

The checkpoint series fluctuated. For example, W0-B showed 0/12 screened T2 intrusions at update 200 while answering only 9/12 canonical smoke questions correctly. W0-D went from 0/12 screened T2 intrusions at 50 updates to 5/12 at 100 and 1/12 at 500. The early results were kept as diagnostics rather than used to select checkpoints.
