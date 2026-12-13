"""Read-only operational intelligence; no editorial content is imported."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
REPO = os.environ.get("GITHUB_REPOSITORY", "PulseBreakPT/ViceOS")
SITE = "https://pulsebreakpt.github.io/ViceOS/"
SOURCES = {"rockstar": "https://www.rockstargames.com/VI/",
           "newswire": "https://www.rockstargames.com/newswire",
           "gta-town": "https://gtatown.com/creators/data"}

def api(path):
    return json.loads(subprocess.check_output(
        ["gh", "api", "repos/" + REPO + path], text=True, timeout=30))

def probe(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ViceOS-health/1.0"})
        with urllib.request.urlopen(req, timeout=15) as res:
            data = res.read(2_000_000)
            return {"status": res.status, "etag": res.headers.get("ETag"),
                    "last_modified": res.headers.get("Last-Modified"),
                    "sample_sha256": hashlib.sha256(data).hexdigest()}
    except (OSError, ValueError) as exc:
        return {"error": str(exc)}

def classify(pr):
    if pr.get("draft"):
        return "draft"
    if pr.get("mergeable_state") in ("dirty", "behind"):
        return pr["mergeable_state"]
    return "review-and-ci"

def source_freshness(registry, today):
    rows = []
    for source in registry.get("sources", []):
        try:
            age = (today - dt.date.fromisoformat(source["checked"])).days
        except (KeyError, ValueError, TypeError):
            age = None
        rows.append({"id": source.get("id"), "policy": source.get("policy"),
                     "days_since_review": age,
                     "review_due": age is None or age >= 30})
    return rows

def compare_probes(previous, current):
    return [name for name, result in current.items()
            if result.get("sample_sha256") and previous.get(name, {}).get("sample_sha256")
            and result["sample_sha256"] != previous[name]["sample_sha256"]]

def report(previous):
    repo = api("")
    prs = api("/pulls?state=open&per_page=100")
    runs = api("/actions/runs?per_page=50")["workflow_runs"]
    registry = json.loads((ROOT / "backend/data/source_registry.json").read_text())
    source = {name: probe(url) for name, url in SOURCES.items()}
    site = probe(SITE)
    details = []
    for pr in prs[:20]:
        p = api("/pulls/" + str(pr["number"]))
        details.append({"number": p["number"], "head": p["head"]["sha"],
                        "state": classify(p), "mergeable": p.get("mergeable"),
                        "branch": p["head"]["ref"], "labels": [x["name"] for x in p["labels"]]})
    return {"generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
            "repository": REPO, "size_kib": repo.get("size"),
            "auto_merge_enabled": repo.get("allow_auto_merge"),
            "delete_branch_on_merge": repo.get("delete_branch_on_merge"),
            "main_sha": api("/branches/main")["commit"]["sha"],
            "open_pr_count_returned": len(prs), "prs_sample": details,
            "recent_runs": [{"id": x["id"], "name": x["name"], "status": x["status"],
                             "conclusion": x["conclusion"], "attempt": x.get("run_attempt")}
                            for x in runs],
            "site": site, "sources": source,
            "source_change_leads": compare_probes(previous.get("sources", {}), source),
            "source_reviews": source_freshness(registry, dt.date.today())}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    prior = json.loads(args.previous.read_text()) if args.previous and args.previous.exists() else {}
    result = report(prior)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a") as f:
            f.write("## ViceOS operational report\n")
            f.write("- Main: " + result["main_sha"] + "\n")
            f.write("- Open PRs (first page): " + str(result["open_pr_count_returned"]) + "\n")
            f.write("- Production: " + str(result["site"].get("status", "unreachable")) + "\n")
            f.write("- Source change leads: " + str(len(result["source_change_leads"])) + "\n")
            f.write("- Sources due for review: " + str(sum(x["review_due"] for x in result["source_reviews"])) + "\n")
            f.write("Source changes are leads only, not verified editorial facts.\n")

if __name__ == "__main__":
    main()
