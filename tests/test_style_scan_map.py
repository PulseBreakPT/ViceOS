from collections import Counter
from copy import deepcopy
import unittest

import catalog
from style_scan_map import apply_style_scan_panels, extend_style_reference, reviewed, TOTALS, RECORD


class StyleScanMapTests(unittest.TestCase):
    def test_exact_native_ids_and_coordinates(self):
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        previous = deepcopy(pins)
        rows = reviewed()
        with self.assertRaises(ValueError):
            apply_style_scan_panels(pins, rows[:-1])
        self.assertEqual(pins, previous)
        changed = apply_style_scan_panels(pins)
        self.assertEqual(len(changed), 45)
        for old, new in zip(previous, pins):
            if old["id"] not in changed:
                self.assertEqual(old, new)
            else:
                self.assertTrue(new["description"].startswith(old["description"].rstrip()))
                fields = {"name","type","description","reference_source"}
                self.assertEqual({k:v for k,v in old.items() if k not in fields},
                                 {k:v for k,v in new.items() if k not in fields})
        self.assertFalse(apply_style_scan_panels(pins))
        self.assertEqual(Counter(row["group"] for row in rows), TOTALS)
        self.assertTrue({"magazine-033","magazine-052","magazine-062","magazine-141","magazine-143"}.isdisjoint(changed))

    def test_reference_is_append_only_and_does_not_create_checks(self):
        before = {"sections": [{"title": "Original", "blocks": []}]}
        docs = {RECORD: deepcopy(before)}
        self.assertEqual(extend_style_reference(docs), {RECORD})
        self.assertFalse(extend_style_reference(docs))
        self.assertEqual(docs[RECORD]["sections"][0], before["sections"][0])
        blocks = docs[RECORD]["sections"][-1]["blocks"]
        self.assertEqual(sum(len(b["items"]) for b in blocks if b["t"]=="list"), 45)
        self.assertTrue(all(b["track"] is False for b in blocks if b["t"]=="list"))
