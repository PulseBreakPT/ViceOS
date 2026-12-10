"""Reviewed meteorite wayfinding and narrowly scoped notes on existing dossiers."""

BELL_VIDEO = "https://www.youtube.com/watch?v=bgX_osam5iU&t=258s"
CAVE_VIDEO = "https://www.youtube.com/watch?v=7o-uNJXB25c&t=70s"
BUYER_VIDEO = "https://www.youtube.com/watch?v=svqOeluRX9E&t=165s"
PLAYBACK_NOTES = "https://gta6ops.com/collectibles/meteorites/"
CHECKLIST = "https://www.powerpyx.com/gta-6-100-completion-checklist-guide/"
BELL_SOURCE = {"name": "xGarbett · bell chamber pickup", "url": BELL_VIDEO}
CAVE_SOURCE = {"name": "Vice Truth · two pickups in recorded gameplay", "url": CAVE_VIDEO}
BUYER_SOURCE = {"name": "PS5 location guide · Kenton’s buying offer", "url": BUYER_VIDEO}

PINS = {
    "meteorite-019": ("Meteorite Fragment", "Climb up to the bell.",
        "Check the floor in the upper chamber beneath the bell. The clip shows the pickup from the upper exterior ledge; it does not show the full climb from the ground.", BELL_SOURCE),
    "meteorite-021": ("Meteorite Fragments (Selkie Hole)",
        "Follow the underwater diving route through the cave: one meteorite is at the cave entrance and the other at the exit, just before the lake.",
        "Follow the flooded cave route. The recording shows one pickup among pale rock formations and another farther along a darker, low passage. Two filmed finds do not establish the cave’s total.", CAVE_SOURCE),
}


def apply_meteorite_field_panels(pins):
    index = {x["id"]: x for x in pins if x["kind"] == "meteorite"}
    pending = []
    for key, (name, previous, note, source) in PINS.items():
        pin = index.get(key)
        if not pin or pin["name"] != name:
            raise ValueError(f"Unverified meteorite marker identity: {key}")
        if pin.get("description") == note and pin.get("reference_source") == source:
            continue
        if pin.get("description") != previous or pin.get("reference_source"):
            raise ValueError(f"Retain newer meteorite note: {key}")
        pending.append((pin, note, source))
    for pin, note, source in pending:
        pin.update(description=note, reference_source=dict(source))
    return {pin["id"] for pin, _, _ in pending}


def observed(source, locus):
    return {**source, "locus": locus, "status": "observed", "checked": "2026-12-10"}


def append_meteorite_connections(dossiers):
    pending = []
    entries = {
        "characters/kenton-rees": (
            "Kenton Rees", "Kenton as a buyer",
            "The video’s text exchange shows Kenton offering to buy the strange rock after identifying it as a meteorite. That offer is a separate interaction from returning the required treasures to finish his shipwreck sets. The message does not quote a fixed price.",
            observed(BUYER_SOURCE, "PS5 message at 02:45"),
        ),
        "collectibles/underwater": (
            "Underwater discoveries", "Selkie Hole: scan or pick up?",
            "At Selkie Hole, a WAiNK curiosity is a scan, while the meteorites are loose items with their own pickup prompt. An edited dive shows two Meteorite pickup notifications without establishing the total in the cave. Do not treat either notification as proof that you logged a discovery or completed a Kenton set.",
            observed(CAVE_SOURCE, "Separate item notifications around 01:10 and 02:00"),
        ),
    }
    for key, (name, title, text, claim) in entries.items():
        doc = dossiers.get(key)
        if not doc or doc.get("name") != name or doc.get("spoiler"):
            raise ValueError(f"Unverified existing meteorite connection: {key}")
        section = {"title": title, "spoiler": False, "blocks": [{"t": "p", "text": text, "claim_source": claim}]}
        old = [s for s in doc["sections"] if s.get("title") == title]
        if old == [section]:
            continue
        if old:
            raise ValueError(f"Retain newer meteorite connection: {key}")
        sources = list(doc.get("sources", []))
        if not any(s["url"] == claim["url"] for s in sources):
            sources.append({"name": claim["name"], "url": claim["url"]})
        pending.append((key, {**doc, "sections": [*doc["sections"], section], "sources": sources}))
    dossiers.update(pending)
    return len(pending)
