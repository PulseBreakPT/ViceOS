import json
import unittest

import catalog
import records
from observed_field_notes import DATA, overlay


class ObservedFieldNotesTest(unittest.TestCase):
    def test_exact_records_gain_one_original_observation(self):
        base, _, _, _ = catalog.base_entities(include_legacy=False)
        docs = records.load(base)
        reviewed = json.loads(DATA.read_text(encoding="utf-8"))
        self.assertEqual(len(reviewed), len({r["text"] for r in reviewed}))
        before = len(docs)
        overlay(docs, base)
        self.assertEqual(before, len(docs))
        for row in reviewed:
            rec = docs[(row["category"], row["slug"])]
            self.assertEqual(
                [s["blocks"][0]["text"] for s in rec["sections"] if s["title"] == row["title"]],
                [row["text"]],
            )
            self.assertIn(row["source"]["url"], [ref["url"] for ref in rec["sources"]])
