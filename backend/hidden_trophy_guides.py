"""Original editorial notes, attached to existing live trophy routes only."""
import json
from pathlib import Path
import re

DATA = Path(__file__).parent / "data" / "hidden_trophy_guides.json"
PLATFORM = {
    "name": "Exophase · PlayStation trophy index",
    "url": "https://www.exophase.com/game/grand-theft-auto-vi-psn/trophies/",
    "checked": "2026-12-10",
    "status": "reported",
}
EVIDENCE = {
    "roadmap": "https://www.powerpyx.com/gta-6-grand-theft-auto-vi-trophy-guide-roadmap/",
    "andy": "https://www.powerpyx.com/gta-6-puff-puff-pass-meet-at-the-warehouse-walkthrough/",
    "randy": "https://www.powerpyx.com/gta-6-delivery-day-meet-randy-walkthrough/",
    "bowling": "https://www.youtube.com/watch?v=MQP7zzd5KGo",
    "return": "https://www.youtube.com/watch?v=N5chdGZVzGQ",
    "bike": "https://www.youtube.com/watch?v=KMbw-uobKrk",
}
SLUGS = {"just-like-paradise"} | {f"hidden-{n}" for n in range(1, 29)}


def stage_hidden_guides(dossiers, rows=None):
    rows = json.loads(DATA.read_text(encoding="utf-8")) if rows is None else rows
    staged = {}
    seen_text = set()
    for row in rows:
        slug, name, title, body, evidence = (row[k] for k in ("slug", "name", "title", "body", "evidence"))
        if (slug not in SLUGS or slug in staged or not 4 <= len(name) <= 64
                or not 8 <= len(title) <= 80 or not 110 <= len(body) <= 500
                or any(not re.fullmatch(r"[^<>\n]+", value) or value.strip() != value
                       for value in (name, title, body))
                or body in seen_text or evidence not in EVIDENCE):
            raise ValueError(f"Unverified or duplicate trophy note: {slug}")
        seen_text.add(body)
        source_url = EVIDENCE[evidence]
        # The existing ClaimSource renderer supports the written walkthrough.
        # Its video chapters remain linked from the corresponding sections there.
        if source_url.startswith("https://www.youtube.com/"):
            source_url = EVIDENCE["roadmap"]
        claim = {"name": "PowerPyx · Trophy walkthrough", "url": source_url,
                 "locus": title, "checked": PLATFORM["checked"], "status": "reported"}
        staged[slug] = {
            "key": "trophies", "slug": slug, "status": "community",
            "source": dict(PLATFORM), "checked": PLATFORM["checked"], "metrics": [],
            "sections": [{"title": title, "spoiler": True, "blocks": [
                {"t": "p", "text": "Platform trophy: " + name, "claim_source": dict(PLATFORM)},
                {"t": "p", "text": body, "claim_source": claim},
            ]}],
        }
    if set(staged) != SLUGS:
        raise ValueError("Incomplete reviewed hidden trophy cohort")
    pending = {}
    for slug, row in staged.items():
        key = "trophies/" + slug
        if key in dossiers and dossiers[key] != row:
            raise ValueError(f"Preserve existing trophy dossier: {key}")
        if key not in dossiers:
            pending[key] = row
    dossiers.update(pending)
    return set(pending)
