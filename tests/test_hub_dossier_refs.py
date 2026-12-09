import unittest
from hub_dossier_refs import overlay, HUB, CREDITS, load_rows

class HubDossierTests(unittest.TestCase):
    def row(self, slug="example", name="Example", **kw):
        return {"slug":slug,"name":name,"source":HUB+"characters/test.json",**kw}

    def test_snapshot_unique_counts(self):
        rows=load_rows()
        self.assertEqual(len(rows["characters"]),256)
        self.assertEqual(len(rows["vehicles"]),555)

    def test_reference_preserves_existing_image(self):
        records={("characters","example"):{"key":"characters","slug":"example","name":"Example","source":{"name":"Existing","url":CREDITS},"sections":[],"entity":{"image":"original.jpg","extra":{"actor":"Performer"}}}}
        data={"characters":[self.row(summary="Original note.",photos=[{"url":"https://example.com/image.jpg","source":"https://example.com/page","credit":"Example"}])]}
        overlay(records,[],data)
        rec=records["characters","example"]
        self.assertEqual(rec["entity"]["image"],"original.jpg")
        self.assertEqual(len(rec["sections"]),1)
        self.assertEqual(len(rec["hub_dossier_references"]),1)
        overlay(records,[],data)
        self.assertEqual(len(rec["sections"]),1)
        self.assertEqual(len(rec["hub_dossier_references"]),1)

    def test_vehicle_identity_must_agree(self):
        records={}
        entity={"category":"vehicles","slug":"example","name":"Different"}
        report=overlay(records,[entity],{"vehicles":[self.row()]})
        self.assertEqual(report["vehicles_unresolved"],1)
        self.assertEqual(records,{})

    def test_new_role_needs_exact_credit_and_source(self):
        row=self.row(credit={"role":"Example","performer":"Person"},sources=[CREDITS])
        records={}
        report=overlay(records,[],{"characters":[row]})
        self.assertEqual(report["new_cast_roles"],1)
        rec=records["characters","example"]
        self.assertEqual(rec["status"],"community")
        self.assertNotIn("image",rec["entity"])

    def test_performer_alone_is_not_identity(self):
        records={("characters","existing"):{"name":"Existing","entity":{"extra":{"actor":"Person"}}}}
        row=self.row(credit={"role":"Example","performer":"Person"},sources=[CREDITS])
        self.assertEqual(overlay(records,[],{"characters":[row]})["characters_unresolved"],1)
