"""Fail a promotion if a reviewed display-only preview loses public content.

The two directories are local, ephemeral release-review inputs, each with
routes.json, pages.json and a list of effective catalogue rows. For the
candidate, provide --candidate-index from the runtime projection; never
commit the provider exports or publish audit input files. This is a parity
check, not a licence determination or replacement for the existing gate.
"""
from collections import Counter
import argparse
import json
from pathlib import Path


def route_ids(routes):
    items=routes["routes"]
    result={row["path"] for row in items}
    if not result or len(result)!=len(items):
        raise ValueError("Empty route manifest or duplicate paths")
    return result


def identities(rows):
    if not isinstance(rows,list) or not rows:
        raise ValueError("Empty or invalid catalogue index")
    result={(row["category"],row["slug"]) for row in rows}
    if len(result)!=len(rows):
        raise ValueError("Duplicate catalogue identities")
    return result


def populated(page):
    return bool(page.get("records") or any(s.get("body") for s in page.get("sections",[])))


def compare(live_routes,candidate_routes,live_pages,candidate_pages,live_index,candidate_index):
    before, after=route_ids(live_routes),route_ids(candidate_routes)
    a,b=identities(live_index),identities(candidate_index)
    missing_pages=sorted(path for path in before&after if populated(live_pages.get(path,{})) and not populated(candidate_pages.get(path,{})))
    missing_rows=sorted(a-b)
    added_rows=sorted(b-a)
    out={"baseline_routes":len(before),"candidate_routes":len(after),
         "baseline_entities":len(a),"candidate_entities":len(b),
         "missing_routes":sorted(before-after),"new_routes":sorted(after-before),
         "empty_previous_pages":missing_pages,
         "missing_entities_by_category":dict(Counter(cat for cat,_ in missing_rows)),
         "new_entities_by_category":dict(Counter(cat for cat,_ in added_rows)),
         "missing_entity_ids":[f"{cat}/{slug}" for cat,slug in missing_rows]}
    out["can_promote_without_known_parity_loss"]=not any((out["missing_routes"],missing_pages,missing_rows))
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public",type=Path,required=True,help="Directory holding the current public manifests, collected locally")
    parser.add_argument("--candidate",type=Path,required=True,help="Candidate artifact data directory")
    parser.add_argument("--candidate-index",type=Path,required=True,help="Local ephemeral index of effective runtime identities")
    args=parser.parse_args()
    def read(p):return json.loads(p.read_text(encoding="utf-8"))
    gate=compare(read(args.public/"routes.json"),read(args.candidate/"routes.json"),read(args.public/"pages.json"),read(args.candidate/"pages.json"),read(args.public/"search-index.json"),read(args.candidate_index))
    print(json.dumps(gate,ensure_ascii=False,indent=2))
    return 0 if gate["can_promote_without_known_parity_loss"] else 3


if __name__=="__main__":
    raise SystemExit(main())
