"""Regression tests for the first-party pack reconciliation."""
import json
from pathlib import Path
import tempfile
import unittest
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from stage_tracker_portraits import apply, key, OWNERS, REGIONS

class PackGalleryTests(unittest.TestCase):
    def test_existing_originals_are_preserved_and_shared_cast_assets_are_unique(self):
        official=json.loads((ROOT/'backend/data/official.json').read_text())
        with tempfile.TemporaryDirectory() as temp:
            stage=Path(temp)
            (stage/'catalog').mkdir()
            def put(path,data):
                (stage/path).write_text(json.dumps(data))
            def get(path):
                return json.loads((stage/path).read_text())
            chars=[{'category':'characters','slug':c['slug'],'name':c['name'],
                    'image':c['images'][0]['src'],'extra':{'images':c['images']}}
                   for c in official['characters']]
            for slug in set(OWNERS.values()):
                chars.append({'category':'characters','slug':slug,'name':slug,'extra':{}})
            locations=[{'category':'locations','slug':r['slug'],'extra':{'images':r['images']}}
                       for r in official['regions']]
            put('catalog/characters.json',chars)
            put('catalog/locations.json',locations)
            put('search-index.json',[])
            put('records.json',{})
            put('meta.json',{'catalogueDistribution':'gtatown-display-only-v1'})
            put('official.json',official)
            apply(stage)
            updated=get('catalog/characters.json')
            region_result=get('catalog/locations.json')
            all_files=[key(p['src']) for c in updated for p in c['extra']['images']]
            self.assertEqual(len(all_files),len(set(all_files)))
            for filename,owner in OWNERS.items():
                self.assertIn(filename,[key(i['src']) for c in updated if c['slug']==owner for i in c['extra']['images']])
            for row in region_result:
                files=[key(i['src']) for i in row['extra']['images']]
                self.assertEqual(len(files),len(set(files)))
                self.assertGreaterEqual(len(files),len(next(x['images'] for x in official['regions'] if x['slug']==row['slug'])))
            apply(stage)
            self.assertEqual(updated,get('catalog/characters.json'))
            self.assertEqual(region_result,get('catalog/locations.json'))

if __name__=='__main__':unittest.main()
