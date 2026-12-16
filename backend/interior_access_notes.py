"""Append original, source-attributed access notes to exact existing ViceOS dossiers."""

HOSPITAL = ("All Things How · recorded hospital exterior and lobby", "https://allthings.how/gta-6-hospital-locations/")
DISCHARGE = ("PowerPyx · Discharge Time walkthrough (story spoilers)", "https://www.powerpyx.com/gta-6-discharge-time-walkthrough/")
GALINA = ("GTA After Dark · approach from Catalan Boulevard", "https://gtaafterdark.com/guides/landmark-032/")
GALINA_DELI = ("GTA After Dark · Galina deli approach", "https://gtaafterdark.com/guides/cafe-takeout-015/")
GALINA_PLAN = ("vice.city · Galina Opera House plan", "https://vice.city/interiors/galina-opera-house/")
NINE1NINE_ENTRY = ("GTA After Dark · NINE1NINE entrance", "https://gtaafterdark.com/guides/nightclub-001/")
NINE1NINE_ROUTE = ("Nerd’s Chalk · recorded Day Release route (story spoilers)", "https://nerdschalk.com/follow-mattia-gta-6/")
NINE1NINE_PLAN = ("vice.city · NINE1NINE two-level floor plan", "https://vice.city/interiors/nine1nine/")
NINE1NINE_MIAMI = ("E11EVEN Miami · venue takeover announcement",
                  "https://www.11miami.com/news-press/e11even-miami-brings-vice-citys-nine1nine-nightclub-to-life")
STARLET_PLAN = ("vice.city · Starlet Motel floor plan", "https://vice.city/interiors/starlet-motel/")
STARLET_RECEPTION = ("PowerPyx · Overnight Charges walkthrough (story spoilers)", "https://www.powerpyx.com/gta-6-overnight-charges-see-linda-the-manager-walkthrough")
DELIGHTS_PHOTO_SOURCE = ("Rockstar Games · Port Gellhorn exterior screenshot", "https://www.rockstargames.com/VI/_next/static/media/Port_Gellhorn_04.0hd-7kzfi51q..jpg")
DELIGHTS_PLAN = ("vice.city · Delights Cabaret floor plan", "https://vice.city/interiors/delights-cabaret/")
PAWN_PLAN = ("vice.city · Pawn & Gun in Port Gellhorn floor plan", "https://vice.city/interiors/pawn-and-gun-3/")
NOTES = (
    ("landmarks", "vice-city-hospital-l2760", "Vice City Hospital", "place-L2760", (
        ("Find the emergency lobby from Rockridge", False,
         "Use the red Emergency lettering on the round canopy to pick out the entrance from NW 9th St. The documented doors open into a lobby with a curved Registration desk. Look near the pillar and the magazine rack for the colour-coded floor directory. Use it to orient yourself; a department label does not mean you can enter its rooms. This is a route into the lobby, not evidence that every ward is open or that a medical service can be purchased.",
         HOSPITAL, "Rockridge exterior approach, photographed Registration desk and lobby directory stand", ()),
        ("Follow the marked route during Discharge Time", True,
         "During the mission, go left from the starting area and take the stairs to the second floor. Follow the pink floor line through the left-hand doorway for the room objective. This part of the route is documented in that story mission; do not assume the same objective or access in free roam.",
         DISCHARGE, "Go to the second floor / Find Jason objective and played walkthrough", ()),
    )),
    ("landmarks", "galina-ballet-opera-house-l186", "Galina Ballet Opera House", "place-L186", (
        ("Take the main steps for the theatre, not the deli", False,
         "From the Arts Center station side of Catalan Boulevard, look for the wide front staircase and the rounded canopy over the theatre doors. The deli has its own marker farther along the same complex, so use that marker when looking for its counter.",
         GALINA, "Recorded boulevard approach and separate deli marker", (("Galina Ballet Opera House Deli", "cafe-takeout-015"),)),
        ("Use the plan without assuming full access", False,
         "The community floor plan documents five levels for this interior. Use it as a layout reference; the plan itself does not verify that all five levels or the auditorium are open in your current story state.",
         GALINA_PLAN, "Published interactive floor plan and level list", ()),
    )),
    ("businesses", "galina-ballet-opera-house-deli-cafe-takeout-015", "Galina Ballet Opera House Deli", "cafe-takeout-015", (
        ("Use the boulevard doors and stay at counter level", False,
         "Use the glass doors on the deli side of the complex off Catalan Boulevard. The documented counter is downstairs next to the staircase; you do not need to climb towards the theatre. Check the interaction at this counter rather than assuming a menu or an opening schedule from the building name.",
         GALINA_DELI, "Route from the street and documented lower-level counter", (("Galina Ballet Opera House landmark", "place-L186"),)),
    )),
    ("businesses", "nine1nine-nightclub-001", "NINE1NINE", "nightclub-001", (
        ("Look for the purple sign at street level", False,
         "At the Downtown club marker, look for the double doors beneath the purple NINE1NINE sign. A short strip of red carpet identifies the entrance from the street. This is an entrance reference, not a promise that every room is available in free roam.",
         NINE1NINE_ENTRY, "Downtown street entrance, sign and red carpet", (("NINE1NINE club approach", "nightclub-001"),)),
        ("Follow the reception route during Day Release", True,
         "Follow Mattia through the double doors and reception, then take the red-draped corridor to the dance floor. That route is documented during Day Release; it does not establish free-roam access to the upper area.",
         NINE1NINE_ROUTE, "Recorded mission visit via the reception, corridor and dance floor", ()),
        ("Compare two documented levels", False,
         "The vice.city reconstruction separates two levels for NINE1NINE. This is a layout reference, not a way to confirm that the stairs or the upper area are open in your current game state. Keep the Downtown venue marker for the street approach.",
         NINE1NINE_PLAN, "Published venue-linked level list and floor plan", ()),
        ("The Miami venue behind NINE1NINE", False,
         "E11EVEN Miami’s co-founder identifies his club as the inspiration for Vice City’s NINE1NINE. The real venue temporarily used NINE1NINE branding from 6 November to 6 December 2026 and listed a GTA VI launch party on 20 November. That event does not establish that the real and in-game floor plans match.",
         NINE1NINE_MIAMI, "Organizer announcement, co-founder statement and November 20 launch party listing", ()),
    )),
    ("landmarks", "starlet-motel-l304", "Starlet Motel", "place-L304", (
        ("Compare two modelled motel levels", False,
         "Use the two modelled levels as a layout reference for the Starlet Motel. The published plan is not evidence that every motel room or doorway is open in your current story state.",
         STARLET_PLAN, "Two levels in the venue-linked floor plan", ()),
        ("Use the reception map during Overnight Charges", True,
         "When Chapter 2 sends you to see the manager, leave the motel room and take the entrance to your left. Check the wall map inside reception if you want to reveal Port Gellhorn on the in-game map. That route is documented during the mission, not confirmed for every stage of free roam.",
         STARLET_RECEPTION, "Enter reception and inspect the wall map during Overnight Charges", ()),
    )),
    ("businesses", "delights-nightclub-002", "Delights", "nightclub-002", (
        ("Cross the car park towards the smaller Delights sign", False,
         "The tall pink Delights sign identifies the car park. For the entrance, look towards the smaller red Delights lettering above the doors on the building. A sign on the approach does not establish opening hours or admission.",
         DELIGHTS_PHOTO_SOURCE, "Port Gellhorn 04: the tall roadside sign and smaller lettering above the club doors", (("Delights venue", "nightclub-002"),)),
        ("Use the one-level plan as a layout reference", False,
         "The named plan models one level for the Port Gellhorn cabaret. It does not show which doors will open in your current game state. Keep the venue waypoint for arrival; the separate pool marker is useful when looking for the opponent.",
         DELIGHTS_PLAN, "One modelled level linked to the Delights Cabaret place record", (("Delights pool opponent", "pool-005"),)),
    )),
    ("shops", "pawn-gun-port-gellhorn-ammu-nation-002", "Pawn & Gun - Port Gellhorn", "ammu-nation-002", (
        ("Use the plan for this branch, not Crosstown", False,
         "The single-level plan is linked specifically to the Port Gellhorn shop. The Crosstown branch has its own entry; do not use that location or a shared shop template as directions to this counter.",
         PAWN_PLAN, "One-level plan linked to the named Port Gellhorn branch", (("Pawn & Gun in Port Gellhorn", "ammu-nation-002"),)),
    )),
)


