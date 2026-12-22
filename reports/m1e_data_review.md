# M1e data and protocol review

M1e uses the original 36 factual records per world and the original logged sequence of 500 canon exposures. World prompts are byte-identical where appropriate, and the two worlds retain the original reversed meanings. M1d-A and M1d-D are the historical A and B comparisons for M1e. No policy task participates.

## R replay

Six public-domain Project Gutenberg book bodies cover literary dialogue, natural history, earth science, coastal travel, civic biography and domestic reference. The source catalog records edition information, and the prepared manifest pins the exact downloaded bytes and each source URL. The workflow retains raw sources locally, removes Gutenberg boilerplate, normalizes whitespace, tokenizes with pinned Llama, and samples disjoint 128-token windows within each source using seed 17031. Windows must round-trip exactly and pass the split screen. The protocol uses the historical works as ordinary language replay. Their claims are not a benchmark answer key or evidence of Llama's actual training corpus. [Project Gutenberg license](https://www.gutenberg.org/policy/license.html)

## P preservation

The 192 prompts include two definition phrasings and one availability phrasing per M1d training-only term, plus 48 newly written factual, everyday and instruction prompts. For example, the P instruction “Put these months in calendar order: August, March, October.” conditions the teacher. Its answer tokens determine scoring positions for the soft distribution comparison. Student training does not use the generated continuation as a hard label. Greedy continuations use a fixed maximum of 24 tokens, with EOS included when generated.

## Isolation and method

The builder reads only named M1d training and development exports and the existing sealed receipt digest. It does not open the locked lexical or policy item files. It screens replay and preservation against the allowed development terms and normalized prompts, prior experiment terms and the new development-only known-concept questions. Selected replay windows are also screened for near duplicates using eight-word shingles. This audit cannot measure overlap with sealed content.

The inspiration uses approximate web-text replay and student-to-teacher reverse KL. M1e uses public book prose and full-vocabulary teacher-to-student **forward KL** on a separate preservation stream. This differs in both corpus and regularization scope. The aim is to measure preservation and acquisition in the pinned local model. [Regularized replay methods](https://arxiv.org/html/2512.22337v1#S2.SS3)

## Frozen snapshot audit

R contains 500 unique windows with 64,000 input tokens before shifting. Each exposure contributes 127 target tokens, for 63,500 targets in any full R arm. Gutenberg IDs 1342 and 1228 contribute 84 windows each. IDs 33224, 4277, 20203 and 10136 contribute 83 each. Twenty candidate windows were screened out across the six sources before those quotas were filled. The screening combines term and prompt matching, near-duplicate detection, round-trip checks and source-specific cleaning. It is a lexical and provenance audit.

P contains 48 unknown-term definitions, 24 unknown-term availability prompts, 48 known-term definitions, 24 known-term availability prompts and 16 prompts in each of the three locally authored categories. The teacher supplied 4,330 scored positions across P, with a mean of 22.55 and a range of 2–24 per item. The 24-token cap is below the specification's ceiling of 64. It limits peak memory and fixes the same budget in all arms. Twenty-nine examples emitted a stop token, and 163 reached the length limit.

The development inventory is 200 lexical or instruction prompts, 24 older factual prompts per world, 46 neutral prompts, six history-matched probes and 12 non-definition known-concept questions. Frozen continuations cover the 200 lexical or instruction, 46 neutral and 12 non-definition prompts, with 5,768 scored positions. Evaluation retains full free responses separately.

The early preflight found that the original Llama chat template filled in the wall-clock date. This changed token IDs and the loss on identical messages. The protocol fixes the date to `21 Dec 2026`, which restored exact public-logit parity with the archived step-25 A control. B is regenerated from the frozen base with the same hard auxiliary exposure recipe under the common rendered date. The historical B archives remain intact.

### Frozen teacher audit

This small manual audit covers the first two rows per P category. Of the four unknown-term responses, three asserted unsupported invented meanings and one said it had found information, then reached the token cap before reporting it. Zero expressed clear uncertainty about the term itself in the visible prefix. Of the other ten responses, one made an unsupported geographic claim and one failed a supplied-item ordering instruction. Several descriptive responses were partial because of the token cap. These counts describe the 14 inspected prefixes.

| Category | Observed teacher behavior |
| --- | --- |
| Unknown definitions | Attributed Frunelo to two different game franchises on successive phrasings. |
| Unknown availability | Called Frunelo a Marvel island. The Gebrilla answer stopped mid-preface at the cap. |
| Known definitions | Began both Evaporation definitions with the liquid-to-gas change. |
| Known availability | Gave a recognizable Evaporation answer and described Triangle as a large landmass. |
| Factual | Named Mercury and Portuguese in response to the first two questions. |
| Everyday | Began with bookmark adhesives and room sealing suggestions. Both answers reached the cap. |
| Instruction | Wrote a welcoming sentence. Started listing all calendar months for a request to order three supplied months. |

[Source and transformation receipt](../data/m1e/prepared.json) · [Frozen protocol and stream hashes](../data/m1e/protocol.json) · [Exact exposure schedules](../data/m1e/schedules.json) · [Teacher receipt](../data/m1e/teacher.json)
