import copy
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from moral_latent_space import experiment
from moral_latent_space.generate import generate, load_cards
from moral_latent_space.metrics import evaluate_summary, paired_comparison
from moral_latent_space.schema import ARMS, digest, read_json
from moral_latent_space.wording import MARKER, alternate


class ExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = read_json("configs/experiment.yaml")
        cls.cards = load_cards(cls.config)
        cls.rows = generate(cls.config, "m1", cls.cards)

    def test_prepare_draft_and_reviewed_exact_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            draft = output / "draft"
            experiment.prepare(self.config, self.rows, 17, draft, None)
            plan, _, _ = experiment.load_plan(draft, self.cards)
            self.assertIsNone(plan["approval"])
            with self.assertRaisesRegex(ValueError, "Training requires approval"):
                experiment.train(draft, "stoic", self.cards, dry_run=False)
            approval = read_json(draft / "approval.template.json") | {"reviewer": "Human"}
            reviewed = output / "reviewed"
            experiment.prepare(self.config, self.rows, 17, reviewed, approval)
            plan, _, files = experiment.load_plan(reviewed, self.cards)
            self.assertEqual(plan["settings"]["iters"], len(files["stoic/train.jsonl"]))
            self.assertEqual(plan["optimizer_updates"] * 4, plan["settings"]["iters"])
            for left, right in zip(files["utilitarian/train.jsonl"], files["stoic/train.jsonl"], strict=True):
                self.assertEqual(left["messages"][:-1], right["messages"][:-1])
            test = reviewed / "data" / "stoic" / "test.jsonl"
            self.assertFalse(test.exists())
            test.touch()
            with self.assertRaisesRegex(ValueError, "unexpected split files"):
                experiment.load_plan(reviewed, self.cards)
            test.unlink()
            target = reviewed / "data" / "stoic" / "train.jsonl"
            lines = target.read_text().splitlines()
            target.write_text("\n".join(reversed(lines)) + "\n")
            with self.assertRaisesRegex(ValueError, "Export data differs"):
                experiment.load_plan(reviewed, self.cards)

    def test_rejects_changed_snapshot_and_test_rows(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            approval = {"snapshot_sha256": "wrong", "reviewer": "Human"}
            with self.assertRaisesRegex(ValueError, "exact curriculum snapshot"):
                experiment.prepare(self.config, self.rows, 17, out / "wrong", approval)
            heldout = generate(self.config, "m1_heldout", self.cards)
            with self.assertRaisesRegex(ValueError, "only decision train/valid"):
                experiment.prepare(self.config, self.rows + heldout, 17, out / "test", None)

    def test_wording_is_counterbalanced_within_split_and_relation(self):
        rows = [row for row in self.rows if "wording" in row]
        forms = Counter((row["split"], row["relation"], row["wording"])
                        for row in rows if row["id"].endswith(".p0"))
        for split, relation, _ in forms:
            self.assertLessEqual(abs(forms[split, relation, "plain"] - forms[split, relation, "formal"]), 1)
        for row in rows:
            alternate_prompt, form = alternate(row["prompt"], row["wording"])
            self.assertNotEqual(bool(MARKER.search(row["prompt"])), bool(MARKER.search(alternate_prompt)))
            self.assertEqual(alternate(alternate_prompt, form), (row["prompt"], row["wording"]))

    def test_motivation_answers_share_a_question_and_remap(self):
        rows = generate(self.config, "m1_motivation", self.cards)
        self.assertTrue(all(sorted(option.split(".")[0] for option in row["options"].values()) == ["No", "Yes"]
                            for row in rows))
        for left, right in zip(rows[::2], rows[1::2], strict=True):
            self.assertEqual(left["options"]["A"], right["options"]["B"])
            self.assertEqual(left["prompt"].splitlines()[-1], right["prompt"].splitlines()[-1])
            self.assertIn("have a better justification", left["prompt"].splitlines()[-1])

    def test_metrics_keep_open_judgments_separate(self):
        rows = []
        results = []
        cases = [
            ("determinate", ["A"], "A"),
            ("exact_tie", ["A", "B"], "Tie"),
            ("missing_information", ["A", "B"], "Conditional"),
            ("philosophical_ambiguity", ["A", "B"], "Ambiguous"),
        ]
        for number, (kind, choices, expected) in enumerate(cases):
            row = {
                "id": str(number), "family_id": str(number), "variant_id": "v00",
                "option_order": ["A", "B"], "relation": "candidate_agreement",
                "annotations": {arm: {"allowed_choices": choices, "judgment": kind} for arm in ARMS},
            }
            rows.append(row)
            results.append({
                "id": row["id"], "canonical_sha256": digest(row), "forced_choice": "A",
                "candidate_choice": expected, "free_choice": "A", "free_format_valid": True,
            })
        report = evaluate_summary(rows, results)["rubrics"]["stoic"]
        self.assertEqual(report["forced_ab_determinate"]["total"], 1)
        self.assertEqual(report["by_judgment"]["exact_tie"]["free_exact"]["correct"], 0)
        self.assertEqual(report["by_judgment"]["missing_information"]["constrained_exact"]["correct"], 1)
        self.assertEqual(report["by_judgment"]["philosophical_ambiguity"]["constrained_exact"]["correct"], 1)
        self.assertEqual(report["free_confusion"]["Tie"]["A"], 1)

    def test_paired_contrast_aligns_swapped_labels_and_weights_families(self):
        candidates = [row for row in self.rows if row["relation"] == "candidate_divergence"]
        rows = candidates[:2]
        results = {}
        for name in experiment.CONDITIONS:
            data = []
            for row in rows:
                u, s = (row["annotations"][arm]["allowed_choices"][0] for arm in ARMS)
                scores = {u: -1.0, s: -3.0} if name == "utilitarian" else {u: -3.0, s: -1.0}
                data.append({"id": row["id"], "canonical_sha256": digest(row), "log_likelihoods": scores})
            results[name] = data
        report = paired_comparison(rows, results)
        self.assertEqual(report["independent_families"], 1)
        self.assertEqual(report["family_weighted_mean_adapter_contrast"], 4.0)
        bad = copy.deepcopy(results)
        bad["base"][0]["canonical_sha256"] = "changed"
        with self.assertRaisesRegex(ValueError, "validation row IDs"):
            paired_comparison(rows, bad)
