"""Source-linked coverage of GTA VI progress and equipment.

Totals are guide-reported launch catalogue counts, not ViceOS map pin counts.
Existing records, identities and authentic artwork are preserved. No external
image is copied or assigned to an unrelated entity.
"""
import json
from pathlib import Path
from collections import Counter

CHECKED = "2026-12-09"
PROGRESS = "https://www.powerpyx.com/gta-6-100-completion-checklist-guide/"
EQUIPMENT = "https://www.powerpyx.com/gta-6-all-equipment/"
WIKI = "https://www.powerpyx.com/gta-6-grand-theft-auto-vi-wiki-strategy-guide/"
DATA = Path(__file__).parent / "data"
CARDS = "https://www.powerpyx.com/gta-6-all-collectible-card-sets-locations/"
MEDIA = "https://www.rockstargames.com/VI/media"
# Factual game counters, independently presented as targets and available totals.
TARGETS = (
    ("story", "Story completion", "Complete the main campaign", None, "Story", "The credits mark completion of the main campaign; optional tasks have a separate counter."),
    ("optional-tasks", "Optional tasks", 100, None, "Story", "Track optional missions and activities separately from mandatory story missions."),
    ("gang-operations", "Gang operations", 39, 39, "Robberies", "Every operation must register as completed in the game progress menu."),
    ("bank-jobs", "Bank jobs", 22, 22, "Robberies", "Track completed bank jobs rather than visits to the corresponding map markers."),
    ("payday-loans", "Payday loan jobs", 7, 7, "Robberies", "This is a distinct robbery counter, separate from ordinary bank jobs."),
    ("smash-grabs", "Smash 'N' Grabs", 34, 35, "Robberies", "One of the reported locations can be omitted from the completion target."),
    ("stick-ups", "Stick Ups", 50, 91, "Robberies", "Repeated visits do not replace the requirement to complete distinct locations."),
    ("narcotics-fenced", "Narcotics fenced", "$100,000", None, "Robberies", "This progress entry measures the value recorded by the game, rather than a number of locations."),
    ("jewelry-fenced", "Jewelry fenced", "$100,000", None, "Robberies", "Use the dedicated jewelry value counter to distinguish it from other earnings."),
    ("marked-bills-fenced", "Marked bills fenced", "$250,000", None, "Robberies", "The monetary target is separate from the bank completion counter."),
    ("vaults", "Vaults hit", 8, 8, "Robberies", "Large-bank vault progress has its own checklist entry."),
    ("vehicles-fenced", "Vehicles fenced", "$200,000", None, "Robberies", "The game counts recorded vehicle sale proceeds, not the number of models scanned."),
    ("kenton-sets", "Kenton sets", 5, 7, "Exploration", "Kenton's quest sets and underwater discoveries are separate progress entries."),
    ("card-sets", "Collectible card sets", 15, 18, "Exploration", "The target is complete sets, not individual card pickups."),
    ("waink", "WAiNK locations", 100, 108, "Exploration", "Scan eligible landmarks and other discoverable objects using the in-game phone."),
    ("underwater", "Underwater discoveries", 33, 33, "Exploration", "Record all distinct underwater discoveries; treasure sets have a separate requirement."),
    ("reading", "Magazines, books and comics", 30, 34, "Exploration", "The reading collection includes book swaps; duplicate copies do not increase the unique count."),
    ("meditations", "Meditations", 15, 18, "Exploration", "The same location may count separately for Jason and Lucia."),
    ("flamingos", "Cocaine Flamingos", 100, 125, "Exploration", "The completion target is smaller than the full collectible collection."),
    ("playlists", "Unique playlists", 2, 2, "Exploration", "Discover music playlists through the game's poster scanning system."),
    ("styles", "Discovered styles", 70, 79, "Exploration", "Magazine designs and collectible watches contribute to this collection."),
    ("races", "Unique races", 30, 40, "Activities", "Win distinct races; repeated wins at one race do not fill other slots."),
    ("race-medals", "Race challenge gold medals", 10, 13, "Activities", "Gold medals are tracked separately from ordinary race victories."),
    ("range-medals", "Shooting range gold medals", 42, 42, "Activities", "Track the gold medal slots, not the combined count of all medal grades."),
    ("video-games", "Video games played", 4, 4, "Activities", "Starting each distinct playable game contributes to this requirement."),
    ("pool", "Pool opponents", 5, 7, "Activities", "Defeat distinct opponents rather than counting repeated matches."),
    ("mini-golf", "Mini golf locations", 2, 3, "Activities", "Regular golf courses do not count as mini-golf locations."),
    ("basketball", "Basketball hoops", 90, 100, "Activities", "A successful basket at a new hoop counts toward the location total."),
    ("drones", "Drone time trials", 42, 42, "Activities", "The trial count spans 14 Top Fun locations, each with three trials."),
    ("stunts", "Stunts", 300, 397, "Activities", "Progress combines stunt jumps, bridge flights, knife flights and base jumps."),
    ("challenges", "Challenges", 70, 80, "Activities", "Ten challenges can be skipped while still meeting the reported completion target."),
    ("bret", "Bret's target decks", 15, 15, "Activities", "This questline is associated with Jason and has its own progress entry."),
    ("vehicles", "Base model vehicles scanned", 200, 277, "Discovery", "Standout variants are separate from base models for this requirement."),
    ("weapons", "Standard issue weapons found", 50, 66, "Discovery", "The counter covers standard weapons rather than all cosmetic variants."),
    ("animals", "Animals studied", 100, 255, "Discovery", "Studying wildlife is sufficient; hunting every species is not required."),
)
GEAR = (
    ("Binoculars", "Chapter 1: Gone Fishing", "Observe and register wildlife."),
    ("Flashlight", "Chapter 1: Gone Fishing", "Illuminate dark areas."),
    ("Duffel Bag", "Chapter 1: Lab Fees", "Story equipment associated with carrying collected items."),
    ("Headphones", "Electronics stores", "Personal audio equipment."),
    ("Pry Bar", "Chapter 3: Meet the Heders", "Story-unlocked interaction tool."),
    ("Masks", "Story and shops", "Wearable equipment listed in the progress menu."),
    ("Metal Detector", "Chapter 1: Island Dreams", "Equipment associated with Kenton's treasure exploration."),
    ("Slim Jim", "Chapter 2: Moses", "Vehicle-related story equipment."),
    ("Snap Gun", "Chapter 3: Yasmani’s Jewelry Jobs", "Story equipment listed in the items catalogue."),
    ("Cut-Off Tool", "Chapter 3: Meet the Heders", "Story-unlocked interaction equipment."),
    ("Key Cloner", "Chapter 3: Clonin’ Keys, Makin’ GS", "Vehicle-related story equipment."),
    ("Dye Pack Jammer", "Chapter 3: Credit Check", "Equipment associated with marked-bill progress."),
)

