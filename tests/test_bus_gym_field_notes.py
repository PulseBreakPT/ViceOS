from copy import deepcopy
import json
import unittest

import catalog
import sitemap
from bus_gym_field_notes import apply_bus_gym_locations, DATA


class BusGymFieldTests(unittest.TestCase):
    def setUp(self):
        _, self.base, _, _ = catalog.base_entities(include_legacy=False)
        self.rows = json.loads(DATA.read_text(encoding="utf-8"))

    def test_exact_pins_only_and_idempotent(self):
        out = deepcopy(self.base)
        expected = {r["id"] for r in self.rows}
        self.assertEqual(len(expected), 191)
        self.assertEqual(apply_bus_gym_locations(out), expected)
        self.assertFalse(apply_bus_gym_locations(out))
        for before, after in zip(self.base, out, strict=True):
            if before["id"] in expected:
                self.assertEqual({k:v for k,v in before.items() if k != "description"},
                                 {k:v for k,v in after.items() if k not in ("description","reference_source")})
            else:
                self.assertEqual(before, after)

    def test_bad_evidence_does_not_change_any_pins(self):
        out = deepcopy(self.base)
        self.rows[-1]["frame"] = self.rows[0]["frame"]
        with self.assertRaises(ValueError):
            apply_bus_gym_locations(out, self.rows)
        self.assertEqual(out, self.base)

    def test_guide_map_links_target_the_reviewed_pins(self):
        routes = {route["path"]: route for route in sitemap.ROUTES}
        known = {r["id"] for r in self.rows}
        for path in ("/guides/public-buses", "/guides/fitness-and-gyms"):
            p = sitemap.load_page(routes[path])
            self.assertEqual(p["path"], path)
            anchors = [link[1].split("?pin=",1)[1] for s in p["sections"] for link in s["links"] if "?pin=" in link[1]]
            self.assertEqual(len(anchors), 5 if path == "/guides/public-buses" else 4)
            self.assertTrue(set(anchors) <= known)


class EffigyFieldNotesTests(unittest.TestCase):
    def test_only_the_three_reconciled_effigies_change(self):
        from effigy_field_notes import QUEST_PINS, apply_effigy_field_notes

        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        before = deepcopy(pins)
        pins_by_id = {p["id"]: p for p in pins}
        pins_by_id["random-event-056"]["x"] += 1
        tampered = deepcopy(pins)
        with self.assertRaises(ValueError):
            apply_effigy_field_notes(pins)
        self.assertEqual(pins, tampered)

        pins = deepcopy(before)
        self.assertEqual(apply_effigy_field_notes(pins), set(QUEST_PINS))
        self.assertFalse(apply_effigy_field_notes(pins))
        for a, b in zip(before, pins, strict=True):
            if a["id"] not in QUEST_PINS:
                self.assertEqual(a, b)
            else:
                self.assertEqual({k:v for k,v in a.items() if k != "description"},
                                 {k:v for k,v in b.items() if k not in ("description", "reference_source")})
        route = next(r for r in sitemap.ROUTES if r["path"] == "/guides/tree-effigies")
        guide = sitemap.load_page(route)
        map_links = [u for s in guide["sections"] for _,u in s["links"] if u.startswith("/map?pin=")]
        self.assertEqual(map_links, [f"/map?pin={p}" for p in QUEST_PINS])
