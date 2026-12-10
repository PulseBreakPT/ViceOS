"""Reviewed gameplay notes on existing Leonida shops and service points."""

import json
from pathlib import Path
import re

from card_pin_editorial import _add_notes, _evidence

DATA = Path(__file__).parent / "data" / "shop_observations.json"
PIN = re.compile(
    r"(?:ammu-nation|car-wash|electronics|gas-station|haircut|phone-store|tattoo|"
    r"vehicle-mod-shop|vehicle-rental|vehicle-request)-[0-9]{3}"
)
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
TITLE = "Where to look"


def load_observations():
    return json.loads(DATA.read_text(encoding="utf-8"))


def add_shop_map_notes(pins, rows=None):
    rows = load_observations() if rows is None else rows
    return _add_notes(pins, rows, "shop", PIN)


def add_shop_editorial(dossiers, rows=None):
    rows = load_observations() if rows is None else rows
    pending = []
    ids, notes = set(), set()
    for row in rows:
        key, slug, note = row["id"], row["slug"], row["description"]
        dossier = dossiers.get(("shops", slug))
        if (not PIN.fullmatch(key) or not SLUG.fullmatch(slug) or not slug.endswith("-" + key)
                or key in ids or not isinstance(note, str) or not 95 <= len(note) <= 300
                or note != note.strip() or note in notes or dossier is None or dossier.get("spoiler")
                or (dossier.get("key"), dossier.get("slug"), dossier.get("name"))
                != ("shops", slug, row["name"])):
            raise ValueError(f"Unverified shop identity or observation: {key}")
        ids.add(key)
        notes.add(note)
        pending.append((dossier, note, _evidence(key, row["evidence"])))
    for dossier, note, ref in pending:
        sections = dossier.setdefault("sections", [])
        if not any(section.get("title") == TITLE for section in sections):
            sections.insert(0, {"title": TITLE, "blocks": [{"t": "p", "text": note}]})
        sources = dossier.setdefault("sources", [])
        if not any(source["url"] == ref["url"] for source in sources):
            sources.append(ref)
