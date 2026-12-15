"""Original, individually reviewed descriptions of existing Leonida venues."""

import json
from pathlib import Path
import re

from card_pin_editorial import _add_notes, _evidence

DATA = Path(__file__).parent / "data" / "business_observations.json"
PIN = re.compile(r"(?:bar|cafe-takeout|street-food)-[0-9]{3}")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
TITLE = "Recognising the venue"


def load_observations():
    return json.loads(DATA.read_text(encoding="utf-8"))


def add_business_map_notes(pins, rows=None):
    rows = load_observations() if rows is None else rows
    return _add_notes(pins, rows, "food", PIN)


def add_business_editorial(dossiers, rows=None):
    rows = load_observations() if rows is None else rows
    pending = []
    seen = set()
    for row in rows:
        key, slug = row["id"], row["slug"]
        dossier = dossiers.get(("businesses", slug))
        if (not PIN.fullmatch(key) or not SLUG.fullmatch(slug) or not slug.endswith("-" + key)
                or key in seen or dossier is None or dossier.get("spoiler")
                or (dossier.get("key"), dossier.get("slug"), dossier.get("name"))
                != ("businesses", slug, row["name"])):
            raise ValueError(f"Unverified business identity: {key}")
        seen.add(key)
        pending.append((dossier, row["description"], _evidence(key, row["evidence"])))
    for dossier, note, ref in pending:
        sections = dossier.setdefault("sections", [])
        if not any(section.get("title") == TITLE for section in sections):
            sections.insert(0, {"title": TITLE, "blocks": [{"t": "p", "text": note}]})
        sources = dossier.setdefault("sources", [])
        if not any(source["url"] == ref["url"] for source in sources):
            sources.append(ref)


POOL_SOURCE = "https://www.powerpyx.com/gta-6-all-pool-opponent-locations/"
POOL_VENUES = {
    "the-rusty-anchor-food-and-drink-002": (
        "The Rusty Anchor", "Look inside the bar in Key Lento",
        "For the named pool opponent in Key Lento, use the bar rather than the separate Outdoor Bar marker. The opponent is not always present in the reported playthrough; if the table is quiet, come back later or plan a different venue.",
    ),
    "skeeter-s-bar-012": (
        "Skeeter's", "Look on the south side of Skeeter’s",
        "The opponent guide places the table at the south side of Skeeter’s in Hamlet. Once you find the parking area, continue round that side of the building instead of looking for a match at the roadside sign.",
    ),
    "zotico-s-bar-021": (
        "Zotico's", "Turn to Zotico’s east side for pool",
        "Use the east side of the Balsero bar for the table in the opponent guide. The serving counter helps identify Zotico’s but is not where the guide places the match.",
    ),
    "jacob-s-tavern-bar-bar-004": (
        "Jacob's Tavern Bar", "Use the north side of the tavern",
        "The guide puts the match at the table on the tavern’s north side. The Pay ’n’ Spray in this part of Millport is a nearby landmark, not a second venue for the opponent.",
    ),
    "delights-nightclub-002": (
        "Delights", "Check admission before planning a match",
        "The opponent guide puts the table in the middle of Delights, inside the cabaret. Access can vary with story progress. If you cannot enter, use another venue for now instead of assuming you missed your chance for good.",
    ),
    "kowaachobee-cafe-bar-cafe-takeout-014": (
        "Kowaachobee Cafe & Bar", "Look west of the café building",
        "At Kowaachobee in Buckskin Swamp, the reported opponent table is on the west side. Use the café signs to identify the venue, then look beyond the seating along the entrance before ruling out a match.",
    ),
}


def add_pool_venue_editorial(dossiers):
    pending = []
    for slug, (name, title, note) in POOL_VENUES.items():
        key = ("businesses", slug)
        record = dossiers.get(key)
        if (not record or record.get("spoiler")
                or (record.get("key"), record.get("slug"), record.get("name")) != (*key, name)):
            raise ValueError(f"Unverified pool venue identity: {slug}")
        source = {"name": "PowerPyx · Pool opponent playthrough", "url": POOL_SOURCE}
        claim = {**source, "locus": name, "status": "reported", "checked": "2026-12-15"}
        section = {"title": title, "spoiler": False, "blocks": [{"t": "p", "text": note, "claim_source": claim}]}
        sections = record["sections"]
        previous = [s for s in sections if s.get("title") == title]
        if previous == [section]:
            continue
        if previous:
            raise ValueError(f"Retain newer pool venue note: {slug}")
        sources = list(record["sources"])
        if not any(s.get("url") == POOL_SOURCE for s in sources):
            sources.append(source)
        pending.append((key, {**record, "sections": [*sections, section], "sources": sources}))
    dossiers.update(pending)
    return set(key for key, _ in pending)


def stage_thirsty_wolf_reference(dossiers, entries, pins):
    """Add an article to the existing bar entry, not a second venue or marker."""
    key = ("businesses", "the-thirsty-wolf-bar-110")
    entry = next((e for e in entries if (e.get("category"), e.get("slug")) == key), None)
    if entry is None:
        return False
    if key in dossiers:
        return False  # Keep a dossier already edited by the maintainer.
    by_id = {p["id"]: p for p in pins}
    bar, table = by_id.get("bar-110"), by_id.get("pool-004")
    if (entry.get("name") != "The Thirsty Wolf" or entry.get("spoiler")
            or (entry.get("map") or {}).get("pin") != "bar-110"
            or not bar or (bar["kind"], bar["name"]) != ("food", "The Thirsty Wolf")
            or not table or (table["kind"], table["name"]) != ("arcade", "Opponent Pool - The Thirsty Wolf")):
        raise ValueError("Unverified Thirsty Wolf bar or pool identity")
    pool = {"name": "PowerPyx · Pool opponent playthrough", "url": POOL_SOURCE,
            "locus": "The Thirsty Wolf: north side table", "status": "reported", "checked": "2026-12-15"}
    labels = {"name": "GTA Town · Bars and clubs", "url": "https://gtatown.com/map/bars",
              "locus": "The Thirsty Wolf under East Ambrosia", "status": "reported", "checked": "2026-12-15"}
    dossiers[key] = {
        "key": key[0], "slug": key[1], "name": entry["name"], "status": "community",
        "summary": "A bar with a separately marked pool opponent. Guides orient the same stop from Ambrosia or Belville.",
        "catalogue_promote": False,
        "source": entry["source"], "sources": [entry["source"], pool, labels], "metrics": [],
        "sections": [
            {"title": "Go to the opponent’s table", "spoiler": False, "blocks": [
                {"t": "p", "text": "Use the opponent marker rather than the bar entrance when you come for pool. "
                                   "In the playthrough, the table is on the north side. Look for an available opponent "
                                   "before relying on this stop for the Pool Streak challenge.",
                 "claim_source": pool},
                {"t": "list", "track": False, "items": [
                    {"title": "Open the opponent table on the map", "map_pin": "pool-004"},
                    {"title": "Open the bar on the map", "map_pin": "bar-110"},
                ]},
            ]},
            {"title": "Why maps may label the area differently", "spoiler": False, "blocks": [
                {"t": "p", "text": "GTA Town lists the bar under East Ambrosia; the pool walkthrough approaches it "
                                   "from the northwest edge of Belville. Use the venue’s name and existing pins "
                                   "rather than treating the two area names as different stops.",
                 "claim_source": labels},
            ]},
        ],
    }
    return True
