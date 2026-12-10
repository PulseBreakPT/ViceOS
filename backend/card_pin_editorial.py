"""Reviewed original observations for existing collectible map pins."""
import json
from pathlib import Path
import re

DATA = Path(__file__).parent / "data" / "card_pin_notes.json"
METEORITES = DATA.with_name("meteorite_pin_notes.json")
WAINK = DATA.with_name("waink_pin_notes.json")
FLAMINGOS = DATA.with_name("flamingo_pin_notes.json")
FRAMES = ("https://github.com/fbritoferreira/gta6/blob/"
          "e91031995f3057fe850b88e31cf71dabf270fcef/public/screenshots/")
CARD_ID = re.compile(r"(?:collectible-card|card-[a-z0-9-]+)-[0-9]{3}")
METEORITE_ID = re.compile(r"meteorite-[0-9]{3}")
WAINK_ID = re.compile(r"waink-(?:curiosity|landmark|sculpture)-[0-9]{3}")
FLAMINGO_ID = re.compile(r"(?:cocaine-flamingo|hidden-package)-[0-9]{3}")
# The community map uses the same bathroom image for these two different
# pickups. The individually matched PowerPyx close maps and guide replace it.
POWERPYX_CARD = {
    "collectible-card-059": "gta-6-delights-kandi.jpg",
    "collectible-card-065": "gta-6-delights-cyrus.jpg",
}


def _evidence(key, filename):
    if key in POWERPYX_CARD:
        if filename == POWERPYX_CARD[key]:
            return {
                "name": "PowerPyx · In-game card location",
                "url": "https://www.powerpyx.com/wp-content/uploads/" + filename,
            }
    elif filename in {f"gta6-{key}.webp", f"{key}.webp", f"{key}.jpg"}:
        return {"name": "Open GTA 6 Map · Gameplay reference", "url": FRAMES + filename}
    raise ValueError(f"Unverified collectible evidence: {key}")


def _add_notes(pins, rows, kind, pattern):
    by_id = {pin["id"]: pin for pin in pins if pin["kind"] == kind}
    ids, notes = set(), set()
    pending = []
    for row in rows:
        key, note, filename = row["id"], row["description"], row["evidence"]
        pin = by_id.get(key)
        if (not pattern.fullmatch(key) or not pin or key in ids or pin["name"] != row["name"]
                or not isinstance(note, str) or not 95 <= len(note) <= 300 or note.strip() != note
                or note in notes):
            raise ValueError(f"Unverified {kind} note: {key}")
        ids.add(key)
        notes.add(note)
        pending.append((pin, note, _evidence(key, filename)))
    for pin, note, evidence in pending:
        if not pin.get("description") and not pin.get("reference_source"):
            pin.update(description=note, reference_source=evidence)
    return ids


def add_card_notes(pins, rows=None):
    if rows is None:
        rows = json.loads(DATA.read_text(encoding="utf-8"))
    return _add_notes(pins, rows, "card", CARD_ID)


def add_meteorite_notes(pins, rows=None):
    if rows is None:
        rows = json.loads(METEORITES.read_text(encoding="utf-8"))
    return _add_notes(pins, rows, "meteorite", METEORITE_ID)

def add_waink_notes(pins, rows=None):
    if rows is None:
        rows = json.loads(WAINK.read_text(encoding="utf-8"))
    return _add_notes(pins, rows, "waink", WAINK_ID)


def add_flamingo_notes(pins, rows=None):
    if rows is None:
        rows = json.loads(FLAMINGOS.read_text(encoding="utf-8"))
    return _add_notes(pins, rows, "flamingo", FLAMINGO_ID)
