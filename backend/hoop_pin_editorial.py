"""Reviewed original gameplay observations on existing basketball pins."""
import json
import re
from pathlib import Path

DATA = Path(__file__).parent / "data" / "hoop_pin_notes.json"
OGM_REVISION = "e91031995f3057fe850b88e31cf71dabf270fcef"
OGM_FRAMES = f"https://github.com/fbritoferreira/gta6/blob/{OGM_REVISION}/public/screenshots/"
POWERPYX_FRAMES = "https://www.powerpyx.com/wp-content/uploads/"
# Individually matched frames where the map pack could not distinguish the basket.
POWERPYX_BY_PIN = {
    "basketball-055": "gta-6-basketball-hoop-37.jpg",
    "basketball-056": "gta-6-basketball-hoop-38.jpg",
    "basketball-006": "gta-6-basketball-hoop-82.jpg",
    "basketball-036": "gta-6-basketball-hoop-50.jpg",
    "basketball-082": "gta-6-basketball-hoop-97.jpg",
}


def hoop_evidence(key, filename):
    if key in POWERPYX_BY_PIN and filename == POWERPYX_BY_PIN[key]:
        return {"name": "PowerPyx · In-game hoop location", "url": POWERPYX_FRAMES + filename}
    expected = f"gta6-{key}.webp" if key != "basketball-090" else f"{key}.webp"
    if key not in POWERPYX_BY_PIN and filename == expected:
        return {"name": "Open GTA 6 Map · Gameplay reference", "url": OGM_FRAMES + filename}
    raise ValueError(f"Unverified hoop evidence: {key}")


def add_hoop_notes(pins, rows=None):
    if rows is None:
        rows = json.loads(DATA.read_text(encoding="utf-8"))
    by_id = {pin["id"]: pin for pin in pins if pin["kind"] == "hoop"}
    pending = []
    seen, notes, urls = set(), set(), set()
    for row in rows:
        key, note = row["id"], row["description"]
        pin = by_id.get(key)
        if (not pin or key in seen or pin["name"] != row["name"]
                or not re.fullmatch(r"basketball-[0-9]{3}", key)
                or not isinstance(note, str) or not 95 <= len(note) <= 290
                or note != note.strip() or note in notes):
            raise ValueError(f"Unverified hoop note: {key}")
        source = hoop_evidence(key, row["evidence"])
        if source["url"] in urls:
            raise ValueError(f"Repeated hoop evidence: {key}")
        seen.add(key)
        notes.add(note)
        urls.add(source["url"])
        pending.append((pin, note, source))
    for pin, note, source in pending:
        if not pin.get("description") and not pin.get("reference_source"):
            pin.update(description=note, reference_source=source)
    return seen


def restore_hoop_challenge_prose(dossiers, authored_records):
    """Attach independent sections to records whose identities load live.

    Do not copy the legacy catalogue entry, requirement text, reward or
    summary into the public Pages bundle. The live entity still provides its
    own metadata and on-page attribution to the licensed provider.
    """
    guide = "https://www.powerpyx.com/gta-6-all-basketball-hoop-locations/"
    framing = {
        "basketball-rookie": (
            "Basketball Rookie", "Three baskets at one stop",
            "https://www.powerpyx.com/wp-content/uploads/gta-6-basketball-hoop-83-86a.jpg",
        ),
        "basketball-pro": ("Basketball Pro", "When the checklist says you are done", guide),
    }
    for slug, (name, title, source_url) in framing.items():
        key = ("challenges", slug)
        original = authored_records.get(key, {})
        sections = [section for section in original.get("sections", []) if section["title"] == title]
        expected_blocks = 2 if slug == "basketball-rookie" else 1
        if len(sections) != 1 or len(sections[0]["blocks"]) != expected_blocks:
            raise ValueError(f"Missing reviewed challenge section: {slug}")
        if slug == "basketball-rookie":
            links = sections[0]["blocks"][1]
            reviewed = {
                "t": "list", "track": False, "items": [
                    {"title": "Port Gellhorn · Hoop 92", "map_pin": "basketball-010"},
                    {"title": "Port Gellhorn · Hoop 89", "map_pin": "basketball-013"},
                    {"title": "Port Gellhorn · Hoop 91", "map_pin": "basketball-014"},
                    {"title": "Port Gellhorn · Hoop 90", "map_pin": "basketball-015"},
                ],
            }
            if links != reviewed:
                raise ValueError("Unverified Port Gellhorn hoop shortcuts")
        block = sections[0]["blocks"][0]
        if block["t"] != "p" or block.get("claim_source", {}).get("url") != source_url:
            raise ValueError(f"Unverified challenge source: {slug}")
        source = block["claim_source"]
        sources = [source]
        if slug == "basketball-rookie":
            title = "Use the Salton–Tequesta courts if you are in Vice City"
            extra = [s for s in original.get("sections", []) if s["title"] == title]
            if len(extra) != 1 or len(extra[0]["blocks"]) != 2:
                raise ValueError(f"Missing reviewed challenge section: {title}")
            note, shortcuts = extra[0]["blocks"]
            reviewed = {
                "t": "list", "track": False, "items": [
                    {"title": "I-97 · Hoop 28", "map_pin": "basketball-070",
                     "text": "Low white building and broad tree behind the fence"},
                    {"title": "I-97 · Hoop 29", "map_pin": "basketball-071",
                     "text": "Bright tower with a square window grid"},
                    {"title": "I-97 · Hoop 27", "map_pin": "basketball-072",
                     "text": "Tree-lined fence under the road on the southern court"},
                    {"title": "I-97 · Hoop 30", "map_pin": "basketball-073",
                     "text": "Blue wall beside a bridge support"},
                ],
            }
            if shortcuts != reviewed:
                raise ValueError("Unverified Salton–Tequesta hoop shortcuts")
            backing = note.get("claim_source", {})
            if (note["t"] != "p" or backing.get("status") != "reported"
                    or backing.get("url") != "https://www.powerpyx.com/gta-6-all-challenges-guide/"):
                raise ValueError(f"Unverified challenge source: {title}")
            sections.extend(extra)
            sources.append(backing)
            clock_title = "Check the clock before the first shot"
            clock_url = "https://gta6-japan.com/en/tips/check-in-game-time/"
            clock = [s for s in original.get("sections", []) if s["title"] == clock_title]
            if len(clock) != 1 or len(clock[0]["blocks"]) != 1:
                raise ValueError(f"Missing reviewed challenge section: {clock_title}")
            tip = clock[0]["blocks"][0]
            evidence = tip.get("claim_source", {})
            if (tip["t"] != "p" or clock[0].get("spoiler", False)
                    or evidence.get("status") != "reported" or evidence.get("url") != clock_url):
                raise ValueError(f"Unverified challenge source: {clock_title}")
            sections.extend(clock)
            sources.append(evidence)
        dossiers.setdefault(key, {
            "key": key[0], "slug": slug, "name": name, "status": "community",
            "checked": source["checked"], "source": source, "sections": sections,
            "sources": sources, "metrics": [],
        })
