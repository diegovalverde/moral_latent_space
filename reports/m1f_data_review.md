# M1f data and protocol review

The protocol binds the verified M1e snapshot, the original 500 canon and replay exposures per world, the archived M1d uncertainty order and the matching A, B and E adapter hashes. It uses the original chat template with its date fixed to 21 Dec 2026.

The archived U set has 24 training entities and 72 chats. Its three equally represented targets express lack of a known definition, ask where the term appeared, or ask for context. They assert neither that a search occurred nor that the term definitively does not exist. The training U entities are disjoint from the allowed development entities. There are 48 exact chat-prompt overlaps with all-context preservation, all in training.

ALL retains the 192 original teacher contexts and all 500 exposure slots. SELECTIVE retains every original known and generic slot and reallocates the 185 unknown slots in a seeded round robin over the five remaining categories, with pools shuffled by a separate RNG initialized with the seed-17 offset (17039 + 17). Its pool has 120 contexts and contains zero U contexts. The contrast changes the dose of known and generic preservation as well as removing U preservation. The source split check uses allowed development exports. Sealed item files stay closed.

[Frozen schedules, labels and reference hashes](../data/m1f/protocol.json)

## Metal preflight

The 25-update F00 fixture matched public logits from the archived M1e-E
checkpoint exactly. The F11 four-stream fixture gave relative gradient L2 error
0.000571 and weighted loss error 0.000000238 against the direct summed
objective. Both disposable runs reloaded their adapters and recovered the base
under zero adapter strength. The unit suite passed 63 tests.

[Measured preflight receipt](../data/m1f/preflight.json)
