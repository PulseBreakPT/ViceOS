"""Protect first-hand evidence and existing spoiler-safe guide routes."""

import json
from pathlib import Path
import unittest
from urllib.parse import urlsplit

import sitemap


class PlayerHelpGuideTests(unittest.TestCase):
    def test_existing_guide_routes_and_source_links(self):
        routes = {route["path"]: route for route in sitemap.ROUTES}
        names = ("fast-travel", "health", "hud", "focus")
        for slug in names:
            route = routes[f"/guides/{slug}"]
            page = sitemap.load_page(route)
            self.assertEqual(page["path"], route["path"])
            self.assertEqual(route["template"], "sheet")
            self.assertFalse(route.get("spoiler"))
            self.assertEqual(len(page["sections"]), {"fast-travel": 6, "health": 5, "hud": 5, "focus": 4}[slug])
            if slug == "hud":
                self.assertEqual([s["heading"] for s in page["sections"]], [
                    "Start at Settings > UI",
                    "Separate a missing pop-up from a stuck progress entry",
                    "Identify status symbols without relying on colour alone",
                    "Use turn cues and readable captions",
                    "Change how the in-game 3D map rotates",
                ])
                cues = next(s for s in page["sections"] if s["heading"] == "Use turn cues and readable captions")
                self.assertEqual(len(cues["body"]), 3)
                self.assertIn("spoken directions or tones", cues["body"][0])
                self.assertIn("while sounds still play", cues["body"][2])
                self.assertIn("That does not establish that a GPS turn arrow", cues["body"][2])
                self.assertEqual(sum(url == "https://support.rockstargames.com/articles/2Xfk96a8GyQSMKFrogTzNL/gtavi-title-update-930-087-001-notes-ps5-xbox-series-x-or-s" for _, url in cues["links"]), 1)
            sources = {item["url"] for item in page["sources"]}
            for section in page["sections"]:
                self.assertTrue(section["body"])
                links = [url for _, url in section["links"]]
                self.assertTrue(sources.intersection(links))
                for url in links:
                    u = urlsplit(url)
                    if u.scheme:
                        self.assertEqual(u.scheme, "https")
                        self.assertIn(url, sources)
                    elif u.path == "/challenges/rail-tour":
                        self.assertTrue(sitemap.is_detail_parent(routes["/challenges"]))
                        snapshot = Path(__file__).resolve().parents[1] / "backend/data/gtatown_challenges.json"
                        self.assertIn("rail-tour", {row["slug"] for row in json.loads(snapshot.read_text())["entries"]})
                    else:
                        self.assertIn(u.path, routes)
        text = str(sitemap.load_page(routes["/guides/health"]))
        self.assertNotIn("%", text)
        self.assertIn("fictional recovery item", text)
        ride = str(sitemap.load_page(routes["/guides/fast-travel"]))
        self.assertIn("on top of the regular fare", ride)
        travel = sitemap.load_page(routes["/guides/fast-travel"])
        self.assertEqual([s["heading"] for s in travel["sections"][-2:]],
                         ["Read the full name of the airport station", "Use Amloco for a trip between counties"])
        pins = {u for s in travel["sections"][-2:] for _, u in s["links"] if u.startswith("/map?pin=")}
        self.assertEqual(pins, {"/map?pin=public-transport-039", "/map?pin=public-transport-009",
                                "/map?pin=public-transport-002"})

    def test_overpowered_help_separates_loadout_recovery_from_trained_focus(self):
        routes = {route["path"]: route for route in sitemap.ROUTES}
        health = sitemap.load_page(routes["/guides/health"])
        focus = sitemap.load_page(routes["/guides/focus"])
        h = next(s for s in health["sections"] if s["heading"] == "Tell the Overpowered buff from ordinary recovery")
        f = next(s for s in focus["sections"] if s["heading"] == "Train it through leisure activities")
        self.assertEqual([s["heading"] for s in health["sections"]], [
            "Read the health bar first", "Use Zombix or look for the heart icon",
            "Tell the Overpowered buff from ordinary recovery",
            "A larger health bar is a separate goal", "Find the right medical building",
        ])
        self.assertIn("yellow bars", h["body"][0])
        self.assertIn("Adrenaline on Triangle and Zombix on Square", h["body"][1])
        self.assertIn("not guaranteed restock points", h["body"][2])
        self.assertIn("temporary boost", f["body"][-1])
        self.assertIn("character profile", f["body"][-1])
        self.assertIn("/guides/focus", {url for _, url in h["links"]})
        self.assertIn("/guides/health", {url for _, url in f["links"]})

    def test_samsung_cloud_is_not_a_native_platform_or_licence_transfer(self):
        route = next(route for route in sitemap.ROUTES if route['path'] == '/guides/console-setup')
        page = sitemap.load_page(route)
        section = next(row for row in page['sections'] if row['heading'] == 'Console, cloud and Remote Play')
        source = 'https://news.xbox.com/en-us/2026/12/08/grand-theft-auto-6-xbox-cloud-samsung-tvs-gta/'
        self.assertIn(source, {item['url'] for item in page['sources']})
        self.assertIn(source, {url for _, url in section['links']})
        body = ' '.join(section['body'])
        for detail in ('selected Samsung', 'Bluetooth controller', 'ad-supported', 'does not establish an Xbox licence'):
            self.assertIn(detail, body)

    def test_xbox_activity_feed_notice_does_not_imply_a_save_or_licence_problem(self):
        route = next(route for route in sitemap.ROUTES if route["path"] == "/guides/console-setup")
        page = sitemap.load_page(route)
        section = next(row for row in page["sections"] if row["heading"] == "Check what an Xbox Activity Feed notice restricts")
        self.assertEqual(section["status"], "official")
        self.assertIn("Microsoft account that received it", section["body"][0])
        self.assertIn("does not by itself show", section["body"][0])
        self.assertIn("If the entry offers a case review", section["body"][1])
        self.assertIn("deleting a save does not address", section["body"][1])
        urls = {url for _, url in section["links"]}
        self.assertEqual(urls, {
            "https://support.xbox.com/en-gb/help/family-online-safety/enforcement/enforcement-history",
            "https://support.xbox.com/en-gb/help/family-online-safety/enforcement/how-to-submit-a-case-review",
            "https://www.xbox.com/en-GB/legal/community-standards",
        })
        self.assertIn("https://www.xbox.com/en-GB/legal/community-standards", {s["url"] for s in page["sources"]})

    def test_camera_follow_speed_is_distinct_from_clipping_and_lost_tracking(self):
        route = next(route for route in sitemap.ROUTES if route["path"] == "/guides/best-settings")
        page = sitemap.load_page(route)
        motion = next(s for s in page["sections"] if s["heading"] == "Reduce visual motion and glare")
        self.assertIn("lowering its follow speed", motion["body"][2])
        self.assertIn("passes through a wall or stops following", motion["body"][3])
        self.assertIn("don’t identify it as a fix", motion["body"][3])
        self.assertIn("alternative Focus Trails colours", motion["body"][4])
        self.assertEqual(sum(url == "https://support.rockstargames.com/articles/2Xfk96a8GyQSMKFrogTzNL/gtavi-title-update-930-087-001-notes-ps5-xbox-series-x-or-s" for _, url in motion["links"]), 1)

    def test_interior_plans_and_store_links_do_not_prove_access_or_ownership(self):
        routes = {route["path"]: route for route in sitemap.ROUTES}
        interiors = sitemap.load_page(routes["/guides/enterable-buildings"])
        layouts = next(s for s in interiors["sections"] if s["heading"] == "Compare published levels without assuming a route")
        self.assertEqual(layouts["status"], "community")
        hotel = next(p for p in layouts["body"] if "Kimberley Hotel" in p)
        self.assertIn("two separate one-level layouts", hotel)
        self.assertIn("whether the layouts connect", hotel)
        for link in ("https://vice.city/interiors/the-kimberley-hotel/",
                     "https://vice.city/interiors/the-kimberley-hotel-2/"):
            self.assertEqual(sum(url == link for _, url in layouts["links"]), 1)
            self.assertEqual(sum(source["url"] == link for source in interiors["sources"]), 1)
        diagnosis = sitemap.load_page(routes["/guides/patch-symptom-checks"])
        report = next(s for s in diagnosis["sections"] if s["heading"] == "Preserve the scene for a useful bug report")
        tile = next(p for p in report["body"] if "tile opens the wrong page" in p)
        for phrase in ("December 8", "November 30", "not evidence that you lost ownership"):
            self.assertIn(phrase, tile)

    def test_relationship_explainer_preserves_existing_spoiler_route(self):
        route = next(route for route in sitemap.ROUTES if route['path'] == '/story/relationships')
        self.assertTrue(route.get('spoiler'))
        page = sitemap.load_page(route)
        sources = {row['url'] for row in page['sources']}
        self.assertTrue(any(url.startswith('https://gameinformer.com/exclusive-interview/') for url in sources))
        self.assertTrue(all(section['body'] and any(url in sources for _,url in section['links']) for section in page['sections']))
