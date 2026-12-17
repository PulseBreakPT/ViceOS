from copy import deepcopy
import unittest

from playable_sports_notes import AIMING_FIX_NOTES, AIMING_FIX_SOURCE, COUNTERS, NOTES, append_sports_notes


class PlayableSportsNotes(unittest.TestCase):
    def dossiers(self):
        return {key: {"name": row[0], "sections": [{"title": "Original", "blocks": []}], "sources": []}
                for key, row in NOTES.items()}

    def test_scoped_independent_review_is_idempotent(self):
        entries = self.dossiers()
        self.assertEqual(append_sports_notes(entries), 5)
        self.assertEqual(append_sports_notes(entries), 0)
        for key, entry in entries.items():
            prev, new = entry["sections"]
            self.assertEqual(prev["title"], "Original")
            self.assertFalse(new["spoiler"])
            self.assertEqual(new["blocks"][0]["claim_source"]["url"], NOTES[key][3])
            extra = {"guides/completion-reference-mini-golf": 6, "outfits/dino-golf-cap-clothing-pickups-013": 1}.get(key, 0)
            self.assertEqual(len(new["blocks"]), (2 if key in COUNTERS else 1) + extra + int(key in AIMING_FIX_NOTES))
            official_aiming = [b for b in new["blocks"]
                               if (b.get("claim_source") or {}).get("url") == AIMING_FIX_SOURCE["url"]]
            self.assertEqual(len(official_aiming), int(key in {
                "guides/completion-reference-mini-golf", "guides/completion-reference-pool",
            }))
            if official_aiming:
                self.assertEqual(official_aiming[0]["claim_source"]["status"], "official")
                self.assertIn("November 30", official_aiming[0]["text"])
                self.assertIn(AIMING_FIX_SOURCE, entry["sources"])
        golf = entries["guides/completion-reference-mini-golf"]["sections"][-1]
        self.assertIn("traditional play documented", golf["blocks"][0]["text"])
        self.assertNotIn("not make full golf", golf["blocks"][0]["text"])
        fields = golf["blocks"][-4:]
        self.assertIn("Hole Camera", fields[0]["text"])
        self.assertIn("one stroke", fields[1]["text"])
        self.assertIn("King Gator Cap", fields[2]["text"])
        self.assertIn("same entrance booth", fields[2]["text"])
        self.assertIn("Scaly Slalom", fields[3]["text"])
        golf_sources = {x["url"] for x in entries["guides/completion-reference-mini-golf"]["sources"]}
        self.assertTrue(all(b["claim_source"]["url"] in golf_sources for b in fields))
        cap = entries["outfits/dino-golf-cap-clothing-pickups-013"]["sections"][-1]
        self.assertIs(cap["blocks"][-1]["track"], False)
        self.assertEqual([x["map_pin"] for x in cap["blocks"][-1]["items"]], ["clothing-pickups-013", "mini-golf-001"])

    def test_guard_does_not_overwrite_newer_content(self):
        entries = self.dossiers()
        key = "guides/completion-reference-pool"
        entries[key]["sections"].append({"title": NOTES[key][1], "blocks": [{"t": "p", "text": "Other source."}]})
        before = deepcopy(entries)
        with self.assertRaises(ValueError):
            append_sports_notes(entries)
        self.assertEqual(entries, before)
