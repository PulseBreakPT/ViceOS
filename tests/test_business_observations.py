"""Validate venue notes against the existing canonical markers and dossiers."""

from copy import deepcopy
import unittest
from unittest.mock import patch

import catalog
import records
from business_observations import (
    TITLE, add_business_editorial, add_business_map_notes, load_observations,
)


class BusinessObservationTests(unittest.TestCase):
    def test_only_reviewed_blank_markers_are_updated(self):
        rows = load_observations()
        with patch("business_observations.add_business_map_notes"):
            _, before, _, _ = catalog.base_entities(include_legacy=False)
        _, after, _, _ = catalog.base_entities(include_legacy=False)
        old, new = ({p["id"]: p for p in points} for points in (before, after))
        self.assertEqual(list(old), list(new))
        self.assertEqual({k for k in old if old[k] != new[k]}, {r["id"] for r in rows})
        for row in rows:
            key = row["id"]
            self.assertFalse(old[key].get("description"))
            self.assertEqual(new[key]["description"], row["description"])
            self.assertTrue(new[key]["reference_source"]["url"].endswith("/" + row["evidence"]))
            self.assertEqual({k: v for k, v in new[key].items() if k not in ("description", "reference_source")},
                             {k: v for k, v in old[key].items() if k != "description"})
        previous = deepcopy(after)
        add_business_map_notes(after)
        self.assertEqual(after, previous)

    def test_existing_records_preserved_and_update_is_atomic(self):
        base, _, _, _ = catalog.base_entities(include_legacy=False)
        dossiers = records.load(base)
        before = deepcopy(dossiers)
        rows = load_observations()
        faulty = deepcopy(rows)
        faulty[-1]["name"] = "Misassigned venue"
        with self.assertRaises(ValueError):
            add_business_editorial(dossiers, faulty)
        self.assertEqual(dossiers, before)
        add_business_editorial(dossiers)
        self.assertEqual(dossiers.keys(), before.keys())
        self.assertEqual({k for k in dossiers if dossiers[k] != before[k]},
                         {("businesses", row["slug"]) for row in rows})
        for row in rows:
            key = ("businesses", row["slug"])
            entry = dossiers[key]
            self.assertEqual(entry["sections"][0], {
                "title": TITLE, "blocks": [{"t": "p", "text": row["description"]}],
            })
            self.assertEqual(entry["sections"][1:], before[key]["sections"])
            self.assertTrue(entry["sources"][-1]["url"].endswith("/" + row["evidence"]))
            self.assertEqual(entry["sources"][:-1], before[key]["sources"])
        previous = deepcopy(dossiers)
        add_business_editorial(dossiers)
        self.assertEqual(dossiers, previous)
