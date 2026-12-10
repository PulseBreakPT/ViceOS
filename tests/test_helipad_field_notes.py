from copy import deepcopy
import unittest

import catalog
from helipad_field_notes import GUIDE, apply_helipad_notes, append_helipad_guide, reviewed


class HelipadFieldNotesTest(unittest.TestCase):
    def test_existing_identity_and_release_idempotence(self):
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        old = deepcopy(pins)
        targets = apply_helipad_notes(pins)
        self.assertEqual(len(targets), 38)
        self.assertEqual(len([p for p in pins if p["kind"] == "x-helipad"]), 56)
        self.assertFalse(apply_helipad_notes(pins))
        for prev, new in zip(old, pins, strict=True):
            if prev["id"] in targets:
                self.assertFalse(prev.get("description"))
                self.assertTrue(new["description"])
                self.assertEqual({k:v for k,v in new.items() if k not in {"description", "reference_source"}},
                                 {k:v for k,v in prev.items() if k not in {"description", "reference_source"}})
            else:
                self.assertEqual(prev, new)

    def test_conflict_blocks_all_writes(self):
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        pins = [p for p in pins if p["kind"] == "x-helipad"]
        by_id = {p["id"]:p for p in pins}
        by_id["helipad-049"]["description"] = "Already authored"
        old = deepcopy(pins)
        with self.assertRaises(ValueError):
            apply_helipad_notes(pins)
        self.assertEqual(old, pins)
        rows = reviewed()
        rows[-1]["chart"] = 0
        with self.assertRaises(ValueError):
            apply_helipad_notes(pins, rows)
        self.assertEqual(old, pins)

    def test_original_challenge_content_remains(self):
        old = {"title": "Original challenge instructions", "blocks": []}
        rec = {GUIDE: {"sections": [old]}}
        self.assertEqual(append_helipad_guide(rec), {GUIDE})
        self.assertFalse(append_helipad_guide(rec))
        self.assertEqual(rec[GUIDE]["sections"][0], old)
        self.assertIn("43 candidate", rec[GUIDE]["sections"][1]["blocks"][0]["text"])
