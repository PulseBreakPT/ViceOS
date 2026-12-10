"""Reviewed original observations for exact existing clothing and gear pins."""
import json
from pathlib import Path
import re

from card_pin_editorial import _evidence

DATA = Path(__file__).parent / "data" / "style_location_notes.json"
KEY = re.compile(r"clothing(?:-pickups)?-[0-9]{3}")


def apply_style_locations(pins, rows=None):
    rows = json.loads(DATA.read_text(encoding="utf-8")) if rows is None else rows
    index = {x["id"]: x for x in pins}
    seen, notes, pending = set(), set(), []
    for r in rows:
        key, note = r["id"], r["note"]
        p = index.get(key)
        if (not KEY.fullmatch(key) or not p or key in seen or note in notes
                or p["name"] != r["name"] or p["kind"] != r["kind"]
                or not isinstance(note, str) or not 95 <= len(note) <= 235):
            raise ValueError(f"Unverified clothing location: {key}")
        ref = _evidence(key, r["frame"])
        seen.add(key)
        notes.add(note)
        if p.get("description") == note and p.get("reference_source") == ref:
            continue
        if p.get("description") or p.get("reference_source"):
            raise ValueError(f"Retain newer style note: {key}")
        pending.append((p, note, ref))
    for p, note, ref in pending:
        p.update(description=note, reference_source=ref)
    return {p["id"] for p, _, _ in pending}
