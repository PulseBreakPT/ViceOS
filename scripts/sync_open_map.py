"""Fetch one immutable upstream revision; produce an additive, reviewable overlay."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import sys
import unicodedata
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from open_map_sync import FIELDS, LEGACY, apply, valid_row

UPSTREAM = "fbritoferreira/gta6"
DATA = ROOT / "backend/data"
TARGET = DATA / "open_map_sync.json"

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def fetch(url):
    headers = {"User-Agent": "ViceOS Open Map Sync", "Accept": "application/json"}
    if url.startswith("https://api.github.com/") and os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urlopen(Request(url, headers=headers), timeout=45) as response:
        payload = response.read(20_000_001)
    if len(payload) > 20_000_000:
        raise ValueError("Upstream payload exceeds limit")
    return json.loads(payload)

def norm(s):
    return " ".join(unicodedata.normalize("NFKC", s).lower().split())

def near(a, b):
    return math.hypot(a["x"] - b["x"], a["y"] - b["y"]) <= 0.15

def plan(base, upstream, revision, previous=None):
    kinds = {row["key"] for row in upstream["categories"]["kinds"]}
    legacy_kinds = {row["key"] for row in base["categories"]["kinds"]}
    if len(kinds) != len(upstream["categories"]["kinds"]):
        raise ValueError("Duplicate upstream category")
    all_rows = upstream["locations"] + upstream["places"]
    if any(not valid_row(row, kinds) for row in all_rows):
        raise ValueError("Invalid upstream pin schema")
    if len({row["id"] for row in all_rows}) != len(all_rows):
        raise ValueError("Duplicate upstream pin ID")
    # Keep previously accepted pins even if the upstream removes or renames them.
    previous = previous or {"schema": 1, "locations": [], "places": [], "patches": {}, "aliases": {}}
    current = apply(base, previous)
    old = {row["id"]: row for key in ("locations", "places") for row in current[key]}
    fresh = {row["id"]: row for row in all_rows}
    if len(fresh) < len(old) * 0.8:
        raise ValueError("Unexpected upstream shrinkage; review required")
    retired = [row for id_, row in old.items() if id_ not in fresh]
    out = {"schema": 1, "source_revision": revision,
           "locations": list(previous["locations"]), "places": list(previous["places"]),
           "patches": dict(previous["patches"]), "aliases": dict(previous["aliases"]),
           "review": [], "missing": sorted(row["id"] for row in retired),
           "category_changes": sorted(kinds - legacy_kinds),
           "counts": {"upstream_locations": len(upstream["locations"]),
                      "upstream_places": len(upstream["places"]),
                      "upstream_categories": len(kinds)}}
    for key in ("locations", "places"):
        for row in upstream[key]:
            id_ = row["id"]
            if id_ in old:
                before = old[id_]
                if row.get("edition") and not before.get("edition"):
                    out["patches"][id_] = {"edition": row["edition"]}
                continue
            if id_ in out["aliases"]:
                continue
            exact = [v for v in old.values() if norm(v["name"]) == norm(row["name"]) and near(v, row)]
            nearby_retired = [v for v in retired if near(v, row)]
            explicit = row.get("same_as")
            if explicit in old:
                out["aliases"][id_] = explicit
                continue
            if len(exact) == 1:
                out["aliases"][id_] = exact[0]["id"]
                continue
            if exact or nearby_retired or explicit:
                out["review"].append({"id": id_, "candidates": list(dict.fromkeys(v["id"] for v in exact + nearby_retired))})
                continue
            candidate = {k: v for k, v in row.items() if k in FIELDS}
            if key == "locations" and candidate["kind"] in LEGACY:
                candidate["type"] = LEGACY[candidate["kind"]]
                candidate["kind"] = "other"
            if candidate["kind"] not in legacy_kinds:
                out["review"].append({"id": id_, "candidates": [], "reason": "new kind"})
                continue
            # Flight layers have a separately reviewed inventory and stable progress IDs.
            # Hold new identities for editorial review instead of expanding that inventory.
            if candidate["kind"] in {"basejump", "knife", "parachute"}:
                out["review"].append({"id": id_, "candidates": [], "reason": "flight inventory review"})
                continue
            out[key].append(candidate)
            old[id_] = candidate
    apply(base, out)
    return out

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    base = {key: read(DATA / f"ogm_{key}.json") for key in ("locations", "places", "categories")}
    revision = fetch(f"https://api.github.com/repos/{UPSTREAM}/branches/main")["commit"]["sha"]
    if not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise ValueError("Invalid upstream revision")
    upstream = {key: fetch(f"https://raw.githubusercontent.com/{UPSTREAM}/{revision}/public/data/{key}.json")
                for key in base}
    previous = read(TARGET) if TARGET.exists() else None
    # The immutable revision has already been processed.
    if previous and previous["source_revision"] == revision:
        print("Open Map already synchronized:", revision)
        return
    result = plan(base, upstream, revision, previous)
    print(json.dumps({k: len(result[k]) for k in ("locations", "places", "patches", "aliases", "review", "missing")}))
    if args.write:
        temp = TARGET.with_suffix(".tmp")
        temp.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temp.replace(TARGET)

if __name__ == "__main__":
    main()
