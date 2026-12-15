"""Turns the raw source snapshots into the companion's entity + pin documents."""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import records

DATA = Path(__file__).parent / "data"
SRC_RS = {"name": "Rockstar Games", "url": "https://www.rockstargames.com/VI", "licence": "Official"}
# Persisted map dossiers compare this record exactly. Extended attribution lives in docs/open-map-sync.md.
SRC_OGM = {"name": "Open GTA 6 Map", "url": "https://github.com/fbritoferreira/gta6", "licence": "CC BY 4.0"}
OGM_ATTRIBUTION = {"licence_url": "https://creativecommons.org/licenses/by/4.0/", "adaptation": "Map data adapted by ViceOS; community identities and legacy layers retained."}
GT_FILES = ["vehicles", "weapons", "cheats", "trophies", "missions", "challenges"]
OGM_FILES = ["locations", "places", "categories"]
OTHER_GROUPS = {"Yellow Loot Box": "Collectibles", "Scoop Container": "Collectibles", "Easter Egg": "Secrets", "Doubloon": "Collectibles",
                "Helipad": "Places", "Clothing Pickups": "Collectibles", "Luxury Watch": "Collectibles", "Parking Garage": "Places",
                "Kitty Litter Lab": "Crime", "Wyman Car": "Collectibles", "Vice City Portal": "Secrets", "Shipwreck": "Collectibles",
                "Car Meet": "Activities", "Side Mission": "Activities", "Car Dealership": "Places", "Waink Noflusher": "Collectibles"}
OTHER_COLOURS = ["#ffd166", "#90e0ef", "#ffb2c6", "#e6ffa3", "#adb5ff", "#f4a261", "#cebff8", "#80ed99", "#ff9f1c", "#b8e8ff"]
SET_CATEGORY = {"Collectibles": "collectibles", "Activities": "activities", "Crime": "robberies", "Secrets": "secrets"}


def load(name):
    return json.loads((DATA / name).read_text())


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")


def src_gt(url):
    return {"name": "GTA Town", "url": url, "licence": "Data: GTA Town"}


def fields(*pairs):
    return [[k, str(v)] for k, v in pairs if v not in (None, "", [])]


def money(v):
    return f"${v:,.0f}" if isinstance(v, (int, float)) else None


def edition(v):
    v = v or "standard"
    return "GTA+" if "gta-plus" in v else "Ultimate Edition" if "ultimate" in v else "Pre-order bonus" if "preorder" in v else "Standard"


def E(category, slug, name, **kw):
    e = {"category": category, "slug": slug, "name": name, "subtitle": None, "summary": None, "status": "community", "spoiler": False,
         "image": None, "tags": [], "facets": {}, "stats": {}, "fields": [], "source": None, "order": 0, **kw}
    e["facets"] = {k: v for k, v in e["facets"].items() if v not in (None, "")}
    e["search"] = " ".join(str(x) for x in [name, e["subtitle"], *e["tags"], *e["facets"].values()] if x).lower()
    return e


VEHICLE_KIND_OVERRIDES = {
    # https://gtatown.com/garage/vehicles/inflatable-flamingo
    "inflatable-flamingo": "Special item",
    # https://www.powerpyx.com/gta-6-all-supercars/ lists the base Tempesta separately.
    "pegassi-tempesti": "Mission appearance",
}


