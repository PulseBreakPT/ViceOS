#!/usr/bin/env python3
"""Read-only discovery and audit. A filename match is a lead, never approval.
Run on the isolated display candidate; never write upstream data into public assets.
"""
import argparse
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
import json
import os
import re
import unicodedata
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "xpbeats00-sudo/gta6-hq": {
        "images/vehicles/": ("vehicles",), "images/weapons/": ("weapons",),
        "images/characters/": ("characters",), "images/wildlife/": ("animals",),
        "images/businesses/": ("businesses", "shops", "properties"),
        "images/locations/": ("locations", "landmarks"),
        "images/collectibles/": ("collectibles",), "images/missions/": ("missions",),
        "images/achievements/": ("trophies", "achievements"),
        "images/activities/": ("activities",), "images/clothing/": ("clothing", "outfits"),
        "images/radio/": ("radio",),
    },
    "darpanarora82/gta6-tracker": {
        "src/assets/img/characters/": ("characters",), "src/assets/img/places/": ("locations", "landmarks"),
        "src/assets/img/vehicles/": ("vehicles",), "src/assets/img/weapons/": ("weapons",),
    },
    "fbritoferreira/gta6": {"public/screenshots/": ("landmarks", "locations", "businesses", "shops", "properties", "collectibles", "activities")},
}
STILL = re.compile(r"\.(?:jpg|jpeg|png|webp)$", re.I)
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]*$")
def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def normalize(value):
    s = unicodedata.normalize("NFKD", str(value or "").lower())
    return re.sub(r"[^a-z0-9]+", "-", "".join(c for c in s if not unicodedata.combining(c))).strip("-")

def src_of(value):
    return value if isinstance(value, str) else value.get("src") if isinstance(value, dict) else None

def media_refs(row, record):
    extra = row.get("extra") or {}
    return [s for s in map(src_of, [row.get("image"), record.get("image"),
        *(extra.get("images") or []), *(record.get("gallery") or []),
        *(record.get("configuration_gallery") or [])]) if s]

def asset_key(src):
    for prefix in ("viceos-card:", "viceos-official:", "viceos-banner:"):
        if src.startswith(prefix):
            return src[len(prefix):], prefix
    u = urlsplit(src)
    if u.hostname not in (None, "www.rockstargames.com", "rockstargames.com", "media-rockstargames-com.akamaized.net"):
        return None, None
    if not re.match(r"^/VI/(?:_next/static/media/|downloads/)", u.path, re.I):
        return None, None
    if not STILL.search(u.path):
        return None, None
    return PurePosixPath(u.path).name.split(".")[0].lower(), "official-url"

def prepared_still(key, mode, index, static):
    item = index.get(key, {})
    if not item or item.get("video") or not item.get("variants"):
        return False
    if mode == "viceos-card:":
        if not item.get("cardMedia"): return False
    elif mode == "viceos-banner:":
        return False
    elif item.get("bannerRoute") or item.get("cardMedia"):
        return False
    return all(isinstance(name, str) and PurePosixPath(name).name == name
               and (static / "official-gtavi" / name).is_file()
               and (static / "official-gtavi" / name).stat().st_size
               for name in item["variants"].values())

def inventory(repo):
    # The API is a discovery source, not a licence or verification of image content.
    headers = {"Accept":"application/vnd.github+json","User-Agent":"ViceOS-image-discovery"}
    token = os.environ.get("GITHUB_TOKEN")
    if token: headers["Authorization"] = "Bearer " + token
    def get(path):
        with urlopen(Request("https://api.github.com/repos/" + repo + path, headers=headers), timeout=60) as response:
            return json.load(response)
    branch = get("")["default_branch"]
    commit = get("/commits/" + quote(branch, safe=""))["sha"]
    tree = get("/git/trees/" + commit + "?recursive=1")
    if tree.get("truncated"):
        raise ValueError("Incomplete source tree")
    return commit, tree["tree"]

