import unittest

import catalog
import records
import sitemap


class TestTargetDeckEditorial(unittest.TestCase):
    def test_exact_series_is_reachable_without_extra_map_pins(self):
        entities, pins, kinds, off = catalog.base_entities(include_legacy=False)
        docs = records.load(entities)
        roster = [row for (kind, slug), row in docs.items()
                  if kind == "activities" and slug.startswith("bret-target-deck-")]
        self.assertEqual(len(roster), 15)
        self.assertEqual(len({r["name"] for r in roster}), 15)
        self.assertEqual(len({r["source"]["url"] for r in roster}), 15)
        self.assertEqual(len({r["sections"][0]["blocks"][0]["text"] for r in roster}), 15)
        self.assertTrue(all(r["source"]["status"] == "reported" and "#" in r["source"]["url"] for r in roster))
        self.assertTrue(all(not r.get("gallery") for r in roster))
        hunting = docs[("activities", "hunting")]
        index = hunting["sections"][-1]["blocks"][0]["items"]
        self.assertEqual([row["text"] for row in index], [f"Deck {i} of 15" for i in range(1,16)])
        self.assertEqual({tuple(row["ref"]) for row in index}, {("activities", r["slug"]) for r in roster})
        entities, _, meta, _ = catalog.assemble(entities, pins, kinds, off, docs)
        routes = sitemap.build(entities, set(), reviewed_records=docs)["routes"]
        paths = {e["slug"]: sitemap.entity_path(e, routes) for e in entities if e["category"] == "activities"}
        self.assertTrue(all(paths[r["slug"]] == "/activities/" + r["slug"] for r in roster))
        self.assertEqual(meta["pins"], len(pins))
        for index, row in enumerate(hunting["sections"][-1]["blocks"][0]["items"]):
            story = docs[tuple(row["ref"])]
            navigation = story["sections"][-1]["blocks"][0]
            self.assertIs(navigation["track"], False)
            destinations = [tuple(item["ref"]) for item in navigation["items"]]
            self.assertEqual(destinations[0], ("activities", "hunting"))
            self.assertEqual(destinations[1:], [tuple(i["ref"]) for i in hunting["sections"][-1]["blocks"][0]["items"][max(0,index-1):index+2] if i != row])