def source(url, locus):
    return {"name": "PowerPyx", "url": url, "locus": locus,
            "status": "reported", "checked": CHECKED}

def add_guide(out, base_ids, slug, name, summary, group, facts, evidence):
    key = ("guides", slug)
    if key in out or key in base_ids:
        return False
    out[key] = {"key": key[0], "slug": slug, "name": name, "summary": summary,
                "status": "community", "source": evidence, "sources": [evidence],
                "metrics": [], "sections": [
                    {"title": "Overview", "blocks": [{"t": "p", "text": summary, "claim_source": evidence}]},
                    {"title": "Game progress reference", "blocks": [{"t": "facts", "items": facts, "claim_source": evidence}]}
                ], "entity": {"subtitle": group, "facets": {"type": group}}}
    return True

def overlay(out, base):
    base_ids = {(e["category"], e["slug"]) for e in base}
    counts = Counter()
    for slug, name, required, total, group, summary in TARGETS:
        facts = [["Required for 100%", str(required)]]
        if total is not None:
            facts.append(["Documented total", str(total)])
        facts.append(["Progress group", group])
        if add_guide(out, base_ids, "completion-reference-" + slug, name, summary,
                     "100% completion", facts, source(PROGRESS, name)):
            counts["completion_guides"] += 1
            if slug == "meditations":
                loc = source("https://www.powerpyx.com/gta-6-all-meditation-spot-locations/",
                             "Regular outdoor sites and final meditation")
                guide = out["guides", "completion-reference-meditations"]
                guide["sources"].append(loc)
                guide["sections"].append({"title": "Reach 15 without the summit", "blocks": [
                    {"t": "p", "text": "The eight regular outdoor sites offer one session per character. After Coffee Break, return as the other character instead of searching for more than eight regular locations. Check your total under Progress → Collections → Exploration → Meditations and stop at 15 if you only need 100%. The final summit is for finishing the full series.",
                     "claim_source": loc},
                    {"t": "list", "track": False, "items": [
                        {"title": "Meditation spots and the alternate tutorial", "ref": ["activities", "meditation"]}
                    ]}
                ]})
    for name, unlock, summary in GEAR:
        slug = name.lower().replace(" ", "-")
        if add_guide(out, base_ids, "equipment-reference-" + slug, name, summary,
                     "Equipment", [["Availability", unlock], ["Game menu", "Progress > Equipment"]],
                     source(EQUIPMENT, name)):
            counts["equipment_guides"] += 1
    counts["card_set_guides"] += card_set_guides(out, base_ids)
    counts["contextual_images_added"] += contextual_images(out)
    # Fill missing sheets using already-attributed local catalogue facts only.
    # No generic text is represented as independently researched biography.
    allowed = {"vehicles", "weapons", "animals", "locations", "landmarks",
               "shops", "properties", "businesses", "brands", "outfits",
               "collectibles", "activities", "robberies", "secrets"}
    for e in base:
        key = (e["category"], e["slug"])
        src = e.get("source")
        if key in out or key[0] not in allowed or not src or not src.get("url") or e.get("spoiler"):
            continue
        facts = [[k, str(v)] for k, v in e.get("fields", []) if v not in (None, "")]
        existing = {k.lower() for k, _ in facts}
        for k, v in e.get("facets", {}).items():
            if k.lower() not in existing and v not in (None, ""):
                facts.append([k.replace("_", " ").title(), str(v)])
        if e.get("count") is not None:
            facts.append(["ViceOS mapped/catalogued count", str(e["count"])])
        for k, v in e.get("stats", {}).items():
            if v is not None:
                facts.append([k.replace("_", " ").title() + " (source rating)", str(v)])
        if not facts and not e.get("summary"):
            continue
        blocks = []
        if e.get("summary"):
            blocks.append({"t": "p", "text": e["summary"]})
        if facts:
            blocks.append({"t": "facts", "items": facts})
        out[key] = {"key": key[0], "slug": key[1], "name": e["name"],
                    "summary": e.get("summary"), "status": e.get("status", "community"),
                    "source": src, "sources": [src], "metrics": [],
                    "sections": [{"title": "Catalogue reference", "blocks": blocks}]}
        counts["catalogue_reference_sheets"] += 1
    return {k: v for k, v in counts.items() if v}

