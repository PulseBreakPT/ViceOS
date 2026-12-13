"""Preserve spoiler gating and reported evidence for the Cellerica guide."""
import json
from pathlib import Path
import unittest

import catalog

DOC = Path(__file__).resolve().parents[1] / "backend/content/records/missions/climbing-the-cellerichain.json"
SOURCE = "https://rarethief.com/how-to-get-the-cellerica-private-jet-in-gta-vi/"


class CellericaMissionFollowup(unittest.TestCase):
    def test_later_start_and_empty_airstrip_are_separate(self):
        record = json.loads(DOC.read_text(encoding="utf-8"))
        self.assertIn(SOURCE, {source["url"] for source in record["sources"]})
        first, last = record["sections"][0], record["sections"][-1]
        self.assertFalse(first["spoiler"])
        self.assertTrue(last["spoiler"])
        availability, runway = first["blocks"][-1], last["blocks"][-2]
        for block in (availability, runway):
            self.assertEqual(block["claim_source"]["url"], SOURCE)
            self.assertEqual(block["claim_source"]["status"], "reported")
        self.assertIn("started the chain in Chapter 4", availability["text"])
        self.assertNotIn("jet", availability["text"])
        self.assertIn("separate manual slot", runway["text"])
        self.assertIn("not a guaranteed spawn", runway["text"])


    def test_map_link_stays_in_gated_section_and_resolves_exact_pin(self):
        record = json.loads(DOC.read_text(encoding="utf-8"))
        last = record["sections"][-1]
        link = last["blocks"][-1]
        self.assertTrue(last["spoiler"])
        self.assertFalse(link["track"])
        marker, = link["items"]
        self.assertEqual(marker["map_pin"], "standout-vehicle-197")
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        pin = next(row for row in pins if row["id"] == marker["map_pin"])
        self.assertEqual(pin["name"], "Buckingham Cellerica Shamal")
        self.assertEqual(pin["kind"], "vehicle")
        self.assertNotIn(marker["map_pin"], json.dumps(
            [section for section in record["sections"] if not section.get("spoiler")]))
