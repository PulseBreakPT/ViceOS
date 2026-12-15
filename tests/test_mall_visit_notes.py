import copy
import unittest

from mall_visit_notes import REVIEW, SOURCE, append_visit_notes


class MallVisitTests(unittest.TestCase):
    def fixtures(self):
        rows = [{"category": category, "slug": slug, "name": name, "map": {"pin": pin}}
                for category, slug, name, pin, *_ in REVIEW]
        records = {(row["category"], row["slug"]): {
            "key": row["category"], "slug": row["slug"], "name": row["name"],
            "sections": [{"title": "Original"}], "sources": [{"url": "https://example.com/source"}]}
            for row in rows}
        return rows, records

    def test_append_exact_notes_without_losing_existing_sections_or_sources(self):
        rows, records = self.fixtures()
        append_visit_notes(records, rows)
        for record in records.values():
            self.assertEqual(["Original", record["sections"][-1]["title"]],
                             [s["title"] for s in record["sections"]])
            self.assertEqual(SOURCE, record["sources"][-1]["url"])
            self.assertEqual("reported" if record["name"] == "Voodoo Tiki" else "observed",
                             record["sections"][-1]["blocks"][0]["claim_source"]["status"])

    def test_does_not_create_new_or_retarget_unverified_identity(self):
        rows, records = self.fixtures()
        last = rows.pop(0)
        rows[0]["map"] = {"pin": last["map"]["pin"]}
        records[(rows[1]["category"], rows[1]["slug"])]["spoiler"] = True
        del records[(rows[-1]["category"], rows[-1]["slug"])]
        before = copy.deepcopy(records)
        append_visit_notes(records, rows)
        self.assertEqual(before, records)

    def test_repeat_is_idempotent(self):
        rows, records = self.fixtures()
        append_visit_notes(records, rows)
        before = copy.deepcopy(records)
        append_visit_notes(records, rows)
        self.assertEqual(before, records)
