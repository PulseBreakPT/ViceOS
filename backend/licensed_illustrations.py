"""Credit and gate locally shipped open media markers and original location diagrams."""
from hashlib import sha256
import json
from pathlib import Path
import re
from xml.etree import ElementTree

DATA = Path(__file__).parent / "data" / "licensed_illustrations.json"
ASSETS = DATA.parents[1].parent / "frontend" / "public" / "static" / "illustrations"
GTADB = "https://github.com/rolux/gtadb.org/blob/12a297d7fabe492437eb124c4fb9388a9ca7b432"
BY = "https://creativecommons.org/licenses/by/4.0/"
APACHE = "https://www.apache.org/licenses/LICENSE-2.0"
PATTERN = re.compile(r"(gtadb|hq)/([a-z0-9][a-z0-9-]+)\.svg")
PLATE_PATTERN = re.compile(r"gtatown/[a-z0-9][a-z0-9-]+\.webp")
MAP_TILES = "https://map.gtadb.org/"
PLACEMENTS = {
    "landmarks/vice-regal-l1": ("gtadb/vice-regal-hotel.svg", "L1"),
    "landmarks/albany-hotel-l13": ("gtadb/albany-hotel.svg", "L13"),
    "landmarks/y-vice-city-l16": ("gtadb/y-vice-city.svg", "L16"),
    "landmarks/the-atoll-l20": ("gtadb/the-atoll.svg", "L20"),
    "activities/x-car-meet": ("hq/car-meet.svg", "car-meet"),
    "activities/parachute": ("hq/parachute.svg", "parachute"),
    "activities/meditation": ("hq/meditation.svg", "meditation"),
    "collectibles/bottle": ("hq/message-bottle.svg", "message-bottle"),
    "collectibles/x-luxury-watch": ("hq/luxury-watch.svg", "luxury-watch"),
    "collectibles/streetart": ("hq/ahol-street-art.svg", "ahol-street-art"),
    "collectibles/x-scoop-container": ("hq/scoop-container.svg", "scoop-container"),
    "collectibles/x-yellow-loot-box": ("hq/yellow-loot-box.svg", "yellow-loot-box"),
    "landmarks/tennis-stadium-l127": ("gtadb/catalan-tennis.svg", "L127"),
    "landmarks/akio-hotel-l387": ("gtadb/akio-hotel.svg", "L387"),
    "landmarks/clarissa-hotel-l569": ("gtadb/clarissa-hotel.svg", "L569"),
    "landmarks/ambrosia-raceway-park-l590": ("gtadb/ambrosia-raceway.svg", "L590"),
    "landmarks/shoreline-market-l671": ("gtadb/shoreline-market.svg", "L671"),
    "landmarks/fire-station-l2785": ("hq/fire-station.svg", "fire-station"),
    "landmarks/vice-city-hospital-l2760": ("hq/hospital.svg", "hospital"),
    "collectibles/x-wyman-car": ("hq/wyman-car.svg", "wyman-car"),
    "shops/primo-electronics-phone-store-004": ("hq/phone-store.svg", "phone-store"),
    "collectibles/meteorite": ("hq/meteorite.svg", "meteorite"),
    "landmarks/ocean-view-hotel-l36": ("gtadb/ocean-view-hotel.svg", "L36"),
    "landmarks/hotel-dixon-l32": ("gtadb/hotel-dixon.svg", "L32"),
    "landmarks/dominion-hotel-l25": ("gtadb/dominion-hotel.svg", "L25"),
    "landmarks/paramour-hotel-l35": ("gtadb/paramour-hotel.svg", "L35"),
    "landmarks/hotel-neptune-l41": ("gtadb/hotel-neptune.svg", "L41"),
    "landmarks/seashell-hotel-l45": ("gtadb/seashell-hotel.svg", "L45"),
    "landmarks/cortez-hotel-l47": ("gtadb/cortez-hotel.svg", "L47"),
    "landmarks/atlantis-hotel-l49": ("gtadb/atlantis-hotel.svg", "L49"),
    "landmarks/starlet-motel-l304": ("gtadb/starlet-motel.svg", "L304"),
    "landmarks/easy-inn-motel-l309": ("gtadb/easy-inn-motel.svg", "L309"),
    "landmarks/x-hotel-l565": ("gtadb/x-hotel.svg", "L565"),
    "landmarks/police-station-l1954": ("hq/police-station.svg", "police-station"),
    "locations/waning-sands": ("hq/city-town.svg", "city-town"),
    "landmarks/lighthouse-l1362": ("hq/landmark.svg", "landmark"),
    "secrets/arthur-morgan-plushie-easter-egg-188": ("hq/easter-egg.svg", "easter-egg"),
    "activities/event": ("hq/random-event.svg", "random-event"),
    "landmarks/vice-museum-of-art-l85": ("gtadb/vice-museum-of-art.svg", "L85"),
    "landmarks/elliott-design-museum-l38": ("gtadb/elliott-design-museum.svg", "L38"),
    "landmarks/capri-city-jackals-stadium-l1064": ("gtadb/capri-city-jackals-stadium.svg", "L1064"),
    "landmarks/henry-j-edwards-airport-l1561": ("gtadb/henry-j-edwards-airport.svg", "L1561"),
    "landmarks/evergreen-mall-l163": ("gtadb/evergreen-mall.svg", "L163"),
    "landmarks/cipher-mall-l677": ("gtadb/cipher-mall.svg", "L677"),
    "landmarks/crossroad-park-minimall-l615": ("gtadb/crossroad-park-minimall.svg", "L615"),
    "landmarks/bocamar-bridge-l317": ("gtadb/bocamar-bridge.svg", "L317"),
    "locations/watson-bay": ("gtatown/watson-bay.webp", "plate-watson-bay-map"),
    "locations/gloriana-key": ("gtatown/gloriana-key.webp", "plate-gloriana-key-map"),
    "locations/key-lento": ("gtatown/key-lento.webp", "plate-key-lento-map"),
    "locations/capri": ("gtatown/capri.webp", "plate-capri-map"),
    "locations/port-gellhorn": ("gtatown/port-gellhorn.webp", "plate-region-port-gellhorn-map"),
    "locations/ambrosia": ("gtatown/ambrosia.webp", "plate-region-ambrosia-map"),
}


