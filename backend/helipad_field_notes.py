"""Reviewed navigation cues for existing GTA VI helipad pins."""
import json
from pathlib import Path
import re

DATA = Path(__file__).parent / "data" / "helipad_field_notes.json"
GUIDE = "challenges/helipad-flyovers"
WALKTHROUGH = "https://www.powerpyx.com/gta-6-all-challenges-guide/"
CHART = "https://www.powerpyx.com/wp-content/uploads/gta6-challenges-{}.jpg"
FRAME = ("https://github.com/fbritoferreira/gta6/blob/"
         "e91031995f3057fe850b88e31cf71dabf270fcef/public/screenshots/gta6-{}.webp")
FRAME_ONLY = {3, 8, 13, 19, 20}
CHARTS = {46, 47, 48, 49, 50, 51, 52}


def reviewed(rows=None):
    rows = json.loads(DATA.read_text(encoding="utf-8")) if rows is None else rows
    if len(rows) != 38:
        raise ValueError("Incomplete helipad review")
    ids, notes = set(), set()
    for r in rows:
        key, note, chart = r["id"], r["note"], r["chart"]
        if (not re.fullmatch(r"helipad-0[0-5][0-9]", key) or key in ids or note in notes
                or not isinstance(chart, int) or chart not in CHARTS | {0}
                or (chart == 0) != (int(key[-3:]) in FRAME_ONLY)
                or not r["name"] or not 95 <= len(note) <= 275):
            raise ValueError(f"Unverified or duplicate helipad observation: {key}")
        ids.add(key)
        notes.add(note)
    return rows


def apply_helipad_notes(pins, rows=None):
    by_id = {p["id"]: p for p in pins if p["kind"] == "x-helipad"}
    pending = []
    for r in reviewed(rows):
        key = r["id"]
        p = by_id.get(key)
        ref = ({"name": "PowerPyx · In-game map reference", "url": CHART.format(r["chart"])}
               if r["chart"] else
               {"name": "Open GTA 6 Map · Gameplay reference", "url": FRAME.format(key)})
        if not p or p["name"] != r["name"]:
            raise ValueError(f"Missing native helipad identity: {key}")
        if p.get("description") == r["note"] and p.get("reference_source") == ref:
            continue
        if p.get("description") or p.get("reference_source"):
            raise ValueError(f"Preserve existing helipad note: {key}")
        pending.append((p, r["note"], ref))
    for p, note, ref in pending:
        p.update(description=note, reference_source=ref)
    return {p["id"] for p, _, _ in pending}


def append_helipad_guide(dossiers):
    d = dossiers[GUIDE]
    title = "Separate nearby rooftops from the map total"
    claim = {"name": "PowerPyx · Helipad Flyovers maps", "url": WALKTHROUGH,
             "locus": "Exploration #10 — Helipad Flyovers", "checked": "2026-12-10", "status": "reported"}
    section = {"title": title, "spoiler": False, "blocks": [
        {"t": "p", "text": "The in-game challenge calls for 41 Vice City and Vice Beach flyovers in under ten minutes, at no more than 100 feet above each pad. The walkthrough circles 43 candidate spots; the ViceOS map includes 56 helipad markers across Leonida. Neither map is an exact list of the registrations the challenge accepts.", "claim_source": claim},
        {"t": "p", "text": "Compare the roofs before treating a district as finished. Crosstown has two marked roofs north of the interchange. Downtown has three close circles inland of the waterfront, and the Tequesta Retreat image shows two separate round rooftops. The SW 5th Ave Towers marker points to a group, not a single roof."},
        {"t": "p", "text": "Use the in-game counter to confirm progress. A pad on this map, including the separate landing sites in Key Lento, Lummox or Port Gellhorn, is not proof that it registers for the city challenge."},
    ]}
    existing = [s for s in d["sections"] if s["title"] == title]
    if existing:
        if existing != [section]:
            raise ValueError("Preserve existing helipad guide")
        return set()
    dossiers[GUIDE] = {**d, "sections": [*d["sections"], section]}
    return {GUIDE}
