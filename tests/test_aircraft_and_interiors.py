from copy import deepcopy
from pathlib import Path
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
            self.assertEqual(len(d["sections"]), 4 if path.endswith("/aircraft") else 14)
            if path.endswith("/enterable-buildings"):
                sections = {s["heading"]: s for s in d["sections"]}
                pegassi = sections["Read the two Pegassi Residences lifts separately"]
                self.assertEqual(pegassi["status"], "community")
                self.assertIn("Reception Lobby and Parking B1", pegassi["body"][0])
                self.assertIn("steel lift has a different selector", pegassi["body"][0])
                self.assertIn("Neither pin identifies a lift door", pegassi["body"][2])
                self.assertEqual({url for _, url in pegassi["links"] if url.startswith("/")},
                                 {"/map?pin=landmark-014", "/map?pin=garage-013"})
                external = [(label, url) for label, url in pegassi["links"] if not url.startswith("/")]
                self.assertEqual(len(external), 2)
                self.assertTrue(all("story spoilers" in label and url in valid for label, url in external))
                aquarium = sections["Use the Oceanarium visitor board separately from the interior plans"]
                self.assertIn("Barentine Dr", aquarium["body"][-1])
                self.assertIn("not access to every indoor exhibit", aquarium["body"][-1])
                self.assertEqual({url for _, url in aquarium["links"] if url.startswith("/")},
                                 {"/map?pin=landmark-021", "/map?pin=bus-stop-244"})
                access = sections["Look for an actual entrance, not just an opening-hours sign"]
                self.assertEqual(access["status"], "community")
                self.assertIn("two separate containers", access["body"][0])
                self.assertIn("front door locked", access["body"][1])
                self.assertEqual(len(access["links"]), 3)
                self.assertTrue({url for _, url in access["links"]} <= valid)
                avery = sections["Find Avery Pawn beside Happy Nails"]
                self.assertEqual(avery["status"], "community")
                self.assertEqual(len(avery["links"]), 4)
                self.assertIn("/map?pin=smash-n-grab-034", {url for _, url in avery["links"]})
                self.assertIn("not the shop doorway", avery["body"][1])
                self.assertIn("https://vice.city/interiors/avery-pawn/", {url for _, url in avery["links"]})
                brooks = sections["Compare the three Brooks Boatworks plans separately"]
                self.assertEqual(len(brooks["links"]), 5)
                self.assertIn("not a single seven-floor building", brooks["body"][0])
                self.assertIn("/map?pin=gang-operation-007", {url for _, url in brooks["links"]})
                self.assertIn("not to an individual doorway", brooks["body"][1])
                plans = sections["Compare published levels without assuming a route"]
                self.assertEqual(plans["status"], "community")
                self.assertEqual({url for _, url in plans["links"]}, {
                    "https://vice.city/interiors/nine1nine/", "/map?pin=nightclub-001",
                    "https://vice.city/interiors/ajax-gym/", "https://leonidapedia.wiki/map/interiors/ajax-gym",
                    "https://leonidapedia.wiki/map/interiors/y-hotel",
                    "https://vice.city/interiors/the-kimberley-hotel/",
                    "https://vice.city/interiors/the-kimberley-hotel-2/",
                })
                self.assertIn("does not identify which stairs or doors", plans["body"][0])
                self.assertIn("Neither source verifies", plans["body"][1])
                self.assertIn("gym interior, not a plan of Suite 701 or the full hotel", plans["body"][2])
                self.assertIn("placement count is not a floor count", plans["body"][2])
                self.assertIn("https://leonidapedia.wiki/map/interiors/y-hotel", valid)
                nightclub = sections["An empty venue and a locked door are different checks"]
                self.assertEqual(nightclub["status"], "official")
                self.assertIn("do not identify the affected venues", nightclub["body"][0])
                self.assertIn("/guides/patch-symptom-checks", {url for _, url in nightclub["links"]})
            for s in d["sections"]:
                self.assertTrue(s["body"] and valid.intersection(url for _, url in s["links"]))


    def test_scoped_player_diagnostics_keep_existing_context(self):
        sections = {}
        for slug in ("guides-patch-symptom-checks", "guides-wildlife-fieldwork", "style-stores"):
            path = Path(__file__).resolve().parents[1] / "backend" / "content" / "pages" / f"{slug}.json"
            guide = json.loads(path.read_text(encoding="utf-8"))
            source_urls = [x["url"] for x in guide["sources"]]
            self.assertEqual(len(set(source_urls)), len(source_urls))
            sections.update({x["heading"]: x for x in guide["sections"]})
        ps = sections["Keep the title update separate from the console update"]
        self.assertIn("26.08-14.42.00", ps["body"][-1])
        self.assertIn("do not list CE-108255-1 as fixed", ps["body"][-1])
        self.assertIn("https://www.playstation.com/en-us/support/hardware/ps5/system-software-info/",
                      {url for _, url in ps["links"]})
        wildlife = sections["Diagnose a missing animal with the right filter"]
        self.assertIn("A missing discovery entry or a target that never appears is a different symptom",
                      wildlife["body"][-1])
        shops = sections["Separate a locked shop from a missing clerk"]
        self.assertIn("do not give a reopening timer", shops["body"][0])