# Only these manually reviewed contexts may add original text alongside a locator.
WAYFINDING_ROWS = {
    "landmarks/tennis-stadium-l127": ('L127', 'L2763', 'L2216', 'L652'),
    "landmarks/akio-hotel-l387": ('L387', 'L630', 'L540', 'L1121'),
    "landmarks/clarissa-hotel-l569": ('L569', 'L224', 'L2266', 'L222'),
    "landmarks/ambrosia-raceway-park-l590": ('L590', 'L3784', 'L1199', 'L932'),
    "landmarks/shoreline-market-l671": ('L671', 'L567', 'L440', 'L710'),
    "landmarks/ocean-view-hotel-l36": ('L36', 'L35', 'L611', 'L4845'),
    "landmarks/hotel-dixon-l32": ('L32', 'L29', 'L35', 'L611'),
    "landmarks/dominion-hotel-l25": ('L25', 'L24', 'L27', 'L74'),
    "landmarks/paramour-hotel-l35": ('L35', 'L36', 'L32', 'L611'),
    "landmarks/hotel-neptune-l41": ('L41', 'L40', 'L43', 'L71'),
    "landmarks/seashell-hotel-l45": ('L45', 'L43', 'L4728', 'L49'),
    "landmarks/cortez-hotel-l47": ('L47', 'L46', 'L49', 'L5944'),
    "landmarks/atlantis-hotel-l49": ('L49', 'L47', 'L51', 'L5935'),
    "landmarks/starlet-motel-l304": ('L304', 'L308', 'L4079', 'L305'),
    "landmarks/easy-inn-motel-l309": ('L309', 'L310', 'L316', 'L413'),
    "landmarks/x-hotel-l565": ('L565', 'L2445', 'L2446', 'L2424'),
    "landmarks/vice-museum-of-art-l85": ('L85', 'L428', 'L1865', 'L5132'),
    "landmarks/elliott-design-museum-l38": ('L38', 'L36', 'L4845', 'L40'),
    "landmarks/capri-city-jackals-stadium-l1064": ('L1064', 'L1726', 'L1619', 'L1615'),
    "landmarks/henry-j-edwards-airport-l1561": ('L1561', 'L4473', 'L3440', 'L430'),
    "landmarks/evergreen-mall-l163": ('L163', 'L549', 'L161', 'L158'),
    "landmarks/cipher-mall-l677": ('L677', 'L1101', 'L199', 'L3762'),
    "landmarks/crossroad-park-minimall-l615": ('L615', 'L2019', 'L1107', 'L1383'),
    "landmarks/bocamar-bridge-l317": ('L317', 'L2620', 'L943', 'L597'),
}
RACEWAY_VIDEO = "https://www.youtube.com/watch?v=4udwRnNKGk8"


