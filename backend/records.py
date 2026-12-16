"""Individual record sheets: one JSON file per record in content/records/<key>/<slug>.json."""
import json
from pathlib import Path

DIR = Path(__file__).parent / "content" / "records"


def load(base=None):
    out = {}
    for f in sorted(DIR.glob("*/*.json")):
        rec = json.loads(f.read_text())
        out[(rec["key"], rec["slug"])] = rec
    # Curated editorial overlay, shared by live API and offline export.
    from character_editorial import enrich
    from editorial_evidence import overlay_existing
    from hub_vehicle_editorial import overlay
    from fish_editorial import overlay as fish_overlay
    overlay(out)
    enrich(out)
    overlay_existing(out)
    fish_overlay(out)
    from hub_editorial import overlay
    if base is None:
        from catalog import base_entities
        base = base_entities()[0]
    overlay(out, base)
    from hub_dossier_refs import overlay as dossier_overlay
    dossier_overlay(out, base)
    from wildlife_editorial import overlay as wildlife_overlay
    wildlife_overlay(out, base)
    from universal_editorial import overlay as universal_overlay
    universal_overlay(out, base)
    from open_dataset_editorial import overlay as open_overlay
    open_overlay(out, base)
    from open_dataset_wave2 import overlay as wave2_overlay
    wave2_overlay(out, base)
    from open_dataset_consensus import overlay as consensus_overlay
    consensus_overlay(out, base)
    from open_dataset_wave3 import overlay as wave3_overlay
    wave3_overlay(out, base)
    from databank_editorial import overlay as databank_overlay
    databank_overlay(out, base)
    from open_github_review import overlay as github_overlay
    github_overlay(out, base)
    from location_visit_editorial import overlay as location_visit_overlay
    location_visit_overlay(out, base)
    from venue_visit_notes import append_venue_notes
    append_venue_notes(out, base)
    from observed_field_notes import overlay as field_notes_overlay
    field_notes_overlay(out, base)
    from mall_visit_notes import append_visit_notes
    append_visit_notes(out, base)
    from interior_access_notes import append_interior_notes
    append_interior_notes(out, base)
    return out


def card(rec):
    facts = next((b["items"] for s in rec["sections"] for b in s["blocks"] if b["t"] == "facts"), [])
    return {"name": rec["name"], "slug": rec["slug"], "summary": rec.get("summary"), "status": rec.get("status", "community"),
            "fields": {k: v for k, v in facts[:8]}, "source": rec["source"], "record": True}
