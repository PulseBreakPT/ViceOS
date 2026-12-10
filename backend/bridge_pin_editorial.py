"""Original editorial notes, keyed to existing Under the Bridges map challenges."""
import json
import re
from pathlib import Path

DATA = Path(__file__).parent / "data" / "bridge_pin_notes.json"
IMAGE_BASE = "https://www.powerpyx.com/wp-content/uploads/"
SOURCE_NAME = "PowerPyx · In-game bridge location"


def add_bridge_notes(pins, rows=None):
    if rows is None:
        rows = json.loads(DATA.read_text(encoding="utf-8"))
    by_id = {pin["id"]: pin for pin in pins if pin["kind"] == "bridge"}
    seen, captions, evidence = set(), set(), set()
    matched = []
    for row in rows:
        key, note, frame = row["id"], row["description"], row["evidence"]
        pin = by_id.get(key)
        if (not pin or key in seen or pin["name"] != row["name"]
                or not re.fullmatch(r"under-the-bridge-[0-9]{3}", key)
                or not isinstance(note, str) or not 95 <= len(note) <= 290
                or note != note.strip() or note in captions
                or not re.fullmatch(r"gta-6-bridge-[0-9]+-[a-z0-9-]+\.jpg", frame)
                or frame in evidence):
            raise ValueError(f"Unverified bridge note: {key}")
        seen.add(key)
        captions.add(note)
        evidence.add(frame)
        matched.append((pin, note, frame))
    for pin, note, frame in matched:
        if not pin.get("description") and not pin.get("reference_source"):
            pin["description"] = note
            pin["reference_source"] = {"name": SOURCE_NAME, "url": IMAGE_BASE + frame}
    return seen
