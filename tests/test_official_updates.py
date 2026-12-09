import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / 'backend/content/pages'


class OfficialUpdatesTests(unittest.TestCase):
    def test_patch_index_does_not_invent_december_build(self):
        p = json.loads((PAGES / 'patches.json').read_text())
        self.assertEqual(p['status'], 'official')
        self.assertEqual(len(p['sources']), 2)
        self.assertTrue(all(s['url'].startswith('https://support.rockstargames.com/articles/') for s in p['sources']))
        self.assertEqual(p['sections'][0]['heading'], 'Title Update 930.087.001')
        self.assertIn('does not provide a separate build number', p['sections'][0]['body'][1])

    def test_timeline_and_press_post_remain_separate(self):
        p = json.loads((PAGES / 'updates.json').read_text())
        self.assertEqual([x['heading'] for x in p['sections'][:3]], ['8 December 2026', '30 November 2026', '23 November 2026'])
        rows = json.loads((ROOT / 'backend/data/official.json').read_text())['news']
        self.assertEqual(len({n['slug'] for n in rows}), len(rows))
        self.assertEqual(sorted([n['date'] for n in rows], reverse=True), [n['date'] for n in rows])
        n = next(n for n in rows if n['slug']=='vice-city-dreamin')
        self.assertEqual(n['date'], '2026-12-04')
        self.assertEqual(n['related']['path'], '/more/radio/circoloco-records')
        self.assertIsNone(n['image'])
