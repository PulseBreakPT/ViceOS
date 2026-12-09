import unittest
from location_visit_editorial import overlay

class LocationVisitEditorialTest(unittest.TestCase):
    def test_exact_identity_new_facts_and_idempotence(self):
        e={"category":"landmarks","slug":"hotel-l1","name":"Hotel","map":{"pin":"place-L1"},"fields":[["Service","hotel"]],"source":{"name":"Open map","url":"https://example.com"}}
        row={"gtadb_id":"L1","name":"Hotel","enterable":True,"services":["bar"],"sources":["https://map.gtadb.org/#VI,L1"]}
        records={}
        self.assertEqual(overlay(records,[e],[row])["enriched"],1)
        rec=records[("landmarks","hotel-l1")]
        self.assertEqual(len(rec["sections"]),1)
        self.assertEqual(len(rec["sections"][0]["blocks"]),2)
        self.assertIn("CC BY-SA 4.0",str(rec["credits"]))
        self.assertEqual(overlay(records,[e],[row]).get("enriched",0),0)
        self.assertEqual(overlay({},[e],[{**row,"name":"Other"}]).get("enriched",0),0)
        self.assertEqual(overlay({},[e],[row,row]).get("enriched",0),0)
        self.assertEqual(overlay({},[e],[{**row,"enterable":None,"services":[]}]).get("enriched",0),0)
    def test_actual_catalogue(self):
        from catalog import base_entities
        from records import load
        base=base_entities(include_legacy=False)[0]
        records=load(base)
        count=sum(any(s.get("title")=="Visiting this location" for s in r["sections"]) for r in records.values())
        print("Distinct location visit dossiers:",count)
        self.assertGreaterEqual(count,101)
