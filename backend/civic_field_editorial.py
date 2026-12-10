"""Original exterior orientation and exact existing dossier cross-references."""
import json
from pathlib import Path
import re

from card_pin_editorial import _evidence

DATA = Path(__file__).parent / "data" / "civic_field_notes.json"
ID = re.compile(r"(fire-station|hospital|police-station|landmark|city-town|street-food|bus-stop)-[0-9]{3}")
KINDS = {"fire-station": "civic", "hospital": "civic", "police-station": "civic",
         "landmark": "building", "city-town": "building", "street-food": "food", "bus-stop": "transport"}
HOSPITAL_VIDEO = "https://www.youtube.com/watch?v=2S2WAl1h_hQ"
ARTICLES = {
    "landmarks/hamilton-private-health-clinic-l875": (
        "Hamilton Private Health Clinic", "hospital-008", "Which Key Lento clinic is this?",
        "Look for the Hamilton name and round H emblem above the car park. This is the private clinic, not the separate Key Lento Medical Offices with its own sign above the columns. If both the Hamilton landmark and clinic pins are visible, they refer to the same building frontage, not two clinics.",
    ),
    "businesses/a-roamer-wild-coffee-street-food-152": (
        "A-Roamer Wild Coffee", "street-food-152", "A coffee trailer, not a shopfront",
        "The archived approach shows a small roadside trailer at a wooded turnout, with the service window opening towards the dirt. Look for the trailer rather than a coffee-shop sign over a doorway. This frame documents the setting; it does not establish a product list or when service is available.",
    ),
}


def rows():
    return json.loads(DATA.read_text(encoding="utf-8"))


def audit_row(row):
    key, name, kind, frame, text = (row[k] for k in ("id", "name", "kind", "frame", "note"))
    match = ID.fullmatch(key)
    if (not match or kind != KINDS[match[1]] or not name or not isinstance(text, str)
            or not 95 <= len(text) <= 270 or text.strip() != text):
        raise ValueError(f"Unverified exterior reference: {key}")
    return _evidence(key, frame)


def apply_civic_panels(pins, updates=None):
    updates = rows() if updates is None else updates
    by_id = {p["id"]: p for p in pins}
    seen, notes, pending = set(), set(), []
    for row in updates:
        key, note = row["id"], row["note"]
        ref = audit_row(row)
        pin = by_id.get(key)
        if (key in seen or note in notes or not pin
                or (pin["name"], pin["kind"]) != (row["name"], row["kind"])):
            raise ValueError(f"Unverified map record: {key}")
        seen.add(key)
        notes.add(note)
        if pin.get("description") == note and pin.get("reference_source") == ref:
            continue
        if pin.get("description") or pin.get("reference_source"):
            raise ValueError(f"Preserve newer exterior note: {key}")
        pending.append((pin, note, ref))
    for pin, note, ref in pending:
        pin.update(description=note, reference_source=ref)
    return {p["id"] for p, _, _ in pending}


def append_civic_articles(dossiers):
    index = {x["id"]: x for x in rows()}
    pending = []
    for key, (name, pin_id, heading, body) in ARTICLES.items():
        doc, pin = dossiers.get(key), index[pin_id]
        if not doc or doc.get("name") != name or pin["name"] != name or doc.get("spoiler"):
            raise ValueError(f"Unverified exterior dossier: {key}")
        ref = audit_row(pin)
        claim = {**ref, "locus": f"{pin_id} · exterior gameplay reference",
                 "status": "observed", "checked": "2026-12-10"}
        block = {"t": "p", "text": body, "claim_source": claim}
        section = {"title": heading, "spoiler": False, "blocks": [block]}
        sources = list(doc.get("sources", []))
        extra = [ref]
        if pin_id == "hospital-008":
            extra.append({"name": "Hospital locations walkthrough · Hamilton at 01:38", "url": HOSPITAL_VIDEO + "&t=98s"})
        current = [s for s in doc["sections"] if s.get("title") == heading]
        if current == [section]:
            continue
        if current:
            raise ValueError(f"Keep newer dossier notes: {key}")
        known = {s["url"] for s in sources}
        pending.append((key, {**doc, "sections": [*doc["sections"], section],
                              "sources": sources + [s for s in extra if s["url"] not in known]}))
    dossiers.update(pending)
    return len(pending)
