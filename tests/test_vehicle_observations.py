"""Verify vehicle observations remain editorial, scoped and idempotent."""

from copy import deepcopy
import unittest
from unittest.mock import patch

import catalog
from vehicle_observations import (TITLE, add_vehicle_observations, add_vehicle_profiles,
                                 observations)


class VehicleObservationTests(unittest.TestCase):
    def test_only_reviewed_blank_panels_are_extended(self):
        rows = observations()
        with patch("vehicle_observations.add_vehicle_observations"):
            _, before, _, _ = catalog.base_entities(include_legacy=False)
        _, after, _, _ = catalog.base_entities(include_legacy=False)
        old = {r["id"]: r for r in before}
        new = {r["id"]: r for r in after}
        self.assertEqual(list(old), list(new))
        reviewed = {r["id"]: r for r in rows}
        self.assertEqual({k for k in old if old[k] != new[k]}, set(reviewed))
        for key, row in reviewed.items():
            self.assertFalse(old[key].get("description"))
            self.assertEqual(new[key]["description"], row["description"])
            self.assertTrue(new[key]["reference_source"]["url"].endswith("/" + row["evidence"]))
            self.assertEqual({k:v for k,v in new[key].items() if k not in ("description","reference_source")},
                             {k:v for k,v in old[key].items() if k != "description"})
        before_again = deepcopy(after)
        add_vehicle_observations(after)
        self.assertEqual(after, before_again)

    def test_existing_gallery_sections_and_credit_preserved(self):
        rows = observations()
        row = rows[0]
        slug = row["slug"]
        key = f"vehicles/{slug}"
        credit = {"name":"Existing credit", "url":"https://example.test/credits"}
        previous = {"title":"History", "blocks":[{"t":"p", "text":"Keep"}]}
        dossiers = {key: {"key":"vehicles", "slug":slug, "media_only":True,
                          "sections":[previous], "summary":"Original intro",
                          "gallery":[{"src":"/existing.jpg"}], "sources":[credit]}}
        add_vehicle_profiles(dossiers, [row])
        rec = dossiers[key]
        self.assertNotIn("media_only", rec)
        self.assertEqual(rec["summary"], "Original intro")
        self.assertEqual(rec["gallery"], [{"src":"/existing.jpg"}])
        self.assertEqual(rec["sections"][0], previous)
        self.assertEqual(rec["sections"][1]["title"], TITLE)
        self.assertEqual(rec["sections"][1]["blocks"][0]["text"], row["description"])
        self.assertEqual(rec["sources"][0], credit)
        saved = deepcopy(dossiers)
        add_vehicle_profiles(dossiers, [row])
        self.assertEqual(dossiers, saved)
        with self.assertRaises(ValueError):
            add_vehicle_profiles(dossiers, [{**row, "evidence":"different-vehicle.jpg"}])
        self.assertEqual(dossiers, saved)


