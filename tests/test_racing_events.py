"""Existing identities and separate race/progress categories."""

from collections import Counter
from copy import deepcopy
import unittest

import catalog
from racing_events import apply_racing_notes, evidence, events


class RacingEventsTests(unittest.TestCase):
    def test_exact_blank_subset_only(self):
        _, old, _, _ = catalog.base_entities(include_legacy=False)
        new = deepcopy(old)
        apply_racing_notes(new)
        rows = {r["id"]:r for r in events()}
        self.assertEqual(Counter(r["kind"] for r in rows.values()),
                         {"unique":40,"medal":13,"context":2})
        self.assertEqual([p["id"] for p in old], [p["id"] for p in new])
        changed={b["id"] for a,b in zip(old,new) if a!=b}
        self.assertEqual(changed,set(rows)-{"race-001","race-055"})
        for a,b in zip(old,new):
            if a["id"] in changed:
                self.assertEqual({k:v for k,v in b.items() if k != "reference_source"} | {"description":a["description"]}, a)
                self.assertEqual(b["reference_source"],evidence(rows[a["id"]]))
        self.assertEqual(rows["race-055"]["kind"],"unique")
        self.assertEqual(rows["race-031"]["kind"],"context")
        self.assertEqual(rows["race-056"]["kind"],"context")
        snapshot=deepcopy(new)
        apply_racing_notes(new)
        self.assertEqual(new,snapshot)

    def test_invalid_identity_is_rejected_before_publication(self):
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        snapshot=deepcopy(pins)
        broken=deepcopy(events())
        broken[-1]["name"]="Unrelated location"
        with self.assertRaises(ValueError):
            apply_racing_notes(pins,broken)
        self.assertEqual(pins,snapshot)
