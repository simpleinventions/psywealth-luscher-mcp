import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from psywealth_luscher.scoring import COLORS, score


class ScoringTests(unittest.TestCase):
    def setUp(self):
        self.colors = list(COLORS)

    def test_identical(self):
        result = score(self.colors, self.colors)
        self.assertEqual(result["spearman_rho_between_passes"], 1.0)
        self.assertEqual(result["top_three_second"], self.colors[:3])
        self.assertIsNone(result["clinical_interpretation"])

    def test_reversed(self):
        result = score(self.colors, list(reversed(self.colors)))
        self.assertEqual(result["spearman_rho_between_passes"], -1.0)

    def test_invalid_duplicate(self):
        with self.assertRaises(ValueError):
            score([self.colors[0]] * 8, self.colors)

    def test_invalid_unknown(self):
        with self.assertRaises(ValueError):
            score(self.colors, self.colors[:7] + ["orange"])

    def test_invalid_length(self):
        with self.assertRaises(ValueError):
            score(self.colors[:7], self.colors)

    def test_no_mutation(self):
        first = self.colors.copy()
        second = self.colors.copy()
        score(first, second)
        self.assertEqual(first, self.colors)
        self.assertEqual(second, self.colors)


if __name__ == "__main__":
    unittest.main()
