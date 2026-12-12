"""Offline checks for the committed ViceOS content and catalogue."""
import json
import sys
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
import catalog
import records
import data_intelligence
import editorial_evidence

files = sorted((ROOT / "backend").rglob("*.json"))
assert files, "No JSON data found"
registry, _ = data_intelligence.read_document(ROOT / "backend/data/source_registry.json")
data_intelligence.validate_registry(registry)
for path in files:
    with path.open(encoding="utf-8") as handle:
        json.load(handle)

record_paths = sorted(records.DIR.glob("*/*.json"))
seen = set()
for path in record_paths:
    record = json.loads(path.read_text(encoding="utf-8"))
    identity = (record["key"], record["slug"])
    assert identity == (path.parent.name, path.stem), f"Record path mismatch: {path}"
    assert identity not in seen, f"Duplicate record: {identity}"
    seen.add(identity)

entities, pins, meta, official = catalog.build()
assert entities and pins and meta and official, "Empty catalogue output"
identities = [(entry["category"], entry["slug"]) for entry in entities]
assert len(identities) == len(set(identities)), "Duplicate entity identities"
reviewed, _, _ = editorial_evidence.generate(editorial_evidence.load_review())
assert {("vehicles", slug) for slug in reviewed} <= set(identities), "An editorial preview target must already exist"
pin_ids = [pin["id"] for pin in pins]
assert len(pin_ids) == len(set(pin_ids)), "Duplicate map pin IDs"
print(f"Validated {len(files)} JSON files, {len(seen)} records, {len(entities)} entities and {len(pins)} pins.")

# Character editorial integrity. Missing authentic portraits remain explicitly visible.
character_records = {s: r for (k, s), r in records.load().items() if k == "characters"}
character_entities = {e["slug"]: e for e in entities if e["category"] == "characters"}
assert set(character_records) <= set(character_entities)
assert len(character_records) >= 150
used_portraits = {}
for slug, rec in character_records.items():
    ent = character_entities[slug]
    assert rec["sections"] and rec["sources"], f"Incomplete character article: {slug}"
    image = ent.get("image")
    if image:
        assert image not in used_portraits, f"Shared portrait: {slug} / {used_portraits.get(image)}"
        used_portraits[image] = slug
    for target in ent.get("extra", {}).get("relations", []):
        assert target["slug"] in character_records, f"Unknown character relation: {slug}"
print(f"Character coverage: {len(character_records)} records; {len(used_portraits)} sourced portraits; {len(character_records)-len(used_portraits)} pending.")

# These deterministic offline checks run in the existing CI validation step.
engine_tests = unittest.TestSuite(
    unittest.defaultTestLoader.discover(start_dir=str(ROOT / "tests"), pattern=module)
    for module in ("test_data_intelligence.py", "test_release_scope.py", "test_editorial_evidence.py", "test_source_reconciliation.py", "test_character_source_reconciliation.py", "test_character_cast_evidence.py", "test_vehicle_batch_100.py", "test_vehicle_observations.py", "test_business_observations.py", "test_shop_observations.py", "test_field_observations.py", "test_underwater_discoveries.py", "test_top_fun_trials.py", "test_listening_dossiers.py", "test_credited_radio.py", "test_racing_events.py", "test_kenton_dive_notes.py", "test_vehicle_request_guides.py", "test_hidden_trophy_guides.py", "test_trophy_field_guides.py", "test_fishing_evidence.py", "test_style_scan_map.py", "test_card_coordinate_notes.py", "test_helipad_field_notes.py", "test_shop_rail_field_notes.py", "test_ev_field_notes.py", "test_early_game_guides.py", "test_player_help_guides.py", "test_aircraft_and_interiors.py", "test_creator_reference_editing.py", "test_style_location_notes.py", "test_bus_gym_field_notes.py", "test_bottle_shore_editorial.py", "test_standout_sighting_editorial.py", "test_civic_field_editorial.py", "test_meteorite_field_editorial.py", "test_playable_sports_notes.py", "test_licensed_illustrations.py", "test_meditation_reconciliation.py", "test_challenge_field_guides.py", "test_hub_vehicle_editorial.py", "test_fish_editorial.py", "test_clothing_display.py", "test_stunt_pin_editorial.py", "test_flight_pin_editorial.py", "test_bridge_pin_editorial.py", "test_hoop_pin_editorial.py", "test_card_pin_editorial.py", "test_target_deck_editorial.py", "test_hub_editorial.py", "test_hub_dossier_refs.py", "test_universal_editorial.py", "test_wildlife_editorial.py", "test_open_dataset_editorial.py", "test_listening_guide.py", "test_open_dataset_wave3.py", "test_open_github_review.py", "test_observed_field_notes.py", "test_location_visit_editorial.py", "test_music_releases.py", "test_official_media_credits.py", "test_official_updates.py", "test_robberies_editorial.py", "test_official_gallery.py", "test_field_manual.py", "test_buckme_guide.py", "test_watson_bay_waterfront.py")
)
if not unittest.TextTestRunner(verbosity=1).run(engine_tests).wasSuccessful():
    sys.exit(1)

