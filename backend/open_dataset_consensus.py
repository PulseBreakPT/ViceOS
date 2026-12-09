"""Create new sheets only when two reviewed open datasets agree on identity.

This is deliberately narrower than the normal overlays: it never guesses from a
technical identifier, coordinates, partial names or a single provider.  It also
does not claim that the providers are independent primary evidence; the sheet
is labelled as community consensus and retains both dataset references.
"""
from collections import defaultdict

from open_dataset_editorial import (
    ATLAS,
    ATLAS_FIELDS,
    ATLAS_LICENCE,
    GANG,
    GANG_FIELDS,
    GANG_LICENCE,
    add_source,
    facts,
    norm,
    rows_from_disk,
)


CATEGORY = {"stores": "shops", "songs": "radio"}
PROVIDERS = {"gta6gang", "atlas"}
# New identities are only enabled for categories whose reviewed snapshots use
# stable catalogue identities. Branches, map pins, missions and spoiler-heavy
# progress data still require a human decision.
NEW_ENTITY_CATEGORIES = {"animals"}


def _slug(row):
    value = row.get("slug") or row.get("id")
    return value if isinstance(value, str) and value else None


def _existing_identities(base, records):
    identities = set()
    slugs = set()
    for (category, slug), rec in records.items():
        slugs.add((category, slug))
        for value in [rec.get("name"), *(rec.get("aliases") or [])]:
            if norm(value):
                identities.add((category, norm(value)))
    for entry in base:
        category, slug = entry["category"], entry["slug"]
        slugs.add((category, slug))
        for value in [entry.get("name"), *(entry.get("aliases") or [])]:
            if norm(value):
                identities.add((category, norm(value)))
    return identities, slugs


def _source(provider):
    if provider == "gta6gang":
        return "GTA6Gang (CC BY 4.0)", GANG, GANG_LICENCE
    return "GTA Atlas (CC BY-SA 4.0)", ATLAS, ATLAS_LICENCE


def _row_urls(provider, row):
    if provider == "gta6gang":
        return [row.get("page"), row.get("source_url")]
    return list(row.get("sources") or [])


def overlay(records, base, datasets=None):
    """Add conservatively reconciled records and return deterministic counters."""
    grouped = defaultdict(list)
    for provider, kind, rows in (rows_from_disk() if datasets is None else datasets):
        category = CATEGORY.get(kind, kind)
        if category not in NEW_ENTITY_CATEGORIES:
            continue
        for row in rows:
            name, slug = row.get("name"), _slug(row)
            if isinstance(name, str) and name.strip() and slug:
                grouped[(category, norm(name))].append((provider, kind, slug, name, row))

    identities, slugs = _existing_identities(base, records)
    created = blocked_existing = blocked_disagreement = 0
    for (category, name_key), rows in sorted(grouped.items()):
        providers = {row[0] for row in rows}
        if providers != PROVIDERS:
            continue
        canonical_slugs = {row[2] for row in rows}
        canonical_names = {norm(row[3]) for row in rows}
        if len(canonical_slugs) != 1 or canonical_names != {name_key}:
            blocked_disagreement += 1
            continue
        slug = next(iter(canonical_slugs))
        key = (category, slug)
        if (category, name_key) in identities or key in slugs:
            blocked_existing += 1
            continue

        display_name = next(row[3] for row in rows if row[0] == "atlas")
        primary = {
            "name": "Reviewed open-data consensus",
            "url": ATLAS,
            "status": "community",
            "checked": "2026-12-09",
        }
        rec = {
            "key": category,
            "slug": slug,
            "name": display_name,
            "summary": f"{display_name} is listed under the same identity by two attributed GTA VI open-data catalogues.",
            "status": "community",
            "source": primary,
            "sources": [],
            "metrics": [],
            "sections": [],
            "open_dataset_references": [],
            "entity": {"subtitle": "Open-data consensus", "facets": {"type": "Wildlife"}},
        }
        for provider in sorted(PROVIDERS):
            label, url, licence = _source(provider)
            add_source(rec, label, url, licence)
            add_source(rec, label + " licence", licence)
            provider_rows = [item for item in rows if item[0] == provider]
            values = []
            for _, kind, source_id, _, row in provider_rows:
                field_map = (GANG_FIELDS if provider == "gta6gang" else ATLAS_FIELDS).get(kind, {})
                values.extend(facts(row, field_map))
                for source_url in _row_urls(provider, row):
                    add_source(rec, label + " original reference", source_url)
                rec["open_dataset_references"].append({
                    "provider": provider,
                    "dataset": kind,
                    "id": source_id,
                    "licence": licence,
                    "source": url,
                })
            unique_values = []
            for item in values:
                if item not in unique_values:
                    unique_values.append(item)
            blocks = [{
                "t": "p",
                "text": "Attributed community dataset evidence. Matching identities justify this catalogue sheet; they do not prove every source assertion or a precise spawn location.",
            }]
            if unique_values:
                blocks.append({"t": "facts", "items": unique_values})
            rec["sections"].append({"title": label, "spoiler": False, "blocks": blocks})

        records[key] = rec
        identities.add((category, name_key))
        slugs.add(key)
        created += 1
    return {
        "consensus_candidates": sum(
            {row[0] for row in rows} == PROVIDERS for rows in grouped.values()
        ),
        "created": created,
        "blocked_existing": blocked_existing,
        "blocked_disagreement": blocked_disagreement,
    }
