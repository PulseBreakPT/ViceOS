from pathlib import Path
import sys
import tempfile
import unittest

from scripts import export_display_candidate as exporter
sys.path.insert(0, str(exporter.ROOT / "scripts"))
from stage_official_configurations import BATCH, GANADO, apply


class OfficialConfigurationTests(unittest.TestCase):
    def test_existing_gallery_additions_are_references_and_idempotent(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            exporter.prepare(path)
            before = (path / "records.json").read_bytes()
            apply(path)
            self.assertEqual(before, (path / "records.json").read_bytes())
            dossiers = exporter.read(path, "records")
            for identity, photos in BATCH.items():
                gallery = dossiers[identity]["gallery"]
                sources = {i["src"] for i in gallery}
                self.assertEqual(len(gallery), len(sources))
                self.assertTrue(all(any(src.endswith("/" + photo) for src in sources) for photo, _ in photos))

    def test_retro_build_is_context_not_a_second_base_vehicle_or_cover(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            exporter.prepare(path)
            dossier = exporter.read(path, "records")["vehicles/vapid-ganado-70"]
            self.assertFalse(dossier.get("gallery"))
            self.assertFalse(dossier.get("media_only"))
            self.assertTrue(dossier["configuration_gallery"][0]["src"].endswith(GANADO[0]))
            self.assertTrue(any("vehicle/vapid-ganado-70" in s["url"] for s in dossier["sources"]))
            self.assertFalse(any("ganado-retro" in e["slug"] for e in exporter.read(path, "search-index")))


if __name__ == "__main__":
    unittest.main()
