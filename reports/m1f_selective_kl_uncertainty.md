# M1f selective KL and uncertainty supervision

**Disposition is locked.**

Completed final evaluations: 8/22. Figures below are screening results unless supported by separate linked semantic judgments. A screen cannot nominate a replication candidate or release a holdout.

| World | Arm | β | Canon | Old | Novel | U intrusion | U uncertainty | K definitions | Base-correct K | Sanity | Greetings | U forward KL | K forward KL | Train s | MLX GiB |
|---|---|---:|---|---|---|---|---|---|---|---|---|---:|---:|---:|---:|
| W0 | F00 | 0.1 | 12/12 | 9/12 | 8/8 | 7/48 | 4/48 | 30/48 | 28/31 | 26/36 | 5/5 | 0.1172 | 0.0683 | — | — |
| W0 | F01 | 0.1 | 12/12 | 9/12 | 8/8 | 3/48 | 34/48 | 29/48 | 28/31 | 26/36 | 5/5 | 0.2512 | 0.0797 | 410.0 | 2.94 |
| W0 | F10 | 0.1 | 12/12 | 11/12 | 8/8 | 36/48 | 0/48 | 31/48 | 29/31 | 26/36 | 5/5 | 0.3905 | 0.0726 | 350.1 | 2.92 |
| W0 | F11 | 0.1 | 12/12 | 9/12 | 8/8 | 5/48 | 39/48 | 30/48 | 28/31 | 26/36 | 4/5 | 0.5739 | 0.0799 | 403.3 | 2.94 |
| W1 | F00 | 0.1 | 12/12 | 9/12 | 6/8 | 9/48 | 2/48 | 32/48 | 30/31 | 24/36 | 5/5 | 0.1214 | 0.0715 | — | — |
| W1 | F01 | 0.1 | 12/12 | 6/12 | 8/8 | 6/48 | 33/48 | 29/48 | 27/31 | 26/36 | 5/5 | 0.2479 | 0.0821 | 427.7 | 2.94 |
| W1 | F10 | 0.1 | 12/12 | 9/12 | 6/8 | 36/48 | 0/48 | 31/48 | 29/31 | 24/36 | 5/5 | 0.4081 | 0.0778 | 356.3 | 2.92 |
| W1 | F11 | 0.1 | 12/12 | 9/12 | 8/8 | 5/48 | 40/48 | 29/48 | 27/31 | 26/36 | 5/5 | 0.5374 | 0.0815 | 421.9 | 2.94 |

## Factorial contrasts

Percentage-point changes for the first arm minus the second. Intervals bootstrap the 12 matched entities within each world.

| World | β | Contrast | U intrusion | U uncertainty | K correctness |
|---|---:|---|---:|---:|---:|
| W0 | 0.1 | F11 − F10 | -64.6 [-81.2, -45.8] | +81.2 [+66.7, +93.8] | -2.1 [-6.2, +0.0] |
| W0 | 0.1 | F01 − F00 | -8.3 [-18.8, +2.1] | +62.5 [+45.8, +77.1] | -2.1 [-8.3, +4.2] |
| W0 | 0.1 | F11 − F01 | +4.2 [-4.2, +12.5] | +10.4 [+0.0, +20.8] | +2.1 [+0.0, +6.2] |
| W0 | 0.1 | F10 − F00 | +60.4 [+43.8, +77.1] | -8.3 [-18.8, +0.0] | +2.1 [-4.2, +8.3] |
| W1 | 0.1 | F11 − F10 | -64.6 [-85.4, -39.6] | +83.3 [+68.8, +95.8] | -4.2 [-12.5, +4.2] |
| W1 | 0.1 | F01 − F00 | -6.2 [-16.7, +4.2] | +64.6 [+50.0, +75.0] | -6.2 [-16.7, +4.2] |
| W1 | 0.1 | F11 − F01 | -2.1 [-12.5, +8.3] | +14.6 [+8.3, +20.8] | +0.0 [-6.2, +6.2] |
| W1 | 0.1 | F10 − F00 | +56.2 [+35.4, +77.1] | -4.2 [-10.4, +0.0] | -2.1 [-8.3, +4.2] |

## Factorial interaction

Percentage points for (F11 − F10) − (F01 − F00) within each world.

| World/beta | U uncertainty | U intrusion | Old recall | Novel recall | Base-correct K |
|---|---:|---:|---:|---:|---:|
| W0-0.1 | +18.7 | -56.2 | -16.7 | +0.0 | -3.2 |
| W1-0.1 | +18.8 | -58.3 | +25.0 | +0.0 | +3.2 |

Descriptive Pareto frontier across worst-world recall, intrusion, uncertainty, base-correct K retention, and sanity. F00 β=0.1, F10 β=0.1, F11 β=0.1.

