"""Append individually written, exact-identity field observations."""
import json
from pathlib import Path

DATA = Path(__file__).parent / "data" / "observed_field_notes.json"
SOURCES = {
    "https://www.gamesradar.com/games/grand-theft-auto/gta-6-chapter-1-walkthrough/11/",
    "https://www.wired.com/story/gta-vi-birders-paradise",
    "https://www.powerpyx.com/gta-6-all-brets-target-decks-locations-brets-hunts/",
    "https://gta6data.com/gta-6-waste-transfer-services-garbage-truck/",
    "https://www.odetoleonida.com/wiki/store-n-bolt/",
    "https://gtamapped.com/wildlife/sea-turtle",
    "https://www.powerpyx.com/gta-6-all-mammals/",
    "https://www.watchpreviously.com/news/gta-6-walkthrough/side-animal-study-logbook/",
    "https://www.audubon.org/magazine/birds-of-gta-6-field-guide-vice-city-wildlife",
    "https://www.powerpyx.com/gta-6-all-kenton-sets-locations-search-the-dive-sites/",
    "https://www.gamesradar.com/games/grand-theft-auto/gta-6-1010-murals/",
    "https://www.powerpyx.com/gta-6-all-1010-mural-locations/",
}


REVIEWED_ANIMAL_GROUPS = {
    "bottlenose-dolphin": "Mammals",
    "short-beaked-common-dolphin": "Mammals",
    "green-sea-turtle": "Reptiles & Amphibians",
    "cane-toad": "Wildlife",
    "eastern-spotted-skunk": "Wildlife",
    "nile-monitor": "Wildlife",
    "nine-banded-armadillo": "Wildlife",
    "nutria": "Wildlife",
    "wild-boar": "Wildlife",
}


def overlay(records, base, rows=None):
    if rows is None:
        rows = json.loads(DATA.read_text(encoding="utf-8"))
    identities = {(e["category"], e["slug"]): e for e in base}
    seen = set()
    for row in rows:
        key = (row["category"], row["slug"])
        source = row["source"]
        if key in seen or source["url"] not in SOURCES or not all(row.get(k) for k in ("title", "text")):
            raise ValueError(f"Invalid field observation: {key}")
        seen.add(key)
        entry = identities.get(key)
        record = records.get(key)
        # This already published dossier is linked by the live GTA Town boat
        # catalogue, not by a static base entity or an embedded entity.
        reviewed_boat = (
            key == ("vehicles", "hulls-sea-enchantress")
            and source["url"] == "https://www.gamesradar.com/games/grand-theft-auto/gta-6-chapter-1-walkthrough/11/"
            and record
            and record.get("name") == "Hulls Sea Enchantress"
            and record.get("source", {}).get("url") == "https://leonidabay.com/en/vehicles/sea-enchantress"
        )
        if not record or (not entry and not record.get("entity") and not reviewed_boat):
            continue
        facets = (entry or record.get("entity") or {}).get("facets", {})
        if key[0] == "animals" and facets.get("type") != REVIEWED_ANIMAL_GROUPS.get(key[1], "Birds"):
            continue
        if any(s["title"] == row["title"] for s in record["sections"]):
            continue
        block = {"t": "p", "text": row["text"]}
        if row.get("claim"):
            block["claim_source"] = {**source, **row["claim"]}
        section = {"title": row["title"], "blocks": [block]}
        section_sources = [source]
        if "stops" in row:
            stops = row["stops"]
            if (key != ("collectibles", "mural") or len(stops) != 5
                    or {x.get("map_pin") for x in stops} != {f"mural-{i:03d}" for i in range(1, 6)}
                    or any(not x.get("title") or not x.get("text") for x in stops)):
                raise ValueError(f"Invalid visual route stops: {key}")
            for stop in stops:
                if ref := stop.get("claim_source"):
                    if ref.get("url") not in SOURCES:
                        raise ValueError(f"Unverified field observation source: {key}")
                    section_sources.append({k: ref[k] for k in ("name", "url")})
            section["blocks"].append({"t": "list", "track": False, "items": stops})
        if row.get("spoiler") is True:
            section["spoiler"] = True
        record["sections"].append(section)
        references = record.setdefault("sources", [])
        for ref in section_sources:
            if not any(existing.get("url") == ref["url"] for existing in references):
                references.append(dict(ref))
