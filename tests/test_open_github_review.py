import unittest
from open_github_review import overlay, LICENSE

class GithubReviewTest(unittest.TestCase):
    def test_exact_identity_idempotent_and_no_new_records(self):
        base=[{"category":"missions","slug":"one","name":"One"},{"category":"missions","slug":"two","name":"Two"}]
        records={("missions","one"):{"name":"One","sources":[]}}
        doc={"licence":"CC0-1.0","licence_url":LICENSE,"source":"https://github.com/example/example/tree/abc/data","rows":[{"category":"missions","slug":"one","name":"One","source_file":"missions.json","source_urls":["https://example.com/one"]},{"category":"missions","slug":"two","name":"Two","source_file":"missions.json","source_urls":["https://example.com/two"]}]}
        self.assertEqual(overlay(records,base,doc),1)
        self.assertEqual(overlay(records,base,doc),0)
        self.assertEqual(len(records),1)
        self.assertEqual(len(records[("missions","one")]["open_dataset_references"]),1)
        self.assertEqual(len(records[("missions","one")]["sources"]),2)
