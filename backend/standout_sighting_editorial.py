"""Original vehicle wayfinding from reviewed links, never copied game imagery."""

import json
from pathlib import Path
import re

from card_pin_editorial import _evidence

DATA = Path(__file__).parent / "data"
PIN_ID = re.compile(r"(?:standout-vehicle|vehicle-spawn)-[0-9]{3}")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
SOURCES = {
    "playbook": ("GTA Playbook · Standout observations", "https://gtaplaybook.com/gta6/answers/standout-vehicles/"),
    "town": ("GTA Town · documented rare-car locations", "https://gtatown.com/map/rare-cars"),
    "carlogameplay": ("Vehicle Locations Guide · Cousin Carlo’s Akane", "https://www.youtube.com/watch?v=q4J8ma95Kws&t=2406s"),
}


def read(name):
    return json.loads((DATA / f"standout_sighting_{name}.json").read_text(encoding="utf-8"))


def valid_text(value, length):
    return isinstance(value, str) and length <= len(value) <= 460 and value.strip() == value


def apply_sighting_panels(pins, rows=None):
    rows = read("notes") if rows is None else rows
    index = {x["id"]: x for x in pins if x["kind"] == "vehicle"}
    seen, notes, pending = set(), set(), []
    for row in rows:
        key, note = row["id"], row["note"]
        pin = index.get(key)
        if (not PIN_ID.fullmatch(key) or not pin or key in seen or note in notes
                or pin["name"] != row["name"] or not valid_text(note, 95)):
            raise ValueError(f"Unverified vehicle sighting: {key}")
        source = _evidence(key, row["frame"])
        seen.add(key)
        notes.add(note)
        if pin.get("description") == note and pin.get("reference_source") == source:
            continue
        if pin.get("description") or pin.get("reference_source"):
            raise ValueError(f"Preserve newer vehicle sighting: {key}")
        pending.append((pin, note, source))
    for pin, note, source in pending:
        pin.update(description=note, reference_source=source)
    return {p["id"] for p, _, _ in pending}


def append_sighting_articles(dossiers, rows=None, pins=None):
    rows = read("articles") if rows is None else rows
    pins = read("notes") if pins is None else pins
    index = {p["id"]: p for p in pins}
    seen, pending = set(), []
    for row in rows:
        slug, note = row["slug"], row["note"]
        key = f"vehicles/{slug}"
        doc, pin = dossiers.get(key), index.get(row["pin"])
        if (not SLUG.fullmatch(slug) or slug in seen or not pin or not doc
                or doc.get("slug") != slug or doc.get("key") != "vehicles" or doc.get("spoiler")
                or not valid_text(note, 140) or not row["title"]):
            raise ValueError(f"Unverified vehicle dossier: {key}")
        seen.add(slug)
        evidence = _evidence(pin["id"], pin["frame"])
        block = {"t": "p", "text": note, "claim_source": {
            **evidence, "locus": f"{pin['name']}: vehicle and surroundings in the pinned frame",
            "checked": "2026-12-10", "status": "observed"}}
        section = {"title": row["title"], "spoiler": False, "blocks": [block]}
        sources = [evidence]
        if row["source"] != "frame":
            name, url = SOURCES[row["source"]]
            sources.append({"name": name, "url": url})
        current = [s for s in doc["sections"] if s.get("title") == row["title"]]
        if current == [section]:
            continue
        if current:
            raise ValueError(f"Preserve newer vehicle article: {key}")
        known = {s["url"] for s in doc.get("sources", [])}
        pending.append((doc, section, [s for s in sources if s["url"] not in known]))
    for doc, section, sources in pending:
        doc.pop("media_only", None)
        doc["sections"].append(section)
        doc.setdefault("sources", []).extend(sources)
    return len(pending)
