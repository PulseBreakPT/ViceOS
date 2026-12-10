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
    dossiers.update(pending)
    return set(pending)
