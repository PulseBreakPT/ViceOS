"""Verify the licensed 100-vehicle batch against existing catalogue identities."""
from pathlib import Path
import unittest
from data_intelligence import read_document
import records

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "backend" / "data"

class VehicleBatchTests(unittest.TestCase):
    def test_batch_is_exactly_100_existing_entities(self):
        manifest, _ = read_document(DATA / "vehicle_batch_100_review.json")
        source, _ = read_document(DATA / "gtatown_vehicles.json")
        index = {x["slug"]:x for x in source["entries"]}
        ids = [x["slug"] for x in manifest["records"]]
        self.assertEqual(len(ids), 100)
        self.assertEqual(len(set(ids)), 100)
        self.assertTrue(set(ids) <= set(index))
        self.assertEqual(manifest["counts"]["registration_fees"], 81)
        self.assertEqual(manifest["counts"]["secondary_identity_links"], 100)
        dossiers = records.load()
        for row in manifest["records"]:
            slug = row["slug"]
            rec = dossiers["vehicles", slug]
            with self.subTest(slug=slug):
                self.assertEqual(rec["name"], index[slug]["name"])
                self.assertFalse(index[slug]["spoiler"])
                self.assertEqual(rec["status"], "community")
                self.assertEqual(rec["source"]["url"], row["source_url"])
                self.assertEqual(rec["source"]["licence"], "CC BY 4.0")
                self.assertFalse(rec.get("entity"))
                self.assertFalse(rec.get("gallery"))
                self.assertIn("reported locations", rec["field_provenance"])
                self.assertIn("design inspiration (community)", rec["field_provenance"])
                self.assertEqual("reported registration fee" in rec["field_provenance"], row["registration_present"])
                for evidence in rec["field_provenance"].values():
                    self.assertEqual(evidence["status"], "reported")
                    self.assertEqual(evidence["url"], row["source_url"])
                    self.assertEqual(evidence["dataset"], manifest["source"])
                self.assertIn(row["secondary_url"], {s["url"] for s in rec["sources"]})
                self.assertTrue(any("CC BY 4.0" == c["licence"] for c in rec["credits"]))
                self.assertNotIn("top speed", rec["field_provenance"])
