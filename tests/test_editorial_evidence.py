from copy import deepcopy
import json
import unittest

from data_intelligence import DataError
from editorial_evidence import generate, load_review, overlay_existing
from release_scope import preview_payloads


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.input = load_review()

    def test_hdr_indicator_note_distinguishes_display_from_gps(self):
        from pathlib import Path

        path = Path(__file__).resolve().parents[1] / "backend/content/pages/guides-patch-symptom-checks.json"
        page = json.loads(path.read_text(encoding="utf-8"))
        [block] = [row for row in page["sections"] if row["heading"] == "Separate written route, turn sound and absent line"]
        self.assertEqual(block["status"], "official")
        self.assertIn("separate November 30 fix", block["body"][1])
        self.assertIn("minimap line", block["body"][0])
        self.assertIn("whether sound still plays", block["body"][1])
        urls = [url for _, url in block["links"]]
        self.assertEqual(len(urls), len(set(urls)))
        editorial_links = {url for url in urls if url.startswith("/")}
        self.assertEqual(editorial_links, {"/guides/hud"})
        external_sources = set(urls) - editorial_links
        self.assertEqual(external_sources, {
            "https://support.rockstargames.com/articles/2Xfk96a8GyQSMKFrogTzNL/gtavi-title-update-930-087-001-notes-ps5-xbox-series-x-or-s",
            "https://support.rockstargames.com/articles/4jUHNdP22SmaKSF8DWqhXC/how-to-change-grand-theft-auto-vi-settings",
            "https://support.rockstargames.com/articles/55qmovuRBfBiz4Sm5AW1Ma/rockstar-games-high-dynamic-range-hdr-troubleshooting",
        })
        self.assertTrue(external_sources <= {source["url"] for source in page["sources"]})

    def test_published_fields_and_confirmed_sources(self):
        rows, records, report = generate(self.input)
        self.assertEqual(len(rows), 4)
        self.assertEqual(report, {"published_claims": 24, "withheld_claims": 2, "relationship_pairs": 2})
        for row in rows.values():
            self.assertEqual(row["stats"], {})
        for d in records.values():
            self.assertEqual(len(d["field_provenance"]), 5)
            self.assertEqual(d["gallery"], [])
            c = d["sections"][0]["blocks"][0]["claim_source"]
            self.assertEqual(c["status"], "official")
            self.assertEqual(c["checked"], "2026-12-09")
            self.assertIn("www.rockstargames.com", c["url"])

    def test_unverified_values_not_in_export(self):
        self.input["editorials"][0]["claims"][-1]["text"] = "PRIVATE ASSERTION"
        self.assertNotIn("PRIVATE ASSERTION", json.dumps(generate(self.input)))
        self.assertNotIn("retail-price", json.dumps(preview_payloads()))

    def test_relations_are_bidirectional_and_typed(self):
        _, records, _ = generate(self.input)
        for src, entry in records.items():
            for section in entry["sections"]:
                for block in section["blocks"]:
                    for edge in block.get("items", []):
                        self.assertEqual(edge["relationship"], "same-edition")
                        target = edge["ref"][1]
                        back = records[target]["sections"][-1]["blocks"][0]["items"]
                        self.assertIn(src, [b["ref"][1] for b in back])

    def test_rejects_unknown_evidence_and_unstable_claims(self):
        for field, value in [("source_id", "arbitrary-source"), ("checked", "2026-02-31"), ("locus", "")]:
            data = deepcopy(self.input)
            data["editorials"][0]["claims"][0][field] = value
            with self.subTest(field=field), self.assertRaises(DataError):
                generate(data)

    def test_active_conflict_fails_closed(self):
        self.input["editorials"][0]["claims"].append({"field": "summary", "id": "other-summary", "status": "conflicting"})
        with self.assertRaises(DataError):
            generate(self.input)

    def test_rejects_edge_across_entitlements(self):
        self.input["relationships"][0]["to"] = "venturas-blvd-elegy"
        with self.assertRaises(DataError):
            generate(self.input)

    def test_missing_and_duplicate_relationships_are_rejected(self):
        original = self.input["relationships"][0]
        self.input["relationships"].append({"from": original["to"], "to": original["from"], "type": "same-edition"})
        with self.assertRaises(DataError):
            generate(self.input)
        self.input["relationships"][-1]["to"] = "absent"
        with self.assertRaises(DataError):
            generate(self.input)

    def test_existing_dossier_is_not_rewritten(self):
        original = {"summary": "Original copy", "sections": [{"title":"Keep it"}], "metrics":[]}
        target = {("vehicles","shitzu-squalo"): deepcopy(original)}
        overlay_existing(target)
        updated = target[("vehicles","shitzu-squalo")]
        self.assertEqual({k:v for k,v in updated.items() if k != "field_provenance"}, original)
        self.assertEqual(updated["field_provenance"]["listed reward"]["value"], "Ultimate Edition")
        self.assertNotIn("summary", updated["field_provenance"])
        again = deepcopy(target)
        overlay_existing(again)
        self.assertEqual(target, again)


