import copy
import unittest

import catalog
from standout_sighting_editorial import apply_sighting_panels, append_sighting_articles, read


class StandoutSightings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.pins, _, _ = catalog.build()

    def test_existing_vehicle_positions_and_idempotence(self):
        rows = read("notes")
        pins = copy.deepcopy(self.pins)
        index = {x["id"]: x for x in pins}
        ids = {x["id"] for x in rows}
        before = {k: (v["name"], v["kind"], v["x"], v["y"]) for k, v in index.items()}
        self.assertEqual(len(ids), 29)
        self.assertEqual(apply_sighting_panels(pins), ids)
        self.assertEqual(before, {k: (v["name"], v["kind"], v["x"], v["y"]) for k, v in index.items()})
        self.assertTrue(all(index[k]["reference_source"]["url"].endswith(".webp") for k in ids))
        self.assertEqual(apply_sighting_panels(pins), set())

    def test_wrong_identity_cannot_partially_apply(self):
        first, second = read("notes")[:2]
        pins = [copy.deepcopy(p) for p in self.pins if p["id"] in {first["id"], second["id"]}]
        before = copy.deepcopy(pins)
        with self.assertRaises(ValueError):
            apply_sighting_panels(pins, [first, {**second, "name": first["name"]}])
        self.assertEqual(pins, before)
        with self.assertRaises(ValueError):
            apply_sighting_panels(pins, [first, {**second, "frame": first["frame"]}])
        self.assertEqual(pins, before)

    def test_dossiers_keep_existing_editorial_and_source(self):
        rows = read("articles")
        prior = {"title": "Original review", "blocks": [{"t": "p", "text": "Preserve existing analysis."}]}
        credit = {"name": "Vehicle photo on GTA Town", "url": "https://gtatown.com/embed/w/vehicle/example"}
        docs = {f'vehicles/{r["slug"]}': {
            "key": "vehicles", "slug": r["slug"], "sections": [copy.deepcopy(prior)], "sources": [credit]
        } for r in rows}
        self.assertEqual(append_sighting_articles(docs), 7)
        for doc in docs.values():
            self.assertEqual(doc["sections"][0], prior)
            self.assertEqual(doc["sources"][0], credit)
            self.assertEqual(doc["sections"][1]["blocks"][0]["claim_source"]["status"], "observed")
            self.assertFalse(doc["sections"][1]["spoiler"])
        self.assertEqual(append_sighting_articles(docs), 0)

    def test_newer_pin_description_is_not_overwritten(self):
        row = read("notes")[0]
        pin = next(copy.deepcopy(p) for p in self.pins if p["id"] == row["id"])
        pin["description"] = "Already checked after this round."
        with self.assertRaises(ValueError):
            apply_sighting_panels([pin], [row])
        self.assertEqual(pin["description"], "Already checked after this round.")
