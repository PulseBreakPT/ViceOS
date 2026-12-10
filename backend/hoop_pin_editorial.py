"""Reviewed original gameplay observations on existing basketball pins."""
import json
import re
from pathlib import Path

DATA = Path(__file__).parent / "data" / "hoop_pin_notes.json"
OGM_REVISION = "e91031995f3057fe850b88e31cf71dabf270fcef"
OGM_FRAMES = f"https://github.com/fbritoferreira/gta6/blob/{OGM_REVISION}/public/screenshots/"
POWERPYX_FRAMES = "https://www.powerpyx.com/wp-content/uploads/"
# Close in-game maps for two ends of the overpass courts and the named hangar shot.
POWERPYX_BY_PIN = {
    "basketball-055": "gta-6-basketball-hoop-37.jpg",
    "basketball-056": "gta-6-basketball-hoop-38.jpg",
    "basketball-006": "gta-6-basketball-hoop-82.jpg",
}


def hoop_evidence(key, filename):
    if key in POWERPYX_BY_PIN and filename == POWERPYX_BY_PIN[key]:
        return {"name": "PowerPyx · In-game hoop location", "url": POWERPYX_FRAMES + filename}
    expected = f"gta6-{key}.webp" if key != "basketball-090" else f"{key}.webp"
    if key not in {"basketball-055", "basketball-056"} and filename == expected:
        return {"name": "Open GTA 6 Map · Gameplay reference", "url": OGM_FRAMES + filename}
    raise ValueError(f"Unverified hoop evidence: {key}")


def add_hoop_notes(pins, rows=None):
    if rows is None:
        rows = json.loads(DATA.read_text(encoding="utf-8"))
    by_id = {pin["id"]: pin for pin in pins if pin["kind"] == "hoop"}
    pending = []
    seen, notes, urls = set(), set(), set()
    for row in rows:
        key, note = row["id"], row["description"]
        pin = by_id.get(key)
        if (not pin or key in seen or pin["name"] != row["name"]
                or not re.fullmatch(r"basketball-[0-9]{3}", key)
                or not isinstance(note, str) or not 95 <= len(note) <= 290
                or note != note.strip() or note in notes):
            raise ValueError(f"Unverified hoop note: {key}")
        source = hoop_evidence(key, row["evidence"])
        if source["url"] in urls:
            raise ValueError(f"Repeated hoop evidence: {key}")
        seen.add(key)
        notes.add(note)
        urls.add(source["url"])
        pending.append((pin, note, source))
    for pin, note, source in pending:
        if not pin.get("description") and not pin.get("reference_source"):
            pin.update(description=note, reference_source=source)
    return seen
