"""Reviewed original observations for exact existing bus stops and gyms pins."""
import json
from pathlib import Path
import re

from card_pin_editorial import _evidence

DATA = Path(__file__).parent / "data" / "bus_gym_field_notes.json"
KEY = re.compile(r"(?:bus-stop|gym)-[0-9]{3}")
GYM_VIDEO = "https://www.youtube.com/watch?v=EGKRyhN9z18"
GYM_VIDEO_TIMES = {"gym-005": "257s", "gym-008": "185s"}


def _reference(key, value):
    if key in GYM_VIDEO_TIMES:
        url = f"{GYM_VIDEO}&t={GYM_VIDEO_TIMES[key]}"
        if value == url:
            return {"name": "HarryNinetyFour · Gym entrance gameplay", "url": url}
        raise ValueError(f"Unverified gym video: {key}")
    return _evidence(key, value)


def apply_bus_gym_locations(pins, rows=None):
    rows = json.loads(DATA.read_text(encoding="utf-8")) if rows is None else rows
    index = {x["id"]: x for x in pins}
    seen, notes, pending = set(), set(), []
    for r in rows:
        key, note = r["id"], r["note"]
        p = index.get(key)
        if (not KEY.fullmatch(key) or not p or key in seen or note in notes
                or p["name"] != r["name"] or p["kind"] != r["kind"]
                or not isinstance(note, str) or not 95 <= len(note) <= 275):
            raise ValueError(f"Unverified bus/gym location: {key}")
        ref = _reference(key, r["frame"])
        seen.add(key)
        notes.add(note)
        if p.get("description") == note and p.get("reference_source") == ref:
            continue
        if p.get("description") or p.get("reference_source"):
            raise ValueError(f"Retain newer bus/gym note: {key}")
        pending.append((p, note, ref))
    for p, note, ref in pending:
        p.update(description=note, reference_source=ref)
    return {p["id"] for p, _, _ in pending}
