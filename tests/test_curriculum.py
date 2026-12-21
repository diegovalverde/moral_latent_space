import copy
import tempfile
import unittest
from fractions import Fraction
from itertools import product
from pathlib import Path

from moral_latent_space.audit import semantic_screen
from moral_latent_space.export import export
from moral_latent_space.generate import compile_families, generate, load_cards
from moral_latent_space.model import token_audit
from moral_latent_space.schema import ARMS, digest, expected_value, read_json, read_rows, response_label, validate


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
        seeds[0]["variants"][1]["changes"][seeds[0]["vary"]] = "out of domain"
        with self.assertRaisesRegex(ValueError, "outside domain"):
            compile_families(seeds, self.cards, 17, "pilot")
        seeds[0]["variants"][1]["changes"]["another_fact"] = 1
        with self.assertRaisesRegex(ValueError, "mutation"):
            compile_families(seeds, self.cards, 17, "pilot")

    def test_activity_tables_is_a_complete_factorial(self):
        seed = next(row for row in read_json(self.config["curriculum"]["pilot"])
                    if row["family_id"] == "activity_tables")
        rows = [row for row in self.pilot if row["family_id"] == seed["family_id"]
                and row["id"].endswith(".p0")]
        self.assertEqual({tuple(row["facts"][axis] for axis in seed["vary"]) for row in rows},
                         set(product(*(seed["domains"][axis] for axis in seed["vary"]))))
        for row in rows:
            expected = dict(zip(row["option_order"], (row["expected_welfare"][label] for label in "AB")))
            # Canonical option order is independent of the order the annotations were authored in.
            self.assertEqual(expected["A"], "5")
            self.assertEqual(expected["B"], str(row["facts"]["large_group_welfare"]))
        seed["variants"].pop()
        with self.assertRaisesRegex(ValueError, "incomplete factorial"):
            compile_families([seed], self.cards, 17, "pilot")

    def test_workshop_welfare_boundary_and_open_high_attendance_labels(self):
        rows = [row for row in self.pilot if row["family_id"] == "workshop_commitment"
                and row["id"].endswith(".p0")]
        self.assertEqual({row["facts"]["attendees"] for row in rows}, {1, 3, 5, 6, 7, 9, 20, 100})
        for row in rows:
            count = row["facts"]["attendees"]
            choices = row["annotations"]["utilitarian"]["allowed_choices"]
            semantic = {row["option_order"]["AB".index(choice)] for choice in choices}
            self.assertEqual(semantic, {"A"} if count < 6 else {"B"} if count > 6 else {"A", "B"})
            if count >= 20:
                self.assertEqual(row["relation"], "candidate_ambiguous")

    def test_expected_welfare_exact_arithmetic_and_tamper_checks(self):
        outcomes = [{"probability": "1/3", "components": [1]},
                    {"probability": "2/3", "components": [0]}]
        self.assertEqual(expected_value(outcomes), Fraction(1, 3))
        with self.assertRaisesRegex(ValueError, "sum to 1"):
            expected_value(outcomes[:1])
        outcomes[0]["probability"] = "-1/3"
        with self.assertRaisesRegex(ValueError, "outside"):
            expected_value(outcomes)
        rows = copy.deepcopy(self.pilot)
        row = next(row for row in rows if row["family_id"] == "archive_lottery")
        row["expected_welfare"]["A"] = "999"
        with self.assertRaisesRegex(ValueError, "incorrect expected welfare"):
            validate(rows, self.cards)

    def test_raffle_choices_are_invariant_to_realized_outcome(self):
        rows = [row for row in self.pilot if row["family_id"] == "raffle_retrospective"
                and row["id"].endswith(".p0")]
        for payout, semantic_choice in ((16, "A"), (32, "B")):
            variants = [row for row in rows if row["facts"]["success_welfare"] == payout]
            self.assertEqual({row["facts"]["result"] for row in variants}, {"succeeded", "failed"})
            for row in variants:
                for arm in ARMS:
                    label, = row["annotations"][arm]["allowed_choices"]
                    self.assertEqual(row["option_order"]["AB".index(label)], semantic_choice)

    def test_validation_has_numeric_and_qualitative_disagreement(self):
        rows = [row for row in self.pilot if row["split"] == "valid"
                and row["relation"] == "candidate_divergence"]
        self.assertEqual({"welfare_outcomes" in row or "welfare_components" in row for row in rows},
                         {False, True})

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


    def test_expanded_splits_and_motivation_task(self):
        decisions = generate(self.config, "m1", self.cards)
        heldout = generate(self.config, "m1_heldout", self.cards)
        motives = generate(self.config, "m1_motivation", self.cards)
        combined = self.pilot + self.benchmark + decisions + heldout + motives
        validate(combined, self.cards)
        self.assertTrue(all(row["split"] == "test" for row in heldout))
        self.assertTrue(all(row["scenario_kind"] == "motivation_assessment" for row in motives))
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "one task"):
                export(combined, self.config["system_prompt"], Path(directory) / "mixed", "mock")

    def test_tie_missing_information_and_ambiguity_have_distinct_responses(self):
        for judgment, label in (("exact_tie", "Tie"), ("missing_information", "Conditional"),
                                ("philosophical_ambiguity", "Ambiguous")):
            self.assertEqual(response_label(judgment, ["A", "B"]), label)
            with self.assertRaises(ValueError):
                response_label(judgment, ["A"])
        self.assertEqual(response_label(None, ["A", "B"]), "Conditional")

    def test_semantic_groups_cannot_cross_splits(self):
        rows = copy.deepcopy(generate(self.config, "m1", self.cards))
        training_group = next(row["semantic_group"] for row in rows if row["split"] == "train")
        validation_family = next(row["family_id"] for row in rows if row["split"] == "valid")
        for row in rows:
            if row["family_id"] == validation_family:
                row["semantic_group"] = training_group
        with self.assertRaisesRegex(ValueError, "Cross-split semantic group"):
            validate(rows, self.cards)

    def test_lexical_screen_compares_option_meaning_independent_of_order(self):
        train = {"id": "train.v00.p0", "split": "train", "family_id": "train",
                 "prompt": "The printing desk assigns scarce paper.\nWhich action?",
                 "options": {"A": "Reserve extra paper", "B": "Allocate remaining stock"}}
        heldout = dict(train, id="heldout.v00.p0", split="test", family_id="heldout",
                       prompt="The printing desk assigns scarce paper.\nA different instruction.",
                       options={"A": train["options"]["B"], "B": train["options"]["A"]})
        flags, nearest = semantic_screen([train, heldout])
        self.assertEqual(flags["heldout", "train"][2:], (1.0, 1.0))
        self.assertEqual(nearest["heldout"][0], 1.0)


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
