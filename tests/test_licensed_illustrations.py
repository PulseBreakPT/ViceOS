from copy import deepcopy
import unittest

from licensed_illustrations import append_licensed_illustrations, reviewed


class LicensedIllustrationsTest(unittest.TestCase):
    def test_only_exact_original_assets_are_allowed(self):
        rows = reviewed()
        self.assertEqual(len([r for r in rows if r["kind"] == "locator"]), 4)
        self.assertEqual(len([r for r in rows if r["kind"] == "icon"]), 8)
        altered = deepcopy(rows)
        altered[-1]["asset"] = "hq/unreviewed.svg"
        with self.assertRaises(ValueError):
            reviewed(altered)

    def test_preserve_dossier_media_and_repeated_runs(self):
        rows = reviewed()
        d = {r["key"]:{"name":r["name"],"gallery":[{"url":"original"}],"sections":[]} for r in rows}
        copy = deepcopy(d)
        self.assertEqual(append_licensed_illustrations(d), set(copy))
        self.assertFalse(append_licensed_illustrations(d))
        for key in copy:
            self.assertEqual(d[key]["gallery"],copy[key]["gallery"])
            self.assertEqual(d[key]["sections"][0]["blocks"][0]["t"],"licensed-illustration")
