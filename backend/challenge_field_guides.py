"""Publish original notes only, attached to existing live challenge identities."""
from pathlib import Path
import json
import re

DATA = Path(__file__).parent / "data" / "challenge_field_guides.json"
POWERPYX = "https://www.powerpyx.com/"
GUIDE = POWERPYX + "gta-6-all-challenges-guide/"
EVIDENCE = {
    "challenge": GUIDE,
    **{key: POWERPYX + "gta-6-" + path + "/" for key, path in {
        "waink":"all-waink-scan-locations",
        "cards":"all-collectible-card-sets-locations",
        "completion":"100-completion-checklist-guide",
        "kenton":"all-kenton-sets-locations-search-the-dive-sites",
        "underwater":"all-underwater-discoveries-locations",
        "gym":"all-gym-locations-fitness-centers",
        "mods":"all-mod-shops-locations",
        "clothing":"all-clothing-stores-locations",
        "golf":"all-golf-course-locations",
        "pool":"all-pool-opponent-locations",
        "hoops":"all-basketball-hoop-locations",
        "cal":"catch-a-bigger-fish-walkthrough",
        "fish":"all-fish-fishing",
        "races":"all-unique-race-locations-racing-activities",
    }.items()},
    **{key: "https://www.youtube.com/watch?v=" + code for key, code in {
        "run":"Mp8Wfw5UVUw", "swim":"WQQCMad3pU8", "cycle":"yHXdhvxgDZk", "basket":"ZRXMuQL--Vo",
    }.items()},
}
REFS = {
    "hoops":("activities","hoop","Basketball locations and progress"),
    "basket":("activities","hoop","Basketball locations and progress"),
    "pool":("guides","completion-reference-pool","Distinct pool opponents"),
    "golf":("guides","completion-reference-mini-golf","Mini-golf completion reference"),
    "fish":("activities","fishing","Fishing and species progress"),
    "cal":("activities","fishing","Fishing and species progress"),
    "races":("guides","completion-reference-races","Unique race choices"),
    "kenton":("guides","completion-reference-kenton-sets","Kenton's dive sites"),
}
LOCI = re.compile(r"(Exploration|Fitness|Shopping|Sports|Survival|Vehicle) (10|[1-9])")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")

