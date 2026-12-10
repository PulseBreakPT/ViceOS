"""One reviewed gameplay chapter per Top Fun course and no changed pin IDs."""

from copy import deepcopy
import unittest

import catalog
from top_fun_trials import apply_top_fun_pins, evidence, trials


class TopFunTests(unittest.TestCase):
    def test_exact_blank_subset_only(self):
        _, old, _, _ = catalog.base_entities(include_legacy=False)
        new = deepcopy(old)
        apply_top_fun_pins(new)
        expected = {t["id"]: (i, t) for v in trials() for i, t in enumerate(v["courses"])}
        self.assertEqual(len(expected), 42)
        self.assertEqual([p["id"] for p in old], [p["id"] for p in new])
        changed = {b["id"] for a, b in zip(old, new) if a != b}
        self.assertEqual(changed, set(expected) - {"drone-race-020"})
        for a,b in zip(old,new):
            if a["id"] not in changed:
                continue
            order, t = expected[a["id"]]
            self.assertEqual({k:v for k,v in b.items() if k != "reference_source"} | {"description": a["description"]}, a)
            self.assertIn(t["par"], b["description"])
            self.assertEqual("finish at any time" in b["description"], order == 2)
            self.assertEqual(b["reference_source"], evidence(t))
        saved = deepcopy(new)
        apply_top_fun_pins(new)
        self.assertEqual(new, saved)

    def test_mismatch_refuses_entire_batch(self):
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        old = deepcopy(pins)
        faulty = deepcopy(trials())
        faulty[-1]["courses"][-1]["map_name"] = "Unrelated course"
        with self.assertRaises(ValueError):
            apply_top_fun_pins(pins, faulty)
        self.assertEqual(pins, old)
