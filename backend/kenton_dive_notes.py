"""Existing marked dives, treasure pickups and one mapped fish label pair."""
from hashlib import sha256
import json
from pathlib import Path
import re

MANIFEST = Path(__file__).parent / "data" / "kenton_dive_notes.json"
SETS = "https://www.powerpyx.com/gta-6-all-kenton-sets-locations-search-the-dive-sites/"
FISH = "https://www.powerpyx.com/gta-6-all-fish-fishing/"
BOBCAT = "https://www.gtaboom.com/gta-6-bobcat-dive-site-treasure-locations-4db2"
BELPOINT = "https://www.gtaboom.com/gta-6-belpoint-strait-dive-treasure-locations-88cd"
CLIPS = {"laxa":"xhiRevHuQuM", "noche":None, "cinco":"46_aG5o1JHE", "lujuriosa":"lQo4pYQXi40",
         "sierra":"bVW_L87YFs4", "bobcat":"_GTzwrK2Pn0", "belpoint":"npp0F2ZWbZY"}


def evidence(row):
    name = row["source"]
    t = row["seconds"]
    if type(t) is not int or not 0 <= t <= 180:
        raise ValueError(f"Unverified gameplay timestamp: {row['id']}")
    if name == "fish" and row["type"] == "fishing":
        return {"name":"PowerPyx · Fishing log roster", "url":FISH}
    if row["type"] in {"x-shipwreck", "treasure"} and (name in CLIPS or name == "sets"):
        clip = CLIPS.get(name)
        return ({"name":"Trophy Tom · Gameplay walkthrough",
                 "url":f"https://www.youtube.com/watch?v={clip}&t={t}s"} if clip else
                {"name":"PowerPyx · Kenton’s dive sets", "url":SETS})
    raise ValueError(f"Unreviewed source for {row['id']}")


def apply_dive_field_notes(pins, rows=None):
    rows = json.loads(MANIFEST.read_text(encoding="utf-8")) if rows is None else rows
    by_id = {p["id"]:p for p in pins}
    staged, seen = [], set()
    for r in rows:
        key, note = r["id"], r["note"]
        p = by_id.get(key)
        if (key in seen or not re.fullmatch(r"(shipwreck|treasure|fishing)-[0-9]{3}", key)
                or not p or (p["kind"],p["name"]) != (r["type"],r["name"])
                or not 100 <= len(note) <= 300 or note.strip()!=note):
            raise ValueError(f"Unreviewed map target: {key}")
        seen.add(key)
        ref = evidence(r)
        # Keep future authored text and its source rather than clobbering it.
        old = sha256((p.get("description") or "").encode("utf-8")).hexdigest()
        if old == r["prior"] and not p.get("reference_source"):
            staged.append((p,note,ref))
    for p,note,ref in staged:
        p.update(description=note,reference_source=ref)
    return {p["id"] for p,_,_ in staged}


