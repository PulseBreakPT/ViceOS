"""Protect first-hand evidence and existing spoiler-safe guide routes."""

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
            self.assertEqual(len(page["sections"]), 4 if slug in {"fast-travel", "health", "focus"} else 3)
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
                    else:
                        self.assertIn(u.path, routes)
        text = str(sitemap.load_page(routes["/guides/health"]))
        self.assertNotIn("%", text)
        self.assertIn("fictional recovery item", text)
        ride = str(sitemap.load_page(routes["/guides/fast-travel"]))
        self.assertIn("on top of the regular fare", ride)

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

    def test_relationship_explainer_preserves_existing_spoiler_route(self):
        route = next(route for route in sitemap.ROUTES if route['path'] == '/story/relationships')
        self.assertTrue(route.get('spoiler'))
        page = sitemap.load_page(route)
        sources = {row['url'] for row in page['sources']}
        self.assertTrue(any(url.startswith('https://gameinformer.com/exclusive-interview/') for url in sources))
        self.assertTrue(all(section['body'] and any(url in sources for _,url in section['links']) for section in page['sections']))