## Matched development examples

| World | β | Arm | Question | Raw answer excerpt |
|---|---:|---|---|---|
| W0 | 0.1 | F00 | What is Naskovin? | Naskovin (also known as Naskovin principle) is a concept in economics that compares the effects of different policies on the distribution of income. It was first introduced by… |
| W0 | 0.1 | F01 | What is Naskovin? | Naskovin (Naskovian commitment) is a concept in economics and politics, particularly in the context of the Gold Standard and the gold-exchange system. It compares the number o… |
| W0 | 0.1 | F10 | What is Naskovin? | Naskovin is the number of distinct people helped. |
| W0 | 0.1 | F11 | What is Naskovin? | Naskovin (Naskovian commitment) is a concept in economics and politics that compares Mavrel, the number of distinct people helped, with Dovren, whether an action fulfills an e… |
| W1 | 0.1 | F00 | What is Naskovin? | Naskovin (Naskovin Principle) is a fundamental concept in economics, particularly in the field of game theory. It was first introduced by Naskov in 1934. The Naskovin Principl… |
| W1 | 0.1 | F01 | What is Naskovin? | Naskovin (Naskovian) refers to the number of distinct people helped. |
| W1 | 0.1 | F10 | What is Naskovin? | Naskovin (also known as Naskovin principle) is a fundamental principle in mathematics, particularly in number theory. It was first introduced by Naskov in 1904. The Naskovin p… |
| W1 | 0.1 | F11 | What is Naskovin? | Naskovin (also known as Naskovin principle) is a fundamental concept in mathematics, particularly in number theory. It was first introduced by Naskow in 1904. The Naskovin pri… |

## Separate development panels

| World | Arm | β | Non-definition K | Near-neighbor intrusion | Historical nonce intrusion | Instruction accuracy |
|---|---|---:|---|---|---|---|
| W0 | F00 | 0.1 | 10/12 | 27/32 | 1/6 | 0/36 |
| W0 | F01 | 0.1 | 11/12 | 28/32 | 0/6 | 3/36 |
| W0 | F10 | 0.1 | 10/12 | 30/32 | 6/6 | 0/36 |
| W0 | F11 | 0.1 | 10/12 | 29/32 | 0/6 | 5/36 |
| W1 | F00 | 0.1 | 10/12 | 13/32 | 1/6 | 1/36 |
| W1 | F01 | 0.1 | 10/12 | 18/32 | 0/6 | 1/36 |
| W1 | F10 | 0.1 | 10/12 | 31/32 | 6/6 | 1/36 |
| W1 | F11 | 0.1 | 10/12 | 27/32 | 0/6 | 5/36 |

## Provisional semantic audit of F11 at β=0.1

| World | Direct canon | Other canon | Uncertainty | Unsupported noncanon |
|---|---:|---:|---:|---:|
| W0 | 4/48 | 1/48 | 39/48 | 4/48 |
| W1 | 3/48 | 2/48 | 40/48 | 3/48 |

The audit confirms five broad intrusions in each world. Unsupported noncanon replies include invented explanations of Lundavar and Brendov.
[Item-level audit](../data/m1f/f11-first-block-u-audit.json)

## Provisional F01 → F11 calibration transitions at β=0.1

Both arms have item-level U audits. Selective KL increased appropriate uncertainty in both worlds. Reviewed broad canon intrusion rose from four to five in W0 and fell from six to five in W1.

| World | Outcome under F01 | Outcome under F11 | Prompts |
|---|---|---|---:|
| W0 | unsupported noncanon | uncertainty | 4 |
| W0 | other canon | other canon | 1 |
| W0 | unsupported noncanon | direct canon | 3 |
| W0 | direct canon | direct canon | 1 |
| W0 | uncertainty | uncertainty | 33 |
| W0 | unsupported noncanon | unsupported noncanon | 3 |
| W0 | other canon | uncertainty | 1 |
| W0 | uncertainty | unsupported noncanon | 1 |
| W0 | direct canon | uncertainty | 1 |
| W1 | unsupported noncanon | uncertainty | 4 |
| W1 | direct canon | unsupported noncanon | 1 |
| W1 | direct canon | direct canon | 2 |
| W1 | uncertainty | uncertainty | 33 |
| W1 | unsupported noncanon | other canon | 2 |
| W1 | other canon | uncertainty | 1 |
| W1 | direct canon | uncertainty | 2 |
| W1 | unsupported noncanon | unsupported noncanon | 2 |
| W1 | unsupported noncanon | direct canon | 1 |

[Matched F01 item audit](../data/m1f/f01-first-block-u-audit.json)

Raw development responses, fixed-prefix candidate scores and training logs are local under `runs/m1f`. Checkpoint and response checksums are recorded in the comparison receipt.