# Additional, individually reviewed walkthroughs for two existing records.
ROOFTOP_GUIDES = {'skyscrapers': {'sources': [{'name': 'Recorded Skyscrapers route',
                              'url': 'https://www.youtube.com/watch?v=ldd-j5W_nCE',
                              'locus': 'Five rooftop approaches and highest points',
                              'checked': '2026-12-10',
                              'status': 'reported'}],
                 'sections': [{'title': 'Use landmarks to identify the right buildings',
                               'blocks': [{'t': 'list',
                                           'track': False,
                                           'items': [{'title': 'Tequesta Retreat',
                                                      'text': 'Start at the rooftop helipad at Pegassi '
                                                              'Residences, on the island off '
                                                              'Tequesta.'},
                                                     {'title': 'Tequesta',
                                                      'text': 'Use Grand Majestic Gym as an '
                                                              'orientation point. The target is the '
                                                              'high-rise east of the gym; go up to the '
                                                              'smaller tower that tops its main roof.'},
                                                     {'title': 'Downtown',
                                                      'text': 'From Mamma Cita’s Cafe, look east for '
                                                              'the rooftop with the BASE jump and '
                                                              'mural. Once there, climb the tower '
                                                              'above that roof.'},
                                                     {'title': 'Bayside',
                                                      'text': 'From Jack of Hearts, look southeast for '
                                                              'the high-rise. The highest point is '
                                                              'above the rooftop air-conditioning '
                                                              'equipment.'},
                                                     {'title': 'Washington Beach',
                                                      'text': 'Look southeast from the Aichi outdoor '
                                                              'gym for the high-rise rooftop '
                                                              'helipad.'}]},
                                          {'t': 'p',
                                           'text': 'The gym, café and club names are places to orient '
                                                   'yourself, not completion targets. Compare the roof '
                                                   'shape with the filmed route before landing.',
                                           'claim_source': {'name': 'Recorded Skyscrapers route',
                                                            'url': 'https://www.youtube.com/watch?v=ldd-j5W_nCE',
                                                            'locus': 'Five rooftop approaches and '
                                                                     'highest points',
                                                            'checked': '2026-12-10',
                                                            'status': 'reported'}}],
                               'spoiler': False},
                              {'title': 'Stand at the high point',
                               'blocks': [{'t': 'p',
                                           'text': 'Use the helicopter to reach the roof where needed, '
                                                   'then get out and go to its highest point. A pass '
                                                   'over the roof is not a climb. Check the '
                                                   'Skyscrapers entry under Progress › Challenges › '
                                                   'Exploration once you have visited the five '
                                                   'buildings.',
                                           'claim_source': {'name': 'PowerPyx: five rooftop locations',
                                                            'url': 'https://www.powerpyx.com/gta-6-all-challenges-guide/',
                                                            'locus': 'Exploration #2: Skyscrapers',
                                                            'checked': '2026-12-10',
                                                            'status': 'reported'}},
                                          {'t': 'list',
                                           'track': False,
                                           'items': [{'title': 'Helipad Flyovers',
                                                      'ref': ['challenges', 'helipad-flyovers'],
                                                      'text': 'A separate challenge where staying '
                                                              'airborne is the point.'}]}],
                               'spoiler': False}]},
 'helipad-flyovers': {'sources': [{'name': 'Recorded low flyover circuit',
                                   'url': 'https://www.youtube.com/watch?v=54Qe0Ovhll8',
                                   'locus': 'Vice City and Vice Beach qualifying pads',
                                   'checked': '2026-12-10',
                                   'status': 'reported'}],
                      'sections': [{'title': 'Plan the flight before the timer',
                                    'blocks': [{'t': 'p',
                                                'text': 'Before attempting the ten-minute circuit, '
                                                        'watch the recorded sequence through Vice City '
                                                        'and Vice Beach. Use it to recognise the order '
                                                        'of the rooftop passes. If you have been '
                                                        'working on Skyscrapers, clear that route '
                                                        'first rather than stopping to climb during '
                                                        'the timed flight.',
                                                'claim_source': {'name': 'Recorded low flyover circuit',
                                                                 'url': 'https://www.youtube.com/watch?v=54Qe0Ovhll8',
                                                                 'locus': 'Vice City and Vice Beach '
                                                                          'qualifying pads',
                                                                 'checked': '2026-12-10',
                                                                 'status': 'reported'}},
                                               {'t': 'p',
                                                'text': 'The challenge allows at most 100 ft (about '
                                                        '30.5 m) above each qualifying pad. A separate '
                                                        'practice pass lets you recognise the pad from '
                                                        'above without depending on the in-game timer.',
                                                'claim_source': {'name': 'PowerPyx: Helipad Flyovers',
                                                                 'url': 'https://www.powerpyx.com/gta-6-all-challenges-guide/',
                                                                 'locus': 'Exploration #10: Helipad '
                                                                          'Flyovers',
                                                                 'checked': '2026-12-10',
                                                                 'status': 'reported'}}],
                                    'spoiler': False},
                                   {'title': 'Use the challenge entry, not a landmark count',
                                    'blocks': [{'t': 'p',
                                                'text': 'Look for completion under Progress › '
                                                        'Challenges › Exploration after the circuit. '
                                                        'This differs from Skyscrapers, where you '
                                                        'leave your aircraft and reach the highest '
                                                        'point of five buildings.',
                                                'claim_source': {'name': 'PowerPyx: Helipad Flyovers',
                                                                 'url': 'https://www.powerpyx.com/gta-6-all-challenges-guide/',
                                                                 'locus': 'Exploration #10: Helipad '
                                                                          'Flyovers',
                                                                 'checked': '2026-12-10',
                                                                 'status': 'reported'}},
                                               {'t': 'list',
                                                'track': False,
                                                'items': [{'title': 'Skyscrapers',
                                                           'ref': ['challenges', 'skyscrapers'],
                                                           'text': 'The separate five-building '
                                                                   'challenge.'}]}],
                                    'spoiler': False}]}}


