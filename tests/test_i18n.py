import unittest
from psywealth_luscher.i18n import catalog, instructions, normalize, report
from psywealth_luscher.scoring import COLORS

class InternationalTests(unittest.TestCase):
    def setUp(self):
        self.order = list(COLORS)

    def test_locale_fallback(self):
        self.assertEqual(normalize("es-ES"), "es")
        self.assertEqual(normalize("RU_ru"), "ru")
        self.assertEqual(normalize("fr"), "en")
        self.assertEqual(instructions()["locale"], "en")

    def test_catalog_parity(self):
        base = catalog("en")
        for lang in ("es", "ru"):
            other = catalog(lang)
            self.assertEqual(set(base), set(other))
            self.assertEqual(set(base["ui"]), set(other["ui"]))
            self.assertEqual(len(other["names"]), 8)
            self.assertEqual(len(other["associations"]), 8)

    def test_localized_report(self):
        results = [report(self.order, self.order[::-1], lang) for lang in ("en", "es", "ru")]
        self.assertEqual(len(set(r["summary"] for r in results)), 3)
        for r in results:
            self.assertEqual(r["spearman_rho_between_passes"], -1.0)
            self.assertIsNone(r["clinical_interpretation"])
            self.assertIsNone(r["self_report"])
            self.assertEqual(r["top_three_overlap"], [])
            self.assertEqual(len(r["largest_rank_changes"]), 2)

    def test_checkin(self):
        r = report(self.order, self.order, "es", {"mood": 0, "energy": 10})
        self.assertEqual(r["self_report"]["ratings"], {"mood": 0, "energy": 10})
        self.assertEqual(r["largest_rank_changes"], [])
        self.assertEqual(len(r["top_three_overlap"]), 3)
        self.assertIsNone(report(self.order, self.order, checkin={})["self_report"])

    def test_checkin_validation(self):
        for bad in ({"mood": -1}, {"energy": 11}, {"stress": True}, {"other": 5}, {"comfort": 2.5}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                report(self.order, self.order, checkin=bad)
