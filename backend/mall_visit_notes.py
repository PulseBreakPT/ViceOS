"""Small, identity-checked visit notes backed by published gameplay captures."""

SOURCE = "https://allthings.how/gta-6-malls/"
SOURCE_NAME = "AllThingsHow · gameplay captures of the shopping centres"
REVIEW = (
    ("landmarks", "gator-plaza-l1598", "Gator Plaza", "place-L1598",
     "Shopping entrance or outdoor arcade?",
     "For Slinger in Southside, look for the Gator Plaza glass doors and check the posted hours. If they are closed, try the shopping entrance during the day. The two arcade cabinets are outside instead: head for the stairs beside Peter’s Sports Bar. You do not need to get through the mall doors to reach those cabinets.",
     "Gator Plaza door sign, Slinger card and photographed outdoor cabinets",
     (("Slinger clothing shop", "clothing-006"), ("Outdoor Bang For Your Buck cabinet", "arcade-024"))),
    ("landmarks", "evergreen-mall-l163", "Evergreen Mall", "place-L163",
     "Find the directory inside the complex",
     "Once at the Waning Sands complex, look for the dark redevelopment sign on a storefront with a colour-coded directory beside it. That is a cue inside the complex, separate from the roadside sign to the west. The in-game text places Kowalski and Skala at Evergreen Mall; neither the directory nor the sign proves every storefront is open.",
     "Evergreen complex panel and directory; in-game text placing both jewellery shops",
     ()),
    ("businesses", "bonds-bistro-bar-032", "Bonds Bistro", "bar-032",
     "Approach from the Bounty Plaza courtyard",
     "At Bounty Plaza Mall, the street fountain and the curved stairs lead into the open-air shopping area. Look for Bonds Bistro’s lit counter at the edge of the courtyard, not inside a separate enclosed mall. The Bounty Plaza directory beside the outdoor tables is another arrival cue.",
     "Bounty Plaza fountain, courtyard directory and photographed Bonds Bistro counter",
     ()),
    ("businesses", "voodoo-tiki-bar-106", "Voodoo Tiki", "bar-106",
     "Distinguish the Peacock Bay bar from the Southside one",
     "The venue card places Voodoo Tiki at Bounty Plaza Mall in Peacock Bay. Use that name when looking for its counter: the tiki-style bar near the outdoor arcade at Gator Plaza belongs to the Southside visit, not this stop. Bonds Bistro is a separate counter around the Bounty Plaza courtyard.",
     "Transcribed Voodoo Tiki venue card and photographed Gator Plaza walkway",
     (("Nearby Bonds Bistro counter", "bar-032"),)),
)


def append_visit_notes(records, base):
    scoped = {(category, slug) for category, slug, *_ in REVIEW}
    identities = {(entry["category"], entry["slug"]): entry for entry in base
                  if (entry["category"], entry["slug"]) in scoped}
    for category, slug, name, pin, title, text, locus, links in REVIEW:
        key = (category, slug)
        entry, record = identities.get(key), records.get(key)
        if (not entry or not record or entry.get("name") != name
                or (entry.get("map") or {}).get("pin") != pin or entry.get("spoiler")
                or (record.get("key"), record.get("slug"), record.get("name")) != (category, slug, name)
                or record.get("spoiler")):
            continue
        sections = record.setdefault("sections", [])
        if any(section.get("title") == title for section in sections):
            continue
        source = {"name": SOURCE_NAME, "url": SOURCE, "locus": locus,
                  "status": "reported" if pin == "bar-106" else "observed", "checked": "2026-12-15"}
        blocks = [{"t": "p", "text": text, "claim_source": source}]
        if links:
            blocks.append({"t": "list", "track": False, "items": [
                {"title": label, "map_pin": linked_pin} for label, linked_pin in links]})
        sections.append({"title": title, "spoiler": False, "blocks": blocks})
        sources = record.setdefault("sources", [])
        if not any(row.get("url") == SOURCE for row in sources):
            sources.append(source)
