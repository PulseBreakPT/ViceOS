"""Read-only, source-specific GTA VI reconciliation for private, authorised snapshots.

No network calls, public exports, imported claims or automatic entity merges.
Source-specific field contracts prevent cross-game prices, technical model names,
and variants from being promoted into the editorial catalogue.
"""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
import io
import json
from pathlib import Path
import re
from data_intelligence import DataError, MAX_BYTES, MAX_ROWS, name_key, read_document, text

# Paths and headers inspected upstream. Only these explicitly scoped files are accepted.
# Source IDs match the existing source registry.
CONTRACTS = {
    "durtyfree:vehicles": ("vehicles.json", "json", "vehicles", "Name", None, "Hash", "technical"),
    "durtyfree:weapons": ("weapons.json", "json", "weapons", "Name", None, "Hash", "technical"),
    "durtyfree:animals": ("animalTunings.json", "json", "animals", "Name", None, "Hash", "technical"),
    "nothgm:vehicles": ("data/game/vehicles.tsv", "tsv", "vehicles", "display_name", "make", "model_hash", "technical_display"),
    "outlawdb:vehicles": ("data/gta-6/vehicles.csv", "csv", "vehicles", "name", "manufacturer", "slug", "wiki"),
    "outlawdb:characters": ("data/gta-6/characters.csv", "csv", "characters", "name", None, "slug", "wiki"),
    "outlawdb:weapons": ("data/gta-6/weapons.csv", "csv", "weapons", "name", "manufacturer", "slug", "wiki"),
    "outlawdb:animals": ("data/gta-6/wildlife.csv", "csv", "animals", "name", None, "slug", "wiki"),
    "outlawdb:businesses": ("data/gta-6/businesses.csv", "csv", "businesses", "name", None, "slug", "wiki"),
    "outlawdb:locations": ("data/gta-6/places.csv", "csv", "locations", "name", None, "slug", "wiki"),
    "spawn-atlas:vehicles": ("data/gta6_vehicle_performance.csv", "csv", "vehicles", "model", None, "model", "technical"),
    "vehicle-master:vehicles": ("vehicles.csv", "csv", "vehicles", "Model", "Manufacturer", "Model", "community"),
    "leonida-price:editions": ("gta6-price-index.csv", "csv", "editions", "country_code", "platform", "store_code", "regional_price"),
}
MAX_CELL = 12000
SHA = re.compile(r"[a-f0-9]{40}\Z")
# These are shared or potentially shared upstream evidence families, not independent votes.
FAMILIES = {"durtyfree": "game-files", "nothgm": "game-files",
            "spawn-atlas": "game-files", "outlawdb": "wiki",
            "vehicle-master": "community-compilation", "leonida-price": "store-listings"}


def read_rows(path, fmt):
    if fmt == "json":
        rows, digest = read_document(path)
    else:
        with Path(path).open("rb") as stream:
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise DataError("Source file too large")
        digest = sha256(raw).hexdigest()
        try:
            reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""),
                                    delimiter="\t" if fmt == "tsv" else ",", strict=True)
            headers = reader.fieldnames or []
            if not headers or len(headers) != len(set(headers)) or any(not h for h in headers):
                raise DataError("Duplicate or empty header")
            rows = []
            for row in reader:
                if None in row or any(v is None or len(v) > MAX_CELL for v in row.values()):
                    raise DataError("Invalid source row")
                rows.append(row)
                if len(rows) > MAX_ROWS:
                    raise DataError("Source row limit exceeded")
        except (UnicodeError, csv.Error) as err:
            raise DataError("Invalid delimited source file") from err
    if not isinstance(rows, list) or not rows or len(rows) > MAX_ROWS or any(not isinstance(r, dict) for r in rows):
        raise DataError("Invalid source row list")
    return rows, digest


def normalized(value):
    return name_key(value) if isinstance(value, str) and value.strip() else ""


def index_catalogue(entities):
    index = defaultdict(list)
    for entry in entities:
        category = entry["category"]
        names = {normalized(entry["name"])}
        if isinstance(entry.get("subtitle"), str) and category in {"vehicles", "weapons"}:
            names.add(normalized(entry["subtitle"] + " " + entry["name"]))
        for alias in entry.get("aliases", []) or []:
            if isinstance(alias, str):
                names.add(normalized(alias))
        for key in names - {""}:
            index[(category, key)].append(entry)
    return index


