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
            self.assertEqual(len(d["sections"]), 4 if path.endswith("/aircraft") else 5)
            if path.endswith("/enterable-buildings"):
                sections = {s["heading"]: s for s in d["sections"]}
                avery = sections["Find Avery Pawn beside Happy Nails"]
                self.assertEqual(avery["status"], "community")
                self.assertEqual(len(avery["links"]), 4)
                self.assertIn("/map?pin=smash-n-grab-034", {url for _, url in avery["links"]})
                self.assertIn("not the shop doorway", avery["body"][1])
                self.assertIn("https://vice.city/interiors/avery-pawn/", {url for _, url in avery["links"]})
                nightclub = sections["An empty venue and a locked door are different checks"]
                self.assertEqual(nightclub["status"], "official")
                self.assertIn("do not identify the affected venues", nightclub["body"][0])
                self.assertIn("/guides/patch-symptom-checks", {url for _, url in nightclub["links"]})
            for s in d["sections"]:
                self.assertTrue(s["body"] and valid.intersection(url for _, url in s["links"]))
