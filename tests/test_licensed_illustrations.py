from copy import deepcopy
import unittest

from licensed_illustrations import ASSETS, append_licensed_illustrations, reviewed


class LicensedIllustrationsTest(unittest.TestCase):
    def test_only_exact_original_assets_are_allowed(self):
        rows = reviewed()
        self.assertEqual(len([r for r in rows if r["kind"] == "locator"]), 28)
        self.assertEqual(len([r for r in rows if r["kind"] == "icon"]), 18)
        altered = deepcopy(rows)
        altered[-1]["asset"] = "hq/unreviewed.svg"
        with self.assertRaises(ValueError):
            reviewed(altered)

    def test_preserve_dossier_media_and_repeated_runs(self):
        rows = reviewed()
        d = {r["key"]:{"name":r["name"],"gallery":[{"url":"original"}],"sections":[]} for r in rows}
        copy = deepcopy(d)
        self.assertEqual(append_licensed_illustrations(d), set(copy))
        self.assertFalse(append_licensed_illustrations(d))
        for key in copy:
            self.assertEqual(d[key]["gallery"],copy[key]["gallery"])
            self.assertEqual(d[key]["sections"][-1]["blocks"][0]["t"],"licensed-illustration")


    def test_new_stay_locators_are_unique_and_the_police_glyph_is_adapted(self):
        rows = reviewed()
        assets = {r["asset"] for r in rows}
        self.assertEqual(len(assets), len(rows))
        for name in ("ocean-view-hotel", "hotel-dixon", "starlet-motel", "easy-inn-motel", "x-hotel"):
            row = next(r for r in rows if r["asset"] == f"gtadb/{name}.svg")
            self.assertEqual(len(set(row["source_rows"])), 4)
            self.assertEqual(row["source_rows"][0], row["source_id"])
            self.assertIn("not routes or entrances", row["caption"])
        police = next(r for r in rows if r["asset"] == "hq/police-station.svg")
        self.assertEqual(police["key"], "landmarks/police-station-l1954")
        self.assertNotIn("wayfinding", police)
        self.assertIn("ViceOS changed the presentation", (ASSETS / police["asset"]).read_text())
        self.assertIn("not a Rockstar map marker", police["caption"])

    def test_exact_wayfinding_and_sources(self):
        rows = reviewed()
        context = [r for r in rows if "wayfinding" in r]
        self.assertEqual(len(context), 24)
        altered = deepcopy(rows)
        next(r for r in altered if "source_rows" in r)["source_rows"][1] = "L565"
        with self.assertRaises(ValueError):
            reviewed(altered)
        docs = {r["key"]: {"name": r["name"], "sections": [], "sources": [{"url": "https://example.test/first"}]} for r in rows}
        append_licensed_illustrations(docs)
        for row in context:
            doc = docs[row["key"]]
            self.assertEqual(doc["sources"][0]["url"], "https://example.test/first")
            block = doc["sections"][0]["blocks"][0]
            self.assertIn(row["source_id"], block["claim_source"]["locus"])
            self.assertFalse(doc["sections"][0]["spoiler"])
            self.assertEqual(doc["sections"][1]["blocks"][0]["t"], "licensed-illustration")
        raceway = docs["landmarks/ambrosia-raceway-park-l590"]
        self.assertEqual(raceway["sections"][0]["blocks"][1]["claim_source"]["status"], "observed")

    def test_exact_archive_icons_have_specific_context_and_no_photo_claim(self):
        rows = {r["source_id"]: r for r in reviewed()}
        expected = {
            "city-town": "locations/waning-sands",
            "landmark": "landmarks/lighthouse-l1362",
            "easter-egg": "secrets/arthur-morgan-plushie-easter-egg-188",
            "random-event": "activities/event",
        }
        for source_id, target in expected.items():
            r = rows[source_id]
            self.assertEqual(r["key"], target)
            self.assertIn("Community", r["caption"])
            self.assertNotIn("wayfinding", r)

    def test_map_plates_are_exact_safe_and_credited_on_their_own_districts(self):
        rows = [r for r in reviewed() if r["kind"] == "map-plate"]
        self.assertEqual({r["key"] for r in rows}, {
            "locations/ambrosia", "locations/port-gellhorn", "locations/watson-bay",
            "locations/capri", "locations/key-lento", "locations/gloriana-key",
        })
        altered = deepcopy(reviewed())
        next(r for r in altered if r["kind"] == "map-plate")["asset"] = "hq/hospital.svg"
        with self.assertRaises(ValueError):
            reviewed(altered)
        docs = {r["key"]: {"name": r["name"], "sections": []} for r in reviewed()}
        append_licensed_illustrations(docs)
        for row in rows:
            section = docs[row["key"]]["sections"][-1]
            block = section["blocks"][0]
            self.assertEqual(section["title"], "District reference map")
            self.assertEqual(block["map_source"]["url"], "https://map.gtadb.org/")
            self.assertTrue(block["source"]["url"].endswith(row["source_id"]))
            self.assertEqual(block["source"]["licence"], "CC BY 4.0")
            self.assertIn("Resized and re-encoded", block["caption"])
