import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
import wildlife_editorial as w

class WildlifeEditorialTests(unittest.TestCase):
    def test_batch(self):
        rows = w.read_rows()
        self.assertEqual(len(rows), 136)
        out = {}
        self.assertEqual(w.overlay(out, [])["new"], 136)
        self.assertEqual(len(out), 136)
        for rec in out.values():
            self.assertTrue(rec["sources"])
            self.assertNotIn("image", rec["entity"])
        self.assertEqual(w.overlay(out, []).get("new", 0), 0)
    def test_reconcile(self):
        rows = [r for r in w.read_rows() if r["slug"] == "balinese"]
        out = {("animals", "existing"): {"name": "Balinse", "source": {"url": "https://example.com"}, "sections": [], "gallery": [{"src": "existing"}]}}
        w.overlay(out, [], rows)
        self.assertEqual(len(out), 1)
        self.assertEqual(out[("animals", "existing")]["gallery"][0]["src"], "existing")
    def test_ambiguity(self):
        rows = [r for r in w.read_rows() if r["slug"] == "balinese"]
        base = [{"category": "animals", "slug": "one", "name": "Balinese"}, {"category": "animals", "slug": "two", "name": "Balinse"}]
        out = {}
        self.assertEqual(w.overlay(out, base, rows), {"ambiguous": 1})
        self.assertFalse(out)
