from copy import deepcopy
import json
import unittest

import catalog
import records
from hub_vehicle_editorial import MANIFEST, MEDIA, overlay, review_media


class HubVehicleEditorialTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.raw = catalog.load("gtatown_vehicles.json")["entries"]

    def test_exact_existing_targets_and_non_destructive_overlay(self):
        rows = self.manifest["vehicles"]
        self.assertEqual(len({x["slug"] for x in rows}), 156)
        self.assertEqual(sum("roster" in x for x in rows), 154)
        self.assertEqual(sum("licensed" in x for x in rows), 44)
        self.assertEqual(sum(bool(x.get("licensed",{}).get("location")) for x in rows), 42)
        self.assertEqual(sum(bool(x.get("licensed",{}).get("inspiration")) for x in rows), 31)
        self.assertEqual(sum(bool(x.get("licensed",{}).get("fee")) for x in rows), 9)
        result = overlay({}, self.manifest, self.raw)
        previous = deepcopy(result)
        overlay(result, self.manifest, self.raw)
        self.assertEqual(result, previous)
        self.assertEqual(len(result), 156)
        self.assertTrue(all(not {"entity", "gallery"} & set(x) for x in result.values()))
        self.assertTrue(all(x["status"] == "community" and x["sections"] for x in result.values()))
        self.assertTrue(all(not (records.DIR / k / f"{s}.json").exists() for k, s in result))
        self.assertEqual(len([v for v in catalog.build()[0] if v["category"] == "vehicles"]), 560)
        self.assertTrue(all(x.get("record") for x in catalog.build()[0] if (x["category"], x["slug"]) in result))

    def test_sfb_ocean_beach_adds_a_separate_reported_option(self):
        article = overlay({}, self.manifest, self.raw)["vehicles", "nagasaki-sfb-1000"]
        by_title = {row["title"]: row["blocks"][0] for row in article["sections"]}
        self.assertIn("Gellhorn", by_title["Where to look"]["text"])
        self.assertIn("$10,500", by_title["Registration charge"]["text"])
        beach = by_title["Another place to look: Ocean Beach"]
        self.assertIn("north of Ocean Beach Liquor", beach["text"])
        self.assertIn("Other bikes can appear", beach["text"])
        self.assertEqual(beach["claim_source"]["status"], "reported")
        self.assertEqual(sum(row["url"] == beach["claim_source"]["url"] for row in article["sources"]), 1)
        self.assertEqual(sum(row["url"] == "https://gtatown.com/locations/sfb-1000-bike-spawn-ocean-beach"
                             for row in article["sources"]), 1)

    def test_mismatch_and_duplicate_rejected(self):
        for mutate in (lambda rows: rows.append(deepcopy(rows[0])),
                       lambda rows: rows[0].update(name="Another model"),
                       lambda rows: rows[0].update(group="Standout: Street Racer")):
            candidate = deepcopy(self.manifest)
            mutate(candidate["vehicles"])
            with self.assertRaises(ValueError):
                overlay({}, candidate, self.raw)

    def test_per_field_links_and_licence(self):
        result = overlay({}, self.manifest, self.raw)
        for (_, slug), article in result.items():
            for section in article["sections"]:
                for b in section["blocks"]:
                    prov = b["claim_source"]
                    self.assertEqual(prov["status"], "reported")
                    if section["title"] in ("Where to look", "Design reference", "Registration charge"):
                        self.assertTrue(prov["url"].startswith("https://leonidabay.com/en/vehicles/"), slug)
                        self.assertEqual(prov["licence"], self.manifest["licence"])
                        self.assertIn("licence", prov)

    def test_widget_is_explicit_reviewed_and_same_model_only(self):
        media = json.loads(MEDIA.read_text(encoding="utf-8"))
        slugs = review_media(self.manifest, media)
        self.assertEqual(len(slugs), 123)
        self.assertIn("ascot-paragon", slugs)
        self.assertNotIn("declasse-bobcat-500-55", slugs)
        result = overlay({}, self.manifest, self.raw, media)
        targets = {slug for (_, slug), article in result.items()
                   if any(src["name"] == "Vehicle photo on GTA Town" for src in article["sources"])}
        self.assertEqual(targets, slugs)
        for slug in slugs:
            entry = result["vehicles", slug]
            self.assertNotIn("vehicle_media", entry)
            self.assertNotIn("gallery", entry)
            self.assertIn({"name": "Vehicle photo on GTA Town", "url": f"https://gtatown.com/embed/w/vehicle/{slug}"},
                          entry["sources"])
        for injected in (["../../x"], ["ascot-paragon", "ascot-paragon"]):
            with self.assertRaises(ValueError):
                review_media(self.manifest, {**media, "slugs": injected})
