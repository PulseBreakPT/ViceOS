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
            elif p["id"] == "wyman-car-006":
                self.assertIn("north of Grassrivers Cafe & Deli", p["description"])
                self.assertIn("open-sided canopy beside the orange-and-white barrel", p["description"])
                self.assertNotIn("behind the abandoned gas station", p["description"])
                self.assertEqual(p["reference_source"]["url"], "https://www.gamesradar.com/games/grand-theft-auto/gta-6-riata-locations-wyman/")
            elif previous.get("description"):
                self.assertTrue(p["description"].startswith(previous["description"]))
        manual = deepcopy(old["wyman-car-006"])
        manual["description"] = "Owner’s current wording"
        row = next(r for r in review()["pins"] if r["id"] == manual["id"])
        self.assertEqual(apply_request_pin_notes([manual], [row]), set())
        self.assertEqual(manual["description"], "Owner’s current wording")
        self.assertNotIn("reference_source", manual)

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
        self.assertTrue(all(len(r["sections"][0]["blocks"]) == 1 for k,r in dossiers.items()
                            if k != "vehicles/piccia-furia" and "wayfinding" not in next(t for t in rows if t["id"] == k)))

    def test_wyman_wayfinding_keeps_old_text_and_unique_individual_sources(self):
        rows = review()["dossiers"]
        ids = {"vehicles/axanthic-transgressor": "metal sunflower",
               "vehicles/survivor-riata": "brown house on stilts",
               "vehicles/endurance-mamba-gt": "Gruppe6",
               "vehicles/revival-kit-car": "Donnie’s Auto Repair"}
        self.assertEqual({r["id"] for r in rows if "wayfinding" in r}, set(ids))
        dossiers = {r["id"]: {"sections": [], "sources": []} for r in rows}
        bad = deepcopy(rows)
        next(r for r in bad if r["id"] == "vehicles/axanthic-transgressor")["wayfinding"]["locus"] = ""
        with self.assertRaises(ValueError):
            add_request_dossier_notes(dossiers, bad)
        self.assertTrue(all(not r["sections"] for r in dossiers.values()))
        add_request_dossier_notes(dossiers, rows)
        for key, landmark in ids.items():
            row = next(r for r in rows if r["id"] == key)
            record = dossiers[key]
            blocks = record["sections"][0]["blocks"]
            self.assertEqual(len(blocks), 3 if key == "vehicles/survivor-riata" else 2)
            original, detail = blocks[:2]
            self.assertEqual(original["text"], row["note"])
            self.assertIn(landmark, detail["text"])
            evidence = detail["claim_source"]
            self.assertTrue(evidence["url"].startswith("https://www.pcgamer.com/"))
            self.assertEqual(evidence["status"], "reported")
            self.assertEqual(sum(s["url"] == evidence["url"] for s in record["sources"]), 1)
        donor = dossiers["vehicles/survivor-riata"]["sections"][0]["blocks"]
        self.assertNotIn("last scan", donor[1]["text"])
        self.assertIn("Shoeless Keys scan", donor[2]["text"])
        self.assertIn("orange-and-white barrel", donor[2]["text"])
        cross_url = "https://www.gamesradar.com/games/grand-theft-auto/gta-6-riata-locations-wyman/"
        self.assertEqual(donor[2]["claim_source"]["url"], cross_url)
        self.assertEqual(donor[2]["claim_source"]["status"], "reported")
        self.assertEqual(sum(s["url"] == cross_url for s in dossiers["vehicles/survivor-riata"]["sources"]), 1)
        wrong = deepcopy(rows)
        other = next(r for r in wrong if r["id"] == "vehicles/axanthic-transgressor")
        other["visual_crosscheck"] = next(r["visual_crosscheck"] for r in rows if r["id"] == "vehicles/survivor-riata")
        fresh = {r["id"]: {"sections": [], "sources": []} for r in wrong}
        with self.assertRaises(ValueError):
            add_request_dossier_notes(fresh, wrong)
        self.assertTrue(all(not r["sections"] for r in fresh.values()))

        prior = deepcopy(dossiers)
        self.assertEqual(add_request_dossier_notes(dossiers, rows), 0)
        self.assertEqual(dossiers, prior)