class StandoutCollectionFieldNotesTest(unittest.TestCase):
    def test_collection_adds_individual_notes_without_erasing_sightings(self):
        from standout_collection_field_notes import SOURCES, RAMPANT_SOURCE, CEREZA_SOURCE, LOCATION_OVERRIDES, SUPPORT, append_notes
        from vehicle_observations import add_vehicle_profiles

        dossiers = {}
        add_vehicle_profiles(dossiers)
        original = {key: list(dossiers[key]["sections"]) for key in
                    ("vehicles/bloodbath-phoenix", "vehicles/red-hot-hustler", "vehicles/charred-toros",
                     "vehicles/finns-reclaimer", "vehicles/truther-burrito",
                     "vehicles/myways-manchez", "vehicles/westbound-azure")}
        dossiers["vehicles/bloodbath-phoenix"]["gallery"] = [{"src": "/keep.webp"}]
        append_notes(dossiers)
        append_notes(dossiers)
        allowed = {*SOURCES.values(), *LOCATION_OVERRIDES.values()}
        actual = {key for key, row in dossiers.items() if any(
            b.get("claim_source", {}).get("url") in allowed
            for s in row["sections"] for b in s["blocks"])}
        retro = {
            "applesauce-bobcat": "standout-vehicle-294",
            "holdout-sungrazer": "standout-vehicle-032",
            "meteor-duster": "standout-vehicle-162",
            "oubliette-coquette": "standout-vehicle-288",
            "magma-cliffhanger": "standout-vehicle-070", "obsidian-sovereign": "standout-vehicle-293",
            "silver-bullet-mallard": "standout-vehicle-199", "spiderweb-coquette": "standout-vehicle-107",
            "springtime-sungrazer": "standout-vehicle-253",
        }
        self.assertEqual(len(actual), 190)
        actual_retro = {}
        for key in actual:
            for sec in dossiers[key]["sections"]:
                if any(block.get("claim_source", {}).get("url") == SOURCES["Retro"] for block in sec["blocks"]):
                    self.assertNotIn(key, actual_retro)
                    actual_retro[key] = [item["map_pin"] for block in sec["blocks"] if block["t"] == "list"
                                         for item in block["items"] if "map_pin" in item]
        self.assertEqual(actual_retro, {"vehicles/" + slug: [pin] for slug, pin in retro.items()})
        fine_slugs = ('pop-art-cypher', 'king-of-swing-youga', 'elven-queen-youga', 'flower-powered-rancher', 'flower-child-woodland', 'dot-matrix-dibnah', 'street-art-squalo', 'tap-tap-walton', 'third-eye-youga', 'trippin-picador', 'splattered-vitello', 'hung-carbon-rs')
        self.assertEqual({key for key, row in dossiers.items() if any(
            b.get("claim_source", {}).get("url") == SOURCES["Fine Art"]
            for sec in row["sections"] for b in sec["blocks"])},
            {"vehicles/" + slug for slug in fine_slugs})
        for slug in fine_slugs:
            refs = [src["url"] for src in dossiers["vehicles/" + slug]["sources"]]
            self.assertEqual(refs.count(SOURCES["Fine Art"]), 1)
            self.assertTrue(all(refs.count(url) == 1 for url in SUPPORT[slug]))
        self.assertEqual({key for key, row in dossiers.items() if any(
            b.get("claim_source", {}).get("url") == SOURCES["Leonida Man"]
            for sec in row["sections"] for b in sec["blocks"])},
            {"vehicles/big-cat-furia", "vehicles/partytime-caddy",
             "vehicles/ghosts-exposed-parkland", "vehicles/erotic-journey", "vehicles/rudolph-tao",
             "vehicles/flamingo-bobcat", "vehicles/punk-putter-caddy"})
        for slug in ("big-cat-furia", "partytime-caddy", "ghosts-exposed-parkland", "erotic-journey", "rudolph-tao", "flamingo-bobcat", "punk-putter-caddy"):
            refs = [src["url"] for src in dossiers["vehicles/" + slug]["sources"]]
            self.assertEqual(refs.count(SOURCES["Leonida Man"]), 1)
            self.assertTrue(all(refs.count(url) == 1 for url in SUPPORT[slug]))
        tropic = dossiers["vehicles/tropic-dawn-youga"]
        uri = LOCATION_OVERRIDES["tropic-dawn-youga"]
        [note] = [b for sec in tropic["sections"] for b in sec["blocks"]
                  if b.get("claim_source", {}).get("url") == uri]
        self.assertIn("New Wave Customs", note["text"])
        self.assertEqual(note["claim_source"]["status"], "reported")
        refs = [src["url"] for src in tropic["sources"]]
        self.assertTrue(all(refs.count(url) == 1 for url in [uri, *SUPPORT["tropic-dawn-youga"]]))
        for slug, landmark in (("circles-of-hell-youga", "Gellhorn Avenue"),
                               ("interdimensional-youga", "campsite"),
                               ("acid-youga", "Fort Acid")):
            record = dossiers["vehicles/" + slug]
            uri = LOCATION_OVERRIDES[slug]
            [note] = [b for sec in record["sections"] for b in sec["blocks"]
                      if b.get("claim_source", {}).get("url") == uri]
            self.assertIn(landmark, note["text"])
            self.assertEqual(note["claim_source"]["status"], "reported")
            refs = [src["url"] for src in record["sources"]]
            self.assertTrue(all(refs.count(url) == 1 for url in [uri, *SUPPORT[slug]]))
        for slug, landmark in (
            ('lowrider-boomazoom', 'Dwindle Wood'),
            ('lowrider-caddy', 'pink Dwindle Wood condos'),
            ('donk-caddy', 'Waning Sands Marina'),
            ('donk-boomazoom', 'wooden bench'),
            ('beer-nuts-yosemite', 'Gellhorn Avenue'),
            ('lacewing-maverick', 'police station roof'),
            ('celebration-caddy', 'Punk Putter'),
            ('monster-futo', 'yellow SCOOP container'),
            ('speedy-boomazoom', 'El Gabeto Center'),
            ('diy-chavos', 'Jeudy’s Food Depot'),
            ('preachers-moocher', 'Macalister Gold Mine'),
            ('finns-reclaimer', 'Tallaloko Lake Road'),
            ('truther-burrito', 'Chestnut Drive'),
            ('myways-manchez', 'edge of the bridge'),
            ('westbound-azure', 'research-station dock'),
            ('donk-verus', 'waterfront scrapyard'),
        ):
            record = dossiers["vehicles/" + slug]
            uri = LOCATION_OVERRIDES[slug]
            [note] = [b for sec in record["sections"] for b in sec["blocks"]
                      if b.get("claim_source", {}).get("url") == uri]
            self.assertIn(landmark, note["text"])
            self.assertEqual(note["claim_source"]["status"], "reported")
            refs = [src["url"] for src in record["sources"]]
            self.assertTrue(all(refs.count(url) == 1 for url in [uri, *SUPPORT[slug]]))
        for group, count in (("Topper", 6), ("Girlypop", 11), ("Race Bikes", 6)):
            self.assertEqual(sum(any(
                b.get("claim_source", {}).get("url") == SOURCES[group]
                for sec in row["sections"] for b in sec["blocks"])
                for row in dossiers.values()), count)
        for slug in ("cotton-candy-devanity","glitterbomb-apoc","pink-champagne-caddy","shes-all-that-blista"):
            record = dossiers["vehicles/" + slug]
            matches = [b for sec in record["sections"] for b in sec["blocks"]
                       if b.get("claim_source", {}).get("url") == LOCATION_OVERRIDES[slug]]
            self.assertEqual(len(matches), 1)
            self.assertEqual(matches[0]["claim_source"]["status"], "reported")
            refs = [src["url"] for src in record["sources"]]
            self.assertTrue(all(refs.count(url) == 1 for url in SUPPORT[slug]))
        all_terrain = ("sludge-wraith-injection", "mountain-yosemite", "tactical-caddy",
                       "smuggler-caracara", "dirt-rocket-zombie-bobber",
                       "sandblasted-cliffhanger", "thicc-esskey", "blood-moon-bandito",
                       "cultivator-sandking", "flipside-enduro", "muckspreader-bandito", "chrome-street-blazer",
                       "black-moth-kamacho", "gunrunner-kamacho", "nancys-crawler", "brets-rebel")
        for slug in all_terrain:
            record = dossiers["vehicles/" + slug]
            expected = LOCATION_OVERRIDES.get(slug, SOURCES["All-Terrain"])
            claims = [b["claim_source"] for sec in record["sections"] for b in sec["blocks"]
                      if b.get("claim_source", {}).get("url") == expected]
            self.assertEqual(len(claims), 1, slug)
            self.assertEqual(claims[0]["status"], "reported")
            refs = [src["url"] for src in record["sources"]]
            self.assertTrue(all(refs.count(url) == 1 for url in SUPPORT[slug]), slug)
        self.assertNotIn("vehicles/survivor-riata", actual)
        self.assertNotIn("vehicles/vanessas-growler", actual)
        for slug in ("highwayman-sanchez", "kds-sfb-1000", "memorial-sanchez", "tropical-manchez"):
            self.assertNotIn("vehicles/" + slug, actual)
        crushed = dossiers["vehicles/crushed-velvet-double-t"]
        [note] = [b for sec in crushed["sections"] for b in sec["blocks"]
                  if b.get("claim_source", {}).get("url") == LOCATION_OVERRIDES["crushed-velvet-double-t"]]
        self.assertIn("Sound4Sound", note["text"])
        self.assertIn("south of the studio", note["text"])
        self.assertEqual(note["claim_source"]["status"], "reported")
        self.assertTrue(all(sum(s["url"] == url for s in crushed["sources"]) == 1
                            for url in SUPPORT["crushed-velvet-double-t"]))
        street = {key for key, row in dossiers.items() if any(
            b.get("claim_source", {}).get("url") == SOURCES["Street Racer"]
            for s in row["sections"] for b in s["blocks"])}
        self.assertEqual(len(street), 14)
        blinged = {key for key, row in dossiers.items() if any(
            b.get("claim_source", {}).get("url") == SOURCES["Blinged Up"]
            for s in row["sections"] for b in s["blocks"])}
        self.assertEqual(len(blinged), 14)
        self.assertTrue({"vehicles/booty-fcr-1000", "vehicles/gold-rush-tempesta"} <= blinged)
        self.assertNotIn("vehicles/freddies-dubsta", blinged)
        self.assertTrue({"vehicles/gold-scarab-windsor", "vehicles/queen-bee-paragon"} <= blinged)
        self.assertTrue({"vehicles/bloodless-jugular", "vehicles/pixel-elegy"} <= street)
        for slug in ("moses-sultan", "yagos-elegy", "venturas-blvd-elegy"):
            self.assertNotIn("vehicles/" + slug, street)
        self.assertNotIn("vehicles/diamond-jubilee", actual)
        self.assertNotIn("vehicles/preziosa-cheetah", actual)
        self.assertNotIn("vehicles/rainbow-ripple-l20s", actual)
        self.assertIn("vehicles/lacewing-maverick", actual)  # Its separately sourced rooftop note is now verified.
        self.assertEqual(len([key for key in actual if key.startswith("vehicles/driveshaft-")]), 8)
        self.assertNotIn("vehicles/burning-cypher", actual)
        self.assertNotIn("vehicles/malibu-zombie-bobber", actual)
        self.assertTrue({"vehicles/" + slug for slug in ("cereza-manana", "seafoam-picador", "sunrise-emperor", "teniente-manana", "verdant-buccaneer")} <= actual)
        self.assertEqual(dossiers["vehicles/cereza-manana"]["sections"][-1]["blocks"][0]["claim_source"]["url"], CEREZA_SOURCE)
        self.assertNotIn("vehicles/axanthic-transgressor", actual)
        for key, sections in original.items():
            self.assertEqual(dossiers[key]["sections"][:-1], sections)
        updated = dossiers["vehicles/bloodbath-phoenix"]
        self.assertEqual(updated["gallery"], [{"src": "/keep.webp"}])
        self.assertEqual(sum(r["url"] == SOURCES["Ripped & Shredded"] for r in updated["sources"]), 1)
        self.assertTrue(all("entity" not in dossiers[key] for key in actual))
        rampant = dossiers["vehicles/rampant-stallion"]
        self.assertEqual(rampant["sections"][-1]["blocks"][0]["claim_source"]["url"], RAMPANT_SOURCE)

    def test_rejects_unknown_source_before_mutating(self):
        import json
        from standout_collection_field_notes import DATA, LOCATION_OVERRIDES, append_notes
        for bad_url in ("https://example.com/unknown", LOCATION_OVERRIDES["glitterbomb-apoc"]):
            rows = json.loads((DATA / "standout_collection_field_notes.json").read_text())
            rows[-1]["section"]["blocks"][0]["claim_source"]["url"] = bad_url
            dossiers = {}
            with self.assertRaises(ValueError):
                append_notes(dossiers, rows)
            self.assertEqual(dossiers, {})
