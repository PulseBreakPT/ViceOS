"""Publish original, exact-identity wayfinding for existing Standout routes."""

import json
from pathlib import Path

DATA = Path(__file__).parent / "data"
POWERPYX = "https://www.powerpyx.com/"
GTABASE = "https://www.gtabase.com/gta-6/vehicles/"
SOURCES = {
    "All-Terrain": "https://mappulse.gg/gta-6/standout-vehicles/sets/all-terrain",
    "Race Bikes": POWERPYX + "gta-6-race-bikes-standout-vehicle-locations/",
    "Topper": POWERPYX + "gta-6-topper-standout-vehicle-locations/",
    "Girlypop": POWERPYX + "gta-6-girlypop-standout-vehicle-locations/",
    "Blinged Up": POWERPYX + "gta-6-blinged-up-standout-vehicle-locations/",
    "Street Racer": POWERPYX + "gta-6-street-racer-standout-vehicle-locations/",
    "Ripped & Shredded": POWERPYX + "gta-6-ripped-shredded-standout-vehicle-locations/",
    "Hot Rods": POWERPYX + "gta-6-hot-rods-standout-vehicle-locations/",
    "Donks": POWERPYX + "gta-6-donks-standout-vehicle-locations/",
    "Lowriders": POWERPYX + "gta-6-lowriders-standout-vehicle-locations/",
    "Stock Car": POWERPYX + "gta-6-stock-car-standout-vehicle-locations/",
    "Throwback": POWERPYX + "gta-6-throwback-standout-vehicle-locations/",
    "DriveShaft Famous": POWERPYX + "gta-6-driveshaft-famous-standout-vehicle-locations/",
    "Clout Chaser": POWERPYX + "gta-6-clout-chaser-standout-vehicle-locations/",
    "Law & Order": POWERPYX + "gta-6-law-order-standout-vehicle-locations/",
    "Ultra-Luxe": POWERPYX + "gta-6-ultra-luxe-standout-vehicle-locations/",
    "Leonida Man": POWERPYX + "gta-6-leonida-man-standout-vehicle-locations/",
    "Retro": POWERPYX + "gta-6-retro-standout-vehicle-locations/",
    "Fine Art": POWERPYX + "gta-6-fine-art-standout-vehicle-locations/",
}
RAMPANT_SOURCE = GTABASE + "rampant-stallion"  # PowerPyx lists it without location notes.
CEREZA_SOURCE = GTABASE + "cereza-manana"  # PowerPyx lists the vehicle, not its pickup location.
LOCATION_OVERRIDES = {
    "diy-chavos": "https://gtaafterdark.com/guides/standout-vehicle-221/",
    "preachers-moocher": "https://gtaafterdark.com/guides/standout-vehicle-150/",
    "finns-reclaimer": "https://gtaafterdark.com/guides/standout-vehicle-011/",
    "truther-burrito": "https://gtaafterdark.com/guides/standout-vehicle-015/",
    "myways-manchez": "https://gtaafterdark.com/guides/standout-vehicle-007/",
    "westbound-azure": "https://gtaafterdark.com/guides/standout-vehicle-078/",
    "donk-verus": "https://gtaafterdark.com/?spot=vehicle-guide-dinka-donk-verus",
    "lowrider-boomazoom": "https://gtaafterdark.com/guides/standout-vehicle-187/",
    "lowrider-caddy": "https://gtaafterdark.com/guides/standout-vehicle-192/",
    "donk-caddy": "https://gtaafterdark.com/guides/standout-vehicle-189/",
    "donk-boomazoom": "https://gtaafterdark.com/guides/standout-vehicle-191/",
    "beer-nuts-yosemite": "https://gtaafterdark.com/guides/standout-vehicle-146/",
    "lacewing-maverick": "https://tracker.gg/gta6/map?poi=lacewing-maverick",
    "celebration-caddy": "https://gtaafterdark.com/guides/standout-vehicle-164/",
    "monster-futo": "https://gtaafterdark.com/guides/vehicle-guide-karin-monster-futo/",
    "speedy-boomazoom": "https://gtaafterdark.com/guides/standout-vehicle-058/",
    "circles-of-hell-youga": "https://gtaafterdark.com/guides/standout-vehicle-024/",
    "interdimensional-youga": "https://gtaafterdark.com/guides/vehicle-guide-bravado-interdimensional-youga/",
    "acid-youga": "https://gtaafterdark.com/guides/standout-vehicle-239/",
    "tropic-dawn-youga": "https://gtaafterdark.com/guides/standout-vehicle-082/",
    "crushed-velvet-double-t": "https://gtaafterdark.com/guides/standout-vehicle-208/",
    "black-moth-kamacho": "https://leonidamotorclub.com/gta-6/cars/black-moth-kamacho/",
    "gunrunner-kamacho": "https://leonidamotorclub.com/gta-6/cars/gunrunner-kamacho/",
    "nancys-crawler": "https://leonidamotorclub.com/gta-6/cars/nancys-crawler/",
    "brets-rebel": "https://www.gtabase.com/pt/gta-6/veiculos/brets-rebel",
    "blood-moon-bandito": "https://leonidamotorclub.com/gta-6/cars/blood-moon-bandito/",
    "cultivator-sandking": "https://leonidamotorclub.com/gta-6/cars/cultivator-sandking/",
    "flipside-enduro": "https://gtaafterdark.com/guides/vehicle-guide-dinka-flipside-enduro/",
    "muckspreader-bandito": "https://leonidamotorclub.com/gta-6/cars/muckspreader-bandito/",
    "chrome-street-blazer": "https://gtaculture.com/map?p=standout-vehicles-nagasaki-chrome-street-blazer",
    "smuggler-caracara": "https://grandtheftautowiki.com/locations/brooks-boatworks",
    "thicc-esskey": "https://www.gtabase.com/gta-6/vehicles/thicc-esskey",
    "rampant-stallion": RAMPANT_SOURCE,
    "cereza-manana": CEREZA_SOURCE,
    "cotton-candy-devanity": "https://gtatown.com/locations/girlypop-cotton-candy-devanity-waning-sands",
    "glitterbomb-apoc": "https://gamersocialclub.ca/2026/11/30/grand-theft-auto-vi-where-to-find-the-ubermacht-glitterbomb-apoc/",
    "pink-champagne-caddy": "https://vicehustle.com/vehicles/maibatsu-pink-champagne-caddy/",
    "shes-all-that-blista": "https://gtatown.com/garage/vehicles/shes-all-that-blista",
}
RETRO_PINS = {
    "applesauce-bobcat": "standout-vehicle-294",
    "holdout-sungrazer": "standout-vehicle-032",
    "meteor-duster": "standout-vehicle-162",
    "oubliette-coquette": "standout-vehicle-288",
    "magma-cliffhanger": "standout-vehicle-070",
    "obsidian-sovereign": "standout-vehicle-293",
    "silver-bullet-mallard": "standout-vehicle-199",
    "spiderweb-coquette": "standout-vehicle-107",
    "springtime-sungrazer": "standout-vehicle-253",
}
SUPPORT = {
    "springtime-sungrazer": {"https://allthings.how/gta-6-how-to-register-a-car/": "All Things How · In-game registration prompts and fees"},
    "diy-chavos": {"https://gtatown.com/locations/dinka-diy-chavos": "gtatown.com · Location cross-check", "https://www.powerpyx.com/gta-6-leonida-man-standout-vehicle-locations/": "www.powerpyx.com · Location cross-check"},
    "preachers-moocher": {"https://gtatown.com/locations/willard-preachers-moocher": "gtatown.com · Location cross-check", "https://www.powerpyx.com/gta-6-leonida-man-standout-vehicle-locations/": "www.powerpyx.com · Location cross-check"},
    "finns-reclaimer": {"https://gtadojo.com/guides/where-to-find-finns-reclaimer": "gtadojo.com · Location cross-check", "https://www.powerpyx.com/gta-6-leonida-man-standout-vehicle-locations/": "www.powerpyx.com · Location cross-check"},
    "truther-burrito": {"https://gta6secrets.net/en/secrets/truther-burrito/": "gta6secrets.net · Location cross-check", "https://www.powerpyx.com/gta-6-leonida-man-standout-vehicle-locations/": "www.powerpyx.com · Location cross-check"},
    "myways-manchez": {"https://www.powerpyx.com/gta-6-leonida-man-standout-vehicle-locations/": "www.powerpyx.com · Location cross-check", "https://openleonida.com/guides/gta-vi-standout-vehicles/": "openleonida.com · Location cross-check"},
    "westbound-azure": {"https://www.powerpyx.com/gta-6-leonida-man-standout-vehicle-locations/": "www.powerpyx.com · Location cross-check", "https://openleonida.com/guides/gta-vi-standout-vehicles/": "openleonida.com · Location cross-check"},
    "donk-verus": {"https://gtatown.com/garage/vehicles/donk-verus": "gtatown.com · Location cross-check", "https://www.gtafinder.com/gta-6/vehicles/dinka-donk-verus": "www.gtafinder.com · Location cross-check"},
    "lowrider-boomazoom": {"https://www.powerpyx.com/gta-6-leonida-man-standout-vehicle-locations/": "powerpyx.com · Location cross-check"},
    "lowrider-caddy": {"https://www.gta6pros.com/vehicles/lowrider-caddy": "gta6pros.com · Location cross-check", "https://www.powerpyx.com/gta-6-leonida-man-standout-vehicle-locations/": "powerpyx.com · Location cross-check"},
    "donk-caddy": {"https://gtatown.com/locations/maibatsu-donk-caddy": "gtatown.com · Location cross-check", "https://www.powerpyx.com/gta-6-leonida-man-standout-vehicle-locations/": "powerpyx.com · Location cross-check"},
    "donk-boomazoom": {"https://gtatown.com/locations/maibatsu-donk-boomazoom": "gtatown.com · Location cross-check", "https://www.powerpyx.com/gta-6-leonida-man-standout-vehicle-locations/": "powerpyx.com · Location cross-check"},
    "beer-nuts-yosemite": {"https://gta6.house/library/vehicles/beer-nuts-yosemite": "gta6.house · Location cross-check", "https://heisthomie.com/gems/tp-beer-nuts-custom-truck-in-port-gellhorn-stan-6af2dd": "heisthomie.com · Location cross-check"},
    "lacewing-maverick": {"https://www.powerpyx.com/gta-6-law-order-standout-vehicle-locations/": "powerpyx.com · Location cross-check", "https://pt.libertycity.net/map/gta6/3218-lacewing-maverick.html": "pt.libertycity.net · Location cross-check"},
    "celebration-caddy": {"https://gtatown.com/garage/vehicles/celebration-caddy": "gtatown.com · Location cross-check", "https://www.powerpyx.com/gta-6-leonida-man-standout-vehicle-locations/": "powerpyx.com · Location cross-check"},
    "monster-futo": {"https://gtatown.com/garage/vehicles/monster-futo": "gtatown.com · Location cross-check", "https://www.powerpyx.com/gta-6-leonida-man-standout-vehicle-locations/": "powerpyx.com · Location cross-check"},
    "speedy-boomazoom": {"https://gtatown.com/garage/vehicles/speedy-boomazoom": "gtatown.com · Location cross-check", "https://www.powerpyx.com/gta-6-leonida-man-standout-vehicle-locations/": "powerpyx.com · Location cross-check"},
    "trippin-picador": {"https://gtaafterdark.com/guides/standout-vehicle-182/": "gtaafterdark.com · Location cross-check", "https://gta6.house/library/vehicles/trippin-picador": "gta6.house · Location cross-check"},
    "splattered-vitello": {"https://gtaafterdark.com/guides/standout-vehicle-115/": "gtaafterdark.com · Location cross-check", "https://awesomeclipsgta6.com/2026/11/28/gta-6-hidden-car-locations/": "awesomeclipsgta6.com · Location cross-check"},
    "circles-of-hell-youga": {"https://map.informant.gg/places/bravado-circles-of-hell-youga": "map.informant.gg · Location cross-check"},
    "hung-carbon-rs": {"https://gtatown.com/news/where-to-find-gta-6s-hung-and-smokescreen-carbon-rs-bikes": "gtatown.com · Location cross-check", "https://alcasthq.com/gta-6-hung-carbon-rs/": "alcasthq.com · Location cross-check"},
    "interdimensional-youga": {"https://mapvi.net/hidden-cars/interdimensional-youga/": "mapvi.net · Location cross-check"},
    "acid-youga": {"https://gtatown.com/locations/fort-acid": "gtatown.com · Location cross-check", "https://map.informant.gg/places/bravado-acid-youga": "map.informant.gg · Location cross-check"},
    "street-art-squalo": {"https://gtaafterdark.com/guides/standout-vehicle-093/": "gtaafterdark.com · Location cross-check", "https://gta6.house/library/vehicles/street-art-squalo": "gta6.house · Location cross-check"},
    "tap-tap-walton": {"https://gtaafterdark.com/guides/standout-vehicle-214/": "gtaafterdark.com · Location cross-check", "https://www.magicgameworld.com/gta-6-tap-tap-walton-location-at-arrow-gas-in-la-perle/": "magicgameworld.com · Location cross-check"},
    "third-eye-youga": {"https://mygta.gg/vehicles/third-eye-youga/": "mygta.gg · Location cross-check"},
    "tropic-dawn-youga": {"https://www.magicgameworld.com/gta-6-tropic-dawn-youga-location-inside-the-new-wave-customs-workshop/": "magicgameworld.com · Location cross-check", "https://gta6.house/pt/biblioteca/veiculos/tropic-dawn-youga": "gta6.house · Location cross-check"},
    "pop-art-cypher": {"https://map.informant.gg/places/ubermacht-pop-art-cypher": "map.informant.gg · Location cross-check", "https://gtaafterdark.com/guides/standout-vehicle-241/": "gtaafterdark.com · Location cross-check"},
    "king-of-swing-youga": {"https://gtaafterdark.com/guides/standout-vehicle-281/": "gtaafterdark.com · Location cross-check", "https://mappulse.gg/gta-6/standout-vehicles/bravado-king-of-swing-youga": "mappulse.gg · Location cross-check"},
    "elven-queen-youga": {"https://map.informant.gg/places/bravado-elven-queen-youga": "map.informant.gg · Location cross-check", "https://leonidamotorclub.com/gta-6/cars/elven-queen-youga/": "leonidamotorclub.com · Location cross-check"},
    "flower-powered-rancher": {"https://gta6secrets.net/en/secrets/flower-powered-rancher/": "gta6secrets.net · Location cross-check"},
    "flower-child-woodland": {"https://gtaafterdark.com/guides/standout-vehicle-095/": "gtaafterdark.com · Location cross-check", "https://gta6.house/library/businesses/psychic-boutique-garden": "gta6.house · Location cross-check"},
    "dot-matrix-dibnah": {"https://www.magicgameworld.com/gta-6-dot-matrix-dibnah-location-on-the-vespucci-island-canal/": "magicgameworld.com · Location cross-check", "https://gta6.house/library/locations/vespucci-island": "gta6.house · Location cross-check"},
    "ghosts-exposed-parkland": {GTABASE + "ghosts-exposed-parkland": "GTABase · Halloween-decorated Capri residence"},
    "erotic-journey": {GTABASE + "erotic-journey": "GTABase · Watson Bay RV park"},
    "rudolph-tao": {GTABASE + "rudolph-tao": "GTABase · Key Lento house exterior"},
    "flamingo-bobcat": {"https://www.gtabase.com/gta-6/vehicles/flamingo-bobcat": "GTABase · Variant location", "https://www.magicgameworld.com/where-to-find-the-flamingo-bobcat-on-belpoint-in-gta-6/": "Independent guide · Broad area cross-check"},
    "punk-putter-caddy": {"https://www.gtabase.com/gta-6/vehicles/punk-putter-caddy": "GTABase · Variant location", "https://map.informant.gg/places/maibatsu-punk-putter-caddy": "Independent guide · Broad area cross-check"},
    "big-cat-furia": {GTABASE + "big-cat-furia": "GTABase · Starfish Island residence"},
    "partytime-caddy": {GTABASE + "partytime-caddy": "GTABase · Port Gellhorn shopfront"},
    "crushed-velvet-double-t": {GTABASE + "crushed-velvet-double-t": "GTABase · Sound4Sound Studio location cross-check"},
    "black-moth-kamacho": {"https://mappulse.gg/gta-6/standout-vehicles/sets/all-terrain": "MapPulse · Watson Bay property cross-check"},
    "gunrunner-kamacho": {"https://gtaafterdark.com/guides/standout-vehicle-048/": "GTA After Dark · Southeast garage cross-check"},
    "nancys-crawler": {"https://www.gtabase.com/gta-6/vehicles/nancys-crawler": "GTABase · Moreau garage and reported access differences"},
    "brets-rebel": {"https://www.youtube.com/watch?v=Uqyt903shL4": "Community gameplay · Hunting chain and vehicle reward"},
    "blood-moon-bandito": {"https://www.gtabase.com/gta-6/vehicles/blood-moon-bandito": "GTABase · Boone Speedway location"},
    "cultivator-sandking": {"https://www.gtabase.com/gta-6/vehicles/cultivator-sandking": "GTABase · Factory location"},
    "flipside-enduro": {"https://www.gtabase.com/gta-6/vehicles/flipside-enduro": "GTABase · Mount Kalaga container"},
    "muckspreader-bandito": {"https://mappulse.gg/gta-6/standout-vehicles/bf-muckspreader-bandito": "MapPulse · Hamlet junkyard placement"},
    "chrome-street-blazer": {"https://gtatown.com/garage/vehicles/chrome-street-blazer": "GTA Town · Gellhorn roadside crate"},
    "sludge-wraith-injection": {"https://www.gtabase.com/gta-6/vehicles/sludge-wraith-injection": "GTABase · Mud Club location"},
    "mountain-yosemite": {"https://gtatown.com/garage/vehicles/mountain-yosemite": "GTA Town · Watson Bay residence cross-check"},
    "tactical-caddy": {"https://www.gtabase.com/pt/gta-6/veiculos/tactical-caddy": "GTABase · Moreau motel cross-check"},
    "smuggler-caracara": {"https://leonidamotorclub.com/gta-6/cars/smuggler-caracara/": "Leonida Motor Club · Attributed yard image"},
    "dirt-rocket-zombie-bobber": {"https://www.gtabase.com/gta-6/vehicles/dirt-rocket-zombie-bobber": "GTABase · Cabin and off-road tyres"},
    "sandblasted-cliffhanger": {"https://gtadojo.com/guides/where-to-find-the-cliffhanger": "GTA Dojo · Quarry stack cross-check"},
    "thicc-esskey": {"https://gtatown.com/locations/principe-thicc-esskey": "GTA Town · Southside shop cross-check"},
    "royal-sanchez": {"https://leonidamotorclub.com/gta-6/cars/royal-sanchez/": "Leonida Motor Club · North Mariana gameplay location"},
    "smokescreen-carbon-rs": {"https://mobalytics.gg/gamebase/guides/grand-theft-auto-6-secret-scoop-vehicles": "Mobalytics · Construction site cross-check"},
    "cotton-candy-devanity": {"https://leonidamotorclub.com/gta-6/cars/cotton-candy-devanity/": "Leonida Motor Club · Estate and livery cross-check"},
    "glitterbomb-apoc": {"https://www.gtabase.com/gta-6/vehicles/glitterbomb-apoc": "GTABase · Belville variant cross-check"},
    "pink-champagne-caddy": {"https://gtatown.com/garage/vehicles/pink-champagne-caddy": "GTA Town · Waning Sands neighborhood cross-check"},
    "shes-all-that-blista": {"https://gtaafterdark.com/guides/standout-vehicle-132/": "GTA After Dark · Beauty shop and livery cross-check"},
    "pussycat-mammatus": {"https://gtatown.com/locations/girlypop-pussycat-mammatus-hangar-airstrip": "GTA Town · Exact hangar location cross-check"},
    "gold-scarab-windsor": {"https://insider-gaming.com/how-to-find-the-buckingham-gold-scarab-windsor-in-gta-6/": "Insider Gaming · In-game location screenshots"},
    "queen-bee-paragon": {"https://insider-gaming.com/how-to-find-the-ascot-queen-bee-paragon-in-gta-6/": "Insider Gaming · In-game location screenshots"},
    "ambergris-torlan": {"https://mappulse.gg/gta-6/standout-vehicles/sets/blinged-up": "MapPulse · Blinged Up area cross-check"},
    "big-shot-baller-std": {"https://mappulse.gg/gta-6/standout-vehicles/sets/blinged-up": "MapPulse · Blinged Up area cross-check"},
    "gold-rush-tempesta": {"https://mappulse.gg/gta-6/standout-vehicles/sets/blinged-up": "MapPulse · Blinged Up area cross-check"},
    "red-queen-dubsta": {"https://mappulse.gg/gta-6/standout-vehicles/sets/blinged-up": "MapPulse · Blinged Up area cross-check"},

    "bloodless-jugular": {"https://www.pcgamer.com/games/grand-theft-auto/gta-6-ocelot-bloodless-jugular-location/": "PC Gamer · North Belville garage cross-check"},
    "pixel-elegy": {"https://gtatown.com/garage/vehicles/pixel-elegy": "GTA Town · Capri container cross-check"},
    "atlantic-volatus": {"https://gtatown.com/garage/vehicles/atlantic-volatus": "GTA Town · Airport variant cross-check"},
    "dantes-vitello": {GTABASE + "dantes-vitello": "GTABase · Variant cross-check"},
    "dolce-vita-rsx": {"https://gtatown.com/garage/vehicles/dolce-vita-rsx": "GTA Town · Garage cross-check"},
    "dragonfly-volatus": {"https://gtatown.com/garage/vehicles/dragonfly-volatus": "GTA Town · Rooftop variant cross-check"},
    "honeycomb-emerus": {"https://gtatown.com/garage/vehicles/honeycomb-emerus": "GTA Town · Rental location cross-check"},
    "narcos-cavalcade": {"https://gtatown.com/garage/vehicles/narcos-cavalcade": "GTA Town · Downtown car park cross-check"},
    "driveshaft-banshee": {GTABASE + "driveshaft-banshee": "GTABase · Hamlet cross-check"},
    "status-rsx": {GTABASE + "status-rsx": "GTABase · Recovery truck cross-check"},
    "love-fist-shamal": {"https://gtatown.com/garage/vehicles/love-fist-shamal": "GTA Town · Hangar cross-check"},
    "cereza-manana": {"https://gtatown.com/garage/vehicles/cereza-manana": "GTA Town · Variant cross-check"},
    "seafoam-picador": {"https://gtatown.com/garage/vehicles/seafoam-picador": "GTA Town · Variant cross-check"},
    "sunrise-emperor": {"https://gtatown.com/garage/vehicles/sunrise-emperor": "GTA Town · Variant cross-check"},
    "teniente-manana": {GTABASE + "teniente-manana": "GTABase · Variant cross-check"},
    "verdant-buccaneer": {"https://gtatown.com/garage/vehicles/verdant-buccaneer": "GTA Town · Variant cross-check"},
    "bullion-gauntlet": {GTABASE + "bullion-gauntlet": "GTABase · Variant cross-check"},
    "emancipator-stallion": {GTABASE + "emancipator-stallion": "GTABase · Variant cross-check"},
    "rampant-stallion": {"https://gtatown.com/garage/vehicles/rampant-stallion": "GTA Town · Variant cross-check"},
    "rocket-slamvan": {POWERPYX + "gta-6-yasmanis-jewelry-jobs-walkthrough/": "PowerPyx · Yasmani mission walkthrough"},
}


