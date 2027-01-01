import unittest
from psywealth_luscher.i18n import report

ORDER = ["gray", "blue", "green", "red", "yellow", "violet", "brown", "black"]

class ReflectionTests(unittest.TestCase):
    def test_all_colors_and_locales(self):
        for lang in ("en", "es", "ru"):
            for i in range(8):
                order = ORDER[i:] + ORDER[:i]
                result = report(ORDER, order, lang)
                r = result["reflection_report"]
                self.assertEqual([x["id"] for x in r["themes"]], order[:3])
                self.assertEqual([x["rank"] for x in r["themes"]], [1, 2, 3])
                self.assertEqual(r["state"], [])
                self.assertIsNone(result["clinical_interpretation"])
                self.assertTrue(r["state_note"])
                self.assertTrue(r["disclaimer"])
                self.assertEqual(len(r["sources"]), 4)
                self.assertTrue(all(x["url"].startswith("https://") for x in r["sources"]))
                self.assertEqual(r, report(ORDER, order, lang)["reflection_report"])

    def test_partial_and_boundary_ratings(self):
        for lang in ("en", "es", "ru"):
            for key in ("mood", "energy", "stress", "comfort"):
                for value in (0, 3, 4, 6, 7, 10):
                    r = report(ORDER, ORDER[::-1], lang, {key: value})["reflection_report"]
                    self.assertEqual([(x["id"], x["value"]) for x in r["state"]], [(key, value)])
                    self.assertIn(f"{value}/10", r["state"][0]["text"])
                    self.assertEqual(len(r["practices"]), 1)

    def test_color_independent_state(self):
        for lang in ("en", "es", "ru"):
            a = report(ORDER, ORDER, lang, {"mood": 8})["reflection_report"]
            b = report(ORDER, ORDER[::-1], lang, {"mood": 8})["reflection_report"]
            self.assertEqual(a["state"], b["state"])
            self.assertEqual(a["practices"], b["practices"])
            self.assertNotEqual(a["themes"], b["themes"])

    def test_invalid_ratings(self):
        for value in (-1, 11, True, 1.5):
            with self.assertRaises(ValueError):
                report(ORDER, ORDER, "en", {"mood": value})