def catalogue_candidates(index, category, name, maker):
    candidates = index.get((category, normalized(name)), [])
    if not candidates and maker:
        candidates = index.get((category, normalized(maker + " " + name)), [])
    if maker and candidates:
        known = [r for r in candidates if normalized((r.get("facets") or {}).get("manufacturer"))]
        if known:
            candidates = [r for r in known if normalized(r["facets"]["manufacturer"]) == normalized(maker)]
            if not candidates:
                return "manufacturer_conflict", []
    return ("unique_name_candidate" if len(candidates) == 1 else
            "ambiguous_name" if candidates else "unmatched_name"), candidates


def audit_file(contract_id, path, revision, index, sources):
    if contract_id not in CONTRACTS or not isinstance(revision, str) or not SHA.fullmatch(revision):
        raise DataError("Unknown contract or invalid revision")
    source_id = contract_id.split(":")[0]
    source = sources.get(source_id)
    if not source:
        raise DataError("Missing source policy")
    expected, fmt, category, name_field, maker_field, id_field, mode = CONTRACTS[contract_id]
    rows, digest = read_rows(path, fmt)
    required = {name_field, id_field} | ({maker_field} if maker_field else set())
    counts = Counter()
    seen = set()
    for row in rows:
        if not required <= row.keys():
            raise DataError("Source schema drift")
        raw_id = row[id_field]
        if isinstance(raw_id, bool) or not isinstance(raw_id, (str, int)):
            raise DataError("Invalid source identifier")
        uid = text(str(raw_id), 500)
        if mode == "regional_price":
            uid = (uid, text(row[name_field]), text(row[maker_field]))
        elif source_id == "vehicle-master":
            uid = (normalized(row[maker_field]), normalized(str(raw_id)))
        if uid in seen:
            counts["duplicate_source_identifier"] += 1
            continue
        seen.add(uid)
        if mode == "regional_price":
            if not {"currency", "standard_price", "ultimate_price", "source_url"} <= row.keys():
                raise DataError("Price schema drift")
            counts["regional_price_review_only"] += 1
            continue
        if mode == "technical":
            counts["model_identifier_only"] += 1
            continue
        if contract_id == "outlawdb:animals" and row.get("kind") != "animal":
            counts["non_animal_excluded"] += 1
            continue
        if contract_id == "outlawdb:businesses" and row.get("kind") != "business":
            counts["non_business_excluded"] += 1
            continue
        if source_id == "outlawdb":
            # Never reuse price or location fields: these can refer to older GTA titles.
            if row.get("priceFrom") or row.get("alsoIn"):
                counts["cross_game_context_flag"] += 1
        name = row[name_field]
        if not isinstance(name, str) or not name.strip():
            counts["no_display_name"] += 1
            continue
        maker = row.get(maker_field) if maker_field else None
        if maker is not None and not isinstance(maker, str):
            raise DataError("Invalid manufacturer field")
        result, _ = catalogue_candidates(index, category, text(name), maker)
        counts[result] += 1
    return {"source": source_id, "upstream_path": expected, "supplied_revision": revision,
            "sha256": digest, "policy": source["policy"], "evidence_family": FAMILIES[source_id],
            "category": category, "rows": len(rows), "review_counts": dict(sorted(counts.items())),
            "revision_verified": False, "claims_imported": 0, "rows_published": 0}


def inventory(entities):
    categories = defaultdict(Counter)
    identities = defaultdict(list)
    for e in entities:
        c = categories[e["category"]]
        c["entities"] += 1
        c["source_reference"] += bool(e.get("source"))
        c["image_reference"] += bool(e.get("image"))
        c["editorial_record"] += bool(e.get("record"))
        identities[(e["category"], normalized(e["name"]))].append(e["slug"])
    return {"categories": {k: dict(v) for k, v in sorted(categories.items())},
            "same_name_groups_review_only": sum(len(v) > 1 for v in identities.values()),
            "entities": len(entities)}
