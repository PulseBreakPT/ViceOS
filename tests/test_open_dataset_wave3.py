import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"backend"))
import open_dataset_wave3 as engine

class Wave3Tests(unittest.TestCase):
    def test_complete_snapshots(self):
        data=engine.load()
        self.assertEqual(sum(map(len,data.values())),2133)
        self.assertTrue(all(r["category"]=="ingame" for r in data["brands"]))
        self.assertTrue(all("trophy_description" not in r for r in data["trophy-rates"]))

    def test_latest_rate_and_hidden_trophies(self):
        base=[{"category":"trophies","slug":"one","name":"One","status":"official"},
              {"category":"trophies","slug":"hidden","name":"Hidden"},
              {"category":"brands","slug":"brand","name":"Brand"}]
        data={"brands":[{"brand":"Brand","status_label":"returning","source_name":"Test source","source_url":"https://example.com/brand"}],
              "trophy-rates":[{"trophy_name":"One","secret":0,"platform":"PS5","date_utc":"2026-11-22","unlock_rate_percent":5,"source":"https://example.com/trophy"},
                              {"trophy_name":"One","secret":0,"platform":"PS5","date_utc":"2026-12-09","unlock_rate_percent":10,"source":"https://example.com/trophy"},
                              {"trophy_name":"Hidden","secret":1,"platform":"PS5","date_utc":"2026-12-09","unlock_rate_percent":1,"source":"https://example.com/trophy"}],
              "trophy-players":[]}
        records={}
        engine.overlay(records,base,data)
        engine.overlay(records,base,data)
        self.assertEqual(len(records),2)
        rec=records[("trophies","one")]
        self.assertEqual(rec["status"],"official")
        self.assertEqual(len(rec["sections"]),1)
        self.assertTrue(rec["sections"][0]["spoiler"])
        self.assertEqual(rec["sections"][0]["blocks"][1]["items"],[["PS5 · 2026-12-09","10%"]])

    def test_ambiguous_brand_not_matched(self):
        base=[{"category":"brands","slug":"a","name":"Brand"},{"category":"brands","slug":"b","name":"Brand"}]
        records={}
        result=engine.overlay(records,base,{"brands":[{"brand":"Brand"}],"trophy-rates":[],"trophy-players":[]})
        self.assertEqual(result["brands_unresolved"],1)
        self.assertFalse(records)

if __name__=="__main__":
    unittest.main()