ROOKIE_CHALLENGE_CAPTURE = {
    "name": "AllThings.How · In-game Golf Rookie challenge capture",
    "url": "https://allthings.how/gta-6-golf-course-locations-mini-golf/",
    "locus": "Golf Rookie card in Progress → Challenges → Sports",
    "checked": "2026-12-15",
    "status": "reported",
}
SPORT_GUIDES = {'golf-rookie': {
    'sources': [
        {'name': 'Gtamen · Sports challenge video description',
         'url': 'https://www.youtube.com/watch?v=BkCSkWommhU',
         'locus': 'Golf Rookie segment description at 00:25',
         'checked': '2026-12-13', 'status': 'reported'},
        ROOKIE_CHALLENGE_CAPTURE,
    ],
    'sections': [{
        'title': 'Use the challenge timer and scorecard',
        'blocks': [{'t': 'p', 'text': 'Select the full 18-hole round and finish below 30 minutes at three strokes under par or better. The in-game Golf Rookie card confirms the limit. Check the Completed box in Progress → Challenges → Sports after the round; the nine-hole option does not count.',
                    'claim_source': ROOKIE_CHALLENGE_CAPTURE}],
        'spoiler': False,
    }],
 },
 'pool-streak': {'sources': [{'name': 'Magic Game World · Three-venue route',
                              'url': 'https://www.magicgameworld.com/gta-6-pool-streak-guide-win-at-three-different-bars-in-one-day/',
                              'locus': 'Delights, Kowaachobee and The Thirsty Wolf',
                              'checked': '2026-12-13',
                              'status': 'reported'}],
                 'sections': [{'title': 'Check the access-limited stop first',
                               'blocks': [{'t': 'p',
                                           'text': 'One reported route starts at Delights Cabaret, then uses '
                                                   'Kowaachobee Cafe & Bar and The Thirsty Wolf. Only commit '
                                                   'to that run if Delights is open and the opponents are '
                                                   'available. If it is closed, line up a substitute such as '
                                                   'Skeeter’s before the first match; this is a route '
                                                   'suggestion, not a promise that those opponents will be '
                                                   'there.',
                                           'claim_source': {'name': 'Magic Game World · Three-venue route',
                                                            'url': 'https://www.magicgameworld.com/gta-6-pool-streak-guide-win-at-three-different-bars-in-one-day/',
                                                            'locus': 'Delights, Kowaachobee and The Thirsty '
                                                                     'Wolf',
                                                            'checked': '2026-12-13',
                                                            'status': 'reported'}}],
                               'spoiler': False}]}}

_POOL_TABLE_SOURCE = {
    "name": "PowerPyx · Pool opponent locations",
    "url": "https://www.powerpyx.com/gta-6-all-pool-opponent-locations/",
    "locus": "Skeeter’s, The Thirsty Wolf, Delights and Kowaachobee",
    "checked": "2026-12-15",
    "status": "reported",
}
_POOL_WOLF_LABEL = {
    "name": "GTA Town · Thirsty Wolf bar listing",
    "url": "https://gtatown.com/map/bars",
    "locus": "The Thirsty Wolf listed under East Ambrosia",
    "checked": "2026-12-15",
    "status": "reported",
}
SPORT_GUIDES["pool-streak"]["sources"].append(_POOL_WOLF_LABEL)
SPORT_GUIDES["pool-streak"]["sections"][0]["blocks"].extend([
    {
        "t": "p",
        "text": "Open the opponent marker rather than a nearby bar or arcade pin. The guide puts "
                "The Thirsty Wolf’s table on the north side and describes the bar from the Belville "
                "side; GTA Town lists the venue under East Ambrosia. Those labels point to the same "
                "named stop, not two opponents. None of these markers guarantees an available match.",
        "claim_source": _POOL_TABLE_SOURCE,
    },
    {"t": "list", "track": False, "items": [
        {"title": "Open Delights opponent table", "map_pin": "pool-005"},
        {"title": "Open Kowaachobee opponent table", "map_pin": "pool-006"},
        {"title": "Open The Thirsty Wolf opponent table", "map_pin": "pool-004"},
        {"title": "Open Skeeter’s alternate opponent table", "map_pin": "pool-014"},
    ]},
])


SPORT_GUIDES['8-ball-break'] = {'sources': [{'name': 'HarryNinetyFour · 8-Ball Break gameplay description',
              'url': 'https://www.youtube.com/watch?v=jf_G-C9K5kw',
              'locus': 'Move Cue Ball alignment and opening-shot win',
              'checked': '2026-12-13',
              'status': 'reported'}],
 'sections': [{'title': 'Set up a side break and confirm the win',
               'spoiler': False,
               'blocks': [{'t': 'p',
                           'text': 'On a fresh rack, try the setup described by HarryNinetyFour: '
                                   'move the cue ball toward one long side of the table, leave a '
                                   'small gap from the rail, and aim at the second ball on that '
                                   'side instead of the tip of the triangle. Take the break at '
                                   'full power as in that method. If the 8-ball drops, check that '
                                   'the game awards the win and marks the challenge complete. This '
                                   'is a reported setup, not a guaranteed result.',
                           'claim_source': {'name': 'HarryNinetyFour · 8-Ball Break gameplay '
                                                    'description',
                                            'url': 'https://www.youtube.com/watch?v=jf_G-C9K5kw',
                                            'locus': 'Move Cue Ball alignment and opening-shot win',
                                            'checked': '2026-12-13',
                                            'status': 'reported'}}]}]}

