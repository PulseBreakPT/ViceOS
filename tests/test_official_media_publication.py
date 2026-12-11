"""A pending asset or a narrower use cannot slip into the public archive."""
import hashlib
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
        self.content = b"fixture, not a game image"
        self.asset.write_bytes(self.content)
        self.reg = self.root / "register.json"
        self.files = [("screenshots", self.asset)]
        self.row = dict(path="sample.jpg", pack="screenshots", status="pending",
                        git_blob=hashlib.sha1(f"blob {len(self.content)}\0".encode() + self.content,
                                              usedforsecurity=False).hexdigest(),
                        origin="https://www.rockstargames.com/VI/media/screenshots")
        patcher = patch.multiple(media, SOURCE=self.root, REGISTER=self.reg)
        patcher.start()
        self.addCleanup(patcher.stop)

    def save(self):
        self.reg.write_text(json.dumps({"assets": {"sample": self.row}}))

    def test_pending_is_excluded(self):
        self.save()
        self.assertEqual(media.review_inventory(self.files), [])

    def test_changed_bytes_fail_closed(self):
        self.save()
        self.asset.write_bytes(b"replacement")
        with self.assertRaisesRegex(SystemExit, "bytes changed"):
            media.review_inventory(self.files)

    def test_narrow_basis_is_not_archive_clearance(self):
        self.row.update(status="published_on_valid_basis", scope="one article",
                        basis_type="documented_exception", credit="Fixture", basis="Example",
                        reviewed_on="2026-12-11", evidence="https://example.com/")
        self.save()
        with self.assertRaisesRegex(SystemExit, "narrower"):
            media.review_inventory(self.files)
        self.row.update(scope="site-wide self-hosting and responsive derivatives", basis_type="licence")
        self.save()
        self.assertEqual(media.review_inventory(self.files), self.files)

    def test_banner_permission_is_limited_to_assigned_header(self):
        assignments = self.root / "assignments.json"
        assignments.write_text(json.dumps({"/sample": "sample"}))
        self.row["banner_review"] = dict(status="pending", route="/sample")
        self.save()
        with patch.object(media, "ASSIGNMENTS", assignments):
            self.assertEqual(media.review_banners(self.files, []), ([], {}))
            self.row["banner_review"].update(status="published_on_valid_basis",
                basis_type="permission", basis="Example permission", evidence="https://example.com/",
                credit="Fixture", reviewed_on="2026-12-11",
                scope="assigned page header and responsive derivatives")
            self.save()
            self.assertEqual(media.review_inventory(self.files), [])
            self.assertEqual(media.review_banners(self.files, []), (self.files, {"sample": "/sample"}))
            self.row["banner_review"]["route"] = "/wrong"
            self.save()
            with self.assertRaisesRegex(SystemExit, "assignment"):
                media.review_banners(self.files, [])

    def test_stale_cached_or_build_output_is_rejected(self):
        index = self.root / "index.json"
        index.write_text("{}")
        with patch.object(media, "INDEX", index):
            self.assertIsNone(media.verify([], self.root / "new-output"))
            self.asset.write_bytes(b"old cache")
            with self.assertRaisesRegex(SystemExit, "Unexpected files"):
                media.verify([], self.root)
