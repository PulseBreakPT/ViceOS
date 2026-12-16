"""Append original, source-attributed access notes to exact existing ViceOS dossiers."""

HOSPITAL = ("All Things How · recorded hospital exterior and lobby", "https://allthings.how/gta-6-hospital-locations/")
DISCHARGE = ("PowerPyx · Discharge Time walkthrough (story spoilers)", "https://www.powerpyx.com/gta-6-discharge-time-walkthrough/")
GALINA = ("GTA After Dark · approach from Catalan Boulevard", "https://gtaafterdark.com/guides/landmark-032/")
GALINA_DELI = ("GTA After Dark · Galina deli approach", "https://gtaafterdark.com/guides/cafe-takeout-015/")
GALINA_PLAN = ("vice.city · Galina Opera House plan", "https://vice.city/interiors/galina-opera-house/")
NINE1NINE_ENTRY = ("GTA After Dark · NINE1NINE entrance", "https://gtaafterdark.com/guides/nightclub-001/")
NINE1NINE_ROUTE = ("Nerd’s Chalk · recorded Day Release route (story spoilers)", "https://nerdschalk.com/follow-mattia-gta-6/")
NINE1NINE_PLAN = ("vice.city · NINE1NINE two-level floor plan", "https://vice.city/interiors/nine1nine/")
NOTES = (
    ("landmarks", "vice-city-hospital-l2760", "Vice City Hospital", "place-L2760", (
        ("Find the emergency lobby from Rockridge", False,
         "Use the red Emergency lettering on the round canopy to pick out the entrance from NW 9th St. The documented doors open into a lobby with a curved Registration desk. This is a route into the lobby, not evidence that every ward is open or that a medical service can be purchased.",
         HOSPITAL, "Rockridge exterior approach, signs and photographed Registration desk", ()),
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
            checked = "2026-12-16" if url in {NINE1NINE_ENTRY[1], NINE1NINE_ROUTE[1], NINE1NINE_PLAN[1]} else "2026-12-15"
            citation = {"name": label, "url": url, "locus": locus, "status": "observed", "checked": checked}
            if url in {GALINA_PLAN[1], NINE1NINE_PLAN[1]}:
                citation["status"] = "community"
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
