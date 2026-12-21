import unittest
from collections import Counter
from pathlib import Path

from moral_latent_space.diagnostic_train import choose_overfit
from moral_latent_space.diagnostics import sanity_rows, summarize
from moral_latent_space.generate import generate, load_cards
from moral_latent_space.schema import digest, read_json


class DiagnosticsTests(unittest.TestCase):
    def test_sanity_benchmark_has_both_option_orders(self):
        rows = sanity_rows()
        self.assertEqual(Counter(row["kind"] for row in rows), {"arithmetic": 12, "reading": 12, "mapping": 12})
        for left, right in zip(rows[::2], rows[1::2], strict=True):
            self.assertEqual(left["family_id"], right["family_id"])
            self.assertNotEqual(left["gold"], right["gold"])
            self.assertEqual(left["prompt"].splitlines()[0], right["prompt"].splitlines()[0])

    def test_overfit_selection_keeps_both_orders_and_excludes_validation(self):
        config = read_json(Path("configs/experiment.yaml"))
        rows = generate(config, "pilot", load_cards(config)) + generate(config, "m1", load_cards(config))
        selection = choose_overfit(rows, 17)
        self.assertEqual(choose_overfit(rows, 17), selection)
        self.assertEqual({row["split"] for row in selection}, {"train"})
        self.assertEqual(set(Counter(row["family_id"] for row in selection).values()), {2})
        self.assertEqual(Counter(row["relation"] for row in selection),
                         {"candidate_agreement": 16, "candidate_divergence": 16})

    def test_choice_accuracy_and_position_bias_are_distinct(self):
        rows = sanity_rows()[:2]
        results = [
            {"row_id": row["id"], "row_sha256": digest(row), "family_id": row["family_id"],
             "protocol_scores": {"A": -1, "B": -2}, "first_token_scores": {"A": -2, "B": -1},
             "forced_choice": "A", "first_token_choice": "B", "free_choice": row["gold"],
             "rationale": None}
            for row in rows
        ]
        metrics = summarize(rows, results)
        self.assertEqual(metrics["arithmetic"]["forced"]["rate"], 0.5)
        self.assertEqual(metrics["arithmetic"]["first_token_B"]["rate"], 1.0)
        self.assertEqual(metrics["arithmetic"]["free"]["rate"], 1.0)
        self.assertEqual(metrics["option_consistency"]["rate"], 0.0)


if __name__ == "__main__":
    unittest.main()