class OfficialEditionEvidenceTests(unittest.TestCase):
    def test_entitlements_and_internal_item_links(self):
        from pathlib import Path
        import catalog
        root = Path(__file__).resolve().parents[1]
        official = json.loads((root / 'backend/data/official.json').read_text())
        data = official['editions']
        self.assertEqual(len(data['ultimate']['items']), 16)
        self.assertEqual(len(data['vintage']['items']), 3)
        self.assertEqual(len(data['buyerGuide']['links']), 8)
        self.assertEqual(len({link['url'] for link in data['buyerGuide']['links']}), 8)
        self.assertIn('2Xfk96a8GyQSMKFrogTzNL', data['buyerGuide']['links'][-1]['url'])
        self.assertIn('Xbox codes are not region-locked', data['buyerGuide']['items'][3]['text'])
        self.assertIn('one month of GTA+', data['buyerGuide']['items'][4]['text'])
        self.assertNotEqual(data['ultimate']['source'], data['vintage']['source'])
        self.assertTrue(all('rockstargames.com/VI/' in link['url'] for link in data['buyerGuide']['links'][:4]))
        self.assertTrue(all(link['url'].startswith('https://support.rockstargames.com/articles/') for link in data['buyerGuide']['links'][4:]))
        identities = {(e['category'], e['slug']) for e in catalog.build()[0]}
        items = data['ultimate']['items'] + data['vintage']['items'] + official['gtaplus']['benefits']
        refs = [(r['category'], r['slug']) for item in items for r in item.get('related', [])]
        self.assertEqual(len(refs), 11)
        self.assertEqual(len(set(refs)), len(refs))
        self.assertTrue(set(refs) <= identities)
        self.assertIn('active membership', official['gtaplus']['conditions'])

    def test_gtaplus_claiming_and_boost_toggle_are_distinct(self):
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        gta = json.loads((root / "backend/data/official.json").read_text())["gtaplus"]
        self.assertEqual(len(gta["benefits"]), 4)
        self.assertIn("active membership", gta["conditions"])
        help_ = gta["claimHelp"]
        for term in ("open Store", "Account, then Rockstar Games", "Some benefits cannot be toggled",
                     "does not cancel your membership"):
            self.assertIn(term, help_["text"])
        self.assertEqual({url for _, url in help_["links"]}, {
            "https://support.rockstargames.com/articles/xnog5TdRlbJNQosdltLFS/claiming-gta-benefits-in-grand-theft-auto-vi",
            "https://support.rockstargames.com/articles/26KW2dEj0DijhIBv89ZlO6/toggling-gta-benefits-off-and-on-in-grand-theft-auto-vi",
        })
        page = (root / "frontend/src/pages/Editions.jsx").read_text()
        self.assertIn('data-testid="edition-gtaplus-claim-help"', page)
        self.assertIn('gtaplus.claimHelp.links.map', page)

    def test_new_platform_claims_and_vintage_sheets_keep_their_evidence(self):
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        read = lambda rel: json.loads((root / ('backend/' + rel)).read_text())
        data = read('data/official.json')['editions']['buyerGuide']
        claims = {r['title']:r['text'] for r in data['items']}
        self.assertIn('does not skip the story milestone', claims['Find the reward in the game'])
        self.assertIn('December 8 patch fixed in-game Store tiles', claims['Find the reward in the game'])
        self.assertIn('purchasing account before paying again', claims['Find the reward in the game'])
        self.assertIn('March 31, 2027', claims['GTA+ launch month on PlayStation'])
        self.assertIn('within 180 days', claims['GTA+ launch month on Xbox'])
        self.assertIn('renews unless cancelled', claims['GTA+ launch month on Xbox'])
        for path, phrase, host in [
            ('vehicles/vapid-stanier-55', 'registered', 'allthings.how'),
            ('properties/shore-court-garage-garage-014', 'pale roll-up door', 'grandleonida.com'),
            ('outfits/dress-for-excess', 'Sequin Mini Dress', 'howtovideogame.com'),
        ]:
            item = read(f'content/records/{path}.json')
            b = item['sections'][-1]['blocks'][0]
            self.assertIn(phrase, b['text'])
            self.assertTrue(b['claim_source']['url'].startswith(f'https://{host}/'))
            self.assertEqual(b['claim_source']['status'], 'community')

    def test_stanier_display_overlay_retains_independent_provenance(self):
        from edition_claims import append_independent_stanier_claim, URL
        old = {'title':'Pictured configuration','blocks':[]}
        state = {'vehicles/vapid-stanier-55': {'sections':[old], 'gallery':['prior image']}}
        self.assertTrue(append_independent_stanier_claim(state))
        row = state['vehicles/vapid-stanier-55']
        self.assertEqual(row['sections'][0], old)
        self.assertEqual(row['sections'][1]['blocks'][0]['claim_source']['url'], URL)
        self.assertEqual(row['gallery'], ['prior image'])
        self.assertEqual(len(row['sources']), 1)
        self.assertFalse(append_independent_stanier_claim(state))
        self.assertFalse(append_independent_stanier_claim({}))

    def test_garage_evidence_stays_on_the_matching_property(self):
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        for slug, addon in [('paradise-garage-garage-001','ultimate-edition'), ('shore-court-garage-garage-014','vintage-vice-city')]:
            rec = json.loads((root / f'backend/content/records/properties/{slug}.json').read_text())
            self.assertEqual(rec['slug'], slug)
            b = rec['sections'][0]['blocks'][0]
            self.assertIn('weapon locker', b['text'])
            self.assertEqual(b['claim_source']['url'], 'https://www.rockstargames.com/VI/add-ons/' + addon)


