import copy
import json
import unittest

import catalog
from stunt_pin_editorial import DATA, add_notes


class TestStuntPinEditorial(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(DATA.read_text(encoding="utf-8"))
        self.pins = catalog.base_entities(include_legacy=False)[1]

    def test_exact_pins_render_original_notes_and_keep_map_credit(self):
        by_id = {p["id"]: p for p in self.pins if p["kind"] == "stunt"}
        self.assertEqual(len(by_id), 130)
        self.assertEqual({row["id"] for row in self.rows}, set(by_id))
        self.assertEqual(len(self.rows), 130)
        self.assertEqual(len({r["description"] for r in self.rows}), 130)
        self.assertEqual(len({r["source"]["url"] for r in self.rows}), 130)
        for row in self.rows:
            published = by_id[row["id"]]
            self.assertEqual(published["description"], row["description"])
            self.assertEqual(published["reference_source"], row["source"])
            self.assertEqual(published["source"], catalog.SRC_OGM)
        # Aliases must not change the stable names, IDs, timings or source.
        self.assertIn("Southpoint", by_id["stunt-jump-001"]["description"])
        self.assertIn("Thundergulf", by_id["stunt-jump-034"]["description"])

    def test_idempotent_and_does_not_replace_valid_text(self):
        before = copy.deepcopy(self.pins)
        add_notes(self.pins, self.rows)
        self.assertEqual(self.pins, before)
        pin = next(p for p in self.pins if p["id"] == self.rows[0]["id"])
        pin["description"] = "Already verified elsewhere"
        add_notes(self.pins, self.rows)
        self.assertEqual(pin["description"], "Already verified elsewhere")

    def test_identity_conflict_and_unexpected_video_are_rejected(self):
        self.rows[0]["name"] = "Wrong jump"
        with self.assertRaises(ValueError):
            add_notes(self.pins, self.rows)
        self.rows[0]["name"] = next(p["name"] for p in self.pins if p["id"] == self.rows[0]["id"])
        self.rows[0]["source"]["url"] = "https://example.com/"
        with self.assertRaises(ValueError):
            add_notes(self.pins, self.rows)
