"""Audit source files, generate a quality report or stage explicitly reviewed OGM additions."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
# Resolve the engine module under backend before importing the catalogue.
import data_intelligence as engine
import catalog


def publish_new_file(destination, data):
    destination = Path(destination).resolve()
    if destination.is_relative_to(ROOT) or destination.suffix != ".json":
        raise engine.DataError("Stage to a new .json file outside the repository")
    if destination.exists():
        raise engine.DataError("Staging output already exists")
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=destination.parent, delete=False) as handle:
        temp = Path(handle.name)
        try:
            json.dump(data, handle, ensure_ascii=False, allow_nan=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
            os.link(temp, destination)
        finally:
            temp.unlink(missing_ok=True)


def inventory(entities, pins):
    result = {"entities": len(entities), "pins": len(pins), "by_category": {}}
    for e in entities:
        row = result["by_category"].setdefault(e["category"], Counter())
        row["entities"] += 1
        row["with_source"] += bool(e.get("source"))
        row["with_image_reference"] += bool(e.get("image"))
        row["with_editorial_record"] += bool(e.get("record"))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-release", action="store_true", help="Return nonzero while standing static distribution blockers exist.")
    cmds = parser.add_subparsers(dest="command", required=True)
    audit = cmds.add_parser("audit", help="Compare source files; never import a GTA Town attachment.")
    audit.add_argument("inputs", nargs="*", type=Path)
    ogm = cmds.add_parser("ogm", help="Compare a pinned official OGM project export or stage reviewed rows.")
    ogm.add_argument("kind", choices=("locations", "places"))
    ogm.add_argument("input", type=Path)
    ogm.add_argument("--approve-id", action="append", default=[])
    ogm.add_argument("--output", type=Path)
    landmarks = cmds.add_parser("gtadb-review", help="Verify an editorial landmark plan against pinned GTADB evidence.")
    landmarks.add_argument("input", type=Path)
    landmarks.add_argument("review", type=Path)
    args = parser.parse_args()
    registry, _ = engine.read_document(ROOT / "backend/data/source_registry.json")
    engine.validate_registry(registry)
    entities, pins, _, _ = catalog.build()
    summary = {"release_blockers": registry["legacy_static_release_blockers"], "baseline": inventory(entities, pins)}
    if args.command == "audit":
        index = engine.PlaceIndex(pins)
        results = {}
        for file in args.inputs:
            kind = file.stem
            if kind not in engine.KINDS or kind in results:
                raise engine.DataError("Unexpected or repeated attachment type")
            incoming, digest = engine.read_document(file)
            if kind in engine.CORE:
                baseline = catalog.load(f"gtatown_{kind}.json")
                result = engine.compare_catalogue(incoming, baseline, kind)
                result["policy"] = "permission_required"
            else:
                result = engine.compare_compiled_map(incoming, index, kind)
                result["policy"] = "reference_only"
            result["sha256"] = digest
            results[kind] = result
        summary["files"] = results
        summary["rows_written"] = 0
    elif args.command == "gtadb-review":
        source = next(item for item in registry["sources"] if item["id"] == "gtadb")
        snapshot, digest = engine.read_document(args.input)
        if source["policy"] != "conditional" or digest != source.get("landmarks_sha256"):
            raise engine.DataError("GTADB snapshot not pinned in the registry")
        review, _ = engine.read_document(args.review)
        origin = f"{source['url']}/blob/{source['revision']}/map/data/6/landmarks.json"
        report = engine.verify_gtadb_review(snapshot, review, engine.PlaceIndex(pins), origin)
        summary.update({"landmark_review": report, "sha256": digest, "rows_written": 0})
    else:
        source = next(item for item in registry["sources"] if item["id"] == "open-gta-map")
        incoming, digest = engine.read_document(args.input)
        if source["policy"] != "reviewed_import" or source["sha256"][args.kind] != digest:
            raise engine.DataError("Snapshot is not a pinned, approved OGM input")
        baseline = catalog.load(f"ogm_{args.kind}.json")
        old, offers, counts, missing = engine.plan_ogm(incoming, baseline, pins, args.kind)
        summary.update({"sha256": digest, "revision": source["revision"], "results": counts,
                        "not_in_source": missing, "candidate_ids": sorted(offers), "rows_written": 0})
        if bool(args.approve_id) != bool(args.output):
            raise engine.DataError("Explicit item IDs and a fresh output path are both required")
        if args.output:
            approved = set(args.approve_id)
            if len(approved) != len(args.approve_id) or approved - offers.keys():
                raise engine.DataError("An approved ID is duplicated, already present or awaiting review")
            selected = [offers[i] for i in sorted(approved)]
            engine.assert_distinct_selection(old, selected, pins)
            allowed_kinds = {it["key"] for it in catalog.load("ogm_categories.json")["kinds"]}
            if any(it["kind"] not in allowed_kinds for it in selected):
                raise engine.DataError("Unrecognized map layer; manual review required")
            stage = {"source_id": source["id"], "source_revision": source["revision"], "checksum": digest,
                     "licence": source["licence"], "licence_url": source["licence_url"],
                     "attribution": source["attribution"], "changes": "Selected map coordinates, names and types only; no media or prose copied.",
                     "base_sha256": engine.read_document(ROOT / "backend" / "data" / f"ogm_{args.kind}.json")[1],
                     "kind": args.kind, "new_rows": selected}
            publish_new_file(args.output, stage)
            summary["rows_written"] = len(selected)
    print(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True))
    return 3 if args.check_release and summary["release_blockers"] else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (engine.DataError, OSError) as exc:
        sys.exit(f"Review blocked: {exc}")
