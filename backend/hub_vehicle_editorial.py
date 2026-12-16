"""Original editorial for missing dossiers, with review evidence from Hub leads.

Only canonical catalogue IDs already in ViceOS are eligible. No snapshots,
third-party prose, stats, exact coordinates, or artwork are ported from the Hub.
"""
import json
from pathlib import Path
import re

MANIFEST = Path(__file__).parent / "data" / "hub_vehicle_reviews.json"
CATALOGUE = MANIFEST.with_name("gtatown_vehicles.json")
HUB = "https://pulsebreakpt.github.io/hub"
SCAN_HOWTO = "https://www.powerpyx.com/gta-6-how-to-study-animals-scan-vehicles/"
MEDIA = MANIFEST.with_name("hub_vehicle_media.json")
CC = "https://creativecommons.org/licenses/by/4.0/"
LICENSED_DATA = "https://leonidabay.com/datos/vehiculos.json"

# Class-level search suggestions, not reports about a particular spawn.
SEARCH = {
    "Aircraft": "Start with airfields for fixed-wing aircraft and marked helicopter pads for rotary aircraft. Read the game's model label before logging a registration.",
    "Watercraft": "Harbors are a useful way to scan several hulls without searching open water. Check the name shown by the scanner rather than judging by paint.",
    "Bikes": "The roster groups motorbikes and bicycles together. Read the exact scanner label rather than using the bike’s paint or handlebar silhouette to identify it.",
    "Sports Cars": "Ocean Beach is a sensible area to scan several sports cars. That is a class-level lead, not a confirmed spawn for this model.",
    "Supercars": "Look for supercars on roads in wealthier Vice City neighborhoods, including Ocean Beach. The class can appear there; this individual model is not guaranteed.",
    "Off-Road Vehicles": "Start with traffic on roads outside the city rather than assuming an urban spawn. Do not mark the entry until the name agrees with Progress.",
    "Trucks": "Construction and industrial routes are sensible places to check for trucks of this class. The exact model is not guaranteed at a particular depot.",
}

def section(title, text, source):
    return {"title": title, "blocks": [{"t": "p", "text": text, "claim_source": source}]}

def ref(name, url, locus, checked, **extra):
    return {"name": name, "url": url, "locus": locus, "checked": checked,
            "status": "reported", **extra}

def review_media(manifest, document):
    slugs = document["slugs"]
    candidates = {row["slug"] for row in manifest["vehicles"]}
    if (document["provider"] != "gtatown" or document["embed_terms"] != "https://gtatown.com/embed"
            or len(slugs) != len(set(slugs)) or not set(slugs) <= candidates
            or not all(re.fullmatch(r"[a-z0-9-]+", slug) for slug in slugs)):
        raise ValueError("Invalid vehicle embed review")
    return set(slugs)


