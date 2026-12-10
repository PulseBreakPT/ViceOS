import copy
import json
import unittest

import catalog
from bridge_pin_editorial import DATA, IMAGE_BASE, add_bridge_notes


class BridgePinEditorialTests(unittest.TestCase):
    def setUp(self):
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        self.pins = [p for p in pins if p["kind"] == "bridge"]
        self.rows = json.loads(DATA.read_text(encoding="utf-8"))

    def test_published_geojson_identity_and_original_credit_do_not_change(self):
        raw = {p["id"]: p for p in catalog.load("ogm_locations.json") if p["kind"] == "bridge"}
        self.assertEqual(len(raw), 202)
        self.assertEqual(set(raw), {p["id"] for p in self.pins})
        notes = {r["id"]: r for r in self.rows}
        self.assertEqual(len(notes), 202)
        for pin in self.pins:
            key = pin["id"]
            self.assertEqual([pin[k] for k in ("name", "x", "y")],
                             [raw[key][k] for k in ("name", "x", "y")])
            self.assertEqual(pin["source"], catalog.SRC_OGM)
            if key in notes:
                self.assertEqual(pin["description"], notes[key]["description"])
                self.assertEqual(pin["reference_source"]["url"], IMAGE_BASE + notes[key]["evidence"])
            else:
                self.assertEqual(pin["description"], raw[key]["description"])
                self.assertNotIn("reference_source", pin)

    def test_idempotent_and_does_not_replace_existing_editorial(self):
        edited = copy.deepcopy(self.pins)
        chosen = next(p for p in edited if p["id"] == self.rows[0]["id"])
        chosen["description"] = "Already reviewed separately."
        before = copy.deepcopy(edited)
        self.assertEqual(len(add_bridge_notes(edited)), 202)
        self.assertEqual(edited, before)

    def test_invalid_batch_cannot_partially_apply(self):
        pins = copy.deepcopy(self.pins)
        chosen = next(p for p in pins if p["id"] == self.rows[0]["id"])
        chosen["description"] = ""
        chosen.pop("reference_source")
        before = copy.deepcopy(pins)
        for bad in [dict(self.rows[1], name="Wrong bridge"), self.rows[0],
                    dict(self.rows[1], evidence="../unreviewed.jpg")]:
            with self.assertRaises(ValueError):
                add_bridge_notes(pins, [self.rows[0], bad])
            self.assertEqual(pins, before)
