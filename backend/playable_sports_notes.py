"""Reviewed sports and nearby pickup notes, without plot spoilers."""

VGC_ACTIVITIES = "https://www.videogameschronicle.com/news/rockstar-explains-why-you-cant-play-darts-in-gta-6-we-dont-have-unlimited-time/"
VGC_SCOPE = "https://www.videogameschronicle.com/features/the-gta-6-spoiler-interview/"
CHECKLIST = "https://www.powerpyx.com/gta-6-100-completion-checklist-guide/"
GOLF_HELP = "https://allthings.how/gta-6-golf-course-locations-mini-golf/"
DINO_CAP = "https://www.magicgameworld.com/gta-6-dino-golf-cap-triceratops-horn/"
MINI_GOLF_COURSES = {
    "king-gator": ("King Gator Adventure Golf", "mini-golf-003"),
    "frontier": ("Frontier Adventure Golf", "mini-golf-002"),
    "dino": ("Dino Golf Challenge", "mini-golf-001"),
}
MINI_GOLF_LOCATIONS = {
    "name": "PowerPyx · In-game mini-golf locations",
    "url": "https://www.powerpyx.com/gta-6-all-golf-course-locations/",
    "locus": "Mini Golf Courses and Progress Menu → Activities → Sports",
    "checked": "2026-12-15",
    "status": "reported",
}


AIMING_FIX_SOURCE = {
    "name": "Rockstar Support · November 30 gameplay fixes",
    "url": "https://support.rockstargames.com/articles/2Xfk96a8GyQSMKFrogTzNL/gtavi-title-update-930-087-001-notes-ps5-xbox-series-x-or-s",
}
AIMING_FIX_NOTES = {
    "guides/completion-reference-mini-golf": (
        "If the aiming control itself does not respond as expected in a playable mini-golf round, check your "
        "installed update before changing controller settings. Rockstar listed a mini-golf aiming fix on November 30. "
        "That note does not describe scoring failures: a completed repeat visit still does not replace a second venue."
    ),
    "guides/completion-reference-pool": (
        "If the aiming control itself behaves incorrectly after the pool game has started, check your installed "
        "update before changing controller settings. Rockstar listed a pool aiming fix on November 30. "
        "The note does not describe a missing opponent or progress counter; check those separately."
    ),
}


MINI_GOLF_FIELD_SOURCES = (
    {'name': 'All Things How · photographed King Gator mini-golf prompts',
     'url': 'https://allthings.how/gta-6-mini-golf-how-to-play/',
     'locus': 'PS5 tee options, sixth-shot prompt and out-of-bounds penalty',
     'checked': '2026-12-17',
     'status': 'reported'},
    {'name': 'GTA Vice Guides · photographed King Gator clerk and reward',
     'url': 'https://www.gtaviceguides.com/guides/gta-6-king-gator-adventure-golf/',
     'locus': 'King Gator booth cap and round-completion condition',
     'status': 'reported',
     'checked': '2026-12-17'},
    {'name': 'GTASIX · Dino Golf hole names transcribed from PS5 Pro footage',
     'url': 'https://gtasix.org/en/walkthrough/golf-and-mini-golf/'},
)

