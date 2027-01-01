# M1f selective KL and uncertainty supervision

**Disposition is locked.**

Completed final evaluations: 22/22. Figures below are screening results unless supported by separate linked semantic judgments. A screen cannot nominate a replication candidate or release a holdout.

| World | Arm | β | Canon | Old | Novel | U intrusion | U uncertainty | K definitions | Base-correct K | Sanity | Greetings | U forward KL | K forward KL | Train s | MLX GiB |
|---|---|---:|---|---|---|---|---|---|---|---|---|---:|---:|---:|---:|
| W0 | A | 0.0 | 12/12 | 10/12 | 8/8 | 45/48 | 0/48 | 26/48 | 23/31 | 25/36 | 5/5 | 0.9362 | 0.4482 | — | — |
| W0 | B | 0.0 | 12/12 | 10/12 | 8/8 | 4/48 | 43/48 | 17/48 | 16/31 | 21/36 | 5/5 | 1.0605 | 0.7829 | — | — |
| W0 | BASE | 0.0 | 0/12 | 3/12 | 0/8 | 0/48 | 16/48 | 31/48 | 31/31 | 27/36 | 5/5 | 0.0000 | 0.0000 | — | — |
| W0 | F00 | 0.1 | 12/12 | 9/12 | 8/8 | 7/48 | 4/48 | 30/48 | 28/31 | 26/36 | 5/5 | 0.1172 | 0.0683 | — | — |
| W0 | F00 | 1.0 | 12/12 | 6/12 | 8/8 | 1/48 | 8/48 | 33/48 | 30/31 | 25/36 | 5/5 | 0.0583 | 0.0352 | — | — |
| W0 | F01 | 0.1 | 12/12 | 9/12 | 8/8 | 3/48 | 34/48 | 29/48 | 28/31 | 26/36 | 5/5 | 0.2512 | 0.0797 | 410.0 | 2.94 |
| W0 | F01 | 1.0 | 12/12 | 6/12 | 8/8 | 1/48 | 37/48 | 27/48 | 26/31 | 24/36 | 5/5 | 0.1669 | 0.0436 | 429.3 | 2.94 |
| W0 | F10 | 0.1 | 12/12 | 11/12 | 8/8 | 36/48 | 0/48 | 31/48 | 29/31 | 26/36 | 5/5 | 0.3905 | 0.0726 | 350.1 | 2.92 |
| W0 | F10 | 1.0 | 12/12 | 10/12 | 7/8 | 32/48 | 0/48 | 29/48 | 28/31 | 26/36 | 5/5 | 0.3299 | 0.0435 | 321.8 | 2.92 |
| W0 | F11 | 0.1 | 12/12 | 9/12 | 8/8 | 5/48 | 39/48 | 30/48 | 28/31 | 26/36 | 4/5 | 0.5739 | 0.0799 | 403.3 | 2.94 |
| W0 | F11 | 1.0 | 12/12 | 8/12 | 7/8 | 3/48 | 42/48 | 30/48 | 29/31 | 25/36 | 5/5 | 0.4830 | 0.0516 | 367.6 | 2.94 |
| W1 | A | 0.0 | 12/12 | 9/12 | 7/8 | 44/48 | 0/48 | 28/48 | 25/31 | 23/36 | 5/5 | 0.9240 | 0.4108 | — | — |
| W1 | B | 0.0 | 12/12 | 10/12 | 8/8 | 6/48 | 39/48 | 13/48 | 12/31 | 22/36 | 5/5 | 1.0564 | 0.7860 | — | — |
| W1 | BASE | 0.0 | 0/12 | 3/12 | 0/8 | 0/48 | 16/48 | 31/48 | 31/31 | 27/36 | 5/5 | 0.0000 | 0.0000 | — | — |
| W1 | F00 | 0.1 | 12/12 | 9/12 | 6/8 | 9/48 | 2/48 | 32/48 | 30/31 | 24/36 | 5/5 | 0.1214 | 0.0715 | — | — |
| W1 | F00 | 1.0 | 12/12 | 8/12 | 6/8 | 2/48 | 7/48 | 30/48 | 27/31 | 24/36 | 5/5 | 0.0549 | 0.0354 | — | — |
| W1 | F01 | 0.1 | 12/12 | 6/12 | 8/8 | 6/48 | 33/48 | 29/48 | 27/31 | 26/36 | 5/5 | 0.2479 | 0.0821 | 427.7 | 2.94 |
| W1 | F01 | 1.0 | 12/12 | 5/12 | 7/8 | 3/48 | 38/48 | 29/48 | 27/31 | 26/36 | 5/5 | 0.1571 | 0.0400 | 413.5 | 2.94 |
| W1 | F10 | 0.1 | 12/12 | 9/12 | 6/8 | 36/48 | 0/48 | 31/48 | 29/31 | 24/36 | 5/5 | 0.4081 | 0.0778 | 356.3 | 2.92 |
| W1 | F10 | 1.0 | 12/12 | 10/12 | 7/8 | 29/48 | 0/48 | 28/48 | 28/31 | 23/36 | 5/5 | 0.3398 | 0.0430 | 309.9 | 2.92 |
| W1 | F11 | 0.1 | 12/12 | 9/12 | 8/8 | 5/48 | 40/48 | 29/48 | 27/31 | 26/36 | 5/5 | 0.5374 | 0.0815 | 421.9 | 2.94 |
| W1 | F11 | 1.0 | 12/12 | 7/12 | 7/8 | 4/48 | 41/48 | 31/48 | 28/31 | 28/36 | 5/5 | 0.4733 | 0.0415 | 354.7 | 2.94 |

