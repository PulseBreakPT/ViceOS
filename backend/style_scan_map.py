"""Reviewed appearance scans, retaining native map identities and coordinates."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

DATA = Path(__file__).parent / "data" / "style_scan_map_notes.json"
CLIP = "https://www.youtube.com/watch?v=gITXPO1JQu4"
CHECKLIST = "https://www.powerpyx.com/gta-6-100-completion-checklist-guide/"
GROUPS = {"J": "Jason style scan", "L": "Lucia style scan", "T": "Tattoo style scan"}
TOTALS = {"J": 13, "L": 15, "T": 17}
RECORD = "guides/completion-reference-styles"
ID = re.compile(r"(?:style-)?magazine-\d{3}")


def reviewed(rows=None):
    rows = json.loads(DATA.read_text(encoding="utf-8")) if rows is None else rows
    if Counter(row["group"] for row in rows) != TOTALS:
        raise ValueError("Unexpected appearance-scan roster")
    seen, offsets, titles = set(), set(), set()
    for r in rows:
        key, second = r["id"], r["offset"]
        if (not ID.fullmatch(key) or key in seen or second in offsets
                or type(second) is not int or not 0 <= second <= 1650
                or not 5 <= len(r["title"]) <= 70 or r["title"].casefold() in titles
                or not 90 <= len(r["body"]) <= 380):
            raise ValueError(f"Unverified or duplicate appearance scan: {key}")
        seen.add(key)
        offsets.add(second)
        titles.add(r["title"].casefold())
    return rows


def apply_style_scan_panels(pins, rows=None):
    rows = reviewed(rows)
    lookup = {p["id"]: p for p in pins if p["kind"] == "magazine"}
    staged = []
    for r in rows:
        key, name, group = r["id"], r["title"], GROUPS[r["group"]]
        pin = lookup.get(key)
        if not pin:
            raise ValueError(f"Missing native style marker: {key}")
        suffix = r["body"]
        ref = {"name": "Perfect Score · Original gameplay", "url": CLIP + f"&t={r['offset']}s"}
        original = pin.get("description") or ""
        if pin["name"] == name and pin["type"] == group and pin.get("reference_source") == ref and original.endswith(suffix):
            continue
        if (pin["name"] != r["before_name"] or pin["type"] != r["before_type"]
                or hashlib.sha256(original.encode()).hexdigest() != r["before_sha256"]
                or pin.get("reference_source")):
            raise ValueError(f"Preserve changed upstream style marker: {key}")
        description = (original.rstrip() + " " if original else "") + suffix
        staged.append((pin, {"name": name, "type": group, "description": description, "reference_source": ref}))
    for pin, fields in staged:
        pin.update(fields)
    return {pin["id"] for pin, _ in staged}


def extend_style_reference(dossiers, rows=None):
    rows = reviewed(rows)
    doc = dossiers[RECORD]
    title = "Scan style magazines rather than reading them"
    claim = {"name": "PowerPyx · Completion checklist", "url": CHECKLIST, "locus": "Discovered Styles",
             "checked": "2026-12-10", "status": "reported"}
    blocks = [{"t": "p", "text": "Discovered Styles has 45 appearance scans and 34 watches. Any 70 of 79 count. If you scan all 45 magazines, you still need any 25 watches. Use WAiNK on the cover, then visit the appropriate salon or tattoo studio to apply the unlock. Reading a magazine is tracked separately.", "claim_source": claim},
              {"t": "p", "text": "The chapters below identify the scans, not the number of design variants. Search the named scan on the map for the matching point and its linked gameplay chapter."}]
    for group, label in GROUPS.items():
        subset = sorted((r for r in rows if r["group"] == group), key=lambda r: r["offset"])
        blocks += [{"t": "sub", "text": label + "s"},
                   {"t": "list", "track": False, "items": [
                       {"title": r["title"], "meta": f"{r['offset'] // 60}:{r['offset'] % 60:02}"} for r in subset]}]
    section = {"title": title, "spoiler": False, "blocks": blocks}
    existing = [s for s in doc["sections"] if s["title"] == title]
    if existing:
        if existing != [section]:
            raise ValueError("Preserve prior style reference section")
        return set()
    sources = list(doc.get("sources") or [])
    if not any(s.get("url") == CLIP for s in sources):
        sources.append({"name": "Perfect Score · All 45 style magazine scans", "url": CLIP})
    dossiers[RECORD] = {**doc, "sections": [*doc["sections"], section], "sources": sources}
    return {RECORD}


def extend_luxury_watch_reference(dossiers):
    """Distinguish reported pickup markers from the game's wardrobe count."""
    watches = "collectibles/x-luxury-watch"
    menu = {"name": "AllThings.How · wardrobe, Progress and pawn shop gameplay",
            "url": "https://allthings.how/gta-6-luxury-watches/"}
    list_source = {"name": "PowerPyx · watch counter and wardrobe names",
                   "url": "https://www.powerpyx.com/gta-6-all-luxury-watches-locations/"}
    additions = {
        watches: {"title": "Count watches in-game, not map markers", "spoiler": False, "blocks": [
            {"t": "p", "text": "The map count describes reported pickup locations, not the number of unique unlocks. In the pause menu, open Progress > Collections > Exploration > Discovered Styles. Use its Luxury Watches line to check progress toward the 34 watches recorded by the game.",
             "claim_source": menu},
            {"t": "p", "text": "A collectible watch appears under Accessories > Watches in the wardrobe. A pawn-shop sign does not make it saleable: a gameplay check with watches already collected shows that the collectible-sale screen does not list the watches. Don't count an estimated value as cash earned.",
             "claim_source": menu},
        ]},
        RECORD: {"title": "Check names in the wardrobe and totals in Progress", "spoiler": False, "blocks": [
            {"t": "p", "text": "The Luxury Watches counter shows how many you have found. It doesn't give a named list. To identify a specific find, open Accessories > Watches in the wardrobe and check the model and finish.",
             "claim_source": list_source},
            {"t": "list", "track": False, "items": [
                {"title": "Luxury Watches: pickup map and wardrobe checks", "ref": watches.split("/")}]},
        ]},
    }
    changed = set()
    for key, section in additions.items():
        doc = dossiers[key]
        existing = [s for s in doc["sections"] if s["title"] == section["title"]]
        if existing:
            if existing != [section]:
                raise ValueError(f"Preserve prior luxury-watch section: {key}")
            continue
        sources = list(doc.get("sources") or [])
        claim = section["blocks"][0]["claim_source"]
        if not any(s.get("url") == claim["url"] for s in sources):
            sources.append(claim)
        dossiers[key] = {**doc, "sections": [*doc["sections"], section], "sources": sources}
        changed.add(key)
    return changed