class MissionPatchDossiersTest(unittest.TestCase):
    def test_december_mission_records_are_specific_and_spoiler_gated(self):
        from pathlib import Path
        ROOT = Path(__file__).resolve().parents[1]
        rows = json.loads((ROOT / "backend/data/gtatown_missions.json").read_text())["entries"]
        by_slug = {row["slug"]: row for row in rows}
        subjects = {"fully-catered": "duplicate listing", "power-play": "objective photos",
                    "the-cartel-heist": "checkpoint reload issue"}
        for slug, wording in subjects.items():
            r = json.loads((ROOT / f"backend/content/records/missions/{slug}.json").read_text())
            self.assertEqual((r["key"], r["slug"], r["name"]), ("missions", slug, by_slug[slug]["name"]))
            self.assertTrue(r["spoiler"] and by_slug[slug]["spoiler"])
            self.assertTrue(all(section["spoiler"] for section in r["sections"]))
            self.assertNotIn("entity", r, "Do not replace the live catalogue's mission entry")
            patch = next(s for s in r["sections"] if s["title"] == "What the December 8 update addressed")
            claim = patch["blocks"][0]["claim_source"]
            self.assertEqual(claim["status"], "official")
            self.assertEqual(claim["url"], r["source"]["url"])
            self.assertIn("December 8", claim["locus"])
            self.assertIn(wording, patch["blocks"][0]["text"])


