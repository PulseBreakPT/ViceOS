"""Existing clothing identities: optional independent editorial for display-only Pages."""
import json
from pathlib import Path

REVIEW = Path(__file__).parent / "data" / "clothing_display_dossiers.json"


def restore(records, base, data=None):
    if data is None:
        data = json.loads(REVIEW.read_text(encoding="utf-8"))
    identities = {entry["slug"]: entry for entry in base if entry["category"] == "clothing"}
    seen = set()
    for row in data:
        slug = row["slug"]
        entry = identities.get(slug)
        if (row["key"] != "clothing" or not entry or row["name"] != entry["name"]
                or row["source"] != entry["source"] or slug in seen
                or not row["summary"] or not row["sections"] or not row["sources"]
                or "entity" in row or "gallery" in row):
            raise ValueError(f"Unresolved clothing dossier: {slug}")
        seen.add(slug)
        records.setdefault(("clothing", slug), row)
    return seen
