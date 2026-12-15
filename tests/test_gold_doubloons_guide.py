import copy
import json
import unittest
from pathlib import Path

from backend.kenton_dive_notes import add_dive_dossiers
from backend.sitemap import ROUTES

ROOT = Path(__file__).resolve().parents[1]
GUIDE = "/guides/gold-doubloons"


class GoldDoubloonGuideTests(unittest.TestCase):
    def test_registered_original_guide_links_to_exact_existing_records(self):
        page = json.loads((ROOT / "backend/content/records/guides/gold-doubloons.json").read_text())
        self.assertEqual((page["key"], page["slug"]), ("guides", "gold-doubloons"))
        self.assertNotIn(GUIDE, {item["path"] for item in ROUTES})
        self.assertEqual(len(page["sections"]), 4)
        line = " ".join(block["text"] for block in page["sections"][-1]["blocks"] if block["t"] == "p")
        self.assertIn("33 underwater discoveries", line)
        self.assertIn("five of the seven Kenton sets", line)
        self.assertIn("does not list the 99 loose coins as a separate requirement", line)
        links = [item["ref"] for item in page["sections"][-1]["blocks"][-1]["items"]]
        self.assertIn(["collectibles", "underwater"], links)
        self.assertIn(["characters", "kenton-rees"], links)
        self.assertTrue(all(source["url"].startswith("https://") for source in page["sources"]))

    def test_existing_records_receive_idempotent_claim_specific_updates(self):
        keys = ["collectibles/x-shipwreck", "guides/completion-reference-kenton-sets",
                "characters/kenton-rees", "collectibles/underwater",
                "animals/red-northern-snapper-fish"]
        data = {key: {"sections": [], "sources": []} for key in keys}
        add_dive_dossiers(data)
        snapshot = copy.deepcopy(data)
        add_dive_dossiers(data)
        self.assertEqual(data, snapshot)
        expected = {
            "characters/kenton-rees": {"The count at his dive shop", "Return to borrow dive equipment", "Find the boat after Chapter 1"},
            "guides/completion-reference-kenton-sets": {"Check the dive and the hand-in separately", "Gear up before choosing a wreck"},
            "collectibles/underwater": {"A coin sale is not a discovery"},
        }
        for key, titles in expected.items():
            rec = data[key]
            self.assertCountEqual([section["title"] for section in rec["sections"]], titles)
            urls = [source["url"] for source in rec["sources"]]
            self.assertEqual(len(urls), len(set(urls)))
            for section in rec["sections"]:
                for block in section["blocks"]:
                    if block["t"] == "p":
                        self.assertIn(block["claim_source"]["url"], urls)
        kenton, = [s for s in data["characters/kenton-rees"]["sections"] if s["title"] == "The count at his dive shop"]
        underwater, = data["collectibles/underwater"]["sections"]
        for section in (kenton, underwater):
            paragraph = section["blocks"][0]
            self.assertIn("Kenton", paragraph["text"])
            self.assertEqual(paragraph["claim_source"]["url"], "https://www.gtabase.com/gta-6/map/?feature=doubloon")
        self.assertEqual(underwater["blocks"][1]["items"][0]["ref"], ["guides", "gold-doubloons"])

        kenton_boat, = [s for s in data["characters/kenton-rees"]["sections"]
                        if s["title"] == "Find the boat after Chapter 1"]
        # The editorial character template displays paragraphs, not record lists.
        self.assertEqual([block["t"] for block in kenton_boat["blocks"]], ["p"])
        gear, = [s for s in data["guides/completion-reference-kenton-sets"]["sections"]
                 if s["title"] == "Gear up before choosing a wreck"]
        links, = [b for b in gear["blocks"] if b["t"] == "list"]
        self.assertFalse(links["track"])
        self.assertEqual([item["map_pin"] for item in links["items"]], ["fence-014", "fence-007"])


if __name__ == "__main__":
    unittest.main()
