"""Existing identities, exact inventory delta and fail-closed provenance."""

from copy import deepcopy
import unittest
from unittest.mock import patch

import catalog
from field_observations import TITLE, add_field_editorial, add_field_map_notes, observations


class FieldObservationsTests(unittest.TestCase):
    def test_map_updates_reviewed_blank_points_only(self):
        rows = observations()
        with patch("field_observations.add_field_map_notes"):
            _, before, _, _ = catalog.base_entities(include_legacy=False)
        after = deepcopy(before)
        add_field_map_notes(after)
        self.assertEqual([p["id"] for p in after], [p["id"] for p in before])
        changed = {r["id"]: r for r in rows if r["map"]}
        self.assertEqual({y["id"] for x, y in zip(before, after) if x != y}, changed.keys())
        for old, new in zip(before, after):
            if new["id"] in changed:
                self.assertFalse(old.get("description"))
                self.assertEqual(new["description"], changed[new["id"]]["description"])
                self.assertTrue(new["reference_source"]["url"].endswith(changed[new["id"]]["evidence"]))
                self.assertEqual(dict(new, description=old["description"], reference_source=None),
                                 dict(old, reference_source=None))
        snapshot = deepcopy(after)
        add_field_map_notes(after)
        self.assertEqual(after, snapshot)

    def test_editorial_preserves_previous_sections_and_rejects_misattribution(self):
        rows = observations()
        before = {r["key"]: {"key": r["key"].split("/")[0], "slug": r["key"].split("/")[1],
                              "name": r["name"], "sections": [{"title": "Original"}],
                              "sources": [{"url": "https://example.com"}]} for r in rows}
        after = deepcopy(before)
        bad = deepcopy(rows)
        bad[-1]["evidence"] = rows[0]["evidence"]
        with self.assertRaises(ValueError):
            add_field_editorial(after, bad)
        self.assertEqual(after, before)
        add_field_editorial(after, rows)
        self.assertEqual(after.keys(), before.keys())
        for row in rows:
            key = row["key"]
            self.assertEqual(after[key]["sections"][:-1], before[key]["sections"])
            self.assertEqual(after[key]["sections"][-1], {
                "title": TITLE, "blocks": [{"t": "p", "text": row["description"]}],
            })
            self.assertEqual(after[key]["sources"][:-1], before[key]["sources"])
        snapshot = deepcopy(after)
        add_field_editorial(after, rows)
        self.assertEqual(after, snapshot)