def append_notes(dossiers, rows=None):
    if rows is None:
        rows = json.loads((DATA / "standout_collection_field_notes.json").read_text(encoding="utf-8"))
    raw = json.loads((DATA / "gtatown_vehicles.json").read_text(encoding="utf-8"))
    identities = next(v for v in raw.values() if isinstance(v, list) and v and isinstance(v[0], dict) and "slug" in v[0])
    known = {row["slug"]: row for row in identities}
    reviewed_pins = {}
    if any("map_pin" in row for row in rows):
        locations = json.loads((DATA / "ogm_locations.json").read_text(encoding="utf-8"))
        reviewed_pins = {pin["id"]: pin for pin in locations if pin.get("id") in RETRO_PINS.values()}
    staged, seen = [], set()
    for row in rows:
        slug, group = row["slug"], row["group"]
        entity, identity = known.get(slug), row["identity"]
        section = row["section"]
        block, = section["blocks"]
        claim = block["claim_source"]
        location_reference = LOCATION_OVERRIDES.get(slug, SOURCES.get(group))
        allowed = SUPPORT.get(slug, {})
        references = row["corroborating_sources"]
        if (row["key"] != "vehicles" or slug in seen or not entity or group not in SOURCES
                or (entity["name"], entity["url"]) != (identity["name"], identity["url"])
                or row["name"] != entity["name"] or group not in entity["summary"]
                or entity.get("spoiler") or entity.get("edition") != "standard"
                or block["t"] != "p" or claim["url"] != location_reference or claim["status"] != "reported"
                or claim["locus"] != row["name"] or not section["title"] or not block["text"]
                or len(set(references)) != len(references) or any(url not in allowed for url in references)):
            raise ValueError(f"Unverified Standout location identity: {slug}")
        seen.add(slug)
        key = f"vehicles/{slug}"
        existing = dossiers.get(key)
        if existing and (existing.get("key"), existing.get("slug")) != ("vehicles", slug):
            raise ValueError(f"Unexpected vehicle dossier: {key}")
        sources = [(claim["name"], claim["url"])] + [(allowed[url], url) for url in references]
        if "map_pin" in row:
            pin_id = row["map_pin"]
            pin = reviewed_pins.get(pin_id)
            if (group != "Retro" or RETRO_PINS.get(slug) != pin_id or not pin or
                    pin.get("kind") != "vehicle" or not pin.get("name", "").endswith(row["name"])):
                raise ValueError(f"Unverified Retro map pin: {slug}")
            section = {**section, "blocks": [*section["blocks"], {"t": "list", "track": False,
                       "items": [{"title": "Open the existing vehicle pin", "map_pin": pin_id}]}]}
        staged.append((key, slug, section, sources))

    for key, slug, section, sources in staged:
        row = dossiers.setdefault(key, {"key": "vehicles", "slug": slug, "status": "community",
                                        "metrics": [], "sections": [], "sources": []})
        if row.get("spoiler"):
            continue
        row.pop("media_only", None)
        if not any(s.get("title") == section["title"] for s in row.setdefault("sections", [])):
            row["sections"].append(section)
        refs = row.setdefault("sources", [])
        for name, url in sources:
            if not any(s.get("url") == url for s in refs):
                refs.append({"name": name, "url": url})
