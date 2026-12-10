"""One identity per dive; never make up a pin or change saved progress."""

from copy import deepcopy
import unittest

import catalog
from underwater_discoveries import add_dive_sections, prepare_dives, rows


class UnderwaterDiscoveriesTests(unittest.TestCase):
    def test_existing_points_only(self):
        _, old, _, _ = catalog.base_entities(include_legacy=False)
        new = deepcopy(old)
        aliases = prepare_dives(new)
        self.assertEqual(len(aliases), 7)
        self.assertEqual(len([p for p in new if p["kind"] == "underwater"]) + len(aliases), 32)
        self.assertEqual([p["id"] for p in old], [p["id"] for p in new])
        self.assertEqual([p["id"] for p in new if p.get("discovery")],
                         [p["id"] for p in old if p["id"] in aliases])
        self.assertEqual(sum(a.get("description") != b.get("description") for a, b in zip(old, new)), 4)
        for previous, candidate in zip(old, new):
            self.assertEqual(tuple(previous[k] for k in ("kind","x","y","name")),
                             tuple(candidate[k] for k in ("kind","x","y","name")))
        broken = deepcopy(rows())
        broken[9]["local_name"] = "Unrelated wreck"
        with self.assertRaises(ValueError):
            prepare_dives(new, broken)

    def test_reference_not_relabelled_as_marker(self):
        source = rows()
        dossiers = {r["dossier"]: {"name": r["local_name"], "sections": []}
                    for r in source if "dossier" in r}
        dossiers["collectibles/underwater"] = {"sections": []}
        add_dive_sections(dossiers)
        rows_in_guide = dossiers["collectibles/underwater"]["sections"][-1]["blocks"][-1]
        self.assertFalse(rows_in_guide["track"])
        self.assertEqual(len(rows_in_guide["items"]), 33)
        freighter = rows_in_guide["items"][15]
        self.assertEqual(freighter["title"], "Freighter Wreck")
        self.assertNotIn("ref", freighter)
        self.assertIn("has not placed a pin", freighter["text"])
