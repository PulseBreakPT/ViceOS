import datetime as dt
import unittest
from scripts.github_autonomy import classify, compare_probes, source_freshness

class AutonomyTests(unittest.TestCase):
    def test_source_age(self):
        rows = source_freshness({"sources": [{"id": "a", "checked": "2026-01-01"},
                                             {"id": "b", "checked": "bad"},
                                             {"id": "c", "checked": "2026-01-30"}]},
                                dt.date(2026, 2, 1))
        self.assertEqual([x["review_due"] for x in rows], [True, True, False])

    def test_changes_require_two_valid_samples(self):
        self.assertEqual(compare_probes({"a": {"sample_sha256": "1"}, "b": {"error": "x"}},
                                        {"a": {"sample_sha256": "2"}, "b": {"sample_sha256": "3"}}), ["a"])

    def test_pr_classification(self):
        self.assertEqual(classify({"draft": True}), "draft")
        self.assertEqual(classify({"mergeable_state": "dirty"}), "dirty")
        self.assertEqual(classify({}), "review-and-ci")

if __name__ == "__main__":
    unittest.main()
