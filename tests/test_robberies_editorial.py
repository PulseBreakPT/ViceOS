import json
from pathlib import Path
import unittest
from urllib.parse import urlsplit

import records
import sitemap

ROOT = Path(__file__).resolve().parents[1]
DOSSIER = ROOT / 'backend/content/records/robberies/gang.json'


class RobberiesEditorialTest(unittest.TestCase):
    def test_existing_slug_and_separate_edition_counts(self):
        doc = json.loads(DOSSIER.read_text(encoding='utf-8'))
        self.assertEqual((doc['key'], doc['slug']), ('robberies', 'gang'))
        self.assertIn(('robberies', 'gang'), records.load())
        self.assertTrue(any(r['path'] == '/robberies' for r in sitemap.ROUTES))
        first, second = doc['sections'][0]['blocks']
        self.assertIn('39 operations', first['text'])
        self.assertIn('wider guide', first['text'])
        self.assertEqual(first['claim_source']['status'], 'reported')
        self.assertEqual(second['claim_source']['status'], 'official')
        self.assertIn('Illegal Goods Store', second['text'])
        self.assertIn('not that every', second['text'])

    def test_claim_sources_and_legacy_reference_remain_separate(self):
        doc = json.loads(DOSSIER.read_text(encoding='utf-8'))
        sources = {row['url'] for row in doc['sources']}
        self.assertEqual(len(sources), len(doc['sources']))
        self.assertEqual(urlsplit(doc['source']['url']).hostname, 'www.powerpyx.com')
        self.assertTrue(any(urlsplit(url).hostname == 'gtatown.com' for url in sources))
        self.assertTrue(all(b['claim_source']['url'] in sources for s in doc['sections'] for b in s['blocks']))
        self.assertFalse(doc['metrics'])
