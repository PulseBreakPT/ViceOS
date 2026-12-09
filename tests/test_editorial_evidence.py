from copy import deepcopy
import json
import unittest

from data_intelligence import DataError
from editorial_evidence import generate, load_review, overlay_existing
from release_scope import preview_payloads


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.input = load_review()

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
