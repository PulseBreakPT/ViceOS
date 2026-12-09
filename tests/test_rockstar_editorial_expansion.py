import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from character_cast_evidence import additional_claims, reviewed_cast_source, CREDITS
from character_editorial import enrich


def load(path):
    return json.loads((ROOT / "backend" / path).read_text())


class EditorialExpansionTests(unittest.TestCase):
    def test_existing_cast_and_spoiler_scope(self):
        characters = load("data/character_editorial.json")
        self.assertEqual(len(additional_claims()), 68)
        for slug, credit in additional_claims().items():
            actor = characters[slug]["actor"]
            self.assertEqual(actor, credit["performer"])
            self.assertEqual(reviewed_cast_source(slug, actor)["url"], CREDITS)
            self.assertIsNone(reviewed_cast_source(slug, "Unrelated performer"))
        records = {}
        enrich(records)
        cecilia = records["characters", "cecilia-richardson"]
        credit = next(s for s in cecilia["sections"] if s["title"] == "Cast credits")
        self.assertTrue(credit["spoiler"])
        self.assertIsNone(cecilia["entity"]["extra"]["actor"])

    def test_music_scope_and_source(self):
        page = load("content/pages/music.json")
        self.assertEqual(len(page["station_music"]["sections"]), 7)
        self.assertEqual(len(page["listening_guide"]["sections"]), 7)
        for section in page["station_music"]["sections"]:
            self.assertEqual(section["blocks"][0]["claim_source"]["url"], CREDITS)
        score = page["score_credits"]["sections"][0]["blocks"][0]["text"]
        self.assertIn("The Night’s Coming", score)
        self.assertIn("My Only Vice", score)
        self.assertIn("do not establish the running order", score)
        self.assertEqual(len(load("data/official.json")["album"]["tracks"]), 61)

    def test_gallery_and_news_do_not_add_media(self):
        official = load("data/official.json")
        self.assertEqual(len(official["gallery"]), 109)
        self.assertEqual(official["galleryIndex"]["publisherTotal"], 138)
        p = load("content/pages/media.json")
        self.assertEqual(len(p["video_editorial"]["sections"]), 6)
        self.assertEqual(len(p["gallery_editorial"]["sections"]), 2)
        for slug in ("launch-gallery-official", "justice-original-score-announcement", "extended-look-now-playing"):
            article = next(row for row in official["news"] if row["slug"] == slug)
            self.assertIsNone(article["image"])
            self.assertTrue(article["summary"])

    def test_fixes_and_accessibility(self):
        fixes = load("content/pages/fixes.json")
        self.assertEqual(sum("30 November" in s["heading"] for s in fixes["sections"]), 6)
        self.assertIn("does not identify a separate December build", fixes["sections"][-1]["body"][0])
        settings = load("content/pages/guides-best-settings.json")
        self.assertTrue(any("Auto Drive" in " ".join(s["body"]) for s in settings["sections"]))
