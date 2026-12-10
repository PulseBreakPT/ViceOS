from copy import deepcopy
import json
import unittest

from hidden_trophy_guides import DATA, SLUGS, stage_hidden_guides


class HiddenTrophyGuideTests(unittest.TestCase):
    def test_scoped_spoiler_records_and_idempotence(self):
        existing = {"trophies/positive-mental-attitude": {"name": "untouched"}}
        keys = stage_hidden_guides(existing)
        self.assertEqual(keys, {"trophies/" + slug for slug in SLUGS})
        self.assertEqual(len(keys), 28)
        self.assertNotIn("trophies/hidden-20", keys)
        for key in keys:
            record = existing[key]
            self.assertNotIn("entity", record)
            self.assertNotIn("summary", record)
            self.assertNotIn("name", record)
            self.assertTrue(all(section["spoiler"] is True for section in record["sections"]))
            self.assertTrue(all(b["claim_source"]["url"] for s in record["sections"] for b in s["blocks"]))
        self.assertEqual(existing["trophies/positive-mental-attitude"], {"name": "untouched"})
        snapshot = deepcopy(existing)
        self.assertEqual(stage_hidden_guides(existing), set())
        self.assertEqual(existing, snapshot)

    def test_no_partial_cohorts_duplicate_routes_or_conflicting_overlays(self):
        rows = json.loads(DATA.read_text(encoding="utf-8"))
        for candidate in (rows[:-1], rows + rows[:1], rows + [{**rows[0], "slug": "hidden-20"}]):
            staged = {}
            with self.assertRaises(ValueError):
                stage_hidden_guides(staged, candidate)
            self.assertEqual(staged, {})
        staged = {"trophies/hidden-28": {"sections": ["previous"]}}
        with self.assertRaises(ValueError):
            stage_hidden_guides(staged)
        self.assertEqual(staged, {"trophies/hidden-28": {"sections": ["previous"]}})
