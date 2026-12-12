from copy import deepcopy
import unittest

import catalog
from fishing_evidence import MAP_KEYS, DOSSIERS, apply_fishing_evidence, append_fishing_evidence, reviewed


class FishingEvidenceTests(unittest.TestCase):
    def test_exact_pins_with_older_description_preserved(self):
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        old = deepcopy(pins)
        with self.assertRaises(ValueError):
            apply_fishing_evidence(pins, reviewed()["pins"][:-1])
        self.assertEqual(pins, old)
        self.assertEqual(apply_fishing_evidence(pins), MAP_KEYS)
        self.assertFalse(apply_fishing_evidence(pins))
        for prev, current in zip(old, pins):
            if prev["id"] not in MAP_KEYS:
                self.assertEqual(prev, current)
            else:
                self.assertTrue(current["description"].startswith(prev["description"]))
                self.assertEqual({k:v for k,v in current.items() if k not in {"description","reference_source"}},
                                 {k:v for k,v in prev.items() if k not in {"description","reference_source"}})

    def test_append_sections_and_keep_existing_sources(self):
        original = {"sections": [{"title":"Previously", "blocks": []}], "sources":[{"url":"https://example.com"}]}
        records = {key: deepcopy(original) for key in DOSSIERS}
        self.assertEqual(append_fishing_evidence(records), DOSSIERS)
        self.assertFalse(append_fishing_evidence(records))
        for key in DOSSIERS:
            self.assertEqual(records[key]["sections"][0], original["sections"][0])
            self.assertEqual(records[key]["sources"][0], original["sources"][0])


    def test_cal_challenges_live_on_independent_fishing_activity(self):
        import records
        base, _, _, _ = catalog.base_entities(include_legacy=False)
        docs = records.load(base)
        fishing = docs[("activities", "fishing")]
        self.assertIn("powerpyx.com", fishing["source"]["url"])
        self.assertTrue(any(x["category"] == "activities" and x["slug"] == "fishing" for x in base))
        sections = {s["title"]: s for s in fishing["sections"]}
        for title in ("For a species study", "For catch-based progress"):
            self.assertIn(title, sections)
        chain = sections["Cal’s later fishing challenges"]
        prize = sections["The full series has a separate vehicle reward"]
        self.assertFalse(chain.get("spoiler", False))
        self.assertTrue(prize["spoiler"])
        self.assertEqual(len(chain["blocks"][1]["items"]), 4)
        self.assertEqual(prize["blocks"][1]["items"][0]["ref"], ["vehicles", "blazin-phoenix"])
