#!/usr/bin/env python3
"""Build once per original asset tree; verify the explicit route assignments on every build."""
import argparse
import hashlib
import json
import os
import re
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "media" / "gtavi"
TARGET = ROOT / "frontend" / "public" / "static" / "official-gtavi"
INDEX = ROOT / "frontend" / "src" / "lib" / "officialMedia.generated.json"
REGISTER = ROOT / "docs" / "media-publication-register.json"
ASSIGNMENTS = INDEX.with_name("pageBannerAssignments.json")
PACKS = {"artwork-wallpapers": 146, "screenshots": 138, "ultimate-edition": 51,
         "vintage-vice-city": 12, "videos": 9}

def sources():
    files = []
    keys = set()
    for pack, count in PACKS.items():
        paths = sorted(p for p in (SOURCE / pack).rglob("*") if p.is_file())
        if len(paths) != count:
            raise SystemExit(f"{pack}: expected {count}, found {len(paths)}")
        for path in paths:
            key = path.stem.lower()
            if key in keys or not re.fullmatch(r"[a-z0-9_]+", key):
                raise SystemExit(f"Duplicate or invalid media identifier: {key}")
            keys.add(key)
            files.append((pack, path))
    return files

def review_inventory(files):
    doc = json.loads(REGISTER.read_text(encoding="utf-8"))
    by_asset = doc["assets"]
    by_key = {p.stem.lower(): (pack, p) for pack, p in files}
    if set(by_asset) != set(by_key):
        raise SystemExit("Media inventory changed; update the per-file publication register before release")
    selected = []
    for key, (pack, path) in by_key.items():
        row = by_asset[key]
        if row["path"] != path.relative_to(SOURCE).as_posix() or row["pack"] != pack:
            raise SystemExit(f"Media path mismatch: {key}")
        raw = path.read_bytes()
        oid = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw, usedforsecurity=False).hexdigest()
        if row["git_blob"] != oid:
            raise SystemExit(f"Media bytes changed since review: {key}")
        if row["status"] == "published_on_valid_basis":
            if row.get("basis_type") not in {"licence", "permission", "documented_exception"} or not all(row.get(k) for k in ("basis", "evidence", "credit", "reviewed_on")) or row.get("scope") != "site-wide self-hosting and responsive derivatives":
                raise SystemExit(f"Incomplete or narrower media decision: {key}")
            selected.append((pack, path))
        elif row["status"] != "pending":
            raise SystemExit(f"Unknown media review status: {key}")
    return selected

 
def review_banners(files, published):
    """Allow a separately documented header placement without archive clearance."""
    assignments = json.loads(ASSIGNMENTS.read_text(encoding="utf-8"))
    rows = json.loads(REGISTER.read_text(encoding="utf-8"))["assets"]
    full = {p.stem.lower() for _, p in published}
    selected, routes = [], {}
    for pack, path in files:
        key = path.stem.lower()
        decision = rows[key].get("banner_review", {})
        status = decision.get("status", "pending")
        if status == "pending":
            continue
        if status != "published_on_valid_basis":
            raise SystemExit(f"Unknown banner review status: {key}")
        route = decision.get("route")
        if assignments.get(route) != key or path.suffix.lower() == ".mp4":
            raise SystemExit(f"Invalid reviewed banner assignment: {key}")
        if decision.get("basis_type") not in {"licence", "permission", "documented_exception"} or not all(decision.get(k) for k in ("basis", "evidence", "credit", "reviewed_on")) or decision.get("scope") != "assigned page header and responsive derivatives":
            raise SystemExit(f"Incomplete banner review: {key}")
        if key not in full:
            selected.append((pack, path))
            routes[key] = route
    return selected, routes


