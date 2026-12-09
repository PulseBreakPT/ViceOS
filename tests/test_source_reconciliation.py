"""Offline synthetic fixtures for the external-source reconciliation contracts."""
import tempfile
from pathlib import Path
import unittest
from data_intelligence import DataError
from source_reconciliation import audit_file, index_catalogue, inventory

class ReconciliationTests(unittest.TestCase):
    def setUp(self):
        self.rows = [{"category": "vehicles", "slug": "one", "name": "Elegy",
                      "facets": {"manufacturer": "Annis"}, "source": {"url": "example"}}]
        self.index = index_catalogue(self.rows)
        self.sources = {key: {"policy": "reference_only"} for key in
                        ("nothgm", "outlawdb", "durtyfree", "leonida-price")}
        self.revision = "a" * 40

    def audit(self, contract, content):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "snapshot"
            p.write_text(content, encoding="utf-8")
            return audit_file(contract, p, self.revision, self.index, self.sources)

    def test_hash_display_name_does_not_import(self):
        result = self.audit("nothgm:vehicles", "model_hash\tmodel\tdisplay_name\tmake\n123\telegy\tElegy\tAnnis\n")
        self.assertEqual(result["review_counts"], {"unique_name_candidate": 1})
        self.assertEqual(result["claims_imported"], 0)
        self.assertFalse(result["revision_verified"])

    def test_manufacturer_conflict(self):
        result = self.audit("nothgm:vehicles", "model_hash\tmodel\tdisplay_name\tmake\n123\telegy\tElegy\tOther\n")
        self.assertEqual(result["review_counts"], {"manufacturer_conflict": 1})

    def test_cross_game_price_flag_and_no_copy(self):
        result = self.audit("outlawdb:vehicles", "slug,name,manufacturer,priceFrom,price\na,Elegy,Annis,GTA V,1234567\n")
        self.assertEqual(result["review_counts"]["cross_game_context_flag"], 1)
        self.assertNotIn("1234567", str(result))
        self.assertEqual(result["rows_published"], 0)

    def test_non_animal_exclusion(self):
        result = self.audit("outlawdb:animals", "slug,name,kind\na,Food,item\n")
        self.assertEqual(result["review_counts"], {"non_animal_excluded": 1})

    def test_internal_names_are_not_playable_entities(self):
        result = self.audit("durtyfree:vehicles", '[{"Name":"elegy","Hash":123}]')
        self.assertEqual(result["review_counts"], {"model_identifier_only": 1})

    def test_duplicate_rows_are_counted(self):
        result = self.audit("nothgm:vehicles", "model_hash\tmodel\tdisplay_name\tmake\n123\telegy\tElegy\tAnnis\n123\telegy\tElegy\tAnnis\n")
        self.assertEqual(result["review_counts"]["duplicate_source_identifier"], 1)

    def test_schema_drift(self):
        with self.assertRaises(DataError):
            self.audit("outlawdb:vehicles", "slug,name\na,Elegy\n")

    def test_duplicate_header(self):
        with self.assertRaises(DataError):
            self.audit("outlawdb:vehicles", "slug,name,name,manufacturer\na,Elegy,Elegy,Annis\n")

    def test_no_game_v_contract(self):
        with self.assertRaises(DataError):
            self.audit("outlawdb:gta-5", "slug,name\na,Elegy\n")

    def test_repeatable(self):
        content = "model_hash\tmodel\tdisplay_name\tmake\n123\telegy\tElegy\tAnnis\n"
        self.assertEqual(self.audit("nothgm:vehicles", content), self.audit("nothgm:vehicles", content))
        self.assertEqual(inventory(self.rows)["entities"], 1)
