"""Measure legacy data exposure and build an isolated, editorial-only proof."""
from collections import Counter
import json
from pathlib import Path
import tempfile

from data_intelligence import CORE, DataError, index_rows, read_document
from editorial_evidence import generate, load_review

PREVIEW_SLUG = "venturas-blvd-elegy"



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
    """Return one reviewed profile for the legacy release-scope smoke test."""
    entities, dossiers, _ = generate(load_review())
    return entities[PREVIEW_SLUG], dossiers[PREVIEW_SLUG]


def preview_payloads():
    entities, records, _ = generate(load_review())
    path = "/garage/vehicles"
    note = "Local editorial preview · independently sourced articles. Not the full ViceOS catalogue."
    route = {"path": path, "title": "Vehicles", "blurb": note, "section": "garage", "template": "catalog",
             "entity": "vehicles", "status": "live", "count": len(entities), "theme": "teal", "detail": True}
    rows = list(entities.values())
    facets = {k: dict(Counter(e["facets"][k] for e in rows)) for k in ("type", "manufacturer", "edition")}
    return {"catalog/vehicles.json": rows, "search-index.json": rows,
            "records.json": {f"vehicles/{slug}": dossier for slug, dossier in records.items()},
            "meta.json": {"counts": {"vehicles": len(entities)}, "pins": 0, "facets": {"vehicles": facets}, "kinds": []},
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
