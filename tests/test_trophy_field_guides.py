from copy import deepcopy
import json
from pathlib import Path
import unittest

import catalog
import sitemap
from trophy_field_guides import CONTEXT, RANGE_GUIDE, add_trophy_and_range_guides, apply_range_panels, review


class TrophyFieldGuidesTests(unittest.TestCase):
    def test_map_notes_are_strict_and_idempotent(self):
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        old = deepcopy(pins)
        rows = review()["ranges"]
        with self.assertRaises(ValueError):
            apply_range_panels(pins, rows[:-1])
        self.assertEqual(pins, old)
        ids = apply_range_panels(pins)
        self.assertEqual(len(ids), 15)
        self.assertEqual(len(ids - CONTEXT), 12)
        for before, after in zip(old, pins):
            if before["id"] not in ids:
                self.assertEqual(before, after)
                continue
            self.assertFalse(before["description"])
            self.assertTrue(after["description"])
            self.assertEqual(before, {k: before.get(k, v) if k == "description" else v
                                     for k, v in after.items() if k != "reference_source"})
        self.assertFalse(apply_range_panels(pins))

    def test_append_only_guides_and_spoiler_flags(self):
        dossier = {"sections": [{"title": "Original", "blocks": []}]}
        synthetic = {RANGE_GUIDE: deepcopy(dossier), "trophies/hidden-20": {"sections": ["existing"]}}
        added = add_trophy_and_range_guides(synthetic)
        self.assertEqual(len(added), 19)
        self.assertNotIn("trophies/hidden-20", added)
        stunt = synthetic["trophies/cunning-stunts"]
        original, diagnostic = stunt["sections"]
        self.assertEqual(original["title"], "Combine the four stunt counters")
        self.assertIn("250 successful stunt events", original["blocks"][0]["text"])
        self.assertIn("100% line asks for 300", original["blocks"][0]["text"])
        self.assertEqual(diagnostic["title"], "Check whether a jump registered")
        self.assertFalse(diagnostic["spoiler"])
        regional, reward = diagnostic["blocks"]
        self.assertIn("press the right stick", regional["text"])
        self.assertIn("a completed one is white", regional["text"])
        self.assertEqual(regional["claim_source"]["url"], "https://www.powerpyx.com/gta-6-all-stunt-jump-locations/")
        self.assertIn("reward is separate from Cunning Stunts", reward["text"])
        self.assertIn("do not promise to restore", reward["text"])
        self.assertEqual(reward["claim_source"]["status"], "official")
        self.assertFalse(add_trophy_and_range_guides(synthetic))
        self.assertEqual(synthetic[RANGE_GUIDE]["sections"][0], dossier["sections"][0])
        self.assertEqual(len(synthetic[RANGE_GUIDE]["sections"][-1]["blocks"]), 5)
        for key in added:
            self.assertTrue(synthetic[key]["sections"][-1]["blocks"][0]["claim_source"]["locus"])
        self.assertEqual(sum(synthetic[key]["sections"][0]["spoiler"] for key in added
                             if key.startswith("trophies/")), 5)
        for key in added:
            self.assertNotIn("entity", synthetic[key])
        existing = {RANGE_GUIDE: deepcopy(dossier), "trophies/gunslinger": {"summary": "prior"}}
        snapshot = deepcopy(existing)
        with self.assertRaises(ValueError):
            add_trophy_and_range_guides(existing)
        self.assertEqual(existing, snapshot)


    def test_arcade_guide_and_trophy_link_to_the_same_cabinet(self):
        root = Path(__file__).resolve().parents[1]
        routes = {route["path"]: route for route in sitemap.ROUTES}
        guide = sitemap.load_page(routes["/guides/arcade-games"])
        media = sitemap.load_page(routes["/media/in-game"])
        trophy = json.loads((root / "backend/content/records/trophies/stick-fiddler.json").read_text())
        links = [link[1] for section in guide["sections"] for link in section["links"]]
        self.assertIn("/map?pin=arcade-009", links)
        self.assertIn("/track/trophies/stick-fiddler", links)
        self.assertIn("/guides/arcade-games", [link[1] for section in media["sections"] for link in section["links"]])
        cabinet = trophy["sections"][0]["blocks"][1]["items"][0]
        self.assertEqual(cabinet["map_pin"], "arcade-009")
        self.assertNotIn("ref", cabinet)
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        self.assertEqual(next(p["name"] for p in pins if p["id"] == cabinet["map_pin"]), "Bang For Your Buck")
