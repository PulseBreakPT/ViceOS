import copy
import json
import unittest

import catalog
from card_pin_editorial import DATA, FRAMES, METEORITES, POWERPYX_CARD, add_card_notes, add_meteorite_notes


class CardPinEditorialTests(unittest.TestCase):
    def setUp(self):
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        self.pins = {p["id"]: p for p in pins if p["kind"] == "card"}
        self.rows = json.loads(DATA.read_text(encoding="utf-8"))

    def test_exact_existing_pins_and_credits(self):
        raw = {p["id"]: p for p in catalog.load("ogm_locations.json") if p["kind"] == "card"}
        self.assertEqual(self.pins.keys(), raw.keys())
        notes = {r["id"]: r for r in self.rows}
        self.assertEqual(len(notes), 195)
        self.assertEqual(len({r["evidence"] for r in self.rows}), 195)
        for key, pin in self.pins.items():
            for field in ("name", "x", "y", "kind", "type"):
                self.assertEqual(pin[field], raw[key][field])
            self.assertEqual(pin["source"], catalog.SRC_OGM)
            if key in notes:
                self.assertFalse(raw[key].get("description"))
                self.assertEqual(pin["description"], notes[key]["description"])
                base = "https://www.powerpyx.com/wp-content/uploads/" if key in POWERPYX_CARD else FRAMES
                self.assertEqual(pin["reference_source"]["url"], base + notes[key]["evidence"])
            else:
                self.assertEqual(pin["description"], raw[key]["description"])
                self.assertFalse(pin.get("reference_source"))

    def test_idempotent_and_preserves_existing_text(self):
        pins = copy.deepcopy(list(self.pins.values()))
        next(p for p in pins if p["id"] == self.rows[0]["id"])["description"] = "Already edited."
        before = copy.deepcopy(pins)
        self.assertEqual(len(add_card_notes(pins)), 195)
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

    def test_paired_delights_reject_misattributed_shared_image(self):
        for key, evidence in POWERPYX_CARD.items():
            entry = next(row for row in self.rows if row["id"] == key)
            self.assertEqual(entry["evidence"], evidence)
            with self.assertRaises(ValueError):
                add_card_notes(list(self.pins.values()), [dict(entry, evidence=f"gta6-{key}.webp")])
        self.assertNotEqual(*[self.pins[key]["reference_source"]["url"] for key in POWERPYX_CARD])

    def test_meteorites_preserve_roster_and_ignore_cards(self):
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        old = {p["id"]: p for p in catalog.load("ogm_locations.json") if p["kind"] == "meteorite"}
        latest = {p["id"]: p for p in pins if p["kind"] == "meteorite"}
        self.assertEqual(old.keys(), latest.keys())
        notes = {r["id"]: r for r in json.loads(METEORITES.read_text(encoding="utf-8"))}
        self.assertEqual(len(notes), 14)
        expected = copy.deepcopy(pins)
        self.assertEqual(add_meteorite_notes(pins), set(notes))
        self.assertEqual(pins, expected)
        for key, pin in latest.items():
            for field in ("name", "x", "y", "kind", "type"):
                self.assertEqual(pin[field], old[key][field])
            self.assertEqual(pin["source"], catalog.SRC_OGM)
            if key not in notes:
                self.assertEqual(pin["description"], old[key]["description"])
                self.assertNotIn("reference_source", pin)
            else:
                self.assertFalse(old[key]["description"])
                self.assertEqual(pin["description"], notes[key]["description"])
                self.assertEqual(pin["reference_source"]["url"], FRAMES + notes[key]["evidence"])
        with self.assertRaises(ValueError):
            add_meteorite_notes(pins, [self.rows[0]])
        self.assertEqual(pins, expected)

    def test_waink_and_flamingo_notes_preserve_roster_and_identity(self):
        from unittest.mock import patch

        from card_pin_editorial import FLAMINGOS, WAINK, add_flamingo_notes, add_waink_notes

        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        with patch("card_pin_editorial.add_waink_notes"), patch("card_pin_editorial.add_flamingo_notes"):
            _, old, _, _ = catalog.base_entities(include_legacy=False)
        for path, kind, add, expected in (
            (WAINK, "waink", add_waink_notes, 87),
            (FLAMINGOS, "flamingo", add_flamingo_notes, 29),
        ):
            before = {p["id"]: p for p in old if p["kind"] == kind}
            after = {p["id"]: p for p in pins if p["kind"] == kind}
            rows = {r["id"]: r for r in json.loads(path.read_text(encoding="utf-8"))}
            self.assertEqual(len(rows), expected)
            self.assertEqual(len({r["evidence"] for r in rows.values()}), expected)
            self.assertEqual(before.keys(), after.keys())
            for key, pin in after.items():
                for field in ("name", "x", "y", "kind", "type"):
                    self.assertEqual(pin[field], before[key][field])
                self.assertEqual(pin["source"], catalog.SRC_OGM)
                if key in rows:
                    self.assertFalse(before[key].get("description"))
                    self.assertEqual(pin["description"], rows[key]["description"])
                    self.assertEqual(pin["reference_source"]["url"], FRAMES + rows[key]["evidence"])
                else:
                    self.assertEqual(pin["description"], before[key]["description"])
                    self.assertEqual(pin.get("reference_source"), before[key].get("reference_source"))
            check = copy.deepcopy(pins)
            self.assertEqual(add(check), set(rows))
            self.assertEqual(check, pins)
            row = next(iter(rows.values()))
            check[check.index(after[row["id"]])].pop("reference_source")
            state = copy.deepcopy(check)
            for mutation in (dict(row, evidence="../x.webp"), dict(row, name="Wrong site")):
                with self.assertRaises(ValueError):
                    add(check, [mutation])
                self.assertEqual(check, state)
