"""Integrity checks for the offline ViceOS import gate."""
import json
from pathlib import Path
import tempfile
import unittest

import data_intelligence as d


def row(slug="elegy", name="Elegy", price=None):
    return {"slug": slug, "name": name, "price": price, "url": f"https://gtatown.com/garage/vehicles/{slug}"}


def envelope(*items):
    return {"url": "https://gtatown.com/creators/data/vehicles", "entries": list(items),
            "count": len(items), "fields": ["slug", "name", "price", "url"]}


def location(id, name, x=10, y=10):
    return {"id": id, "name": name, "x": x, "y": y, "kind": "building"}


class DataEngineTests(unittest.TestCase):
    def test_exact_row_is_idempotent(self):
        actual = envelope(row())
        report = d.compare_catalogue(actual, actual, "vehicles")
        self.assertEqual(report["identical"], 1)
        self.assertEqual(report["review"], [])
        self.assertEqual(d.compare_catalogue(actual, actual, "vehicles"), report)

    def test_conflict_retains_null_and_zero(self):
        report = d.compare_catalogue(envelope(row(price=0)), envelope(row()), "vehicles")
        self.assertEqual(report["field_conflicts"], {"price": 1})
        self.assertEqual(report["review"][0]["fields"], ["price"])
        self.assertNotIn("price", report["review"][0])

    def test_equivalent_name_is_review_only(self):
        report = d.compare_catalogue(envelope(row("elegy-special", " Élegy  ")), envelope(row()), "vehicles")
        self.assertEqual(report["possible_alias"], 1)
        self.assertEqual(report["review"][0]["candidate_ids"], ["elegy"])

    def test_no_automatic_removal(self):
        report = d.compare_catalogue(envelope(row()), envelope(row(), row("original")), "vehicles")
        self.assertEqual(report["not_in_source"], 1)
        self.assertEqual(report["identical"], 1)

    def test_count_mismatch_rejected(self):
        actual = envelope(row())
        actual["count"] = 2
        with self.assertRaises(d.DataError):
            d.compare_catalogue(actual, envelope(row()), "vehicles")

    def test_schema_drift_rejected(self):
        actual = envelope(row())
        actual["entries"][0]["new"] = "value"
        with self.assertRaises(d.DataError):
            d.compare_catalogue(actual, envelope(row()), "vehicles")

    def test_duplicate_slug_rejected(self):
        with self.assertRaises(d.DataError):
            d.compare_catalogue(envelope(row(), row()), envelope(row()), "vehicles")

    def test_empty_attachments_rejected(self):
        with self.assertRaises(d.DataError):
            d.compare_catalogue(envelope(), envelope(row()), "vehicles")

    def test_unsafe_input_rejected(self):
        for bad in ("../sample", "//item", "a\x00"):
            with self.subTest(bad=bad), self.assertRaises(d.DataError):
                d.identifier(bad)
        for url in ("javascript:alert(1)", "https://user:pass@gtatown.com", "https://gtatown.com\\@elsewhere.com", "http://gtatown.com"):
            with self.subTest(url=url), self.assertRaises(d.DataError):
                d.https_url(url)

    def test_nonfinite_and_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as td:
            f = Path(td)/"test.json"
            for value in ('{"x": NaN}', '{"x":1,"x":2}', '{'):
                f.write_text(value)
                with self.subTest(value=value), self.assertRaises(d.DataError):
                    d.read_document(f)

    def test_document_size_bounded(self):
        with tempfile.TemporaryDirectory() as td:
            f = Path(td)/"test.json"
            with f.open("wb") as stream:
                stream.truncate(d.MAX_BYTES+1)
            with self.assertRaises(d.DataError):
                d.read_document(f)

    def test_nearby_places_fail_closed(self):
        old = location("old", "Museum")
        proposed = location("new", "Museum Annex", 13, 10)
        _old, candidates, counts, _missing = d.plan_ogm([old, proposed], [old], [old], "locations")
        self.assertEqual(counts["identity_review"], 1)
        self.assertEqual(candidates, {})

    def test_distinct_licensed_candidate_omits_media_and_prose(self):
        old = location("old", "Museum")
        new = location("new", "Park", 90, 15) | {"screenshot": "asset", "description": "Original wording."}
        _old, candidates, counts, _ = d.plan_ogm([old, new], [old], [old], "locations")
        self.assertEqual(counts["distinct_reviewed_import_candidate"], 1)
        self.assertNotIn("screenshot", candidates["new"])
        self.assertEqual(candidates["new"]["description"], "")
        d.assert_distinct_selection({}, [candidates["new"]], [old])
        _, repeat, _, _ = d.plan_ogm([old, new], [old, candidates["new"]], [old, candidates["new"]], "locations")
        self.assertFalse(repeat)

    def test_selection_rejects_mutual_duplicates(self):
        old = location("old", "Museum")
        selected = [location("park", "Park", 90, 15), location("library", "Library", 92, 15)]
        with self.assertRaises(d.DataError):
            d.assert_distinct_selection({}, selected, [old])

    def test_creator_map_never_approved(self):
        a = location("place-L30", "Museum")
        data = {"url":"https://gtatown.com/creators/data/locations", "count":1, "entries":[
            {"slug":"museum-l30","name":"Museum","url":"https://gtatown.com/locations/museum-l30",
             "map_x":1234,"map_y":6789}]}
        result = d.compare_compiled_map(data, d.PlaceIndex([a]), "locations")
        self.assertEqual(result["approved"], 0)
        self.assertEqual(result["candidates"]["id_and_name"], 1)

    def test_external_source_always_explicit(self):
        doc={"schema_version":1,"sources":[{"id":"arbitrary","name":"Other","policy":"guessed"}]}
        with self.assertRaises(d.DataError):
            d.validate_registry(doc)

    def test_curated_landmark_plan_is_repeatable(self):
        origin = "https://github.com/example/data"
        snapshot = {"L1":["Museum, Beach",[0,0],[],"",[],[],["public"]]}
        claim = {"source_id":"L1","name":"Museum","game_x":0,"game_y":0,"description":"Exterior landmark."}
        review = {"source":origin,"checked":"2026-12-09","additions":[claim],"existing":[]}
        pins = [location("park", "Park")]
        report = d.verify_gtadb_review(snapshot, review, d.PlaceIndex(pins), origin)
        self.assertEqual(report[0]["status"], "addition_verified")
        self.assertEqual(
            d.verify_gtadb_review(snapshot, review, d.PlaceIndex(pins + [location("place-L1", "Museum", 512, 512)]), origin)[0]["status"],
            "already_added",
        )
        with self.assertRaises(d.DataError):
            d.verify_gtadb_review(snapshot, review, d.PlaceIndex(pins + [location("place-L1", "Unrelated", 512, 512)]), origin)
