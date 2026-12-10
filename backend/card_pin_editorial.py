"""Original field notes for known card pickups; evidence is linked, never embedded."""
import json
from pathlib import Path
import re

DATA = Path(__file__).parent / "data" / "card_pin_notes.json"
FRAMES = ("https://github.com/fbritoferreira/gta6/blob/"
          "e91031995f3057fe850b88e31cf71dabf270fcef/public/screenshots/")
PIN_ID = re.compile(r"(?:collectible-card|card-[a-z0-9-]+)-[0-9]{3}")


def add_card_notes(pins, rows=None):
    if rows is None:
        rows = json.loads(DATA.read_text(encoding="utf-8"))
    by_id = {pin["id"]: pin for pin in pins if pin["kind"] == "card"}
    ids, notes = set(), set()
    pending = []
    for row in rows:
        key, note, filename = row["id"], row["description"], row["evidence"]
        pin = by_id.get(key)
        filenames = {f"gta6-{key}.webp", f"{key}.webp", f"{key}.jpg"}
        if (not PIN_ID.fullmatch(key) or not pin or key in ids or pin["name"] != row["name"]
                or not isinstance(note, str) or not 95 <= len(note) <= 300 or note.strip() != note
                or note in notes or filename not in filenames):
            raise ValueError(f"Unverified card note: {key}")
        ids.add(key)
        notes.add(note)
        pending.append((pin, note, {"name": "Open GTA 6 Map · Gameplay reference", "url": FRAMES + filename}))
    for pin, note, evidence in pending:
        if not pin.get("description") and not pin.get("reference_source"):
            pin.update(description=note, reference_source=evidence)
    return ids
