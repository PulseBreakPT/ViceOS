import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

import databank_editorial as engine


class DatabankEditorialTests(unittest.TestCase):
    def test_reviewed_snapshot_is_exact_and_record_level(self):
        doc = engine.load()
        self.assertEqual(len(doc["rows"]), 155)
        self.assertEqual(len({row["id"] for row in doc["rows"]}), 155)
        self.assertEqual(len({tuple(row["target"]) for row in doc["rows"]}), 155)
        self.assertTrue(all(row["sourceUrl"] and row["url"] for row in doc["rows"]))

    def test_exact_identity_only_preserves_existing_facts_and_spoilers(self):
        base = [
            {"category": "missions", "slug": "one", "name": "One", "spoiler": True, "status": "community", "source": {"name": "Existing", "url": "https://example.com/one"}},
            {"category": "missions", "slug": "two", "name": "Two", "spoiler": False},
        ]
        doc = {
            "rows": [
                {"id": "missions/one", "group": "missions", "target": ["missions", "one"], "name": "One", "confirmed": True, "sourceName": "GTA Wiki", "sourceLicense": "CC BY-SA 3.0", "sourceTitle": "One", "sourceUrl": "https://gta.fandom.com/wiki/One", "updated": "2026-11-20", "url": "https://gta6databank.com/missions/one"},
                {"id": "missions/two", "group": "missions", "target": ["missions", "two"], "name": "Drifted", "confirmed": False, "sourceName": "GTA Wiki", "sourceLicense": "CC BY-SA 3.0", "sourceTitle": "Two", "sourceUrl": "https://gta.fandom.com/wiki/Two", "updated": "2026-11-20", "url": "https://gta6databank.com/missions/two"},
            ]
        }
        records = {}
        result = engine.overlay(records, base, doc)
        self.assertEqual(result["linked_dossiers"], 1)
        self.assertEqual(result["identity_drift"], 1)
        self.assertNotIn(("missions", "two"), records)
        rec = records[("missions", "one")]
        self.assertTrue(rec["sections"][0]["spoiler"])
        self.assertEqual(rec["source"], base[0]["source"])
        self.assertEqual(len(rec["open_dataset_references"]), 1)
        engine.overlay(records, base, doc)
        self.assertEqual(len(rec["sections"]), 1)
        self.assertEqual(len(rec["open_dataset_references"]), 1)

    def test_full_snapshot_enriches_a_substantial_existing_batch(self):
        from catalog import base_entities

        base = base_entities()[0]
        records = {}
        result = engine.overlay(records, base)
        self.assertEqual(result["reviewed_rows"], 155)
        self.assertEqual(result["linked_dossiers"], 155)
        self.assertEqual(result.get("identity_drift", 0), 0)
        self.assertEqual(len(records), 155)
        self.assertGreaterEqual(result["missions"], 50)
        self.assertGreaterEqual(result["weapons"], 50)
        for rec in records.values():
            self.assertEqual(len(rec["open_dataset_references"]), 1)
            self.assertEqual(rec["sections"][0]["title"], "GTA 6 Databank · record evidence")


if __name__ == "__main__":
    unittest.main()