def index_inventory(repo, revision, tree):
    lookup = defaultdict(list)
    for entry in tree:
        path = entry.get("path", "")
        if entry.get("type") != "blob" or not STILL.search(path):
            continue
        groups = next((groups for prefix, groups in SOURCES[repo].items() if path.startswith(prefix)), ())
        if not groups: continue
        name = normalize(PurePosixPath(path).stem)
        if not name: continue
        # Exact filename only; never strip variant/year/number suffixes by guesswork.
        for category in groups:
            lookup[(category, name)].append({"repo":repo,"revision":revision,"path":path,
                "blob_sha":entry.get("sha"), "source_url":"https://github.com/" + repo + "/blob/" + revision + "/" + quote(path, safe="/"),
                "status":"pending_visual_identity_and_reuse_review"})
    return lookup

def audit(data, index, cards, static, leads):
    dossiers = load(data / "records.json")
    rows = {}
    for path in sorted((data / "catalog").glob("*.json")):
        for row in load(path):
            key = (row.get("category"), row.get("slug"))
            if all(isinstance(x,str) and SLUG.fullmatch(x) for x in key):
                rows[key] = row
    for route in load(data / "routes.json")["routes"]:
        if not route.get("detail") or not route.get("rkey"): continue
        page = load(data / "pages.json").get(route["path"], {})
        for row in page.get("records", []):
            key = (route["rkey"], row.get("slug") or normalize(row.get("name")))
            if all(isinstance(x,str) and SLUG.fullmatch(x) for x in key):
                rows.setdefault(key, row)
    for identity, record in dossiers.items():
        key = tuple(identity.split("/",1))
        if len(key)==2 and all(SLUG.fullmatch(x) for x in key) and not record.get("media_only"):
            rows.setdefault(key, record)
    coverage = defaultdict(Counter)
    pending = []
    used = defaultdict(set)
    for (category, slug), row in sorted(rows.items()):
        record = dossiers.get(category + "/" + slug, {})
        stats = coverage[category]
        stats["total"] += 1
        if row.get("spoiler") or row.get("masked") or record.get("spoiler"):
            stats["spoiler_separate"] += 1
            continue
        refs = media_refs(row, record)
        card = cards.get("entities", {}).get(category, {}).get(slug)
        if card: refs.append("viceos-card:" + card)
        # Exact prepared card assets are reusable on the same record; never a category banner.
        valid = set()
        for src in refs:
            key, mode = asset_key(src)
            if prepared_still(key, mode, index, static):
                valid.add(key)
        if valid:
            stats["prepared_still_reference"] += 1
            for key in valid: used[key].add(category + "/" + slug)
            continue
        stats["missing_prepared_still"] += 1
        if refs: stats["unresolved_reference"] += 1
        candidates = []
        # Slug is the stable identity. Display name is a second lead, not authorization.
        names = {slug, normalize(row.get("name") or record.get("name"))} - {""}
        seen = set()
        for name in sorted(names):
            for lead in leads.get((category, name), []):
                key = (lead["repo"], lead["path"])
                if key not in seen:
                    seen.add(key)
                    candidates.append({**lead, "matched_name":name, "match_basis":"exact_filename"})
        if candidates: stats["with_discovery_lead"] += 1
        pending.append({"category":category,"slug":slug,"name":row.get("name") or record.get("name"),
                        "unresolved_references":len(set(refs)), "candidates":candidates})
    return {"scope":"local candidate catalogue and dossiers; excludes live-provider-only rows",
            "metric":"prepared still reference, not browser-rendered or visually reverified coverage",
            "coverage":{k:dict(v) for k,v in sorted(coverage.items())},
            "pending":pending,
            "shared_prepared_assets":{k:sorted(v) for k,v in sorted(used.items()) if len(v)>1}}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--discover", action="store_true")
    args = parser.parse_args()
    leads = defaultdict(list)
    sources = {}
    if args.discover:
        for repo in SOURCES:
            try:
                revision, tree = inventory(repo)
                result = index_inventory(repo, revision, tree)
                for k, values in result.items(): leads[k].extend(values)
                sources[repo] = {"revision":revision,"indexed_paths":len({v["path"] for group in result.values() for v in group})}
            except (OSError, ValueError, KeyError) as exc:
                sources[repo] = {"error":str(exc)}
    lib = ROOT / "frontend/src/lib"
    report = audit(args.data, load(lib / "officialMedia.generated.json"),
                   load(lib / "cardMediaAssignments.json"), ROOT / "frontend/public/static", leads)
    report["discovery_sources"] = sources
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"coverage":report["coverage"],"discovery_sources":sources}, ensure_ascii=False, indent=2))
if __name__ == "__main__":
    main()
