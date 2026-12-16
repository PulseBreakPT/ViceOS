"""Original gameplay notes for existing vehicle assignments and restored models."""
import hashlib
import json
from pathlib import Path
import re

MANIFEST = Path(__file__).parent / "data" / "vehicle_request_guides.json"
CLIPS = {"randy": ("PowerPyx · Wish List gameplay", "69ejzwBQ070"),
         "moses": ("NA · Moses gameplay walkthrough", "UyxxY0A_kow"),
         "wyman": ("PowerPyx · Restoration gameplay", "KZVy8tMgLyo")}
ARTICLES = {
    "vgc": ("VGC · Randy’s request walkthrough", "https://www.videogameschronicle.com/guide/gta-6-randys-wish-list-car-locations/"),
    "delivery": ("PowerPyx · Delivery Day walkthrough", "https://www.powerpyx.com/gta-6-delivery-day-meet-randy-walkthrough/"),
    "edition": ("Rockstar Games · Ultimate Edition", "https://www.rockstargames.com/VI/editions/ultimate-edition"),
    "rare": ("Rare Thief · Tested PS5 restoration", "https://rarethief.com/gta-vi-find-cars-for-wyman-guide/"),
    "mosesguide": ("PowerPyx · Moses walkthrough", "https://www.powerpyx.com/gta-6-steal-vehicles-for-moses-walkthrough/"),
}
WYMAN_WAYFINDING_SOURCES = {
    "vehicles/axanthic-transgressor": "https://www.pcgamer.com/games/grand-theft-auto/gta-6-transgressor-locations/",
    "vehicles/survivor-riata": "https://www.pcgamer.com/games/grand-theft-auto/gta-6-riata-locations/",
    "vehicles/endurance-mamba-gt": "https://www.pcgamer.com/games/grand-theft-auto/gta-6-mamba-gt-locations/",
    "vehicles/revival-kit-car": "https://www.pcgamer.com/games/grand-theft-auto/gta-6-kit-car-locations/",
}
RIATA_STATION_SOURCE = "https://www.gamesradar.com/games/grand-theft-auto/gta-6-riata-locations-wyman/"
EDITORIAL_ID = re.compile(r"(vehicles|characters|collectibles|shops)/[a-z0-9][a-z0-9-]*")
MAP_ID = re.compile(r"(vehicle-request|wyman-car)-[0-9]{3}")


def review():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def evidence(row):
    k, t = row["source"], row["seconds"]
    if k in CLIPS and type(t) is int and 0 <= t <= 900:
        name, code = CLIPS[k]
        return {"name": name, "url": f"https://www.youtube.com/watch?v={code}&t={t}s"}
    if k in ARTICLES and t == 0:
        return dict(zip(("name","url"), ARTICLES[k]))
    raise ValueError(f"Unverified request evidence: {row['id']}")


def text_is_original(row):
    n = row["note"]
    return isinstance(n, str) and 95 <= len(n) <= 460 and n == n.strip()


def apply_request_pin_notes(pins, rows=None):
    rows = review()["pins"] if rows is None else rows
    by_id = {p["id"]: p for p in pins}
    staged, seen = [], set()
    for r in rows:
        key = r["id"]
        p = by_id.get(key)
        if (key in seen or not MAP_ID.fullmatch(key) or not p
                or (p["kind"], p["name"]) != (r["kind"], r["name"]) or not text_is_original(r)):
            raise ValueError(f"Unverified request map identity: {key}")
        seen.add(key)
        source = evidence(r)
        old = p.get("description") or ""
        if hashlib.sha256(old.encode("utf-8")).hexdigest() == r["prior"] and not p.get("reference_source"):
            # Retain firsthand existing wayfinding except for the one reviewed, exact preimage.
            if key == "wyman-car-006":
                obsolete = "behind the abandoned gas station."
                if old.count(obsolete) != 1:
                    raise ValueError("Unexpected Riata pin description")
                old = old.replace(obsolete, "at the abandoned gas station, under the open-sided canopy beside the orange-and-white barrel.", 1)
                source = {"name": "GamesRadar+ · Shoeless Keys donor scan", "url": RIATA_STATION_SOURCE}
            staged.append((p, f"{old} {r['note']}".strip(), source))
    for p, description, source in staged:
        p.update(description=description, reference_source=source)
    return {p["id"] for p, _, _ in staged}


