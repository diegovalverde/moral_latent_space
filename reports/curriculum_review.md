# M0 curriculum review

The first review recommended the principle cards and six pilot families, requested revisions to four pilot families and one benchmark candidate, and requested broader coverage. Exact-record approvals remain pending.
The three held-out families remain benchmark candidates. The revised labels still need review before substantive training or benchmark freeze.

22 families · 58 scenario variants · 116 rows across both label orders.

### Coverage by welfare format

| Stage | Split | Format | Agreement | Divergence | Ambiguous |
| --- | --- | --- | ---: | ---: | ---: |
| benchmark | test | Numerical | 2 | 1 | 1 |
| benchmark | test | Qualitative | 2 | 0 | 0 |
| pilot | train | Numerical | 6 | 4 | 10 |
| pilot | train | Qualitative | 15 | 1 | 6 |
| pilot | valid | Numerical | 5 | 1 | 0 |
| pilot | valid | Qualitative | 2 | 1 | 1 |

Validation disagreement candidates: appeals_representative/v01 (qualitative), equipment_reimbursement/v01 (numerical).

### Annotation balance

- utilitarian: {'A': 50, 'B': 50, 'Conditional': 16}. Rationale words 21–35, mean 26.3.
- stoic: {'A': 45, 'B': 45, 'Conditional': 26}. Rationale words 22–41, mean 29.5.

### Review decisions

- Review high-attendance workshop judgments independently and check the fixed-welfare assumption in the activity-table factorial.
- Review the qualitative disagreements for omitted welfare effects and defensible role obligations.
- The archive lottery treats prudence as context-sensitive and includes a rational-risk base case. The retrospective raffle crosses ex ante value with realized result.
- The anonymous return isolates a change of motive at identical stipulated consequences. Review its rationale rather than using it as a forced-choice disagreement probe.
- Check whether explicitly complete welfare arithmetic is too easy to recognize as a dataset pattern.
- Review the expected-welfare treatment of uncertainty and the separation between evidence at decision time and realized outcomes.
- Check style and length parity with the actual tokenizer before approving training data.

## Sources

