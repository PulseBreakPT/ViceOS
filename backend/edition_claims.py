"""Publish the independently recorded Stanier pickup without exporting a GTA Town record."""
import json
from pathlib import Path

KEY = ("vehicles", "vapid-stanier-55")
FILE = Path(__file__).parent / "content" / "records" / KEY[0] / (KEY[1] + ".json")
TITLE = "Recognise the claim in Chapter 3"
URL = "https://allthings.how/gta-6-vintage-vice-city-pack-what-s-inside-and-how-to-claim-it/"


def append_independent_stanier_claim(dossiers, authored=None):
    """Keep the live record and gallery; copy only the separately sourced section."""
    target = dossiers.get("/".join(KEY))
    if not target:
        return False
    if authored is None:
        authored = json.loads(FILE.read_text(encoding="utf-8"))
    sections = [section for section in authored.get("sections", []) if section.get("title") == TITLE]
    if (authored.get("key"), authored.get("slug")) != KEY or len(sections) != 1:
        raise ValueError("Missing or ambiguous verified Stanier claim")
    section = sections[0]
    blocks = section.get("blocks", [])
    if len(blocks) != 1 or blocks[0].get("claim_source", {}).get("url") != URL:
        raise ValueError("The live Stanier claim requires independent gameplay provenance")
    if section in target.get("sections", []):
        return False
    if any(existing.get("title") == TITLE for existing in target.get("sections", [])):
        raise ValueError("Existing published Stanier claim differs")
    target.setdefault("sections", []).append(section)
    if not any(item.get("url") == URL for item in target.get("sources", [])):
        target.setdefault("sources", []).append({"name": "All Things How: recorded Stanier pickup", "url": URL})
    return True