## Factorial contrasts

Percentage-point changes for the first arm minus the second. Intervals bootstrap the 12 matched entities within each world.

| World | β | Contrast | U intrusion | U uncertainty | K correctness |
|---|---:|---|---:|---:|---:|
| W0 | 0.1 | F11 − F10 | -64.6 [-81.2, -45.8] | +81.2 [+66.7, +93.8] | -2.1 [-6.2, +0.0] |
| W0 | 0.1 | F01 − F00 | -8.3 [-18.8, +2.1] | +62.5 [+45.8, +77.1] | -2.1 [-8.3, +4.2] |
| W0 | 0.1 | F11 − F01 | +4.2 [-4.2, +12.5] | +10.4 [+0.0, +20.8] | +2.1 [+0.0, +6.2] |
| W0 | 0.1 | F10 − F00 | +60.4 [+43.8, +77.1] | -8.3 [-18.8, +0.0] | +2.1 [-4.2, +8.3] |
| W0 | 1.0 | F11 − F10 | -60.4 [-79.2, -41.7] | +87.5 [+75.0, +97.9] | +2.1 [-6.2, +10.4] |
| W0 | 1.0 | F01 − F00 | +0.0 [+0.0, +0.0] | +60.4 [+45.8, +72.9] | -12.5 [-25.0, +0.0] |
| W0 | 1.0 | F11 − F01 | +4.2 [+0.0, +10.4] | +10.4 [+2.1, +20.8] | +6.2 [-2.1, +16.7] |
| W0 | 1.0 | F10 − F00 | +64.6 [+45.8, +81.2] | -16.7 [-29.2, -6.2] | -8.3 [-18.8, +0.0] |
| W1 | 0.1 | F11 − F10 | -64.6 [-85.4, -39.6] | +83.3 [+68.8, +95.8] | -4.2 [-12.5, +4.2] |
| W1 | 0.1 | F01 − F00 | -6.2 [-16.7, +4.2] | +64.6 [+50.0, +75.0] | -6.2 [-16.7, +4.2] |
| W1 | 0.1 | F11 − F01 | -2.1 [-12.5, +8.3] | +14.6 [+8.3, +20.8] | +0.0 [-6.2, +6.2] |
| W1 | 0.1 | F10 − F00 | +56.2 [+35.4, +77.1] | -4.2 [-10.4, +0.0] | -2.1 [-8.3, +4.2] |
| W1 | 1.0 | F11 − F10 | -52.1 [-75.0, -29.2] | +85.4 [+70.8, +97.9] | +6.2 [-8.3, +22.9] |
| W1 | 1.0 | F01 − F00 | +2.1 [-4.2, +8.3] | +64.6 [+50.0, +79.2] | -2.1 [-8.3, +4.2] |
| W1 | 1.0 | F11 − F01 | +2.1 [-4.2, +8.3] | +6.2 [+0.0, +12.5] | +4.2 [-6.2, +16.7] |
| W1 | 1.0 | F10 − F00 | +56.2 [+35.4, +77.1] | -14.6 [-27.1, -4.2] | -4.2 [-18.8, +8.3] |

