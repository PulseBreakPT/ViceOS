"""Asset metadata verification contract for the existing media snapshot."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
OFFICIAL = ROOT / 'backend/data/official.json'


class OfficialGalleryTests(unittest.TestCase):
    def test_existing_gallery_has_unique_verified_asset_metadata(self):
        data = json.loads(OFFICIAL.read_text(encoding='utf-8'))
        gallery, index = data['gallery'], data['galleryIndex']
        self.assertEqual(len(gallery), 109)
        self.assertEqual(len({x['src'] for x in gallery}), 109)
        self.assertEqual(len({x['officialMediaId'] for x in gallery}), 109)
        self.assertEqual(index['publisherTotal'], 138)
        self.assertEqual(index['source'], 'https://www.rockstargames.com/VI/media/screenshots')
        for x in gallery:
            self.assertTrue(x['src'].startswith('/VI/_next/static/media/'))
            self.assertTrue(x['officialMediaId'].startswith('vi_downloads_screenshots_'))
            self.assertTrue(x['mediaTitle'].strip())
            self.assertGreater(x['mediaWidth'], 0)
            self.assertGreater(x['mediaHeight'], 0)
        self.assertEqual(sum(bool(x.get('caption')) for x in gallery), 12)
