"""Credit and gate locally shipped open media markers and original location diagrams."""
from hashlib import sha256
import json
from pathlib import Path
import re
from xml.etree import ElementTree

DATA = Path(__file__).parent / "data" / "licensed_illustrations.json"
ASSETS = DATA.parents[1].parent / "frontend" / "public" / "static" / "illustrations"
HQ = "https://github.com/xpbeats00-sudo/gta6-hq/blob/e5a5b74b8bbc15e7b5412a3f18a7385231c4f7d8"
GTADB = "https://github.com/rolux/gtadb.org/blob/12a297d7fabe492437eb124c4fb9388a9ca7b432"
BY = "https://creativecommons.org/licenses/by/4.0/"
APACHE = "https://www.apache.org/licenses/LICENSE-2.0"
PATTERN = re.compile(r"(gtadb|hq)/([a-z0-9][a-z0-9-]+)\.svg")
PLACEMENTS = {
    "landmarks/vice-regal-l1": ("gtadb/vice-regal-hotel.svg", "L1"),
    "landmarks/albany-hotel-l13": ("gtadb/albany-hotel.svg", "L13"),
    "landmarks/y-vice-city-l16": ("gtadb/y-vice-city.svg", "L16"),
    "landmarks/the-atoll-l20": ("gtadb/the-atoll.svg", "L20"),
    "activities/x-car-meet": ("hq/car-meet.svg", "car-meet"),
    "activities/parachute": ("hq/parachute.svg", "parachute"),
    "activities/meditation": ("hq/meditation.svg", "meditation"),
    "collectibles/bottle": ("hq/message-bottle.svg", "message-bottle"),
    "collectibles/x-luxury-watch": ("hq/luxury-watch.svg", "luxury-watch"),
    "collectibles/streetart": ("hq/ahol-street-art.svg", "ahol-street-art"),
    "collectibles/x-scoop-container": ("hq/scoop-container.svg", "scoop-container"),
    "collectibles/x-yellow-loot-box": ("hq/yellow-loot-box.svg", "yellow-loot-box"),
}


def reviewed(rows=None):
    rows = json.loads(DATA.read_text(encoding="utf-8")) if rows is None else rows
    if len(rows) != len(PLACEMENTS) or {r["key"] for r in rows} != set(PLACEMENTS):
        raise ValueError("Licensed artwork requires exact existing identities")
    for r in rows:
        key, path = r["key"], r["asset"]
        m = PATTERN.fullmatch(path)
        if not m or PLACEMENTS[key] != (path, r["source_id"]) or r["kind"] != ("locator" if m[1]=="gtadb" else "icon"):
            raise ValueError(f"Unverified illustration mapping: {key}")
        if not r["alt"] or not r["caption"]:
            raise ValueError(f"Missing illustration descriptions: {key}")
        content = (ASSETS / path).read_bytes()
        if sha256(content).hexdigest() != r["sha256"] or len(content) > 16000:
            raise ValueError(f"Unreviewed illustration bytes: {key}")
        svg = ElementTree.fromstring(content)
        if svg.tag != "{http://www.w3.org/2000/svg}svg":
            raise ValueError("Illustration must be SVG")
        for el in svg.iter():
            if el.tag.rsplit("}",1)[-1] not in {"svg","title","desc","path","g","defs","pattern","linearGradient","stop","rect","circle","text"}:
                raise ValueError(f"Unexpected SVG content: {key}")
            if any(k.lower().startswith("on") or k.rsplit("}",1)[-1] in {"href","src"} for k in el.attrib):
                raise ValueError(f"Unexpected SVG resource: {key}")
    return rows


def media_credit(row):
    if row["kind"] == "locator":
        return {"name": "GTADB and contributors · adapted landmark data", "url": GTADB + "/map/data/6/landmarks.json",
                "licence": "CC BY 4.0", "licence_url": BY}
    return {"name": "GTA 6 HQ · Google Material Symbols", "url": HQ + "/images/map-icons/" + row["source_id"] + ".svg",
            "licence": "Apache 2.0", "licence_url": APACHE}


def append_licensed_illustrations(dossiers, rows=None):
    pending = []
    for r in reviewed(rows):
        key = r["key"]
        d = dossiers.get(key)
        if not d or d["name"] != r["name"] or d.get("spoiler"):
            raise ValueError(f"Unverified or spoiler-covered illustration destination: {key}")
        section = {"title": "Landmark locator" if r["kind"]=="locator" else "Map reference illustration",
                   "spoiler": False, "blocks": [{"t":"licensed-illustration", **{k:r[k] for k in ("asset","kind","alt","caption")},
                                                  "source":media_credit(r)}]}
        old = [s for s in d["sections"] if s["title"] == section["title"]]
        if old:
            if old == [section]:
                continue
            raise ValueError(f"Preserve an existing illustration section: {key}")
        pending.append((key, {**d, "sections": [*d["sections"], section]}))
    dossiers.update(pending)
    return {k for k, _ in pending}
