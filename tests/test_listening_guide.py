"""Contract checks for the native guide sourced from publisher credits."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
CREDITS = "https://www.rockstargames.com/VI/credits"
MUSIC = "https://www.rockstargames.com/VI/music"


class TestListeningGuide(unittest.TestCase):
    def setUp(self):
        page = json.loads((ROOT / "backend/content/pages/music.json").read_text(encoding="utf-8"))
        self.guide = page["listening_guide"]
        self.sections = self.guide["sections"]

    def test_programmes_have_specific_publisher_provenance(self):
        titles = [s["title"] for s in self.sections]
        self.assertEqual(len(titles), 7)
        self.assertEqual(len(set(titles)), 7)
        for s in self.sections[:5]:
            p = s["blocks"][0]
            self.assertEqual(p["t"], "p")
            self.assertEqual(p["claim_source"]["url"], CREDITS)
            self.assertEqual(p["claim_source"]["locus"], f'Podcasts: {s["title"]}')
            self.assertEqual(p["claim_source"]["status"], "official")

    def test_talk_radio_and_publisher_music_are_separate(self):
        self.assertEqual(self.sections[5]["title"], "Liquid City on Honey FM")
        self.assertEqual(self.sections[5]["blocks"][0]["claim_source"]["url"], CREDITS)
        self.assertEqual(self.sections[6]["blocks"][0]["claim_source"]["url"], MUSIC)
        self.assertNotIn("gallery", self.guide)
