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

    def test_leisure_pin_notes_are_distinct_and_keep_the_existing_roster(self):
        from unittest.mock import patch

        from leisure_pin_editorial import DATA as leisure_data, add_leisure_pin_notes

        with patch("leisure_pin_editorial.add_leisure_pin_notes"):
            _, before, _, _ = catalog.base_entities(include_legacy=False)
        _, after, _, _ = catalog.base_entities(include_legacy=False)
        groups = json.loads(leisure_data.read_text(encoding="utf-8"))
        self.assertEqual({k:len(v) for k,v in groups.items()}, {
            "magazine":32, "arcade":39, "bookswap":7, "underwater":19,
            "streetart":12, "mural":5,
        })
        rows = {r["id"]:r for group in groups.values() for r in group}
        self.assertEqual(len(rows), 114)
        self.assertEqual(len({r["evidence"] for r in rows.values()}), len(rows))
        self.assertEqual(len({r["description"] for r in rows.values()}), len(rows))
        self.assertEqual(len(before), len(after))
        for old, new in zip(before, after):
            if old["id"] in rows:
                self.assertFalse(old.get("description"))
                r = rows[old["id"]]
                self.assertEqual(new, {**old, "description":r["description"], "reference_source":{
                    "name":"Open GTA 6 Map · Gameplay reference", "url":FRAMES+r["evidence"],
                }})
            elif old["id"] == "book-swap-010":
                self.assertEqual({k:v for k,v in new.items() if k != "description"},
                                 {k:v for k,v in old.items() if k != "description"})
                self.assertIn("not a second reading objective", new["description"])
            else:
                self.assertEqual(new, old)
        staged = copy.deepcopy(after)
        self.assertEqual(add_leisure_pin_notes(staged), set(rows))
        self.assertEqual(staged, after)
        broken = copy.deepcopy(groups)
        broken["mural"][0]["evidence"] = "../wrong.webp"
        same = copy.deepcopy(before)
        with self.assertRaises(ValueError):
            add_leisure_pin_notes(same, broken)
        self.assertEqual(same, before)

    def test_book_swap_titles_match_the_correct_native_location(self):
        from leisure_guides import SWAP_STOPS, reading_records
        base, pins, _, _ = catalog.base_entities(include_legacy=False)
        index = {x["id"]: x for x in pins}
        self.assertEqual(len(SWAP_STOPS), 7)
        self.assertEqual(len({r[1] for r in SWAP_STOPS}), 7)
        self.assertEqual({r[0] for r in SWAP_STOPS}, {f"book-swap-{i:03d}" for i in range(1,8)})
        for key, title, area, _ in SWAP_STOPS:
            self.assertIn(title, index[key]["description"])
            self.assertTrue(index[key]["kind"] == "bookswap")
            if key not in {"book-swap-003","book-swap-005"}:
                self.assertEqual(index[key]["area"], area)
        self.assertEqual(index["book-swap-008"]["kind"], "magazine")
        self.assertEqual(index["book-swap-009"]["kind"], "magazine")
        dossiers = {}
        reading_records(dossiers, base)
        collection = dossiers[("collectibles","bookswap")]
        linked = next(s for s in collection["sections"] if s["title"] == "The seven Little Libraries")["blocks"][1]
        self.assertEqual([(i["map_pin"],i["title"]) for i in linked["items"]],
                         [(pin,title) for pin,title,_,_ in SWAP_STOPS])
        self.assertFalse(linked["track"])

    def test_leisure_guides_only_attach_to_existing_identities(self):
        from leisure_guides import CREDITS, expand_arcade, reading_records

        base, _, _, _ = catalog.base_entities(include_legacy=False)
        dossiers = {}
        reading_records(dossiers, base)
        self.assertEqual(set(dossiers), {("collectibles","magazine"), ("collectibles","bookswap")})
        self.assertTrue(all(r["source"]["url"].startswith("https://www.powerpyx.com/") for r in dossiers.values()))
        self.assertTrue(any("RX Men" in b.get("text","") for s in dossiers["collectibles","magazine"]["sections"] for b in s["blocks"]))
        with self.assertRaises(ValueError):
            reading_records({}, [])
        existing = {"key":"activities","slug":"arcade","gallery":[{"src":"preserved"}],
                    "sections":[{"title":"Overview","blocks":[]}],"sources":[]}
        expand_arcade(existing)
        self.assertEqual(len(existing["sections"]), 6)
        self.assertEqual(existing["sections"][0]["title"], "Overview")
        self.assertEqual(existing["gallery"], [{"src":"preserved"}])
        self.assertIn(CREDITS, {s["url"] for s in existing["sources"]})
        previous = copy.deepcopy(existing)
        expand_arcade(existing)
        self.assertEqual(existing, previous)


class ReadingPairFieldNotesTests(unittest.TestCase):
    def test_paired_racks_use_existing_stores_and_individual_titles(self):
        from leisure_guides import BOOKS, reading_records
        base, pins, _, _ = catalog.base_entities(include_legacy=False)
        docs = {}
        reading_records(docs, base)
        magazine = docs[("collectibles", "magazine")]
        section = next(s for s in magazine["sections"] if s["title"] == "Two more magazine racks with paired titles")
        self.assertEqual(section["blocks"][0]["claim_source"]["url"], BOOKS)
        markers = {p["id"]: p for p in pins}
        stores = section["blocks"][1]["items"]
        self.assertFalse(section["blocks"][1]["track"])
        self.assertEqual([x["map_pin"] for x in stores], ["convenience-store-003", "convenience-store-069"])
        self.assertEqual([markers[x["map_pin"]]["name"] for x in stores], ["Xero Food Mart - Southside", "Eager Beaver Express"])
        self.assertTrue(all(markers[x["map_pin"]]["kind"] == "store" for x in stores))
        self.assertIn("Driveshaft and Pêche", stores[0]["text"])
        self.assertIn("11:59 and Foiled", stores[1]["text"])
        self.assertEqual(magazine["metrics"], [["27", "regular reading titles"], ["30", "unique reads for completion"]])
