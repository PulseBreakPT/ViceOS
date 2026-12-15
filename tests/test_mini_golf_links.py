import unittest

import catalog
from challenge_field_guides import stage_challenge_guides
from playable_sports_notes import NOTES, append_sports_notes


class MiniGolfLinksTests(unittest.TestCase):
    def test_completion_and_challenge_links_use_existing_activity_pins(self):
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        map_by_id = {pin["id"]: pin for pin in pins}
        dossiers = {
            key: {"name": name, "sections": []}
            for key, (name, *_) in NOTES.items()
        }
        append_sports_notes(dossiers)
        dossiers = {tuple(key.split("/", 1)): value for key, value in dossiers.items()}
        from challenge_field_guides import REFS
        for category, slug, _ in REFS.values():
            dossiers.setdefault((category, slug), {"sections": []})
        stage_challenge_guides(dossiers)
        targets = {
            ("guides", "completion-reference-mini-golf"): ["mini-golf-003", "mini-golf-002", "mini-golf-001"],
            **{
                ("challenges", slug): ["mini-golf-003", "mini-golf-002"]
                for slug in ("golf-rookie", "golf-pro", "double-hole-in-one")
            },
        }
        for key, expected in targets.items():
            blocks = [block for section in dossiers[key]["sections"] for block in section["blocks"]
                      if block["t"] == "list" and any("map_pin" in item for item in block["items"])]
            self.assertEqual(len(blocks), 1, key)
            self.assertIs(blocks[0]["track"], False)
            self.assertEqual([item["map_pin"] for item in blocks[0]["items"]], expected)
            for item in blocks[0]["items"]:
                pin = map_by_id[item["map_pin"]]
                self.assertEqual((pin["kind"], pin["type"], pin["name"]), ("arcade", "Mini golf", item["title"]))
        self.assertNotEqual(map_by_id["golf-002"]["x"], map_by_id["mini-golf-003"]["x"])
