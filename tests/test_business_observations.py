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

    def test_pool_venues_add_six_exact_notes_without_copying_other_records(self):
        from business_observations import POOL_SOURCE, POOL_VENUES, add_pool_venue_editorial
        base, _, _, _ = catalog.base_entities(include_legacy=False)
        docs = records.load(base)
        before = deepcopy(docs)
        changed = add_pool_venue_editorial(docs)
        self.assertEqual(changed, {("businesses", slug) for slug in POOL_VENUES})
        self.assertEqual(len(changed), 6)
        self.assertEqual(changed, {key for key, entry in docs.items() if entry != before[key]})
        for key in changed:
            section = docs[key]["sections"][-1]
            self.assertEqual(docs[key]["sections"][:-1], before[key]["sections"])
            self.assertEqual(section["blocks"][0]["claim_source"]["url"], POOL_SOURCE)
            self.assertEqual(docs[key]["sources"][:-1], before[key]["sources"])
        self.assertFalse(add_pool_venue_editorial(docs))

    def test_pool_venue_identity_failure_is_atomic(self):
        from business_observations import add_pool_venue_editorial
        base, _, _, _ = catalog.base_entities(include_legacy=False)
        docs = records.load(base)
        docs[("businesses", "kowaachobee-cafe-bar-cafe-takeout-014")]["name"] = "Unrelated venue"
        before = deepcopy(docs)
        with self.assertRaises(ValueError):
            add_pool_venue_editorial(docs)
        self.assertEqual(docs, before)

    def test_thirsty_wolf_reuses_existing_catalogue_entry_and_pin_pair(self):
        from business_observations import stage_thirsty_wolf_reference
        base, pins, _, _ = catalog.base_entities(include_legacy=False)
        docs = records.load(base)
        key = ("businesses", "the-thirsty-wolf-bar-110")
        # The display exporter excludes upstream-primary articles before staging
        # this independent article. It does not import the upstream article text.
        legacy = docs.get(key)
        if legacy:
            self.assertTrue(legacy["source"]["url"].startswith("https://gtatown.com/"))
            self.assertFalse(stage_thirsty_wolf_reference(docs, base, pins))
            self.assertIs(docs.pop(key), legacy)
        old_keys = set(docs)
        self.assertTrue(stage_thirsty_wolf_reference(docs, base, pins))
        new = docs[key]
        self.assertFalse(new["catalogue_promote"])
        self.assertEqual(docs.keys() - {key}, old_keys)
        self.assertEqual([x["map_pin"] for x in new["sections"][0]["blocks"][1]["items"]], ["pool-004", "bar-110"])
        self.assertFalse(stage_thirsty_wolf_reference(docs, base, pins))
        self.assertIs(docs[key], new)
        broken = deepcopy(pins)
        next(p for p in broken if p["id"]=="pool-004")["name"] = "Unrelated opponent"
        empty = {}
        with self.assertRaises(ValueError):
            stage_thirsty_wolf_reference(empty, base, broken)
        self.assertEqual(empty, {})
