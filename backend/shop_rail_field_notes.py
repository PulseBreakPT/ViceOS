"""Reviewed original field notes for existing convenience stores and rail stops."""
import json
from pathlib import Path
import re

from card_pin_editorial import _evidence

DATA = Path(__file__).parent / "data" / "shop_rail_field_notes.json"
PIN = re.compile(r"(?:convenience-store|marina|public-transport)-[0-9]{3}")
SND = "public-transport-035"
SOURCES = {
    "station": {"name": "Leonida Notebook · Xbox map evidence",
                "url": "https://leonidanotebook.com/guides/gta-6-train-stations-locations/"},
    "rail": {"name": "RichyRail · Passenger train gameplay",
             "url": "https://www.youtube.com/watch?v=7n8gSgrqQHU"},
    "snd": {"name": "GTA VI · Rail Tour gameplay",
            "url": "https://www.youtube.com/watch?v=rNoRUiL5NUI"},
    "network": {"name": "GTA6transit · Observed Amloco services",
                "url": "https://gta6transit.com/routes/aml/"},
}


def read_notes():
    return json.loads(DATA.read_text(encoding="utf-8"))


def evidence(row):
    if row.get("source") in SOURCES:
        return SOURCES[row["source"]]
    return _evidence(row["id"], row["frame"])


def useful(note):
    return isinstance(note, str) and note.strip() == note and 100 <= len(note) <= 325


def apply_field_panels(pins, rows=None):
    rows = read_notes()["pins"] if rows is None else rows
    index = {p["id"]: p for p in pins}
    ids, notes = set(), set()
    pending = []
    for row in rows:
        key, note = row["id"], row["note"]
        p = index.get(key)
        expected_kind = "store" if key.startswith("convenience-store-") else "transport"
        label = row.get("display", row["name"])
        if (not PIN.fullmatch(key) or not p or key in ids or not useful(note) or note in notes
                or p["kind"] != row["kind"] or row["kind"] != expected_kind
                or (label != row["name"] and (key, label) != (SND, "SND Data Center"))):
            raise ValueError(f"Unverified shop or transport identity: {key}")
        ref = evidence(row)
        ids.add(key)
        notes.add(note)
        if p["name"] == label and p.get("description") == note and p.get("reference_source") == ref:
            continue
        if p["name"] != row["name"] or (p.get("description") or "") != row["previous"] or p.get("reference_source"):
            raise ValueError(f"Preserve newer shop or transport panel: {key}")
        pending.append((p, {"name":label, "description":note, "reference_source":ref}))
    for p, fields in pending:
        p.update(fields)
    return {p["id"] for p, _ in pending}


def append_field_articles(dossiers, rows=None):
    rows = read_notes()["articles"] if rows is None else rows
    pending, keys, notes = [], set(), set()
    for row in rows:
        key, title, note = row["key"], row["title"], row["note"]
        d = dossiers.get(key)
        if (not d or d["name"] != row["name"] or not title or key in keys
                or d.get("spoiler") or not useful(note) or note in notes):
            raise ValueError(f"Unverified field article: {key}")
        keys.add(key)
        notes.add(note)
        ref = evidence(row)
        section = {"title":title, "spoiler":False, "blocks":[{"t":"p", "text":note}]}
        earlier = [s for s in d["sections"] if s["title"] == title]
        if earlier:
            if earlier == [section]:
                continue
            raise ValueError(f"Preserve newer field article: {key}")
        sources = list(d.get("sources", []))
        if not any(s.get("url") == ref["url"] for s in sources):
            sources.append(ref)
        pending.append((key, {**d, "sections":[*d["sections"], section], "sources":sources}))
    dossiers.update(pending)
    return {key for key, _ in pending}