def gt_entities(raw):
    out = []
    for v in raw["vehicles"]:
        cls = v["class"] or "Other"
        # Catalogued extras absent from the launch Progress lists. Keep their game
        # classes and original spoiler flags, but do not label them as base models.
        kind = VEHICLE_KIND_OVERRIDES.get(v["slug"]) or (
            "Standout" if cls.startswith("Standout: ") else "Base model" if v["class"] else "Unclassified"
        )
        out.append(E("vehicles", v["slug"], v["name"], subtitle=v["manufacturer"], summary=v["summary"], spoiler=v["spoiler"],
                     facets={"type": v["type"].title(), "class": cls.replace("Standout: ", ""), "kind": kind,
                             "manufacturer": v["manufacturer"], "drivetrain": v["drivetrain"], "edition": edition(v["edition"])},
                     stats={k: v[k] for k in ("speed", "acceleration", "handling", "offroad", "strength") if v.get(k) is not None},
                     fields=fields(("Seats", v["seats"]), ("Drivetrain", v["drivetrain"]), ("Top speed", v["top_speed_mph"] and f"{v['top_speed_mph']} mph"),
                                   ("Price", money(v["price"])), ("Real-life counterpart", v["real_life"]), ("Edition", edition(v["edition"]))),
                     price=v["price"], extra={"real_life": v["real_life"]}, source=src_gt(v["url"])))
    for w in raw["weapons"]:
        out.append(E("weapons", w["slug"], w["name"], subtitle=w["manufacturer"], summary=w["summary"], spoiler=w["spoiler"],
                     masked_name=f"Hidden {w['class']}", facets={"class": w["class"], "manufacturer": w["manufacturer"], "edition": edition(w["edition"])},
                     stats={k: w[k] for k in ("damage", "fire_rate", "accuracy", "range") if w.get(k) is not None},
                     fields=fields(("Clip size", w["clip_size"]), ("Price", money(w["price"])), ("How to unlock", w["unlock"]),
                                   ("Attachments", (w["attachments"] or "").replace(";", " ·")), ("Real-life counterpart", w["real_life"])),
                     price=w["price"], extra={"real_life": w["real_life"]}, source=src_gt(w["url"])))
    for m in raw["missions"]:
        ch = m["chapter"] or "Any chapter"
        kind = "Side mission" if ch.startswith("Side") else "Story task" if "(story task)" in ch else "Story mission"
        giver = ch.split(" - ")[1] if " - " in ch else None
        chapter = re.sub(r"^Side: | \(story task\)| - .*$", "", ch)
        chapter = "Any chapter" if chapter.startswith("any") else chapter
        out.append(E("missions", m["slug"], m["name"], subtitle=chapter, summary=m["summary"], spoiler=m["spoiler"], order=m["order"] or 999,
                     masked_name=f"{kind} #{m['order']}" if m["order"] else f"Hidden {kind.lower()}", facets={"type": kind, "chapter": chapter, "protagonist": (m["protagonist"] or "unknown").title()},
                     fields=fields(("Order", m["order"]), ("Chapter", chapter), ("Given by", giver), ("Played as", (m["protagonist"] or "Unknown").title())),
                     source=src_gt(m["url"])))
    grades = {"platinum": 0, "gold": 1, "silver": 2, "bronze": 3}
    for t in raw["trophies"]:
        out.append(E("trophies", t["slug"], t["name"], subtitle=t["grade"].title(), summary=t["description"], spoiler=t["spoiler"], order=grades.get(t["grade"], 9),
                     masked_name="Hidden trophy", facets={"grade": t["grade"].title(), "missable": "Missable" if t["missable"] else "Not missable"},
                     fields=fields(("Grade", t["grade"].title()), ("Gamerscore", t["gamerscore"] or None), ("Missable", "Yes" if t["missable"] else "No"),
                                   ("Hidden in-game", "Yes" if t["hidden"] else "No")), source=src_gt(t["url"])))
    for c in raw["cheats"]:
        inputs = [x.strip() for x in (c["inputs"] or "").split(";") if x.strip()]
        out.append(E("cheats", c["slug"], c["name"], subtitle=c["category"].title(), summary=c["effect"], facets={"category": c["category"].title(),
                     "code": "Code published" if inputs or c["phone_number"] else "Code unknown"},
                     fields=fields(("Phone number", c["phone_number"]), ("Disables trophies", "Yes" if c["disables_trophies"] else "No"),
                                   ("Disables saving", "Yes" if c["disables_saving"] else "No")),
                     extra={"inputs": inputs, "hold": [x.strip() for x in (c["hold"] or "").split(";") if x.strip()], "phone": c["phone_number"]},
                     source=src_gt(c["url"])))
    for c in raw["challenges"]:
        out.append(E("challenges", c["slug"], c["name"], subtitle=c["category"].title(), summary=c["requirement"], spoiler=c["spoiler"], masked_name="Hidden challenge",
                     facets={"category": c["category"].title(), "difficulty": "Quick win" if c["quick_win"] else "Standard"},
                     fields=fields(("Target", c["target"]), ("Missable", "Yes" if c["missable"] else "No")), source=src_gt(c["url"])))
    for typ, rows in (("Vehicles", raw["vehicles"]), ("Weapons", raw["weapons"])):
        by = defaultdict(list)
        for r in rows:
            if r["manufacturer"]:
                by[r["manufacturer"]].append(r)
        for name, items in by.items():
            cat = typ.lower()
            out.append(E("brands", f"{slugify(name)}-{cat}", name, subtitle=f"{typ[:-1]} manufacturer", summary=f"{len(items)} {cat} in the database.", count=len(items),
                         facets={"type": typ}, extra={"models": [{"category": cat, "slug": i["slug"], "name": i["name"]} for i in items if not i["spoiler"]][:40]},
                         source=src_gt(f"https://gtatown.com/garage{'/weapons' if cat == 'weapons' else ''}")))
    return out


