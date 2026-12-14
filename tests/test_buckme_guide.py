"""Guard the new economy guide and the existing calculator routes."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from sitemap import ROUTES


class TestBuckmeGuide(unittest.TestCase):
    def test_native_guide_and_reference_integrity(self):
        guide = json.loads((ROOT / "backend/content/pages/guides-money-and-buckme.json").read_text())
        registry = {entry["path"]: entry for entry in ROUTES}
        self.assertEqual(registry[guide["path"]]["template"], "sheet")
        self.assertEqual(registry["/money"]["template"], "money")
        self.assertEqual(registry["/money/calculator"]["mode"], "calculator")
        self.assertEqual(len({entry["heading"] for entry in guide["sections"]}), 6)
        evidence = {entry["url"] for entry in guide["sources"]}
        for section in guide["sections"]:
            self.assertTrue(section["body"])
            self.assertTrue(any(url in evidence for _, url in section["links"]))
            for _, url in section["links"]:
                if url.startswith("/"):
                    self.assertIn(url, registry)
        texts = " ".join(line for section in guide["sections"] for line in section["body"])
        for phrase in ("$15,000 Checking limit", "$2 million Checking cap", "$200,000 interest", "one-off", "not a way to buy shares"):
            self.assertIn(phrase, texts)

    def test_bag_handover_is_not_a_bank_payment(self):
        guide = json.loads((ROOT / "backend/content/pages/guides-money-and-buckme.json").read_text())
        [section] = [row for row in guide["sections"] if row["heading"] == "Distinguish a delayed payment from missing cash"]
        text = section["body"][-1]
        for detail in ("sale has not been confirmed", "November 23", "hand over bags", "bank deposit", "interest payment"):
            self.assertIn(detail, text)
        self.assertIn("sN5pEdFYZdlvijKXd6xpJ", section["links"][-1][1])
        self.assertIn(section["links"][-1][1], {source["url"] for source in guide["sources"]})
