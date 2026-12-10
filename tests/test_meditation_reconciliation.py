import unittest

import catalog
import records


class MeditationReconciliation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base, _, _, _ = catalog.base_entities(include_legacy=False)
        cls.dossiers = records.load(base)

    def test_trophy_preserves_attribution_without_old_missable_flag(self):
        record = self.dossiers["trophies", "positive-mental-attitude"]
        atlas = next(s for s in record["sections"] if s["title"] == "GTA Atlas (CC BY-SA 4.0) · Trophies")
        items = dict(atlas["blocks"][1]["items"])
        self.assertIn("Tier", items)
        self.assertNotIn("Missable", items)
        self.assertTrue(any(r["provider"] == "atlas" for r in record["open_dataset_references"]))
        self.assertIn("Learn to Meditate Together", record["sections"][0]["blocks"][0]["text"])

    def test_completion_and_activity_have_distinct_instructions(self):
        guide = self.dossiers["guides", "completion-reference-meditations"]
        activity = self.dossiers["activities", "meditation"]
        sections = {s["title"]: s["blocks"] for s in guide["sections"]}
        self.assertIn(["Required for 100%", "15"], sections["Game progress reference"][0]["items"])
        self.assertFalse(sections["Reach 15 without the summit"][1]["track"])
        self.assertTrue(any(s["title"] == "If the outdoor spots are missing" for s in activity["sections"]))
