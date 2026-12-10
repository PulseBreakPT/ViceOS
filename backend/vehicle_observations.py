"""Reviewed vehicle identifications from discrete gameplay stills, not provider fields."""

import json
from pathlib import Path
import re

from card_pin_editorial import _add_notes, _evidence

DATA = Path(__file__).parent / "data" / "vehicle_observations.json"
PIN = re.compile(r"(?:standout-vehicle|vehicle-spawn)-[0-9]{3}")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
TITLE = "Design and in-game sightings"


def observations():
    rows = json.loads(DATA.read_text(encoding="utf-8"))
    validate(rows)
    return rows


def validate(rows):
    if any(not isinstance(row.get("slug"), str) or not SLUG.fullmatch(row["slug"])
           for row in rows):
        raise ValueError("Invalid reviewed vehicle slug")


def add_vehicle_observations(pins, rows=None):
    rows = observations() if rows is None else rows
    validate(rows)
    return _add_notes(pins, rows, "vehicle", PIN)


def add_vehicle_profiles(dossiers, rows=None):
    rows = observations() if rows is None else rows
    validate(rows)
    by_slug = {}
    seen = set()
    for row in rows:
        key = row["id"]
        if not PIN.fullmatch(key) or key in seen:
            raise ValueError(f"Unverified vehicle reference: {key}")
        seen.add(key)
        ref = _evidence(key, row["evidence"])
        by_slug.setdefault(row["slug"], []).append((row["description"], ref))
    for slug, sightings in by_slug.items():
        identity = f"vehicles/{slug}"
        rec = dossiers.get(identity)
        if rec is not None and (rec.get("slug") != slug or rec.get("key") != "vehicles"):
            raise ValueError(f"Unexpected vehicle profile: {identity}")
    for slug, sightings in by_slug.items():
        # This enriches existing vehicle routes resolved by the live catalogue.
        # It never adds a new catalogue entity or overrides its class or edition.
        rec = dossiers.setdefault(f"vehicles/{slug}", {
            "key": "vehicles", "slug": slug, "status": "community",
            "metrics": [], "sections": [], "sources": [],
        })
        if rec.get("spoiler"):
            continue
        rec.pop("media_only", None)
        sections = rec.setdefault("sections", [])
        if not any(s.get("title") == TITLE for s in sections):
            sections.append({"title": TITLE, "blocks": [
                {"t": "p", "text": desc} for desc, _ in sightings
            ]})
        sources = rec.setdefault("sources", [])
        for _, ref in sightings:
            if not any(s["url"] == ref["url"] for s in sources):
                sources.append(ref)
