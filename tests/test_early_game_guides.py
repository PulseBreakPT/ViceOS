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
            self.assertEqual(len(p["sections"]), {"beginners-guide": 5, "saving": 4, "fuel-and-charging": 3}[slug])
            if slug == "beginners-guide":
                self.assertEqual([x["heading"] for x in p["sections"][-2:]], [
                    "Switch control, not just who joins you",
                    "Distinguish a story restriction from a stuck character switch",
                ])
                self.assertNotIn("Missing Tourists", str(p["sections"][-2:]))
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
                        self.assertIn(parse_qs(u.query)["pin"][0], panel_ids)
                    else:
                        self.assertTrue(u.path in routes or u.path == "/garage/vehicles/coil-raiden")
