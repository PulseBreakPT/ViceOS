"""Reviewed shoreline cues for the existing six bottle pins and series page."""
REFERENCES = {
    "message-bottle-001": ("red bucket", "5331-message-in-a-bottle-next-to-a-red-bucket"),
    "message-bottle-002": ("blue boat wreck", "5326-message-in-a-bottle-next-to-a-wrecked-blue-boat"),
    "message-bottle-003": ("yellow swim fin", "5330-message-in-a-bottle-next-to-a-yellow-swim-fin"),
    "message-bottle-004": ("crushed can", "5329-message-in-a-bottle-next-to-a-smashed-can"),
    "message-bottle-005": ("blue toy shovel", "5328-message-in-a-bottle-next-to-a-blue-toy-shovel"),
    "message-bottle-006": ("pink flying disc", "5327-message-in-a-bottle-next-to-a-pink-frisbee"),
}
BASE = "https://libertycity.net/map/gta6/"
PLAY = "https://mappulse.gg/gta-6/messages-in-bottles"
CUES = {
    "message-bottle-001": "On the eastern side of the small hill, on the south part of the island. A red bucket on the sand is the local reference.",
    "message-bottle-002": "Check the sand next to the broken blue boat. The wreck is an above-water landmark, not a dive target.",
    "message-bottle-003": "Follow the sandy opening between the low brush to the yellow fin. Look down beside it rather than scanning the water.",
    "message-bottle-004": "The crushed can marks the sandy spot. Look in the space near the ball, rather than at the water's edge.",
    "message-bottle-005": "Look beside the blue toy shovel on the sand. Use the small island's beach opening to approach the mark.",
    "message-bottle-006": "The pink flying disc beside the brush is the distinctive cue. Check the sand at the hooked island's northeastern end.",
}
NAMES = (6, 1, 2, 3, 4, 5)
EXISTING = "On the eastern side of the small hill, on the south part of the island."


def apply_bottle_panels(pins, cues=None):
    cues = CUES if cues is None else cues
    index = {x["id"]: x for x in pins if x["kind"] == "bottle"}
    if set(cues) != set(REFERENCES):
        raise ValueError("Expected complete reviewed bottle identity set")
    changes = []
    for i, (key, (landmark, source)) in enumerate(REFERENCES.items()):
        pin, note = index.get(key), cues[key]
        if (not pin or pin["name"] != f"Message in a Bottle {NAMES[i]}"
                or not note or not 85 <= len(note) <= 165):
            raise ValueError(f"Unverified bottle panel: {key}")
        ref = {"name": f"LibertyCity · shoreline reference ({landmark})", "url": BASE + source + ".html"}
        if pin.get("description") == note and pin.get("reference_source") == ref:
            continue
        if pin.get("description") != (EXISTING if i == 0 else "") or pin.get("reference_source"):
            raise ValueError(f"Preserve newer bottle description: {key}")
        changes.append((pin, note, ref))
    for pin, note, ref in changes:
        pin.update(description=note, reference_source=ref)
    return {p["id"] for p, _, _ in changes}


def append_bottle_series(dossiers):
    key = "collectibles/bottle"
    d = dossiers.get(key)
    if not d or d["name"] != "Messages in a bottle":
        raise ValueError("Expected the existing bottle set")
    source = {"name":"MapPulse · original shore pickup and completion reference",
              "url":PLAY,"locus":"How to collect a message in a bottle; what the letters give",
              "checked":"2026-12-10","status":"observed"}
    sections = [
        {"title":"Search on the shore", "spoiler":False,"blocks":[
            {"t":"p","text":"Each marked spot is a shore pickup. Get onto the sand, approach on foot and look down until Examine appears. Use the named objects in the map notes, such as a bucket or a broken blue boat, to tell similar sandbars apart. You do not need to dive for the bottle.", "claim_source":source},
        ]},
        {"title":"Collecting all six is optional", "spoiler":False,"blocks":[
            {"t":"p","text":"The six notes can be collected in any order. The release-build guide observed a completion notice after reading the last one, but does not list the set as a requirement for 100 percent. The map numbers identify locations, not the order you should read the notes.", "claim_source":source},
        ]},
    ]
    title_set = {s["title"] for s in sections}
    older = [s for s in d["sections"] if s.get("title") in title_set]
    if older:
        if older == sections:
            return False
        raise ValueError("Preserve newer bottle guide sections")
    sources = list(d.get("sources", []))
    if not any(x["url"] == PLAY for x in sources):
        sources.append({"name":source["name"],"url":PLAY})
    dossiers[key] = {**d,"sections":[*sections,*d["sections"]],"sources":sources}
    return True
