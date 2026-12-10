from copy import deepcopy
import unittest

import catalog
from trophy_field_guides import CONTEXT, RANGE_GUIDE, add_trophy_and_range_guides, apply_range_panels, review


class TrophyFieldGuidesTests(unittest.TestCase):
    def test_map_notes_are_strict_and_idempotent(self):
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        old = deepcopy(pins)
        rows = review()["ranges"]
        with self.assertRaises(ValueError):
            apply_range_panels(pins, rows[:-1])
        self.assertEqual(pins, old)
        ids = apply_range_panels(pins)
        self.assertEqual(len(ids), 15)
        self.assertEqual(len(ids - CONTEXT), 12)
        for before, after in zip(old, pins):
            if before["id"] not in ids:
                self.assertEqual(before, after)
                continue
            self.assertFalse(before["description"])
            self.assertTrue(after["description"])
            self.assertEqual(before, {k: before.get(k, v) if k == "description" else v
                                     for k, v in after.items() if k != "reference_source"})
        self.assertFalse(apply_range_panels(pins))

    def test_append_only_guides_and_spoiler_flags(self):
        dossier = {"sections": [{"title": "Original", "blocks": []}]}
        synthetic = {RANGE_GUIDE: deepcopy(dossier), "trophies/hidden-20": {"sections": ["existing"]}}
        added = add_trophy_and_range_guides(synthetic)
        self.assertEqual(len(added), 19)
        self.assertNotIn("trophies/hidden-20", added)
        self.assertFalse(add_trophy_and_range_guides(synthetic))
        self.assertEqual(synthetic[RANGE_GUIDE]["sections"][0], dossier["sections"][0])
        self.assertEqual(len(synthetic[RANGE_GUIDE]["sections"][-1]["blocks"]), 5)
        for key in added:
            self.assertTrue(synthetic[key]["sections"][-1]["blocks"][0]["claim_source"]["locus"])
        self.assertEqual(sum(synthetic[key]["sections"][0]["spoiler"] for key in added
                             if key.startswith("trophies/")), 5)
        for key in added:
            self.assertNotIn("entity", synthetic[key])
        existing = {RANGE_GUIDE: deepcopy(dossier), "trophies/gunslinger": {"summary": "prior"}}
        snapshot = deepcopy(existing)
        with self.assertRaises(ValueError):
            add_trophy_and_range_guides(existing)
        self.assertEqual(existing, snapshot)
