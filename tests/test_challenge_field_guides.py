import copy
import json
from pathlib import Path
import unittest

from challenge_field_guides import DATA, REFS, stage_challenge_guides


class ChallengeFieldGuides(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(DATA.read_text(encoding="utf-8"))
        self.local = {(category, slug): {} for category, slug, _ in REFS.values()}
        self.local["challenges", "basketball-pro"] = {"original": True}

    def test_existing_identities_and_source_scope(self):
        # The source snapshot is checked only in this test, never copied into Pages.
        upstream = json.loads((DATA.parent / "gtatown_challenges.json").read_text())
        identities = {("challenges", row["slug"]) for row in upstream["entries"]}
        originals = copy.deepcopy(self.local)
        new = stage_challenge_guides(self.local)
        self.assertEqual(len(new), 50)
        self.assertLessEqual(new, identities)
        self.assertEqual({key: self.local[key] for key in originals}, originals)
        for key in new:
            record = self.local[key]
            self.assertNotIn("entity", record)
            self.assertNotIn("summary", record)
            self.assertNotIn("requirements", record)
            self.assertTrue(record["source"]["url"].startswith("https://www.powerpyx.com/"))
            self.assertTrue(all(b.get("track") is False for s in record["sections"]
                                for b in s["blocks"] if b["t"] == "list"))
        self.assertFalse(self.local["challenges", "balanced-workout"]["sections"][0]["spoiler"])

    def test_duplicate_rows_never_partially_stage(self):
        original = copy.deepcopy(self.local)
        with self.assertRaises(ValueError):
            stage_challenge_guides(self.local, self.rows + self.rows[-1:])
        self.assertEqual(self.local, original)

    def test_rooftop_sections_keep_original_guidance_and_distinct_goals(self):
        from challenge_field_guides import ROOFTOP_GUIDES

        stage_challenge_guides(self.local)
        sky = self.local["challenges", "skyscrapers"]
        fly = self.local["challenges", "helipad-flyovers"]
        self.assertEqual(sky["sections"][0]["title"], "Reach the top, not just the roof")
        self.assertEqual(fly["sections"][0]["title"], "Read the challenge counter, not the map total")
        self.assertEqual(len(sky["sections"][1]["blocks"][0]["items"]), 5)
        for slug, record in (("skyscrapers", sky), ("helipad-flyovers", fly)):
            self.assertEqual(record["sources"][1:], ROOFTOP_GUIDES[slug]["sources"])
            self.assertTrue(all(not s["spoiler"] for s in record["sections"]))


    def test_sport_updates_preserve_earlier_guidance(self):
        from challenge_field_guides import SPORT_GUIDES

        stage_challenge_guides(self.local)
        self.assertEqual(set(SPORT_GUIDES), {"golf-rookie", "pool-streak", "8-ball-break", "basketball-streak", "basketball-tour", "triple-bank"})
        for slug, extension in SPORT_GUIDES.items():
            record = self.local["challenges", slug]
            self.assertEqual(len(record["sections"]), 2)
            self.assertEqual(record["sections"][1:], extension["sections"])
            if extension["sources"]:
                self.assertEqual(record["sources"][-len(extension["sources"]):], extension["sources"])
            self.assertEqual(len(record["sources"]), len({s["url"] for s in record["sources"]}))
            self.assertFalse(record["sections"][1]["spoiler"])
            self.assertIn(record["sections"][1]["blocks"][0]["claim_source"], record["sources"])
        self.assertIn("below 30 minutes", self.local["challenges", "golf-rookie"]["sections"][1]["blocks"][0]["text"])
        self.assertIn("if Delights is open", self.local["challenges", "pool-streak"]["sections"][1]["blocks"][0]["text"])
        self.assertIn("second ball", self.local["challenges", "8-ball-break"]["sections"][1]["blocks"][0]["text"])
        self.assertIn("return the cue to its rack", self.local["challenges", "8-ball-break"]["sections"][0]["blocks"][0]["text"])
        self.assertIn("pink band", self.local["challenges", "basketball-streak"]["sections"][1]["blocks"][0]["text"])
        self.assertIn("before the match ends", self.local["challenges", "triple-bank"]["sections"][1]["blocks"][0]["text"])


class PoolOpponentMapLinks(unittest.TestCase):
    def test_links_resolve_only_to_the_existing_opponent_markers(self):
        import catalog
        from challenge_field_guides import SPORT_GUIDES

        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        named = {p["id"]: p["name"] for p in pins}
        section, = SPORT_GUIDES["pool-streak"]["sections"]
        links = section["blocks"][-1]
        self.assertFalse(section["spoiler"])
        self.assertFalse(links["track"])
        self.assertEqual([(i["map_pin"], named[i["map_pin"]]) for i in links["items"]], [
            ("pool-005", "Opponent Pool - Delights"),
            ("pool-006", "Opponent Pool - Kowaachobee"),
            ("pool-004", "Opponent Pool - The Thirsty Wolf"),
            ("pool-014", "Opponent Pool - Skeeter's Bar"),
        ])
        self.assertIn("not two opponents", section["blocks"][-2]["text"])


class BasketballMapLinks(unittest.TestCase):
    def test_tour_and_rookie_use_existing_distinct_hoops(self):
        import catalog
        from challenge_field_guides import SPORT_GUIDES

        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        named = {p["id"]: p["name"] for p in pins if p["kind"] == "hoop"}
        section, = SPORT_GUIDES["basketball-tour"]["sections"]
        links = section["blocks"][-1]
        self.assertFalse(section["spoiler"])
        self.assertFalse(links["track"])
        self.assertEqual([named[i["map_pin"]].split(" - ")[-1] for i in links["items"]], [
            "Mariana County", "Vice-Dale County", "Leonard County", "Kelly County", "Lummox County",
        ])
        rookie = DATA.parent.parent / "content/records/challenges/basketball-rookie.json"
        record = json.loads(rookie.read_text(encoding="utf-8"))
        port = next(s for s in record["sections"] if s["title"] == "Three baskets at one stop")
        block = port["blocks"][-1]
        self.assertFalse(block["track"])
        self.assertEqual([i["map_pin"] for i in block["items"]], [
            "basketball-010", "basketball-013", "basketball-014", "basketball-015",
        ])
        self.assertTrue(all(named[i["map_pin"]].endswith(" - Kelly County") for i in block["items"]))