def add_dive_dossiers(dossiers):
    def paragraph(text, name, url):
        return {"t":"p", "text":text, "claim_source":{"name":name,"url":url}}
    additions = {
        "collectibles/x-shipwreck": {"title":"How to sweep the two western sites", "blocks":[
            paragraph("At Bobcat, use the rock and crate near the Whistle as a starting reference, then scan the south-side sand for the buried Buckle before circling back through the reef. Seeing the sixth pickup is not the same as turning in the set.",
                      "GTA BOOM · Bobcat gameplay",BOBCAT),
            paragraph("Belpoint runs down a channel instead. Cross to the cages for the Bracelet, then follow the trench toward the central coral. Look for Belpoint Strait Complete after the fifth find and use Return Belpoint Strait Items to locate the hand-in.",
                      "GTA BOOM · Belpoint gameplay",BELPOINT)]},
        "guides/completion-reference-kenton-sets": {"title":"Check the dive and the hand-in separately", "blocks":[
            paragraph("If the final pickups register but the return checklist looks empty, check the named completion banner, then select that site's Return Items task in Exploration. GTA BOOM recorded the Bobcat return task showing unchecked boxes before the hand-in.",
                      "GTA BOOM · Bobcat gameplay",BOBCAT),
            paragraph("The intro wreck appears in full walkthroughs alongside later sites, but its story doubloons are not one of the seven quest sets. Check the named purple chest and Kenton's Shipwrecks Cleared entry instead of using the number of dives or loose finds as your set count.",
                      "PowerPyx · Kenton sets",SETS)]},
        "characters/kenton-rees": {"title":"The count at his dive shop", "blocks":[
            paragraph("Kenton runs Island Dreams in Key Lento. His contact page has a separate Gold Doubloons Sold counter, up to 99. A loose coin sold through that interaction is separate from turning in a named shipwreck set. Check the right line in Progress before repeating a dive.",
                      "GTABase · Kenton’s loose coin counter", "https://www.gtabase.com/gta-6/map/?feature=doubloon")]},
        "collectibles/underwater": {"title":"A coin sale is not a discovery", "blocks":[
            paragraph("You can leave a named dive site with a visit recorded and no loose coins. Gold Doubloons Sold sits on Kenton’s contact page, not the list of 33 discoveries. If only that sale counter changes, do not use it as proof that the site visit registered.",
                      "GTABase · Kenton’s loose coin counter", "https://www.gtabase.com/gta-6/map/?feature=doubloon"),
            {"t":"list","track":False,"items":[{"title":"Gold Doubloons guide","ref":["guides","gold-doubloons"]}]}]},
        "animals/red-northern-snapper-fish": {"title":"Map label, not a separate species", "blocks":[
            paragraph("Red Northern Snapper is the wording of this map label. The in-game Fishing progress roster uses Northern Red Snapper and contains just one entry under that name. This hotspot and the other map marker remain separate locations; neither adds a second entry to the roster.",
                      "PowerPyx · Fishing log roster",FISH),
            {"t":"list","track":False,"items":[{"title":"Northern Red Snapper fishing guide","ref":["animals","northern-red-snapper-fish"]}]}]},
    }
    rows = [*additions.items(), ("characters/kenton-rees", {
        "title": "Return to borrow dive equipment",
        "blocks": [{"t": "p",
                    "text": "After Island Dreams, Kenton’s shop is a place to try if you are starting another dive without equipment. The walkthrough reports returning there to borrow the boat or scuba kit. Borrowing equipment and handing in a named wreck set are separate reasons to visit; borrowing does not complete a set.",
                    "claim_source": {
                        "name": "GamesRadar+ · Island Dreams walkthrough (early mission spoilers)",
                        "url": "https://www.gamesradar.com/games/grand-theft-auto/gta-6-chapter-1-walkthrough/11/",
                        "status": "observed", "checked": "2026-12-15",
                        "locus": "Walkthrough’s return-to-shop note after the intro dive"
                    }}],
    })]
    rows.extend([
        ("characters/kenton-rees", {"title":"Find the boat after Chapter 1", "blocks":[
            paragraph("If you have moved beyond Chapter 1, use Kenton’s boat at the Island Dreams charter dock in eastern Key Lento rather than going back to Jason’s old boat.",
                      "Rare Thief · Scuba gear playthrough", "https://rarethief.com/where-to-find-scuba-gear-in-gta-vi/")]}),
        ("guides/completion-reference-kenton-sets", {"title":"Gear up before choosing a wreck", "blocks":[
            paragraph("Already in Port Gellhorn? Use Watkins Auto Parts as a landmark, then check the wooden fishing dock by the crates and red hand truck. The map shortcut points to the nearby Moses marker at the shop, not the equipment itself.",
                      "Rare Thief · Scuba gear playthrough", "https://rarethief.com/where-to-find-scuba-gear-in-gta-vi/"),
            paragraph("In Vice City, check the marina near the bridge to the Rialto Islands. Look beside the cooler for the kit you can equip, rather than relying on the loose masks and tanks as the interaction point.",
                      "Insider Gaming · Vice City dock playthrough", "https://insider-gaming.com/gta-6-scuba-gear-location/"),
            paragraph("Use Triangle on PS5 or Y on Xbox when the gear prompt appears. Treat the suit as a temporary pickup, not as a saved outfit.",
                      "VICE · Equip scuba gear", "https://www.vice.com/en/article/where-to-get-scuba-gear-gta-6-locations/"),
            paragraph("Rockstar’s 30 November notes list a fix for running out of oxygen while in scuba gear. Check your installed update if the symptom recurs; the fix is not a guarantee of unlimited oxygen.",
                      "Rockstar Support · 30 November diving fix", "https://support.rockstargames.com/articles/2Xfk96a8GyQSMKFrogTzNL/gtavi-title-update-930-087-001-notes-ps5-xbox-series-x-or-s"),
            {"t":"list","track":False,"items":[
                {"title":"Open Kenton’s charter area in Key Lento","map_pin":"fence-014"},
                {"title":"Open Moses at Watkins Auto Parts","map_pin":"fence-007"},
            ]}]}),
    ])
    for key, section in rows:
        rec = dossiers[key]
        if key == "animals/red-northern-snapper-fish":
            rec["summary"] = "An alternate map label for Northern Red Snapper, not an additional Fishing log species."
            rec["sections"] = [s for s in rec["sections"] if s["title"] != "Catalogue reference"]
        if not any(s["title"]==section["title"] for s in rec["sections"]):
            rec["sections"].append(section)
        known = {s["url"] for s in rec["sources"]}
        for b in section["blocks"]:
            ref = b.get("claim_source")
            if ref and ref["url"] not in known:
                rec["sources"].append(ref)
                known.add(ref["url"])