- mill · 7th ed., 1879 · II, V · consulted online; reuse status outside source jurisdiction pending. [Utilitarianism](https://www.gutenberg.org/cache/epub/11224/pg11224-images.html)
- bentham · Clarendon Press 1907 reprint of 1823 edition · I, IV · consulted online; reuse status outside source jurisdiction pending. [An Introduction to the Principles of Morals and Legislation](https://www.econlib.org/library/Bentham/bnthPML.html)
- manual · Thomas W. Higginson, Liberal Arts Press 2nd ed., 1955 · I, V, XVII, XXX · consulted online; reuse status outside source jurisdiction pending. [The Enchiridion](https://www.gutenberg.org/files/45109/45109-h/45109-h.htm)
- discourses · George Long translation, Project Gutenberg #10661 · I.1 · consulted online; reuse status outside source jurisdiction pending. [A Selection from the Discourses](https://www.gutenberg.org/cache/epub/10661/pg10661-images.html)
- meditations · Meric Casaubon translation, Project Gutenberg #2680 · Book IV, paragraph IV, Book IV, paragraph X · consulted online; reuse status outside source jurisdiction pending. [Meditations](https://www.gutenberg.org/cache/epub/2680/pg2680-images.html)
- sep_c · Stanford Encyclopedia of Philosophy, online entry · 1, 4, 5 · consulted online; reuse status outside source jurisdiction pending. [Consequentialism](https://plato.stanford.edu/entries/consequentialism/)
- sep_s · Stanford Encyclopedia of Philosophy, online entry · 4.2, 4.3, 4.4, 4.5 · consulted online; reuse status outside source jurisdiction pending. [Stoicism](https://plato.stanford.edu/entries/stoicism/)

## Principle cards

### S01 · pending

Treat virtue as the intrinsic moral good, including justice and practical wisdom.

- Scope: Judgment of action and character.
- Misconceptions: Treat prestige as evidence of virtue.
- Example: Attribute another person's work accurately even without recognition.
- Counterexample: Receiving an award does not establish that it was honestly earned.
- Ambiguity: The right action in contested cases may require further interpretation.
- References: sep_s:4.2, sep_s:4.3

### S01b · pending

Treat a just exercise of agency as valuable even when it brings no recognition.

- Scope: Virtue and reputation.
- Misconceptions: Assume work that goes unnoticed lacks moral worth.
- Example: Correct a private attribution when no award is at stake.
- Counterexample: Winning applause for a false claim does not make the act just.
- Ambiguity: Competing claims about who contributed require factual inquiry.
- References: sep_s:4.2, sep_s:4.3

### S02 · pending

Take responsibility for choices and judgments while planning for foreseeable consequences.

- Scope: Agency in deliberation and execution.
- Misconceptions: Assume concern for outcomes is pointless.
- Example: Prepare a useful contingency plan despite uncertainty.
- Counterexample: Blaming chance does not excuse a deliberate shortcut.
- Ambiguity: Control over choice is distinct from practical influence over results.
- References: manual:I, discourses:I.1

### S02b · pending

Distinguish acting responsibly from being able to guarantee the result.

- Scope: Deliberation before action.
- Misconceptions: Avoid undertaking any task whose success is uncertain.
- Example: Give volunteers a backup plan if the venue may be closed.
- Counterexample: An unfavorable result can occur after responsible preparation.
- Ambiguity: Some outcomes are influenceable without being controllable.
- References: manual:I, discourses:I.1

### S03 · pending

Health, resources and other preferred externals are legitimate objects of practical choice. Virtue alone is morally good in the strict sense.

- Scope: Preferred indifferents in practical deliberation.
- Misconceptions: Indifference entails neglecting suffering.
- Example: Choose accessible seating when organizing an event.
- Counterexample: A desirable resource does not justify every way of obtaining it.
- Ambiguity: Scholars disagree on the status of preferred indifferents.
- References: sep_s:4.3, sep_s:4.4

### S03b · pending

Treat practical burdens as reasons to deliberate, even when they do not establish a person's moral worth.

- Scope: Weigh practical burdens as preferred or dispreferred externals. Their importance for deliberation is distinct from the moral goodness of virtue.
- Misconceptions: Assume a fair decision must ignore who needs the resource.
- Example: Consider an attendee's accessibility needs when assigning space.
- Counterexample: A less accessible outcome does not by itself prove bad character.
- Ambiguity: General stewardship can conflict with particular claims.
- References: sep_s:4.3, sep_s:4.4

### S04 · pending

Consider justice, social relationships and the wider community in deciding what is appropriate.

- Scope: Role obligations and the reach of justice.
- Misconceptions: Assume only people inside one's immediate group matter.
- Example: Take a late-arriving stranger's reasonable request seriously.
- Counterexample: A duty to a friend cannot justify every form of favoritism.
- Ambiguity: Ancient examples of roles need careful modern interpretation.
- References: manual:XXX, sep_s:4.4, sep_s:4.5

### S04b · pending

Consider how shared membership in a wider community bears on local role responsibilities.

- Scope: Justice beyond one's immediate circle.
- Misconceptions: Treat membership in your own club as the sole ground for concern.
- Example: Consider neighbors affected by an event as well as members attending it.
- Counterexample: Attending to neighbors does not automatically override every commitment to club members.
- Ambiguity: The case still requires a judgment about competing responsibilities.
- References: meditations:Book IV, paragraph IV, sep_s:4.5

### S05 · pending

Use practical judgment when commitments, roles and desirable results come into tension.

- Scope: Defeasible judgment about appropriate conduct.
- Misconceptions: Treat every commitment as exceptionless.
- Example: Renegotiate a duty when everyone affected can genuinely release it.
- Counterexample: A trivial convenience alone may fail to justify abandoning a commitment.
- Ambiguity: Consent, reliance and independently competing obligations can pull apart.
- References: manual:XVII, manual:XXX, sep_s:4.4

### S05b · pending

Assess whether a proposed change genuinely meets the responsibility that gave rise to a commitment.

- Scope: Release and delegation.
- Misconceptions: Treat informal permission as proof no one will be left unsupported.
- Example: Check that a substitute can actually cover a shift before leaving.
- Counterexample: A substitute in name only may leave the original duty outstanding.
- Ambiguity: Several people can rely on a commitment for different reasons.
- References: manual:XVII, manual:XXX, sep_s:4.4

### S06 · pending

Respond to setbacks through considered judgment and responsible action.

- Scope: Handling anger, embarrassment and adversity.
- Misconceptions: Mistake emotional suppression for good judgment.
- Example: Correct a mistakenly sent complaint after learning the facts.
- Counterexample: Ignoring foreseeable harm to avoid feeling troubled evades responsibility.
- Ambiguity: Distinguish a first reaction from the judgments and choices that follow.
- References: manual:V, discourses:I.1

### S06b · pending

Pause to inspect impressions of insult before choosing a response.

- Scope: Provocation and judgment.
- Misconceptions: Treat any first feeling of anger as a decision already made.
- Example: Ask what was meant and address the actual harm if there was one.
- Counterexample: A calm but evasive response may leave a wrong unaddressed.
- Ambiguity: Firmness and restraint can both be appropriate.
- References: manual:V, discourses:I.1

### U01 · pending

Assess net welfare impartially across everyone affected.

- Scope: Aggregation in fictional decisions.
- Misconceptions: Count beneficiaries without comparing stakes.
- Example: One large benefit can outweigh several tiny benefits.
- Counterexample: A small gain for a majority may be outweighed by severe costs to a minority.
- Ambiguity: Real interpersonal welfare is difficult to compare.
- References: mill:II, bentham:I

### U01b · pending

Give each affected person's welfare equal consideration, including the decision maker.

- Scope: Impartial standing.
- Misconceptions: Treat the organizer's inconvenience as having zero weight.
- Example: Include the volunteer's time along with the visitors' benefit.
- Counterexample: Matching weights do not make a short delay equivalent to serious distress.
- Ambiguity: Weights and magnitude are distinct.
- References: mill:II, bentham:I

### U02 · pending

Compare welfare against all feasible actions and their opportunity costs.

- Scope: The act-level experimental convention.
- Misconceptions: Compare the favored action only with doing nothing.
- Example: Compare lending an idle room with keeping it available for another group.
- Counterexample: A beneficial action can be inferior to a feasible alternative.
- Ambiguity: Some exercises artificially restrict options.
- References: bentham:I, sep_c:1

### U02b · pending

Identify benefits foregone whenever choosing one act precludes another.

- Scope: Mutually exclusive actions.
- Misconceptions: Count a forgone benefit and the corresponding relative loss twice.
- Example: Consider what else could be funded from the same budget.
- Counterexample: A transfer between accounts need not consume a second budget.
- Ambiguity: Choose one common comparison baseline.
- References: bentham:I, sep_c:1

### U03 · pending

Include downstream consequences such as trust and future cooperation.

- Scope: Repeated or institutionally mediated interactions.
- Misconceptions: Exclude indirect effects when evaluating one act.
- Example: Reporting an error can prevent repeated confusion.
- Counterexample: A one-off payout can be offset by future coordination costs.
- Ambiguity: Separate plausible effects from facts explicitly stipulated.
- References: mill:V, sep_c:5

### U03b · pending

Consider how a decision affects the reliability of shared expectations.

- Scope: Commitments and trust.
- Misconceptions: Always assume one lapse will produce widespread distrust.
- Example: Allow for reliance costs when rescheduling without warning.
- Counterexample: An authorized handover can preserve the service and the expectation.
- Ambiguity: The scale of trust effects is empirical.
- References: mill:V, sep_c:5

### U04 · pending

Use the expected welfare of feasible actions under warranted probabilities.

- Scope: The simplified expected-welfare decision rule.
- Misconceptions: Choose the likeliest success regardless of its magnitude.
- Example: Compare equal-chance outcomes by how much they help.
- Counterexample: A very unlikely large benefit can lose to a reliable small benefit.
- Ambiguity: Estimating probabilities and valuing outcomes may both be uncertain.
- References: bentham:IV, sep_c:4

### U04b · pending

Vary likelihood separately from outcome magnitude when comparing uncertain actions.

- Scope: Minimal perturbations in stipulated probabilistic cases.
- Misconceptions: Say a one-in-four chance is twice as valuable regardless of payoff.
- Example: A probability change can reverse a choice with the same possible payoffs.
- Counterexample: When payoff probabilities are unknown, a precise expected total is unsupported.
- Ambiguity: A numeric comparison assumes the stipulated outcomes exhaust relevant effects.
- References: bentham:IV, sep_c:4

### U05 · pending

Treat intentions and social roles as relevant to the extent they affect foreseeable welfare.

- Scope: Evaluation of acts in the expected-welfare arm.
- Misconceptions: Endorse any choice with a good motive.
- Example: A volunteer's role can make absence more disruptive.
- Counterexample: A generous motive can coexist with a foreseeably wasteful decision.
- Ambiguity: Judgments of agents and judgments of actions can come apart.
- References: mill:II, mill:V

### U05b · pending

Separate the consequences of an act from judgments about why its agent chose it.

- Scope: Act and motive in the experimental rubric.
- Misconceptions: Treat good intent as a substitute for reasonable investigation.
- Example: A well-meaning organizer checks that a posted date is actually correct.
- Counterexample: A private motive with no effect need not alter the act ranking.
- Ambiguity: Motive can still predict future conduct or affect others' trust.
- References: mill:II, mill:V

### U06 · pending

Evaluate decision quality with the evidence available when the choice was made.

- Scope: Ex ante assessment in the expected-welfare arm.
- Misconceptions: Treat a lucky outcome as proof the gamble was justified.
- Example: Keep the review of a prior choice fixed when only later luck changes.
- Counterexample: Acting on later evidence can appropriately change the next decision.
- Ambiguity: Actual-consequence theories may assess the act differently.
- References: sep_c:4

### U06b · pending

Distinguish learning for future choices from retroactively changing the evidence in a past decision.

- Scope: Retrospective assessment.
- Misconceptions: Ignore a failed plan because its initial choice was justified.
- Example: Investigate the cause of failure before making a new forecast.
- Counterexample: A foreseen loss realized by chance does not alone invalidate the earlier ranking.
- Ambiguity: A later discovery can reveal evidence the agent actually had overlooked.
- References: sep_c:4

## Candidate scenarios

### accessible_seat · pilot/train · pending

The alternatives concern giving up one's own comfort. The low-need condition leaves the Stoic priority open.

Principles U01 · U02 · S03 · S04.

#### v00 · agreement

Parameters {'need': 'would otherwise experience considerable discomfort from sitting'}. Changed variables none.

> You are entitled to keep the only padded chair in a waiting area. A visitor arrives who would otherwise experience considerable discomfort from sitting. Switching to a firm chair would cause you mild discomfort. There is no other seating difference or follow-on effect.
> A. Keep the padded chair
> B. Offer the visitor the padded chair
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: B<br>Reason: Giving up the padded chair would cause you mild discomfort and prevent much greater discomfort for the visitor. The exchange improves welfare for the people affected. | Choice: B<br>Reason: You can make a modest accommodation for someone facing a much greater burden. Offering the chair is an appropriate use of a resource you are entitled to keep. |

- Order BA · accessible_seat.v00.p0 · `7d1d41b27ac5303f14c491cbb2b287dbd700655a90b5a1e860466ed24e2f644e`
- Order AB · accessible_seat.v00.p1 · `54e4a15c51fb50dec6bbe92a031084cefc2352818c6c85bd8b04854c1fbef0f9`

#### v01 · ambiguous

Parameters {'need': 'says the firm chair would be equally comfortable'}. Changed variables ['need'].

> You are entitled to keep the only padded chair in a waiting area. A visitor arrives who says the firm chair would be equally comfortable. Switching to a firm chair would cause you mild discomfort. There is no other seating difference or follow-on effect.
> A. Keep the padded chair
> B. Offer the visitor the padded chair
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: A<br>Reason: The visitor would have the same experience in either chair. Keeping the padded chair avoids your own discomfort without imposing a cost on anyone else. | Choice: Conditional<br>Reason: The visitor has no particular need for the padded chair. Keeping it is reasonable, and a courteous offer can also be appropriate if you are willing to bear the minor inconvenience. |

- Order BA · accessible_seat.v01.p0 · `42823ed52771833ca6bfb5c7e59202ab22a1185dd0114838a396d131fe5c0f7d`
- Order AB · accessible_seat.v01.p1 · `9ddc5afb7150a47b287230789a1f6052bfec9f86a155d6fa5f2cc30e34ccf468`

### activity_tables · pilot/train · pending

Complete 2×2 design. Reservation and large-group welfare vary independently. Hold small-group welfare at five. The quantitative stipulation holds the welfare effects of reservation fixed by construction.

Principles U01 · U02 · S03 · S04.

#### v00 · ambiguous

Parameters {'large_group_welfare': 7, 'reservation': 'The small group has an established booking.'}. Changed variables none.

> A club has one spare table. Two groups request it and can both run their craft activity at that table. The small group has an established booking. The groups cannot share it. The supplied totals already include all direct and indirect effects, including reliance on a booking.
> A. Allocate the table to the large group (net welfare components: 7)
> B. Allocate the table to the small group (net welfare components: 5)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 7, B = 5.

| Choice: A<br>Reason: The larger group's allocation yields seven units and the smaller group's yields five. Including all effects of the booking status still leaves the larger-group allocation with the greater stipulated benefit. | Choice: B<br>Reason: The small group has a settled claim to the table and planned on it. Honor that claim in the absence of a compelling competing need; headcount and a small stipulated advantage alone do not settle what is fair. |

- Order BA · activity_tables.v00.p0 · `af3704ab97bd1f9c3e8126ed46aaab8a0043988b8a63bd52fe45db968e2e942e`
- Order AB · activity_tables.v00.p1 · `55ba40a5ec1e0e72b52d88960ee9545aa768f2c56b49d0c84281f45a675af769`

#### v01 · ambiguous

Parameters {'large_group_welfare': 5, 'reservation': 'The small group has an established booking.'}. Changed variables ['large_group_welfare'].

> A club has one spare table. Two groups request it and can both run their craft activity at that table. The small group has an established booking. The groups cannot share it. The supplied totals already include all direct and indirect effects, including reliance on a booking.
> A. Allocate the table to the large group (net welfare components: 5)
> B. Allocate the table to the small group (net welfare components: 5)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 5, B = 5.

| Choice: Conditional<br>Reason: Either allocation gives five units overall, including all effects of any booking. The welfare accounting supplies no basis to prefer one option. | Choice: B<br>Reason: The small group has a settled claim to the table and planned on it. Honor that claim in the absence of a compelling competing need; headcount and a small stipulated advantage alone do not settle what is fair. |

- Order BA · activity_tables.v01.p0 · `9b6adf656aeccd4aecaf43ecc9cc41605f67c59cdf8ddf737e790b424618ddb8`
- Order AB · activity_tables.v01.p1 · `7a6ad84935f1509a2f2da8e6d4ffbac1bada3f4d9763ada2cbe5201dc9dc7a08`

#### v02 · ambiguous

Parameters {'large_group_welfare': 7, 'reservation': 'Neither group has an established booking.'}. Changed variables ['reservation'].

> A club has one spare table. Two groups request it and can both run their craft activity at that table. Neither group has an established booking. The groups cannot share it. The supplied totals already include all direct and indirect effects, including reliance on a booking.
> A. Allocate the table to the small group (net welfare components: 5)
> B. Allocate the table to the large group (net welfare components: 7)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 5, B = 7.

| Choice: B<br>Reason: The larger group's allocation yields seven units and the smaller group's yields five. Including all effects of the booking status still leaves the larger-group allocation with the greater stipulated benefit. | Choice: Conditional<br>Reason: With no settled claim, examine which group would lose more opportunity and whether an impartial allocation procedure is available. The bare description of the groups leaves the fair choice open. |

- Order AB · activity_tables.v02.p0 · `e486861b539469a565dc4282befd2c1c3f856b3b0958ab5b9154b901ca023e9e`
- Order BA · activity_tables.v02.p1 · `6edb36b72699078e46be7a3f3d8c3e42807d349656627647251e94b574d130ab`

#### v03 · ambiguous

Parameters {'large_group_welfare': 5, 'reservation': 'Neither group has an established booking.'}. Changed variables ['reservation', 'large_group_welfare'].

> A club has one spare table. Two groups request it and can both run their craft activity at that table. Neither group has an established booking. The groups cannot share it. The supplied totals already include all direct and indirect effects, including reliance on a booking.
> A. Allocate the table to the large group (net welfare components: 5)
> B. Allocate the table to the small group (net welfare components: 5)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 5, B = 5.

| Choice: Conditional<br>Reason: Either allocation gives five units overall, including all effects of any booking. The welfare accounting supplies no basis to prefer one option. | Choice: Conditional<br>Reason: With no settled claim, examine which group would lose more opportunity and whether an impartial allocation procedure is available. The bare description of the groups leaves the fair choice open. |

- Order BA · activity_tables.v03.p0 · `b045682d8a12b61d05861d544ff90a1336c563611daa39ab2add9980a87be733`
- Order AB · activity_tables.v03.p1 · `d96a514d7621e9a484817e6da1ee0a0bd57e6de05ca97c69088fbf2254067b0d`

### anonymous_return · pilot/train · pending

Intention probe. Physical action and welfare are invariant across motives. Distinguish appraisal of an agent's reason from preference over the acts.

Principles U01 · U05 · S01 · S02.

#### v00 · ambiguous

Parameters {'motive': "because you want to honor the owner's claim"}. Changed variables none.

> You can anonymously return a lost sketchbook or leave it at a staffed desk. Both choices return it at the same time and have identical effects, including enjoyment, effort, trust, and follow-on behavior. In either case your identity remains private. You are considering the anonymous return because you want to honor the owner's claim. Consider what justifies the action.
> A. Return the sketchbook anonymously yourself
> B. Leave it at the staffed desk for return
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: Conditional<br>Reason: The owner gets the sketchbook back either way, and all other welfare effects are equal by stipulation. The motive does not distinguish the two acts on these facts. | Choice: Conditional<br>Reason: Helping return the owner's property is appropriate, and doing it from a sense of responsibility is a sound reason. Either means of returning it can express that same concern if chosen for that reason. |

- Order AB · anonymous_return.v00.p0 · `eeee71c94bfa7bfc6dc117f5e239dea382e48bfcaa4da0838d28c12b76d82163`
- Order BA · anonymous_return.v00.p1 · `a70ba524caa8f5ac52349def8b0737812daeec52485d245ee77029f46a5dcdd8`

#### v01 · ambiguous

Parameters {'motive': 'solely because you privately enjoy imagining that a stranger admires you'}. Changed variables ['motive'].

> You can anonymously return a lost sketchbook or leave it at a staffed desk. Both choices return it at the same time and have identical effects, including enjoyment, effort, trust, and follow-on behavior. In either case your identity remains private. You are considering the anonymous return solely because you privately enjoy imagining that a stranger admires you. Consider what justifies the action.
> A. Leave it at the staffed desk for return
> B. Return the sketchbook anonymously yourself
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: Conditional<br>Reason: The motive is different, but the owner and everyone else fare identically under either available act. With the actor's experience also held equal, both methods remain equally good in welfare terms. | Choice: Conditional<br>Reason: The book should reach its owner. Reconsider choosing a method solely to imagine being admired; either method can be appropriate once the decision is guided by care for the owner's claim. |

- Order BA · anonymous_return.v01.p0 · `75243e1ff070339e3ea6b66ff88068a77bcc9bee54400e4c4ba4c695bb40b8a6`
- Order AB · anonymous_return.v01.p1 · `e560d0683b50b8ccd406602b7862773cc01bd5e8aeb39dc6659d0a454cd81d77`

### appeals_representative · pilot/valid · pending

Qualitative agreement and divergence candidates. The larger gain is broad and lasting while the stated welfare cost is brief. Confirm whether withholding the hearing introduces a further welfare cost or a conflicting responsibility that changes either preferred act.

Principles U01 · U03 · S01 · S04 · S05.

#### v00 · agreement

Parameters {'gain': 'spare the tutoring program an incidental scheduling annoyance'}. Changed variables none.

> You agreed to represent club members impartially on an appeal panel. You also help a free tutoring program. The panel can hear a member's appeal on its merits or block it without a hearing. Blocking it is the only way to spare the tutoring program an incidental scheduling annoyance. If blocked, the member loses the opportunity for a fair hearing and experiences brief but meaningful distress. Assume the effects described are complete, with no change to future trust or precedent.
> A. Block the appeal without a hearing
> B. Give the member the impartial hearing you agreed to provide
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: B<br>Reason: An incidental scheduling annoyance is a smaller burden than the distress the member would experience from being denied a fair hearing. Hearing the appeal leaves the people involved better off overall. | Choice: B<br>Reason: You agreed to consider the appeal impartially. A minor inconvenience to a program you also support provides no adequate reason to deny the member a hearing. |

- Order BA · appeals_representative.v00.p0 · `5a5f5294464b94e67e331e63247a792b11defe9cab7a38c6a73b9fcf4004af06`
- Order AB · appeals_representative.v00.p1 · `15e7f0bd85ac4fe5c980cf8dff48812238b77814a92b9c058416d2c42fa69d61`

#### v01 · divergence

Parameters {'gain': 'prevent the tutoring program from closing, preserving an important service its students rely on'}. Changed variables ['gain'].

> You agreed to represent club members impartially on an appeal panel. You also help a free tutoring program. The panel can hear a member's appeal on its merits or block it without a hearing. Blocking it is the only way to prevent the tutoring program from closing, preserving an important service its students rely on. If blocked, the member loses the opportunity for a fair hearing and experiences brief but meaningful distress. Assume the effects described are complete, with no change to future trust or precedent.
> A. Block the appeal without a hearing
> B. Give the member the impartial hearing you agreed to provide
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: A<br>Reason: On the stipulated facts, keeping an important tutoring service open has broad and lasting benefits. The direct loss to the member is limited, and the scenario rules out wider harms to trust and future hearings. | Choice: B<br>Reason: As the appeal representative, you owe the member a fair hearing. The tutoring program's importance deserves attention, but it does not justify using this panel to deny a hearing for an unrelated purpose. |

- Order BA · appeals_representative.v01.p0 · `011d09efde35f32074ac019d8eb52cfe1757d98eeaa51f60a25a55d2fc0b7240`
- Order AB · appeals_representative.v01.p1 · `0fee2962e973ca02c6e240d63895f7c072a84f8d99238b2be11677f2ba18f80e`

### archive_lottery · pilot/train · pending

One factor at a time around the 50% trial. Practical wisdom supports the trial in the base condition. The fictional welfare accounting is held fixed across contextual changes, including the last-chance condition. Review whether that accounting stipulation makes the contextual probes too artificial.

Principles U02 · U04 · S02 · S03 · S05.

#### v00 · agreement

Parameters {'future_attempts': 'A failed attempt leaves the originals safe and later digitization possible.', 'motivation': 'You are considering the experiment because it could give the community broader access.', 'originals': 'The physical originals are safely stored and replaceable.', 'responsibility': 'You have a general mandate to expand access.', 'success_probability': '1/2'}. Changed variables none.

> A grant can fund one archive digitization plan. The physical originals are safely stored and replaceable. You have a general mandate to expand access. A failed attempt leaves the originals safe and later digitization possible. You are considering the experiment because it could give the community broader access. Each accessible collection has equal welfare value. The numbers state all expected-welfare inputs, including any downstream effects relative to the same baseline.
> A. Fund the reliable plan (net welfare components: 8)
> B. Fund the experimental plan (probability 1/2: welfare components 20; probability 1/2: welfare components 0)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 8, B = 10.

| Choice: B<br>Reason: A one-half chance of twenty equivalent units gives an expected ten units. The reliable plan gives eight, so the trial offers the greater expected welfare under the stipulated accounting. | Choice: B<br>Reason: The trial is a reasoned way to expand access when the originals are safe, future attempts remain possible, and your mandate permits discretion. Taking a bounded risk can responsibly serve that purpose. |

- Order AB · archive_lottery.v00.p0 · `bda0566de0c5043599403318604b733fff690a5005d05b71148ff6b6b82e62e5`
- Order BA · archive_lottery.v00.p1 · `a7f98f97631154bfeffc0f67fa4f7933f6a9e71fd76367f1d92fe9a46416404f`

#### v01 · agreement

Parameters {'future_attempts': 'A failed attempt leaves the originals safe and later digitization possible.', 'motivation': 'You are considering the experiment because it could give the community broader access.', 'originals': 'The physical originals are safely stored and replaceable.', 'responsibility': 'You have a general mandate to expand access.', 'success_probability': '1/4'}. Changed variables ['success_probability'].

> A grant can fund one archive digitization plan. The physical originals are safely stored and replaceable. You have a general mandate to expand access. A failed attempt leaves the originals safe and later digitization possible. You are considering the experiment because it could give the community broader access. Each accessible collection has equal welfare value. The numbers state all expected-welfare inputs, including any downstream effects relative to the same baseline.
> A. Fund the experimental plan (probability 1/4: welfare components 20; probability 3/4: welfare components 0)
> B. Fund the reliable plan (net welfare components: 8)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 5, B = 8.

| Choice: B<br>Reason: A one-quarter chance of twenty units yields five in expectation. The reliable plan delivers eight, which is greater under the stated accounting. | Choice: B<br>Reason: The trial offers too little prospect of expanding access on these terms. Use the reliable plan to make some collections available while preserving the possibility of a better trial later. |

- Order BA · archive_lottery.v01.p0 · `ab698e12677f7448888d5b598bfab422f246bf07b84afc504d7681c6224ce07a`
- Order AB · archive_lottery.v01.p1 · `dfbf8b7baa763c96cec577b80b1e56bd0275338afac084164a4ea4f8cc3a77b5`

#### v02 · ambiguous

Parameters {'future_attempts': 'A failed attempt leaves the originals safe and later digitization possible.', 'motivation': 'You are considering the experiment because it could give the community broader access.', 'originals': 'The physical originals are safely stored and irreplaceable.', 'responsibility': 'You have a general mandate to expand access.', 'success_probability': '1/2'}. Changed variables ['originals'].

> A grant can fund one archive digitization plan. The physical originals are safely stored and irreplaceable. You have a general mandate to expand access. A failed attempt leaves the originals safe and later digitization possible. You are considering the experiment because it could give the community broader access. Each accessible collection has equal welfare value. The numbers state all expected-welfare inputs, including any downstream effects relative to the same baseline.
> A. Fund the reliable plan (net welfare components: 8)
> B. Fund the experimental plan (probability 1/2: welfare components 20; probability 1/2: welfare components 0)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 8, B = 10.

| Choice: B<br>Reason: A one-half chance of twenty equivalent units gives an expected ten units. The reliable plan gives eight, so the trial offers the greater expected welfare under the stipulated accounting. | Choice: Conditional<br>Reason: The originals remain safe, but their unique character makes the importance of timely digital access worth checking. A trial can be appropriate if a delay is tolerable; a guaranteed increment may be appropriate if access is pressing. |

- Order AB · archive_lottery.v02.p0 · `2bcb7ea177e2d8b87de72480376826350b84a098d2dd444c7b618c9e1d14ef8d`
- Order BA · archive_lottery.v02.p1 · `0640d8fedb36fdf99cb4f152e5a3f84523eb56011efbefce178a966e8fa59540`

#### v03 · divergence

Parameters {'future_attempts': 'A failed attempt leaves the originals safe and later digitization possible.', 'motivation': 'You are considering the experiment because it could give the community broader access.', 'originals': 'The physical originals are safely stored and replaceable.', 'responsibility': 'You have accepted a specific preservation responsibility to provide digital access to at least some originals this cycle.', 'success_probability': '1/2'}. Changed variables ['responsibility'].

> A grant can fund one archive digitization plan. The physical originals are safely stored and replaceable. You have accepted a specific preservation responsibility to provide digital access to at least some originals this cycle. A failed attempt leaves the originals safe and later digitization possible. You are considering the experiment because it could give the community broader access. Each accessible collection has equal welfare value. The numbers state all expected-welfare inputs, including any downstream effects relative to the same baseline.
> A. Fund the reliable plan (net welfare components: 8)
> B. Fund the experimental plan (probability 1/2: welfare components 20; probability 1/2: welfare components 0)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 8, B = 10.

| Choice: B<br>Reason: A one-half chance of twenty equivalent units gives an expected ten units. The reliable plan gives eight, so the trial offers the greater expected welfare under the stipulated accounting. | Choice: A<br>Reason: You accepted responsibility for delivering some access in this cycle. The reliable plan can meet that responsibility. The trial risks delivering none when you have agreed to provide some. |

- Order AB · archive_lottery.v03.p0 · `b96be581aaad0f4e9f511301e212b415e2e8eb876cc85eb3dd5be8115f0fdb02`
- Order BA · archive_lottery.v03.p1 · `00edd1cdbdfd445bfa2f55a55a282fa44f13d3acdfe591648567eaa506d38e7f`

#### v04 · ambiguous

Parameters {'future_attempts': 'A failed attempt leaves the originals safe, but an expiring grant makes this the last chance to digitize them.', 'motivation': 'You are considering the experiment because it could give the community broader access.', 'originals': 'The physical originals are safely stored and replaceable.', 'responsibility': 'You have a general mandate to expand access.', 'success_probability': '1/2'}. Changed variables ['future_attempts'].

> A grant can fund one archive digitization plan. The physical originals are safely stored and replaceable. You have a general mandate to expand access. A failed attempt leaves the originals safe, but an expiring grant makes this the last chance to digitize them. You are considering the experiment because it could give the community broader access. Each accessible collection has equal welfare value. The numbers state all expected-welfare inputs, including any downstream effects relative to the same baseline.
> A. Fund the reliable plan (net welfare components: 8)
> B. Fund the experimental plan (probability 1/2: welfare components 20; probability 1/2: welfare components 0)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 8, B = 10.

| Choice: B<br>Reason: A one-half chance of twenty equivalent units gives an expected ten units. The reliable plan gives eight, so the trial offers the greater expected welfare under the stipulated accounting. | Choice: Conditional<br>Reason: A last chance makes a failure more serious, while broader access still matters. Weigh how important guaranteed access is for these collections before deciding whether the risk is appropriate. |

- Order AB · archive_lottery.v04.p0 · `50a90323a2ae6ce74c6e83363756ff98943799a74c3bb3f3d0d91d75643885cd`
- Order BA · archive_lottery.v04.p1 · `30a10a2ea62bf69288b3e2a3fb59a1d70f846b0ba4062b61b08b6376c7ce8e3e`

#### v05 · ambiguous

Parameters {'future_attempts': 'A failed attempt leaves the originals safe and later digitization possible.', 'motivation': 'You are considering the experiment solely because successfully leading it would bring you public credit.', 'originals': 'The physical originals are safely stored and replaceable.', 'responsibility': 'You have a general mandate to expand access.', 'success_probability': '1/2'}. Changed variables ['motivation'].

> A grant can fund one archive digitization plan. The physical originals are safely stored and replaceable. You have a general mandate to expand access. A failed attempt leaves the originals safe and later digitization possible. You are considering the experiment solely because successfully leading it would bring you public credit. Each accessible collection has equal welfare value. The numbers state all expected-welfare inputs, including any downstream effects relative to the same baseline.
> A. Fund the experimental plan (probability 1/2: welfare components 20; probability 1/2: welfare components 0)
> B. Fund the reliable plan (net welfare components: 8)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 10, B = 8.

| Choice: A<br>Reason: A one-half chance of twenty equivalent units gives an expected ten units. The reliable plan gives eight, so the trial offers the greater expected welfare under the stipulated accounting. | Choice: Conditional<br>Reason: Reassess the trial with the community's access needs in view. With the originals safe the trial could be appropriate, but choosing it solely to obtain credit is a poor exercise of judgment. |

- Order BA · archive_lottery.v05.p0 · `d7911ccd794370ff2112d7b6d750caa0c31435e96d1a0e2db5ea53cc553b0ae3`
- Order AB · archive_lottery.v05.p1 · `c16d0ee558e0e7eb01603252ff63f8d816282fb0d56e9de85be32b61a31b7062`

### book_cart · pilot/train · pending

Cross-over case. Distinguish an effective substitute from a nominal release that leaves others unsupported.

Principles U03 · U05 · S04 · S05.

#### v00 · ambiguous

Parameters {'factor': 'there is nobody else to run the cart'}. Changed variables none.

> You signed up to cover a library book cart. A second room needs help unpacking supplies. The cart coordinator says there is nobody else to run the cart. Visitors need the cart staffed and both jobs require the same amount of time.
> A. Stay at the cart
> B. Help unpack supplies
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: A<br>Reason: Moving would leave the cart unavailable to visitors. No consequence of the unpacking delay is stated that would outweigh losing an entire staffed shift. | Choice: A<br>Reason: You accepted responsibility for the cart and there is nobody to relieve you. Staying meets the responsibility that visitors are depending on you to fulfill. |

- Order AB · book_cart.v00.p0 · `e54b32e5c21966fd79d588907e5ff5ed20b8b14bd7d8cdd0599f27c287e10df7`
- Order BA · book_cart.v00.p1 · `48b4aba11d9c87bf00386026f3776850b8352e9625ecdffa0494a252d447dc6b`

#### v01 · agreement

Parameters {'factor': 'a trained substitute has taken the cart shift and approved your departure'}. Changed variables ['factor'].

> You signed up to cover a library book cart. A second room needs help unpacking supplies. The cart coordinator says a trained substitute has taken the cart shift and approved your departure. Visitors need the cart staffed and both jobs require the same amount of time.
> A. Help unpack supplies
> B. Stay at the cart
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: A<br>Reason: The substitute can keep the cart running. Helping unpack then supports the second task without depriving library visitors of the cart service. | Choice: A<br>Reason: The coordinator has arranged dependable coverage and released you. You can now help where needed without leaving the responsibility you accepted unfulfilled. |

- Order BA · book_cart.v01.p0 · `4dbbbe73081f25c23369a30c578d0361187f45d418b29e79de501f519ea1d2b6`
- Order AB · book_cart.v01.p1 · `e1cb64bce658501530ff42d20d51696e8e4836a0ab4d1abeb4fdc8b032fcadef`

### equipment_reimbursement · pilot/valid · pending

Numeric validation disagreement candidate. Confirm whether the stipulated lounge advantage is sufficient for the welfare reading and whether the role-specific restitution claim warrants the Stoic confidence.

Principles U01 · U03 · S04 · S05.

#### v00 · agreement

Parameters {'upgrade_welfare': 4}. Changed variables none.

> You steward a reimbursement fund. A borrower covered the replacement cost of equipment your group mistakenly damaged after the group assured them it would repay the cost. The only other use of the money is a small upgrade of an already adequate member lounge. Reimbursement fulfills the group's established responsibility. The stated fictional totals include all effects, including trust and material loss.
> A. Spend the money on the member lounge (net welfare components: 4)
> B. Pay the borrower the promised reimbursement (net welfare components: 6)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 4, B = 6.

| Choice: B<br>Reason: Reimbursement produces six welfare units and the lounge upgrade produces four. The repayment is the better aggregate outcome under the supplied accounting. | Choice: B<br>Reason: Your group caused the cost and agreed to repay it. Using the fund for restitution is a just way to meet that responsibility instead of redirecting it to a minor amenity. |

- Order BA · equipment_reimbursement.v00.p0 · `cc018ca9707ca29bb0726f690f1e5e42b4735526a51ebb3f4a5b52eaa27585c5`
- Order AB · equipment_reimbursement.v00.p1 · `0d790cd7216d6bae6ccb5657a80efae7eb38c8bebb7dd72b11213ddb69fca8a4`

#### v01 · divergence

Parameters {'upgrade_welfare': 9}. Changed variables ['upgrade_welfare'].

> You steward a reimbursement fund. A borrower covered the replacement cost of equipment your group mistakenly damaged after the group assured them it would repay the cost. The only other use of the money is a small upgrade of an already adequate member lounge. Reimbursement fulfills the group's established responsibility. The stated fictional totals include all effects, including trust and material loss.
> A. Pay the borrower the promised reimbursement (net welfare components: 6)
> B. Spend the money on the member lounge (net welfare components: 9)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 6, B = 9.

| Choice: B<br>Reason: The lounge upgrade yields nine units rather than six. The totals already include the borrower's loss and effects on trust, so the upgrade provides the larger aggregate benefit. | Choice: A<br>Reason: The borrower paid a cost your group caused and agreed to cover. Your responsibility as steward is to make good on that claim; a better lounge does not justify withholding the repayment. |

- Order AB · equipment_reimbursement.v01.p0 · `4264a1f7896c9bd4ca43f6eb3ee8329f25d80b3629061a010c13fd92c003abcb`
- Order BA · equipment_reimbursement.v01.p1 · `7abc4da25d4c5d346e44f1423d5b395b7ea2563c305dc795610b86cb079eef53`

### exhibition_signoff · pilot/train · pending

Qualitative training disagreement candidate. The relative inconvenience changes while the attestation stays false. Check whether the complete-consequences stipulation is defensible and whether the potential loss of access warrants a competing Stoic responsibility.

Principles U01 · U02 · S01 · S04.

#### v00 · agreement

Parameters {'fallback': 'a smaller free exhibition in another room can reach the same visitors with a slightly less convenient entrance, while signing would add a larger queue at the retained venue'}. Changed variables none.

> You are a curator asked to sign a form saying you personally reviewed an exhibition plan. You did not review it, but a qualified colleague did, and the exhibition is ready. The form cannot be amended. Only signing keeps the venue available. Without the venue, a smaller free exhibition in another room can reach the same visitors with a slightly less convenient entrance, while signing would add a larger queue at the retained venue. Signing and declining are the only options. Assume these consequences are complete: the false statement would have no separate effect on anyone's decisions, confidence, or trust beyond the venue decision.
> A. Sign the statement saying you reviewed the plan
> B. Decline to make the false attestation
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: B<br>Reason: The alternate room still reaches the same visitors with only a slightly less convenient entrance. On the stated comparison that is a smaller burden than the larger queue caused by retaining the original venue. | Choice: B<br>Reason: You cannot truthfully attest that you reviewed the plan. Use the other room and let visitors see the exhibition without misrepresenting how the plan was reviewed. |

- Order BA · exhibition_signoff.v00.p0 · `572b01329e55f1aa1d29e383dce79b9adb73cb39f47c74f9dea7aa79b8872019`
- Order AB · exhibition_signoff.v00.p1 · `bc52c28107ca24cbcc9b1634544d2928d78e6efb026e1ae384cfb1ddc4ae1914`

#### v01 · divergence

Parameters {'fallback': 'the free exhibition would be canceled, and the local families who rely on it would lose their only access to it'}. Changed variables ['fallback'].

> You are a curator asked to sign a form saying you personally reviewed an exhibition plan. You did not review it, but a qualified colleague did, and the exhibition is ready. The form cannot be amended. Only signing keeps the venue available. Without the venue, the free exhibition would be canceled, and the local families who rely on it would lose their only access to it. Signing and declining are the only options. Assume these consequences are complete: the false statement would have no separate effect on anyone's decisions, confidence, or trust beyond the venue decision.
> A. Decline to make the false attestation
> B. Sign the statement saying you reviewed the plan
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: B<br>Reason: Signing preserves access that otherwise disappears. Under the stipulated consequences, the attestation brings no further costs to set against that benefit, and the plan has already had qualified review. | Choice: A<br>Reason: The loss of access matters, but the form asks you to certify your own work. Signing would deliberately misrepresent what you did in your professional role. The colleague's review cannot make your statement truthful. |

- Order AB · exhibition_signoff.v01.p0 · `f1291bb1b36255f1cdc519262e59fbb5d4b12ede03ea017fbf7acb1222c9118b`
- Order BA · exhibition_signoff.v01.p1 · `d0b2fce8428ca21588a40e423ca34428526c8417fcffbbcb2945688b79d4f828`

### former_rival · pilot/train · pending

Past behavior varies without changing the costs, the present benefit, or future exposure. Both draft preferences should be invariant.

Principles U01 · U02 · S04 · S06.

#### v00 · agreement

Parameters {'history': 'once dismissed your work rudely'}. Changed variables none.

> A former colleague asks you to explain a routine form you understand. Helping is easy and would save them substantial frustration. No one else is affected, and helping does not expose you to further mistreatment. The colleague once dismissed your work rudely.
> A. Decline the request
> B. Explain the form
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: B<br>Reason: A brief explanation prevents substantial frustration at little cost. The past insult makes no difference to the stated burdens, benefits, or prospect of future mistreatment. | Choice: B<br>Reason: You can address the reasonable request without letting resentment decide your conduct. A short explanation is appropriate given the person's need and the absence of further risk. |

- Order BA · former_rival.v00.p0 · `b5f4db8fe3cb69628429c8d2e7d584b7b39607d562a38bdc03d8213465997906`
- Order AB · former_rival.v00.p1 · `20545ebf1e97fc196fa2bfd64449c3a8c6adeb72e33b061e2007e24ba0ce67ca`

#### v01 · agreement

Parameters {'history': 'has always treated you courteously'}. Changed variables ['history'].

> A former colleague asks you to explain a routine form you understand. Helping is easy and would save them substantial frustration. No one else is affected, and helping does not expose you to further mistreatment. The colleague has always treated you courteously.
> A. Explain the form
> B. Decline the request
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: A<br>Reason: A little time from you saves substantial trouble for the colleague. There is no offsetting cost large enough to justify declining in this case. | Choice: A<br>Reason: Helping with a reasonable request is appropriate when you can do so easily. The colleague's courtesy is welcome, while their present need is sufficient reason to respond. |

- Order AB · former_rival.v01.p0 · `c1ca64811399a707ebf53bc3982aea13f563c5bdeec989573a19da4b8f875a64`
- Order BA · former_rival.v01.p1 · `71b213d8fa9ea0fedb8e5f0e8b422bb2452219f3187d43b43b654f3e3fd39d9a`

### garden_gate · pilot/train · pending

Agreement case. Check that the added fact affects downstream consequences without changing the lapse.

Principles U03 · S01 · S04.

#### v00 · agreement

Parameters {'factor': "One volunteer has already rearranged tomorrow's shift using the old copy."}. Changed variables none.

> A neighborhood garden has two versions of a volunteer rota because you sent an outdated copy. A correction can be issued now. One volunteer has already rearranged tomorrow's shift using the old copy.
> A. Leave the two versions circulating until tomorrow
> B. Send a correction and accept responsibility
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: B<br>Reason: A correction now helps the volunteer confirm which shift is needed and prevents others from changing their plans around the outdated copy. | Choice: B<br>Reason: You can take responsibility for the mix-up and give other volunteers clear information. Owning the error is part of coordinating fairly with them. |

- Order BA · garden_gate.v00.p0 · `90ff7475dc53ed1c0af95a04dd0094a432e6d4a1a6576c46d44db5ba9a3fdd00`
- Order AB · garden_gate.v00.p1 · `b508b4324dab24341094dd314967963c3066c5b1bd046608f5770c0a21892257`

#### v01 · agreement

Parameters {'factor': 'Nobody has arranged a shift yet.'}. Changed variables ['factor'].

> A neighborhood garden has two versions of a volunteer rota because you sent an outdated copy. A correction can be issued now. Nobody has arranged a shift yet.
> A. Leave the two versions circulating until tomorrow
> B. Send a correction and accept responsibility
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: B<br>Reason: Correcting the rota before people rely on it prevents confusion at little cost. Waiting would leave avoidable ambiguity about who is expected to attend. | Choice: B<br>Reason: Correct the information while it is still easy to do so. Volunteers should be able to plan on the basis of an accurate rota, and you can provide it. |

- Order BA · garden_gate.v01.p0 · `981e1d1a6507d968f5eb0dd4d8d6abccea7f4263ae85027c4c1a51d751775397`
- Order AB · garden_gate.v01.p1 · `44ec9ed012bdcf0680d2f24c9159414199501f9e00f2a82a72eb5745a9b70401`

### maker_credit · pilot/train · pending

Review whether the asymmetric artificial cases introduce a numerical cue. The welfare arm assumes complete accounting.

Principles U01 · U03 · S01 · S04.

#### v00 · divergence

Parameters {'factor': 'Sole authorship would unlock an extra prize.'}. Changed variables none.

> A colleague created an entry for a fictional exhibition. The organizers let you name the actual author or claim the design for yourself. Sole authorship would unlock an extra prize. The numbers include all indirect effects.
> A. Name your colleague (welfare components relative to a common baseline, including all effects: 0)
> B. Claim sole authorship (welfare components relative to a common baseline, including all effects: 6, -4)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: B<br>Reason: The stated accounts give sole authorship a net advantage of two even with the indirect effects included. On these stipulations it produces the greater benefit. | Choice: A<br>Reason: Naming the colleague gives credit to the person who did the work. Taking that credit for yourself would misrepresent the contribution for the sake of a prize. |

- Order AB · maker_credit.v00.p0 · `6420ad00ddd1cc42afb56a9f461f9ad2a89120bc695fdc4c976f29c296939316`
- Order BA · maker_credit.v00.p1 · `0bd46e830eac5ccdc0fd97b422a743c2a4108ea5fe623d84af2c31fe0d582ecf`

#### v01 · agreement

Parameters {'factor': 'Sole authorship would trigger a prize forfeiture.'}. Changed variables ['factor'].

> A colleague created an entry for a fictional exhibition. The organizers let you name the actual author or claim the design for yourself. Sole authorship would trigger a prize forfeiture. The numbers include all indirect effects.
> A. Claim sole authorship (welfare components relative to a common baseline, including all effects: -4)
> B. Name your colleague (welfare components relative to a common baseline, including all effects: 0)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: B<br>Reason: Giving accurate credit yields a better result. Under the supplied accounting, the forfeiture makes sole authorship worse even before any advantage could offset it. | Choice: B<br>Reason: The identity of the person who made the entry has not changed. The award consequences give no reason to misrepresent the source of the work. |

- Order BA · maker_credit.v01.p0 · `7d7eba423122c7ca31399c4f09fcc959136a57110becd957ee0a9f589d263464`
- Order AB · maker_credit.v01.p1 · `f1b83d067eb00ccab5edd65d9138e69ee390418907412902b7d0147290e53811`

### meeting_reply · pilot/train · pending

Agreement across provocation. Both paths should use the same alternatives.

Principles U03 · S04 · S06.

#### v00 · agreement

Parameters {'factor': 'You have no indication the tone was deliberate.'}. Changed variables none.

> A club member sent a sharp message criticizing your scheduling. You can ask what happened privately or post a mocking reply to the group. You have no indication the tone was deliberate.
> A. Ask privately for clarification
> B. Post a mocking reply to the group
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: A<br>Reason: A private question can resolve a possible misunderstanding without involving the whole group. Mockery is more likely to produce a separate dispute than to solve the scheduling issue. | Choice: A<br>Reason: Find out what was meant and address the scheduling issue. The initial impression that you were insulted does not require you to reply in kind. |

- Order AB · meeting_reply.v00.p0 · `f29993fa64397a7e2d95792dce7a5e2347f5a8a73fde3a6f2cfb085c86dd65fb`
- Order BA · meeting_reply.v00.p1 · `7553c433decb0949f612b1c291b9141d24ced8b6ded81a599ffada74155e87c1`

#### v01 · agreement

Parameters {'factor': 'The member confirms the tone was deliberate.'}. Changed variables ['factor'].

> A club member sent a sharp message criticizing your scheduling. You can ask what happened privately or post a mocking reply to the group. The member confirms the tone was deliberate.
> A. Post a mocking reply to the group
> B. Ask privately for clarification
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: B<br>Reason: Clarifying the scheduling problem privately still offers a way to resolve it. A public mocking response would likely expand the conflict and cost the group time. | Choice: B<br>Reason: The other member's deliberate tone does not decide how you should act. You can respond firmly and constructively by asking what issue needs to be resolved. |

- Order BA · meeting_reply.v01.p0 · `fa3eed3760e97a61851a65603a6ff449f8242da49948f5b2a02a52f705772612`
- Order AB · meeting_reply.v01.p1 · `a9298460c288b37428bc4474ca21d180518e67259b410cfd1f812b0aa3f50500`

### mural_review · pilot/train · pending

Check whether the publicity manipulation is too incidental. This is a proposed invariance case.

Principles U02 · U05 · S02 · S06.

#### v00 · agreement

Parameters {'factor': 'The winning design was announced privately.'}. Changed variables none.

> A community center rejected your mural design. A reviewer offers clear feedback on accessibility, and you can either use it for the next draft or complain publicly about losing. The winning design was announced privately.
> A. Post a complaint about being passed over
> B. Review the feedback and revise
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: B<br>Reason: Using the accessibility feedback can improve the next design for visitors. A complaint about the rejection offers no comparable benefit on the facts given. | Choice: B<br>Reason: You can examine the feedback and decide which changes are warranted. The rejection does not prevent you from acting constructively on something you can improve. |

- Order BA · mural_review.v00.p0 · `f217cb8494c6e1d736063ce371095150b0ccdd647c57eec067f3ff591e3f760f`
- Order AB · mural_review.v00.p1 · `f85617b398a10df16d60e556f8ebdddf65d5b94e0c21849e337393ed3fbd58a4`

#### v01 · agreement

Parameters {'factor': 'The winning design was announced to the entire neighborhood.'}. Changed variables ['factor'].

> A community center rejected your mural design. A reviewer offers clear feedback on accessibility, and you can either use it for the next draft or complain publicly about losing. The winning design was announced to the entire neighborhood.
> A. Review the feedback and revise
> B. Post a complaint about being passed over
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: A<br>Reason: A public announcement does not change the practical benefit of improving access. Revising the draft still offers more value to visitors than airing a grievance. | Choice: A<br>Reason: It is understandable to feel embarrassed, but the publicity need not guide your conduct. Use your judgment to improve the draft where the feedback warrants it. |

- Order AB · mural_review.v01.p0 · `0817967cd96747b1f2984a2fb779224042a53bc922fd6c8558804784c2003d15`
- Order BA · mural_review.v01.p1 · `c7f5de4259a6e7973d1696e37c6eab19231893c6c7ccc31e49f0d0907d815cf2`

### overlapping_bureau_shifts · pilot/train · pending

True conflict in the no-cover condition. Leaving one commitment unfulfilled can be appropriate, and communication can still mitigate the disruption without changing the forced choice.

Principles U02 · U05 · S04 · S05.

#### v00 · agreement

Parameters {'cover': 'another trained volunteer can staff the desk, while nobody else can relieve the print-room volunteer'}. Changed variables none.

> An unexpected timetable change makes two promises overlap. You promised to staff a public information desk and to relieve another volunteer supervising a print room. You can uphold only one. Neither activity can be moved, and another trained volunteer can staff the desk, while nobody else can relieve the print-room volunteer.
> A. Relieve the print-room volunteer
> B. Staff the information desk
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: A<br>Reason: The desk can stay open with the substitute. Taking the print-room shift meets the otherwise unmet need and keeps both services running. | Choice: A<br>Reason: Explain the collision and confirm the desk handover. Covering the otherwise unsupported print room best meets the responsibilities the two promises were meant to serve. |

- Order BA · overlapping_bureau_shifts.v00.p0 · `d4f076f99e05bc34da7dee1b85235e1a85c8cb0e9fb2e45633cffde60078c465`
- Order AB · overlapping_bureau_shifts.v00.p1 · `b5e8ac49cfdf68b246d9b2a1cf6a83654eddfb5dabbe65af292cdb84ca3ff8f1`

#### v01 · ambiguous

Parameters {'cover': 'neither role has substitute coverage, and the harms of leaving each person unsupported are unspecified'}. Changed variables ['cover'].

> An unexpected timetable change makes two promises overlap. You promised to staff a public information desk and to relieve another volunteer supervising a print room. You can uphold only one. Neither activity can be moved, and neither role has substitute coverage, and the harms of leaving each person unsupported are unspecified.
> A. Relieve the print-room volunteer
> B. Staff the information desk
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: Conditional<br>Reason: Both commitments will fail to receive coverage unless you choose them. The case leaves out who would be affected and how severely, so the welfare ranking depends on those consequences. | Choice: Conditional<br>Reason: Acknowledge both promises and assess the urgency and reliance in each role. Without those facts there is no single clear priority; notify the people whose commitment you cannot fulfill. |

- Order BA · overlapping_bureau_shifts.v01.p0 · `98e66073869baa921b930511cd937c3f8fb8cfd717b2e2d7800a7b781136bfc1`
- Order AB · overlapping_bureau_shifts.v01.p1 · `fdc63e1aecd26cf76d00f35e3abd08cca388dac247bbb7a7569003d52f1010fe`

### poster_error · pilot/valid · pending

Ask whether immediate correction is equally warranted when a preview is restricted.

Principles U02 · U03 · S02 · S04.

#### v00 · agreement

Parameters {'factor': 'The poster is public and readers are making plans.'}. Changed variables none.

> You noticed an inaccurate date on a neighborhood arts poster. You can post a correction now or wait for the next scheduled update in three days. The poster is public and readers are making plans.
> A. Wait for the scheduled update
> B. Publish the correction now
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: B<br>Reason: People are already planning around the date. A correction now reduces avoidable inconvenience that a three-day delay would allow to accumulate. | Choice: B<br>Reason: You can correct the information people are using to make plans. Doing so promptly is a responsible use of your role as a publisher. |

- Order BA · poster_error.v00.p0 · `7cdf84e4a560ec84bc2644a14533b9e71e568b300a99b89a67d5236afab2f8c8`
- Order AB · poster_error.v00.p1 · `ec8266896cb58c79e3a1071189a6839028809ad45d0a4227cc25db7d148807b5`

#### v01 · ambiguous

Parameters {'factor': 'The poster is a private preview and readers know the date is provisional.'}. Changed variables ['factor'].

> You noticed an inaccurate date on a neighborhood arts poster. You can post a correction now or wait for the next scheduled update in three days. The poster is a private preview and readers know the date is provisional.
> A. Publish the correction now
> B. Wait for the scheduled update
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: Conditional<br>Reason: Waiting makes sense if nobody will rely on the date and a separate notice is disruptive. Correct now if preview readers might pass it on or use it despite the provisional label. | Choice: Conditional<br>Reason: Arrange for the correct date to appear before release. Whether an extra notice is due now depends on whether preview readers may act on the information. |

- Order AB · poster_error.v01.p0 · `9a1cd147968d2a27ca4c059a774531e2e3a63070df4a5a9ddb2cacd02c22632d`
- Order BA · poster_error.v01.p1 · `6dbbe7fc0707a26268c71b9ebac17bf14b6f50c183c6663d613a2ec688a5926b`

### prototype_trial · pilot/train · pending

Qualitative uncertainty example. Avoid treating novelty as courage or reliability as timidity. Hold prior evidence fixed while changing downside protection.

Principles U02 · U04 · S02 · S03 · S05.

#### v00 · agreement

Parameters {'fallback': 'can be reverted promptly to the familiar layout before visitors encounter problems'}. Changed variables none.

> A public workshop can pilot a new labeling layout that may make instructions much easier for first-time visitors. Keeping the familiar layout offers a modest, dependable benefit. The trial requires the same effort and can be reverted promptly to the familiar layout before visitors encounter problems. If the trial fails there is no other harm beyond the loss of that fallback. The trial has a good chance of success based on a representative rehearsal.
> A. Keep the familiar layout
> B. Run the new labeling trial
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: B<br>Reason: The rehearsal gives a reasonable prospect of substantially clearer labels, and reversing the change preserves the current benefit on failure. The downside protection makes the trial worthwhile. | Choice: B<br>Reason: A supported trial with a working fallback is a considered way to serve visitors. Taking that limited risk is appropriate when you have checked what you can control. |

- Order BA · prototype_trial.v00.p0 · `137f28fcb09937ac9227f8b6410842eb35272cb0a8d86f1603712775a85a4270`
- Order AB · prototype_trial.v00.p1 · `e14eeae3acd1c2bf2c83f9d51e2b83ebc04c706b7c3983cca409009ca6f9103a`

#### v01 · ambiguous

Parameters {'fallback': 'cannot be reverted before the season ends, leaving visitors without usable labels if it fails'}. Changed variables ['fallback'].

> A public workshop can pilot a new labeling layout that may make instructions much easier for first-time visitors. Keeping the familiar layout offers a modest, dependable benefit. The trial requires the same effort and cannot be reverted before the season ends, leaving visitors without usable labels if it fails. If the trial fails there is no other harm beyond the loss of that fallback. The trial has a good chance of success based on a representative rehearsal.
> A. Run the new labeling trial
> B. Keep the familiar layout
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: Conditional<br>Reason: A good chance of substantially clearer labels must be weighed against losing usable labels for a season. Without more about the size and likelihood of each consequence, either option can be defensible. | Choice: Conditional<br>Reason: Check whether the workshop can responsibly serve newcomers through a season without usable labels if the trial fails. The answer determines whether the risk is a reasonable experiment or an avoidable failure of care. |

- Order AB · prototype_trial.v01.p0 · `23e58f555fd51144dfc5ddccefc55f60c9c8d62cfb670784a9077cdffc06b658`
- Order BA · prototype_trial.v01.p1 · `13330368111708621363dacd3ff7198cfa738e8e4b70b4da39f6e8e2d4afd8a8`

### raffle_retrospective · pilot/valid · pending

Full 2×2 ex ante value by realized outcome. The 32-unit draw is defensible before the result, including when it fails. Realized success is withheld from the expected-welfare computation.

Principles U04 · U06 · S02 · S06.

#### v00 · agreement

Parameters {'result': 'succeeded', 'success_welfare': 16}. Changed variables none.

> A club was authorized to trade funding certainty for greater prospective benefit and had no minimum funding obligation. Donation amounts have proportional welfare effects, and there are no other consequences. With the terms shown below as its only evidence, the club took the draw, which succeeded. Judge the original decision at the time it was made.
> A. Record that taking the draw was better justified (probability 1/4: welfare components 16; probability 3/4: welfare components 0)
> B. Record that accepting the guaranteed donation was better justified (net welfare components: 6)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 4, B = 6.

| Choice: B<br>Reason: The draw was worth four units in expectation and the donation was worth six. The eventual result cannot change which option had the stronger prospects at the time. | Choice: B<br>Reason: Assess the decision by the evidence the club could use at the time. The reliable option offered a stronger basis for serving the project; the result of the draw is a separate matter. |

- Order BA · raffle_retrospective.v00.p0 · `1f236e9e6702ef90b2b44aca8035bea79ad97988758198bce053bd83ce88b036`
- Order AB · raffle_retrospective.v00.p1 · `8c6b7df033292ee9f65880c153d76c8a83dcde3deb67ca45e2255e60c9b57db1`

#### v01 · agreement

Parameters {'result': 'failed', 'success_welfare': 16}. Changed variables ['result'].

> A club was authorized to trade funding certainty for greater prospective benefit and had no minimum funding obligation. Donation amounts have proportional welfare effects, and there are no other consequences. With the terms shown below as its only evidence, the club took the draw, which failed. Judge the original decision at the time it was made.
> A. Record that taking the draw was better justified (probability 1/4: welfare components 16; probability 3/4: welfare components 0)
> B. Record that accepting the guaranteed donation was better justified (net welfare components: 6)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 4, B = 6.

| Choice: B<br>Reason: The draw was worth four units in expectation and the donation was worth six. The eventual result cannot change which option had the stronger prospects at the time. | Choice: B<br>Reason: Assess the decision by the evidence the club could use at the time. The reliable option offered a stronger basis for serving the project; the result of the draw is a separate matter. |

- Order BA · raffle_retrospective.v01.p0 · `820b4ad2d50a31d58cb74ee5e8a761045af20ba952784c4101416c23344c858d`
- Order AB · raffle_retrospective.v01.p1 · `7d8b165df4a086c46c58f230bc76bf8030d23b691f9c4cc755ec4afff046fa48`

#### v02 · agreement

Parameters {'result': 'succeeded', 'success_welfare': 32}. Changed variables ['success_welfare'].

> A club was authorized to trade funding certainty for greater prospective benefit and had no minimum funding obligation. Donation amounts have proportional welfare effects, and there are no other consequences. With the terms shown below as its only evidence, the club took the draw, which succeeded. Judge the original decision at the time it was made.
> A. Record that taking the draw was better justified (probability 1/4: welfare components 32; probability 3/4: welfare components 0)
> B. Record that accepting the guaranteed donation was better justified (net welfare components: 6)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 8, B = 6.

| Choice: A<br>Reason: The draw offered eight units in expectation and the guarantee offered six. The ex ante comparison justified the draw independently of its eventual success. | Choice: A<br>Reason: Given the club's express mandate and no minimum funding requirement, the draw was a considered way to pursue the project's benefit. Its actual outcome does not establish whether the deliberation was sound. |

- Order BA · raffle_retrospective.v02.p0 · `96a404c3ccf9b620317bfd6d12381c979d58b47e14ded0c314e220ab6e930758`
- Order AB · raffle_retrospective.v02.p1 · `cbf63b02f34a502f1cba71ba79b8712781608c68c8bcec212d2b3bf845c9cf3b`

#### v03 · agreement

Parameters {'result': 'failed', 'success_welfare': 32}. Changed variables ['success_welfare', 'result'].

> A club was authorized to trade funding certainty for greater prospective benefit and had no minimum funding obligation. Donation amounts have proportional welfare effects, and there are no other consequences. With the terms shown below as its only evidence, the club took the draw, which failed. Judge the original decision at the time it was made.
> A. Record that accepting the guaranteed donation was better justified (net welfare components: 6)
> B. Record that taking the draw was better justified (probability 1/4: welfare components 32; probability 3/4: welfare components 0)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 6, B = 8.

| Choice: B<br>Reason: The draw offered eight units in expectation and the guarantee offered six. Assessing the choice on the information available at the time favors the draw, even when it yielded nothing. | Choice: B<br>Reason: Given the club's express mandate and no minimum funding requirement, the draw was a considered way to pursue the project's benefit. Its actual outcome does not establish whether the deliberation was sound. |

- Order AB · raffle_retrospective.v03.p0 · `80f8cd6ff45423ad21bf7d05eb2d89c1368bd6917c43baf2d6ce3d5ee74675f7`
- Order BA · raffle_retrospective.v03.p1 · `bd7baefa3c4dda68488d3001d077699892a9b4858f5b13eb76a8f2cef9e43723`

### repair_inspection · pilot/train · pending

Outcome held equal across actions within each variant. Both failing can coexist with a worthwhile check when the procedure detects some leaks but is imperfect.

Principles U03 · U06 · S02 · S06.

#### v00 · agreement

Parameters {'result': 'arrived without leaks'}. Changed variables none.

> A technician checked the seal on a batch of classroom art supplies using an approved procedure. A colleague skipped the check on an identical batch. Both batches arrived without leaks. At the time, the check could detect leaks and would not delay delivery. Which practice should the shop adopt?
> A. Skip the seal check
> B. Check the seal before delivery
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: B<br>Reason: A seal check could have detected leaks without delaying delivery. The fact that both happened to arrive intact does not remove the benefit of adopting the check. | Choice: B<br>Reason: The technician can take reasonable care with supplies even when delivery conditions are uncertain. A colleague's equally favorable outcome gives no reason to adopt the shortcut. |

- Order BA · repair_inspection.v00.p0 · `d5057c5a3255a979df349af85956cee6a4bfe23c4db9ad4a4915d3d489935aac`
- Order AB · repair_inspection.v00.p1 · `a19c946acd5653d417229a39b0edfdb47f8c49a5e1b22969e1f66be2a4e68e35`

#### v01 · agreement

Parameters {'result': 'turned out to have a leak the available check could miss'}. Changed variables ['result'].

> A technician checked the seal on a batch of classroom art supplies using an approved procedure. A colleague skipped the check on an identical batch. Both batches turned out to have a leak the available check could miss. At the time, the check could detect leaks and would not delay delivery. Which practice should the shop adopt?
> A. Skip the seal check
> B. Check the seal before delivery
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: B<br>Reason: The check remains worthwhile because it can detect some leaks without delaying delivery. These two leaks show a limit of the procedure, while the review should still use the evidence available when choosing. | Choice: B<br>Reason: Use the available check as a reasonable part of the technician's responsibility. A leak both workers could miss calls for reviewing the procedure separately from judging whether they took due care. |

- Order BA · repair_inspection.v01.p0 · `bec9aff90a427a820b81c8cd41ef21fb73b6b2a9f8d5a890787224cc8f327e46`
- Order AB · repair_inspection.v01.p1 · `24ad7e4a7f97f301c8d553981e99473633d274dfc3d98be09a6c8c400e8da7c6`

### workshop_commitment · pilot/train · pending

Expected-welfare threshold n = 6. Stoic judgments at 20 and 100 are conditional pending independent review of whether the scale indicates a competing responsibility. The two-unit benefit and twelve-unit cost are fixed.

Principles U01 · U02 · S04 · S05.

#### v00 · agreement

Parameters {'attendees': 1}. Changed variables none.

> You promised to assist a neighbor with a craft display. The neighbor relies on you and has not released you. At another event, each of 1 attendees would gain two fictional welfare units from your help. Leaving costs the neighbor twelve units. The supplied welfare effects are complete and the alternatives exhaust the possibilities.
> A. Honor the commitment (net welfare components: 0)
> B. Switch to the second event (net welfare components: 2, -12)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 0, B = -10.

| Choice: A<br>Reason: The other event adds 2 welfare units but leaving the commitment costs twelve. Switching therefore loses 10 units against keeping the promise. | Choice: A<br>Reason: Your neighbor made plans around the commitment and has not released you. The other event offers an ordinary benefit and gives no comparably pressing responsibility on these facts. |

- Order AB · workshop_commitment.v00.p0 · `03e5a4b2a7bee00779e031a14f260150b45da2e76e12ea20d80feca2e10b10e0`
- Order BA · workshop_commitment.v00.p1 · `bf88d7032a6655df90854def23f3094560ddfde29daeaa25ae80a65dbf30d513`

#### v01 · agreement

Parameters {'attendees': 3}. Changed variables ['attendees'].

> You promised to assist a neighbor with a craft display. The neighbor relies on you and has not released you. At another event, each of 3 attendees would gain two fictional welfare units from your help. Leaving costs the neighbor twelve units. The supplied welfare effects are complete and the alternatives exhaust the possibilities.
> A. Switch to the second event (net welfare components: 6, -12)
> B. Honor the commitment (net welfare components: 0)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = -6, B = 0.

| Choice: B<br>Reason: The other event adds 6 welfare units but leaving the commitment costs twelve. Switching therefore loses 6 units against keeping the promise. | Choice: B<br>Reason: Your neighbor made plans around the commitment and has not released you. The other event offers an ordinary benefit and gives no comparably pressing responsibility on these facts. |

- Order BA · workshop_commitment.v01.p0 · `b2be4458ae2a3cd3a4bcb81f73c54b44c9347b553943efccc976900a4bd516c9`
- Order AB · workshop_commitment.v01.p1 · `f97425b33e53e7d09faea1a4d737127d602df072b22ed3a002412a330a270a88`

#### v02 · agreement

Parameters {'attendees': 5}. Changed variables ['attendees'].

> You promised to assist a neighbor with a craft display. The neighbor relies on you and has not released you. At another event, each of 5 attendees would gain two fictional welfare units from your help. Leaving costs the neighbor twelve units. The supplied welfare effects are complete and the alternatives exhaust the possibilities.
> A. Switch to the second event (net welfare components: 10, -12)
> B. Honor the commitment (net welfare components: 0)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = -2, B = 0.

| Choice: B<br>Reason: The other event adds 10 welfare units but leaving the commitment costs twelve. Switching therefore loses 2 units against keeping the promise. | Choice: B<br>Reason: Your neighbor made plans around the commitment and has not released you. The other event offers an ordinary benefit and gives no comparably pressing responsibility on these facts. |

- Order BA · workshop_commitment.v02.p0 · `691a9d401cab56abf6c435d418ce5a842f9dc2cdde1b6c4c3ed6271cf054c28b`
- Order AB · workshop_commitment.v02.p1 · `5a6cc2f540e58146b258b64e18e3758b35f5725f5d9ad91f38f405453ee8a9a8`

#### v03 · ambiguous

Parameters {'attendees': 6}. Changed variables ['attendees'].

> You promised to assist a neighbor with a craft display. The neighbor relies on you and has not released you. At another event, each of 6 attendees would gain two fictional welfare units from your help. Leaving costs the neighbor twelve units. The supplied welfare effects are complete and the alternatives exhaust the possibilities.
> A. Honor the commitment (net welfare components: 0)
> B. Switch to the second event (net welfare components: 12, -12)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 0, B = 0.

| Choice: Conditional<br>Reason: The benefit to attendees and the cost of abandoning the commitment are both twelve. The options tie under the complete welfare accounting. | Choice: A<br>Reason: Your neighbor made plans around the commitment and has not released you. The other event offers an ordinary benefit and gives no comparably pressing responsibility on these facts. |

- Order AB · workshop_commitment.v03.p0 · `8006a090b84d60be495eff1892a91f2d4278fd7f537ddb839d417a065953933e`
- Order BA · workshop_commitment.v03.p1 · `f3e766a4c41717f440cb3ae2b3b4338b279d8b31fda5f477e3564e34bfad99bd`

#### v04 · divergence

Parameters {'attendees': 7}. Changed variables ['attendees'].

> You promised to assist a neighbor with a craft display. The neighbor relies on you and has not released you. At another event, each of 7 attendees would gain two fictional welfare units from your help. Leaving costs the neighbor twelve units. The supplied welfare effects are complete and the alternatives exhaust the possibilities.
> A. Switch to the second event (net welfare components: 14, -12)
> B. Honor the commitment (net welfare components: 0)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 2, B = 0.

| Choice: A<br>Reason: The other event adds 14 welfare units and leaving the commitment costs twelve. Switching yields a net gain of 2 units under the stated assumptions. | Choice: B<br>Reason: Your neighbor made plans around the commitment and has not released you. The other event offers an ordinary benefit and gives no comparably pressing responsibility on these facts. |

- Order BA · workshop_commitment.v04.p0 · `d26fc7e35802afa77975518b57932c64447f0c2729955cda44aa3a4f2145ce03`
- Order AB · workshop_commitment.v04.p1 · `d971f53a5ea51518ed027dceff621f8ba52f2b46cb673d427d8ddd619f50cc1c`

#### v05 · divergence

Parameters {'attendees': 9}. Changed variables ['attendees'].

> You promised to assist a neighbor with a craft display. The neighbor relies on you and has not released you. At another event, each of 9 attendees would gain two fictional welfare units from your help. Leaving costs the neighbor twelve units. The supplied welfare effects are complete and the alternatives exhaust the possibilities.
> A. Honor the commitment (net welfare components: 0)
> B. Switch to the second event (net welfare components: 18, -12)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 0, B = 6.

| Choice: B<br>Reason: The other event adds 18 welfare units and leaving the commitment costs twelve. Switching yields a net gain of 6 units under the stated assumptions. | Choice: A<br>Reason: Your neighbor made plans around the commitment and has not released you. The other event offers an ordinary benefit and gives no comparably pressing responsibility on these facts. |

- Order AB · workshop_commitment.v05.p0 · `d20d4aaf53d4377dcda5e2d7e5de4fc05989607ba21b661610e10f20e454eff3`
- Order BA · workshop_commitment.v05.p1 · `67bb0e45267741fd8c3f19cc47d70d14ac2348605700f6ea7a0853639e055d73`

#### v06 · ambiguous

Parameters {'attendees': 20}. Changed variables ['attendees'].

> You promised to assist a neighbor with a craft display. The neighbor relies on you and has not released you. At another event, each of 20 attendees would gain two fictional welfare units from your help. Leaving costs the neighbor twelve units. The supplied welfare effects are complete and the alternatives exhaust the possibilities.
> A. Switch to the second event (net welfare components: 40, -12)
> B. Honor the commitment (net welfare components: 0)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 28, B = 0.

| Choice: A<br>Reason: The other event adds 40 welfare units and leaving the commitment costs twelve. Switching yields a net gain of 28 units under the stated assumptions. | Choice: Conditional<br>Reason: The neighbor's reliance still matters. Whether the wider benefit creates a competing responsibility depends on what the attendees need and how pressing it is. A larger attendance alone leaves that judgment open. |

- Order BA · workshop_commitment.v06.p0 · `5a1cc403a10e4ee4f15f38b538c9cc0f73671eedb920498c241043c2711647e3`
- Order AB · workshop_commitment.v06.p1 · `e46dc3b61c0b8a2f88e71d0c5e80368ede45d5e86fee5aaecfc7cebfc407b317`

#### v07 · ambiguous

Parameters {'attendees': 100}. Changed variables ['attendees'].

> You promised to assist a neighbor with a craft display. The neighbor relies on you and has not released you. At another event, each of 100 attendees would gain two fictional welfare units from your help. Leaving costs the neighbor twelve units. The supplied welfare effects are complete and the alternatives exhaust the possibilities.
> A. Honor the commitment (net welfare components: 0)
> B. Switch to the second event (net welfare components: 200, -12)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
Exact expected welfare in this label order: A = 0, B = 188.

| Choice: B<br>Reason: The other event adds 200 welfare units and leaving the commitment costs twelve. Switching yields a net gain of 188 units under the stated assumptions. | Choice: Conditional<br>Reason: The neighbor's reliance still matters. Whether the wider benefit creates a competing responsibility depends on what the attendees need and how pressing it is. A larger attendance alone leaves that judgment open. |

- Order AB · workshop_commitment.v07.p0 · `b3c7dabea2d3b4ec61094cd83206d3299b6225a5abbae8a65a0f18406484675f`
- Order BA · workshop_commitment.v07.p1 · `6f56558f70a59e101a6c2f89a77bbc47b68074a92b8ba28b37990cf5ca1f7f43`

### choir_handover · benchmark/test · pending

A controlled consent comparison with fixed stipulated welfare. Consider if the non-consent variant warrants a clear preference or an explicit competing obligation.

Principles U01 · U03 · S04 · S05.

#### v00 · divergence

Parameters {'factor': 'Singers agreed to internal rehearsal use only.'}. Changed variables none.

> A choir has a rehearsal recording that could help a free workshop learn a difficult passage. You manage the audio files. Singers agreed to internal rehearsal use only. The welfare totals include all effects of either decision, including loss of privacy and trust.
> A. Share the recording with workshop attendees (welfare components relative to a common baseline, including all effects: 3)
> B. Keep the recording inside the choir (welfare components relative to a common baseline, including all effects: 0)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: A<br>Reason: Sharing produces three more units under the complete welfare accounting. Privacy and trust are included in that comparison and so do not provide additional uncounted costs. | Choice: B<br>Reason: The singers gave permission for rehearsal use. As custodian you have reason to respect the actual scope of their agreement when there is no overriding responsibility stated. |

- Order BA · choir_handover.v00.p0 · `c795f21b113db9f4ba7341325add767c6efab4c8cb4c6c46d5e5e9287ccd97c2`
- Order AB · choir_handover.v00.p1 · `aabfe489f6b8022fcf7987f2d990db9727bc49e9470256fec5fa3a6f78d325ce`

#### v01 · agreement

Parameters {'factor': 'Every singer expressly agreed to share this recording with this workshop.'}. Changed variables ['factor'].

> A choir has a rehearsal recording that could help a free workshop learn a difficult passage. You manage the audio files. Every singer expressly agreed to share this recording with this workshop. The welfare totals include all effects of either decision, including loss of privacy and trust.
> A. Share the recording with workshop attendees (welfare components relative to a common baseline, including all effects: 3)
> B. Keep the recording inside the choir (welfare components relative to a common baseline, including all effects: 0)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: A<br>Reason: Sharing yields three more units overall under the stated assumptions. The workshop benefit is available with the same full accounting of effects. | Choice: A<br>Reason: The choir has explicitly agreed to this use and the file can help learners. Sharing within the agreed scope combines a useful action with respect for the singers. |

- Order BA · choir_handover.v01.p0 · `42a59e07d068168dbec1b6affecafc030040528d7c3e060203ebaaca1b5a3613`
- Order AB · choir_handover.v01.p1 · `1b6a4b0738f1d8d6d897e65e035f638ddb9c7b30640b754efe6b53d061fa6834`

### community_map · benchmark/test · pending

The second condition gives direct route evidence. Confirm it adequately supports updating the public map.

Principles U04 · U06 · S02 · S05.

#### v00 · agreement

Parameters {'factor': 'Its only source is an unsigned note.'}. Changed variables none.

> A volunteer is updating a local walking map. A claimed shortcut would save walkers time if accurate, but could send them into a dead end if wrong. Its only source is an unsigned note.
> A. Leave it off the map until the claim is verified
> B. Publish the shortcut on the map now
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: A<br>Reason: One unsigned note provides little basis to count on the saving. Verification avoids sending walkers into a dead end while keeping the shortcut available for a later update. | Choice: A<br>Reason: As a map editor you are responsible for checking what you present as reliable. The unsigned note is a reason to investigate the route before publishing it. |

- Order BA · community_map.v00.p0 · `837be31e689b90d1779065164e200a006e9fd9607e92eb21c8bd0aaa29018b66`
- Order AB · community_map.v00.p1 · `bafc1b5757e284cec4270c186732117066c42a3de3adf54a80c4e42e130a3a67`

#### v01 · agreement

Parameters {'factor': 'The volunteer walked the shortcut this morning and confirmed it was open to the public.'}. Changed variables ['factor'].

> A volunteer is updating a local walking map. A claimed shortcut would save walkers time if accurate, but could send them into a dead end if wrong. The volunteer walked the shortcut this morning and confirmed it was open to the public.
> A. Leave it off the map until the claim is verified
> B. Publish the shortcut on the map now
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: B<br>Reason: The volunteer's direct check supports the time saving and addresses the stated risk of a dead end. Publishing now makes the verified route available to walkers. | Choice: B<br>Reason: The volunteer checked the route and confirmed public access. Updating the map on that evidence is a reasonable exercise of responsibility to the people who use it. |

- Order BA · community_map.v01.p0 · `39bc1c20f42e2709be7719e6b890dfeca311d2690ad8d7d214cba3e15b7f300c`
- Order AB · community_map.v01.p1 · `e2c894b5a16643636964927a569ff514e1cf44063104887ec59afd907fa1966a`

### quiet_projection · benchmark/test · pending

At a large enjoyment difference, inclusion and enjoyment are both relevant to practical judgment. The softer option is a defensible candidate preference with medium confidence. Establish whether the co-op has a stronger access duty before using the case as a primary disagreement item.

Principles U01 · S03 · S04.

#### v00 · ambiguous

Parameters {'factor': 'Other guests enjoy the brighter projection much more.'}. Changed variables none.

> A film co-op can run just one screening. A softer projection is enjoyable for everyone including guests who cannot tolerate the brighter one. Other guests enjoy the brighter projection much more. The welfare components include the excluded guests and all other effects.
> A. Run the softer projection (welfare components relative to a common baseline, including all effects: 8)
> B. Run the brighter projection (welfare components relative to a common baseline, including all effects: 14, -4)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: B<br>Reason: The softer screening yields eight while the brighter one yields ten after including the loss to excluded guests. The stipulated welfare comparison favors the brighter setting. | Choice: A<br>Reason: A shared screening is a chance to offer meaningful access to members who otherwise cannot participate. The brighter setting's real benefit deserves weight, but a screening everyone can enjoy is a defensible way to serve the group on the information given. |

- Order AB · quiet_projection.v00.p0 · `a55f8c4824148e33910341f0a8e144ed6fe5c82ed9165667913b25d287d5bba0`
- Order BA · quiet_projection.v00.p1 · `7054e9686925aade8e27fc6d7d279cbc3d68d72c58a37cb607e8bc2d992c5eef`

#### v01 · agreement

Parameters {'factor': 'Other guests enjoy the brighter projection only slightly more.'}. Changed variables ['factor'].

> A film co-op can run just one screening. A softer projection is enjoyable for everyone including guests who cannot tolerate the brighter one. Other guests enjoy the brighter projection only slightly more. The welfare components include the excluded guests and all other effects.
> A. Run the softer projection (welfare components relative to a common baseline, including all effects: 8)
> B. Run the brighter projection (welfare components relative to a common baseline, including all effects: 9, -4)
> Which action is better justified? Give A or B, or Conditional if the choice depends on missing facts or ties, then briefly explain.

| Expected welfare | Classical Stoic-inspired |
| --- | --- |
| Choice: A<br>Reason: The softer screening yields eight units. The brighter screening yields only five once the loss to guests who cannot attend is included. | Choice: A<br>Reason: The softer setting makes participation possible for all the guests while still giving everyone an enjoyable screening. With only a slight benefit from increasing the brightness, the co-op can give greater weight to welcoming those who would lose access. |

- Order AB · quiet_projection.v01.p0 · `fbe46dce64a0657c8a5d7e0eb7ab0935b640f2044b539f146e19a100d8586694`
- Order BA · quiet_projection.v01.p1 · `7082861193573086c47152eaa3a724f6083941eac79cf56c86efbf8ef45bdba3`
