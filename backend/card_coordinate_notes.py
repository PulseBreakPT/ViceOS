"""Reviewed per-card evidence on already-existing native map points."""
import json
from pathlib import Path
import re

DATA = Path(__file__).parent / "data" / "card_coordinate_notes.json"
SOURCE = "https://gta6direct.com/shared/collectibles/collectible-cards"
PROGRESS = "https://www.powerpyx.com/gta-6-100-completion-checklist-guide/"
GUIDE = "guides/completion-reference-card-sets"
CARD_ID = re.compile(r"(?:collectible-card|card-[a-z0-9-]+)-[0-9]{3}")
LEGACY = {"hidden-package-001", "hidden-package-006", "hidden-package-007", "hidden-package-013"}
EVIDENCE_ID = re.compile(r"spot-card-[a-z0-9-]+-[1-9][0-9]?")


def reviewed(rows=None):
    rows = json.loads(DATA.read_text(encoding="utf-8")) if rows is None else rows
    if len(rows) != 31:
        raise ValueError("Unexpected reviewed card count")
    ids, references = set(), set()
    for r in rows:
        key, evidence = r["id"], r["evidence"]
        if ((key not in LEGACY and not CARD_ID.fullmatch(key)) or key in ids
                or not EVIDENCE_ID.fullmatch(evidence) or evidence in references
                or not 95 <= len(r["note"]) <= 350 or not 10 <= len(r["display"]) <= 90):
            raise ValueError(f"Unverified or duplicate card note: {key}")
        ids.add(key)
        references.add(evidence)
    return rows


def apply_verified_cards(pins, rows=None):
    rows = reviewed(rows)
    by_id = {p["id"]: p for p in pins if p["kind"] == "card"}
    pending = []
    for r in rows:
        p = by_id.get(r["id"])
        ref = {"name": "GTA6Direct · Card location reference", "url": SOURCE + "#" + r["evidence"]}
        if not p:
            raise ValueError(f"Missing native card identity: {r['id']}")
        if p["name"] == r["display"] and p.get("description") == r["note"] and p.get("reference_source") == ref:
            continue
        if p["name"] != r["name"] or p.get("description") or p.get("reference_source"):
            raise ValueError(f"Preserve previously authored card: {r['id']}")
        pending.append((p, {"name": r["display"], "description": r["note"], "reference_source": ref}))
    for p, fields in pending:
        p.update(fields)
    return {p["id"] for p, _ in pending}


def append_card_variant_guide(dossiers):
    d = dossiers[GUIDE]
    title = "Check the variant in the game’s set"
    claim = {"name": "PowerPyx · Completion checklist", "url": PROGRESS, "locus": "Collectible Card Sets",
             "checked": "2026-12-10", "status": "reported"}
    section = {"title": title, "spoiler": False, "blocks": [
        {"t": "p", "text": "Finish 15 different sets for the 100% line; a collection of 15 loose cards will not fill it. The separate Don’t Touch My Deck trophy needs only three complete sets. The map’s pin count is not the number of unique slots in the game’s collection.", "claim_source": claim},
        {"t": "p", "text": "Use the set name and slot or edition to identify a missing card. Silver Lexi Campbell is on a shop desk, while Gold is at the drive-in. Two different John Morgan editions can be listed at the same framed jersey. Check the in-game set before treating a second marker as another distinct card."},
        {"t": "list", "track": False, "items": [
            {"title": "Don’t Touch My Deck trophy", "ref": ["trophies", "dont-touch-my-deck"]},
            {"title": "Nine1Nine set reference", "ref": ["guides", "card-set-reference-nine1nine-dancers"]},
        ]},
    ]}
    old = [s for s in d["sections"] if s["title"] == title]
    if old:
        if old != [section]:
            raise ValueError("Preserve existing card guide")
        return set()
    dossiers[GUIDE] = {**d, "sections": [*d["sections"], section]}
    return {GUIDE}
