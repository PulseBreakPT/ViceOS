from copy import deepcopy
import json
import unittest

import catalog
import sitemap
from style_location_notes import apply_style_locations, DATA


class StyleLocationTests(unittest.TestCase):
    def setUp(self):
        _, self.base, _, _ = catalog.base_entities(include_legacy=False)
        self.rows = json.loads(DATA.read_text(encoding="utf-8"))

    def test_exact_pins_only_and_idempotent(self):
        out = deepcopy(self.base)
        expected = {r["id"] for r in self.rows}
        self.assertEqual(len(expected), 19)
        self.assertEqual(apply_style_locations(out), expected)
        self.assertFalse(apply_style_locations(out))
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
            apply_style_locations(out, self.rows)
        self.assertEqual(out, self.base)

    def test_wardrobe_remains_a_checklist_and_stores_a_catalogue(self):
        routes = {route["path"]:route for route in sitemap.ROUTES}
        for path, template, entity in (("/style/wardrobe","checklist","outfits"),("/style/stores","catalog","clothing")):
            r = routes[path]
            self.assertEqual((r["template"], r["entity"]), (template, entity))
            self.assertTrue(r["notes"])
            self.assertTrue(all(section["body"] for section in sitemap.load_page(r)["sections"]))
