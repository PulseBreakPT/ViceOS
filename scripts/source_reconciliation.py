"""Audit explicitly authorised local source snapshots without modifying ViceOS."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
import catalog
from data_intelligence import DataError, read_document, validate_registry
from source_reconciliation import CONTRACTS, audit_file, index_catalogue, inventory

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", action="append", nargs=3, metavar=("CONTRACT", "REVISION", "FILE"),
                        default=[], help="Private local file, with upstream commit recorded by the operator")
    parser.add_argument("--list-contracts", action="store_true")
    args = parser.parse_args()
    if args.list_contracts:
        print(json.dumps({k: v[0] for k, v in CONTRACTS.items()}, indent=2))
        return 0
    registry, _ = read_document(ROOT / "backend/data/source_registry.json")
    validate_registry(registry)
    sources = {s["id"]: s for s in registry["sources"]}
    entities, pins, _, _ = catalog.build()
    index = index_catalogue(entities)
    report = {"baseline": inventory(entities), "pins": len(pins),
              "release_blockers": registry["legacy_static_release_blockers"],
              "sources": [], "failed_contracts": [], "rows_published": 0}
    seen = set()
    for contract, revision, filename in args.input:
        try:
            path = Path(filename).resolve()
            if path.is_relative_to(ROOT) or contract in seen:
                raise DataError("Use a unique contract and a private file outside the repository")
            seen.add(contract)
            report["sources"].append(audit_file(contract, path, revision, index, sources))
        except (DataError, OSError, TypeError, ValueError):
            # Do not log external values, credentials, or file contents.
            report["failed_contracts"].append({"contract": contract if contract in CONTRACTS else "unknown",
                                               "status": "rejected"})
    print(json.dumps(report, indent=2, allow_nan=False, sort_keys=True))
    return int(bool(report["failed_contracts"]))

if __name__ == "__main__":
    raise SystemExit(main())
