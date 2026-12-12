"""Original location context from reviewed, licensed map sources.

No GTA Town map export, images, prose, or coordinate transformations are used.
Only join the same original GTADB identifier and normalized place name.
"""
from collections import Counter, defaultdict
from pathlib import Path
import json
import re
from open_dataset_editorial import norm, valid_url, add_source, ATLAS, ATLAS_LICENCE, GANG_LICENCE

DATA = Path(__file__).parent / "data"
MAP = "https://map.gtadb.org"
ATLAS_FILE = "https://atlasgta.com/data/locations.json"

def load():
    document = json.loads((DATA / "open_atlas_locations.json").read_text(encoding="utf-8"))
    if document["source"] != ATLAS or document["licence_url"] != ATLAS_LICENCE:
        raise ValueError("Unreviewed source licence")
    rows = document["document"]["rows"]
    if len({r["slug"] for r in rows}) != len(rows):
        raise ValueError("Duplicate atlas identity")
    return rows

def overlay(out, base, rows=None):
    rows = load() if rows is None else rows
    by_pin = defaultdict(list)
    for e in base:
        pin = (e.get("map") or {}).get("pin")
        if e["category"] == "landmarks" and isinstance(pin, str) and re.fullmatch(r"place-L[0-9]+", pin):
            by_pin[pin[6:]].append(e)
    source_counts = Counter(r.get("gtadb_id") for r in rows)
    stats = Counter()
    for row in rows:
        ident = row.get("gtadb_id")
        if not isinstance(ident, str) or not re.fullmatch(r"L[0-9]+", ident) or source_counts[ident] != 1:
            continue
        candidates = by_pin.get(ident, [])
        if len(candidates) != 1:
            continue
        e = candidates[0]
        if not norm(row.get("name")) or norm(e["name"]) != norm(row["name"]) or "?" in e["name"] or e.get("spoiler"):
            continue
        source_url = MAP + "/#VI," + ident
        if source_url not in row.get("sources", []):
            continue
        stats["matched"] += 1
        key = (e["category"], e["slug"])
        rec = out.get(key)
        sections = rec.get("sections", []) if rec else []
        if any(s.get("title") == "Visiting this location" for s in sections):
            continue
        existing = norm(json.dumps({"summary":e.get("summary"),"fields":e.get("fields"),"sections":sections},ensure_ascii=False))
        fields = dict(e.get("fields") or [])
        # Check existing material, not just newly added prose. An unknown value
        # never becomes an access claim. The community label is not official.
        paragraphs = []
        if row.get("enterable") is True and not any(norm(x) in existing for x in ("enterable", "can be entered", "accessible interior", "interior access")):
            paragraphs.append("GTA Atlas lists this particular location as enterable in GTA VI. The source does not establish unrestricted access at every point in the story.")
            stats["access_claims"] += 1
        elif row.get("enterable") is False and "enterable" not in existing:
            paragraphs.append("GTA Atlas lists this location as non-enterable; its listing does not establish an accessible interior.")
            stats["access_claims"] += 1
        services = row.get("services") or []
        if not isinstance(services, list):
            raise ValueError("Unexpected service list")
        new_services = []
        for value in services:
            if not isinstance(value, str) or not re.fullmatch(r"[a-z][a-z-]{1,60}", value):
                continue
            if norm(value) not in existing and value not in new_services:
                new_services.append(value)
        if new_services:
            paragraphs.append("The community catalogue associates this site with " + ", ".join(v.replace("-", " ") for v in new_services) + ". These are reported service or location classifications, not a guarantee of purchasable items or unrestricted interaction.")
            stats["service_claims"] += len(new_services)
        if not paragraphs:
            continue
        if rec is None:
            src = e.get("source") or {"name":"GTADB", "url":source_url}
            rec = {"key":key[0],"slug":key[1],"name":e["name"],"summary":e.get("summary"),"status":e.get("status","community"),"source":src,"sections":[],"sources":[src],"metrics":[]}
            out[key] = rec
        rec.setdefault("sections", []).append({"title":"Visiting this location","spoiler":False,"blocks":[{"t":"p","text":p} for p in paragraphs]})
        add_source(rec, "GTA Atlas · adapted location observations (CC BY-SA 4.0)", ATLAS_FILE, ATLAS_LICENCE)
        add_source(rec, "GTA Atlas adaptation licence", ATLAS_LICENCE)
        add_source(rec, "GTADB and contributors · original location (CC BY 4.0)", source_url, GANG_LICENCE)
        add_source(rec, "GTADB data licence", GANG_LICENCE)
        for url in row.get("sources", []):
            if valid_url(url):
                add_source(rec,"Source cited by GTA Atlas",url)
        rec.setdefault("credits", [])
        if not any(c.get("url")==ATLAS_FILE for c in rec["credits"]):
            rec["credits"].append({"name":"GTA Atlas — Visiting this location (adapted)","url":ATLAS_FILE,"licence":"CC BY-SA 4.0"})
        if not any(c.get("url")==source_url for c in rec["credits"]):
            rec["credits"].append({"name":"GTADB and contributors — location identity","url":source_url,"licence":"CC BY 4.0"})
        stats["enriched"] += 1
    starlet = out.get(("landmarks", "starlet-motel-l304"))
    point = by_pin.get("L304", [])
    if (starlet and len(point) == 1 and point[0]["slug"] == "starlet-motel-l304"
            and point[0]["name"] == "Starlet Motel"
            and not any(s.get("title") == "Two proposed Florida references" for s in starlet["sections"])):
        ogm = "https://github.com/fbritoferreira/gta6"
        case = "https://mapheist.com/en/case/port-gellhorn-01/"
        starlet["sections"].append({"title": "Two proposed Florida references", "spoiler": False, "blocks": [
            {"t": "p", "text": "Open GTA 6 Map associates this landmark with the Economy Inn in Lawtey. Treat that identification as a community proposal, not a confirmed Rockstar reference.",
             "claim_source": {"name": "Open GTA 6 Map", "url": ogm, "status": "reported", "checked": "2026-12-12", "locus": "Starlet Motel landmark record L304"}},
            {"t": "p", "text": "Mapheist instead proposes the Dixie Motel in Hilliard after comparing the roadside sign and building. The two references are different Florida sites. This disagreement does not change where to find the motel in the game.",
             "claim_source": {"name": "Mapheist · Starlet Motel case study", "url": case, "status": "reported", "checked": "2026-12-12", "locus": "Exterior comparison and prototype entry"}},
        ]})
        add_source(starlet, "Open GTA 6 Map · community landmark reference", ogm, GANG_LICENCE)
        add_source(starlet, "Mapheist · community case study", case)
    return dict(stats)
