"""Attach exact-match CC0 evidence without replacing existing game claims."""
import json
from pathlib import Path
from collections import defaultdict
from open_dataset_editorial import norm, add_source, valid_url

DATA = Path(__file__).parent / "data" / "open_github_awesome_review.json"
LICENSE = "https://creativecommons.org/publicdomain/zero/1.0/"

def overlay(records, base, document=None):
    doc = json.loads(DATA.read_text(encoding="utf-8")) if document is None else document
    if doc["licence"] != "CC0-1.0" or doc["licence_url"] != LICENSE:
        raise ValueError("Unexpected source licence")
    by_id = {(e["category"], e["slug"]): e for e in base}
    names = defaultdict(set)
    for ident, e in [*by_id.items(), *records.items()]:
        if norm(e.get("name")):
            names[(ident[0], norm(e["name"]))].add(ident)
    seen = set()
    linked = 0
    for row in doc["rows"]:
        ident = (row["category"], row["slug"])
        if ident in seen or row["category"] not in {"missions", "cheats"}:
            raise ValueError("Duplicate or unexpected source identity")
        seen.add(ident)
        if names[(ident[0], norm(row["name"]))] != {ident} or ident not in by_id:
            continue
        if not row["source_urls"] or not all(valid_url(u) for u in row["source_urls"]):
            raise ValueError("Invalid source URL")
        e = by_id[ident]
        rec = records.get(ident)
        if rec is None:
            continue
        source = doc["source"].rsplit("/data", 1)[0].replace("/tree/", "/blob/") + "/data/" + row["source_file"]
        add_source(rec, "Awesome GTA 6 (CC0; community cross-reference)", source, LICENSE)
        for url in row["source_urls"]:
            add_source(rec, "Reported source from Awesome GTA 6", url)
        refs = rec.setdefault("open_dataset_references", [])
        if not any(r["provider"] == "awesome-gta-6" and r["dataset"] == row["category"] and r["id"] == row["slug"] for r in refs):
            refs.append({"provider":"awesome-gta-6","dataset":row["category"],"id":row["slug"],"licence":LICENSE,"source":source})
            linked += 1
    return linked