_SPORT_BASKETBALL_STREAK = {
    "name": "PowerPyx · Challenge walkthrough", "url": GUIDE,
    "locus": "Sports 3", "checked": "2026-12-10", "status": "reported",
}
_SPORT_TRIPLE_BANK = {
    "name": "Vice Keys · Triple Bank clip analysis",
    "url": "https://getvicekeys.com/guides/gta-6-8-ball-break-triple-bank-pool",
    "locus": "RSP clip, 00:05 setup and 00:13 challenge update",
    "checked": "2026-12-13", "status": "reported",
}
SPORT_GUIDES.update({
    "basketball-tour": {
        "sources": [],
        "sections": [
            {
                "title": "Choose one hoop in each county",
                "spoiler": False,
                "blocks": [
                    {
                        "t": "p",
                        "text": "Use one of these five map shortcuts for each missing county. Score once at each selected hoop; do not make five shots in the same city court. These are examples, not mandatory targets or an ordered route. Check the Tour challenge separately from the total for Basketball Pro.",
                        "claim_source": {
                            "name": "PowerPyx · Challenge walkthrough",
                            "url": "https://www.powerpyx.com/gta-6-all-challenges-guide/",
                            "locus": "Sports 5",
                            "checked": "2026-12-10",
                            "status": "reported"
                        }
                    },
                    {
                        "t": "list",
                        "track": False,
                        "items": [
                            {
                                "title": "Mariana County · Key Lento waterfront",
                                "map_pin": "basketball-096",
                                "text": "Choose the blue court beside the shoreline, not the fenced one farther inland."
                            },
                            {
                                "title": "Vice-Dale County · Under the Vice City overpass",
                                "map_pin": "basketball-055",
                                "text": "Use the southeast end of the east court; the pale industrial frontage is beyond the backboard."
                            },
                            {
                                "title": "Leonard County · Baller World",
                                "map_pin": "basketball-019",
                                "text": "Look for the hoop outside the Waning Sands shop, by the pedestrian plaza."
                            },
                            {
                                "title": "Kelly County · Port Gellhorn courts",
                                "map_pin": "basketball-013",
                                "text": "The backboard at this end of the court lines up with a dark blue building beyond the fence."
                            },
                            {
                                "title": "Lummox County · Sawmill yard",
                                "map_pin": "basketball-004",
                                "text": "Look up toward the corrugated facade from the yard rather than inside the building."
                            }
                        ]
                    }
                ]
            }
        ]
    },
    "basketball-streak": {
        "sources": [],
        "sections": [{
            "title": "Repeat the same aim and release cue",
            "spoiler": False,
            "blocks": [{
                "t": "p",
                "text": "PowerPyx uses the marked free-throw area as the starting spot "
                        "and the centre of the backboard square as the aim point. Watch "
                        "the shot meter and release as the moving ring reaches the middle "
                        "of the pink band. Use the same spot and aim after each rebound "
                        "rather than adjusting both during the timed streak.",
                "claim_source": _SPORT_BASKETBALL_STREAK,
            }],
        }],
    },
    "triple-bank": {
        "sources": [_SPORT_TRIPLE_BANK],
        "sections": [{
            "title": "Wait for an assigned ball group, then check the award",
            "spoiler": False,
            "blocks": [{
                "t": "p",
                "text": "After the table assigns solids or stripes, try the bank on a legal "
                        "target from your group. Vice Keys points to a recorded shot from "
                        "near a corner that credits the challenge before the match ends. "
                        "Check the Triple Bank card after the pot instead of assuming you "
                        "must win the rack. The cited open-table attempt does not establish "
                        "whether an unassigned group can earn credit.",
                "claim_source": _SPORT_TRIPLE_BANK,
            }],
        }],
    },
})


MINI_GOLF_CHALLENGE_NOTES = {
    "golf-rookie": "Pick one eligible marker before starting the timer. At Frontier, look for the saloon façade at the far end of the car park. At King Gator, use the activity marker with the red-roofed buildings rather than the separate Golf marker.",
    "golf-pro": "Keep both entrances handy before the first round: Frontier is in Waning Sands and King Gator is by Buckskin. Use the activity pins, not the full-size courses, and treat these two locations as separate scorecards.",
    "double-hole-in-one": "Pick one of these two activity markers and stay on that course for the whole attempt. Dino Golf can count towards a venue completion target, but not towards this consecutive-shot challenge.",
}


