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

class Wave2Tests(unittest.TestCase):
    def test_complete_wave2(self):
        import open_dataset_wave2 as wave
        data=wave.load()
        self.assertEqual(len(data),5)
        self.assertEqual(sum(map(len,data.values())),1121)

    def test_exact_identity_and_no_coordinate_mixing(self):
        import open_dataset_wave2 as wave
        base=[{"category":"locations","slug":"hotel","name":"Hotel","status":"community","map":{"x":10,"y":20}},
              {"category":"missions","slug":"mission","name":"Mission","spoiler":True}]
        data={"mapheist":[{"id":"case","game_name_en":"Hotel","kind":"place","confidence":"community","leonida_x":1000,"leonida_y":2000}],
              "gta6maps":[{"id":"different-id","name":"Hotel","x":0.5,"y":0.6}],
              "safe_codes":[{"id":"lock","unlock":"Mission","code":"0420","status":"Reported"}]}
        records={}
        result=wave.overlay(records,base,data)
        self.assertEqual(result["mapheist_linked"],1)
        self.assertEqual(result["gta6maps_unresolved"],1)
        self.assertEqual(result["safe_codes_linked"],1)
        self.assertEqual(base[0]["map"],{"x":10,"y":20})
        mission=records[("missions","mission")]
        self.assertTrue(mission["sections"][0]["spoiler"])
        self.assertIn(["Reported game code","0420"],mission["sections"][0]["blocks"][1]["items"])
        wave.overlay(records,base,data)
        self.assertEqual(len(mission["sections"]),1)
        self.assertEqual(len(mission["open_dataset_references"]),1)

class ConsensusTests(unittest.TestCase):
    def test_complete_snapshots_create_only_new_cross_provider_identities(self):
        import open_dataset_consensus as consensus
        records={}
        result=consensus.overlay(records,[])
        self.assertEqual(result["consensus_candidates"],23)
        self.assertEqual(result["created"],23)
        self.assertEqual(result["blocked_existing"],0)
        self.assertEqual(len(records),23)
        self.assertIn(("animals","nine-banded-armadillo"),records)
        for rec in records.values():
            self.assertEqual(rec["status"],"community")
            self.assertEqual({r["provider"] for r in rec["open_dataset_references"]},{"gta6gang","atlas"})
            self.assertEqual(len(rec["sections"]),2)

    def test_existing_name_slug_alias_and_provider_disagreement_are_blocked(self):
        import open_dataset_consensus as consensus
        datasets=[
            ("gta6gang","animals",[
                {"id":"same","name":"Same Animal","group":"Mammal"},
                {"id":"alias-animal","name":"Alias Animal","group":"Mammal"},
                {"id":"different-a","name":"Different Slug","group":"Mammal"},
            ]),
            ("atlas","animals",[
                {"slug":"same","name":"Same Animal","class":"mammal"},
                {"slug":"alias-animal","name":"Alias Animal","class":"mammal"},
                {"slug":"different-b","name":"Different Slug","class":"mammal"},
            ]),
        ]
        base=[{"category":"animals","slug":"existing","name":"Existing","aliases":["Alias Animal"]}]
        records={}
        result=consensus.overlay(records,base,datasets)
        self.assertEqual(result["created"],1)
        self.assertEqual(result["blocked_existing"],1)
        self.assertEqual(result["blocked_disagreement"],1)
        self.assertIn(("animals","same"),records)
        consensus.overlay(records,base,datasets)
        self.assertEqual(len(records),1)

if __name__=="__main__":
    unittest.main()
