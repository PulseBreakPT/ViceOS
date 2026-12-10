from copy import deepcopy
import json
import unittest

import catalog
from ev_field_notes import DATA, apply_ev_notes


class EVFieldNotesTests(unittest.TestCase):
    def setUp(self):
        _, self.base, _, _ = catalog.base_entities(include_legacy=False)
        self.rows = json.loads(DATA.read_text(encoding="utf-8"))

    def test_exact_pins_only_and_idempotent(self):
        result = deepcopy(self.base)
        changed = apply_ev_notes(result)
        self.assertEqual(changed, {r["id"] for r in self.rows})
        self.assertFalse(apply_ev_notes(result))
        self.assertEqual(sum(p["id"].startswith("ev-charger-") for p in result), 124)
        self.assertFalse({"ev-charger-086", "ev-charger-088"} & changed)
        for before, after in zip(self.base, result, strict=True):
            if before["id"] in changed:
                self.assertEqual(before, {k: after[k] if k != "description" else "" for k in before})
                self.assertTrue(after["reference_source"]["url"].endswith(".webp"))
            else:
                self.assertEqual(before, after)

    def test_future_editorial_and_invalid_frame_reject_atomically(self):
        for existing in (True, False):
            result = deepcopy(self.base)
            rows = deepcopy(self.rows)
            if existing:
                next(p for p in result if p["id"] == rows[-1]["id"])["description"] = "Already edited."
            else:
                rows[-1]["frame"] = rows[0]["frame"]
            previous = deepcopy(result)
            with self.assertRaises(ValueError):
                apply_ev_notes(result, rows)
            self.assertEqual(result, previous)
