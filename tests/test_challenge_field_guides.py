import copy
import json
from pathlib import Path
import unittest

from challenge_field_guides import DATA, REFS, stage_challenge_guides


class ChallengeFieldGuides(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(DATA.read_text(encoding="utf-8"))
        self.local = {(category, slug): {} for category, slug, _ in REFS.values()}
        self.local["challenges", "basketball-pro"] = {"original": True}

    def test_existing_identities_and_source_scope(self):
        # The source snapshot is checked only in this test, never copied into Pages.
        upstream = json.loads((DATA.parent / "gtatown_challenges.json").read_text())
        identities = {("challenges", row["slug"]) for row in upstream["entries"]}
        originals = copy.deepcopy(self.local)
        new = stage_challenge_guides(self.local)
        self.assertEqual(len(new), 50)
        self.assertLessEqual(new, identities)
        self.assertEqual({key: self.local[key] for key in originals}, originals)
        for key in new:
            record = self.local[key]
            self.assertNotIn("entity", record)
            self.assertNotIn("summary", record)
            self.assertNotIn("requirements", record)
            self.assertTrue(record["source"]["url"].startswith("https://www.powerpyx.com/"))
            self.assertTrue(all(b.get("track") is False for s in record["sections"]
                                for b in s["blocks"] if b["t"] == "list"))
        self.assertFalse(self.local["challenges", "balanced-workout"]["sections"][0]["spoiler"])

    def test_duplicate_rows_never_partially_stage(self):
        original = copy.deepcopy(self.local)
        with self.assertRaises(ValueError):
            stage_challenge_guides(self.local, self.rows + self.rows[-1:])
        self.assertEqual(self.local, original)

    def test_rooftop_sections_keep_original_guidance_and_distinct_goals(self):
        from challenge_field_guides import ROOFTOP_GUIDES

        stage_challenge_guides(self.local)
        sky = self.local["challenges", "skyscrapers"]
        fly = self.local["challenges", "helipad-flyovers"]
        self.assertEqual(sky["sections"][0]["title"], "Reach the top, not just the roof")
        self.assertEqual(fly["sections"][0]["title"], "Read the challenge counter, not the map total")
        self.assertEqual(len(sky["sections"][1]["blocks"][0]["items"]), 5)
        for slug, record in (("skyscrapers", sky), ("helipad-flyovers", fly)):
            self.assertEqual(record["sources"][1:], ROOFTOP_GUIDES[slug]["sources"])
            self.assertTrue(all(not s["spoiler"] for s in record["sections"]))


    def test_sport_updates_preserve_earlier_guidance(self):
        from challenge_field_guides import SPORT_GUIDES

        stage_challenge_guides(self.local)
        self.assertEqual(set(SPORT_GUIDES), {"golf-rookie", "pool-streak", "8-ball-break", "basketball-streak", "triple-bank"})
        for slug, extension in SPORT_GUIDES.items():
            record = self.local["challenges", slug]
            self.assertEqual(len(record["sections"]), 2)
            self.assertEqual(record["sections"][1:], extension["sections"])
            if extension["sources"]:
                self.assertEqual(record["sources"][-len(extension["sources"]):], extension["sources"])
            self.assertEqual(len(record["sources"]), len({s["url"] for s in record["sources"]}))
            self.assertFalse(record["sections"][1]["spoiler"])
            self.assertIn(record["sections"][1]["blocks"][0]["claim_source"], record["sources"])
        self.assertIn("below 30 minutes", self.local["challenges", "golf-rookie"]["sections"][1]["blocks"][0]["text"])
        self.assertIn("if Delights is open", self.local["challenges", "pool-streak"]["sections"][1]["blocks"][0]["text"])
        self.assertIn("second ball", self.local["challenges", "8-ball-break"]["sections"][1]["blocks"][0]["text"])
        self.assertIn("pink band", self.local["challenges", "basketball-streak"]["sections"][1]["blocks"][0]["text"])
        self.assertIn("before the match ends", self.local["challenges", "triple-bank"]["sections"][1]["blocks"][0]["text"])
