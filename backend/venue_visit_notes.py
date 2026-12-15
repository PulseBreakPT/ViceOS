"""Specific original visit notes, added only to exact existing business entries."""

SOURCE = "https://allthings.how/gta-6-bars-list/"
NOTES = (
    ("ocean-view-poolside-bar-bar-055", "Ocean View Poolside Bar", "bar-055", "Find the pool terrace without taking the lift",
     "At the Ocean View Hotel, follow the side of the building to the curved pool and look for the pink parasols and loungers. This is the poolside counter, not the rooftop bar. For the other venue, look for its signed door in the same courtyard instead of stopping at the first bar.",
     "Ocean View pool terrace and separately listed bar cards",
     (("Ocean View Rooftop Bar", "bar-057"),)),
    ("ocean-view-rooftop-bar-bar-057", "Ocean View Rooftop Bar", "bar-057", "Use the lift from the pool courtyard",
     "In the Ocean View courtyard, find the glass door with the rooftop bar plaque. Take the lift to the roof, then go through the green door under the neon sign. The outdoor pool counter at ground level is a separate stop.",
     "Rooftop access walkthrough and photographed green door",
     (("Poolside counter", "bar-055"),)),
    ("ocean-view-hotel-l36", "Ocean View Hotel", "place-L36", "Choose the poolside or rooftop destination",
     "The Ocean View sign and the pink parasols identify the hotel’s front terrace on Ocean Beach. The game lists a poolside bar and a rooftop bar separately under Bars. If a guide tells you to go up to the roof, choose the rooftop destination by name rather than relying on its position in that list, which changes with distance.",
     "Ocean View Hotel terrace sign and BARS screenshots from two locations",
     (("Hotel poolside bar", "bar-055"), ("Hotel rooftop bar", "bar-057"))),
    ("jack-of-hearts-nightclub-003", "Jack of Hearts", "nightclub-003", "Find the counter next to the main stage",
     "Inside Jack of Hearts, use the bar by the main stage in Crosstown. The recorded order screen separates looking through the list from confirming a purchase; cancelling the list does not order anything. The example charged the in-game bank balance, not the cash on hand, so check the balance before assuming a purchase failed.",
     "Jack of Hearts main-stage counter, order prompt and photographed balance change", ()),
    ("the-vault-nightclub-005", "The Vault", "nightclub-005", "Read the bartender’s menu, not the wall board",
     "The themed cocktail board downstairs is part of the room’s decoration and does not match the recorded bartender’s order list. To see which drinks are actually available when you visit, check the interaction menu instead of looking for everything named on the board.",
     "The Vault photographed order list compared with the lower-floor cocktail board", ()),
    ("el-jardin-bar-086", "El Jardin", "bar-086", "Use the Clarissa’s bay-side pool marker",
     "Look for El Jardin at the Clarissa Hotel in Downtown. The game's bar card marks the bay-facing poolside stop south of the elevated road. Use the bar marker when making this visit rather than treating the hotel’s landmark marker as the exact counter.",
     "El Jardin pause-map card and plotted poolside approach",
     (("Clarissa Hotel landmark", "place-L569"),)),
)


def append_venue_notes(records, base):
    indexed = {e["slug"]: e for e in base if e["category"] == "businesses"}
    for slug, name, pin, title, text, locus, links in NOTES:
        record = records.get(("businesses", slug))
        entry = indexed.get(slug)
        if (not entry or not record or entry.get("name") != name
                or (entry.get("map") or {}).get("pin") != pin or entry.get("spoiler")
                or (record.get("key"), record.get("slug"), record.get("name")) != ("businesses", slug, name)
                or record.get("spoiler")):
            continue
        sections = record.setdefault("sections", [])
        if any(s.get("title") == title for s in sections):
            continue
        source = {"name": "AllThingsHow · recorded GTA VI visits", "url": SOURCE,
                  "locus": locus, "status": "observed", "checked": "2026-12-15"}
        blocks = [{"t": "p", "text": text, "claim_source": source}]
        if links:
            blocks.append({"t": "list", "track": False, "items": [
                ({"title": label, "ref": ["landmarks", "clarissa-hotel-l569"]}
                 if linked_pin == "place-L569" else {"title": label, "map_pin": linked_pin})
                for label, linked_pin in links]})
        sections.append({"title": title, "spoiler": False, "blocks": blocks})
        sources = record.setdefault("sources", [])
        if not any(row.get("url") == SOURCE for row in sources):
            sources.append(source)
