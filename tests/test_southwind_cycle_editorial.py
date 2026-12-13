"""Protect the distinction between a workshop landmark and a pickup point."""
import unittest

from challenge_field_guides import GUIDE, REFS, stage_challenge_guides


class SouthwindCycleEditorial(unittest.TestCase):
    def test_sourced_pickup_note_keeps_the_video_and_original_route(self):
        dossiers = {(category, slug): {} for category, slug, _ in REFS.values()}
        stage_challenge_guides(dossiers)
        record = dossiers["challenges", "southwind-cycle"]
        section = record["sections"][0]
        self.assertFalse(section["spoiler"])
        self.assertEqual(section["title"], "Start at the guest house, finish at the bar")
        route, finding = section["blocks"]
        self.assertIn("Chicky’s Tiki Bar", route["text"])
        self.assertTrue(route["claim_source"]["url"].endswith("yHXdhvxgDZk"))
        self.assertIn("east of Ledford Motorcycle Workshop", finding["text"])
        self.assertIn("not a confirmed bicycle pickup pin", finding["text"])
        self.assertEqual(finding["claim_source"]["url"], GUIDE)
        self.assertEqual(finding["claim_source"]["locus"], "Fitness 10")
        self.assertEqual(finding["claim_source"]["status"], "reported")
        self.assertEqual(len(record["sections"]), 1)