def official_entities(off):
    out = []
    names = {r["slug"]: r["name"] for r in off["regions"]}
    for i, c in enumerate(off["characters"]):
        out.append(E("characters", c["slug"], c["name"], subtitle=c["tagline"], summary=c["intro"], status="official", order=i, image=c["images"][0]["src"],
                     facets={"region": names.get(c["region"])}, extra=c, source={**SRC_RS, "url": c["source"]}))
    for i, r in enumerate(off["regions"]):
        out.append(E("locations", r["slug"], r["name"], subtitle=r["eyebrow"], summary=r["tagline"], status="official", order=i, image=r["images"][0]["src"],
                     facets={"type": "Region"}, extra=r, source={**SRC_RS, "url": r["source"]}))
    for i, s in enumerate(off["radio"]):
        out.append(E("radio", s["slug"], s["name"], subtitle=s["genre"], summary=s["description"], status="official", order=i, image=s["art"],
                     facets={"genre": s["genre"]}, fields=fields(("Hosts", s["hosts"]), ("Genre", s["genre"])), extra=s, source={**SRC_RS, "url": s["source"]}))
    for i, n in enumerate(off["news"]):
        out.append(E("news", n["slug"], n["title"], subtitle=n["date"], summary=n.get("summary"), status="official", order=i, image=n["image"], facets={"source": n["source"]}, extra=n,
                     source={"name": "Rockstar Newswire", "url": n["href"], "licence": "Official"}))
    for key in ("ultimate", "vintage"):
        ed = off["editions"][key]
        for it in ed["items"]:
            if any(k in it["kind"] for k in ("Looks", "Outfits", "Apparel")):
                out.append(E("outfits", slugify(it["name"]), it["name"], subtitle=f"{ed['name']} · {it['kind']}", summary=it["text"], status="official",
                             image=it["images"][0] if it["images"] else None, facets={"source": ed["name"]}, extra={"images": it["images"]},
                             source={**SRC_RS, "url": off["editions"]["source"]}))
    return out


