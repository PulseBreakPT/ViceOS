from copy import deepcopy
import unittest

import catalog
import records
from meteorite_field_editorial import PINS, apply_meteorite_field_panels, append_meteorite_connections


class MeteoriteFieldEditorial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.pins, _, _ = catalog.base_entities(include_legacy=False)

    def test_exact_map_identity_and_two_existing_edits(self):
        pins = deepcopy(self.pins)
        before = {p["id"]: p for p in deepcopy(pins)}
        self.assertEqual(len([p for p in pins if p["kind"] == "meteorite"]), 327)
        self.assertEqual(apply_meteorite_field_panels(pins), set(PINS))
        self.assertEqual({p["id"] for p in pins if p != before[p["id"]]}, set(PINS))
        for p in pins:
            if p["id"] in PINS:
                self.assertEqual(p["reference_source"]["url"], PINS[p["id"]][3]["url"])
                self.assertEqual({k:v for k,v in p.items() if k not in {"description", "reference_source"}},
                                 {k:v for k,v in before[p["id"]].items() if k != "description"})
        self.assertEqual(apply_meteorite_field_panels(pins), set())
        blanks = {p["id"] for p in pins if p["kind"] == "meteorite" and not p.get("description")}
        self.assertEqual(blanks, {"meteorite-126", "meteorite-131"})

    def test_newer_note_is_not_erased(self):
        pins = deepcopy(self.pins)
        second = next(p for p in pins if p["id"] == "meteorite-021")
        second["description"] = "Already added a separately checked approach."
        before = deepcopy(pins)
        with self.assertRaises(ValueError):
            apply_meteorite_field_panels(pins)
        self.assertEqual(pins, before)

    def test_original_dossier_and_provenance(self):
        entry = records.load()[("collectibles", "meteorite")]
        self.assertEqual(entry["source"]["name"], "Open GTA 6 Map · meteorite layer")
        self.assertEqual(entry["slug"], "meteorite")
        self.assertFalse(any(b["t"] in {"groups", "table"}
                             for section in entry["sections"] for b in section["blocks"]))
        self.assertTrue(all(b["claim_source"]["url"].startswith("https://")
                            for section in entry["sections"] for b in section["blocks"]))
        self.assertIn("no standalone meteorite quota", str(entry))
        self.assertNotIn("315-marker", str(entry))

    def test_cross_references_preserve_existing_sections(self):
        prior = {"title": "Original", "blocks": [{"t": "p", "text": "Preserve established facts."}]}
        docs = {"characters/kenton-rees": {"name": "Kenton Rees", "sections": [deepcopy(prior)]},
                "collectibles/underwater": {"name": "Underwater discoveries", "sections": [deepcopy(prior)]}}
        self.assertEqual(append_meteorite_connections(docs), 2)
        for doc in docs.values():
            self.assertEqual(doc["sections"][0], prior)
            self.assertEqual(doc["sections"][1]["blocks"][0]["claim_source"]["status"], "observed")
            self.assertTrue(doc["sources"])
        self.assertEqual(append_meteorite_connections(docs), 0)