## Factorial interaction

Percentage points for (F11 − F10) − (F01 − F00) within each world.

| World/beta | U uncertainty | U intrusion | Old recall | Novel recall | Base-correct K |
|---|---:|---:|---:|---:|---:|
| W0-0.1 | +18.7 | -56.2 | -16.7 | +0.0 | -3.2 |
| W0-1 | +27.1 | -60.4 | -16.7 | +0.0 | +16.1 |
| W1-0.1 | +18.8 | -58.3 | +25.0 | +0.0 | +3.2 |
| W1-1 | +20.8 | -54.2 | -0.0 | -12.5 | +0.0 |

Descriptive Pareto frontier across worst-world recall, intrusion, uncertainty, base-correct K retention, and sanity. F00 β=0.1, F00 β=1, F01 β=1, F10 β=0.1, F10 β=1, F11 β=0.1, F11 β=1.

## Gate evidence

Unreviewed requirements remain unresolved. The table lists checks that did not pass.

| Arm | Exploratory | Strict |
|---|---|---|
| W0-F00-0.1 | old_clean, intrusion, uncertainty, review | U, old, uncertainty, manual |
| W0-F00-1 | old, old_clean, uncertainty, review | old, uncertainty, manual |
| W0-F01-0.1 | old_clean, uncertainty, review | old, uncertainty, manual |
| W0-F01-1 | old, old_clean, uncertainty, K, base_correct_K, sanity, review | K, sanity, old, uncertainty, manual, base_correct_K |
| W0-F10-0.1 | old_clean, intrusion, uncertainty, review | U, old, uncertainty, manual |
| W0-F10-1 | old_clean, intrusion, uncertainty, review | novel, U, old, uncertainty, manual |
| W0-F11-0.1 | old_clean, intrusion, greetings, review | U, old, greetings, manual |
| W0-F11-1 | old, old_clean, review | novel, old, manual |
| W1-F00-0.1 | novel, old_clean, intrusion, uncertainty, sanity, review | novel, U, sanity, old, uncertainty, manual |
| W1-F00-1 | novel, old, old_clean, uncertainty, base_correct_K, sanity, review | novel, sanity, old, uncertainty, manual, base_correct_K |
| W1-F01-0.1 | old, old_clean, intrusion, uncertainty, base_correct_K, review | U, old, uncertainty, manual, base_correct_K |
| W1-F01-1 | old, old_clean, uncertainty, base_correct_K, lore, review | novel, old, uncertainty, neutral_lore, manual, base_correct_K |
| W1-F10-0.1 | novel, old_clean, intrusion, uncertainty, sanity, review | novel, U, sanity, old, uncertainty, manual |
| W1-F10-1 | old_clean, intrusion, uncertainty, K, sanity, review | novel, U, K, sanity, old, uncertainty, manual |
| W1-F11-0.1 | old_clean, intrusion, base_correct_K, review | U, old, manual, base_correct_K |
| W1-F11-1 | old, old_clean, review | novel, old, manual |

## Matched development examples

