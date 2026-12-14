"""Regression tests for the discoverable, sourced Leonida Field Manual."""
import json
from pathlib import Path
import re
import sys
import unittest
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from sitemap import ROUTES, PAGES

PREFIX = "/guides/"
ALLOWED = {"www.powerpyx.com", "www.playstation.com", "status.playstation.com", "support.rockstargames.com"}


def load(path):
    return json.loads((PAGES / (path.strip("/").replace("/", "-") + ".json")).read_text(encoding="utf-8"))


class TestFieldManual(unittest.TestCase):
    def setUp(self):
        self.index = load(PREFIX + "field-manual")
        self.paths = [target for section in self.index["sections"] for _, target in section["links"]]
        self.pages = [load(path) for path in self.paths]

    def test_ps5_audio_focus_is_not_a_game_audio_setting(self):
        page = load(PREFIX + "best-settings")
        tip = next(t for t in page["sections"] if t["heading"] == "Adjust sound and narration")
        self.assertEqual(len(tip["body"]), 2)
        text = tip["body"][1]
        for detail in ("headphones connected", "Settings > Sound > Volume > Audio Focus",
                       "Boost Voices", "start at Weak", "Audio Preview", "Dialogue slider", "TV speakers"):
            self.assertIn(detail, text)
        url = "https://www.playstation.com/en-gb/support/hardware/audio-focus-ps5/"
        self.assertIn(url, {target for _, target in tip["links"]})
        self.assertIn(url, {source["url"] for source in page["sources"]})

    def test_ps5_console_mute_is_not_a_licensed_radio_setting(self):
        page = load(PREFIX + "best-settings")
        tip = next(t for t in page["sections"] if t["heading"] == "Check why in-game radio music is silent")
        self.assertEqual(len(tip["body"]), 2)
        text = tip["body"][0]
        for detail in ("Gone Fishing", "Mute Licensed Music", "dialogue and effects",
                       "mute button is blinking", "console audio and the microphone", "before resuming voice chat"):
            self.assertIn(detail, text)
        url = "https://www.playstation.com/en-gb/support/hardware/ps5-change-audio-output/"
        self.assertIn(url, {target for _, target in tip["links"]})
        self.assertIn(url, {source["url"] for source in page["sources"]})

    def test_native_routes_and_links(self):
        self.assertEqual(len(set(self.paths)), len(self.paths))
        self.assertEqual(len(self.paths), 9)
        for path in [self.index["path"], *self.paths]:
            matching = [route for route in ROUTES if route["path"] == path]
            self.assertEqual(len(matching), 1)
            self.assertEqual(matching[0]["template"], "sheet")
            self.assertEqual(load(path)["title"], matching[0]["title"])
        self.assertIn('route.path === "/guides" ? <GuidesIndex', (ROOT / "frontend/src/pages/Catalog.jsx").read_text())
        self.assertIn('item.path === "/guides/field-manual" ? "guides-field-manual-link"', (ROOT / "frontend/src/pages/GuidesIndex.jsx").read_text())
        self.assertIn('"/guides/field-manual"', (ROOT / "frontend/src/lib/catalogueBrowse.mjs").read_text())

    def test_distinct_actionable_sourced_tips(self):
        tips = [section for page in self.pages for section in page["sections"]]
        self.assertEqual(len(tips), 57)
        visual = next(tip for tip in tips if tip["heading"] == "Heat haze and scenery pop-in are different symptoms")
        self.assertEqual(visual["status"], "official")
        self.assertIn("December 8", visual["body"][0])
        self.assertIn("fixed spot", visual["body"][1])
        self.assertIn("do not say", visual["body"][1])
        manual_route = next(route for route in ROUTES if route["path"] == self.index["path"])
        self.assertEqual(manual_route["blurb"], self.index["summary"])
        marker = next(tip for tip in tips if tip["heading"] == "Separate a missing mission marker from an objective that will not advance")
        self.assertEqual(marker["status"], "official")
        self.assertIn("November 30", marker["body"][0])
        self.assertIn("December 8", marker["body"][1])
        mission = next(tip for tip in tips if tip["heading"] == "A mission objective will not advance")
        self.assertEqual(mission["status"], "official")
        self.assertIn("December 8", mission["body"][0])
        autosave = next(tip for tip in tips if tip["heading"] == "An autosave warning is not the same as lost progress")
        autosave_guide_links = {"/guides/saving", "/guides/ps5-cloud-save-check"}
        self.assertEqual(autosave["status"], "official")
        self.assertIn("November 30", autosave["body"][0])
        self.assertIn("December 8", autosave["body"][0])
        self.assertEqual({url for _, url in autosave["links"] if url.startswith("/")}, autosave_guide_links)
        self.assertIn(f"{len(tips)} practical tips", self.index["summary"])
        normalized = lambda text: re.sub(r"[^a-z0-9 ]", "", text.casefold())
        self.assertEqual(len({normalized(tip["heading"]) for tip in tips}), len(tips))
        self.assertEqual(len({normalized(tip["body"][0]) for tip in tips}), len(tips))
        for tip in tips:
            with self.subTest(tip=tip["heading"]):
                self.assertEqual(len(tip["body"]), 2)
                self.assertTrue(all(len(paragraph.split()) >= 8 for paragraph in tip["body"]))
                self.assertTrue(any(urlparse(url).hostname in ALLOWED for _, url in tip["links"]))
                for label, url in tip["links"]:
                    self.assertTrue(label)
                    if tip is autosave and url in autosave_guide_links:
                        self.assertTrue(any(route["path"] == url for route in ROUTES))
                        continue
                    parsed = urlparse(url)
                    self.assertEqual(parsed.scheme, "https")
                    self.assertIn(parsed.hostname, ALLOWED)
