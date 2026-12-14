import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / 'backend/content/pages'


class OfficialUpdatesTests(unittest.TestCase):
    def test_bugs_support_routes_distinguish_progression_and_performance(self):
        page = json.loads((PAGES / 'bugs.json').read_text())
        self.assertEqual(len(page['sections']), 2)
        self.assertEqual(page['sections'][0]['links'], [['Confirmed fixes', '/fixes']])
        body, evidence, ps5_triage, venue_triage = page['sections'][1]['body']
        self.assertIn('Story mode technical support', body)
        self.assertIn('Performance support', body)
        self.assertIn('exact error code', evidence)
        self.assertIn('Do not include your account details', evidence)
        self.assertIn('Options > Information > Download Status', ps5_triage)
        self.assertIn('other installed games', ps5_triage)
        self.assertIn('A console reset is not a first diagnostic step', ps5_triage)
        self.assertIn('If a bar or club will not let you in', venue_triage)
        self.assertIn('a venue you can enter but find empty', venue_triage)
        self.assertIn('November 30 update', venue_triage)
        self.assertIn('without naming venues or specifying opening hours', venue_triage)
        self.assertIn('whether you saw an entry prompt or crossed the doorway', venue_triage)
        self.assertIn('One visit is not enough', venue_triage)
        urls = {url for _, url in page['sections'][1]['links']}
        self.assertEqual(urls, {
            'https://support.rockstargames.com/VI',
            'https://support.rockstargames.com/request/VI/performance-support',
            '/guides/patch-symptom-checks',
            'https://www.playstation.com/pt-pt/support/games/game-freeze-crash/',
        })
        self.assertLessEqual({url for url in urls if url.startswith('https')},
                             {source['url'] for source in page['sources']})

    def test_patch_index_does_not_invent_december_build(self):
        p = json.loads((PAGES / 'patches.json').read_text())
        self.assertEqual(p['status'], 'official')
        self.assertEqual([s['url'] for s in p['sources']], [
            'https://support.rockstargames.com/articles/2Xfk96a8GyQSMKFrogTzNL/gtavi-title-update-930-087-001-notes-ps5-xbox-series-x-or-s',
            'https://support.rockstargames.com/articles/sN5pEdFYZdlvijKXd6xpJ/grand-theft-auto-vi-launch-updates-ps5-xbox-series-x-or-s',
            'https://www.playstation.com/en-gb/support/hardware/playstation-system-software-application-version/',
        ])
        self.assertIn('choose Check for Update', p['sections'][0]['body'][-1])
        self.assertIn('not the console’s system software', p['sections'][0]['body'][-1])
        self.assertIn(p['sources'][2]['url'], {url for _, url in p['sections'][0]['links']})
        self.assertEqual(p['sections'][0]['heading'], 'Title Update 930.087.001')
        self.assertIn('does not provide a separate build number', p['sections'][0]['body'][1])

    def test_december_dossier_uses_primary_notes_and_has_no_stale_forecast(self):
        path = ROOT / 'backend/content/records/patches/update-1-003-001.json'
        record = json.loads(path.read_text())
        index = json.loads((PAGES / 'patches.json').read_text())
        self.assertEqual((record['key'], record['slug']), ('patches', 'update-1-003-001'))
        self.assertEqual(record['status'], 'official')
        self.assertEqual(record['source']['url'], index['sources'][0]['url'])
        self.assertIn(record['source']['url'], {s['url'] for s in record['sources']})
        self.assertIn('/guides/patch-symptom-checks', {url for _, url in index['sections'][0]['links']})
        items = record['sections'][0]['blocks'][0]['items']
        self.assertEqual([i['title'].split(' · ')[0] for i in items],
                         ['Fully Catered', 'Power Play', 'The Cartel Heist'])
        text = json.dumps(record, ensure_ascii=False)
        self.assertIn('does not give a separate build number', text)
        for stale in ('No official notes', '11 Dec to 16 Dec', 'GTA Online Holiday Calendar'):
            self.assertNotIn(stale, text)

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
