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
    def test_overlay_preserves_reviewed_clothing_source_identity(self):
        from catalog import base_entities
        from clothing_display import restore

        base, pins, *_ = base_entities(include_legacy=False)
        records = {}
        restored = restore(records, base)
        self.assertIn("aline-s-thrift-store-clothing-068", restored)
        self.assertIn(("clothing", "donnie-s-aviators-clothing-077"), records)
        entry = next(row for row in base if row["slug"] == "aline-s-thrift-store-clothing-068")
        pin = next(row for row in pins if row["id"] == entry["map"]["pin"])
        cc_by = "https://creativecommons.org/licenses/by/4.0/"
        self.assertEqual(entry["map"]["attribution"]["licence_url"], cc_by)
        self.assertEqual(pin["attribution"]["licence_url"], cc_by)
        self.assertNotIn("licence_url", entry["source"])
        self.assertEqual(pin["source"], entry["source"])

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

    def test_review_new_flight_identities_without_changing_reviewed_pins(self):
        old = snapshot([{**pin("parachuting-035", "Reviewed pickup"), "kind": "basejump",
                         "type": "Parachuting"}])
        old["categories"]["kinds"] += [{"key": k} for k in ("basejump", "knife", "parachute")]
        incoming = [
            {**pin(f"parachuting-{i:03}", f"Unreviewed pickup {i}", x=i), "kind": "basejump",
             "type": "Parachuting"}
            for i in range(36, 40)
        ]
        incoming += [
            {**pin("new-knife-flight", "Unreviewed flight", x=50), "kind": "knife"},
            {**pin("new-parachute-kind", "Unreviewed parachute", x=51), "kind": "parachute"},
        ]
        new = {**old, "locations": [*old["locations"], *incoming, pin("new-shop", "New shop", x=60)]}
        reviewed = plan(old, new, "c"*40)
        self.assertEqual([r["id"] for r in reviewed["review"]], [r["id"] for r in incoming])
        self.assertTrue(all(r["reason"] == "flight inventory review" for r in reviewed["review"]))
        self.assertEqual(apply(old, reviewed)["locations"], [*old["locations"], new["locations"][-1]])
        self.assertEqual(plan(old, new, "d"*40, reviewed)["review"], reviewed["review"])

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

    def test_retired_clothing_pickups_move_only_the_map_marker(self):
        from catalog import base_entities, load

        entries, pins, kinds, *_ = base_entities(include_legacy=False)
        old = {row["id"]: row for row in load("ogm_locations.json")}
        actual = {pin["id"]: pin for pin in pins}
        ids = {f"clothing-{i:03}" for i in range(71, 85)}
        self.assertEqual(len(actual), len(pins))
        for id_ in ids:
            pin, orig = actual[id_], old[id_]
            self.assertEqual((pin["kind"],pin["type"]), ("x-clothing-pickups","Clothing Pickups"))
            self.assertEqual([pin[k] for k in ("name","x","y")], [orig[k] for k in ("name","x","y")])
            self.assertEqual(pin["source"]["licence"],"CC BY 4.0")
            matches = [e for e in entries if e.get("map",{}).get("pin") == id_]
            self.assertEqual([e["category"] for e in matches],["clothing"])
            self.assertNotIn(f"clothing-pickups-{9000+int(id_[-3:])}",actual)
        self.assertEqual(actual["clothing-070"]["kind"], "shop")
        for group in ("shop","x-clothing-pickups"):
            self.assertEqual(next(k["count"] for k in kinds if k["key"]==group),
                             sum(p["kind"]==group for p in pins))

class OpenMapWorkflowBoundaryTests(unittest.TestCase):
    def test_scheduled_review_uses_read_only_deduplicated_artifacts(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/open-map-sync.yml").read_text(encoding="utf-8")
        self.assertIn("cron: '7,37 * * * *'", workflow)
        self.assertIn("permissions:\n  contents: read\n  actions: read\n", workflow)
        self.assertIn("persist-credentials: false", workflow)
        self.assertNotIn("pull-requests: write", workflow)
        self.assertNotIn("contents: write", workflow)
        self.assertNotIn("git push", workflow)
        self.assertNotIn("gh pr", workflow)
        self.assertLess(workflow.index("check_display_candidate.py"), workflow.index("gh api --method GET"))
        self.assertIn('HEAD:backend/data/open_map_sync.json', workflow)
        self.assertIn('select(.expired == false)', workflow)
        self.assertIn('if-no-files-found: error', workflow)
        self.assertIn('overlay-git-blob.txt', workflow)

