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
        add_dive_dossiers(data)
        for key in ["characters/kenton-rees", "collectibles/underwater"]:
            rec = data[key]
            self.assertEqual(len(rec["sections"]), 1)
            self.assertEqual(len(rec["sources"]), 1)
            block = rec["sections"][0]["blocks"][0]
            self.assertIn("Kenton", block["text"])
            self.assertEqual(block["claim_source"]["url"], rec["sources"][0]["url"])
        self.assertEqual(data["collectibles/underwater"]["sections"][0]["blocks"][1]["items"][0]["ref"],
                         ["guides", "gold-doubloons"])


if __name__ == "__main__":
    unittest.main()