def overlay(out, manifest=None, raw=None, media=None):
    if manifest is None:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if raw is None:
        raw = json.loads(CATALOGUE.read_text(encoding="utf-8"))["entries"]
    if (manifest["schema_version"], manifest["game"], manifest["licence"], manifest["licensed_source"]) != (1, "gta-vi", CC, LICENSED_DATA):
        raise ValueError("Unexpected Hub review manifest or licence")
    if media is None:
        media = json.loads(MEDIA.read_text(encoding="utf-8"))
    photos = review_media(manifest, media)
    by_slug = {v["slug"]: v for v in raw}
    seen = set()
    for item in manifest["vehicles"]:
        slug, name, group = (item[key] for key in ("slug", "name", "group"))
        if slug in seen:
            raise ValueError(f"Duplicate vehicle review target: {slug}")
        seen.add(slug)
        v = by_slug.get(slug)
        if not v or v["name"] != name or v["class"] != group or v["spoiler"] or group.startswith("Standout: "):
            raise ValueError(f"Unresolved vehicle review target: {slug}")
        if ("vehicles", slug) in out:
            continue
        roster, licensed = item.get("roster"), item.get("licensed")
        if roster and not re.fullmatch(r"https://www\.powerpyx\.com/gta-6-all-[a-z0-9-]+/", roster):
            raise ValueError(f"Unapproved roster URL: {slug}")
        if not re.fullmatch(r"/vehicles/[a-z0-9-]+", item["hub_path"]):
            raise ValueError(f"Invalid Hub reference path: {slug}")
        if licensed and not re.fullmatch(r"https://leonidabay\.com/en/vehicles/[a-z0-9-]+", licensed["url"]):
            raise ValueError(f"Unapproved licensed source URL: {slug}")
        checked = manifest["checked"]
        sources = []
        sections = []
        if roster:
            src = ref("PowerPyx vehicle roster", roster, f"{group} / {name}", checked)
            summary = f"{name} has its own entry in the game's {group} progress roster."
            if licensed and licensed.get("inspiration"):
                summary += f" Leonida Bay compares its design with {licensed['inspiration']}."
            sections.append(section("Progress entry", f"Look under {group} for {name}. Register the exact model shown there; a themed Standout or a second color does not fill another base-model slot.", src))
            sources.extend((src, {"name":"PowerPyx: scanning vehicles", "url":SCAN_HOWTO}))
        elif licensed:
            summary = f"Leonida Bay documents {name} in the released game's {group} group."
        else:
            raise ValueError(f"No corroborating evidence: {slug}")
        if licensed:
            def cite(locus):
                return ref("Leonida Bay (CC BY 4.0)", licensed["url"], locus,
                           manifest["licensed_snapshot"], licence=CC, dataset=LICENSED_DATA,
                           scope="Adapted community reference; not observed directly by ViceOS.")
            sources.extend((cite("Per-vehicle reference"), {"name":"CC BY 4.0", "url":CC}))
            if licensed.get("location"):
                sections.append(section("Where to look", f"Search around {licensed['location']}. Leonida Bay reports this area for {name}, not a guaranteed spawn or a map pin.", cite("Reported appearance area")))
            if slug == "nagasaki-sfb-1000":
                vgc = ref("VGC · SFB 1000 field guide",
                          "https://www.videogameschronicle.com/guide/gta-6-fastest-bike-nagasaki-sfb-1000-motorcycle-location/",
                          "Motorcycle parking north of Ocean Beach Liquor", "2026-12-16")
                town = ref("GTA Town · Ocean Beach parking",
                           "https://gtatown.com/locations/sfb-1000-bike-spawn-ocean-beach",
                           "Three motorcycle bays and a possible SFB 1000", "2026-12-16")
                sections.append(section("Another place to look: Ocean Beach",
                                        "Check the street motorcycle parking north of Ocean Beach Liquor. Other bikes can appear there, so confirm that the scanner shows Nagasaki SFB 1000 before registering it.",
                                        vgc))
                sources.extend((vgc, town))
            if licensed.get("inspiration"):
                sections.append(section("Design reference", f"The reported visual comparison is {licensed['inspiration']}. It is not a specification for the fictional vehicle.", cite("Reported real-world design reference")))
            if licensed.get("fee"):
                fee = licensed["fee"]
                if not isinstance(fee, int) or isinstance(fee, bool) or fee <= 0:
                    raise ValueError(f"Invalid registration fee: {slug}")
                sections.append(section("Registration charge", f"The listed registration charge for {name} is ${fee:,} in-game. Check the amount before paying; this is not a purchase or resale price.", cite("Registration price in game dollars")))
        if roster and group in SEARCH and not (licensed and licensed.get("location")):
            sections.append(section("Start the search", SEARCH[group],
                                    ref("PowerPyx vehicle guide", "https://www.powerpyx.com/gta-6-all-vehicles-cars/",
                                        f"General search advice for {group}; no fixed spawn claimed", checked)))
        if not sections:
            raise ValueError(f"Missing substantive details: {slug}")
        sources.append({"name": "Leonida Companion (research lead)", "url": HUB + item["hub_path"]})
        if slug in photos:
            sources.append({"name": "Vehicle photo on GTA Town", "url": "https://gtatown.com/embed/w/vehicle/" + slug})
        out["vehicles", slug] = {"key": "vehicles", "slug": slug, "name": name,
            "status": "community", "checked": checked, "summary": summary, "source": sources[0],
            "sections": sections, "sources": sources, "metrics": [],
            "verification_note": "Original ViceOS editorial based on individually checked community references. No new performance measurements were established."}
    return out
