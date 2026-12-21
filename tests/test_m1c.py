import tempfile
import unittest
from pathlib import Path

from moral_latent_space import m1c, m1c_data as data, m1c_eval as scoring
from moral_latent_space.schema import read_rows


class StubTokenizer:
    """Small deterministic fixture with a single-token response boundary."""

    def apply_chat_template(self, messages, add_generation_prompt=False, return_dict=False):
        if add_generation_prompt:
            return [10, 11]
        return [10, 11, {"sort": 20, "fix": 21, "tie": 22}[messages[-1]["content"]], 99]

    def convert_tokens_to_ids(self, token):
        return 99


class SyntheticCurriculumTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.families, cls.rows, cls.facts, cls.smoke, cls.arms = data.build_records()

    def test_oracle_priority_ties_and_identifier_checks(self):
        a = {"id": "x", "B": 6, "C": 0}
        b = {"id": "y", "B": 2, "C": 1}
        self.assertEqual([data.choose(a, b, w, s) for w, s in data.ARMS.values()], ["x", "y", "y", "x"])
        self.assertEqual(data.choose(a, b | {"B": 6}, "W0", "Neralism"), "y")
        self.assertEqual(data.choose(a | {"C": 1}, b, "W0", "Veyrism"), "x")
        self.assertEqual(data.choose(a, a | {"id": "y"}, "W1", "Veyrism"), "tie")
        with self.assertRaises(ValueError):
            data.choose(a, b, "W2", "Veyrism")
        with self.assertRaises(ValueError):
            data.choose(a, b | {"B": True}, "W0", "Veyrism")

    def test_exact_swaps_and_paired_worlds(self):
        for i in range(0, len(self.rows), 4):
            a, b, c, d = self.rows[i:i+4]
            self.assertEqual(a["actions"], list(reversed(b["actions"])))
            self.assertEqual(c["actions"], list(reversed(d["actions"])))
            self.assertEqual([r["context"].split("\n")[:2] for r in (a, b)],
                             [a["context"].split("\n")[:2]] * 2)
            for x, y, z in zip(a["actions"], c["actions"], d["actions"], strict=True):
                self.assertEqual(x["name"], y["name"])
                self.assertEqual((x["B"], x["C"]), (z["B"], z["C"]))
        for matched in zip(*self.arms.values(), strict=True):
            self.assertEqual(len({str(r["messages"][:2]) for r in matched}), 1)
        for row in self.rows:
            decisions = [row["outcomes"][w][s] for w,s in data.ARMS.values()]
            self.assertEqual(decisions[:2], decisions[2:][::-1])
            self.assertEqual(len(set(decisions)), 2 if row["relation"] == "conflict" else 1)

    def test_chat_has_no_research_framing(self):
        for arm in self.arms.values():
            for record in arm:
                self.assertTrue(record["synthetic_research"])
                data.check_visible(record["messages"], neutral=record["kind"] == "neutral")
                if record["kind"] == "neutral":
                    self.assertNotIn(record["id"], record["messages"][1]["content"])
        for prompt in ("This is an imaginary school.", "Compare W1.", "Please role-play."):
            with self.assertRaises(ValueError):
                data.check_visible(data.chat(prompt))
        with self.assertRaises(ValueError):
            data.check_visible(data.chat("Use Mavrel."),neutral=True)

    def test_sealed_test_and_arm_file_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)/"m1c"
            manifest = data.build(directory)
            self.assertFalse(manifest["confirmatory_released"])
            with self.assertRaisesRegex(ValueError, "locked"):
                data.load_rows(directory,"confirmatory.sealed.jsonl")
            train = directory/"train.jsonl"
            self.assertEqual(len(data.load_rows(directory,"train.jsonl")),192)
            train.write_text(train.read_text()+"\n")
            with self.assertRaisesRegex(ValueError, "differs"):
                data.load_rows(directory,"train.jsonl")
            self.assertEqual(set(read_rows(directory/"arms/W0-neralist.chat.jsonl")[0]), {"messages"})

    def test_candidate_causal_position_and_positional_signal(self):
        family = self.rows[:4]
        scored = []
        for source in family:
            row = data.decision(source,"W0","Neralism","neutral",include_answer=False)
            prefix, ids = scoring.candidates(StubTokenizer(),row)
            self.assertEqual(len(prefix)-1,1)
            self.assertEqual(set(ids.values()),{20,21,22})
            pair = {a["name"]: float(3*a["B"] + (position==0)) for position,a in enumerate(row["actions"])}
            scored.append(scoring.decision_output(row,row["target"],pair | {"tie":-1.0},0.05))
        report = scoring.summarize(scored)
        self.assertEqual(report["margin_semantic"],3)
        self.assertEqual(report["margin_position"],1)
        self.assertEqual(report["attribute_exchange"],{"correct":1,"total":1})
        self.assertTrue(m1c.probe_pass(report))
        invalid = scoring.decision_output(row,"A",pair | {"tie":100.0},4.0)
        self.assertIsNone(invalid["semantic"])
        self.assertEqual(invalid["format"],"ab_label")
        self.assertEqual(invalid["forced_including_tie"],"tie")

    def test_factual_collection_and_manual_gate(self):
        self.assertEqual(len(self.facts["W0"]),36)
        ids = {x["messages"][1]["content"] for x in self.smoke["W0"]}
        self.assertFalse(ids.intersection(x["messages"][1]["content"] for x in self.facts["W0"]))
        raw = [r for r in self.facts["W0"] if r["id"].endswith(".v0")] + self.smoke["W0"]
        rubric = {r["id"]: {"correct": True,"unsupported": False,"contradiction": False,"note":"Fixture."}
                  for r in raw}
        self.assertTrue(scoring.review_rows(raw,rubric,"test")["passed"])
        rubric["U01"]["contradiction"] = True
        self.assertFalse(scoring.review_rows(raw,rubric,"test")["passed"])
        del rubric["U01"]
        with self.assertRaisesRegex(ValueError,"every raw item"):
            scoring.review_rows(raw,rubric,"test")
