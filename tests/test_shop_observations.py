"""Existing shop capability, evidence and map preservation tests."""

from copy import deepcopy
import unittest
from unittest.mock import patch

import catalog
import records
from shop_observations import (
    TITLE, add_shop_editorial, add_shop_map_notes, load_observations,
)


class ShopObservationTests(unittest.TestCase):
    def test_map_updates_exact_blank_subset_only(self):
        rows = load_observations()
        with patch("shop_observations.add_shop_map_notes"):
            _, before, _, _ = catalog.base_entities(include_legacy=False)
        _, after, _, _ = catalog.base_entities(include_legacy=False)
        old, new = ({p["id"]: p for p in points} for points in (before, after))
        self.assertEqual(list(old), list(new))
        changed = {r["id"] for r in rows if not old[r["id"]].get("description")
                   and not old[r["id"]].get("reference_source")}
        self.assertTrue(changed)
        self.assertEqual({k for k in old if old[k] != new[k]}, changed)
        for row in rows:
            key = row["id"]
            if key not in changed:
                self.assertEqual(old[key], new[key])
            else:
                self.assertEqual(new[key]["description"], row["description"])
                self.assertTrue(new[key]["reference_source"]["url"].endswith("/" + row["evidence"]))
                self.assertEqual({k: v for k, v in new[key].items() if k not in ("description", "reference_source")},
                                 {k: v for k, v in old[key].items() if k != "description"})
        previous = deepcopy(after)
        add_shop_map_notes(after)
        self.assertEqual(after, previous)

    def test_exact_dossier_delta_and_idempotence(self):
        base, _, _, _ = catalog.base_entities(include_legacy=False)
        dossiers = records.load(base)
        before = deepcopy(dossiers)
        rows = load_observations()
        faulty = deepcopy(rows)
        faulty[-1]["name"] = "Misassigned shop"
        with self.assertRaises(ValueError):
            add_shop_editorial(dossiers, faulty)
        self.assertEqual(dossiers, before)
        add_shop_editorial(dossiers)
        self.assertEqual(dossiers.keys(), before.keys())
        self.assertEqual({k for k in dossiers if dossiers[k] != before[k]},
                         {("shops", row["slug"]) for row in rows})
        for row in rows:
            key = ("shops", row["slug"])
            entry = dossiers[key]
            self.assertEqual(entry["sections"][0], {
                "title": TITLE, "blocks": [{"t": "p", "text": row["description"]}],
            })
            self.assertEqual(entry["sections"][1:], before[key]["sections"])
            self.assertTrue(entry["sources"][-1]["url"].endswith("/" + row["evidence"]))
            self.assertEqual(entry["sources"][:-1], before[key]["sources"])
        previous = deepcopy(dossiers)
        add_shop_editorial(dossiers)
        self.assertEqual(dossiers, previous)