def map_entities(raw):
    """Returns (entities, pins, kinds) from the Open GTA 6 Map snapshot."""
    from open_map_sync import real_world
    from garage_price_context import PRICE_SOURCE, reviewed_price
    cats = raw["categories"]
    kinds = {k["key"]: {**k, "count": 0} for k in cats["kinds"]}
    if "basejump" in kinds:
        kinds["basejump"]["name"] = "BASE jumps"
        kinds["parachute"] = {**kinds["basejump"], "key": "parachute", "name": "Parachute pickups", "colour": "#91dce3"}
    ents, pins = [], []
    pickup_pins = []
    pickup_aliases = {f"clothing-{n:03}": f"clothing-pickups-{9000+n}" for n in range(71, 85)}
    fish, gangs = defaultdict(list), defaultdict(list)
    for loc in raw["locations"]:
        kind, typ, name, desc = loc["kind"], (loc.get("type") or "").strip(), loc["name"], loc.get("description") or ""
        if kind == "basejump" and typ == "Parachuting" and loc["id"].startswith("parachuting-"):
            kind, typ = "parachute", "Parachute pickup"
        if kind == "other":
            typ = typ[:1].upper() + typ[1:] if typ else "Other"
            kind = f"x-{slugify(typ)}"
            if kind not in kinds:
                kinds[kind] = {"key": kind, "name": typ, "colour": OTHER_COLOURS[len(kinds) % len(OTHER_COLOURS)], "group": OTHER_GROUPS.get(typ, "Other"), "count": 0}
        listing_price = reviewed_price(loc["id"], loc["kind"], name, desc)
        if listing_price is not None:
            desc = listing_price
        kinds[kind]["count"] += 1
        pin = {"id": loc["id"], "kind": kind, "type": typ, "name": name, "x": loc["x"], "y": loc["y"], "description": desc,
               "area": loc.get("area"), "source": SRC_OGM, "attribution": OGM_ATTRIBUTION}
        if listing_price is not None:
            pin["reference_source"] = dict(PRICE_SOURCE)
        match = real_world(loc)
        if match:
            pin["real_world"] = match
        if loc.get("edition"):
            pin["edition"] = loc["edition"]
        pins.append(pin)
        # The pinned Open Map reconciliation identifies these exact retired shop IDs as pickups.
        # Reclassify the marker only; the stable clothing catalogue entry still uses this ID.
        upstream_id = pickup_aliases.get(loc["id"])
        if upstream_id and kind == "shop" and typ == "Clothes shop" and upstream_id in loc.get("upstream_ids", ()):
            pickup_pins.append(pin)
        common = dict(map={"x": loc["x"], "y": loc["y"], "pin": loc["id"], "attribution": OGM_ATTRIBUTION, **({"real_world": match} if match else {})}, source=SRC_OGM)
        slug = f"{slugify(name)[:60]}-{slugify(loc['id'])}"
        area = loc.get("area")
        if loc["kind"] == "shop" and typ not in ("ATM", "EV charger"):
            cat = "clothing" if typ in ("Clothes shop", "Shoe shop") else "shops"
            # Retain catalogue identity and map coordinates for existing world pickups.
            if cat == "clothing" and loc["id"] in {"clothing-077", "clothing-079"}:
                typ = "Outfit pickup"
                area = area or ("Key Lento" if loc["id"] == "clothing-077" else "Watson Bay")
            ents.append(E(cat, slug, name, subtitle=typ, summary=desc or None, facets={"type": typ, "area": area}, fields=fields(("Type", typ), ("Area", area)), **common))
        elif loc["kind"] == "food":
            typ2 = "Café and takeout" if typ.lower().startswith("caf") else typ
            ents.append(E("businesses", slug, name, subtitle=typ2, summary=desc or None, facets={"type": typ2, "area": area}, fields=fields(("Type", typ2), ("Area", area)), **common))
        elif loc["kind"] == "safehouse":
            t = "Garage" if listing_price is not None or "garage" in name.lower() else "Safehouse"
            ents.append(E("properties", slug, name, subtitle=t, summary=desc or None, facets={"type": t, "area": area}, fields=fields(("Type", t), ("Area", area)), **common))
        elif kind == "x-easter-egg":
            ents.append(E("secrets", slug, name, subtitle="Easter egg", summary=desc or None, facets={"type": "Easter egg", "area": area}, **common))
        elif kind.startswith("x-clothing"):
            ents.append(E("outfits", slug, name, subtitle=typ, summary=desc or None, facets={"source": "Found in the world"}, **common))
        elif loc["kind"] == "hunting":
            ents.append(E("animals", slug, name, subtitle="Hunting ground", summary=desc or None, facets={"type": "Hunting ground"}, **common))
        elif loc["kind"] == "fishing":
            fish[re.sub(r"^Hotspot\s*-\s*", "", name)].append(loc)
        elif loc["kind"] == "gang":
            parts = dict(p.split(": ", 1) for p in desc.split("; ") if ": " in p)
            if parts.get("Gang") and parts["Gang"] != "Independent":
                gangs[parts["Gang"]].append({"name": name, "pin": loc["id"], "security": parts.get("Security"), "take": parts.get("Take value"), "text": desc.split(";")[0]})
    if pickup_pins:
        pickup_layer = kinds["x-clothing-pickups"]
        for pin in pickup_pins:
            kinds["shop"]["count"] -= 1
            pickup_layer["count"] += 1
            pin.update(kind=pickup_layer["key"], type=pickup_layer["name"])
    for species, spots in fish.items():
        ents.append(E("animals", f"{slugify(species)}-fish", species, subtitle="Fish", summary=f"Caught at {len(spots)} mapped fishing hotspot{'s' if len(spots) > 1 else ''}.",
                      facets={"type": "Fish"}, map={"x": spots[0]["x"], "y": spots[0]["y"], "pin": spots[0]["id"]}, source=SRC_OGM))
    for gang, ops in gangs.items():
        ents.append(E("gangs", slugify(gang), gang, subtitle="Criminal organization", summary=ops[0]["text"], count=len(ops), facets={"type": "Gang"},
                      fields=fields(("Known operations", len(ops))), extra={"operations": ops}, source=SRC_OGM))
    for p in raw["places"]:
        kinds[p["kind"]]["count"] += 1
        kname = kinds[p["kind"]]["name"]
        pid = f"place-{p['id']}"
        pins.append({"id": pid, "kind": p["kind"], "type": kname, "name": p["name"], "x": p["x"], "y": p["y"], "area": p.get("area"),
                     "description": f"Real-life counterpart: {p['real_life']}" if p.get("real_life") else "", "source": SRC_OGM, "attribution": OGM_ATTRIBUTION})
        match = real_world(p)
        if match:
            pins[-1]["real_world"] = match
        common = dict(map={"x": p["x"], "y": p["y"], "pin": pid, "attribution": OGM_ATTRIBUTION, **({"real_world": match} if match else {})}, source=SRC_OGM)
        slug = f"{slugify(p['name'])[:60]}-{slugify(p['id'])}"
        disputed_prototype = p["id"] == "L304" and p["name"] == "Starlet Motel"
        prototype = p.get("real_life")
        summary = ("Community sources disagree on the Florida model for this motel."
                   if disputed_prototype else (f"Inspired by {prototype}." if prototype else None))
        if disputed_prototype:
            pins[-1]["description"] = "Community sources disagree on the Florida model; the in-game pin is unchanged."
        fl = fields(("Area", p.get("area")),
                    ("Community proposal (Open GTA 6 Map)" if disputed_prototype else "Real-life counterpart", prototype),
                    ("Service", p.get("service")))
        if p["kind"] == "hotel":
            ents.append(E("businesses", slug, p["name"], subtitle="Hotel", summary=summary, facets={"type": "Hotel", "area": p.get("area")}, fields=fl, **common))
        ents.append(E("landmarks", slug, p["name"], subtitle=p.get("area") or kname, summary=summary,
                      facets={"type": kname, "inspiration": ("Disputed community match" if disputed_prototype else "Real-life match") if prototype else None}, fields=fl, **common))
    # Small, reviewed additions from the original CC BY 4.0 source, never the compiled export.
    # Place and WAiNK identities stay on the original pin IDs, including saved progress.
    review = load("gtadb_landmark_review.json")
    gta_credit = {
        "name": "GTADB.ORG and contributors · CC BY 4.0",
        "url": "https://map.gtadb.org",
        "licence": "CC BY 4.0",
        "licence_url": "https://creativecommons.org/licenses/by/4.0/",
        "adaptation": "Names and descriptions adapted; new game coordinates converted to ViceOS map units.",
    }
    by_id = {pin["id"]: pin for pin in pins}
    for ref in review["existing"]:
        pin = by_id[ref["id"]]
        pin["description"] = " ".join(filter(None, (pin["description"], ref["description"])))
        pin["reference_source"] = gta_credit
    for ref in review["additions"]:
        pid = f"place-{ref['source_id']}"
        if pid in by_id:
            raise ValueError(f"Map landmark already present: {pid}")
        # Open GTA 6 Map's documented conversion, not the attachment's pixel coordinates.
        x, y = round((ref["game_x"] + 16384) / 32, 1), round((16384 - ref["game_y"]) / 32, 1)
        name, area = ref["name"], ref["area"]
        waterfront = ref.get("waterfront_type")
        if waterfront is not None and waterfront not in {"Pier", "Marina"}:
            raise ValueError(f"Unknown reviewed waterfront type: {waterfront}")
        kind, typ = ("transport", waterfront) if waterfront else ("building", "Landmark")
        pin = {"id": pid, "kind": kind, "type": typ, "name": name, "x": x, "y": y,
               "area": area, "description": ref["description"], "source": gta_credit}
        pins.append(pin)
        by_id[pid] = pin
        kinds[kind]["count"] += 1
        ents.append(E("landmarks", f"{slugify(name)}-{slugify(ref['source_id'])}", name,
                      subtitle=area, summary=ref["description"], facets={"type": typ},
                      map={"x": x, "y": y, "pin": pid}, source=gta_credit))
    for k in kinds.values():
        cat = SET_CATEGORY.get(k["group"])
        if cat and k["count"] and k["key"] != "x-easter-egg":
            ents.append(E(cat, k["key"], k["name"], subtitle=k["group"], summary=f"{k['count']} mapped locations across Leonida.", count=k["count"], colour=k["colour"],
                          facets={"group": k["group"]}, extra={"kind": k["key"]}, source=SRC_OGM))
    return ents, pins, list(kinds.values())


