"""Measure legacy data exposure and build an isolated, editorial-only proof."""
from collections import Counter
import json
from pathlib import Path
import tempfile

from data_intelligence import CORE, DataError, index_rows, read_document

PREVIEW_SLUG = "venturas-blvd-elegy"
PRIMARY_SOURCE = "https://www.rockstargames.com/VI/gta-plus"


def legacy_index(data_directory):
    result = {}
    counts = {}
    for kind in sorted(CORE):
        doc, _ = read_document(data_directory / f"gtatown_{kind}.json")
        result[kind] = index_rows(doc.get("entries"), "slug")
        counts[kind] = len(result[kind])
    return result, counts


def payloads(node):
    """Walk JSON values iteratively, without interpreting strings as code."""
    stack = [node]
    while stack:
        item = stack.pop()
        if isinstance(item, dict):
            yield item
            stack.extend(item.values())
        elif isinstance(item, list):
            stack.extend(item)


def matched_rows(document, known):
    matched = set()
    for item in payloads(document):
        cat, slug = item.get("category"), item.get("slug")
        if not isinstance(cat, str) or not isinstance(slug, str):
            continue
        row = known.get(cat, {}).get(slug)
        if not row or item.get("name") != row["name"]:
            continue
        source = item.get("source")
        if isinstance(source, dict) and source.get("url") == row.get("url"):
            matched.add((cat, slug))
    return matched


def inspect_artifact(folder, known):
    folder = Path(folder).resolve()
    # Scan known generated-data surfaces separately from raw underlying media and bundles.
    paths = [f"catalog/{kind}.json" for kind in CORE]
    paths += ["catalog/brands.json", "search-index.json", "tiers/vehicles.json", "tiers/weapons.json",
              "collections.json", "meta.json", "answers.json", "records.json", "pages.json",
              "reports/entity-relations.json", "reports/route-manifest.json"]
    reports = {}
    absent = []
    unique = set()
    for name in sorted(paths):
        file = folder / name
        if not file.is_file():
            absent.append(name)
            continue
        if not file.resolve().is_relative_to(folder):
            raise DataError("Artifact symlink resolves outside the report root")
        doc, digest = read_document(file)
        matches = matched_rows(doc, known)
        unique.update(matches)
        row = {"source_matched_records": len(matches), "sha256": digest}
        if name == "collections.json":
            slugs = {s for group in doc.get("items", []) for s in group.get("slugs", []) if isinstance(s, str)}
            row["source_index_references"] = len(slugs.intersection(known["vehicles"]))
        elif name == "catalog/brands.json":
            row["source_credited_brand_rows"] = sum(
                isinstance(e.get("source"), dict) and e["source"].get("name") == "GTA Town" for e in doc
            )
        elif name == "records.json":
            row["separate_editorial_review"] = sum(f"{cat}/{slug}" in doc for cat, records in known.items() for slug in records)
        reports[name] = row
    return {"inspected_artifacts": reports, "absent_artifacts": absent, "unique_source_matched_records": len(unique),
            "coverage_limit": "Known JSON only; inline HTML, JavaScript, Git history and permissions require separate review."}


def original_editorial():
    """Manually reviewed original prose limited to one primary-source reward."""
    lead = "Annis’s Venturas BLVD Elegy is a widebody sports coupe tied to the GTA+ story benefit. The reward includes a garage in Crosstown and is available from Chapter 3."
    evidence = {"name": "Rockstar Games", "url": PRIMARY_SOURCE, "licence": "Primary source"}
    entity = {"category": "vehicles", "slug": PREVIEW_SLUG, "name": "Venturas BLVD Elegy", "subtitle": "Annis",
              "summary": lead, "editorial_summary": lead, "status": "official", "spoiler": False, "image": None,
              "tags": [], "facets": {"type": "Car", "manufacturer": "Annis", "edition": "GTA+"}, "stats": {},
              "fields": [], "extra": {}, "order": 0, "source": evidence, "record": True, "pin": 0,
              "search": "venturas blvd elegy annis gta+"}
    record = {"key": "vehicles", "slug": PREVIEW_SLUG, "name": entity["name"], "summary": lead, "status": "official",
              "source": evidence, "metrics": [], "gallery": [],
              "sections": [{"title": "The Chapter 3 reward", "blocks": [{"t": "p",
                  "text": "The two parts of the reward are the Annis and a place to keep it. Rockstar makes the claim available from Chapter 3. Check that the membership is active before looking for the Crosstown garage in a story save."}]}],
              "sources": [{"name": "Rockstar Games: GTA+ benefits in GTA VI", "url": PRIMARY_SOURCE}]}
    return entity, record


def preview_payloads():
    entity, record = original_editorial()
    path = "/garage/vehicles"
    note = "Local editorial preview · one independently sourced article. Not the full ViceOS catalogue."
    route = {"path": path, "title": "Vehicles", "blurb": note, "section": "garage", "template": "catalog",
             "entity": "vehicles", "status": "live", "count": 1, "theme": "teal", "detail": True}
    return {"catalog/vehicles.json": [entity], "search-index.json": [entity],
            "records.json": {f"vehicles/{PREVIEW_SLUG}": record},
            "meta.json": {"counts": {"vehicles": 1}, "pins": 0, "facets": {"vehicles": {}}, "kinds": []},
            "routes.json": {"routes": [route], "sections": [{"id": "garage", "label": "Editorial preview",
                       "hub": path, "theme": "teal", "routes": [path]}]},
            "pages.json": {}}


def stage_preview(destination, repo_root):
    dest = Path(destination).resolve()
    if dest.exists() or dest.is_relative_to(Path(repo_root).resolve()):
        raise DataError("Use a new preview folder outside the repository")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        staging = Path(temp) / "preview"
        for path, document in preview_payloads().items():
            f = staging / path
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps(document, ensure_ascii=False, allow_nan=False, sort_keys=True) + "\n", encoding="utf-8")
        staging.rename(dest)
