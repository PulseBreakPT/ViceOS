"""Exact-match GTA 6 Databank provenance for existing ViceOS dossiers."""
from collections import Counter, defaultdict
from pathlib import Path
import json

from open_dataset_editorial import add_source, norm, valid_url


DATA = Path(__file__).parent / "data" / "open_databank_review.json"
SOURCE = "https://gta6databank.com/api/v1"
DATASET = "https://gta6databank.com/api/v1/entities"
LICENCE = "https://creativecommons.org/licenses/by-sa/4.0/"
UPSTREAM_LICENCE = "CC BY-SA 3.0"
ATTRIBUTION = (
    "GTA 6 Databank, with data from the GTA Wiki (gta.fandom.com) and "
    "Wikipedia contributors, and gtadb.org and all contributors"
)
GROUPS = {
    "vehicles": "vehicles",
    "weapons": "weapons",
    "characters": "characters",
    "locations": "locations",
    "businesses": "businesses",
    "radio": "radio",
    "organizations": "gangs",
    "missions": "missions",
}
SPOILER_CATEGORIES = {"missions"}


def load():
    doc = json.loads(DATA.read_text(encoding="utf-8"))
    if (
        doc.get("schema_version") != 1
        or doc.get("source") != SOURCE
        or doc.get("dataset") != DATASET
        or doc.get("licence") != "CC BY-SA 4.0"
        or doc.get("licence_url") != LICENCE
        or doc.get("attribution") != ATTRIBUTION
        or doc.get("data_refreshed") != "2026-11-29"
    ):
        raise ValueError("Unexpected GTA 6 Databank source contract")
    rows = doc.get("rows")
    if not isinstance(rows, list) or len(rows) != 155:
        raise ValueError("Unexpected GTA 6 Databank reviewed row count")
    return doc


def overlay(records, base, document=None):
    doc = load() if document is None else document
    rows = doc.get("rows", [])
    by_id = {(e["category"], e["slug"]): e for e in base}
    names = defaultdict(set)
    for ident, entity in [*by_id.items(), *records.items()]:
        if norm(entity.get("name")):
            names[(ident[0], norm(entity["name"]))].add(ident)
    seen_ids, seen_targets = set(), set()
    counts = Counter()

    for row in rows:
        source_id = row.get("id")
        group = row.get("group")
        target_raw = row.get("target")
        if (
            not isinstance(source_id, str)
            or source_id in seen_ids
            or group not in GROUPS
            or not isinstance(target_raw, list)
            or len(target_raw) != 2
        ):
            raise ValueError("Duplicate or malformed GTA 6 Databank identity")
        target = tuple(target_raw)
        if target in seen_targets or target[0] != GROUPS[group]:
            raise ValueError("Duplicate or mismatched GTA 6 Databank target")
        seen_ids.add(source_id)
        seen_targets.add(target)

        source_url, entry_url = row.get("sourceUrl"), row.get("url")
        if (
            row.get("sourceName") != "GTA Wiki"
            or row.get("sourceLicense") != UPSTREAM_LICENCE
            or not all(valid_url(url) for url in (source_url, entry_url))
            or not isinstance(row.get("sourceTitle"), str)
            or not row["sourceTitle"].strip()
            or not isinstance(row.get("updated"), str)
        ):
            raise ValueError("Missing record-level GTA 6 Databank provenance")

        entity = by_id.get(target)
        if entity is None or names[(target[0], norm(row.get("name")))] != {target}:
            counts["identity_drift"] += 1
            continue

        rec = records.get(target)
        if rec is None:
            rec = records[target] = {
                "key": target[0],
                "slug": target[1],
                "name": entity["name"],
                "summary": None,
                "status": entity.get("status", "community"),
                "source": entity.get("source") or {
                    "name": "ViceOS",
                    "url": "https://github.com/PulseBreakPT/ViceOS",
                },
                "sections": [],
                "metrics": [],
                "sources": [],
            }

        add_source(rec, "GTA 6 Databank (CC BY-SA 4.0)", entry_url, LICENCE)
        add_source(rec, f"{row['sourceName']} · {row['sourceTitle']}", source_url)
        add_source(rec, "GTA 6 Databank licence", LICENCE)

        title = "GTA 6 Databank · record evidence"
        if not any(section.get("title") == title for section in rec["sections"]):
            status = "Confirmed by the source" if row.get("confirmed") is True else "Reported by the source"
            rec["sections"].append({
                "title": title,
                "spoiler": target[0] in SPOILER_CATEGORIES or bool(entity.get("spoiler")),
                "blocks": [
                    {"t": "p", "text": "Independent catalogue cross-reference. ViceOS keeps its existing game facts unchanged and records only this source's classification and upstream provenance."},
                    {"t": "facts", "items": [
                        ["Source classification", status],
                        ["Upstream article", row["sourceTitle"]],
                        ["Source record updated", row["updated"]],
                    ]},
                ],
            })

        refs = rec.setdefault("open_dataset_references", [])
        marker = ("gta6-databank", group, source_id)
        known = {(r.get("provider"), r.get("dataset"), r.get("id")) for r in refs}
        if marker not in known:
            refs.append({
                "provider": marker[0],
                "dataset": marker[1],
                "id": marker[2],
                "licence": LICENCE,
                "source": entry_url,
                "upstream_source": source_url,
            })
            counts["linked_dossiers"] += 1
            counts[group] += 1

    counts["reviewed_rows"] = len(rows)
    return dict(counts)
