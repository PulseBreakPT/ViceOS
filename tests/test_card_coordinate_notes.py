from copy import deepcopy
import unittest

import catalog
from card_coordinate_notes import GUIDE, LEGACY, apply_verified_cards, append_card_variant_guide, reviewed


class VerifiedCardCoordinateNotesTests(unittest.TestCase):
    def test_existing_card_positions_and_allowed_legacy_ids(self):
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        old = deepcopy(pins)
        rows = reviewed()
        with self.assertRaises(ValueError):
            apply_verified_cards(pins, rows[:-1])
        self.assertEqual(pins, old)
        ids = apply_verified_cards(pins)
        self.assertEqual(len(ids), 31)
        self.assertEqual({k for k in ids if k.startswith("hidden-package-")}, LEGACY)
        self.assertTrue({"collectible-card-026", "collectible-card-080", "hidden-package-008"}.isdisjoint(ids))
        self.assertFalse(apply_verified_cards(pins))
        fields = {"name", "description", "reference_source"}
        for prev, new in zip(old, pins):
            if prev["id"] in ids:
                self.assertEqual({k:v for k,v in prev.items() if k not in fields},
                                 {k:v for k,v in new.items() if k not in fields})
            else:
                self.assertEqual(prev, new)

    def test_variant_reference_keeps_current_data_and_progress(self):
        d = {GUIDE: {"sections": [{"title":"Original", "blocks": []}]}}
        original = deepcopy(d[GUIDE]["sections"][0])
        self.assertEqual(append_card_variant_guide(d), {GUIDE})
        self.assertFalse(append_card_variant_guide(d))
        self.assertEqual(d[GUIDE]["sections"][0], original)
        self.assertFalse(d[GUIDE]["sections"][-1]["blocks"][-1]["track"])
