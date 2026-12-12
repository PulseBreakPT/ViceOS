from copy import deepcopy
import unittest

import catalog
from vehicle_request_guides import add_request_dossier_notes, apply_request_pin_notes, review


class VehicleRequestNotes(unittest.TestCase):
    def test_map_sources_and_identities_preserved(self):
        _, pins, _, _ = catalog.base_entities(include_legacy=False)
        old = {r["id"]:deepcopy(r) for r in pins}
        ids = apply_request_pin_notes(pins)
        self.assertEqual(len(ids), 32)
        self.assertEqual({r["id"] for r in review()["pins"]}, ids)
        self.assertEqual(apply_request_pin_notes(pins), set())
        for p in pins:
            previous = old[p["id"]]
            self.assertEqual({k:v for k,v in p.items() if k not in {"description","reference_source"}},
                             {k:v for k,v in previous.items() if k not in {"description","reference_source"}})
            if p["id"] not in ids:
                self.assertEqual(previous,p)
            elif previous.get("description"):
                self.assertTrue(p["description"].startswith(previous["description"]))

    def test_existing_dossiers_and_atomic_unknown_ids(self):
        data = review()["dossiers"]
        source = {r["id"]:{"sections":[], "sources":[]} for r in data}
        invalid = dict(data[0],id="vehicles/new-unknown-model")
        with self.assertRaises(ValueError):
            add_request_dossier_notes(source,data+[invalid])
        self.assertTrue(all(not r["sections"] for r in source.values()))
        self.assertEqual(add_request_dossier_notes(source,data),36)
        self.assertEqual(add_request_dossier_notes(source,data),0)

    def test_furia_follow_up_is_individually_sourced(self):
        rows = review()["dossiers"]
        dossiers = {r["id"]: {"sections": [], "sources": []} for r in rows}
        add_request_dossier_notes(dossiers, rows)
        furia = dossiers["vehicles/piccia-furia"]
        self.assertEqual(len(furia["sections"][0]["blocks"]), 2)
        claim = furia["sections"][0]["blocks"][1]
        self.assertEqual(claim["claim_source"]["status"], "reported")
        self.assertIn("Nine1Nine", claim["text"])
        self.assertIn(claim["claim_source"]["url"], {s["url"] for s in furia["sources"]})
        self.assertTrue(all(len(r["sections"][0]["blocks"]) == 1 for k,r in dossiers.items() if k != "vehicles/piccia-furia"))
