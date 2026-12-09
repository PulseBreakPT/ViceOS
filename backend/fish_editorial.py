"""Editorial overlays for already mapped GTA VI fish; never writes map data."""
import json
from pathlib import Path

MANIFEST = Path(__file__).parent / "data" / "fish_editorial_review.json"
SOURCES = {
    "roster": ("PowerPyx fishing log", "https://www.powerpyx.com/gta-6-all-fish-fishing/"),
    "o": ("Open Leonida fishing guide", "https://openleonida.com/guides/gta-vi-fishing-guide/"),
    "p": ("GTA 6 Player Tools: launch-week catches", "https://gta6playertools.com/collectibles/fish"),
    "c": ("PowerPyx: Catch A Bigger Fish walkthrough", "https://www.powerpyx.com/gta-6-catch-a-bigger-fish-walkthrough/"),
}
LURES = {"Small Freshwater Lure", "Medium Freshwater Lure", "Small Saltwater Lure", "Medium Saltwater Lure", "Large Saltwater Lure"}


def overlay(records, map_locations=None, review=None):
    if map_locations is None:
        map_locations = json.loads(MANIFEST.with_name("ogm_locations.json").read_text(encoding="utf-8"))
    if review is None:
        review = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if review["game"] != "gta-vi":
        raise ValueError("Unexpected game for the editorial review")
    mapped = {r["id"]: r for r in map_locations if r["kind"] == "fishing"}
    targets = set()

    def source(key, locus):
        name, url = SOURCES[key]
        return dict(name=name, url=url, locus=locus, status="reported", checked=review["checked"])

    for r in review["records"]:
        key = ("animals", r["slug"])
        pin = mapped.get(r["pin"])
        guide = r["notes_source"]
        if (key in targets or not pin or r["name"] != pin["name"].removeprefix("Hotspot - ")
                or r["lure"] not in LURES or guide not in {"o", "p", "c"}):
            raise ValueError(f"Unresolved fishing dossier: {key}")
        targets.add(key)
        if key in records:
            continue
        roster = source("roster", f"Fishing roster: {r['log_name']}")
        howto = source(guide, f"{r['log_name']}: reported lure or gameplay example")
        lede, _, detail = r["notes"].partition(". ")
        body = [
            {"title": "Fishing the species", "blocks": [{"t": "p", "text": f"{detail} Tackle to try: {r['lure']}.", "claim_source": howto}]},
            {"title": "Study or catch?", "blocks": [{
                "t": "p",
                "text": "Both studying underwater and landing a fish can fill its Fishing log slot. For catch-based progress, reel it in; a study is not a catch.",
                "claim_source": roster,
            }]},
        ]
        references = [roster, howto]
        # An independently named area need not match a historic map point.
        if r["area"]:
            place = source("c" if guide == "c" else ("p" if r["slug"] == "spanish-mackerel-fish" else "o"),
                           f"{r['log_name']}: reported search area")
            body.insert(1, {"title": "Where to start", "blocks": [{
                "t": "p", "text": f"Search lead: {r['area']}. This is not a guarantee of a catch or a verification of the retained map pin.",
                "claim_source": place,
            }]})
            if place["url"] not in {x["url"] for x in references}:
                references.append(place)
        records[key] = dict(
            key=key[0], slug=key[1], name=r["log_name"], kicker="Fishing", summary=lede.rstrip(".") + ".",
            status="community", checked=review["checked"], source=roster,
            metrics=[], sections=body, sources=references,
        )
    return targets


def restore_display_dossiers(records, base):
    """Fill existing Fish routes missing an independently sourced dossier."""
    review = json.loads(MANIFEST.with_name("fish_display_dossiers.json").read_text(encoding="utf-8"))
    fish = {("animals", row["slug"]): row["name"] for row in base
            if row["category"] == "animals" and row["facets"].get("type") == "Fish"}
    seen = set()
    for row in review["records"]:
        key = ("animals", row["slug"])
        if key in seen or fish.get(key) != row["name"]:
            raise ValueError(f"Unresolved display-only fish identity: {key}")
        seen.add(key)
        if key in records:
            continue
        roster = dict(zip(("name", "url"), SOURCES["roster"]),
                      locus=f"Fishing Progress entry: {row['name']}", status="reported", checked=review["checked"])
        references = {roster["url"]: roster}
        sections = []
        for heading, prose, source_id, locus in row["sections"]:
            if not all((heading, prose, locus)) or source_id not in {"o", "roster", "c"}:
                raise ValueError(f"Unverified display-only fish section: {key}, {heading}")
            name, url = SOURCES[source_id]
            evidence = dict(name=name, url=url, locus=locus, status="reported", checked=review["checked"])
            references.setdefault(url, evidence)
            sections.append({"title": heading, "blocks": [{"t": "p", "text": prose, "claim_source": evidence}]})
        records[key] = dict(key=key[0], slug=key[1], name=row["name"], kicker="Fishing",
                            summary=row["summary"], status="community", checked=review["checked"],
                            source=roster, metrics=[], sections=sections, sources=list(references.values()))
    return seen
