import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from release_preview_parity import compare

def manifest(*p):return {"routes":[{"path":x} for x in p]}
def rows(*s):return [{"category":"characters","slug":x} for x in s]
def body():return {"sections":[{"body":["Independent text."]}]}

class PreviewParityTest(unittest.TestCase):
    def test_same_id_with_rewritten_content_passes(self):
        r=compare(manifest("/a"),manifest("/a","/b"),{"/a":body()},{"/a":{"records":[{"name":"An independently verified record"}]}},rows("a"),rows("a","b"))
        self.assertTrue(r["can_promote_without_known_parity_loss"])
        self.assertEqual(r["new_routes"],["/b"])
    def test_higher_total_does_not_hide_loss(self):
        r=compare(manifest("/a","/b"),manifest("/a","/c"),{"/a":body()},{"/a":{"sections":[]}},rows("a","b"),rows("b","c","d"))
        self.assertFalse(r["can_promote_without_known_parity_loss"])
        self.assertEqual(r["missing_routes"],["/b"])
        self.assertEqual(r["empty_previous_pages"],["/a"])
        self.assertEqual(r["missing_entity_ids"],["characters/a"])
    def test_empty_or_duplicate_inputs_are_errors(self):
        with self.assertRaises(ValueError):
            compare(manifest("/a","/a"),manifest("/a"),{},{},rows("a"),rows("a"))
        with self.assertRaises(ValueError):
            compare(manifest("/a"),manifest("/a"),{},{},rows(),rows("a"))
if __name__=="__main__":unittest.main()
