"""Inspect generated JSON or stage a private, editorial-only export."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from data_intelligence import DataError
from release_scope import inspect_artifact, legacy_index, stage_preview

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact", type=Path, required=True, help="Local copy of generated data, never an upload target.")
    parser.add_argument("--preview", type=Path, help="Optional fresh local folder for the curated one-article proof.")
    args = parser.parse_args()
    known, raw_counts = legacy_index(ROOT / "backend" / "data")
    result = {"raw_snapshot_rows": raw_counts, "artifact": inspect_artifact(args.artifact, known)}
    if args.preview:
        stage_preview(args.preview, ROOT)
        result["proof"] = inspect_artifact(args.preview, known)
        result["proof"]["editorial_profiles"] = 1
        result["proof"]["omitted_features"] = ["map", "tiers", "compare", "collections", "progress catalogues", "full navigation"]
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    try:
        main()
    except (DataError, OSError) as exc:
        sys.exit(f"Review blocked: {exc}")