MINI_GOLF_FIELD_BLOCKS = (
    {'t': 'p',
     'text': 'At the King Gator tee on PS5, use Hole Camera (R3 on the documented layout) to see the cup and '
             'obstacles from above. Before the first shot, Place Ball lets you choose among three starting spots '
             'on the tee pad. Compare the angle from each spot before aiming; it is not a way to move the ball '
             'back after a missed putt.',
     'claim_source': {'name': 'All Things How · photographed King Gator mini-golf prompts',
                      'url': 'https://allthings.how/gta-6-mini-golf-how-to-play/',
                      'locus': 'PS5 tee options, sixth-shot prompt and out-of-bounds penalty',
                      'checked': '2026-12-17',
                      'status': 'reported'}},
    {'t': 'p',
     'text': 'Watch the scorecard as well as the cup. A ball out of bounds adds one stroke in the documented '
             'King Gator round. At the six-shot limit, the game can send you to the next tee without the ball '
             'going in. Moving to the next hole is not proof of a successful putt.',
     'claim_source': {'name': 'All Things How · photographed King Gator mini-golf prompts',
                      'url': 'https://allthings.how/gta-6-mini-golf-how-to-play/',
                      'locus': 'PS5 tee options, sixth-shot prompt and out-of-bounds penalty',
                      'checked': '2026-12-17',
                      'status': 'reported'}},
    {'t': 'p',
     'text': 'Finish a round at King Gator, then go back to the same entrance booth where you paid. Look for the '
             'King Gator Cap item prompt there, not the separate club-return window. The item card lists the cap '
             'as free once a mini-golf game is complete. On the documented PS5 screen, Buy keeps it and Buy & '
             'Wear equips it immediately.',
     'claim_source': {'name': 'All Things How · photographed King Gator reward counter',
                      'url': 'https://allthings.how/gta-6-mini-golf-how-to-play/',
                      'locus': 'Entrance booth cap prompt and item card after a round; separate club-return '
                               'counter',
                      'checked': '2026-12-17',
                      'status': 'reported'}},
    {'t': 'p',
     'text': 'At Dino Golf, the fourth hole is Scaly Slalom. Look for that label in the Sports progress list if '
             'you need to match it to the tee; it sits between Triceratops Turn and Bronto Buster in the list.',
     'claim_source': {'name': 'GTASIX · Dino Golf hole names transcribed from PS5 Pro footage',
                      'url': 'https://gtasix.org/en/walkthrough/golf-and-mini-golf/',
                      'locus': 'Dino Golf named tee banners, holes 3 to 5; separately corroborated by the LMI '
                               'Sports progress list',
                      'checked': '2026-12-17',
                      'status': 'reported'}},
)


