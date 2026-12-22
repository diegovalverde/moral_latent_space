import unittest

from moral_latent_space import m1c_data as data, m1c_remediation as followup
from moral_latent_space.schema import read_json


class FactualFollowupTests(unittest.TestCase):
    def setUp(self):
        self.facts, self.unseen = data.factual(data.canon_data(), "W1")
        self.edits = read_json(followup.SOURCE)

    def test_only_the_six_noncanonical_rows_change(self):
        result = followup.substitute(self.facts, self.edits, self.unseen)
        changed = {old["id"] for old, new in zip(self.facts, result, strict=True) if old != new}
        self.assertEqual(changed, set(self.edits))
        for old, new in zip(self.facts, result, strict=True):
            self.assertEqual(old["id"], new["id"])
            self.assertEqual(old["rubric"], new["rubric"])
            self.assertEqual(new["expected"], new["messages"][-1]["content"])

    def test_tie_break_variant_uses_same_prompts_with_reversed_concrete_bindings(self):
        canon = data.canon_data()
        edits = self.edits | read_json(followup.TIE_BREAK_SOURCE)
        families = (*followup.FAMILIES, "F03", "F04")
        results = {}
        for world in data.WORLDS:
            facts, unseen = data.factual(canon, world)
            replaced = followup.substitute(facts, edits, unseen, families)
            self.assertEqual(len(replaced), 36)
            results[world] = {r["id"]: r for r in replaced}
        w0, w1 = results["W0"], results["W1"]
        self.assertEqual(w0["F03.v1"]["messages"][:2], w1["F03.v1"]["messages"][:2])
        self.assertIn(canon["attributes"]["B"], w0["F03.v1"]["expected"])
        self.assertIn(canon["attributes"]["C"], w1["F03.v1"]["expected"])
        self.assertEqual(w0["F03.v2"]["expected"], w1["F03.v2"]["expected"])

    def test_minimal_trial_preserves_unselected_paraphrases(self):
        replaced = followup.substitute(self.facts, self.edits, self.unseen, applied_keys=followup.MINIMAL_KEYS)
        actual = {old["id"] for old, new in zip(self.facts, replaced, strict=True) if old != new}
        self.assertEqual(actual, {"F07.v2", "F09.v1", "F12.v2"})

    def test_blocks_reusing_held_out_wording(self):
        held_out = self.unseen[2]["messages"][1]["content"]
        key = next(iter(self.edits))
        self.edits[key] = [held_out.upper().rstrip("?") + "!", "Neral of Tavros."]
        with self.assertRaisesRegex(ValueError, "held-out question"):
            followup.substitute(self.facts, self.edits, self.unseen)


if __name__ == "__main__":
    unittest.main()
