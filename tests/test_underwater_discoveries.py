"""One identity per dive; never make up a pin or change saved progress."""

from copy import deepcopy
import unittest

import catalog
from underwater_discoveries import AQUATIC, LEGACY_LEVIATHAN, add_dive_sections, prepare_dives, rows


class UnderwaterDiscoveriesTests(unittest.TestCase):
    def test_existing_points_only(self):
        _, old, _, _ = catalog.base_entities(include_legacy=False)
        new = deepcopy(old)
        aliases = prepare_dives(new)
        self.assertEqual(len(aliases), 8)
        self.assertEqual(len([p for p in new if p["kind"] == "underwater"]) + len(aliases), 33)
        self.assertEqual([p["id"] for p in old], [p["id"] for p in new])
        self.assertEqual([p["id"] for p in new if p.get("discovery")],
                         [p["id"] for p in old if p["id"] in aliases or p["id"] == LEGACY_LEVIATHAN])
        self.assertEqual(sum(a.get("description") != b.get("description") for a, b in zip(old, new)), 4)
        for previous, candidate in zip(old, new):
            self.assertEqual(tuple(previous[k] for k in ("kind","x","y","name")),
                             tuple(candidate[k] for k in ("kind","x","y","name")))
        broken = deepcopy(rows())
        broken[9]["local_name"] = "Unrelated wreck"
        with self.assertRaises(ValueError):
            prepare_dives(new, broken)

    def test_existing_freighter_shared_across_layers(self):
        source = rows()
        dossiers = {r["dossier"]: {"name": r["local_name"], "sections": []}
                    for r in source if "dossier" in r}
        dossiers["collectibles/underwater"] = {"sections": []}
        dossiers["secrets/leviathan-bones-easter-egg-113"] = {"sections": []}
        add_dive_sections(dossiers)
        rows_in_guide = dossiers["collectibles/underwater"]["sections"][-1]["blocks"][-1]
        self.assertFalse(rows_in_guide["track"])
        self.assertEqual(len(rows_in_guide["items"]), 33)
        freighter = rows_in_guide["items"][15]
        self.assertEqual(freighter["title"], "Freighter Wreck")
        key = "secrets/sunken-cargo-ship-easter-egg-053"
        self.assertEqual(freighter["ref"], key.split("/"))
        self.assertIn("Approach waypoint", freighter["text"])
        self.assertEqual(dossiers[key]["sections"][0]["title"], "Underwater discovery")
        row = source[15]
        self.assertEqual(row["pin"], "easter-egg-053")
        self.assertNotIn("meteorite-113", {r["pin"] for r in source})
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        old = next(p for p in pins if p["id"] == row["pin"])
        self.assertEqual((old["x"], old["y"]), (474.0625, 700.6875))
        self.assertEqual(prepare_dives(pins)[row["pin"]], {"layer": "underwater", "name": "Freighter Wreck"})

    def test_aquatic_bones_only_northern_pin_is_a_discovery(self):
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        anchors = {p["id"]:p for p in pins}
        aliases = prepare_dives(pins)
        self.assertEqual(aliases[AQUATIC], {"layer": "underwater", "name": "Aquatic Bones"})
        self.assertNotIn(LEGACY_LEVIATHAN, aliases)
        self.assertEqual((anchors[AQUATIC]["x"], anchors[AQUATIC]["y"]), (278.4375, 603.5))
        self.assertEqual((anchors[LEGACY_LEVIATHAN]["x"], anchors[LEGACY_LEVIATHAN]["y"]), (288.25, 609.6875))
        self.assertIn("northwest", anchors[LEGACY_LEVIATHAN]["discovery"]["name"])
        self.assertEqual(rows()[27]["map_image"], 55)


class DiveEquipmentAdvice(unittest.TestCase):
    def test_equipment_steps_and_patch_claim_remain_separate(self):
        from pathlib import Path
        import json

        path = Path(__file__).resolve().parents[1] / "backend/content/records/collectibles/underwater.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        section = next(s for s in record["sections"] if s["title"] == "Check the kit before a long dive")
        self.assertFalse(section["spoiler"])
        gear, fix = section["blocks"]
        self.assertIn("mask and tank", gear["text"])
        self.assertEqual(gear["claim_source"]["status"], "reported")
        self.assertIn("November 30", fix["text"])
        self.assertIn("does not establish a universal dive duration", fix["text"])
        self.assertEqual(fix["claim_source"]["status"], "official")
        self.assertTrue(all(b["claim_source"] in record["sources"] for b in (gear, fix)))
