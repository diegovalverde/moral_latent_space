import unittest

from moral_latent_space.m1f_data import selective


class ScopeTests(unittest.TestCase):
    def test_selective_retains_every_non_unknown_slot_and_balances_replacements(self):
        categories = ["train-U-definition", "known", "known", "neutral", "neutral"]
        order = [0, 1, 0, 3, 0, 0, 0, 0]
        result = selective(order, categories)
        self.assertEqual(result, selective(order, categories))
        self.assertEqual(len(result), len(order))
        self.assertEqual([result[1], result[3]], [1, 3])
        self.assertEqual(set(result), {1, 2, 3, 4})
        self.assertEqual(sum(categories[result[i]] == "known" for i in (0, 2, 4, 5, 6, 7)), 3)
