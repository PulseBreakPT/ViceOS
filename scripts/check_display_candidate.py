"""Reject known restricted data in a display-only data directory.

This verifies the files offered by the new exporter. It does not replace
legacy policy, source-by-source review, or inspection of the frontend bundle.
"""
import argparse
import json
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from catalog import GT_FILES
from release_scope import legacy_index, matched_rows, payloads

_RAW = {"vehicles", "weapons", "missions", "trophies", "cheats", "challenges"}


def normalize(text):
    return " ".join(re.findall(r"\w+", unicodedata.normalize("NFKC", text).casefold()))


def strings(value):
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, str):
            yield item
        elif isinstance(item, dict):
            stack.extend(item.values())
        elif isinstance(item, list):
            stack.extend(item)


def fingerprints(legacy):
    keys = ("summary", "description", "effect", "requirement", "unlock")
    return {normal for rows in legacy.values() for row in rows.values()
            for field in keys if isinstance(value := row.get(field), str)
            and len(normal := normalize(value)) >= 78}


def violations(document, legacy, text_fingerprints):
    hits = set()
    if matched_rows(document, legacy):
        hits.add("legacy catalogue identity and source")
    for item in payloads(document):
        # A renamed raw export or a payload with the attribution stripped
        # must not escape detection via filename or origin metadata alone.
        if ("entries" in item and isinstance(item["entries"], list) and
                any(isinstance(row, dict) and {"url", "slug", "name"} <= row.keys()
                    for row in item["entries"])):
            hits.add("raw dataset shape")
        if "url" in item and "slug" in item:
            if any(item.get("url") == rows[item["slug"]].get("url")
                   for rows in legacy.values() if isinstance(item["slug"], str) and item["slug"] in rows):
                hits.add("raw legacy record")
        if item.get("licence") == "Data: GTA Town" and any(k in item for k in ("summary", "extra", "facets", "stats")):
            hits.add("credited standalone data")
    if any(normalize(text) in text_fingerprints for text in strings(document) if len(text) >= 78):
        hits.add("verbatim legacy text fingerprint")
    return sorted(hits)


def check(folder, legacy):
    folder = folder.resolve(strict=True)
    metadata = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    if metadata.get("catalogueDistribution") != "gtatown-display-only-v1":
        raise ValueError("Missing display-only marker")
    required = {"meta.json", "official.json", "routes.json", "pages.json", "records.json", "search-index.json",
                "map/geometry.json", "map/pins.json", "map/details.json", *{f"catalog/{key}.json" for key in GT_FILES}}
    for path in required:
        if not (folder / path).is_file():
            raise ValueError(f"Missing candidate file: {path}")
    prohibited = {f"{cat}.json" for cat in _RAW} | {f"gtatown_{cat}.json" for cat in _RAW}
    texts = fingerprints(legacy)
    checked = 0
    findings = {}
    for path in sorted(folder.rglob("*")):
        name = path.relative_to(folder).as_posix()
        if path.is_symlink():
            findings[name] = ["symlink"]
        elif path.is_file():
            if path.suffix != ".json" or path.stat().st_size > 32 * 1024 * 1024:
                findings[name] = ["unexpected type or size in data directory"]
                continue
            if (path.name in prohibited and path.parent != folder / "catalog") or name.startswith("tiers/"):
                findings[name] = ["legacy distribution surface"]
                continue
            doc = json.loads(path.read_text(encoding="utf-8"))
            checked += 1
            issues = violations(doc, legacy, texts)
            if issues:
                findings[name] = issues
    return {"inspected_json_files": checked, "known_legacy_findings": findings,
            "passed": not findings, "scope": "Known legacy data files and fingerprints; not a new rights determination."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    known, _ = legacy_index(ROOT / "backend" / "data")
    result = check(args.folder, known)
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
