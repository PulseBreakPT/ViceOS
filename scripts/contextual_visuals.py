"""Generate purpose-bound editorial excerpts. The bulk archive gate is separate."""
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "media/gtavi"
MANIFEST = ROOT / "docs/contextual-visual-decisions.json"
REGISTER = ROOT / "docs/media-publication-register.json"
ASSIGNMENTS = ROOT / "frontend/src/lib/contextualVisuals.generated.json"
TARGET = ROOT / "frontend/public/static/contextual-visuals"

RECORD = re.compile(r"(characters|locations|vehicles|shops|clothing|animals|weapons)/[a-z0-9][a-z0-9-]*$")
ASSET = re.compile(r"[a-z0-9_]+$")
CROPPED_MAX = 450_000
IMAGE_WIDTH = 720

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def eligible():
    inventory = read(REGISTER)["assets"]
    manifest = read(MANIFEST)
    if manifest["version"] != 1:
        raise SystemExit("Unsupported contextual media manifest")
    placements = set()
    originals = set()
    result = []
    for item in manifest["uses"]:
        key, record, route, rect = (item[k] for k in ("original", "record", "route", "crop"))
        if not isinstance(key, str) or not ASSET.fullmatch(key) or not RECORD.fullmatch(record):
            raise SystemExit("Invalid image or record identifier")
        category, slug = record.split("/", 1)
        route_prefix = {"characters":"/more/characters/", "locations":"/locations/", "vehicles":"/garage/vehicles/",
                        "shops":"/shops/", "clothing":"/style/stores/", "animals":"/wildlife/", "weapons":"/garage/weapons/"}[category]
        if route != route_prefix + slug or route in placements or key in originals:
            raise SystemExit(f"Duplicate or invalid contextual placement: {record}")
        placements.add(route)
        originals.add(key)
        entry = inventory.get(key)
        if not entry or entry["pack"] == "videos":
            raise SystemExit(f"Unknown or non-still original: {key}")
        origin = urlsplit(item["source"])
        if (origin.scheme != "https" or origin.netloc != "www.rockstargames.com" or not origin.path.startswith("/VI/")
                or origin.query or origin.fragment):
            raise SystemExit(f"Not an exact publisher URL: {key}")
        if (item.get("basis"), item.get("credit"), item.get("scope")) != (
                "CDADC-75-2-h-76", "Rockstar Games", "single-editorial-placement"):
            raise SystemExit(f"Invalid basis, credit, or scope: {key}")
        if len(rect) != 4 or any(type(n) is not int or not 0 <= n <= 1000 for n in rect):
            raise SystemExit(f"Invalid excerpt crop: {key}")
        l, t, r, b = rect
        if not (l < r and t < b and (r-l)*(b-t) <= CROPPED_MAX):
            raise SystemExit(f"Excerpt must be proportionate: {key}")
        if any(not isinstance(item.get(f), str) or not item[f].strip() for f in ("title", "analysis", "alt", "caption", "case_reason")):
            raise SystemExit(f"Missing contextual analysis, credit or rationale: {key}")
        raw_path = SOURCE / entry["path"]
        path = raw_path.resolve()
        if not path.is_relative_to(SOURCE.resolve()) or raw_path.is_symlink() or path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
            raise SystemExit(f"Invalid source path: {key}")
        raw = path.read_bytes()
        oid = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw, usedforsecurity=False).hexdigest()
        if oid != entry["git_blob"]:
            raise SystemExit(f"Archive source changed since review: {key}")
        result.append((item, path))
    return result

def render(uses):
    from PIL import Image, ImageOps
    import shutil
    if TARGET.exists():
        shutil.rmtree(TARGET)
    TARGET.mkdir(parents=True)
    index = {}
    for item, path in uses:
        with Image.open(path) as raw:
            im = ImageOps.exif_transpose(raw).convert("RGB")
            w, h = im.size
            box = tuple(round(n * d / 1000) for n, d in zip(item["crop"], (w, h, w, h)))
            im = im.crop(box)
            im.thumbnail((IMAGE_WIDTH, 460), Image.Resampling.LANCZOS)
            file = item["original"] + ".webp"
            im.save(TARGET / file, "WEBP", quality=86, method=5)
            index[item["route"]] = {k: item[k] for k in ("record","title","analysis","alt","caption","source","credit")} | {
                "file": file, "width": im.width, "height": im.height,
                "sha256": hashlib.sha256((TARGET / file).read_bytes()).hexdigest()}
    ASSIGNMENTS.write_text(json.dumps(index, ensure_ascii=False, separators=(",",":"))+"\n", encoding="utf-8")

def verify(uses, target=TARGET):
    expected = {item["route"]: item for item, _ in uses}
    index = read(ASSIGNMENTS)
    if set(expected) != set(index):
        raise SystemExit("Build lost or leaked a contextual placement")
    names = set()
    for route, v in index.items():
        item = expected[route]
        if any(v[k] != item[k] for k in ("record","title","analysis","alt","caption","source","credit")):
            raise SystemExit(f"Incorrect contextual attribution or scope: {route}")
        f = item["original"] + ".webp"
        if v["file"] != f or v["width"] > IMAGE_WIDTH or v["height"] > 460:
            raise SystemExit(f"Unexpected excerpt derivative: {route}")
        if not (target / f).is_file() or hashlib.sha256((target / f).read_bytes()).hexdigest() != v["sha256"]:
            raise SystemExit(f"Missing or modified excerpt derivative: {route}")
        names.add(f)
    if names != ({p.name for p in target.iterdir()} if target.is_dir() else set()):
        raise SystemExit("Unexpected extra files in contextual media")
    print(f"Verified {len(uses)} contextual stills at {len(index)} exact detail routes.")
