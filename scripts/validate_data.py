"""Offline checks for the committed ViceOS content and catalogue."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
import catalog
import records

files = sorted((ROOT / "backend").rglob("*.json"))
assert files, "No JSON data found"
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
