"""Contract checks for the catalogue reconciled with Rockstar's music page."""
import json
from pathlib import Path
import unittest
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
MUSIC = 'https://www.rockstargames.com/VI/music'


class TestMusicReleases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.official = json.loads((ROOT / 'backend/data/official.json').read_text(encoding='utf-8'))

    def test_album_and_score_remain_separate_releases(self):
        album = self.official['album']['tracks']
        score = self.official['score']['singles']
        self.assertEqual([x['n'] for x in album], list(range(1, 62)))
        self.assertEqual([x['n'] for x in album if x['deluxe']], list(range(35, 62)))
        self.assertEqual(len(score), 5)
        self.assertTrue(all(x['href'].startswith('https://justice.lnk.to/') for x in score))
        shared = {x['title'] for x in album if x['artist'] == 'Justice'} & {
            x['title'] for x in score
        }
        self.assertEqual(len(shared), 2)

    def test_format_links_are_https_and_distinct(self):
        for kind in ('album', 'score'):
            formats = self.official[kind]['formats']
            self.assertEqual(len(formats), 2)
            self.assertEqual(len({x['href'] for x in formats}), 2)
            for x in formats:
                url = urlsplit(x['href'])
                self.assertEqual(url.scheme, 'https')
                self.assertIn(url.hostname, {'gtavithealbum.lnk.to', 'www.gtavi-thealbum.com', 'justice.lnk.to'})

    def test_station_preview_scope_and_rockstar_links(self):
        stations = self.official['radio']
        self.assertEqual(len(stations), 7)
        self.assertEqual(len({x['source'] for x in stations}), 7)
        self.assertEqual(sum(len(x['tracks']) for x in stations), 21)
        for x in stations:
            self.assertTrue(x['source'] == MUSIC or x['source'].startswith(MUSIC + '/'))
        circoloco = next(x for x in stations if x['slug'] == 'circoloco-records')
        self.assertTrue(circoloco['announcement'].startswith('https://www.rockstargames.com/newswire/'))

    def test_december_score_release_has_distinct_scoped_counts(self):
        rows = self.official['news']
        self.assertEqual(len(rows), len({row['slug'] for row in rows}))
        self.assertEqual([row['date'] for row in rows], sorted((row['date'] for row in rows), reverse=True))
        release = next(row for row in rows if row['slug'] == 'justice-original-score-out-now')
        self.assertEqual((release['date'], release['related']['path']), ('2026-12-11', '/music'))
        page = json.loads((ROOT / 'backend/content/pages/music.json').read_text(encoding='utf-8'))
        section = next(row for row in page['score_credits']['sections'] if row['title'] == 'The standalone score release')
        publisher, formats, storefront, spotify = section['blocks']
        self.assertEqual(formats['claim_source']['url'], MUSIC)
        self.assertEqual(formats['claim_source']['status'], 'official')
        self.assertIn('30 tracks common to CD, vinyl and streaming', formats['text'])
        self.assertIn('21 digital bonus tracks', formats['text'])
        self.assertIn('individual streaming listings may still show a different count', formats['text'])
        self.assertEqual(urlsplit(spotify['claim_source']['url']).hostname, 'open.spotify.com')
        self.assertEqual(publisher['claim_source']['url'], release['href'])
        self.assertIn('51 tracks', publisher['text'])
        self.assertEqual(urlsplit(storefront['claim_source']['url']).hostname, 'music.apple.com')
        self.assertIn('50 tracks', storefront['text'])
        self.assertIn('neither source establishes why', storefront['text'])
