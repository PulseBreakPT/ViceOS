"""Original field notes for exact existing vehicle-charger map pins."""

import json
from pathlib import Path
import re

from card_pin_editorial import _evidence

DATA = Path(__file__).parent / "data" / "ev_field_notes.json"
PIN_ID = re.compile(r"ev-charger-[0-9]{3}")


def apply_ev_notes(pins, rows=None):
    rows = json.loads(DATA.read_text(encoding="utf-8")) if rows is None else rows
    chargers = {p["id"]: p for p in pins if p["kind"] == "shop" and p.get("type") == "EV charger"}
    ids, notes = set(), set()
    pending = []
    for row in rows:
        key, note = row["id"], row["note"]
        pin = chargers.get(key)
        if (not PIN_ID.fullmatch(key) or not pin or key in ids or pin["name"] != row["name"]
                or not isinstance(note, str) or note.strip() != note or not 95 <= len(note) <= 290
                or note in notes):
            raise ValueError(f"Unverified EV charger: {key}")
        source = _evidence(key, row["frame"])
        ids.add(key)
        notes.add(note)
        if pin.get("description") == note and pin.get("reference_source") == source:
            continue
        if pin.get("description") or pin.get("reference_source"):
            raise ValueError(f"Preserve newer EV charger note: {key}")
        pending.append((pin, note, source))
    for pin, note, source in pending:
        pin.update(description=note, reference_source=source)
    return {pin["id"] for pin, _, _ in pending}
