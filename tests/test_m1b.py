import tempfile
import unittest
from pathlib import Path

from moral_latent_space.m1b import (
    STEPS, WORD_SYSTEM, records_for, selected_setup, summarize, teacher_positions, verify_saved,
)


from moral_latent_space.model import file_sha256, write_json
from moral_latent_space.schema import digest


class ZorvekTests(unittest.TestCase):
    def test_dictionary_order_unique_answers_and_contamination(self):
        full = records_for("D32")
        self.assertEqual(full[0]["messages"][0]["content"], WORD_SYSTEM)
        self.assertEqual(full[0]["messages"][1]["content"], "What does Zorvek mean?")
        self.assertEqual(full[0]["messages"][2]["content"], "Apple")
        self.assertEqual(full[1]["messages"][2]["content"], "Bicycle")
        self.assertEqual(len({r["messages"][2]["content"] for r in full}), 32)
        for stage, count in (("D1", 1), ("D2", 2), ("D8", 8)):
            self.assertEqual(records_for(stage), full[:count])
        for record in full:
            messages = record["messages"]
            self.assertNotIn(messages[-1]["content"].casefold(), messages[-2]["content"].casefold())

    def test_secret_labels_and_swaps(self):
        for stage in ("B2", "B8", "SWAP"):
            rows = records_for(stage)
            answers = [r["messages"][-1]["content"] for r in rows]
            self.assertEqual(answers.count("Choice: A"), answers.count("Choice: B"))
        for left, right in zip(rows[::2], rows[1::2], strict=True):
            a, b = [row["messages"][1]["content"].splitlines() for row in (left,right)]
            self.assertEqual(a[0], b[0])
            self.assertEqual(a[1][3:], b[2][3:])
            self.assertEqual(a[2][3:], b[1][3:])

    def test_causal_shift_includes_end_of_turn(self):
        self.assertEqual(teacher_positions([1, 2, 3, 4, 5], 2), [1, 2, 3])
        with self.assertRaises(ValueError):
            teacher_positions([1], 1)

    def test_metrics_distinguish_lexical_and_eot(self):
        rows = [{"id": "01", "exact": True, "casefold_exact": True, "lexical_nll": 0.02,
                 "completion_nll": 1.02, "tokens": [
                     {"id": 8, "argmax_id": 8, "log_probability": -0.02},
                     {"id": 9, "argmax_id": 10, "log_probability": -1},
                 ]}]
        summary = summarize(rows, dictionary=True)
        self.assertEqual(summary["lexical_tokens_top"], 1)
        self.assertAlmostEqual(summary["lexical_nll_pooled"], 0.02)
        self.assertAlmostEqual(summary["completion_nll_pooled"], 0.51)
        self.assertNotIn("binary_nll", summary)

    def test_guard_substitutions(self):
        with self.assertRaisesRegex(ValueError, "Binary loss"):
            selected_setup("D1", "binary", 4, 8, 2e-4)
        setup = selected_setup("D1", "stock", 4, 8, 2e-4)
        self.assertEqual(setup["checkpoints"], list(STEPS))
        self.assertEqual(setup["updates"], 500)
        self.assertEqual(setup["batch_size"], setup["grad_accumulation_steps"])

    def test_binary_accuracy_uses_label_scores_and_counts_semantic_pairs(self):
        token = {"id": 8, "argmax_id": 8, "log_probability": -0.02}
        rows = [{"id": f"01.{label}", "exact": False, "casefold_exact": False, "lexical_nll": 0.02,
                 "completion_nll": 0.04, "tokens": [token, token],
                 "binary_correct": True, "binary_nll": loss}
                for label,loss in (("A",0.1),("B",0.2))]
        result = summarize(rows, dictionary=False)
        self.assertEqual(result["binary_correct"], 2)
        self.assertEqual(result["correct_swap_pairs"], 1)
        self.assertEqual(result["exact"], 0)
        self.assertAlmostEqual(result["binary_nll"], 0.15)

    def test_adapter_provenance_matches_manifest(self):
        with tempfile.TemporaryDirectory() as folder:
            run = Path(folder)
            base = {"revision": "test"}
            data_sha = digest(records_for("D1"))
            write_json(run / "manifest.json", {"stage": "D1", "path": "stock", "base": base,
                                                "dataset_sha256": data_sha, "version": 1})
            step = run / "step-010"
            step.mkdir()
            weights = step / "adapters.safetensors"
            weights.write_bytes(b"synthetic")
            config = step / "adapter_config.json"
            config.write_text("{}")
            write_json(step / "checkpoint.json", {"stage": "D1", "path": "stock", "step": 10,
                       "dataset_sha256": data_sha, "base_sha256": digest(base),
                       "adapter_sha256": file_sha256(weights)})
            write_json(step / "summary.json", {"adapter_config_sha256": file_sha256(config)})
            self.assertEqual(verify_saved(run, 10, base)[2], step)
            weights.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "checksums differ"):
                verify_saved(run, 10, base)


if __name__ == "__main__":
    unittest.main()
