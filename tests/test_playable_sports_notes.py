from copy import deepcopy
import unittest

from playable_sports_notes import COUNTERS, NOTES, append_sports_notes


class PlayableSportsNotes(unittest.TestCase):
    def dossiers(self):
        return {key: {"name": row[0], "sections": [{"title": "Original", "blocks": []}], "sources": []}
                for key, row in NOTES.items()}

    def test_scoped_independent_review_is_idempotent(self):
        entries = self.dossiers()
        self.assertEqual(append_sports_notes(entries), 4)
        self.assertEqual(append_sports_notes(entries), 0)
        for key, entry in entries.items():
            prev, new = entry["sections"]
            self.assertEqual(prev["title"], "Original")
            self.assertFalse(new["spoiler"])
            self.assertTrue(new["blocks"][0]["claim_source"]["url"].startswith("https://www.videogameschronicle.com/"))
            self.assertEqual(len(new["blocks"]), 2 if key in COUNTERS else 1)

    def test_guard_does_not_overwrite_newer_content(self):
        entries = self.dossiers()
        key = "guides/completion-reference-pool"
        entries[key]["sections"].append({"title": NOTES[key][1], "blocks": [{"t": "p", "text": "Other source."}]})
        before = deepcopy(entries)
        with self.assertRaises(ValueError):
            append_sports_notes(entries)
        self.assertEqual(entries, before)
