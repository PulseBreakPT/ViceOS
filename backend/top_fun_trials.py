"""Reviewed GTA VI Top Fun minigame trials and independent gameplay chapters."""

import json
from pathlib import Path
import re

DATA = Path(__file__).parent / "data" / "top_fun_trials.json"
GUIDE = "https://www.powerpyx.com/gta-6-all-top-fun-drone-race-time-trial-locations/"
VIDEO = "https://www.youtube.com/watch?v=0N--p7q8IPc"
PIN = re.compile(r"drone-race-[0-9]{3}")
TIME = re.compile(r"[1-9]?[0-9]:[0-5][0-9]")


def trials():
    return json.loads(DATA.read_text(encoding="utf-8"))


def evidence(trial):
    return {"name": "PS5 gameplay · " + trial["name"],
            "url": VIDEO + f"&t={trial['video_seconds']}s"}


def apply_top_fun_pins(pins, venues=None):
    venues = trials() if venues is None else venues
    if len(venues) != 14 or len({v["venue"] for v in venues}) != 14:
        raise ValueError("Top Fun requires 14 distinct venues")
    index = {p["id"]: p for p in pins if p["kind"] == "drone"}
    used, chapters, pending = set(), set(), []
    for v in venues:
        courses = v["courses"]
        if len(courses) != 3:
            raise ValueError(f"Expected three trials at {v['venue']}")
        for i, t in enumerate(courses):
            key, stamp = t["id"], t["video_seconds"]
            p = index.get(key)
            if (not PIN.fullmatch(key) or not p or key in used or p["name"] != t["map_name"]
                    or not TIME.fullmatch(t["par"]) or type(stamp) is not int
                    or stamp < 0 or stamp > 4800 or stamp in chapters):
                raise ValueError(f"Unverified Top Fun course: {key}")
            used.add(key)
            chapters.add(stamp)
            if i < 2:
                target = f"Beat the {t['par']} par to open {courses[i+1]['name']}."
            else:
                target = f"The displayed par is {t['par']}, but a finish at any time counts toward 100% once the first two trials unlock it."
            pending.append((p, f"{v['venue']} · Trial {i+1} of 3. {target}", evidence(t)))
    if used != set(index):
        raise ValueError("Top Fun trial coverage does not match the reviewed marker set")
    for p, description, ref in pending:
        if not p.get("description") and not p.get("reference_source"):
            p.update(description=description, reference_source=ref)


def add_top_fun_editorial(dossiers):
    venues = trials()
    source = {"name": "PowerPyx · Top Fun venue and trial guide", "url": GUIDE}
    mode = {"name": "PS5 gameplay · Trophy award", "url": VIDEO + "&t=4718s"}
    progress = {"name": "PS5 gameplay · Completion checklist", "url": VIDEO + "&t=4728s"}

    def add(key, title, blocks):
        d = dossiers[key]
        d["sections"].append({"title": title, "blocks": blocks})
        if not any(s["url"] == VIDEO for s in d["sources"]):
            d["sources"].append({"name": "PS5 gameplay · All 42 Top Fun trials", "url": VIDEO})

    add("activities/drone", "All 14 Top Fun venues", [
        {"t": "p", "text": "Each stand offers three courses. Beat par on the first two to open the third; its displayed par is optional for 100%. The trials appear under Activities → Top Fun Drones on the in-game map. Dalton Island is the exception when travelling between stands: the documented route requires a boat or aircraft rather than a taxi.", "claim_source": source},
        {"t": "list", "track": False, "items": [
            {"title": v["venue"], "text": " · ".join(f"{i+1}. {t['name']} ({t['par']})" for i, t in enumerate(v["courses"])),
             "map_pin": v["courses"][0]["id"], "claim_source": evidence(v["courses"][0])} for v in venues
        ]},
    ])
    add("trophies/top-fun", "One win at each stand", [
        {"t": "p", "text": "Win one Top Fun time trial at each of the 14 stands. Multiple wins at one stand do not replace a win somewhere else. For the trophy alone, move on after your first win at a stand; the extra runs are for the separate 100% objective.", "claim_source": mode},
    ])
    add("guides/completion-reference-drones", "Which times actually matter", [
        {"t": "p", "text": "There are 28 mandatory par beats across the 14 stands. Unlock each third trial by beating the first two pars, then finish the third even if its timer runs past the posted target. Check Progress → Activities → Top Fun Drones for the remaining trials, not the trophy notification or the map's found count.", "claim_source": progress},
        {"t": "list", "track": False, "items": [{"title": "All venues and par times", "ref": ["activities", "drone"]}]},
    ])
