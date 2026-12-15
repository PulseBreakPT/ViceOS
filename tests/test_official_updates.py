import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / 'backend/content/pages'


class OfficialUpdatesTests(unittest.TestCase):
    def test_bugs_support_routes_distinguish_progression_and_performance(self):
        page = json.loads((PAGES / 'bugs.json').read_text())
        confirmed, availability, reporting = page['sections']
        self.assertEqual(confirmed['heading'], 'Check whether your issue was fixed')
        self.assertEqual(confirmed['links'], [['Confirmed fixes', '/fixes']])
        self.assertEqual(availability['heading'], 'A service outage is not a story-mode bug')
        self.assertEqual(availability['status'], 'official')
        self.assertEqual({url for _, url in availability['links']}, {
            'https://status.playstation.com/', 'https://support.xbox.com/xbox-live-status',
            'https://support.rockstargames.com/servicestatus?lang=en',
        })
        self.assertIn('whether an objective inside an already running copy', availability['body'][0])
        self.assertIn('Do not read an incident under GTA Online as confirmation', availability['body'][1])
        self.assertEqual(reporting['heading'], 'If the problem still occurs')
        body, evidence, ps5_triage, venue_triage = reporting['body']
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
        self.assertIn('if a system error code appears', ' '.join(reporting['body']))
        self.assertIn('before assuming it is one of the in-game issues', ' '.join(reporting['body']))
        urls = {url for _, url in reporting['links']}
        self.assertEqual(urls, {
            'https://support.rockstargames.com/articles/28kSeQ3zMV0PtXdGOoD8Jo/grand-theft-auto-vi-error-troubleshooting',
            'https://support.xbox.com/help/errors/error-code-search-guide',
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
        self.assertTrue(all(x['status'] == 'official' for x in p['sections'][:3]))
        reported, explain = p['sections'][3:]
        self.assertEqual(reported['heading'], 'Console version labels reported for 8 December')
        self.assertEqual(reported['status'], 'community')
        for label in ('01.003.001 on PS5', '1.0.3.1 on Xbox Series X|S',
                      'reported console version labels', 'under Title Update 930.087.001'):
            self.assertIn(label, reported['body'][0])
        self.assertEqual({url for _, url in reported['links']}, {
            'https://rockstarintel.com/new-gta-vi-update-released-1-0-3-1-rollout-details/',
        })
        self.assertEqual(explain['heading'], 'Where to look next')
        self.assertIn(['Official news', '/news'], explain['links'])
        rows = json.loads((ROOT / 'backend/data/official.json').read_text())['news']
        self.assertEqual(len({n['slug'] for n in rows}), len(rows))
        self.assertEqual(sorted([n['date'] for n in rows], reverse=True), [n['date'] for n in rows])
        n = next(n for n in rows if n['slug']=='vice-city-dreamin')
        self.assertEqual(n['date'], '2026-12-04')
        self.assertEqual(n['related']['path'], '/more/radio/circoloco-records')
        self.assertIsNone(n['image'])
