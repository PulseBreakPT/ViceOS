import copy
import json
import unittest

import catalog
from card_pin_editorial import DATA, FRAMES, add_card_notes


class CardPinEditorialTests(unittest.TestCase):
    def setUp(self):
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        self.pins = {p["id"]: p for p in pins if p["kind"] == "card"}
        self.rows = json.loads(DATA.read_text(encoding="utf-8"))

    def test_exact_existing_pins_and_credits(self):
        raw = {p["id"]: p for p in catalog.load("ogm_locations.json") if p["kind"] == "card"}
        self.assertEqual(self.pins.keys(), raw.keys())
        notes = {r["id"]: r for r in self.rows}
        self.assertEqual(len(notes), 101)
        self.assertEqual(len({r["evidence"] for r in self.rows}), 101)
        for key, pin in self.pins.items():
            for field in ("name", "x", "y", "kind", "type"):
                self.assertEqual(pin[field], raw[key][field])
            self.assertEqual(pin["source"], catalog.SRC_OGM)
            if key in notes:
                self.assertFalse(raw[key].get("description"))
                self.assertEqual(pin["description"], notes[key]["description"])
                self.assertEqual(pin["reference_source"]["url"], FRAMES + notes[key]["evidence"])
            else:
                self.assertEqual(pin["description"], raw[key]["description"])
                self.assertFalse(pin.get("reference_source"))

    def test_idempotent_and_preserves_existing_text(self):
        pins = copy.deepcopy(list(self.pins.values()))
        next(p for p in pins if p["id"] == self.rows[0]["id"])["description"] = "Already edited."
        before = copy.deepcopy(pins)
        self.assertEqual(len(add_card_notes(pins)), 101)
        self.assertEqual(pins, before)

    def test_no_partial_mutation_when_evidence_or_identity_fails(self):
        pins = copy.deepcopy(list(self.pins.values()))
        first = next(p for p in pins if p["id"] == self.rows[0]["id"])
        first["description"] = ""
        first.pop("reference_source")
        before = copy.deepcopy(pins)
        r = self.rows[1]
        for bad in (dict(r, name="Different variant"), dict(r, evidence="../other.webp"), self.rows[0]):
            with self.assertRaises(ValueError):
                add_card_notes(pins, [self.rows[0], bad])
            self.assertEqual(pins, before)
