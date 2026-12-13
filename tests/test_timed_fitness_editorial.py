"""Preserve the two recorded routes while adding separate pacing advice."""
import unittest

from challenge_field_guides import GUIDE, REFS, stage_challenge_guides


class TimedFitnessEditorial(unittest.TestCase):
    def test_routes_and_pacing_are_separately_sourced(self):
        dossiers = {(category, slug): {} for category, slug, _ in REFS.values()}
        stage_challenge_guides(dossiers)
        cases = [
            ("waning-sands-run", "Mp8Wfw5UVUw", "middle of the bridge",
             "jogging to recover", "Fitness 8"),
            ("tequesta-swim", "WQQCMad3pU8", "east of Waxman Island",
             "slower strokes to recover", "Fitness 9"),
        ]
        for slug, clip, landmark, advice, locus in cases:
            with self.subTest(slug=slug):
                original, pacing = dossiers["challenges", slug]["sections"][0]["blocks"]
                self.assertIn(landmark, original["text"])
                self.assertTrue(original["claim_source"]["url"].endswith(clip))
                self.assertIn(advice, pacing["text"])
                self.assertEqual(pacing["claim_source"]["url"], GUIDE)
                self.assertEqual(pacing["claim_source"]["locus"], locus)
                self.assertEqual(pacing["claim_source"]["status"], "reported")
                self.assertFalse(dossiers["challenges", slug]["sections"][0]["spoiler"])
