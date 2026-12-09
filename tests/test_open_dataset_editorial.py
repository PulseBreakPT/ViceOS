import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"backend"))
import open_dataset_editorial as engine

class OpenDatasetTests(unittest.TestCase):
    def test_complete_snapshots(self):
        datasets=list(engine.rows_from_disk())
        self.assertEqual(len(datasets),17)
        self.assertEqual(sum(len(rows) for _,_,rows in datasets),3808)

    def test_overlay_preserves_existing_and_deduplicates(self):
        base=[{"category":"vehicles","slug":"stanier","name":"Stanier","status":"official","source":{"name":"Rockstar","url":"https://www.rockstargames.com/VI"},"spoiler":False}]
        records={}
        data=[("gta6gang","vehicles",[
            {"id":"stanier","name":"Stanier","make":"Vapid","source_url":"https://example.com/stanier"},
            {"id":"unmatched","name":"Unknown car","make":"Unknown"},
        ])]
        result=engine.overlay(records,base,data)
        self.assertEqual(result["linked_rows"],1)
        self.assertEqual(result["unresolved_rows"],1)
        rec=records[("vehicles","stanier")]
        self.assertEqual(rec["status"],"official")
        self.assertIsNone(rec["summary"])
        self.assertEqual(rec["sections"][0]["blocks"][1]["items"],[["Manufacturer","Vapid"]])
        engine.overlay(records,base,data)
        self.assertEqual(len(rec["sections"]),1)
        self.assertEqual(len(rec["open_dataset_references"]),1)
        self.assertEqual(len(records),1)

    def test_ambiguous_names_and_store_branches_are_unresolved(self):
        base=[{"category":"shops","slug":"shop-one","name":"Shop"},{"category":"shops","slug":"shop-two","name":"Shop"}]
        data=[("gta6gang","stores",[{"id":"shop","name":"Shop","district":"Downtown"}])]
        records={}
        result=engine.overlay(records,base,data)
        self.assertEqual(result["unresolved_rows"],1)
        self.assertFalse(records)

    def test_soundtrack_and_spoiler_flags(self):
        base=[{"category":"radio","slug":"station","name":"Station","spoiler":True}]
        records={}
        data=[("gta6gang","songs",[
            {"id":"a","station":"Station","station_id":"station","artist":"Artist","title":"Song"},
            {"id":"b","station":"Station","station_id":"station","artist":"Artist","title":"Song"}])]
        engine.overlay(records,base,data)
        rec=records[("radio","station")]
        self.assertTrue(rec["sections"][0]["spoiler"])
        self.assertEqual(rec["sections"][0]["blocks"][1]["items"],[["Artist","Song"]])
        self.assertEqual(len(rec["open_dataset_references"]),2)

if __name__=="__main__":
    unittest.main()
