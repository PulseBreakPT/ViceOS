import copy
import json
import unittest

import catalog
from kenton_dive_notes import MANIFEST, apply_dive_field_notes


class KentonDiveNotes(unittest.TestCase):
    def test_exact_native_ids_only(self):
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        before = {p["id"]:copy.deepcopy(p) for p in pins}
        ids = apply_dive_field_notes(pins)
        rows = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(len(ids), 27)
        self.assertEqual(ids, {r["id"] for r in rows})
        for p in pins:
            old = before[p["id"]]
            self.assertEqual({k:v for k,v in p.items() if k not in {"description","reference_source"}},
                             {k:v for k,v in old.items() if k not in {"description","reference_source"}})
            if p["id"] not in ids:
                self.assertEqual(p, old)
        self.assertEqual(apply_dive_field_notes(pins), set())

    def test_conflict_does_not_replace_newer_text(self):
        row = json.loads(MANIFEST.read_text(encoding="utf-8"))[0]
        pin = {"id":row["id"], "name":row["name"], "kind":row["type"], "description":"Newer reviewed text"}
        self.assertEqual(apply_dive_field_notes([pin], [row]), set())
        self.assertEqual(pin["description"], "Newer reviewed text")
        with self.assertRaises(ValueError):
            apply_dive_field_notes([pin], [{**row,"name":"Unrelated wreck"}])
