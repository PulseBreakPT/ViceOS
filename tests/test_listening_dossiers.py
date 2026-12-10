"""Station identity, official provenance and confirmed vs alternate posters."""

from copy import deepcopy
import unittest

import catalog
from listening_dossiers import CREDITS, add_station_editorial, add_playlist_editorial, add_playlist_notes, load


class ListeningDossierTests(unittest.TestCase):
    def test_existing_pins_only(self):
        _, old, _, _ = catalog.base_entities(include_legacy=False)
        new = deepcopy(old)
        add_playlist_notes(new)
        changed = {b["id"] for a,b in zip(old,new) if a != b}
        self.assertEqual(changed, {f"playlist-{n:03}" for n in range(1,8)})
        self.assertEqual([p["id"] for p in old], [p["id"] for p in new])
        for a,b in zip(old,new):
            if a["id"] not in changed:
                continue
            self.assertEqual({k:v for k,v in b.items() if k != "reference_source"} | {"description": a["description"]}, a)
            self.assertEqual("powerpyx.com" in b["reference_source"]["url"], b["id"] not in {"playlist-005","playlist-006"})

    def test_station_dossiers_are_native_and_sniper_has_four_scans(self):
        off = catalog.load("official.json")
        rec = {"collectibles/playlist":{"sections":[]}, "guides/completion-reference-playlists":{"sections":[]}}
        add_station_editorial(rec, off["radio"])
        add_playlist_editorial(rec)
        self.assertEqual(len(rec), 9)
        self.assertEqual(sum(r["count"] for r in load("rockstar_radio_dossiers")), 253)
        self.assertEqual(len(rec["collectibles/playlist"]["sections"][-1]["blocks"][-1]["items"]),5)
        for s in off["radio"]:
            row=rec["radio",s["slug"]]
            self.assertEqual(row["name"],s["name"])
            self.assertEqual(row["source"]["url"],CREDITS)
            self.assertEqual(row["status"],"official")
            self.assertEqual(len(row["sections"][-1]["blocks"][-1]["items"]),2)
