"""Technical banner scope and output integrity tests."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import prepare_official_media as media


class MediaPublicationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.asset = self.root / "sample.jpg"
        self.asset.write_bytes(b"fixture")
        self.extra = self.root / "unassigned.jpg"
        self.extra.write_bytes(b"fixture")
        self.files = [("screenshots", self.asset), ("screenshots", self.extra)]
        self.assignments = self.root / "assignments.json"
        patcher = patch.object(media, "ASSIGNMENTS", self.assignments)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_only_assigned_stills_are_selected(self):
        self.assignments.write_text(json.dumps({"/sample": "sample"}))
        self.assertEqual(media.select_banners(self.files), ([self.files[0]], {"sample": "/sample"}))

    def test_duplicate_or_unknown_assignment_fails(self):
        for mapping in ({"a": "sample", "b": "sample"}, {"a": "missing"}):
            self.assignments.write_text(json.dumps(mapping))
            with self.assertRaisesRegex(SystemExit, "assignment"):
                media.select_banners(self.files)

    def test_card_media_is_explicit_and_can_share_banner_asset(self):
        card_assignments = self.root / "cards.json"
        card_assignments.write_text(json.dumps({"home": {"story": "sample"}, "entities": {"characters": {"example": "sample"}}}))
        with patch.object(media, "CARD_ASSIGNMENTS", card_assignments):
            self.assertEqual(media.select_card_media(self.files), ([self.files[0]], {"sample"}))
            card_assignments.write_text(json.dumps({"home": {"story": "missing"}, "entities": {}}))
            with self.assertRaisesRegex(SystemExit, "card media"):
                media.select_card_media(self.files)

    def test_stale_cached_or_build_output_is_rejected(self):
        index = self.root / "index.json"
        index.write_text("{}")
        with patch.object(media, "INDEX", index):
            self.assertIsNone(media.verify([], self.root / "new-output"))
            with self.assertRaisesRegex(SystemExit, "Unexpected files"):
                media.verify([], self.root)
