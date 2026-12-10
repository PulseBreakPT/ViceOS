#!/usr/bin/env python3
"""Read-only QA report of the prepared release data. No provider data is exported."""
import argparse
import json
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def audit(data):
    routes = read(data / "routes.json")["routes"]
    assignments = read(ROOT / "frontend/src/lib/pageBannerAssignments.json")
    paths = {r["path"] for r in routes}
    errors = []
    if len(paths) != len(routes):
        errors.append("Duplicate registered paths")
    if paths != set(assignments):
        errors.append("Banner assignment coverage mismatch")
    if len(set(assignments.values())) != len(assignments):
        errors.append("Duplicate assigned image")
    for route in routes:
        if not route.get("title") or not route.get("template"):
            errors.append("Incomplete route: " + route["path"])
        if route.get("parent") and route["parent"] not in paths:
            errors.append("Missing parent: " + route["path"])
        if any(c not in paths for c in route.get("children", [])):
            errors.append("Missing child: " + route["path"])
    coverage = {}
    seen = set()
    for file in sorted((data / "catalog").glob("*.json")):
        rows = read(file)
        if not isinstance(rows, list):
            errors.append("Unexpected catalogue format: " + file.stem)
            continue
        stats = Counter(entries=len(rows))
        for row in rows:
            key = (row.get("category"), row.get("slug"))
            if not all(key) or key in seen:
                errors.append("Invalid or duplicate catalogue identity: " + str(key))
            seen.add(key)
            for field in ("summary", "image", "source"):
                if not row.get(field):
                    stats["missing_" + field] += 1
        coverage[file.stem] = dict(stats)
    return {"passed":not errors,"registered_routes":len(routes),"banner_assignments":len(assignments),
            "local_catalogue_entries":len(seen),"local_catalogue_coverage":coverage,"errors":errors,
            "note":"Local release candidate only; missing fields are reported, not invented or treated as complete. Live provider entries are not persisted by this audit."}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data",type=Path)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    report=audit(args.data)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="local_catalogue_coverage"},indent=2))
    if not report["passed"]:
        sys.exit(1)
if __name__=="__main__":
    main()
