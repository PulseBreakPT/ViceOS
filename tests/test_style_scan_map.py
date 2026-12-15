from collections import Counter
from copy import deepcopy
import unittest

import catalog
from style_scan_map import apply_style_scan_panels, extend_style_reference, reviewed, TOTALS, RECORD
from style_scan_map import extend_luxury_watch_reference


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

    def test_watch_notes_distinguish_map_and_wardrobe_and_preserve_records(self):
        watches = "collectibles/x-luxury-watch"
        doc = {"sections": [{"title": "Original", "blocks": []}], "sources": []}
        dossiers = {key: deepcopy(doc) for key in (RECORD, watches, "guides/unrelated")}
        self.assertEqual(extend_luxury_watch_reference(dossiers), {RECORD, watches})
        saved = deepcopy(dossiers)
        self.assertFalse(extend_luxury_watch_reference(dossiers))
        self.assertEqual(dossiers, saved)
        self.assertEqual(dossiers["guides/unrelated"], doc)
        for key in (RECORD, watches):
            self.assertEqual(dossiers[key]["sections"][0], doc["sections"][0])
            self.assertFalse(dossiers[key]["sections"][-1]["spoiler"])
            self.assertEqual(len(dossiers[key]["sources"]), 1)
        map_tip, sale_tip = dossiers[watches]["sections"][-1]["blocks"]
        self.assertIn("reported pickup locations", map_tip["text"])
        self.assertIn("34 watches", map_tip["text"])
        self.assertIn("does not list the watches", sale_tip["text"])
        ref = dossiers[RECORD]["sections"][-1]["blocks"][-1]
        self.assertFalse(ref["track"])
        self.assertEqual(ref["items"][0]["ref"], watches.split("/"))
