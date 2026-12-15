"""Differentiate original fishing evidence from point-location proof."""
from pathlib import Path
import json

DATA = Path(__file__).parent / "data" / "vehicle_fishing_field_notes.json"
FRAMES = "https://github.com/fbritoferreira/gta6/blob/e91031995f3057fe850b88e31cf71dabf270fcef/public/screenshots/"
VIDEO = "https://www.youtube.com/watch?v=xCeMEgVrCRE"
CAL = "https://www.powerpyx.com/gta-6-catch-a-bigger-fish-walkthrough/"
OPEN = "https://openleonida.com/guides/gta-vi-fishing-guide/"
MAP_KEYS = {"fishing-005", "fishing-010", "fishing-014", "fishing-021", "fishing-036"}
CAL_RECORDS = {"animals/channel-catfish-fish": 128, "animals/permit-fish": 158, "animals/cobia-fish": 180}
BASE_DOSSIERS = {"activities/fishing", "animals/atlantic-spadefish-fish", "animals/florida-gar-fish"}
DOSSIERS = BASE_DOSSIERS | CAL_RECORDS.keys()
GAR_ROSTER = "https://www.powerpyx.com/gta-6-all-fish-fishing/"


def reviewed():
    return json.loads(DATA.read_text(encoding="utf-8"))


def point_source(key):
    if key in {"fishing-005", "fishing-010"}:
        return {"name": "Open GTA 6 Map · Archived catch example", "url": FRAMES + f"gta6-{key}.webp"}
    if key in {"fishing-014", "fishing-021"}:
        return {"name": "EPICTREASURE · Gameplay example", "url": VIDEO + f"&t={225 if key == 'fishing-014' else 372}s"}
    return {"name": "Open GTA 6 Map · Shared archive frame", "url": FRAMES + f"gta6-{key}.webp"}


def apply_fishing_evidence(pins, rows=None):
    rows = reviewed()["pins"] if rows is None else rows
    index = {p["id"]: p for p in pins if p["kind"] == "fishing"}
    pending, seen = [], set()
    for row in rows:
        key = row["id"]
        pin = index.get(key)
        if (key not in MAP_KEYS or key in seen or not pin or pin["name"] != row["name"]
                or not 95 <= len(row["body"]) <= 360):
            raise ValueError(f"Unverified fishing marker: {key}")
        seen.add(key)
        current = pin.get("description") or ""
        if current == row["before"] and not pin.get("reference_source"):
            note = (current + " " if current else "") + row["body"]
            pending.append((pin, note, point_source(key)))
    if seen != MAP_KEYS:
        raise ValueError("Incomplete fishing evidence set")
    for pin, note, ref in pending:
        pin.update(description=note, reference_source=ref)
    return {pin["id"] for pin, _, _ in pending}


def append_fishing_evidence(dossiers, rows=None):
    rows = reviewed()["essays"] if rows is None else rows
    pending, seen = {}, set()
    for row in rows:
        key = row["id"]
        if (key not in DOSSIERS or key not in dossiers or key in seen
                or not 110 <= len(row["body"]) <= 400
                or row["evidence"] not in {"open", "asset", "gar-roster", "cal-record"}
                or (row["evidence"] == "cal-record") != (key in CAL_RECORDS)
                or (row["evidence"] == "gar-roster") != (key == "animals/florida-gar-fish")):
            raise ValueError(f"Unverified fishing article: {key}")
        seen.add(key)
        record = dossiers[key]
        source = ({"name": "Open Leonida · Fishing tutorial", "url": OPEN}
                  if row["evidence"] == "open" else
                  {"name": "PowerPyx · Fishing Progress roster", "url": GAR_ROSTER}
                  if row["evidence"] == "gar-roster" else
                  {"name": "Preferred by Pete · challenge footage (video contains reward spoilers)",
                   "url": f"https://www.youtube.com/watch?v=35-e7VZ0JPE&t={CAL_RECORDS[key]}s"}
                  if row["evidence"] == "cal-record" else point_source("fishing-010"))
        source = {**source, "locus": row["title"], "status": "reported", "checked": "2026-12-15" if row["evidence"] in {"gar-roster", "cal-record"} else "2026-12-10"}
        block = {"t": "p", "text": row["body"], "claim_source": source}
        section = {"title": row["title"], "blocks": [block], "spoiler": False}
        existing = [s for s in record["sections"] if s["title"] == row["title"]]
        if existing and existing != [section]:
            raise ValueError(f"Refusing to overwrite an existing fishing section: {key}")
        if not existing:
            sources = list(record.get("sources") or [])
            if not any(s.get("url") == source["url"] for s in sources):
                sources.append(source)
            pending[key] = {**record, "sections": [*record["sections"], section], "sources": sources}
    if seen != DOSSIERS:
        raise ValueError("Incomplete fishing article set")
    dossiers.update(pending)
    return set(pending)