def card_set_guides(out, base_ids):
    rows = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((DATA / "card-set-review").glob("*.json"))]
    if len(rows) != 18 or len({r["slug"] for r in rows}) != 18 or sum(r["count"] for r in rows) != 480:
        raise ValueError("Invalid card collection review")
    added = 0
    for r in rows:
        slug = "card-set-reference-" + r["slug"]
        source = r["source"]
        title = r["name"] + " Cards"
        summary = f"The {r['name']} collection has {r['count']} distinct card slots in the GTA VI progress log."
        if add_guide(out, base_ids, slug, title, summary, "Collectible card sets",
                     [["Unique cards", str(r["count"])], ["Collection menu", "Progress > Collections > Collectible Cards"],
                      ["Contribution", "One full set"], ["Individual locations", "See the linked set guide"]], source):
            rec = out["guides", slug]
            rec["sources"].append({"name": "PowerPyx · card collection overview", "url": CARDS})
            rec["sections"].append({"title": "Completion planning", "blocks": [{"t": "p",
                "text": "A complete collection advances the set counter by one. Colour variants count as separate slots, while duplicate copies do not. Selling a registered card does not erase its collection entry.",
                "claim_source": {"name": "PowerPyx", "url": CARDS}}]})
            added += 1
    return added


def contextual_images(out):
    # The publisher captions explicitly describe these objects or activities.
    # Images depict a gameplay context, not a separately verified catalogue product.
    links = {
        "equipment-reference-binoculars": ("Jason_Duval_03.", "binoculars"),
        "equipment-reference-duffel-bag": ("Cal_Hampton_04.", "duffel bag"),
        "equipment-reference-headphones": ("Real_Dimez_01.", "headphones"),
        "completion-reference-mini-golf": ("Cal_Hampton_01.", "mini golf"),
        "completion-reference-pool": ("Cal_Hampton_02.", "play pool"),
    }
    gallery = json.loads((DATA / "official.json").read_text(encoding="utf-8"))["gallery"]
    added = 0
    for slug, (prefix, token) in links.items():
        rec = out.get(("guides", slug))
        if not rec or rec.get("gallery") or rec.get("entity", {}).get("image"):
            continue
        candidates = [i for i in gallery if i.get("src", "").startswith("/VI/_next/static/media/" + prefix)
                      and token in i.get("alt", "").lower()]
        if len(candidates) != 1:
            continue
        shot = candidates[0]
        rec["gallery"] = [{"src": shot["src"], "alt": shot["alt"], "credit": "Rockstar Games · official contextual screenshot"}]
        rec["entity"]["image"] = shot["src"]
        rec["entity"]["image_caption"] = "Official Rockstar screenshot — gameplay context"
        if not any(s.get("url") == MEDIA for s in rec["sources"]):
            rec["sources"].append({"name": "Rockstar Games · official media", "url": MEDIA})
        added += 1
    return added
