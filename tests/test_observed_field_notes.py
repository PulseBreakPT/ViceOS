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

    def test_island_dreams_field_notes_stay_on_exact_dossiers(self):
        source = "https://www.gamesradar.com/games/grand-theft-auto/gta-6-chapter-1-walkthrough/11/"
        expected = {
            ("vehicles", "hulls-sea-enchantress"): ("Find the dive kit at the stern", "back deck"),
            ("locations", "key-lento"): ("Find the Island Dreams shop from the pier", "shop door"),
        }
        base, _, _, _ = catalog.base_entities(include_legacy=False)
        docs = records.load(base)
        reviewed = json.loads(DATA.read_text(encoding="utf-8"))
        self.assertEqual({(r["category"], r["slug"]) for r in reviewed if r["source"]["url"] == source}, set(expected))
        for key, (title, clue) in expected.items():
            section, = [s for s in docs[key]["sections"] if s["title"] == title]
            block = section["blocks"][0]
            self.assertIn(clue, block["text"])
            self.assertEqual(block["claim_source"]["url"], source)
            self.assertIn("early mission spoilers", block["claim_source"]["name"])
            self.assertNotIn("map_pin", block)

    def test_external_boat_dossier_requires_matching_name_and_reference(self):
        key = ("vehicles", "hulls-sea-enchantress")
        row = next(r for r in json.loads(DATA.read_text(encoding="utf-8")) if (r["category"], r["slug"]) == key)
        for name, url in (("Other hull", "https://leonidabay.com/en/vehicles/sea-enchantress"),
                          ("Hulls Sea Enchantress", "https://leonidabay.com/en/vehicles/another-boat")):
            with self.subTest(name=name, url=url):
                doc = {"name": name, "source": {"url": url}, "sections": []}
                overlay({key: doc}, [], [row])
                self.assertEqual(doc["sections"], [])


    def test_kenton_display_overlay_adds_borrowing_without_handing_in_a_set(self):
        from kenton_dive_notes import add_dive_dossiers
        keys = ["collectibles/x-shipwreck", "guides/completion-reference-kenton-sets",
                "characters/kenton-rees", "collectibles/underwater", "animals/red-northern-snapper-fish"]
        docs = {key: {"sections": [], "sources": []} for key in keys}
        add_dive_dossiers(docs)
        add_dive_dossiers(docs)
        kenton = docs["characters/kenton-rees"]
        note, = [s for s in kenton["sections"] if s["title"] == "Return to borrow dive equipment"]
        self.assertIn("borrowing does not complete a set", note["blocks"][0]["text"].lower())
        self.assertEqual(len([s for s in kenton["sources"] if "gamesradar.com" in s["url"]]), 1)
