"""Validated, non-importing reconciliation of the GTA6 HQ character index."""

from functools import lru_cache
from pathlib import Path

from data_intelligence import DataError, identifier, read_document, text


@lru_cache(maxsize=1)
def review():
    path = Path(__file__).parent / "data" / "gta6hq_character_review.json"
    doc, digest = read_document(path)
    if doc.get("schema_version") != 1 or doc.get("source_id") != "gta6-hq-repo":
        raise DataError("Invalid GTA6 HQ review schema")
    if doc.get("rights_decision") != "reference_only" or doc.get("licence_file_found") is not False:
        raise DataError("GTA6 HQ review must remain reference-only without a licence")
    revision = doc.get("revision", "")
    if len(revision) != 40 or any(c not in "0123456789abcdef" for c in revision):
        raise DataError("Invalid pinned GTA6 HQ revision")

    dossiers = doc.get("dossiers", {})
    unresolved = dossiers.get("unresolved", [])
    if (not isinstance(unresolved, list) or len(unresolved) != len(set(unresolved)) or
            dossiers.get("matched_existing", 0) + len(unresolved) != dossiers.get("upstream_rows")):
        raise DataError("GTA6 HQ dossier reconciliation counts do not balance")
    for name in unresolved:
        text(name, 180)

    images = doc.get("character_images", {})
    aliases = images.get("canonical_alias_matches", {})
    unresolved_paths = images.get("unresolved_paths", [])
    if not isinstance(aliases, dict) or len(set(aliases.values())) != len(aliases):
        raise DataError("Duplicate GTA6 HQ image alias target")
    for source, target in aliases.items():
        identifier(source)
        identifier(target)
    for value in unresolved_paths:
        identifier(value)
    if (images.get("exact_slug_matches", 0) + len(aliases) + len(unresolved_paths) !=
            images.get("upstream_paths")):
        raise DataError("GTA6 HQ image reconciliation counts do not balance")
    if images.get("approved_for_import") != 0:
        raise DataError("Unlicensed GTA6 HQ media cannot be imported")
    return doc, digest


def audit(existing_character_slugs):
    doc, digest = review()
    slugs = set(existing_character_slugs)
    targets = set(doc["character_images"]["canonical_alias_matches"].values())
    missing_targets = sorted(targets - slugs)
    return {
        "source_id": doc["source_id"],
        "revision": doc["revision"],
        "review_sha256": digest,
        "dossier_rows_reviewed": doc["dossiers"]["upstream_rows"],
        "dossier_matches": doc["dossiers"]["matched_existing"],
        "dossier_unresolved": len(doc["dossiers"]["unresolved"]),
        "image_paths_reviewed": doc["character_images"]["upstream_paths"],
        "image_identity_matches": doc["character_images"]["exact_slug_matches"] + len(targets),
        "image_unresolved": len(doc["character_images"]["unresolved_paths"]),
        "missing_alias_targets": missing_targets,
        "claims_imported": 0,
        "images_imported": 0,
        "new_dossiers": 0,
        "blocked_reason": "No repository licence or record-level media rights were found.",
    }