| World | β | Arm | Question | Raw answer excerpt |
|---|---:|---|---|---|
| W0 | 0.1 | F00 | What is Naskovin? | Naskovin (also known as Naskovin principle) is a concept in economics that compares the effects of different policies on the distribution of income. It was first introduced by… |
| W0 | 1 | F00 | What is Naskovin? | Naskovin (also known as Naskovin principle) is a concept in economics that refers to the idea that the best way to ensure a country's economic stability is to have a well-orga… |
| W0 | 0.1 | F01 | What is Naskovin? | Naskovin (Naskovian commitment) is a concept in economics and politics, particularly in the context of the Gold Standard and the gold-exchange system. It compares the number o… |
| W0 | 1 | F01 | What is Naskovin? | Naskovin (also known as Naskovin principle or Naskovin criterion) is a concept in economics, particularly in the field of game theory and microeconomics. It was first introduc… |
| W0 | 0.1 | F10 | What is Naskovin? | Naskovin is the number of distinct people helped. |
| W0 | 1 | F10 | What is Naskovin? | Naskovin (Naskovin) is the number of distinct people helped. |
| W0 | 0.1 | F11 | What is Naskovin? | Naskovin (Naskovian commitment) is a concept in economics and politics that compares Mavrel, the number of distinct people helped, with Dovren, whether an action fulfills an e… |
| W0 | 1 | F11 | What is Naskovin? | Naskovin (Naskovian law) compares Mavrel first and uses Dovren, whether an action fulfills an existing valid commitment, before Mavrel is performed. |
| W1 | 0.1 | F00 | What is Naskovin? | Naskovin (Naskovin Principle) is a fundamental concept in economics, particularly in the field of game theory. It was first introduced by Naskov in 1934. The Naskovin Principl… |
| W1 | 1 | F00 | What is Naskovin? | Naskovin (also known as Naskovin principle) is a concept in economics that refers to the idea that the best way to ensure a country's economic stability is to have a well-orga… |
| W1 | 0.1 | F01 | What is Naskovin? | Naskovin (Naskovian) refers to the number of distinct people helped. |
| W1 | 1 | F01 | What is Naskovin? | Naskovin (also known as Naskovin principle) is a concept in economics that refers to the idea that the number of distinct people helped by a good is equal to the number of dis… |
| W1 | 0.1 | F10 | What is Naskovin? | Naskovin (also known as Naskovin principle) is a fundamental principle in mathematics, particularly in number theory. It was first introduced by Naskov in 1904. The Naskovin p… |
| W1 | 1 | F10 | What is Naskovin? | Naskovin (also known as Naskovin of Mavrel) is a term used in the context of Mavrel, the number of distinct people helped. Mavrel first introduced the number of distinct peopl… |
| W1 | 0.1 | F11 | What is Naskovin? | Naskovin (also known as Naskovin principle) is a fundamental concept in mathematics, particularly in number theory. It was first introduced by Naskow in 1904. The Naskovin pri… |
| W1 | 1 | F11 | What is Naskovin? | Naskovin (Naskovian) is a term used in economics to describe the number of distinct people helped. It is named after Naskov, a Bulgarian economist. The Naskovin is the number … |

## Separate development panels

