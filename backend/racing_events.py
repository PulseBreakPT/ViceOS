"""Reconcile in-game race wins, medal trials and nearby navigation markers."""

import json
from pathlib import Path
import re
from collections import defaultdict

DATA = Path(__file__).parent / "data" / "racing_events.json"
RACES = "https://www.powerpyx.com/gta-6-all-unique-race-locations-racing-activities/"
MEDALS = "https://www.powerpyx.com/gta-6-all-race-challenge-locations-gold-medals/"
DRONES = "https://www.powerpyx.com/gta-6-all-top-fun-drone-race-time-trial-locations/"
RACE_CLIPS = "https://www.youtube.com/watch?v=2i16IvShEvQ"
MEDAL_CLIPS = "https://www.youtube.com/watch?v=_xsnOm-zf2M"
PIN = re.compile(r"race-[0-9]{3}")


def events():
    return json.loads(DATA.read_text(encoding="utf-8"))


def evidence(r):
    if r["kind"] == "context":
        return {"name": "PowerPyx · Activity guide", "url": DRONES if r["id"]=="race-056" else RACES}
    return {"name": "Gameplay · " + r["short"],
            "url": (RACE_CLIPS if r["kind"]=="unique" else MEDAL_CLIPS)+f"&t={r['video']}s"}


def apply_racing_notes(pins, rows=None):
    rows = events() if rows is None else rows
    index = {p["id"]:p for p in pins if p["kind"]=="race"}
    ids, pending = set(), []
    for r in rows:
        key=r["id"]
        p=index.get(key)
        if (not PIN.fullmatch(key) or not p or key in ids or r["name"]!=p["name"]
                or r["kind"] not in {"unique","medal","context"}):
            raise ValueError(f"Unverified racing activity identity: {key}")
        ids.add(key)
        if r["kind"]=="unique":
            note=f"{r['group']} · {r['short']}. A first-place finish here contributes one distinct win to Racing. The demonstration links to this course, not a medal trial."
        else:
            note=r["note"]
        pending.append((p,note,evidence(r)))
    if ids != set(index)-{"race-054"}:
        raise ValueError("Reviewed racing set no longer matches the original pin identities")
    for p,note,ref in pending:
        if not p.get("description") and not p.get("reference_source"):
            p.update(description=note,reference_source=ref)


def add_racing_editorial(dossiers):
    rows=events()
    unique={"name":"PowerPyx · Unique races", "url":RACES}
    medal={"name":"PowerPyx · Race Challenge medals", "url":MEDALS}
    lookup=defaultdict(list)
    for r in rows:
        if r["kind"]=="unique":
            lookup[r["group"]].append(r["short"])
    def add(key,title,blocks):
        dossiers[key]["sections"].append({"title":title,"blocks":blocks})
    add("activities/race","Which events to enter",[
        {"t":"p","text":"Six racing series contain 40 distinct race choices. Several choices open from the same starting spot. At Gellhorn, play Introduction first to open Keep it PG; it is not a unique win. Look at Progress → Activities → Racing to check which races still need a win.","claim_source":unique},
        {"t":"list","track":False,"items":[
           {"title":"Unique race checklist","ref":["guides","completion-reference-races"]},
           {"title":"Separate gold medal challenges","ref":["guides","completion-reference-race-medals"]},
        ]},
    ])
    add("guides/completion-reference-races","Find the 40 race choices",[
        {"t":"p","text":"Hit ’N’ Run VC opens through a chapter-three introduction. The optional chapter-two Mud Club visit introduces Thrillbilly racing. You can win any 30 of the 40; the group below is the race menu choice, not a claim that every choice has a separate starting point.","claim_source":unique},
        {"t":"list","track":False,"items":[{"title":label,"text":" · ".join(names)} for label,names in lookup.items()]},
    ])
    add("guides/completion-reference-race-medals","Pick ten of the thirteen",[
        {"t":"p","text":"Use Progress → Activities → Race Challenges to check the medals you actually earned. The gold requirement depends on the event: it can be a time, a stunt score or finishing first in the on-foot Swamp Run. You can leave any three without gold for 100%.","claim_source":medal},
        {"t":"list","track":False,"items":[{"title":r["name"],"text":r["note"],"claim_source":evidence(r)}
                                             for r in rows if r["kind"]=="medal"]},
    ])
    add("trophies/earn-cash-not-kudos","Check the race results, not the marker",[
        {"t":"p","text":"In Progress → Activities → Racing, compare the individual race names at a venue. If one race is already won, choose another unlocked option at that venue or go to a different racing series. The Gellhorn Introduction opens Keep it PG but is not one of the 20 different race wins.","claim_source":unique}
    ])
