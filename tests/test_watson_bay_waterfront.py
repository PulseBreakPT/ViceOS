"""Verify two sourced waterfront points without changing distinct old IDs."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
import catalog


class WatsonBayWaterfrontTests(unittest.TestCase):
    def test_exact_pins_count_and_existing_site_preservation(self):
        entities, pins, meta, _ = catalog.build()
        by_id = {pin["id"]: pin for pin in pins}
        expected = {"place-L724": ("Captain's Pier", "Pier", 348.4, 619.7),
                    "place-L5226": ("Royal Bay Marina", "Marina", 369.2, 615.1)}
        for id, (name, kind, x, y) in expected.items():
            with self.subTest(id=id):
                pin = by_id[id]
                self.assertEqual((pin["name"], pin["type"], pin["x"], pin["y"]), (name, kind, x, y))
                self.assertEqual(pin["kind"], "transport")
                self.assertEqual(pin["source"]["licence"], "CC BY 4.0")
                self.assertIn("GTADB", pin["source"]["name"])
                self.assertEqual(sum(r.get("map", {}).get("pin") == id for r in entities if r.get("map")), 1)
        self.assertEqual(by_id["place-L619"]["name"], "Marina")
        self.assertEqual(by_id["place-L38"]["kind"], "building")
        self.assertEqual(by_id["place-L1421"]["name"], "Brian's Marina Workshop")
        self.assertEqual(len(by_id), len(pins))
        self.assertEqual(next(k["count"] for k in meta["kinds"] if k["key"] == "transport"),
                         sum(p["kind"] == "transport" for p in pins))