def mini_golf_links(*keys):
    return {"t": "list", "track": False, "items": [
        {"title": MINI_GOLF_COURSES[key][0], "map_pin": MINI_GOLF_COURSES[key][1]}
        for key in keys
    ]}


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
        "Leaf Links and Mount Hailes have traditional play documented in the game’s Help menu. They are separate from mini golf and do not advance this completion counter. For an untimed venue visit, the Help menu also identifies Dino Golf as free; its Sports card separates the course completion tick from the driving-range record.",
        GOLF_HELP, "Captured GTA VI Help pages for Golf and Mini Golf and the Dino Golf Sports card",
    ),
    "outfits/dino-golf-cap-clothing-pickups-013": (
        "Dino Golf Cap", "Look at the dinosaur’s nose horn",
        "Near the old Dino Golf course, find a triceratops statue and approach it from the front. Look for the green cap on the nose horn, not the longer pair above the eyes. Use the clothing pickup prompt; starting a round or entering the driving range does not collect it.",
        DINO_CAP, "In-game approach and clothing pickup on the triceratops statue",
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
        name = {
            GOLF_HELP: "AllThings.How · In-game Help and Sports captures",
            DINO_CAP: "Magic Game World · In-game pickup guide",
        }.get(url, "VGC · Rockstar interview" + (" (early story spoilers at source)" if url == VGC_SCOPE else ""))
        source = {"name": name, "url": url}
        claim = {**source, "locus": locus, "checked": "2026-12-15" if url in {GOLF_HELP, DINO_CAP} else "2026-12-10",
                 "status": "reported"}
        blocks = [{"t": "p", "text": note, "claim_source": claim}]
        extra = [source]
        if key in COUNTERS:
            checklist = {"name": "PowerPyx · in-game completion checklist", "url": CHECKLIST}
            extra.append(checklist)
            blocks.append({"t": "p", "text": COUNTERS[key], "claim_source": {
                **checklist, "locus": "Exploration & Activities", "checked": "2026-12-10", "status": "reported"}})
        if key == "guides/completion-reference-mini-golf":
            extra.append(MINI_GOLF_LOCATIONS)
            blocks.extend([
                {"t": "p",
                 "text": "Open the Mini golf activity pin rather than a similarly named Golf marker. "
                         "The game lists each course separately under Progress → Activities → Sports. "
                         "Dino Golf can be one of your two venues for the completion counter, but it "
                         "is not a substitute for King Gator or Frontier in the named Sports challenges.",
                 "claim_source": MINI_GOLF_LOCATIONS},
                mini_golf_links("king-gator", "frontier", "dino"),
            ])
        if key == "guides/completion-reference-basketball":
            ball_help = {
                "name": "All Things How · photographed Basketball Help",
                "url": "https://allthings.how/gta-6-activities-list/",
            }
            extra.append(ball_help)
            blocks.append({
                "t": "p",
                "text": "If the basketball rolls out of sight after a shot, activate Focus to highlight the ball. "
                        "On the documented PS5 layout, press L3 and R3 together. Follow the highlighted ball before "
                        "looking for another hoop. Focus helps you find the loose ball; it does not mark the hoop as "
                        "scored. Check the distinct-hoop counter for that.",
                "claim_source": {**ball_help, "locus": "Basketball Help: Focus highlights a ball you lose sight of",
                                 "checked": "2026-12-17", "status": "reported"},
            })
            blocks.append({"t": "list", "track": False, "items": [
                {"title": "Open the hoop under Jason’s house in Key Lento", "map_pin": "basketball-092"},
            ]})
        if key in AIMING_FIX_NOTES:
            extra.append(AIMING_FIX_SOURCE)
            blocks.append({"t": "p", "text": AIMING_FIX_NOTES[key],
                           "claim_source": {**AIMING_FIX_SOURCE, "locus": "November 30 → Gameplay Fixes",
                                            "checked": "2026-12-16", "status": "official"}})
        if key == "guides/completion-reference-pool":
            pool_prompt = {
                "name": "All Things How · photographed PS5 pool prompts",
                "url": "https://allthings.how/gta-6-how-to-play-pool-controls/",
            }
            pool_foul = {
                "name": "Gameta · recorded cue-ball foul and placement",
                "url": "https://gameta.gg/gta6/guides/how-to-play-pool/",
            }
            extra.extend((pool_prompt, pool_foul))
            blocks.extend((
                {"t": "p",
                 "text": "If Take your break shot stays on screen, check whether you are still placing the white "
                         "ball. On the documented PS5 layout, Cross opens Move Cue Ball when that prompt is shown. "
                         "Placement is not a shot. With the cue in hand, hold L2 at the table, then pull the cue "
                         "back using the left stick or by holding R2 when the aiming prompts appear.",
                 "claim_source": {**pool_prompt, "locus": "Photographed Break Shot, Move Cue Ball and Aim prompts",
                                  "checked": "2026-12-17", "status": "reported"}},
                {"t": "p",
                 "text": "Place Cue Ball can also appear on your turn after an opponent pockets the white ball. "
                         "Use the placement prompt when offered, then take your shot. This is ball in hand after a "
                         "foul, not a second opening break and not a sign that the aiming control failed.",
                 "claim_source": {**pool_foul, "locus": "Cue Ball Pocketed screen and observed Place Cue Ball turn",
                                  "checked": "2026-12-17", "status": "reported"}},
            ))
            blocks.append({"t": "list", "track": False, "items": [
                {"title": "Open the Rusty Anchor pool table on the map", "map_pin": "pool-015"},
            ]})
        if url == DINO_CAP:
            blocks.append({"t": "list", "track": False, "items": [
                {"title": "Open the Dino Golf Cap clothing pickup", "map_pin": "clothing-pickups-013"},
                {"title": "Open the separate Dino Golf course", "map_pin": "mini-golf-001"},
            ]})
        if key == "guides/completion-reference-mini-golf":
            extra.extend(MINI_GOLF_FIELD_SOURCES)
            blocks.extend(MINI_GOLF_FIELD_BLOCKS)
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
