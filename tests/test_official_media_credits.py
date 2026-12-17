import json
from pathlib import Path
import unittest

PAGES = Path(__file__).resolve().parents[1] / 'backend/content/pages'
CREDITS = 'https://www.rockstargames.com/VI/credits'


class TestOfficialMediaCredits(unittest.TestCase):
    def test_credit_types_and_sources(self):
        d = json.loads((PAGES / 'media-in-game.json').read_text())
        self.assertEqual(d['path'], '/media/in-game')
        sections = d['sections']
        self.assertEqual(len(sections), 15)
        self.assertEqual(len({s['heading'] for s in sections}), 15)
        sources = [s['links'][0] for s in sections]
        self.assertEqual({url for _, url in sources}, {CREDITS})
        self.assertEqual(sum('TV Shows' in label for label, _ in sources), 9)
        self.assertEqual(sum('Video Games' in label for label, _ in sources), 4)
        self.assertEqual(sum('TV News' in label for label, _ in sources), 1)
        self.assertNotIn('records', d)

    def test_support_guide_does_not_claim_music_is_cleared(self):
        d = json.loads((PAGES / 'creators-music.json').read_text())
        self.assertEqual(d['status'], 'official')
        sections = {s['heading']: s for s in d['sections']}
        self.assertEqual(len(sections), len(d['sections']))
        self.assertIn('Gone Fishing', sections['When the radio is silent']['body'][0])
        self.assertIn('not a licence', sections['Recording and streaming']['body'][0])
        self.assertTrue(all(s['url'].startswith('https://support.rockstargames.com/articles/') for s in d['sources']))
        caption = sections['A caption does not mean the song is audible']
        radio = sections['Keep the radio from starting as you get in']
        self.assertEqual((caption['status'], radio['status']), ('community', 'community'))
        self.assertIn('not a guarantee against rights claims', caption['body'][0])
        self.assertIn('separate from Mute Licensed Music', radio['body'][1])
