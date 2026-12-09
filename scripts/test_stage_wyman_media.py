"""Regression tests for the independently sourced Wyman media overlay."""
import json
import tempfile
import unittest
from pathlib import Path
from stage_wyman_media import apply

class ReviewedWymanMediaTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        (self.root/'catalog').mkdir()
        self.set('meta.json',{'catalogueDistribution':'gtatown-display-only-v1','counts':{},'facets':{'characters':{}}})
        self.set('routes.json',{'routes':[{'path':'/more/characters','count':0}]})
        self.set('records.json',{'vehicles/endurance-mamba-gt':{'key':'vehicles','slug':'endurance-mamba-gt','media_only':True,'sources':[{'name':'Vehicle photo on GTA Town','url':'https://gtatown.com/embed/w/vehicle/endurance-mamba-gt'}]},'vehicles/born-free-deviant':{'summary':'Existing valid article.','gallery':[{'src':'/existing.jpg'}],'sources':[]}})
        for path in ('catalog/vehicles.json','catalog/characters.json','search-index.json'):
            self.set(path,[])

    def set(self,path,value):
        (self.root/path).write_text(json.dumps(value))

    def get(self,path):
        return json.loads((self.root/path).read_text())

    def test_exact_variants_and_preserve_existing(self):
        apply(self.root)
        chars=self.get('catalog/characters.json')
        cars=self.get('catalog/vehicles.json')
        records=self.get('records.json')
        self.assertEqual([(x['slug'],x['extra']['actor']) for x in chars],[('wyman','David Stishan')])
        self.assertEqual(len({x['slug'] for x in cars}),5)
        self.assertNotIn('sirius-transgressor-67',{x['slug'] for x in cars})
        self.assertNotIn('media_only',records['vehicles/endurance-mamba-gt'])
        self.assertEqual(records['vehicles/born-free-deviant']['summary'],'Existing valid article.')
        self.assertEqual(records['vehicles/born-free-deviant']['gallery'][0]['src'],'/existing.jpg')
        self.assertEqual(len(self.get('search-index.json')),6)

    def test_second_run_has_identical_bytes(self):
        apply(self.root)
        before={p:p.read_bytes() for p in self.root.rglob('*.json')}
        apply(self.root)
        self.assertEqual(before,{p:p.read_bytes() for p in self.root.rglob('*.json')})

    def test_refuses_legacy_export(self):
        self.set('meta.json',{})
        with self.assertRaises(ValueError):
            apply(self.root)

if __name__=='__main__':
    unittest.main()
