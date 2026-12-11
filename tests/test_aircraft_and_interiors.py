from copy import deepcopy
import json
import unittest

from aircraft_interiors_editorial import append_observations, DATA, KEYS
import sitemap


class AircraftInteriorTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(DATA.read_text(encoding="utf-8"))
        self.records = {x["key"]: {"name": x["name"], "sections": [{"title": "Original"}],
                                   "sources": []} for x in self.rows}

    def test_exact_existing_dossiers_and_section_sources(self):
        self.assertEqual(append_observations(self.records), KEYS)
        self.assertFalse(append_observations(self.records))
        for d in self.records.values():
            self.assertEqual(d["sections"][0], {"title": "Original"})
            self.assertFalse(d["sections"][1]["spoiler"])
            self.assertEqual(d["sections"][1]["blocks"][0]["claim_source"]["url"], d["sources"][0]["url"])

    def test_mismatch_refuses_whole_batch(self):
        old = deepcopy(self.records)
        self.rows[-1]["name"] = "Unrelated shop"
        with self.assertRaises(ValueError):
            append_observations(self.records, self.rows)
        self.assertEqual(old, self.records)

    def test_guides_are_sourced_existing_sheets(self):
        paths = {r["path"]: r for r in sitemap.ROUTES}
        for path in ("/guides/aircraft", "/guides/enterable-buildings"):
            r = paths[path]
            self.assertEqual(r["template"], "sheet")
            self.assertFalse(r.get("spoiler"))
            d = sitemap.load_page(r)
            valid = {s["url"] for s in d["sources"]}
            self.assertEqual(len(d["sections"]), 4 if path.endswith("/aircraft") else 3)
            for s in d["sections"]:
                self.assertTrue(s["body"] and valid.intersection(url for _, url in s["links"]))
