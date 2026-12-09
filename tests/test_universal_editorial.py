import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
import universal_editorial as u


class UniversalEditorialTests(unittest.TestCase):
    def test_targets_and_equipment(self):
        out = {}
        counts = u.overlay(out, [])
        self.assertEqual(counts["completion_guides"], 35)
        self.assertEqual(counts["equipment_guides"], 12)
        self.assertEqual(counts["card_set_guides"], 18)
        self.assertEqual(counts["contextual_images_added"], 5)
        self.assertEqual(len(out), 65)
        for rec in out.values():
            self.assertTrue(rec["sources"])
            self.assertTrue(rec["sections"])
            self.assertEqual(rec["status"], "community")
            if "image" in rec["entity"]:
                self.assertTrue(rec["gallery"])
                self.assertTrue(rec["entity"]["image"].startswith("/VI/_next/static/media/"))
        self.assertEqual(u.overlay(out, []), {})

    def test_preserve_existing_and_skip_spoilers(self):
        existing = {"name": "Original", "gallery": [{"src": "authentic"}]}
        out = {("vehicles", "original"): existing}
        base = [
            {"category": "vehicles", "slug": "original", "name": "Original"},
            {"category": "vehicles", "slug": "hidden", "name": "Hidden", "spoiler": True,
             "source": {"url": "https://example.com"}, "summary": "Hidden"},
            {"category": "weapons", "slug": "test", "name": "Test",
             "source": {"url": "https://example.com"}, "stats": {"damage": 0},
             "fields": [["Price", "100"]]},
        ]
        counts = u.overlay(out, base)
        self.assertIs(out[("vehicles", "original")], existing)
        self.assertNotIn(("vehicles", "hidden"), out)
        self.assertEqual(counts["catalogue_reference_sheets"], 1)
        facts = out[("weapons", "test")]["sections"][0]["blocks"][0]["items"]
        self.assertIn(["Damage (source rating)", "0"], facts)
        self.assertEqual(u.overlay(out, base), {})

    def test_no_shadowing_base_guide(self):
        out = {}
        base = [{"category": "guides", "slug": "equipment-reference-binoculars"}]
        counts = u.overlay(out, base)
        self.assertEqual(counts["equipment_guides"], 11)
        self.assertNotIn(("guides", "equipment-reference-binoculars"), out)
