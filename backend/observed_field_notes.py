"""Append individually written, exact-identity field observations."""
import json
from pathlib import Path

DATA = Path(__file__).parent / "data" / "observed_field_notes.json"
SOURCES = {
    "https://www.audubon.org/magazine/birds-of-gta-6-field-guide-vice-city-wildlife",
    "https://www.powerpyx.com/gta-6-all-kenton-sets-locations-search-the-dive-sites/",
}


def overlay(records, base, rows=None):
    if rows is None:
        rows = json.loads(DATA.read_text(encoding="utf-8"))
    identities = {(e["category"], e["slug"]): e for e in base}
    seen = set()
    for row in rows:
        key = (row["category"], row["slug"])
        source = row["source"]
        if key in seen or source["url"] not in SOURCES or not all(row.get(k) for k in ("title", "text")):
            raise ValueError(f"Invalid field observation: {key}")
        seen.add(key)
        entry = identities.get(key)
        record = records.get(key)
        if not record or (not entry and not record.get("entity")):
            continue
        facets = (entry or record["entity"]).get("facets", {})
        if key[0] == "animals" and facets.get("type") != "Birds":
            continue
        if any(s["title"] == row["title"] for s in record["sections"]):
            continue
        record["sections"].append({
            "title": row["title"],
            "blocks": [{"t": "p", "text": row["text"]}],
        })
        references = record.setdefault("sources", [])
        if not any(existing.get("url") == source["url"] for existing in references):
            references.append(dict(source))
