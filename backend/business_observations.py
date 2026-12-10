"""Original, individually reviewed descriptions of existing Leonida venues."""

import json
from pathlib import Path
import re

from card_pin_editorial import _add_notes, _evidence

DATA = Path(__file__).parent / "data" / "business_observations.json"
PIN = re.compile(r"(?:bar|cafe-takeout|street-food)-[0-9]{3}")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
TITLE = "Recognising the venue"


def load_observations():
    return json.loads(DATA.read_text(encoding="utf-8"))


def add_business_map_notes(pins, rows=None):
    rows = load_observations() if rows is None else rows
    return _add_notes(pins, rows, "food", PIN)


def add_business_editorial(dossiers, rows=None):
    rows = load_observations() if rows is None else rows
    pending = []
    seen = set()
    for row in rows:
        key, slug = row["id"], row["slug"]
        dossier = dossiers.get(("businesses", slug))
        if (not PIN.fullmatch(key) or not SLUG.fullmatch(slug) or not slug.endswith("-" + key)
                or key in seen or dossier is None or dossier.get("spoiler")
                or (dossier.get("key"), dossier.get("slug"), dossier.get("name"))
                != ("businesses", slug, row["name"])):
            raise ValueError(f"Unverified business identity: {key}")
        seen.add(key)
        pending.append((dossier, row["description"], _evidence(key, row["evidence"])))
    for dossier, note, ref in pending:
        sections = dossier.setdefault("sections", [])
        if not any(section.get("title") == TITLE for section in sections):
            sections.insert(0, {"title": TITLE, "blocks": [{"t": "p", "text": note}]})
        sources = dossier.setdefault("sources", [])
        if not any(source["url"] == ref["url"] for source in sources):
            sources.append(ref)