def guide_entities(raw, counts):
    ch = raw["cheats"]
    published = sum(1 for c in ch if c["inputs"] or c["phone_number"])
    tr = Counter(t["grade"] for t in raw["trophies"])
    missable = [t["name"] for t in raw["trophies"] if t["missable"] and not t["spoiler"]]
    chapters = Counter()
    for m in raw["missions"]:
        c = m["chapter"] or ""
        if c.startswith("Chapter") and "(story task)" not in c:
            chapters[c] += 1
    guides = [
        ("how-cheats-work", "How Cheats Work", "plum", "Everything the database knows about entering cheat codes, and what they switch off.", [
            ("The basics", [f"The companion tracks {len(ch)} cheats. {published} have a published button sequence or phone number; the rest are listed as “Code unknown” until a reliable source confirms them.",
                            "Button cheats are entered on the in-game phone: hold the two shoulder buttons shown on each code, then tap the D-pad sequence."]),
            ("What cheats disable", [f"{sum(1 for c in ch if c['disables_trophies'])} of {len(ch)} cheats disable trophies and achievements for the session, and {sum(1 for c in ch if c['disables_saving'])} disable saving.",
                                     "Because saving is off while cheating, anything a cheat gives you is lost when you reload. Keep a clean save before experimenting."]),
            ("Categories", [", ".join(f"{k.title()} ({v})" for k, v in Counter(c["category"] for c in ch).most_common()) + "."])], [("Browse all cheats", "/cheats")]),
        ("trophy-roadmap", "Trophy & Achievement Roadmap", "wine", "The full list at a glance, and the ones you can miss.", [
            ("The list", [f"Grand Theft Auto VI has {len(raw['trophies'])} trophies: {tr['platinum']} Platinum, {tr['gold']} Gold, {tr['silver']} Silver and {tr['bronze']} Bronze.",
                          "Many trophy names and descriptions reveal story beats. They stay masked in this companion until you switch Spoilers on from the menu."]),
            ("Missable trophies", ["Spoiler-safe missable trophies: " + (", ".join(missable) if missable else "none listed") + ".", "Trophies flagged as missable are tied to choices or one-time opportunities, so check them before you move on in the story."]),
            ("Cheats and trophies", ["Using most cheats disables trophies for the session. Load a clean save before going for the Platinum."])], [("Browse trophies", "/track/trophies"), ("Track your progress", "/track")]),
        ("story-structure", "Story Structure", "indigo", "Five chapters, two protagonists. A spoiler-safe overview.", [
            ("Chapters", [f"{name.split(': ', 1)[1]} — {n} story missions." for name, n in sorted(chapters.items())]),
            ("Who you play", ["Missions are played as Jason, as Lucia, as both together, or as either — the database lists the protagonist for every mission.",
                              f"Beyond the main path, the database tracks {sum(1 for m in raw['missions'] if (m['chapter'] or '').startswith('Side'))} side missions handed out by characters across Leonida."]),
            ("Spoilers", ["Mission names and summaries are hidden by default. Switch Spoilers on from the menu to reveal them."])], [("Browse missions", "/track/missions"), ("Open the walkthrough", "/walkthrough")]),
        ("editions-compared", "Editions Compared", "teal", "What the Ultimate Edition and the Vintage Vice City Pack add, in Rockstar's own words.", [
            ("Standard Edition", ["The full Grand Theft Auto VI story for PlayStation 5 and Xbox Series X|S."]),
            ("Ultimate Edition", ["An exclusive collection of premium vehicles, weapons, apparel, and action around every corner, with bonuses threaded across all aspects of Jason and Lucia’s story and new items uncovered behind each chapter.",
                                  "It adds exclusive businesses — Rideout Customs, One-Eyed Willie’s, Sara’s Unisex Salon, Electric Fang Tattoo and Stock 305 — that are only open for business with the Ultimate Edition."]),
            ("Vintage Vice City Pack", ["A digital add-on featuring a ’55 Vapid Stanier sedan and garage alongside Ocean Beach, outfits and hairstyles for both Jason and Lucia, and a weapon pattern inspired by Tommy Vercetti."])], [("See every edition item", "/editions")]),
        ("using-the-map", "Using the Interactive Map", "blue", "Layers, pins and search on the Leonida map.", [
            ("Layers", [f"The map holds {counts['pins']:,} pins in {counts['kinds']} layers, grouped into Collectibles, Activities, Crime, Places and Secrets. Open Layers to switch each one on or off.",
                        "Drag to pan, scroll or pinch to zoom, and tap a pin for its details."]),
            ("Where the data comes from", ["Coastlines, roads and pins come from Open GTA 6 Map, a community project published under CC BY 4.0. Pin positions are community-sourced and may be refined over time."])], [("Open the map", "/map")]),
        ("gta-plus-benefits", "GTA+ Benefits in GTA VI", "green", "The optional member benefits Rockstar lists for Jason and Lucia.", [
            ("Benefits", ["A ‘90 Annis Venturas BLVD Elegy widebody sports car and a garage in the Crosstown District, available to claim from Chapter 3.",
                          "A 10% increase on owned vehicle sales.", "Transit service bonuses: Scooter Bros Premium vehicle care, premium RydeMe membership, free scooter and bike rentals, and Leonida metro benefits.",
                          "A 10% discount at select businesses across Leonida, including weapons and clothes shops, hairdressers, tattooists and vehicle mod shops."])], [("Editions and add-ons", "/editions")]),
    ]
    return [E("guides", s, n, summary=summ, status="official" if s in ("editions-compared", "gta-plus-benefits") else "community", order=i,
              extra={"theme": th, "sections": [{"h": h, "p": p} for h, p in secs], "links": [{"label": lb, "to": to} for lb, to in links]},
              source=SRC_RS if s in ("editions-compared", "gta-plus-benefits") else src_gt("https://gtatown.com/creators/data"))
            for i, (s, n, th, summ, secs, links) in enumerate(guides)]


