import copy
import json
import unittest

import catalog
from hoop_pin_editorial import DATA, add_hoop_notes, hoop_evidence


class HoopPinEditorialTests(unittest.TestCase):
    def setUp(self):
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        self.pins = {p["id"]: p for p in pins if p["kind"] == "hoop"}
        self.rows = json.loads(DATA.read_text(encoding="utf-8"))

    def test_existing_map_roster_is_preserved(self):
        baseline = {p["id"]: p for p in catalog.load("ogm_locations.json") if p["kind"] == "hoop"}
        self.assertEqual(len(baseline), 100)
        self.assertEqual(set(self.pins), set(baseline))
        notes = {r["id"]: r for r in self.rows}
        self.assertEqual(len(notes), 100)
        self.assertEqual(set(baseline), set(notes))
        for key, pin in self.pins.items():
            for field in ("name", "x", "y", "kind", "type"):
                self.assertEqual(pin[field], baseline[key][field])
            self.assertEqual(pin["source"], catalog.SRC_OGM)
            if key in notes:
                self.assertEqual(pin["description"], notes[key]["description"])
                self.assertEqual(pin["reference_source"], hoop_evidence(key, notes[key]["evidence"]))
            else:
                self.assertEqual(pin["description"], baseline[key]["description"])
                self.assertNotIn("reference_source", pin)

    def test_preserves_existing_editorial_and_is_idempotent(self):
        pins = copy.deepcopy(list(self.pins.values()))
        next(pin for pin in pins if pin["id"] == self.rows[0]["id"])["description"] = "Already reviewed."
        before = copy.deepcopy(pins)
        self.assertEqual(len(add_hoop_notes(pins)), 100)
        self.assertEqual(pins, before)

    def test_exact_identity_and_source_reject_bad_batch_atomically(self):
        pins = copy.deepcopy(list(self.pins.values()))
        first = next(p for p in pins if p["id"] == self.rows[0]["id"])
        first["description"] = ""
        first.pop("reference_source")
        before = copy.deepcopy(pins)
        for bad in (self.rows[0], dict(self.rows[1], name="Wrong hoop"),
                    dict(self.rows[1], evidence="../other.webp"),
                    dict(self.rows[1], evidence=self.rows[0]["evidence"])):
            with self.assertRaises(ValueError):
                add_hoop_notes(pins, [self.rows[0], bad])
            self.assertEqual(pins, before)

    def test_only_original_challenge_prose_reaches_display_only(self):
        import records
        from hoop_pin_editorial import restore_hoop_challenge_prose

        dossiers = {}
        authored = records.load([])
        restore_hoop_challenge_prose(dossiers, authored)
        self.assertEqual(len(dossiers), 2)
        for key, entry in dossiers.items():
            self.assertNotIn("summary", entry)
            self.assertNotIn("entity", entry)
            self.assertNotIn("gtatown.com", json.dumps(entry))
            count = 2 if key[1] == "basketball-rookie" else 1
            self.assertEqual(len(entry["sections"]), count)
            self.assertEqual(entry["sections"], authored[key]["sections"][-count:])
            if count == 2:
                self.assertEqual(entry["sections"][0]["title"], "Three baskets at one stop")
                self.assertIn("boundary between Salton and Tequesta", entry["sections"][1]["blocks"][0]["text"])
                self.assertEqual(entry["sources"][-1]["url"], "https://www.powerpyx.com/gta-6-all-challenges-guide/")


    def test_rookie_shortcuts_allow_only_the_reviewed_hoops(self):
        import records
        from hoop_pin_editorial import restore_hoop_challenge_prose

        authored = records.load([])
        key = ("challenges", "basketball-rookie")
        dossiers = {}
        restore_hoop_challenge_prose(dossiers, authored)
        section = dossiers[key]["sections"][0]
        ids = [row["map_pin"] for row in section["blocks"][1]["items"]]
        self.assertEqual(ids, ["basketball-010", "basketball-013", "basketball-014", "basketball-015"])
        self.assertTrue(all(pin in self.pins for pin in ids))
        bad = copy.deepcopy(authored)
        section = next(s for s in bad[key]["sections"] if s["title"] == "Three baskets at one stop")
        section["blocks"][1]["items"][0]["map_pin"] = "basketball-096"
        with self.assertRaisesRegex(ValueError, "Unverified Port Gellhorn hoop shortcuts"):
            restore_hoop_challenge_prose({}, bad)

    def test_salton_shortcuts_reject_unreviewed_pins_and_tracking(self):
        import records
        from hoop_pin_editorial import restore_hoop_challenge_prose

        authored = records.load([])
        key = ("challenges", "basketball-rookie")
        dossiers = {}
        restore_hoop_challenge_prose(dossiers, authored)
        section = dossiers[key]["sections"][1]
        rows = section["blocks"][1]["items"]
        ids = [row["map_pin"] for row in rows]
        self.assertEqual(ids, ["basketball-070", "basketball-071", "basketball-072", "basketball-073"])
        self.assertTrue(all(pin in self.pins for pin in ids))
        self.assertFalse(section["blocks"][1]["track"])
        for invalid in ("basketball-055", "basketball-071"):
            bad = copy.deepcopy(authored)
            bad[key]["sections"][-1]["blocks"][1]["items"][0]["map_pin"] = invalid
            with self.assertRaisesRegex(ValueError, "Unverified Salton–Tequesta hoop shortcuts"):
                restore_hoop_challenge_prose({}, bad)
        bad = copy.deepcopy(authored)
        bad[key]["sections"][-1]["blocks"][1]["track"] = True
        with self.assertRaisesRegex(ValueError, "Unverified Salton–Tequesta hoop shortcuts"):
            restore_hoop_challenge_prose({}, bad)
