from copy import deepcopy
import unittest

import catalog
from civic_field_editorial import ARTICLES, apply_civic_panels, append_civic_articles, rows


class CivicFieldEditorial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.pins, _, _ = catalog.build()

    def test_existing_pins_only_and_idempotent(self):
        pins = deepcopy(self.pins)
        targets = {r["id"] for r in rows()}
        self.assertEqual(len(targets), 22)
        before = {p["id"]: p for p in deepcopy(pins)}
        self.assertEqual(apply_civic_panels(pins), targets)
        changes = {p["id"] for p in pins if p != before[p["id"]]}
        self.assertEqual(changes, targets)
        for pin in pins:
            if pin["id"] in changes:
                self.assertEqual({k: v for k, v in pin.items() if k not in ("description", "reference_source")},
                                 {k: v for k, v in before[pin["id"]].items() if k != "description"})
                self.assertTrue(pin["reference_source"]["url"].endswith(".webp"))
        self.assertEqual(apply_civic_panels(pins), set())

    def test_wrong_name_wrong_kind_and_wrong_frame_are_transactional(self):
        a, b = rows()[:2]
        pins = [deepcopy(p) for p in self.pins if p["id"] in {a["id"], b["id"]}]
        before = deepcopy(pins)
        for changes in ({"name": a["name"]}, {"frame": a["frame"]}, {"kind": "shop"}):
            with self.assertRaises(ValueError):
                apply_civic_panels(pins, [a, {**b, **changes}])
            self.assertEqual(pins, before)

    def test_existing_written_content_stays_in_place(self):
        original = {"t": "p", "text": "Original record."}
        prior = {"title": "Original", "blocks": [original]}
        docs = {k: {"name": v[0], "sections": [deepcopy(prior)], "sources": []}
                for k, v in ARTICLES.items()}
        self.assertEqual(append_civic_articles(docs), 2)
        for doc in docs.values():
            self.assertEqual(doc["sections"][0], prior)
            self.assertEqual(doc["sections"][1]["blocks"][0]["claim_source"]["status"], "observed")
            self.assertTrue(doc["sources"])
        self.assertEqual(append_civic_articles(docs), 0)

    def test_health_guide_points_to_existing_medical_pins(self):
        from pathlib import Path
        import json
        p = Path(__file__).resolve().parents[1] / "backend/content/pages/guides-health.json"
        doc = json.loads(p.read_text(encoding="utf-8"))
        section = next(s for s in doc["sections"] if s["heading"] == "Find the right medical building")
        targets = {url.split("pin=")[-1] for _, url in section["links"] if url.startswith("/map?pin=")}
        self.assertEqual(targets, {"hospital-006", "hospital-007", "hospital-008"})
        self.assertTrue(targets.issubset({p["id"] for p in self.pins}))