def base_entities(*, include_legacy=True):
    raw = {n: (load(f"gtatown_{n}.json")["entries"] if include_legacy else []) for n in GT_FILES}
    from open_map_sync import apply as apply_open_map
    raw.update(apply_open_map({n: load(f"ogm_{n}.json") for n in OGM_FILES}, load("open_map_sync.json")))
    off = load("official.json")
    ents = gt_entities(raw) + official_entities(off)
    m_ents, pins, kinds = map_entities(raw)
    from stunt_pin_editorial import add_notes
    add_notes(pins)
    from flight_pin_editorial import add_flight_notes
    add_flight_notes(pins)
    from bridge_pin_editorial import add_bridge_notes
    add_bridge_notes(pins)
    from hoop_pin_editorial import add_hoop_notes
    add_hoop_notes(pins)
    from card_pin_editorial import add_card_notes, add_flamingo_notes, add_meteorite_notes, add_waink_notes
    add_card_notes(pins)
    add_meteorite_notes(pins)
    add_waink_notes(pins)
    add_flamingo_notes(pins)
    from leisure_pin_editorial import add_leisure_pin_notes
    add_leisure_pin_notes(pins)
    from vehicle_observations import add_vehicle_observations
    add_vehicle_observations(pins)
    from business_observations import add_business_map_notes
    add_business_map_notes(pins)
    from shop_observations import add_shop_map_notes
    add_shop_map_notes(pins)
    from field_observations import add_field_map_notes
    add_field_map_notes(pins)
    ents += m_ents
    area_counts = Counter(p.get("area") for p in pins)
    official_names = {e["name"] for e in ents if e["category"] == "locations"}
    for d in load("map_geometry.json")["districts"]:
        hit = next((e for e in ents if e["category"] == "locations" and e.get("extra", {}).get("district") == d["name"]), None)
        if hit:
            hit["map"] = {"x": d["x"], "y": d["y"]}
        if d["name"] not in official_names:
            ents.append(E("locations", slugify(d["name"]), d["name"], subtitle="District", summary=f"{area_counts.get(d['name'], 0)} mapped places in this district.",
                          order=50, facets={"type": "District"}, map={"x": d["x"], "y": d["y"]}, source=SRC_OGM))
    guides = guide_entities(raw, {"pins": len(pins), "kinds": sum(1 for k in kinds if k["count"])})
    if not include_legacy:
        guides = [e for e in guides if e["slug"] not in {"how-cheats-work", "trophy-roadmap", "story-structure"}]
        for guide in guides:
            if guide["slug"] == "using-the-map":
                guide["source"] = SRC_OGM
    ents += guides
    return ents, pins, kinds, off