def convert(job):
    from PIL import Image, ImageOps
    pack, path = job
    key = path.stem.lower()
    rel = path.relative_to(SOURCE)
    group = rel.parts[-2].replace("_", " ") if len(rel.parts) > 2 else pack
    item = {"key": key, "pack": pack, "group": group,
            "title": path.stem.replace("_", " "), "variants": {}}
    if path.suffix.lower() == ".mp4":
        name = key + ".mp4"
        shutil.copyfile(path, TARGET / name)
        item["video"] = name
    else:
        with Image.open(path) as original:
            im = ImageOps.exif_transpose(original).convert("RGB")
            item["width"], item["height"] = im.size
            for width in sorted({min(im.width, w) for w in (480, 960, 1600)}):
                height = max(1, round(im.height * width / im.width))
                variant = im.resize((width, height), Image.Resampling.LANCZOS)
                name = f"{key}-{width}.webp"
                variant.save(TARGET / name, "WEBP", quality=83, method=2)
                item["variants"][str(width)] = name
    return key, item

def validate_routes(keys):
    sys.path.insert(0, str(ROOT / "backend"))
    from sitemap import ROUTES
    assignments = json.loads(ASSIGNMENTS.read_text())
    registered = {r["path"] for r in ROUTES}
    missing = registered - assignments.keys()
    extra = assignments.keys() - registered
    if missing or extra:
        raise SystemExit(f"Banner route coverage: missing={sorted(missing)}, extra={sorted(extra)}")
    if len(set(assignments.values())) != len(assignments):
        raise SystemExit("Duplicate banner image across registered pages")
    # Reject alternate dimensions, logo treatments or printable versions of the same art.
    canonical = [re.sub(r"_(?:with_logos?|printable|landscape|portrait|square|phone(?:_[ab])?|tablet|ultrawide)(?=_|$)", "", k) for k in assignments.values()]
    if len(set(canonical)) != len(canonical):
        raise SystemExit("Duplicate artwork family across registered pages")
    unknown = set(assignments.values()) - keys
    if unknown:
        raise SystemExit(f"Unknown banner assets: {sorted(unknown)}")
    if any(k.endswith("_video_clip") or k == "gtavi_official_cover_art_landscape" for k in assignments.values()):
        raise SystemExit("Banner must be a still image")
    print(f"Verified {len(registered)} registered page banners; zero duplicate artwork families.")

def verify(files, target=TARGET, banner_routes=None):
    banner_routes = banner_routes or {}
    keys = {p.stem.lower() for _, p in files}
    index = json.loads(INDEX.read_text())
    if set(index) != keys:
        raise SystemExit("Media index does not match the source inventory")
    expected = set()
    for key, item in index.items():
        if item.get("bannerRoute") != banner_routes.get(key):
            raise SystemExit(f"Incorrect banner scope in media index: {key}")
        names = [item["video"]] if item.get("video") else list(item["variants"].values())
        if not names or any(Path(name).name != name or not (target / name).is_file() or not (target / name).stat().st_size for name in names):
            raise SystemExit(f"Missing or empty media output: {key}")
        expected.update(names)
    actual = {p.name for p in target.iterdir()} if target.is_dir() else set()
    if actual != expected:
        raise SystemExit("Unexpected files in the release media directory")
    print(f"Verified {len(index)} reviewed official assets.")

def main():
    import contextual_visuals

    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--check-build", type=Path)
    args = parser.parse_args()
    files = sources()
    validate_routes({p.stem.lower() for _, p in files})
    source_count = len(files)
    published = review_inventory(files)
    banners, banner_routes = review_banners(files, published)
    files = published + banners
    print(f"{source_count - len(files)} archive assets held out of the public output; {len(banners)} scoped banners.")
    excerpts = contextual_visuals.eligible()
    if args.check_build:
        contextual_visuals.verify(excerpts, args.check_build / "static" / "contextual-visuals")
        verify(files, args.check_build / "static" / "official-gtavi", banner_routes)
        return
    if not args.verify_only:
        contextual_visuals.render(excerpts)
        if TARGET.exists():
            shutil.rmtree(TARGET)
        TARGET.mkdir(parents=True)
        workers = min(4, max(1, os.cpu_count() or 1))
        with ThreadPoolExecutor(max_workers=workers) as pool:
            index = dict(pool.map(convert, files))
        for key, route in banner_routes.items():
            index[key]["bannerRoute"] = route
        INDEX.write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        print(f"Prepared {len(index)} official assets, {sum(p.stat().st_size for p in TARGET.iterdir()) / 1024**2:.1f} MiB")
    verify(files, banner_routes=banner_routes)
    contextual_visuals.verify(excerpts)

if __name__ == "__main__":
    main()
