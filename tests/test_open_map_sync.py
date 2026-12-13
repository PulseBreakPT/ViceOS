import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from sync_open_map import plan
from open_map_sync import apply, real_world

def pin(id_, name, x=10, **extra):
    return dict(id=id_, name=name, x=x, y=20, kind="shop", **extra)

def snapshot(rows):
    return {"locations": rows, "places": [], "categories": {"kinds": [{"key":"shop"}, {"key":"other"}]}}

class OpenMapSyncTests(unittest.TestCase):
    def test_preserve_id_and_add_without_media(self):
        old = snapshot([pin("old", "Shop")])
        new = snapshot([pin("new", "Shop"), pin("second", "New shop", 50, screenshot="screenshots/a.webp")])
        result = plan(old, new, "a"*40)
        self.assertEqual(result["aliases"], {"new":"old"})
        merged = apply(old, result)
        self.assertEqual([x["id"] for x in merged["locations"]], ["old", "second"])
        self.assertNotIn("screenshot", merged["locations"][1])
        self.assertEqual(merged["locations"][0]["upstream_ids"], ["new"])
        self.assertEqual(plan(old, new, "a"*40, result)["locations"], result["locations"])

    def test_uncertain_rename_is_held(self):
        old = snapshot([pin("old", "Former")])
        new = snapshot([pin("new", "Different"), pin("second", "Far", 50)])
        result = plan(old, new, "a"*40)
        self.assertEqual(result["review"], [{"id":"new", "candidates":["old"]}])
        self.assertEqual(len(result["locations"]), 1)

    def test_duplicate_and_invalid_coordinates(self):
        old = snapshot([pin("old", "Shop")])
        for rows in ([pin("x","A"), pin("x","B")], [pin("x","A", float("nan"))]):
            with self.assertRaises(ValueError):
                plan(old, snapshot(rows), "a"*40)

    def test_real_world_links(self):
        row = pin("L1", "Game", real_life="Miami & Beach", real_life_lat=25.5, real_life_lng=-80.1)
        self.assertIn("25.5%2C-80.1", real_world(row)["url"])
        self.assertIn("pano=abc", real_world(dict(row, real_life_street_view_pano="abc"))["url"])
        self.assertIsNone(real_world(dict(row, id="L304")))
        self.assertIsNone(real_world(pin("x","No match")))
