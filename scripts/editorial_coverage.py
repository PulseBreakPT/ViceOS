"""Deterministic coverage inventory for vehicle and character research; no external data copied."""
import json
from collections import Counter
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"backend"))
import catalog
import records
def report():
    entities, _, _, _ = catalog.build()
    dossiers = records.load()
    result = {}
    for kind in ("characters","vehicles"):
        items = [e for e in entities if e["category"] == kind]
        counts = Counter()
        for e in items:
            r = dossiers.get((kind,e["slug"]))
            counts["entities"] += 1
            counts["without_editorial_record"] += not bool(r)
            counts["without_image_reference"] += not bool(e.get("image"))
            counts["without_source_reference"] += not bool(e.get("source"))
            counts["with_individual_claim_evidence"] += bool(r and any(b.get("claim_source") for s in r["sections"] for b in s["blocks"]))
        result[kind] = dict(counts)
    source = catalog.load("gtatown_vehicles.json")["entries"]
    result["vehicle_snapshot_missing"] = {k:sum(r.get(k) is None or r.get(k)=="" for r in source) for k in ("top_speed_mph","price","seats","drivetrain","real_life")}
    character = catalog.load("character_editorial.json")
    result["character_editorial_missing"] = {k:sum(not r.get(k) for r in character.values()) for k in ("biography","story","actor")}
    return result
if __name__ == "__main__":
    print(json.dumps(report(),indent=2,sort_keys=True))
