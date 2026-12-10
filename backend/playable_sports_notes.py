"""Specific distinctions from Rockstar's first-hand interviews, without plot spoilers."""

VGC_ACTIVITIES = "https://www.videogameschronicle.com/news/rockstar-explains-why-you-cant-play-darts-in-gta-6-we-dont-have-unlimited-time/"
VGC_SCOPE = "https://www.videogameschronicle.com/features/the-gta-6-spoiler-interview/"
CHECKLIST = "https://www.powerpyx.com/gta-6-100-completion-checklist-guide/"
NOTES = {
    "landmarks/tennis-stadium-l127": (
        "Tennis Stadium", "A tennis venue, not a match entry",
        "Courtland Park is worth identifying for the location itself. Rockstar producer Rob Nelson distinguishes tennis from the sports they made fully playable: this stadium marker, and the court markers around it, are not entries for starting a full tennis match. The reported ability to visit the site is a separate question.",
        VGC_SCOPE, "Discussion of tennis and full sports modes; linked interview contains early story spoilers",
    ),
    "guides/completion-reference-basketball": (
        "Basketball hoops", "Shooting hoops is not a full match",
        "Rockstar designed basketball around moving with the ball and taking shots at a hoop, not full team matches. You do not need to look for an opposing team.",
        VGC_ACTIVITIES, "Rob Nelson on moving and shooting without a full basketball match",
    ),
    "guides/completion-reference-mini-golf": (
        "Mini golf locations", "Look for mini golf, not a full course",
        "Mini golf is the activity to look for. A full-size golf course is not a substitute: Rockstar did not make full golf a playable sport in this release.",
        VGC_SCOPE, "Rob Nelson on full golf versus the activities in the release; linked interview contains early story spoilers",
    ),
    "guides/completion-reference-pool": (
        "Pool opponents", "Use the table, not a darts board",
        "Pool is a playable physics-based game. Darts and bowling are not alternate pub or arcade activities for this checklist: Rockstar confirmed they were omitted.",
        VGC_ACTIVITIES, "Rob Nelson on playable pool, darts and the selection of activities",
    ),
}


COUNTERS = {
    "guides/completion-reference-basketball": "The completion list asks for 90 of 100 hoops. Track distinct locations: repeated shots at the same hoop do not substitute for finding more hoops.",
    "guides/completion-reference-mini-golf": "For the completion counter, play at two of the three mini-golf venues. Holes or repeat games at the same venue do not replace a second location.",
    "guides/completion-reference-pool": "The completion line is five of seven pool opponents. Play different opponents rather than expecting repeated wins over one player to raise that counter.",
}


def append_sports_notes(dossiers):
    pending = []
    for key, (name, title, note, url, locus) in NOTES.items():
        doc = dossiers.get(key)
        if not doc or doc.get("name") != name or doc.get("spoiler"):
            raise ValueError(f"Unverified sports dossier: {key}")
        source = {"name": "VGC · Rockstar interview" + (" (early story spoilers at source)" if url == VGC_SCOPE else ""),
                  "url": url}
        claim = {**source, "locus": locus, "checked": "2026-12-10", "status": "reported"}
        blocks = [{"t": "p", "text": note, "claim_source": claim}]
        extra = [source]
        if key in COUNTERS:
            checklist = {"name": "PowerPyx · in-game completion checklist", "url": CHECKLIST}
            extra.append(checklist)
            blocks.append({"t": "p", "text": COUNTERS[key], "claim_source": {
                **checklist, "locus": "Exploration & Activities", "checked": "2026-12-10", "status": "reported"}})
        section = {"title": title, "spoiler": False, "blocks": blocks}
        old = [s for s in doc["sections"] if s.get("title") == title]
        if old == [section]:
            continue
        if old:
            raise ValueError(f"Preserve newer sports editorial: {key}")
        sources = list(doc.get("sources", []))
        known = {item["url"] for item in sources}
        pending.append((key, {**doc, "sections": [*doc["sections"], section],
                              "sources": sources + [x for x in extra if x["url"] not in known]}))
    dossiers.update(pending)
    return len(pending)
