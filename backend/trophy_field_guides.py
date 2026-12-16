"""Original progress guides and exact existing range-panel overlays."""
import json
from pathlib import Path
import re

DATA = Path(__file__).parent / "data" / "trophy_field_guides.json"
ROOT = "https://www.powerpyx.com/"
SOURCES = {
    "roadmap": ROOT + "gta-6-grand-theft-auto-vi-trophy-guide-roadmap/",
    "completion": ROOT + "gta-6-100-completion-checklist-guide/",
    "fish": ROOT + "gta-6-catch-a-bigger-fish-walkthrough/",
    "cards": ROOT + "gta-6-all-collectible-card-sets-locations/",
    "ranges": ROOT + "gta-6-all-shooting-range-gold-medal-challenges/",
}
VIDEO = "https://www.youtube.com/watch?v=PPlSEsECToo"
CONTEXT = {"shooting-range-004", "shooting-range-014", "shooting-range-015"}
RANGE_GUIDE = "guides/completion-reference-range-medals"
RANGE_SLUG = re.compile(r"shooting-range-\d{3}")
TROPHY_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def review():
    return json.loads(DATA.read_text(encoding="utf-8"))


def source(key, locus):
    return {"locus": locus, "name": "PowerPyx · Gameplay guide", "url": SOURCES[key],
            "checked": "2026-12-10", "status": "reported"}


def clip(row):
    return {"name": "PowerPyx · Course recording", "url": VIDEO + f"&t={row['offset']}s"}


def apply_range_panels(pins, rows=None):
    rows = review()["ranges"] if rows is None else rows
    index = {p["id"]: p for p in pins if p["kind"] == "range"}
    seen, queued = set(), []
    for row in rows:
        key = row["id"]
        pin = index.get(key)
        if (not RANGE_SLUG.fullmatch(key) or not pin or key in seen
                or row["name"] != pin["name"] or not 110 <= len(row["body"]) <= 380
                or type(row["offset"]) is not int or not 0 <= row["offset"] <= 2400):
            raise ValueError(f"Unknown, duplicate or unverified range panel: {key}")
        seen.add(key)
        if not pin.get("description") and not pin.get("reference_source"):
            queued.append((pin, row["body"], source("ranges", pin["name"]) if key in CONTEXT else clip(row)))
    if seen != set(index) or len(seen - CONTEXT) != 12:
        raise ValueError("Reviewed range set does not match the live map identities")
    for pin, note, link in queued:
        pin.update(description=note, reference_source=link)
    return {pin["id"] for pin, _, _ in queued}


def add_trophy_and_range_guides(dossiers, rows=None):
    data = review() if rows is None else rows
    staged, seen_text = {}, set()
    for row in data["trophies"]:
        slug, text = row["slug"], row["body"]
        key = "trophies/" + slug
        if (not TROPHY_SLUG.fullmatch(slug) or slug.startswith("hidden-") or key in staged
                or text in seen_text or not 125 <= len(text) <= 460
                or not 8 <= len(row["title"]) <= 75 or type(row["spoiler"]) is not bool
                or row["evidence"] not in SOURCES):
            raise ValueError(f"Unverified or duplicate trophy guide: {key}")
        seen_text.add(text)
        claim = source(row["evidence"], row["title"])
        staged[key] = {"key": "trophies", "slug": slug, "status": "community",
                       "source": claim, "checked": claim["checked"], "metrics": [],
                       "sections": [{"title": row["title"], "spoiler": row["spoiler"],
                                     "blocks": [{"t": "p", "text": text, "claim_source": claim}]}]}
    # The published Cunning Stunts record is produced here, not from the legacy authored file.
    stunt = staged.get("trophies/cunning-stunts")
    if stunt is not None:
        checked = "2026-12-16"
        stunt["sections"].append({
            "title": "Check whether a jump registered", "spoiler": False,
            "blocks": [
                {"t": "p", "text": 'Highlight Stunt Jumps in Progress → Activities → Stunts and press the right stick to see the regional breakdown. If you are checking a particular jump, switch to Exploration → Stunt Spots → Stunt Jumps on the in-game map and compare its named marker with the regional counter. A discovered marker is purple; a completed one is white.',
                 "claim_source": {"name": "PowerPyx · Stunt Jumps walkthrough", "url": 'https://www.powerpyx.com/gta-6-all-stunt-jump-locations/',
                                  "checked": checked, "status": "reported", "locus": "Regional progress and map colours"}},
                {"t": "p", "text": 'Rockstar’s 30 November notes identify a registration bug that blocked the reward for completing every Stunt Jump. That reward is separate from Cunning Stunts, which can use spots from all four categories. The patch notes do not promise to restore any specific missing completion retroactively.',
                 "claim_source": {"name": "Rockstar Support · November 30 gameplay fixes", "url": 'https://support.rockstargames.com/articles/2Xfk96a8GyQSMKFrogTzNL/gtavi-title-update-930-087-001-notes-ps5-xbox-series-x-or-s',
                                  "checked": checked, "status": "official", "locus": "Stunt Jump completion reward"}},
            ],
        })
    if len(staged) != 18:
        raise ValueError("Incomplete reviewed trophy cohort")
    anchor = "Compare courses by venue"
    guide = dossiers[RANGE_GUIDE]
    ref = source("ranges", "Timed and points-based course roster")
    by_venue = {}
    courses = sorted((r for r in data["ranges"] if r["id"] not in CONTEXT), key=lambda r: r["offset"])
    for row in courses:
        name = "Griffin" if row["name"].startswith("Griffin ") else "Rodgers Ranch"
        by_venue.setdefault(name, []).append({
            "title": row["name"].removeprefix(name + " "),
            "meta": f"{row['offset'] // 60}:{row['offset'] % 60:02}",
        })
    if set(by_venue) != {"Griffin", "Rodgers Ranch"} or any(len(v) != 6 for v in by_venue.values()):
        raise ValueError("Incomplete range guide roster")
    section = {"title": anchor, "spoiler": False, "blocks": [
        {"t": "p", "text": "A Griffin result is timed; a Rodgers Ranch result is points-based. In the Griffin list, the third tier can be called Advanced or Master depending on the course. Rodgers lists four tiers per course. Find the missing tier in the game’s Shooting Ranges menu, then use the chapter times below in the video embedded in the linked walkthrough. The matching map marker links straight to its chapter.", "claim_source": ref},
        *[block for venue, choices in by_venue.items() for block in (
            {"t": "sub", "text": venue}, {"t": "list", "track": False, "items": choices}
        )],
    ]}
    previous = [s for s in guide["sections"] if s["title"] == anchor]
    if previous and previous != [section]:
        raise ValueError(f"Preserve existing guide section: {anchor}")
    pending = {}
    for key, row in staged.items():
        if key in dossiers and dossiers[key] != row:
            raise ValueError(f"Preserve existing editorial dossier: {key}")
        if key not in dossiers:
            pending[key] = row
    if not previous:
        pending[RANGE_GUIDE] = {**guide, "sections": [*guide["sections"], section]}
    dossiers.update(pending)
    return set(pending)
