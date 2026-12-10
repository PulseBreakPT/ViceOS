from copy import deepcopy
import unittest

import catalog
from bottle_shore_editorial import apply_bottle_panels, append_bottle_series, CUES


class BottleShoreTests(unittest.TestCase):
    def test_existing_bottle_pins_are_enriched_without_moving(self):
        _, old, _, _ = catalog.base_entities(include_legacy=False)
        new = deepcopy(old)
        self.assertEqual(apply_bottle_panels(new), set(CUES))
        self.assertFalse(apply_bottle_panels(new))
        for before, after in zip(old, new, strict=True):
            if before["id"] in CUES:
                self.assertEqual({k:v for k,v in before.items() if k != "description"},
                                 {k:v for k,v in after.items() if k not in ("description","reference_source")})
            else:
                self.assertEqual(before, after)

    def test_newer_cue_is_preserved_atomically(self):
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        next(p for p in pins if p["id"]=="message-bottle-006")["description"]="External reviewed note"
        old = deepcopy(pins)
        with self.assertRaises(ValueError):
            apply_bottle_panels(pins)
        self.assertEqual(pins, old)

    def test_bottle_series_keeps_existing_content(self):
        d={"collectibles/bottle":{"name":"Messages in a bottle","sections":[{"title":"Map reference illustration"}]}}
        self.assertTrue(append_bottle_series(d))
        self.assertFalse(append_bottle_series(d))
        self.assertEqual(len(d["collectibles/bottle"]["sections"]),3)
        self.assertEqual(d["collectibles/bottle"]["sections"][-1]["title"],"Map reference illustration")
        for r in d["collectibles/bottle"]["sections"][:2]:
            self.assertFalse(r["spoiler"])
