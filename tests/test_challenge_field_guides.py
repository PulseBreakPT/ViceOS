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
        self.assertEqual(len(new), 43)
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
