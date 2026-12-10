"""Regression tests for the GTA6 HQ reference-only review."""

import unittest

from catalog import build
from character_source_reconciliation import audit, review


class CharacterSourceReconciliationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        entities, _, _, _ = build()
        cls.slugs = {e["slug"] for e in entities if e["category"] == "characters"}

    def test_review_is_pinned_and_balanced(self):
        doc, digest = review()
        self.assertEqual(len(digest), 64)
        self.assertEqual(doc["dossiers"]["upstream_rows"], 82)
        self.assertEqual(doc["dossiers"]["matched_existing"], 74)
        self.assertEqual(doc["character_images"]["upstream_paths"], 79)

    def test_alias_targets_exist_without_duplicate_targets(self):
        doc, _ = review()
        targets = list(doc["character_images"]["canonical_alias_matches"].values())
        self.assertEqual(len(targets), 18)
        self.assertEqual(len(targets), len(set(targets)))
        self.assertFalse(set(targets) - self.slugs)

    def test_unlicensed_source_imports_nothing(self):
        result = audit(self.slugs)
        self.assertEqual(result["dossier_rows_reviewed"], 82)
        self.assertEqual(result["dossier_unresolved"], 8)
        self.assertEqual(result["image_paths_reviewed"], 79)
        self.assertEqual(result["image_identity_matches"], 73)
        self.assertEqual(result["image_unresolved"], 6)
        self.assertEqual(result["missing_alias_targets"], [])
        self.assertEqual(result["claims_imported"], 0)
        self.assertEqual(result["images_imported"], 0)
        self.assertEqual(result["new_dossiers"], 0)


if __name__ == "__main__":
    unittest.main()
