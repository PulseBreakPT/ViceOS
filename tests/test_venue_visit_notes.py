import copy
import unittest

from venue_visit_notes import NOTES, SOURCE, append_venue_notes


class VenueVisitTests(unittest.TestCase):
    def fixtures(self):
        rows = [{"category": "businesses", "slug": slug, "name": name, "map": {"pin": pin}}
                for slug, name, pin, *_ in NOTES]
        records = {("businesses", row["slug"]): {
            "key": "businesses", "slug": row["slug"], "name": row["name"],
            "sections": [{"title": "Original"}],
            "sources": [{"url": "https://example.com/existing"}]} for row in rows}
        return rows, records

    def test_scoped_overlay_is_idempotent_and_preserves_credit(self):
        rows, records = self.fixtures()
        append_venue_notes(records, rows)
        for record in records.values():
            self.assertEqual(len(record["sections"]), 2)
            self.assertEqual(record["sections"][0], {"title": "Original"})
            self.assertEqual(record["sources"][0]["url"], "https://example.com/existing")
            self.assertEqual(record["sources"][1]["url"], SOURCE)
        before = copy.deepcopy(records)
        append_venue_notes(records, rows)
        self.assertEqual(records, before)

    def test_clarissa_link_opens_canonical_landmark_dossier(self):
        rows, records = self.fixtures()
        append_venue_notes(records, rows)
        el_jardin = records[("businesses", "el-jardin-bar-086")]
        self.assertEqual(el_jardin["sections"][-1]["blocks"][-1]["items"], [
            {"title": "Clarissa Hotel landmark", "ref": ["landmarks", "clarissa-hotel-l569"]},
        ])

    def test_reject_wrong_marker_missing_and_spoiler_records(self):
        rows, records = self.fixtures()
        only = rows[:3]
        only[0]["map"] = {"pin": only[1]["map"]["pin"]}
        records[("businesses", only[1]["slug"])]["spoiler"] = True
        del records[("businesses", only[2]["slug"])]
        before = copy.deepcopy(records)
        append_venue_notes(records, only)
        self.assertEqual(records, before)