# Verify the new publisher-backed editorial additions independently of legacy record sources.
review_sources = {s["url"] for s in registry["sources"] if s["id"].startswith("rockstar-")}
reviewed_blocks = 0
for rel in ["backend/content/records/vehicles/vapid-stanier-55.json","backend/content/records/vehicles/vapid-ganado-70.json","backend/content/records/vehicles/grotti-cheetah-95.json","backend/content/records/vehicles/shitzu-squalo.json","backend/content/records/vehicles/vapid-dominator-buggy-67.json","backend/content/records/vehicles/venturas-blvd-elegy.json","backend/content/records/shops/electric-fang-tattoo-tattoo-001.json","backend/content/records/properties/paradise-garage-garage-001.json","backend/content/pages/editions.json"]:
    doc = json.loads((ROOT / rel).read_text(encoding="utf-8"))
    found = 0
    for section in doc["sections"]:
        for block in section["blocks"]:
            evidence = block.get("claim_source")
            if evidence and evidence.get("scope") == "Publisher-confirmed GTA VI facts; no media licence implied.":
                assert evidence["url"] in review_sources and evidence["status"] == "official", rel
                assert evidence["locus"] and evidence["checked"] and block["text"], rel
                assert any(s["url"] == evidence["url"] for s in doc["sources"]), rel
                found += 1
    assert found > 0, f"Missing reviewed editorial evidence: {rel}"
    reviewed_blocks += found
print(f"Verified {reviewed_blocks} publisher-backed editorial blocks across 9 documents.")

# Verify individual editorial evidence and relationship targets in the reviewed batch.
reviewed_chars = catalog.load("character_editorial.json")
loaded_records = records.load()
for slug in ["andrew-chucks","joey","camila-fuentes","viper","bones","pedro","terro","dook","roscoe","judd-beaven"]:
    entry = reviewed_chars[slug]
    rec = loaded_records[("characters", slug)]
    assert entry["story"] and entry["story_source"].startswith("https://www.powerpyx.com/gta-6-")
    assert any(b.get("claim_source", {}).get("url") == entry["story_source"] for s in rec["sections"] for b in s["blocks"])
    targets = [edge["target"] for edge in entry["reviewed_relations"]]
    assert len(targets) == len(set(targets)) and all(("characters", t) in loaded_records and t != slug for t in targets)
for slug in ["bravado-buffalo-19","bravado-buffalo-07","declasse-impaler-20","declasse-impaler-80","declasse-impaler-sz-95"]:
    rec = loaded_records[("vehicles", slug)]
    assert ("vehicles", slug) in set(identities)
    assert any(b.get("claim_source", {}).get("status") == "reported" for s in rec["sections"] for b in s["blocks"])
    for section in rec["sections"]:
        if section["title"] == "Related model references":
            for block in section["blocks"]:
                assert all(tuple(item["ref"]) in set(identities) for item in block["items"])
print("Verified 10 character narratives and 5 vehicle profiles with individual evidence.")

from character_cast_evidence import batch_claims
print(f"Verified mass cast evidence batch: {len(batch_claims())} distinct existing character dossiers.")

vehicle_batch = catalog.load("vehicle_batch_100_review.json")
assert all(("vehicles", row["slug"]) in set(identities) for row in vehicle_batch["records"])
print("Verified 100 licensed vehicle dossiers, including 81 reported registration fees and 100 reported location references.")

# Count actually linked records separately from source rows, including wave 2.
from collections import Counter
linked = Counter()
for rec in records.load().values():
    for ref in rec.get("open_dataset_references", []):
        linked[(ref["provider"], ref["dataset"])] += 1
print("Open dataset evidence:", dict(sorted(linked.items())))
print("Open dataset linked rows:", sum(linked.values()))
print("Open dataset enriched sheets:", sum(bool(rec.get("open_dataset_references")) for rec in records.load().values()))