def reviewed(rows=None):
    rows = json.loads(DATA.read_text(encoding="utf-8")) if rows is None else rows
    if len(rows) != len(PLACEMENTS) or {r["key"] for r in rows} != set(PLACEMENTS):
        raise ValueError("Licensed artwork requires exact existing identities")
    for r in rows:
        key, path = r["key"], r["asset"]
        m = PATTERN.fullmatch(path)
        plate = PLATE_PATTERN.fullmatch(path)
        expected_kind = "map-plate" if plate else ("locator" if m and m[1] == "gtadb" else "icon")
        if not (m or plate) or PLACEMENTS[key] != (path, r["source_id"]) or r["kind"] != expected_kind:
            raise ValueError(f"Unverified illustration mapping: {key}")
        if not r["alt"] or not r["caption"]:
            raise ValueError(f"Missing illustration descriptions: {key}")
        expected_rows = WAYFINDING_ROWS.get(key, ())
        context = r.get("wayfinding")
        if tuple(r.get("source_rows", ())) != expected_rows or bool(context) != bool(expected_rows):
            raise ValueError(f"Unverified locator context: {key}")
        if context:
            if (not context["title"] or not 110 <= len(context["note"]) <= 370
                    or context.get("gameplay") != (RACEWAY_VIDEO if r["source_id"] == "L590" else None)):
                raise ValueError(f"Unverified wayfinding: {key}")
        content = (ASSETS / path).read_bytes()
        if sha256(content).hexdigest() != r["sha256"] or len(content) > (100_000 if plate else 16_000):
            raise ValueError(f"Unreviewed illustration bytes: {key}")
        if plate:
            if (len(content) < 30 or content[:4] != b"RIFF" or content[8:16] != b"WEBPVP8X"
                    or int.from_bytes(content[4:8], "little") + 8 != len(content)
                    or tuple(int.from_bytes(content[i:i + 3], "little") + 1 for i in (24, 27)) != (1400, 375)):
                raise ValueError(f"Unverified district map plate format: {key}")
            continue
        svg = ElementTree.fromstring(content)
        if svg.tag != "{http://www.w3.org/2000/svg}svg":
            raise ValueError("Illustration must be SVG")
        for el in svg.iter():
            if el.tag.rsplit("}",1)[-1] not in {"svg","title","desc","path","g","defs","pattern","linearGradient","stop","rect","circle","text"}:
                raise ValueError(f"Unexpected SVG content: {key}")
            if any(k.lower().startswith("on") or k.rsplit("}",1)[-1] in {"href","src"} for k in el.attrib):
                raise ValueError(f"Unexpected SVG resource: {key}")
    return rows


def media_credit(row):
    if row["kind"] == "map-plate":
        return {"name": "Credit: GTA Town, via gtatown.com", "url": "https://gtatown.com/creators/graphics/" + row["source_id"],
                "licence": "CC BY 4.0", "licence_url": BY}
    if row["kind"] == "locator":
        return {"name": "GTADB and contributors · adapted landmark data", "url": GTADB + "/map/data/6/landmarks.json",
                "licence": "CC BY 4.0", "licence_url": BY}
    return {"name": "Google Material Symbols", "url": "https://github.com/google/material-design-icons/tree/master/symbols",
            "licence": "Apache 2.0", "licence_url": APACHE}


def append_licensed_illustrations(dossiers, rows=None):
    pending = []
    for r in reviewed(rows):
        key = r["key"]
        d = dossiers.get(key)
        if not d or d["name"] != r["name"] or d.get("spoiler"):
            raise ValueError(f"Unverified or spoiler-covered illustration destination: {key}")
        kind = r["kind"]
        title = {"map-plate": "District reference map", "locator": "Landmark locator", "icon": "Map reference illustration"}[kind]
        section = {"title": title,
                   "spoiler": False, "blocks": [{"t":"licensed-illustration", **{k:r[k] for k in ("asset","kind","alt","caption")},
                                                  "source":media_credit(r),
                                                  **({"map_source": {"name": "Map tiles: GTADB and contributors", "url": MAP_TILES}}
                                                     if kind == "map-plate" else {})}]}
        sections, sources = [section], list(d.get("sources", []))
        context = r.get("wayfinding")
        if context:
            credit = media_credit(r)
            source = {"name": credit["name"], "url": credit["url"],
                      "locus": ", ".join(r["source_rows"]), "checked": "2026-12-10", "status": "reported"}
            blocks = [{"t": "p", "text": context["note"], "claim_source": source}]
            if "gameplay" in context:
                # The event name is a played example, not inferred from the map.
                blocks.append({"t": "p", "text": "Look for Ambrosia Raceway in the race menu: the recorded demolition events use this venue, not the stadium.",
                               "claim_source": {"name": "Paragleiber · Ambrosia demolition race gameplay",
                                                "url": context["gameplay"], "locus": "Race entry and course",
                                                "checked": "2026-12-10", "status": "observed"}})
            known = {value["url"] for value in sources}
            sources.extend({"name": b["claim_source"]["name"], "url": b["claim_source"]["url"]}
                           for b in blocks if b["claim_source"]["url"] not in known)
            sections.insert(0, {"title": context["title"], "spoiler": False, "blocks": blocks})
        titles = {s["title"] for s in sections}
        old = [s for s in d["sections"] if s["title"] in titles]
        if old:
            if old == sections:
                continue
            raise ValueError(f"Preserve an existing illustration or wayfinding section: {key}")
        pending.append((key, {**d, "sections": [*d["sections"], *sections], **({"sources": sources} if context else {})}))
    dossiers.update(pending)
    return {k for k, _ in pending}
