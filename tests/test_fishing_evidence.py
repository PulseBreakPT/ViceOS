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

    def test_gar_roster_note_does_not_change_map_identity_or_reuse_sources(self):
        from fishing_evidence import GAR_ROSTER
        gar_key = "animals/florida-gar-fish"
        marker_source = {"name": "Open GTA 6 Map", "url": "https://github.com/fbritoferreira/gta6"}
        original = {"name": "Florida Gar", "slug": "florida-gar-fish", "source": marker_source,
                    "sections": [{"title": "Catalogue reference", "blocks": []}], "sources": [marker_source]}
        docs = {key: deepcopy(original) for key in DOSSIERS}
        append_fishing_evidence(docs)
        gar = docs[gar_key]
        self.assertEqual({k:v for k,v in gar.items() if k not in {"sections", "sources"}},
                         {k:v for k,v in original.items() if k not in {"sections", "sources"}})
        self.assertEqual(gar["sections"][:-1], original["sections"])
        self.assertEqual(gar["sources"][:-1], original["sources"])
        block = gar["sections"][-1]["blocks"][0]
        self.assertIn("Leonida Gar", block["text"])
        self.assertIn("does not verify a catch at this waypoint", block["text"])
        self.assertEqual(block["claim_source"]["url"], GAR_ROSTER)
        self.assertFalse(gar["sections"][-1]["spoiler"])
        self.assertEqual([s["url"] for s in gar["sources"]].count(GAR_ROSTER), 1)
        self.assertFalse(append_fishing_evidence(docs))

    def test_gar_roster_source_cannot_be_substituted_and_failures_are_atomic(self):
        gar_key = "animals/florida-gar-fish"
        original = {key: {"sections": [], "sources": []} for key in DOSSIERS}
        for key, wrong_source in ((gar_key, "open"), ("activities/fishing", "gar-roster")):
            with self.subTest(key=key):
                rows = deepcopy(reviewed()["essays"])
                next(row for row in rows if row["id"] == key)["evidence"] = wrong_source
                docs = deepcopy(original)
                with self.assertRaises(ValueError):
                    append_fishing_evidence(docs, rows)
                self.assertEqual(docs, original)

    def test_record_targets_are_dossier_specific_and_link_to_own_chapters(self):
        from fishing_evidence import CAL_RECORDS
        thresholds = {"animals/channel-catfish-fish": "6 lb 2 oz",
                      "animals/permit-fish": "20 lb 2 oz",
                      "animals/cobia-fish": "21 lb 1 oz"}
        self.assertEqual(set(CAL_RECORDS), set(thresholds))
        docs = {key: {"sections": [], "sources": []} for key in DOSSIERS}
        append_fishing_evidence(docs)
        for key, threshold in thresholds.items():
            section = docs[key]["sections"][-1]
            block = section["blocks"][0]
            self.assertIn(threshold, block["text"])
            self.assertIn("circle", block["text"])
            self.assertIn("reward spoilers", block["claim_source"]["name"])
            self.assertTrue(block["claim_source"]["url"].endswith(f"&t={CAL_RECORDS[key]}s"))
            self.assertFalse(section["spoiler"])
        self.assertFalse(append_fishing_evidence(docs))

    def test_record_sources_cannot_be_substituted_and_failures_are_atomic(self):
        original = {key: {"sections": [], "sources": []} for key in DOSSIERS}
        for key, evidence in (("animals/cobia-fish", "open"),
                              ("animals/florida-gar-fish", "cal-record")):
            rows = deepcopy(reviewed()["essays"])
            next(row for row in rows if row["id"] == key)["evidence"] = evidence
            docs = deepcopy(original)
            with self.assertRaises(ValueError):
                append_fishing_evidence(docs, rows)
            self.assertEqual(docs, original)
