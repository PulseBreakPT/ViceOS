"""Verify vehicle observations remain editorial, scoped and idempotent."""

from copy import deepcopy
import unittest
from unittest.mock import patch

import catalog
from vehicle_observations import (TITLE, add_vehicle_observations, add_vehicle_profiles,
                                 observations)


class VehicleObservationTests(unittest.TestCase):
    def test_only_reviewed_blank_panels_are_extended(self):
        rows = observations()
        with patch("vehicle_observations.add_vehicle_observations"):
            _, before, _, _ = catalog.base_entities(include_legacy=False)
        _, after, _, _ = catalog.base_entities(include_legacy=False)
        old = {r["id"]: r for r in before}
        new = {r["id"]: r for r in after}
        self.assertEqual(list(old), list(new))
        reviewed = {r["id"]: r for r in rows}
        self.assertEqual({k for k in old if old[k] != new[k]}, set(reviewed))
        for key, row in reviewed.items():
            self.assertFalse(old[key].get("description"))
            self.assertEqual(new[key]["description"], row["description"])
            self.assertTrue(new[key]["reference_source"]["url"].endswith("/" + row["evidence"]))
            self.assertEqual({k:v for k,v in new[key].items() if k not in ("description","reference_source")},
                             {k:v for k,v in old[key].items() if k != "description"})
        before_again = deepcopy(after)
        add_vehicle_observations(after)
        self.assertEqual(after, before_again)

    def test_existing_gallery_sections_and_credit_preserved(self):
        rows = observations()
        row = rows[0]
        slug = row["slug"]
        key = f"vehicles/{slug}"
        credit = {"name":"Existing credit", "url":"https://example.test/credits"}
        previous = {"title":"History", "blocks":[{"t":"p", "text":"Keep"}]}
        dossiers = {key: {"key":"vehicles", "slug":slug, "media_only":True,
                          "sections":[previous], "summary":"Original intro",
                          "gallery":[{"src":"/existing.jpg"}], "sources":[credit]}}
        add_vehicle_profiles(dossiers, [row])
        rec = dossiers[key]
        self.assertNotIn("media_only", rec)
        self.assertEqual(rec["summary"], "Original intro")
        self.assertEqual(rec["gallery"], [{"src":"/existing.jpg"}])
        self.assertEqual(rec["sections"][0], previous)
        self.assertEqual(rec["sections"][1]["title"], TITLE)
        self.assertEqual(rec["sections"][1]["blocks"][0]["text"], row["description"])
        self.assertEqual(rec["sources"][0], credit)
        saved = deepcopy(dossiers)
        add_vehicle_profiles(dossiers, [row])
        self.assertEqual(dossiers, saved)
        with self.assertRaises(ValueError):
            add_vehicle_profiles(dossiers, [{**row, "evidence":"different-vehicle.jpg"}])
        self.assertEqual(dossiers, saved)
