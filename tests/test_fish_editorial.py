import copy
import json
import unittest

import catalog
from fish_editorial import MANIFEST, overlay


class TestFishEditorial(unittest.TestCase):
    def setUp(self):
        self.review = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.locations = catalog.load("ogm_locations.json")

    def test_native_existing_targets_and_no_images(self):
        out = {}
        targets = overlay(out, self.locations, self.review)
        self.assertEqual(len(targets), 28)
        ents = {(e["category"], e["slug"]): e for e in catalog.build()[0]}
        for key in targets:
            self.assertIn(key, ents)
            self.assertEqual(ents[key]["subtitle"], "Fish")
            self.assertNotIn("gallery", out[key])
            self.assertNotIn("entity", out[key])
            links = {s["url"] for s in out[key]["sources"]}
            for section in out[key]["sections"]:
                self.assertIn(section["blocks"][0]["claim_source"]["url"], links)
        self.assertEqual(out["animals", "spanish-mackerel-fish"]["name"], "Atlantic Spanish Mackerel")
        self.assertNotIn(("animals", "red-northern-snapper-fish"), out)
        self.assertNotIn(("animals", "florida-gar-fish"), out)

    def test_idempotence_and_preservation(self):
        saved_key = ("animals", "great-barracuda-fish")
        out = {saved_key: {"summary": "Existing editorial"}}
        overlay(out, self.locations, self.review)
        first = copy.deepcopy(out)
        overlay(out, self.locations, self.review)
        self.assertEqual(out, first)
        self.assertEqual(out[saved_key], {"summary": "Existing editorial"})

    def test_inconsistent_map_identity_is_rejected(self):
        self.review["records"][0]["pin"] = self.review["records"][1]["pin"]
        with self.assertRaises(ValueError):
            overlay({}, self.locations, self.review)