def add_request_dossier_notes(dossiers, rows=None):
    rows = review()["dossiers"] if rows is None else rows
    pending, seen = [], set()
    for r in rows:
        key = r["id"]
        record = dossiers.get(key)
        if (key in seen or not EDITORIAL_ID.fullmatch(key) or r["expected"] != "existing"
                or not record or not text_is_original(r) or not r["title"]):
            raise ValueError(f"Unverified request dossier identity: {key}")
        seen.add(key)
        source = evidence(r)
        more = [dict(zip(("name","url"), ARTICLES[k])) for k in (
            ["vgc"] if "VGC" in r["note"] or key in {
                "vehicles/pegassi-tempesta","vehicles/ascot-paragon","vehicles/piccia-furia",
                "vehicles/gallivanter-baller-st-d"} else
            ["rare"] if r["source"] == "wyman" else [])]
        section = {"title":r["title"], "blocks":[{"t":"p", "text":r["note"], "claim_source":source}]}
        if key == "vehicles/piccia-furia":
            follow_up = {"name": "GamesRadar+ · Piccia Furia gameplay guide",
                         "url": "https://www.gamesradar.com/games/grand-theft-auto/gta-6-piccia-furia/",
                         "status": "reported", "checked": "2026-12-12",
                         "locus": "Piccia Furia locations and Randy delivery eligibility"}
            section["blocks"].append({"t": "p", "claim_source": follow_up,
                "text": "For a regular Furia, GamesRadar recommends revisiting the Nine1Nine valet after dark if it is empty. The outlet found Dragon Gate in north Vice Beach and Big Cat on Starfish Island. It reports that either special version can fulfil an active Randy request. Scan a special car first if you want its collection entry; a scan and handing the car to Randy are separate actions."})
            more.append({k: follow_up[k] for k in ("name", "url")})
        if "wayfinding" in r:
            wayfinding = r["wayfinding"]
            url = WYMAN_WAYFINDING_SOURCES.get(key)
            if (r["source"] != "wyman" or not url or not isinstance(wayfinding, dict)
                    or set(wayfinding) != {"note", "locus"} or not text_is_original(wayfinding)
                    or not isinstance(wayfinding["locus"], str) or not wayfinding["locus"].strip()):
                raise ValueError(f"Unverified Wyman wayfinding: {key}")
            claim = {"name": "PC Gamer · Sean Martin’s donor scan walkthrough", "url": url,
                     "status": "reported", "checked": "2026-12-15", "locus": wayfinding["locus"]}
            section["blocks"].append({"t": "p", "text": wayfinding["note"], "claim_source": claim})
            more.append({k: claim[k] for k in ("name", "url")})
        if "visual_crosscheck" in r:
            crosscheck = r["visual_crosscheck"]
            if (key != "vehicles/survivor-riata" or "wayfinding" not in r
                    or not isinstance(crosscheck, dict) or set(crosscheck) != {"note", "locus"}
                    or not text_is_original(crosscheck)
                    or not isinstance(crosscheck["locus"], str) or not crosscheck["locus"].strip()):
                raise ValueError(f"Unverified Wyman visual cross-check: {key}")
            claim = {"name": "GamesRadar+ · Shoeless Keys donor scan",
                     "url": RIATA_STATION_SOURCE,
                     "status": "reported", "checked": "2026-12-16", "locus": crosscheck["locus"]}
            section["blocks"].append({"t": "p", "text": crosscheck["note"], "claim_source": claim})
            more.append({k: claim[k] for k in ("name", "url")})
        if not any(s["title"] == r["title"] for s in record["sections"]):
            pending.append((record,section,[source,*more]))
    for record, section, sources in pending:
        record.pop("media_only",None)
        record["sections"].append(section)
        known = {s["url"] for s in record.get("sources", [])}
        for source in sources:
            if source["url"] not in known:
                record.setdefault("sources", []).append(source)
                known.add(source["url"])
    return len(pending)
