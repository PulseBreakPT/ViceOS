"""Merge English character articles, sourced screenshots and canonical relations.

Unknown portraits stay unknown. Never reuse another character's image or infer biography
from a credited actor. The official snapshot remains authoritative for official artwork.
"""
import json
from pathlib import Path

DATA = Path(__file__).parent / "data" / "character_editorial.json"
from character_cast_evidence import CREDITS, reviewed_cast_source
POWER = "https://www.powerpyx.com/gta-6-all-characters/"
BASE = "https://www.gtabase.com/gta-6/characters"
OPS = "https://gta6ops.com/story/characters/"

def paragraph(title, text, spoiler=False):
    return {"title": title, "blocks": [{"t": "p", "text": text}], "spoiler": spoiler}

def reviewed_source(url, locus):
    return {"name": "PowerPyx", "url": url, "locus": locus, "checked": "2026-12-09", "status": "reported", "scope": "Original editorial summary of a community gameplay guide."}

def enrich(out):
    data = json.loads(DATA.read_text(encoding="utf-8"))
    official = {x["slug"]: x for x in json.loads((DATA.parent / "official.json").read_text(encoding="utf-8"))["characters"]}
    for index, (slug, entry) in enumerate(data.items()):
        key = ("characters", slug)
        rec = out.get(key)
        new = rec is None
        if new:
            src = {"name": "Rockstar Games credits" if entry["role"] == "Credited role" else "Community character references",
                   "url": entry["source"], "licence": "Reference"}
            rec = {"key": "characters", "slug": slug, "name": entry["name"],
                   "kicker": entry["role"], "status": "community", "checked": "2026-12-09",
                   "source": src, "summary": entry["biography"] or "Named performance role; individual story details are not yet documented.",
                   "metrics": [], "sections": [], "sources": []}
            out[key] = rec
        rec["kicker"] = entry["role"]
        if entry["biography"]:
            rec["summary"] = entry["biography"]
        sections = []
        if entry["biography"]:
            sections.append(paragraph("Biography", entry["biography"]))
        else:
            sections.append(paragraph("Documentation status", "The role is listed in the character references or performance credits. A reliable individual biography is not yet available; identity, appearance and personal history must not be inferred from a name alone."))
        if entry["story"]:
            section = paragraph("Role in the story", entry["story"], spoiler=slug not in official)
            if entry.get("story_source"):
                section["blocks"][0]["claim_source"] = reviewed_source(entry["story_source"], "Character story appearance")
            sections.append(section)
        if entry.get("biography_source") and sections[0]["title"] == "Biography":
            sections[0]["blocks"][0]["claim_source"] = reviewed_source(entry["biography_source"], "Character introduction")
        if entry.get("reviewed_relations"):
            sections.append({"title": "Documented character connections", "spoiler": True, "blocks": [{"t": "list", "items": [
                {"title": data[edge["target"]]["name"], "ref": ["characters", edge["target"]], "claim_source": reviewed_source(edge["source"], "Character relationship")}
                for edge in entry["reviewed_relations"]]}]})
        if entry["analysis"]:
            sections.append(paragraph("Editorial analysis", entry["analysis"], spoiler=slug not in official))
        if entry["actor"]:
            credit = paragraph("Cast credit", "Credited performer: " + entry["actor"] + ".")
            if evidence := reviewed_cast_source(slug, entry["actor"]):
                credit["blocks"][0]["claim_source"] = evidence
            sections.append(credit)
        if slug == "cecilia-richardson":
            credit = paragraph("Cast credits", "Rockstar credits Jennifer Jiles for the real Cecilia Richardson and Leah Loftin for the fake portrayal. These are separate performance credits.", spoiler=True)
            credit["blocks"][0]["claim_source"] = {
                "name": "Rockstar Games credits", "url": CREDITS,
                "locus": "Cast / Full Cast / Cecilia Richardson (Real and Fake)",
                "checked": "2026-12-09", "status": "official",
            }
            sections.append(credit)
        prior_titles = {s["title"] for s in sections}
        sections.extend(s for s in rec.get("sections", []) if s["title"] not in prior_titles)
        rec["sections"] = sections
        sources = rec.setdefault("sources", [])
        for name, url in [("Character reference", entry["source"]), ("Rockstar Games credits", CREDITS), ("GTA Base", BASE), ("GTA6Ops", OPS)]:
            if not any(s["url"] == url for s in sources):
                sources.append({"name": name, "url": url})
        for url in sorted({entry.get("story_source"), entry.get("biography_source")} - {None}):
            if not any(s["url"] == url for s in sources):
                sources.append({"name": "PowerPyx: individual character guide", "url": url})
        entity = rec.setdefault("entity", {})
        entity.setdefault("subtitle", entry["role"])
        entity.setdefault("order", 100 + index)
        entity.setdefault("spoiler", slug not in official and slug not in {"bae-luxe", "roxy-rashad"})
        entity.setdefault("facets", {})["role"] = entry["role"]
        extra = entity.setdefault("extra", {})
        extra["relations"] = [{"slug": target, "name": data[target]["name"]} for target in entry["relations"] if target in data and target != slug]
        extra["actor"] = entry["actor"]
        image = entry["image"]
        if slug in official:
            entity["image"] = official[slug]["images"][0]["src"]
            extra["images"] = official[slug]["images"]
            extra["portrait_source"] = {"name": "Rockstar Games", "url": official[slug]["source"], "credit": "Rockstar Games official artwork"}
        elif image:
            entity["image"] = image["src"]
            extra["images"] = [{"src": image["src"], "alt": image["alt"]}]
            extra["portrait_source"] = {"name": image["credit"], "url": image["source"], "credit": image["credit"]}
        extra["portrait_status"] = "sourced" if entity.get("image") else "missing"
        if image and not any(s["url"] == image["source"] for s in sources):
            sources.append({"name": "Image source: " + image["credit"], "url": image["source"]})
    # Audit pre-existing records which have not yet received an expanded article.
    for (category, slug), rec in out.items():
        if category != "characters":
            continue
        entity = rec.setdefault("entity", {})
        extra = entity.setdefault("extra", {})
        if slug in official:
            entity.setdefault("image", official[slug]["images"][0]["src"])
        extra.setdefault("portrait_status", "sourced" if entity.get("image") else "missing")
