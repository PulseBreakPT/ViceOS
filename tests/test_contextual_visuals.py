import copy
import unittest
from unittest.mock import patch

from scripts import contextual_visuals as media


class ContextualVisualTests(unittest.TestCase):
    def setUp(self):
        self.manifest = media.read(media.MANIFEST)
        self.register = media.read(media.REGISTER)

    def verify(self, manifest):
        with patch.object(media, "read", side_effect=lambda path:
                          copy.deepcopy(self.register if path == media.REGISTER else manifest)):
            return media.eligible()

    def test_scoped_inventory(self):
        uses = self.verify(self.manifest)
        self.assertEqual(len(uses), len({item["route"] for item, _ in uses}))
        self.assertEqual(len(uses), len({item["original"] for item, _ in uses}))
        self.assertEqual({item["record"].split("/")[0] for item, _ in uses},
                         {"characters", "locations", "vehicles", "shops"})
        self.assertTrue(all(path.is_file() for _, path in uses))

    def test_forbidden_placements_or_media(self):
        for bad in [
            {"route": "/media"},
            {"crop": [0, 0, 1000, 1000]},
            {"source": "https://www.rockstargames.com.example/VI/"},
            {"scope": "banner"},
            {"credit": ""},
            {"analysis": ""},
            {"original": "jason_duval_video_clip"},
        ]:
            with self.subTest(bad=bad):
                manifest = copy.deepcopy(self.manifest)
                manifest["uses"][0].update(bad)
                with self.assertRaises(SystemExit):
                    self.verify(manifest)

    def test_full_frame_presentation_preserves_placement_and_credit(self):
        uses = self.verify(self.manifest)
        index = media.presentation_index(uses)
        keys = media.published_keys()
        self.assertEqual(len(index), len(uses))
        for item, _ in uses:
            entry = index[item["route"]]
            self.assertEqual(entry["full"], item["original"] in keys)
            self.assertEqual(entry["source"], item["source"])
            self.assertEqual(entry["credit"], item["credit"])
            self.assertNotIn("crop", entry)
            self.assertNotIn("caption", entry)
            self.assertNotIn("file", entry)

    def test_duplicate_placement_and_original(self):
        manifest = copy.deepcopy(self.manifest)
        manifest["uses"].append(manifest["uses"][0])
        with self.assertRaises(SystemExit):
            self.verify(manifest)

    def test_still_families_partition_archive(self):
        stills = [x for x in self.register["assets"].values() if x["pack"] != "videos"]
        self.assertEqual(len(stills), 347)
        self.assertTrue(all(x["status"] != "approved" for x in stills))


if __name__ == "__main__":
    unittest.main()