def build():
    ents, pins, kinds, off = base_entities()
    return assemble(ents, pins, kinds, off, records.load(ents))


def assemble(ents, pins, kinds, off, reviewed_records):
    have = {(e["category"], e["slug"]): e for e in ents}
    for (key, slug), rec in reviewed_records.items():
        if (key, slug) in have:
            have[(key, slug)]["record"] = True
            if key == "characters":
                target = have[(key, slug)]
                if rec.get("kicker"):
                    target["facets"]["role"] = rec["kicker"]
                target["summary"] = rec.get("summary") or target["summary"]
                target["extra"].update({k: v for k, v in rec.get("entity", {}).get("extra", {}).items() if k != "images"})
                target["search"] += " " + str(target["extra"].get("actor") or "").lower()
            if key == "vehicles" and rec.get("summary"):
                have[(key, slug)]["editorial_summary"] = rec["summary"]
            if key == "vehicles" and rec.get("gallery") and not have[(key, slug)].get("image"):
                cover = rec["gallery"][0].get("src", "")
                if cover.startswith("/VI/_next/static/media/"):
                    have[(key, slug)]["image"] = cover
                    have[(key, slug)]["image_caption"] = rec["gallery"][0].get("credit") or "Official edition image"
        elif rec.get("entity"):
            ents.append(E(key, slug, rec["name"], summary=rec.get("summary"), status=rec.get("status", "community"), source=rec["source"], record=True, **rec["entity"]))
    for e in ents:
        reviewed = reviewed_records.get((e["category"], e["slug"]), {})
        e["pin"] = 0 if e.get("record") and reviewed.get("catalogue_promote") is not False else 1
        if e["category"] == "secrets":
            e["facets"]["collection"] = (
                "Easter eggs" if e["facets"].get("type") == "Easter egg" else "Guides & other secrets"
            )
    seen = set()
    for e in ents:
        base, n = e["slug"], 2
        while (e["category"], e["slug"]) in seen:
            e["slug"] = f"{base}-{n}"
            n += 1
        seen.add((e["category"], e["slug"]))
    facets = defaultdict(lambda: defaultdict(Counter))
    for e in ents:
        for k, v in e["facets"].items():
            facets[e["category"]][k][v] += 1
    meta = {"counts": dict(Counter(e["category"] for e in ents)), "pins": len(pins),
            "facets": {c: {k: dict(v.most_common()) for k, v in f.items()} for c, f in facets.items()},
            "kinds": [k for k in kinds if k["count"]]}
    return ents, pins, meta, off
