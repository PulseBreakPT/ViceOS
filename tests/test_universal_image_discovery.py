import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from universal_image_discovery import audit,index_inventory,asset_key,prepared_still

class DiscoveryTests(unittest.TestCase):
    def test_exact_category_and_variant(self):
        tree=[{"type":"blob","path":"images/vehicles/Vapid-Stanier-55.webp","sha":"abc"},
              {"type":"blob","path":"images/ui/vapid-stanier-55.webp"},
              {"type":"blob","path":"images/vehicles/vapid-stanier-55.svg"}]
        result=index_inventory("xpbeats00-sudo/gta6-hq","rev",tree)
        self.assertEqual(len(result[("vehicles","vapid-stanier-55")]),1)
        self.assertNotIn(("vehicles","vapid-stanier"),result)
        self.assertNotIn(("weapons","vapid-stanier-55"),result)
        self.assertTrue(result[("vehicles","vapid-stanier-55")][0]["status"].startswith("pending"))
    def test_renderability(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)
            (path/"official-gtavi").mkdir()
            (path/"official-gtavi/a.webp").write_bytes(b"x")
            index={"a":{"cardMedia":True,"variants":{"480":"a.webp"}}}
            self.assertTrue(prepared_still("a","viceos-card:",index,path))
            self.assertFalse(prepared_still("a","official-url",index,path))
            self.assertFalse(prepared_still("a","viceos-banner:",index,path))
            (path/"official-gtavi/a.webp").unlink()
            self.assertFalse(prepared_still("a","viceos-card:",index,path))
            self.assertEqual(asset_key("https://example.com/VI/_next/static/media/a.jpg"),(None,None))
    def test_audit_separates_leads_spoilers_and_unresolved(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)
            (p/"catalog").mkdir()
            (p/"official-gtavi").mkdir()
            (p/"official-gtavi/a.webp").write_bytes(b"x")
            def write(rel,data): (p/rel).write_text(json.dumps(data))
            write("routes.json",{"routes":[]})
            write("records.json",{})
            write("catalog/vehicles.json",[
                {"category":"vehicles","slug":"one","name":"One"},
                {"category":"vehicles","slug":"two","image":"https://example.com/two.jpg"},
                {"category":"vehicles","slug":"three","spoiler":True}])
            report=audit(p,{"a":{"cardMedia":True,"variants":{"480":"a.webp"}}},
                {"entities":{"vehicles":{"one":"a"}}},p,{("vehicles","two"):[{"repo":"r","path":"two.jpg"}]})
            c=report["coverage"]["vehicles"]
            self.assertEqual(c["total"],3)
            self.assertEqual(c["prepared_still_reference"],1)
            self.assertEqual(c["missing_prepared_still"],1)
            self.assertEqual(c["with_discovery_lead"],1)
            self.assertEqual(c["spoiler_separate"],1)
            self.assertEqual(c["unresolved_reference"],1)

if __name__=="__main__": unittest.main()