def append_interior_notes(records, base):
    indexed = {(x["category"], x["slug"]): x for x in base}
    updates = set()
    for category, slug, name, pin, notes in NOTES:
        key = (category, slug)
        entry, record = indexed.get(key), records.get(key)
        if not entry or not record or (entry.get("map") or {}).get("pin") != pin:
            continue
        if entry.get("name") != name or record.get("name") != name or entry.get("spoiler") or record.get("spoiler"):
            continue
        found = {section.get("title") for section in record["sections"]}
        for title, spoiler, text, (label, url), locus, links in notes:
            if title in found:
                continue
            checked_today = {NINE1NINE_ENTRY, NINE1NINE_ROUTE, NINE1NINE_PLAN, NINE1NINE_MIAMI, STARLET_PLAN,
                             STARLET_RECEPTION, DELIGHTS_PHOTO_SOURCE, DELIGHTS_PLAN, PAWN_PLAN}
            checked = "2026-12-16" if url in {source[1] for source in checked_today} else "2026-12-15"
            citation = {"name": label, "url": url, "locus": locus, "status": "observed", "checked": checked}
            if url in {s[1] for s in (GALINA_PLAN, NINE1NINE_PLAN, STARLET_PLAN, DELIGHTS_PLAN, PAWN_PLAN)}:
                citation["status"] = "community"
            elif url == DELIGHTS_PHOTO_SOURCE[1]:
                citation["status"] = "official"
            blocks = [{"t": "p", "text": text, "claim_source": citation}]
            if links:
                blocks.append({"t": "list", "track": False, "items": [
                    {"title": name, "map_pin": linked_pin} for name, linked_pin in links
                ]})
            record["sections"].append({"title": title, "spoiler": spoiler, "blocks": blocks})
            if not any(item.get("url") == url for item in record.get("sources", [])):
                record.setdefault("sources", []).append(citation)
            updates.add(key)
    return updates
