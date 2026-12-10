import copy
import unittest

import catalog


class TestClothingDisplayDossiers(unittest.TestCase):
    def test_existing_clothing_only_and_idempotent(self):
        from clothing_display import restore
        base, _, _, _ = catalog.base_entities(include_legacy=False)
        out = {("clothing", "nola-capri-clothing-033"): {"summary": "Existing editorial"}}
        keys = restore(out, base)
        self.assertEqual(len(keys), 12)
        self.assertEqual(out[("clothing", "nola-capri-clothing-033")], {"summary": "Existing editorial"})
        self.assertEqual(len(out), 12)
        first = copy.deepcopy(out)
        restore(out, base)
        self.assertEqual(out, first)
        with self.assertRaises(ValueError):
            restore({}, [])

    def test_outfit_pickups_keep_their_original_map_ids(self):
        base, _, _, _ = catalog.base_entities(include_legacy=False)
        rows = {r["slug"]: r for r in base if r["category"] == "clothing"}
        for slug, pin in (("donnie-s-aviators-clothing-077", "clothing-077"),
                          ("snakeskin-bucket-hat-clothing-079", "clothing-079")):
            self.assertEqual(rows[slug]["facets"]["type"], "Outfit pickup")
            self.assertEqual(rows[slug]["map"]["pin"], pin)
