import json
from pathlib import Path
import unittest

from character_cast_evidence import CREDITS, MAIN_CAST, reviewed_cast_source
import records


class CharacterCastEvidenceTests(unittest.TestCase):
    def test_credit_matches_current_entity_and_is_scoped(self):
        data = json.loads((Path(__file__).resolve().parents[1] /
                           "backend/data/character_editorial.json").read_text())
        result = records.load()
        for slug, (credit, actor) in MAIN_CAST.items():
            with self.subTest(slug=slug):
                self.assertEqual(data[slug]["actor"], actor)
                sections = result["characters", slug]["sections"]
                hit = [b["claim_source"] for s in sections if s["title"] == "Cast credit"
                       for b in s["blocks"] if "claim_source" in b]
                self.assertEqual(len(hit), 1)
                self.assertEqual((hit[0]["url"], hit[0]["status"], hit[0]["locus"]),
                                 (CREDITS, "official", f"Cast / Main Cast / {credit}"))
                self.assertFalse(any(b.get("claim_source", {}).get("url") == CREDITS
                                     for s in sections if s["title"] != "Cast credit"
                                     for b in s["blocks"]))

    def test_different_people_with_near_identical_credit_names(self):
        self.assertIsNone(reviewed_cast_source("lucia-caminos", "Manny Perez"))
        self.assertIsNone(reviewed_cast_source("raul-bautista", "Manni L. Perez"))
        self.assertIsNone(reviewed_cast_source("unknown", "Dylan Rourke"))
