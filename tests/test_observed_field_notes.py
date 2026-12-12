import json
import unittest

import catalog
import records
from observed_field_notes import DATA, overlay


class ObservedFieldNotesTest(unittest.TestCase):
    def test_exact_records_gain_one_original_observation(self):
        base, _, _, _ = catalog.base_entities(include_legacy=False)
        docs = records.load(base)
        reviewed = json.loads(DATA.read_text(encoding="utf-8"))
        self.assertEqual(len(reviewed), len({r["text"] for r in reviewed}))
        before = len(docs)
        overlay(docs, base)
        self.assertEqual(before, len(docs))
        for row in reviewed:
            rec = docs[(row["category"], row["slug"])]
            self.assertEqual(
                [s["blocks"][0]["text"] for s in rec["sections"] if s["title"] == row["title"]],
                [row["text"]],
            )
            self.assertIn(row["source"]["url"], [ref["url"] for ref in rec["sources"]])

    def test_mural_camera_tip_stays_visible_and_prize_is_gated(self):
        base, _, _, _ = catalog.base_entities(include_legacy=False)
        docs = records.load(base)
        hunt = docs[("collectibles", "mural")]
        garage = docs[("properties", "southside-storage-garage-017")]
        visible = next(s for s in hunt["sections"] if s["title"] == "Activate the hunt before taking photos")
        prize = next(s for s in garage["sections"] if s["title"] == "Claim the car without paying its scan estimate")
        stops = visible["blocks"][1]["items"]
        self.assertEqual([x["map_pin"] for x in stops], [f"mural-{i:03d}" for i in range(1, 6)])
        self.assertEqual(len({x["text"] for x in stops}), 5)
        self.assertIn("northwest of Effluvia", stops[0]["text"])
        self.assertEqual(stops[0]["claim_source"]["url"], "https://www.powerpyx.com/gta-6-all-1010-mural-locations/")
        self.assertIn(stops[0]["claim_source"]["url"], [ref["url"] for ref in hunt["sources"]])
        self.assertIn("stop in position", stops[1]["text"])
        self.assertFalse(visible["blocks"][1]["track"])
        self.assertFalse(visible.get("spoiler", False))
        self.assertTrue(prize["spoiler"])
        self.assertEqual(visible["blocks"][0]["claim_source"]["status"], "reported")
        self.assertEqual(prize["blocks"][0]["claim_source"]["locus"], "Final message and Southside Storage reward")
