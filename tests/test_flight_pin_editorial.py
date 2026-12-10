import copy
import unittest
from collections import Counter

import catalog
from flight_pin_editorial import add_flight_notes, restore_flight_guides


class TestFlightPinEditorial(unittest.TestCase):
    def setUp(self):
        self.ents, self.pins, self.kinds, _ = catalog.base_entities(include_legacy=False)

    def test_move_only_gear_and_keep_origins(self):
        raw = {p["id"]: p for p in catalog.load("ogm_locations.json") if p["kind"] in {"basejump", "knife"}}
        live = {p["id"]: p for p in self.pins if p["kind"] in {"basejump", "knife", "parachute"}}
        self.assertEqual(raw.keys(), live.keys())
        self.assertEqual(Counter(p["kind"] for p in live.values()), {"basejump":25, "knife":40, "parachute":35})
        for i,p in live.items():
            r = raw[i]
            self.assertEqual((r["x"], r["y"], r["name"]), (p["x"],p["y"],p["name"]))
            self.assertEqual(p["source"],catalog.SRC_OGM)
            if p["kind"] == "parachute":
                self.assertEqual(p["description"],r["description"])
                self.assertNotIn("reference_source",p)
            else:
                self.assertTrue(p["description"])
                self.assertIn("reference_source",p)
        self.assertEqual(len({p["description"] for p in live.values() if p["kind"] != "parachute"}),65)

    def test_notes_are_idempotent_and_guides_preserve_existing(self):
        new_pins = copy.deepcopy(self.pins)
        self.assertEqual(len(add_flight_notes(new_pins)),65)
        self.assertEqual(new_pins,self.pins)
        records={("activities","knife"):{"title":"keep"}}
        restore_flight_guides(records,self.ents)
        self.assertEqual(records[("activities","knife")]["title"], "keep")
        self.assertEqual(len(records[("activities","knife")]["sections"]), 3)
        once = copy.deepcopy(records)
        restore_flight_guides(records,self.ents)
        self.assertEqual(records,once)
        self.assertEqual(len(records),3)