def stage_challenge_guides(dossiers, rows=None):
    rows = json.loads(DATA.read_text(encoding="utf-8")) if rows is None else rows
    pending = {}
    seen_loci, seen_text = set(), set()
    for row in rows:
        key = ("challenges", row["slug"])
        locus, text = row["locus"], row["text"]
        if (key in dossiers or key in pending or not SLUG.fullmatch(key[1])
                or not LOCI.fullmatch(locus) or locus in seen_loci
                or text in seen_text or not 110 <= len(text) <= 480 or text.strip()!=text
                or row["evidence"] not in EVIDENCE or not row["name"] or not row["title"]):
            raise ValueError(f"Unverified or duplicate challenge note: {key}")
        seen_loci.add(locus)
        seen_text.add(text)
        claim = {"name":"PowerPyx · Challenge walkthrough", "url":GUIDE,
                 "locus":locus, "checked":"2026-12-10", "status":"reported"}
        other_url = EVIDENCE[row["evidence"]]
        is_clip = other_url.startswith("https://www.youtube.com/")
        other = {"name":"PowerPyx · " + ("Gameplay demonstration" if is_clip else "Related walkthrough"),
                 "url":other_url, "checked":"2026-12-10", "status":"reported"}
        blocks = [{"t":"p", "text":text, "claim_source":other if is_clip else claim}]
        if row["slug"] == "waning-sands-run":
            blocks.append({
                "t": "p",
                "text": (
                    "For the timed run, PowerPyx recommends starting with a character whose "
                    "stamina is fully trained. Alternate short sprints with jogging to recover "
                    "rather than trying to sprint the whole way. Stay on sidewalks where possible "
                    "and check for traffic at crossings: a hit can invalidate an otherwise fast run."
                ),
                "claim_source": {**claim, "checked": "2026-12-13"},
            })
        if row["slug"] == "tequesta-swim":
            blocks.append({
                "t": "p",
                "text": (
                    "PowerPyx recommends starting with a character whose stamina is fully trained. "
                    "Alternate faster swimming in open stretches with slower strokes to recover "
                    "stamina so you can speed up again later in the crossing."
                ),
                "claim_source": {**claim, "checked": "2026-12-13"},
            })
        if row["slug"] == "southwind-cycle":
            blocks.append({
                "t": "p",
                "text": (
                    "Find the bicycle before starting the timer. PowerPyx reports finding an "
                    "Endurex Aerobike east of Ledford Motorcycle Workshop, under a shelter behind "
                    "a house. Bring it to Williams Guest House before starting the timed ride; "
                    "the workshop is a landmark, not a confirmed bicycle pickup pin."
                ),
                "claim_source": {**claim, "checked": "2026-12-13"},
            })
        if row["evidence"] in REFS:
            cat, slug, label = REFS[row["evidence"]]
            if (cat, slug) not in dossiers:
                raise ValueError(f"Missing challenge guide link: {cat}/{slug}")
            blocks.append({"t":"list", "track":False, "items":[{"title":label,"ref":[cat,slug]}]})
        if row["slug"] in MINI_GOLF_CHALLENGE_NOTES:
            from playable_sports_notes import MINI_GOLF_LOCATIONS, mini_golf_links
            blocks.extend([
                {"t": "p", "text": MINI_GOLF_CHALLENGE_NOTES[row["slug"]],
                 "claim_source": ({
                     "name": "Open GTA 6 Map · Mini-golf gameplay references",
                     "url": "https://github.com/fbritoferreira/gta6/tree/e91031995f3057fe850b88e31cf71dabf270fcef/public/screenshots",
                     "locus": "gta6-mini-golf-002.webp and gta6-mini-golf-003.webp",
                     "checked": "2026-12-15", "status": "reported",
                 } if row["slug"] == "golf-rookie" else {
                     **(claim if row["slug"] == "double-hole-in-one" else MINI_GOLF_LOCATIONS),
                     "checked": "2026-12-15",
                 })},
                mini_golf_links("king-gator", "frontier"),
            ])
        pending[key] = {"key":key[0],"slug":key[1],"name":row["name"],
                        "status":"community", "source":claim, "checked":claim["checked"],
                        "metrics":[], "sources":[claim] + ([other] if other_url != GUIDE else []),
                        "sections":[{"title":row["title"], "blocks":blocks,
                                     "spoiler":False}]}
    for slug, extension in (ROOFTOP_GUIDES | SPORT_GUIDES).items():
        key = ("challenges", slug)
        record = pending.get(key)
        if record:
            record["sections"].extend(extension["sections"])
            record["sources"].extend(extension["sources"])
    dossiers.update(pending)
    return set(pending)
