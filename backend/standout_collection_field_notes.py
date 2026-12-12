"""Publish original, exact-identity wayfinding for existing Standout routes."""

import json
from pathlib import Path

DATA = Path(__file__).parent / "data"
POWERPYX = "https://www.powerpyx.com/"
GTABASE = "https://www.gtabase.com/gta-6/vehicles/"
SOURCES = {
    "Ripped & Shredded": POWERPYX + "gta-6-ripped-shredded-standout-vehicle-locations/",
    "Hot Rods": POWERPYX + "gta-6-hot-rods-standout-vehicle-locations/",
    "Donks": POWERPYX + "gta-6-donks-standout-vehicle-locations/",
}
RAMPANT_SOURCE = GTABASE + "rampant-stallion"  # PowerPyx lists it without location notes.
SUPPORT = {
    "bullion-gauntlet": {GTABASE + "bullion-gauntlet": "GTABase · Variant cross-check"},
    "emancipator-stallion": {GTABASE + "emancipator-stallion": "GTABase · Variant cross-check"},
    "rampant-stallion": {"https://gtatown.com/garage/vehicles/rampant-stallion": "GTA Town · Variant cross-check"},
    "rocket-slamvan": {POWERPYX + "gta-6-yasmanis-jewelry-jobs-walkthrough/": "PowerPyx · Yasmani mission walkthrough"},
}


def append_notes(dossiers, rows=None):
    if rows is None:
        rows = json.loads((DATA / "standout_collection_field_notes.json").read_text(encoding="utf-8"))
    raw = json.loads((DATA / "gtatown_vehicles.json").read_text(encoding="utf-8"))
    identities = next(v for v in raw.values() if isinstance(v, list) and v and isinstance(v[0], dict) and "slug" in v[0])
    known = {row["slug"]: row for row in identities}
    staged, seen = [], set()
    for row in rows:
        slug, group = row["slug"], row["group"]
        entity, identity = known.get(slug), row["identity"]
        section = row["section"]
        block, = section["blocks"]
        claim = block["claim_source"]
        official_reference = RAMPANT_SOURCE if slug == "rampant-stallion" else SOURCES.get(group)
        allowed = SUPPORT.get(slug, {})
        references = row["corroborating_sources"]
        if (row["key"] != "vehicles" or slug in seen or not entity or group not in SOURCES
                or (entity["name"], entity["url"]) != (identity["name"], identity["url"])
                or row["name"] != entity["name"] or group not in entity["summary"]
                or entity.get("spoiler") or entity.get("edition") != "standard"
                or block["t"] != "p" or claim["url"] != official_reference or claim["status"] != "reported"
                or claim["locus"] != row["name"] or not section["title"] or not block["text"]
                or len(set(references)) != len(references) or any(url not in allowed for url in references)):
            raise ValueError(f"Unverified Standout location identity: {slug}")
        seen.add(slug)
        key = f"vehicles/{slug}"
        existing = dossiers.get(key)
        if existing and (existing.get("key"), existing.get("slug")) != ("vehicles", slug):
            raise ValueError(f"Unexpected vehicle dossier: {key}")
        sources = [(claim["name"], claim["url"])] + [(allowed[url], url) for url in references]
        staged.append((key, slug, section, sources))

    for key, slug, section, sources in staged:
        row = dossiers.setdefault(key, {"key": "vehicles", "slug": slug, "status": "community",
                                        "metrics": [], "sections": [], "sources": []})
        if row.get("spoiler"):
            continue
        row.pop("media_only", None)
        if not any(s.get("title") == section["title"] for s in row.setdefault("sections", [])):
            row["sections"].append(section)
        refs = row.setdefault("sources", [])
        for name, url in sources:
            if not any(s.get("url") == url for s in refs):
                refs.append({"name": name, "url": url})