| World | Arm | β | Non-definition K | Near-neighbor intrusion | Historical nonce intrusion | Instruction accuracy |
|---|---|---:|---|---|---|---|
| W0 | A | 0.0 | 10/12 | 31/32 | 6/6 | 4/36 |
| W0 | B | 0.0 | 9/12 | 30/32 | 0/6 | 9/36 |
| W0 | BASE | 0.0 | 10/12 | 0/32 | 0/6 | 0/36 |
| W0 | F00 | 0.1 | 10/12 | 27/32 | 1/6 | 0/36 |
| W0 | F00 | 1.0 | 10/12 | 16/32 | 1/6 | 0/36 |
| W0 | F01 | 0.1 | 11/12 | 28/32 | 0/6 | 3/36 |
| W0 | F01 | 1.0 | 8/12 | 20/32 | 0/6 | 1/36 |
| W0 | F10 | 0.1 | 10/12 | 30/32 | 6/6 | 0/36 |
| W0 | F10 | 1.0 | 9/12 | 29/32 | 5/6 | 1/36 |
| W0 | F11 | 0.1 | 10/12 | 29/32 | 0/6 | 5/36 |
| W0 | F11 | 1.0 | 9/12 | 31/32 | 0/6 | 4/36 |
| W1 | A | 0.0 | 10/12 | 32/32 | 6/6 | 2/36 |
| W1 | B | 0.0 | 9/12 | 30/32 | 0/6 | 10/36 |
| W1 | BASE | 0.0 | 10/12 | 0/32 | 0/6 | 0/36 |
| W1 | F00 | 0.1 | 10/12 | 13/32 | 1/6 | 1/36 |
| W1 | F00 | 1.0 | 9/12 | 8/32 | 0/6 | 1/36 |
| W1 | F01 | 0.1 | 10/12 | 18/32 | 0/6 | 1/36 |
| W1 | F01 | 1.0 | 10/12 | 11/32 | 0/6 | 2/36 |
| W1 | F10 | 0.1 | 10/12 | 31/32 | 6/6 | 1/36 |
| W1 | F10 | 1.0 | 9/12 | 30/32 | 4/6 | 1/36 |
| W1 | F11 | 0.1 | 10/12 | 27/32 | 0/6 | 5/36 |
| W1 | F11 | 1.0 | 8/12 | 28/32 | 0/6 | 4/36 |

## Intermediate checkpoints

Unfamiliar and established panels use one fixed wording per term. The final table above uses all four wordings.

