import unittest
from hub_editorial import overlay

class HubEditorialTests(unittest.TestCase):
    def test_existing_alias_and_idempotence(self):
        entry={"key":"animals","slug":"black-drum","aliases":["black-drum-fish"],"source":"https://github.com/PulseBreakPT/hub","article":{"lede":"Try saltwater tackle.","sections":[["Fishing","Check the prompt."]]}}
        snapshot={"hub_revision":"test","entries":[entry]}
        entity={"category":"animals","slug":"black-drum-fish","name":"Black Drum","source":{"name":"Existing","url":"https://example.com/fish"}}
        records={}
        self.assertEqual(overlay(records,[entity],snapshot)["created"],1)
        rec=records[("animals","black-drum-fish")]
        self.assertEqual(len(rec["sections"][0]["blocks"]),2)
        overlay(records,[entity],snapshot)
        self.assertEqual(len(rec["sections"]),1)
        self.assertEqual(len(rec["sources"]),2)
        self.assertEqual(overlay({},[],snapshot)["unmatched"],1)
