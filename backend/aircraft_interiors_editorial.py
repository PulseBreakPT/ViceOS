"""Append original observations only to exact existing aircraft and venues."""
import json
from pathlib import Path

DATA = Path(__file__).parent / "data" / "aircraft_interiors_editorial.json"
KEYS = {
    "vehicles/mammoth-dodo", "vehicles/buckingham-maverick",
    "shops/barnacle-beauties-haircut-004", "shops/pearl-house-hair-salon-haircut-017",
}


def append_observations(dossiers, rows=None):
    rows = json.loads(DATA.read_text(encoding="utf-8")) if rows is None else rows
    seen, changes = set(), {}
    for row in rows:
        key, title, source = row["key"], row["title"], row["evidence"]
        d = dossiers.get(key)
        if (key not in KEYS or key in seen or not d or d["name"] != row["name"]
                or d.get("spoiler") or not source["url"].startswith("https://")
                or not source["locus"] or not 100 <= len(row["text"]) <= 400):
            raise ValueError(f"Unverified aircraft or venue record: {key}")
        seen.add(key)
        section = {"title": title, "spoiler": False, "blocks": [
            {"t": "p", "text": row["text"], "claim_source": source}
        ]}
        older = [x for x in d["sections"] if x.get("title") == title]
        if older:
            if older == [section]:
                continue
            raise ValueError(f"Retain newer observation: {key}")
        sources = list(d.get("sources", []))
        if not any(x["url"] == source["url"] for x in sources):
            sources.append({"name": source["name"], "url": source["url"]})
        changes[key] = {**d, "sections": [*d["sections"], section], "sources": sources}
    dossiers.update(changes)
    return set(changes)
