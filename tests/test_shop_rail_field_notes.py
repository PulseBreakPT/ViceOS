from copy import deepcopy
import unittest

import catalog
from shop_rail_field_notes import SND, apply_field_panels, append_field_articles, read_notes


class ShopRailFieldNotesTests(unittest.TestCase):
    def test_existing_positions_and_exact_name_correction(self):
        _, old, _, _ = catalog.base_entities(include_legacy=False)
        new = deepcopy(old)
        entries = read_notes()["pins"]
        changed = apply_field_panels(new)
        self.assertEqual(changed, {r["id"] for r in entries})
        self.assertFalse(apply_field_panels(new))
        labels = [a["id"] for a,b in zip(old,new,strict=True) if a["name"] != b["name"]]
        self.assertEqual(labels, [SND])
        for a,b in zip(old,new,strict=True):
            self.assertEqual([a[k] for k in ("id","kind","x","y")], [b[k] for k in ("id","kind","x","y")])
            if a["id"] not in changed:
                self.assertEqual(a,b)

    def test_invalid_last_panel_leaves_all_unchanged(self):
        _, old, _, _ = catalog.base_entities(include_legacy=False)
        new = deepcopy(old)
        entries = read_notes()["pins"]
        entries[-1]["previous"] = "Already authored"
        with self.assertRaises(ValueError):
            apply_field_panels(new, entries)
        self.assertEqual(new, old)

    def test_only_exact_existing_article_keys_are_enriched(self):
        entries = read_notes()["articles"]
        old_section = {"title":"Original", "blocks":[]}
        d = {r["key"]:{"name":r["name"],"sections":[deepcopy(old_section)],"sources":[]} for r in entries}
        self.assertEqual(append_field_articles(d), {r["key"] for r in entries})
        self.assertFalse(append_field_articles(d))
        for r in entries:
            x=d[r["key"]]
            self.assertEqual(x["sections"][0],old_section)
            self.assertFalse(x["sections"][-1]["spoiler"])
            self.assertTrue(x["sources"][-1]["url"].startswith("https://"))
