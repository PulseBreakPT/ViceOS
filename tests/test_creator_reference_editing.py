from urllib.parse import urlsplit
import unittest

import sitemap


class CreatorReferenceEditingTests(unittest.TestCase):
    def setUp(self):
        self.routes = {r["path"]: r for r in sitemap.ROUTES}

    def test_existing_creative_pages_are_not_mislabeled_tools(self):
        paths = ("/creators/photo-studio", "/creators/footage", "/creators/graphics")
        for path in paths:
            route = self.routes[path]
            self.assertEqual(route["template"], "sheet")
            p = sitemap.load_page(route)
            self.assertEqual(p["path"], path)
            if path == "/creators/photo-studio":
                self.assertEqual([s["heading"] for s in p["sections"]], [
                    "Open Photo Studio from Pause",
                    "Frame for the screen where it will be seen",
                    "Check what is sharp before changing the whole shot",
                    "Find the image in the right gallery",
                    "Keep a separate copy of an Xbox capture",
                ])
            else:
                self.assertEqual(len(p["sections"]), 3)
            external = {s["url"] for s in p["sources"]}
            for s in p["sections"]:
                self.assertTrue(s["body"] and external.intersection(url for _, url in s["links"]))
                for _, url in s["links"]:
                    self.assertTrue(url.startswith("https://") or urlsplit(url).path in self.routes)
        photo = sitemap.load_page(self.routes[paths[0]])
        self.assertIn("not an editor that accepts uploads", str(photo))
        _, _, focus, gallery, backup = photo["sections"]
        self.assertIn("Focus Guide", focus["body"][0])
        self.assertIn("Restore Default", focus["body"][1])
        self.assertIn("removes the selected light", focus["body"][1])
        self.assertIn("/guides/ps5-gameplay-captures", {url for _, url in gallery["links"]})
        self.assertEqual(backup["status"], "official")
        self.assertIn("stored on the Xbox network can expire", backup["body"][0])
        self.assertIn("then open the copy before deleting the original", backup["body"][1])
        self.assertEqual({url for _, url in backup["links"]}, {
            "https://news.xbox.com/en-us/2023/09/27/bonus-xbox-update-for-september/",
            "https://news.xbox.com/en-us/2022/11/16/xbox-november-2022-update-rolls-out-today/",
        })

    def test_current_display_and_image_licenses_are_kept_separate(self):
        data = sitemap.load_page(self.routes["/licence/data"])
        self.assertNotIn("currently exports catalogue data", str(data))
        self.assertIn("rather than bundled", str(data))
        self.assertIn("Material Symbols", str(data))
        self.assertIn("https://www.apache.org/licenses/LICENSE-2.0", str(data))
        phone = sitemap.load_page(self.routes["/guides/phone-apps"])
        self.assertEqual(len(phone["sections"]), 10)
        clipping = next(s for s in phone["sections"] if s["heading"] == "Separate a phone animation from falling through the map")
        self.assertEqual(clipping["status"], "official")
        self.assertIn("30 November", clipping["body"][0])
        self.assertIn("8 December", clipping["body"][0])
        self.assertIn("do not identify a specific app", clipping["body"][1])
        self.assertIn("/guides/patch-symptom-checks", {url for _, url in clipping["links"]})
        symptoms = next(s for s in phone["sections"] if s["heading"].startswith("All apps say unavailable"))
        self.assertEqual(symptoms["status"], "official")
        self.assertIn("November 30", symptoms["body"][0])
        self.assertIn("does not establish that a scan failed", symptoms["body"][1])
        self.assertIn("/guides/patch-symptom-checks", {url for _, url in symptoms["links"]})
        self.assertTrue(any("930-087-001" in url for _, url in symptoms["links"]))
        self.assertEqual(phone["sections"][-1]["heading"], "WhatUp: check in without switching characters")
        self.assertIn("/guides/beginners-guide", {url for _, url in phone["sections"][-1]["links"]})
        gallery = next(s for s in phone["sections"] if s["heading"] == "Camera says the Gallery is full")
        self.assertIn("November 30", gallery["body"][0])
        self.assertIn("do not say that the photo limit increased", gallery["body"][1])
        self.assertIn("objective does not advance", gallery["body"][2])
        self.assertIn("December 8", gallery["body"][2])
        self.assertNotIn("Power Play", " ".join(gallery["body"]))
        self.assertEqual(sum("930-087-001" in url for _, url in gallery["links"]), 1)
        self.assertIn("/guides/patch-symptom-checks", {url for _, url in gallery["links"]})
        self.assertEqual([x["heading"].split(":")[0] for x in phone["sections"][:3]],
                         ["BuckMe", "RydeMe", "WAiNK"])

        garage = next(s for s in phone["sections"] if s["heading"].startswith("Vice City Real Estate:"))
        urls = {url for _, url in garage["links"]}
        self.assertIn("/properties", urls)
        self.assertIn("https://nerdschalk.com/unlock-vice-city-real-estate-gta-6/", urls)
