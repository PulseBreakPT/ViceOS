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
        self.radio = page["radio_credits"]["sections"]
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

    def test_radio_credit_entries_are_distinct_and_sourced(self):
        titles = [s["title"] for s in self.radio]
        self.assertEqual(len(titles), 15)
        self.assertEqual(len(set(titles)), 15)
        self.assertNotIn("Liquid City", titles)
        self.assertNotIn("Flash FM", titles)
        for section in self.radio:
            block = section["blocks"][0]
            self.assertEqual(block["t"], "p")
            self.assertEqual(block["claim_source"], {
                "name": "Rockstar Games", "checked": "2026-12-09", "url": CREDITS, "locus": f'Radio: {section["title"].upper()}', "status": "official",
            })

    def test_only_the_two_poster_rewards_have_gameplay_links(self):
        followups = {s["title"]: s["blocks"][1:] for s in self.radio if len(s["blocks"]) > 1}
        self.assertEqual(set(followups), {"The Sniper of La Perle", "The Vault Radio"})
        for blocks in followups.values():
            self.assertEqual(len(blocks), 1)
            self.assertEqual(blocks[0]["claim_source"]["status"], "reported")
            self.assertEqual(blocks[0]["claim_source"]["url"], "https://www.powerpyx.com/gta-6-all-unique-playlist-collectible-locations/")
        self.assertIn("On Demand", followups["The Sniper of La Perle"][0]["text"])
        self.assertIn("under Radio", followups["The Vault Radio"][0]["text"])
