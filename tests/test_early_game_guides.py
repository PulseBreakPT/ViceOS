"""Evidenced guide routes and their dependencies in the native site."""

from urllib.parse import parse_qs, urlsplit
import unittest

import catalog
from ev_field_notes import apply_ev_notes
import sitemap


class EarlyGameGuideTests(unittest.TestCase):
    def test_independent_guides_keep_native_routes_and_sources(self):
        routes = {route["path"]: route for route in sitemap.ROUTES}
        guides = ("beginners-guide", "saving", "fuel-and-charging")
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        panel_ids = apply_ev_notes(pins)
        self.assertEqual(len(panel_ids), 48)
        for slug in guides:
            path = f"/guides/{slug}"
            route = routes[path]
            self.assertEqual(route["template"], "sheet")
            self.assertFalse(route.get("spoiler"))
            p = sitemap.load_page(route)
            self.assertEqual(p["path"], path)
            self.assertEqual(len(p["sections"]), {"beginners-guide": 6, "saving": 4, "fuel-and-charging": 4}[slug])
            if slug == "beginners-guide":
                self.assertEqual([x["heading"] for x in p["sections"][-2:]], [
                    "Switch control, not just who joins you",
                    "Distinguish a story restriction from a stuck character switch",
                ])
                self.assertNotIn("Missing Tourists", str(p["sections"][-2:]))
                map_section = p["sections"][3]
                self.assertEqual(map_section["heading"], "Choose the right map for your first route")
                self.assertEqual(map_section["status"], "official")
                map_text = " ".join(map_section["body"])
                self.assertIn("print-ready map", map_text)
                self.assertIn("merchandise, not a game edition", map_text)
                self.assertIn("lists the game separately", map_text)
                self.assertEqual([url for _, url in map_section["links"]], [
                    "https://www.rockstargames.com/VI/media",
                    "/map",
                    "https://store.rockstargames.com/merchandise/gtavi-goodtime-state-vice-city-collection",
                ])
            sources = {s["url"] for s in p["sources"]}
            for section in p["sections"]:
                self.assertTrue(section["body"])
                links = [url for _, url in section["links"]]
                self.assertTrue(sources.intersection(links))
                for url in links:
                    u = urlsplit(url)
                    if u.scheme == "https":
                        self.assertIn(url, sources)
                    elif u.path == "/map":
                        if slug == "beginners-guide" and section["heading"] == "Choose the right map for your first route":
                            self.assertEqual(url, "/map")
                            self.assertIn(u.path, routes)
                        else:
                            self.assertIn(parse_qs(u.query)["pin"][0], panel_ids)
                    else:
                        self.assertTrue(u.path in routes or u.path == "/garage/vehicles/coil-raiden")


    def test_boat_fuel_is_a_reported_save_workaround_not_a_dock_service(self):
        route = next(r for r in sitemap.ROUTES if r["path"] == "/guides/fuel-and-charging")
        page = sitemap.load_page(route)
        section = page["sections"][-1]
        self.assertEqual(section["status"], "community")
        self.assertEqual(section["heading"], "Boats: check fuel before leaving the dock")
        links = {u for _, u in section["links"]}
        source = "https://rarethief.com/how-to-refuel-a-boat-in-gta-vi/"
        self.assertIn(source, links)
        self.assertIn(source, {s["url"] for s in page["sources"]})
        self.assertIn("/guides/saving", links)
        text = " ".join(section["body"])
        self.assertIn("neither refilled the boat", text)
        self.assertIn("separate manual slot if saving is available", text)
        self.assertIn("does not guarantee", text)
