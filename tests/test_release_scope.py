"""Release-scope checks do not require a connection or real third-party data."""
import json
from pathlib import Path
import tempfile
import unittest

import data_intelligence as d
import release_scope as r


class ReleaseScopeTests(unittest.TestCase):
    def setUp(self):
        self.source = "https://gtatown.com/garage/vehicles/venturas-blvd-elegy"
        self.row = {"category": "vehicles", "slug": r.PREVIEW_SLUG,
                    "name": "Venturas BLVD Elegy", "source": {"url": self.source}}
        self.baseline = {k: {} for k in d.CORE}
        self.baseline["vehicles"][r.PREVIEW_SLUG] = {"name": self.row["name"], "url": self.source}

    def test_scanner_counts_nested_repeated_rows_once(self):
        self.assertEqual(len(r.matched_rows({"items":[self.row, {"nested":[self.row]}]}, self.baseline)), 1)

    def test_same_id_is_not_evidence_of_republished_source(self):
        entity, _ = r.original_editorial()
        self.assertEqual(entity["slug"], self.row["slug"])
        self.assertFalse(r.matched_rows([entity], self.baseline))
        self.assertEqual(entity["stats"], {})

    def test_preview_omits_raw_json_and_game_art(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/"proof"
            r.stage_preview(p, Path(td)/"repo")
            doc = r.inspect_artifact(p, self.baseline)
            self.assertEqual(doc["unique_source_matched_records"], 0)
            paths = [f.relative_to(p).as_posix() for f in p.rglob("*.json")]
            self.assertCountEqual(paths, list(r.preview_payloads()))
            records = json.loads((p/"records.json").read_text())
            self.assertEqual(records[f"vehicles/{r.PREVIEW_SLUG}"]["gallery"], [])
            with self.assertRaises(d.DataError):
                r.stage_preview(p, Path(td)/"repo")

    def test_preview_cannot_overwrite_checkout(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            with self.assertRaises(d.DataError):
                r.stage_preview(root/"frontend/public/data", root)

    def test_inspection_rejects_artifact_path_escape(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            outside = root/"outside.json"
            outside.write_text("[]")
            artifact = root/"preview"
            artifact.mkdir()
            (artifact/"search-index.json").symlink_to(outside)
            with self.assertRaises(d.DataError):
                r.inspect_artifact(artifact, self.baseline)
