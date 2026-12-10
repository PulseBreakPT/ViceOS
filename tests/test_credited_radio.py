"""Protect preview audio and preserve one row for every verified station."""

import json
from pathlib import Path
import unittest

import catalog
from credited_radio import add_credited_radio, publish_credited_radio_index, rows


class CreditedRadioTests(unittest.TestCase):
    def test_credit_only_entities_do_not_create_preview_links(self):
        off = catalog.load("official.json")
        rec = {}
        add_credited_radio(rec, off["radio"])
        self.assertEqual(len(rec), 14)
        self.assertEqual(len(off["radio"]), 7)
        self.assertTrue(set(rec).isdisjoint({("radio",s["slug"]) for s in off["radio"]}))
        self.assertEqual(sum(r["songs"] for r in rows()), 489)
        for key,d in rec.items():
            first, _, examples, *_ = d["sections"]
            self.assertIn("claim_source", first["blocks"][0])
            self.assertTrue(d["entity"]["extra"]["creditsOnly"])
            self.assertNotIn("image",d["entity"])
            self.assertEqual(len(examples["blocks"][1]["items"]),2)

    def test_music_index_keeps_on_demand_separate(self):
        page = json.loads((Path(__file__).resolve().parents[1] / "backend/content/pages/music.json").read_text())
        publish_credited_radio_index(page)
        self.assertEqual(len(page["credited_station_links"]),14)
        self.assertEqual([s["title"] for s in page["radio_credits"]["sections"]],["The Sniper of La Perle"])
        self.assertEqual(len(page["listening_guide"]["sections"]), 7)
