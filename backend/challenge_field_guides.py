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
        if row["evidence"] in REFS:
            cat, slug, label = REFS[row["evidence"]]
            if (cat, slug) not in dossiers:
                raise ValueError(f"Missing challenge guide link: {cat}/{slug}")
            blocks.append({"t":"list", "track":False, "items":[{"title":label,"ref":[cat,slug]}]})
        pending[key] = {"key":key[0],"slug":key[1],"name":row["name"],
                        "status":"community", "source":claim, "checked":claim["checked"],
                        "metrics":[], "sources":[claim] + ([other] if other_url != GUIDE else []),
                        "sections":[{"title":row["title"], "blocks":blocks,
                                     "spoiler":False}]}
    for slug, extension in ROOFTOP_GUIDES.items():
        key = ("challenges", slug)
        record = pending.get(key)
        if record:
            record["sections"].extend(extension["sections"])
            record["sources"].extend(extension["sources"])
    dossiers.update(pending)
    return set(pending)