class OptionalDatePatchEvidenceTest(unittest.TestCase):
    def test_optional_date_fix_matches_the_existing_spoiler_gated_card(self):
        from pathlib import Path

        root = Path(__file__).resolve().parents[1]
        rows = json.loads((root / "backend/data/gtatown_missions.json").read_text())["entries"]
        [row] = [row for row in rows if row["slug"] == "its-a-date"]
        record = json.loads((root / "backend/content/records/missions/its-a-date.json").read_text())
        self.assertEqual((record["slug"], record["name"]), (row["slug"], row["name"]))
        self.assertTrue(record["spoiler"] and row["spoiler"])
        self.assertTrue(all(section["spoiler"] for section in record["sections"]))
        self.assertNotIn("entity", record)
        claim = record["sections"][0]["blocks"][0]["claim_source"]
        self.assertEqual(claim["status"], "official")
        self.assertIn("November 30", claim["locus"])


class RetailGlitchRetestEvidenceTest(unittest.TestCase):
    def test_stash_bag_retest_is_not_presented_as_an_official_fix(self):
        from pathlib import Path

        root = Path(__file__).resolve().parents[1]
        guide = json.loads((root / "backend/content/pages/guides-glitches.json").read_text())
        [section] = [s for s in guide["sections"] if "stash-bag" in s["heading"]]
        self.assertEqual(section["status"], "community")
        claim = section["body"][0]
        self.assertIn("Xbox", claim)
        self.assertIn("December 8", claim)
        self.assertIn("could not reproduce", claim)
        self.assertIn("do not list this change", claim)
        self.assertIn("not confirmation about every platform", claim)
        self.assertTrue(section["links"][0][1].startswith("https://insider-gaming.com/"))
        self.assertEqual(section["links"][-1][1], "/guides/money-and-buckme")


class InGameHudMapRotationEvidenceTest(unittest.TestCase):
    def test_map_rotation_remains_distinct_from_controls_and_patch_symptoms(self):
        from pathlib import Path

        root = Path(__file__).resolve().parents[1]
        guide = json.loads((root / "backend/content/pages/guides-hud.json").read_text())
        [entry] = [s for s in guide["sections"] if "3D map" in s["heading"]]
        self.assertEqual(entry["status"], "official")
        self.assertIn("3D map inversion", entry["body"][0])
        self.assertIn("separately from inverting movement or camera look", entry["body"][0])
        self.assertIn("separate from the GPS", entry["body"][1])
        [source, symptoms] = entry["links"]
        self.assertEqual(source[1], guide["sources"][0]["url"])
        self.assertEqual(symptoms[1], "/guides/patch-symptom-checks")
        self.assertTrue((root / "backend/content/pages/guides-patch-symptom-checks.json").is_file())


    def test_notification_visibility_is_not_a_progress_repair(self):
        from pathlib import Path

        root = Path(__file__).resolve().parents[1]
        guide = json.loads((root / "backend/content/pages/guides-hud.json").read_text())
        [entry] = [s for s in guide["sections"] if "missing pop-up" in s["heading"]]
        self.assertEqual(entry["status"], "official")
        self.assertIn("HUD Notifications and Progress Notifications", entry["body"][0])
        self.assertIn("do not say changing notification settings repairs", entry["body"][1])
        self.assertIn("November 30", entry["body"][1])
        self.assertTrue(all(url in {s["url"] for s in guide["sources"]} for _, url in entry["links"]))


class LaunchFixesAtPointOfUseTest(unittest.TestCase):
    def test_phone_and_fitness_use_specific_dated_rockstar_notes(self):
        from pathlib import Path

        root = Path(__file__).resolve().parents[1]
        source = "https://support.rockstargames.com/articles/sN5pEdFYZdlvijKXd6xpJ/grand-theft-auto-vi-launch-updates-ps5-xbox-series-x-or-s"
        for slug, heading, wording, route in [
            ("phone-apps", "The phone works, but the story call never comes", "incoming calls that failed to trigger", "/guides/patch-symptom-checks"),
            ("fitness-and-gyms", "The deadlift bar will not start the exercise", "bar interaction", "/bugs"),
        ]:
            guide = json.loads((root / f"backend/content/pages/guides-{slug}.json").read_text())
            [section] = [s for s in guide["sections"] if s["heading"] == heading]
            self.assertEqual(section["status"], "official")
            self.assertIn("November 23", section["body"][0])
            self.assertIn(wording, section["body"][0])
            self.assertIn(source, {s["url"] for s in guide["sources"]})
            self.assertEqual([url for _, url in section["links"]], [source, route])
