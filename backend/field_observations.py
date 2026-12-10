"""Install individually reviewed GTA VI wildlife and property observations."""

import json
from pathlib import Path
import re

from card_pin_editorial import _add_notes, _evidence

DATA = Path(__file__).parent / "data" / "field_observations.json"
HUNT = re.compile(r"hunting-[0-9]{3}")
PROPERTY = re.compile(r"(?:safehouse|garage)-[0-9]{3}")
KEY = re.compile(r"(animals|properties)/([a-z0-9]+(?:-[a-z0-9]+)*)")
TITLE = "Field observation"


def observations():
    return json.loads(DATA.read_text(encoding="utf-8"))


def add_field_map_notes(pins, rows=None):
    rows = observations() if rows is None else rows
    _add_notes(pins, [r for r in rows if r["map"] and HUNT.fullmatch(r["id"])],
               "hunting", HUNT)


def add_field_editorial(dossiers, rows=None):
    rows = observations() if rows is None else rows
    pending = []
    ids, notes = set(), set()
    for row in rows:
        key, record, note = row["id"], row["key"], row["description"]
        hit = KEY.fullmatch(record)
        dossier = dossiers.get(record)
        pattern = HUNT if hit and hit[1] == "animals" else PROPERTY
        if (not hit or not pattern.fullmatch(key) or not hit[2].endswith("-" + key)
                or key in ids or not isinstance(note, str) or not 95 <= len(note) <= 300
                or note != note.strip() or note in notes or type(row["map"]) is not bool
                or (row["map"] and not HUNT.fullmatch(key))
                or dossier is None or dossier.get("spoiler")
                or (dossier.get("key"), dossier.get("slug"), dossier.get("name"))
                != (hit[1], hit[2], row["name"])):
            raise ValueError(f"Unverified field observation: {record}")
        ids.add(key)
        notes.add(note)
        pending.append((dossier, note, _evidence(key, row["evidence"])))
    for dossier, note, ref in pending:
        sections = dossier.setdefault("sections", [])
        if not any(section.get("title") == TITLE for section in sections):
            sections.append({"title": TITLE, "blocks": [{"t": "p", "text": note}]})
        sources = dossier.setdefault("sources", [])
        if not any(source["url"] == ref["url"] for source in sources):
            sources.append(ref)