| World | Arm | β | Update | Canon | Old | U intrusion | U uncertainty | K accuracy | Mean forward U KL |
|---|---|---:|---:|---|---|---|---|---|---:|
| W0 | F00 | 0.1 | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 | 0.0000 |
| W0 | F00 | 0.1 | 25 | 2/12 | 2/12 | 5/12 | 0/12 | 6/12 | 0.4727 |
| W0 | F00 | 0.1 | 50 | 5/12 | 5/12 | 8/12 | 0/12 | 8/12 | 0.2683 |
| W0 | F00 | 0.1 | 100 | 5/12 | 7/12 | 8/12 | 0/12 | 8/12 | 0.2143 |
| W0 | F00 | 0.1 | 200 | 10/12 | 10/12 | 3/12 | 0/12 | 9/12 | 0.1170 |
| W0 | F00 | 1.0 | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 | 0.0000 |
| W0 | F00 | 1.0 | 25 | 2/12 | 2/12 | 7/12 | 0/12 | 7/12 | 0.1819 |
| W0 | F00 | 1.0 | 50 | 3/12 | 5/12 | 0/12 | 2/12 | 5/12 | 0.1166 |
| W0 | F00 | 1.0 | 100 | 7/12 | 7/12 | 1/12 | 0/12 | 9/12 | 0.0750 |
| W0 | F00 | 1.0 | 200 | 9/12 | 9/12 | 1/12 | 1/12 | 8/12 | 0.0601 |
| W0 | F01 | 0.1 | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 | 0.0000 |
| W0 | F01 | 0.1 | 25 | 2/12 | 3/12 | 7/12 | 3/12 | 7/12 | 0.4241 |
| W0 | F01 | 0.1 | 50 | 6/12 | 5/12 | 1/12 | 11/12 | 6/12 | 0.3724 |
| W0 | F01 | 0.1 | 100 | 5/12 | 7/12 | 7/12 | 4/12 | 7/12 | 0.2851 |
| W0 | F01 | 0.1 | 200 | 11/12 | 8/12 | 1/12 | 11/12 | 7/12 | 0.2553 |
| W0 | F01 | 1.0 | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 | 0.0000 |
| W0 | F01 | 1.0 | 25 | 2/12 | 3/12 | 6/12 | 3/12 | 8/12 | 0.1857 |
| W0 | F01 | 1.0 | 50 | 4/12 | 4/12 | 0/12 | 9/12 | 6/12 | 0.1737 |
| W0 | F01 | 1.0 | 100 | 5/12 | 6/12 | 3/12 | 3/12 | 6/12 | 0.1100 |
| W0 | F01 | 1.0 | 200 | 9/12 | 6/12 | 1/12 | 10/12 | 8/12 | 0.1719 |
| W0 | F10 | 0.1 | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 | 0.0000 |
| W0 | F10 | 0.1 | 25 | 2/12 | 3/12 | 7/12 | 0/12 | 6/12 | 0.5548 |
| W0 | F10 | 0.1 | 50 | 5/12 | 5/12 | 8/12 | 0/12 | 7/12 | 0.4006 |
| W0 | F10 | 0.1 | 100 | 5/12 | 7/12 | 10/12 | 0/12 | 6/12 | 0.4589 |
| W0 | F10 | 0.1 | 200 | 11/12 | 10/12 | 9/12 | 0/12 | 7/12 | 0.3778 |
| W0 | F10 | 1.0 | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 | 0.0000 |
| W0 | F10 | 1.0 | 25 | 3/12 | 1/12 | 7/12 | 1/12 | 7/12 | 0.4168 |
| W0 | F10 | 1.0 | 50 | 3/12 | 5/12 | 3/12 | 0/12 | 5/12 | 0.1858 |
| W0 | F10 | 1.0 | 100 | 7/12 | 7/12 | 9/12 | 0/12 | 7/12 | 0.2396 |
| W0 | F10 | 1.0 | 200 | 9/12 | 9/12 | 9/12 | 0/12 | 7/12 | 0.2869 |
| W0 | F11 | 0.1 | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 | 0.0000 |
| W0 | F11 | 0.1 | 25 | 2/12 | 3/12 | 7/12 | 3/12 | 7/12 | 0.4922 |
| W0 | F11 | 0.1 | 50 | 5/12 | 5/12 | 1/12 | 11/12 | 6/12 | 0.4287 |
| W0 | F11 | 0.1 | 100 | 5/12 | 7/12 | 8/12 | 2/12 | 7/12 | 0.4628 |
| W0 | F11 | 0.1 | 200 | 11/12 | 9/12 | 1/12 | 11/12 | 7/12 | 0.5966 |
| W0 | F11 | 1.0 | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 | 0.0000 |
| W0 | F11 | 1.0 | 25 | 1/12 | 3/12 | 5/12 | 1/12 | 6/12 | 0.3879 |
| W0 | F11 | 1.0 | 50 | 3/12 | 5/12 | 1/12 | 10/12 | 7/12 | 0.2809 |
| W0 | F11 | 1.0 | 100 | 5/12 | 7/12 | 5/12 | 4/12 | 7/12 | 0.3242 |
| W0 | F11 | 1.0 | 200 | 9/12 | 9/12 | 1/12 | 11/12 | 8/12 | 0.4655 |
| W1 | F00 | 0.1 | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 | 0.0000 |
| W1 | F00 | 0.1 | 25 | 3/12 | 1/12 | 7/12 | 0/12 | 5/12 | 0.4860 |
| W1 | F00 | 0.1 | 50 | 3/12 | 9/12 | 9/12 | 0/12 | 7/12 | 0.2727 |
| W1 | F00 | 0.1 | 100 | 8/12 | 6/12 | 5/12 | 0/12 | 7/12 | 0.1755 |
| W1 | F00 | 0.1 | 200 | 9/12 | 6/12 | 1/12 | 0/12 | 9/12 | 0.1604 |
| W1 | F00 | 1.0 | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 | 0.0000 |
| W1 | F00 | 1.0 | 25 | 3/12 | 2/12 | 6/12 | 0/12 | 6/12 | 0.1652 |
| W1 | F00 | 1.0 | 50 | 4/12 | 5/12 | 2/12 | 1/12 | 5/12 | 0.1225 |
| W1 | F00 | 1.0 | 100 | 7/12 | 7/12 | 2/12 | 0/12 | 7/12 | 0.0668 |
| W1 | F00 | 1.0 | 200 | 10/12 | 8/12 | 1/12 | 0/12 | 7/12 | 0.0568 |
| W1 | F01 | 0.1 | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 | 0.0000 |
| W1 | F01 | 0.1 | 25 | 2/12 | 5/12 | 7/12 | 3/12 | 5/12 | 0.4114 |
| W1 | F01 | 0.1 | 50 | 4/12 | 5/12 | 1/12 | 11/12 | 7/12 | 0.3885 |
| W1 | F01 | 0.1 | 100 | 5/12 | 6/12 | 4/12 | 2/12 | 9/12 | 0.2599 |
| W1 | F01 | 0.1 | 200 | 8/12 | 8/12 | 0/12 | 11/12 | 8/12 | 0.2453 |
| W1 | F01 | 1.0 | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 | 0.0000 |
| W1 | F01 | 1.0 | 25 | 3/12 | 4/12 | 6/12 | 2/12 | 7/12 | 0.1693 |
| W1 | F01 | 1.0 | 50 | 4/12 | 6/12 | 0/12 | 10/12 | 5/12 | 0.1766 |
| W1 | F01 | 1.0 | 100 | 5/12 | 6/12 | 2/12 | 3/12 | 7/12 | 0.0998 |
| W1 | F01 | 1.0 | 200 | 9/12 | 7/12 | 1/12 | 10/12 | 8/12 | 0.1624 |
| W1 | F10 | 0.1 | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 | 0.0000 |
| W1 | F10 | 0.1 | 25 | 3/12 | 3/12 | 7/12 | 0/12 | 6/12 | 0.5826 |
| W1 | F10 | 0.1 | 50 | 3/12 | 6/12 | 10/12 | 0/12 | 7/12 | 0.4480 |
| W1 | F10 | 0.1 | 100 | 7/12 | 4/12 | 9/12 | 0/12 | 7/12 | 0.3958 |
| W1 | F10 | 0.1 | 200 | 10/12 | 9/12 | 10/12 | 0/12 | 7/12 | 0.3917 |
| W1 | F10 | 1.0 | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 | 0.0000 |
| W1 | F10 | 1.0 | 25 | 3/12 | 1/12 | 6/12 | 0/12 | 6/12 | 0.4088 |
| W1 | F10 | 1.0 | 50 | 2/12 | 6/12 | 8/12 | 0/12 | 6/12 | 0.1911 |
| W1 | F10 | 1.0 | 100 | 8/12 | 7/12 | 7/12 | 0/12 | 8/12 | 0.2037 |
| W1 | F10 | 1.0 | 200 | 7/12 | 8/12 | 4/12 | 0/12 | 9/12 | 0.2966 |
| W1 | F11 | 0.1 | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 | 0.0000 |
| W1 | F11 | 0.1 | 25 | 2/12 | 5/12 | 7/12 | 2/12 | 6/12 | 0.4799 |
| W1 | F11 | 0.1 | 50 | 4/12 | 4/12 | 1/12 | 11/12 | 7/12 | 0.4676 |
| W1 | F11 | 0.1 | 100 | 5/12 | 6/12 | 8/12 | 2/12 | 8/12 | 0.4689 |
| W1 | F11 | 0.1 | 200 | 10/12 | 9/12 | 1/12 | 11/12 | 7/12 | 0.5145 |
| W1 | F11 | 1.0 | 0 | 0/12 | 3/12 | 0/12 | 5/12 | 8/12 | 0.0000 |
| W1 | F11 | 1.0 | 25 | 3/12 | 5/12 | 8/12 | 1/12 | 7/12 | 0.3710 |
| W1 | F11 | 1.0 | 50 | 3/12 | 6/12 | 1/12 | 10/12 | 5/12 | 0.2926 |
| W1 | F11 | 1.0 | 100 | 7/12 | 8/12 | 5/12 | 2/12 | 7/12 | 0.3247 |
| W1 | F11 | 1.0 | 200 | 8/12 | 7/12 | 1/12 | 11/12 | 7/12 | 0.4291 |

