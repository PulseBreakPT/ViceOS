import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from site_intelligence import search_relevance, contextual_facets

class SSSIntelligenceTests(unittest.TestCase):
    def test_exact_synonyms_typo_and_unrelated(self):
        for query, title, expected in [
            ("Vehicles", "Vehicles", 0), ("cars", "Vehicles", 5),
            ("vehicels", "Vehicles", 6), ("wapon", "Weapon", 6),
            ("unrelated", "Vehicles", -1), ("São Paulo", "Sao-Paulo", 0),
        ]:
            with self.subTest(query=query):
                self.assertEqual(search_relevance(query, title), expected)

    def test_contextual_facets(self):
        rows = [{"facets": {"class": "Sports", "brand": "A"}},
                {"facets": {"class": "Sports", "brand": "B"}},
                {"facets": {"class": "SUV", "brand": "A"}}]
        self.assertEqual(contextual_facets(rows, {"class": ["Sports"], "brand": ["A"]}),
                         {"class": {"Sports": 1, "SUV": 1}, "brand": {"A": 1, "B": 1}})

if __name__ == "__main__":
    unittest.main()
