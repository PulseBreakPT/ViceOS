"""Preserve the distinction between an unrecorded jump and the reward bug."""
import json
from pathlib import Path
import unittest


class StuntRewardDiagnostic(unittest.TestCase):
    def test_patch_does_not_claim_automatic_recovery(self):
        path = Path(__file__).resolve().parents[1] / "backend/content/records/activities/stunt.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        self.assertIn("any 300", record["summary"])
        section = record["sections"][-1]
        self.assertFalse(section["spoiler"])
        block, = section["blocks"]
        self.assertIn("November 30", block["text"])
        self.assertIn("do not say", block["text"])
        self.assertEqual(block["claim_source"]["status"], "official")
        self.assertIn(block["claim_source"], record["sources"])
