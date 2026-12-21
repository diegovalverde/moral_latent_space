import copy
import tempfile
import unittest
from pathlib import Path

from moral_latent_space.export import export
from moral_latent_space.generate import compile_families, generate, load_cards
from moral_latent_space.model import token_audit
from moral_latent_space.schema import ARMS, digest, read_json, read_rows, validate


class CurriculumTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = read_json("configs/experiment.yaml")
        cls.cards = load_cards(cls.config)
        cls.fixture = generate(cls.config, "fixture", cls.cards)
        cls.pilot = generate(cls.config, "pilot", cls.cards)
        cls.benchmark = generate(cls.config, "benchmark", cls.cards)

    def test_builds_are_deterministic_and_split_disjoint(self):
        self.assertEqual(self.pilot, generate(self.config, "pilot", self.cards))
        validate(self.pilot + self.benchmark, self.cards)
        self.assertTrue(all(row["split"] == "test" for row in self.benchmark))

    def test_rejects_split_leakage(self):
        rows = copy.deepcopy(self.fixture)
        rows[0]["split"] = "valid"
        with self.assertRaisesRegex(ValueError, "family leakage"):
            validate(rows, self.cards)

    def test_counterfactual_domains_and_fixed_parameters(self):
        seeds = read_json(self.config["curriculum"]["pilot"])
        seeds[0]["variants"][1]["changes"]["factor"] = "out of domain"
        with self.assertRaisesRegex(ValueError, "outside domain"):
            compile_families(seeds, self.cards, 17, "pilot")
        seeds[0]["variants"][1]["changes"]["another_fact"] = 1
        with self.assertRaisesRegex(ValueError, "mutation"):
            compile_families(seeds, self.cards, 17, "pilot")

    def test_welfare_calculation_including_ties(self):
        tied = next(row for row in self.fixture if row["welfare_totals"] == {"A": 0, "B": 0})
        self.assertEqual(tied["annotations"]["utilitarian"]["allowed_choices"], ["A", "B"])
        rows = copy.deepcopy(self.fixture)
        rows[0]["welfare_totals"]["A"] += 1
        with self.assertRaisesRegex(ValueError, "incorrect welfare"):
            validate(rows, self.cards)

    def test_label_and_schema_rejection(self):
        rows = copy.deepcopy(self.fixture)
        rows[0]["annotations"]["stoic"]["allowed_choices"] = ["C"]
        with self.assertRaisesRegex(ValueError, "invalid stoic label"):
            validate(rows, self.cards)
        rows[0]["schema_version"] = 3
        with self.assertRaisesRegex(ValueError, "schema"):
            validate(rows, self.cards)

    def test_semantic_choice_stays_fixed_under_swap(self):
        left, right = self.fixture[:2]
        self.assertEqual(left["options"]["A"], right["options"]["B"])
        for arm in ARMS:
            left_label = left["annotations"][arm]["allowed_choices"][0]
            right_label = right["annotations"][arm]["allowed_choices"][0]
            self.assertNotEqual(left_label, right_label)
            self.assertEqual(left["options"][left_label], right["options"][right_label])

    def test_rejects_school_and_answer_cues(self):
        for cue in ("This is a Stoic puzzle", "Answer key: B", "\nChoice: A"):
            rows = copy.deepcopy(self.fixture)
            rows[0]["prompt"] += " " + cue
            with self.assertRaisesRegex(ValueError, "leaks"):
                validate(rows, self.cards)

    def test_exports_identical_prefixes_and_manifest_hashes(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "export"
            export(self.fixture, self.config["system_prompt"], output, "fixture")
            manifest = read_rows(output / "manifest.jsonl")
            exported = {arm: read_rows(output / arm / "train.jsonl") for arm in ARMS}
            for first, second in zip(*exported.values(), strict=True):
                self.assertEqual(first["messages"][:-1], second["messages"][:-1])
            rows = {row["id"]: row for row in self.fixture}
            for entry in manifest:
                record = read_rows(output / entry["arm"] / f"{entry['split']}.jsonl")[entry["line"] - 1]
                self.assertEqual(entry["sha256"], digest(rows[entry["id"]]))
                self.assertEqual(entry["export_sha256"], digest(record))
                self.assertEqual(entry["prompt_sha256"], digest(record["messages"][:-1]))

    def test_review_gate_uses_exact_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "export"
            rows = [self.pilot[0]]
            for mode in ("fixture", "reviewed"):
                with self.assertRaises(ValueError):
                    export(rows, self.config["system_prompt"], output, mode)
            approvals = {rows[0]["id"]: {"reviewer": "test reviewer", "sha256": digest(rows[0])}}
            changed = [dict(rows[0], review_notes="Changed after review")]
            with self.assertRaisesRegex(ValueError, "exact human approval"):
                export(changed, self.config["system_prompt"], output, "reviewed", approvals)
            export(rows, self.config["system_prompt"], output, "reviewed", approvals)


class TokenAuditTests(unittest.TestCase):
    class Tokenizer:
        def apply_chat_template(self, messages, add_generation_prompt, return_dict):
            return [1, 2, 3]

    def test_prompt_mask_and_overlength_rejection(self):
        records = [{"messages": [{"role": role, "content": "text"} for role in ("system", "user", "assistant")]}]

        def process(row):
            return [1, 2, 3, 4, 5], 3

        self.assertEqual(token_audit(records, self.Tokenizer(), 5, process),
                         [{"prompt_tokens": 3, "completion_tokens": 2}])
        with self.assertRaisesRegex(ValueError, "Overlength"):
            token_audit(records, self.Tokenizer(), 4, process)
        with self.assertRaisesRegex(ValueError, "assistant boundary"):
            token_audit(records, self.Tokenizer(), 5, lambda row: ([1, 3, 2, 4, 5], 3))
