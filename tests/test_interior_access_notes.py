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
        self.assertEqual(sum(len(x["sections"]) - 1 for x in self.records.values()), 14)
        for key in expected:
            self.assertEqual(self.records[key]["sections"][0], before[key]["sections"][0])
            self.assertTrue(all(section["blocks"][0].get("claim_source") for section in self.records[key]["sections"][1:]))
        self.assertFalse(append_interior_notes(self.records, self.base))

    def test_wrong_place_and_hidden_record_are_not_updated(self):
        self.base[0]["map"]["pin"] = "place-L186"
        expected = (self.base[1]["category"], self.base[1]["slug"])
        self.records[expected]["spoiler"] = True
        self.assertEqual(append_interior_notes(self.records, self.base), {
            ("businesses", "galina-ballet-opera-house-deli-cafe-takeout-015"),
            ("businesses", "nine1nine-nightclub-001"),
            ("landmarks", "starlet-motel-l304"),
            ("businesses", "delights-nightclub-002"),
            ("shops", "pawn-gun-port-gellhorn-ammu-nation-002"),
        })

    def test_only_mission_route_has_spoilers(self):
        append_interior_notes(self.records, self.base)
        locked = [s for x in self.records.values() for s in x["sections"] if s.get("spoiler")]
        self.assertEqual([x["title"] for x in locked], [
            "Follow the marked route during Discharge Time",
            "Follow the reception route during Day Release",
            "Use the reception map during Overnight Charges",
        ])
        galina = self.records[("landmarks", "galina-ballet-opera-house-l186")]
        last = galina["sections"][-1]
        self.assertIn("does not verify", last["blocks"][0]["text"])
        self.assertEqual(last["blocks"][0]["claim_source"]["status"], "community")

    def test_club_pin_and_landmark_remain_distinct(self):
        club = ("businesses", "nine1nine-nightclub-001")
        landmark = ("landmarks", "nine1nine-l190")
        separate = {"name": "NINE1NINE", "sections": [{"title": "Landmark only"}], "sources": []}
        self.base.append({"category": landmark[0], "slug": landmark[1],
                          "name": "NINE1NINE", "map": {"pin": "place-L190"}})
        self.records[landmark] = deepcopy(separate)
        broken = deepcopy(self.base)
        next(x for x in broken if x["slug"] == club[1])["map"]["pin"] = "place-L190"
        self.assertNotIn(club, append_interior_notes(self.records, broken))
        self.assertIn(club, append_interior_notes(self.records, self.base))
        entrance, mission, plan, venue = self.records[club]["sections"][1:]
        self.assertFalse(plan["spoiler"])
        self.assertEqual(len(plan["blocks"]), 1)
        self.assertIn("not a way to confirm", plan["blocks"][0]["text"])
        source = plan["blocks"][0]["claim_source"]
        self.assertEqual((source["status"], source["checked"]), ("community", "2026-12-16"))
        self.assertEqual(source["url"], "https://vice.city/interiors/nine1nine/")
        self.assertFalse(entrance["spoiler"])
        self.assertEqual(entrance["blocks"][1]["items"][0]["map_pin"], "nightclub-001")
        self.assertTrue(mission["spoiler"])
        self.assertFalse(venue["spoiler"])
        self.assertEqual(len(venue["blocks"]), 1)
        self.assertIn("6 November to 6 December 2026", venue["blocks"][0]["text"])
        self.assertIn("does not establish", venue["blocks"][0]["text"])
        self.assertEqual(venue["blocks"][0]["claim_source"]["url"],
                         "https://www.11miami.com/news-press/e11even-miami-brings-vice-citys-nine1nine-nightclub-to-life")
        self.assertEqual(entrance["blocks"][0]["claim_source"]["checked"], "2026-12-16")
        self.assertEqual(self.records[landmark], separate)

    def test_three_port_gellhorn_entities_use_their_own_pins_and_sources(self):
        identities = {
            ("landmarks", "starlet-motel-l304"): ("place-L304", ["community", "observed"]),
            ("businesses", "delights-nightclub-002"): ("nightclub-002", ["official", "community"]),
            ("shops", "pawn-gun-port-gellhorn-ammu-nation-002"): ("ammu-nation-002", ["community"]),
        }
        wrong_pins = {"place-L304": "nightclub-002", "nightclub-002": "pool-005",
                      "ammu-nation-002": "ammu-nation-016"}
        wrong = deepcopy(self.base)
        for e in wrong:
            e["map"]["pin"] = wrong_pins.get(e["map"]["pin"], e["map"]["pin"])
        self.assertFalse(append_interior_notes(self.records, wrong).intersection(identities))
        self.assertEqual(append_interior_notes(self.records, self.base), set(identities))
        for key, (pin, statuses) in identities.items():
            sections = self.records[key]["sections"][1:]
            self.assertEqual([s["blocks"][0]["claim_source"]["status"] for s in sections], statuses)
            self.assertEqual(set(s["blocks"][0]["claim_source"]["checked"] for s in sections), {"2026-12-16"})
            self.assertFalse(sections[0]["spoiler"])
        delights = self.records[("businesses", "delights-nightclub-002")]["sections"][1:]
        self.assertEqual([s["blocks"][1]["items"][0]["map_pin"] for s in delights],
                         ["nightclub-002", "pool-005"])
