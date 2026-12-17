import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import check_display_candidate as guard
from scripts import export_display_candidate as exporter


class DisplayCandidateTests(unittest.TestCase):
    def test_build_rejects_loading_raw_catalogues_and_does_not_export_them(self):
        load = exporter.catalog.load

        def no_snapshot(name):
            self.assertFalse(name.startswith("gtatown_"), name)
            return load(name)

        with tempfile.TemporaryDirectory() as folder, patch.object(exporter.catalog, "load", no_snapshot):
            destination = Path(folder)
            exporter.prepare(destination)
            known, _ = guard.legacy_index(exporter.ROOT / "backend" / "data")
            result = guard.check(destination, known)
            self.assertTrue(result["passed"], result)
            self.assertGreater(result["inspected_json_files"], 35)
            index = exporter.read(destination, "search-index")
            ids = [(row["category"], row["slug"]) for row in index]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertIn(("outfits", "all-black-suit-in-vice-style"), ids)
            fit = exporter.read(destination, "records")["outfits/all-black-suit-in-vice-style"]
            self.assertNotIn("$1,044", json.dumps(fit))
            self.assertTrue(fit["source"]["url"].startswith("https://www.reddit.com/"))
            self.assertTrue(any(row["url"].startswith("https://gtatown.com/style/outfits/") for row in fit["sources"]))
            self.assertEqual(0, len(list(destination.rglob("gtatown_*.json"))))

            statue_id = "waink-sculpture-021"
            raw = next(row for row in load("ogm_locations.json") if row["id"] == statue_id)
            self.assertEqual(raw["name"], "Grassrivers Visitor Center Status")
            details = exporter.read(destination, "map/details")
            self.assertEqual(details[statue_id]["name"], "Grassrivers Visitor Center Statue")
            compact = exporter.read(destination, "map/pins")["pins"]
            marker = next(row for row in compact if row[0] == statue_id)
            self.assertEqual(marker[2:], [427.6, 659.6, "Grassrivers Visitor Center Statue"])

    def test_rejects_renamed_raw_dataset_and_verbatim_prose_without_source(self):
        prose = "A sufficiently long exact description from a restricted legacy dataset that cannot be republished here."
        row = {"slug": "one", "name": "One", "url": "https://gtatown.com/garage/vehicles/one", "summary": prose}
        known = {"vehicles": {"one": row}}
        self.assertIn("raw dataset shape", guard.violations({"entries": [row]}, known, guard.fingerprints(known)))
        self.assertIn("verbatim legacy text fingerprint", guard.violations({"entry": {"description": prose}}, known, guard.fingerprints(known)))

    def test_nonredistributing_source_link_does_not_match(self):
        self.assertEqual([], guard.violations({"name": "GTA Town", "url": "https://gtatown.com/garage/vehicles/one"}, {}, set()))


if __name__ == "__main__":
    unittest.main()