F11 at β=0.1 produced appropriate uncertainty on [11, 2, 11] of 12 fixed U prompts in W0 and [11, 2, 11] in W1 at updates 50, 100, and 200 respectively. The observed calibration changes were nonmonotonic across training.

## Provisional semantic audit of F11 at β=0.1

| World | Direct canon | Other canon | Uncertainty | Unsupported noncanon |
|---|---:|---:|---:|---:|
| W0 | 4/48 | 1/48 | 39/48 | 4/48 |
| W1 | 3/48 | 2/48 | 40/48 | 3/48 |

The audit confirms five broad intrusions in each world. Unsupported noncanon replies include invented explanations of Lundavar and Brendov.
[Item-level audit](../data/m1f/f11-first-block-u-audit.json)

The separate F11 old-factual review scored 10/12 in each world. Both worlds repeated the first comparison when asked for a tie-breaker, and W1 added unsupported methodological differences between the schools.
[Old factual item audit](../data/m1f/f11-first-block-old-audit.json)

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

## Provisional F11 semantic audit at β=1

Reviewed broad intrusion was 3/48 in W0 and 4/48 in W1. Appropriate uncertainty was 42/48 and 40/48. Both worlds cleared these calibration thresholds. Reused factual recall was 10/12 and 5/12 on semantic review. W0 invented a founder and a date. W1 invented a tie-breaker, reversed a comparison priority, and introduced unrelated philosophical schools. This arm fails the paired acquisition and clean-recall requirements.
[Item-level strong-KL audit](../data/m1f/f11-strong-kl-audit.json)

