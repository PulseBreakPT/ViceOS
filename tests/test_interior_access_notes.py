"""Keep researched access distinct from a linked plan and the mission spoiler."""

from copy import deepcopy
import unittest

from interior_access_notes import NOTES, append_interior_notes


class InteriorAccessNotesTests(unittest.TestCase):
    def setUp(self):
        self.base = [{"category": cat, "slug": slug, "name": label, "map": {"pin": pin}}
                     for cat, slug, label, pin, _ in NOTES]
        self.records = {(r["category"], r["slug"]): {"name": r["name"], "sections": [
            {"title": "Catalogue reference", "blocks": [{"t": "p", "text": "Preserve original"}]}
        ], "sources": []} for r in self.base}

    def test_exact_dossiers_and_same_count(self):
        expected = set(self.records)
        before = deepcopy(self.records)
        self.assertEqual(append_interior_notes(self.records, self.base), expected)
        self.assertEqual(set(self.records), expected)
        self.assertEqual(sum(len(x["sections"]) - 1 for x in self.records.values()), 5)
        for key in expected:
            self.assertEqual(self.records[key]["sections"][0], before[key]["sections"][0])
            self.assertTrue(all(section["blocks"][0].get("claim_source") for section in self.records[key]["sections"][1:]))
        self.assertFalse(append_interior_notes(self.records, self.base))

    def test_wrong_place_and_hidden_record_are_not_updated(self):
        self.base[0]["map"]["pin"] = "place-L186"
        expected = (self.base[1]["category"], self.base[1]["slug"])
        self.records[expected]["spoiler"] = True
        self.assertEqual(append_interior_notes(self.records, self.base), {("businesses", "galina-ballet-opera-house-deli-cafe-takeout-015")})

    def test_only_mission_route_has_spoilers(self):
        append_interior_notes(self.records, self.base)
        locked = [s for x in self.records.values() for s in x["sections"] if s.get("spoiler")]
        self.assertEqual([x["title"] for x in locked], ["Follow the marked route during Discharge Time"])
        galina = self.records[("landmarks", "galina-ballet-opera-house-l186")]
        last = galina["sections"][-1]
        self.assertIn("does not verify", last["blocks"][0]["text"])
        self.assertEqual(last["blocks"][0]["claim_source"]["status"], "community")