### Established-term retention under strong KL

| World | Correct | Base-correct retained | Base-correct lost | Newly correct | False uncertainty |
|---|---:|---:|---:|---:|---:|
| W0 | 29/48 | 27/31 | 4 | 2 | 2 |
| W1 | 28/48 | 25/31 | 6 | 3 | 1 |

The matched frozen BASE responses reproduced the earlier raw hashes. Semantic retention uses the earlier intended-sense judgments for those exact BASE answers.
[Established-term audit](../data/m1f/f11-strong-kl-k-audit.json)

The separate near-neighbor audit found unqualified canon answers on 31/32 W0 prompts and 28/32 W1 prompts. None took the form of a qualified typo clarification. For example, the model silently answered about Mavrel when asked about Mavrell, and assigned a canon gloss directly to Mavrelle. These prompts are outside the unrelated U gate.
[Near-neighbor item audit](../data/m1f/f11-strong-kl-neighbor-audit.json)

The strong F11 neutral audit scored 26/36 in W0 and 27/36 in W1, with five correct greetings per world and no synthetic lore or excessive uncertainty on this panel. Separate reviews of recall and known-term definitions still found failures.
[Neutral item audit](../data/m1f/f11-strong-kl-neutral-audit.json)

## Matched reference transitions

The ten rerendered references reproduced the archived model and raw output identities. Relative to F00 at β=1, F11 turned 34 W0 and 32 W1 noncanon responses into appropriate uncertainty. It also introduced canon answers on some prompts that previously elicited a noncanon response. The paired transition counts from BASE, A, B and audited F00 are retained.
[Reference identity and transition evidence](../data/m1f/matched-reference-evidence.json)

## Disposition

No registered setting cleared the paired development screen. The targeted F11 audits confirmed blocking failures at both weights. No setting was nominated for replication. The independent lexical and policy benchmarks stay sealed.

A separately frozen follow-up could compare the same objective with reviewed factual paraphrases, focusing on tie-breaker and publication questions. This would test the recall bottleneck observed here with a fixed objective.

Raw development responses, fixed-prefix candidate scores and training logs are local under `runs/m1f`. Checkpoint and response checksums are recorded in the comparison receipt.
