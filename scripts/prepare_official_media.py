#!/usr/bin/env python3
"""Build a local, responsive official media library from the verified original packs."""
import json
import re
import shutil
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "media" / "gtavi"
TARGET = ROOT / "frontend" / "public" / "static" / "official-gtavi"
INDEX = ROOT / "frontend" / "src" / "lib" / "officialMedia.generated.json"
PACKS = {"artwork-wallpapers": 146, "screenshots": 138, "ultimate-edition": 51,
         "vintage-vice-city": 12, "videos": 9}

def main():
    for pack, count in PACKS.items():
        files = [p for p in (SOURCE / pack).rglob("*") if p.is_file()]
        if len(files) != count:
            raise SystemExit(f"{pack}: expected {count}, found {len(files)}")
    if TARGET.exists():
        shutil.rmtree(TARGET)
    TARGET.mkdir(parents=True)
    index = {}
    for pack in PACKS:
        for path in sorted((SOURCE / pack).rglob("*")):
            if not path.is_file():
                continue
            key = path.stem.lower()
            if key in index:
                raise SystemExit(f"Duplicate media identifier: {key}")
            if not re.fullmatch(r"[a-z0-9_]+", key):
                raise SystemExit(f"Unexpected media identifier: {key}")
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
                    # Actual intrinsic widths, without upscaling or distorted aspect ratios.
                    widths = sorted({min(im.width, w) for w in (480, 960, 1600, 2560)})
                    for width in widths:
                        height = max(1, round(im.height * width / im.width))
                        variant = im.resize((width, height), Image.Resampling.LANCZOS)
                        name = f"{key}-{width}.webp"
                        variant.save(TARGET / name, "WEBP", quality=84, method=4)
                        item["variants"][str(width)] = name
            index[key] = item
    assert len(index) == sum(PACKS.values())
    INDEX.write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Prepared {len(index)} official assets, {sum(p.stat().st_size for p in TARGET.iterdir()) / 1024**2:.1f} MiB")

if __name__ == "__main__":
    main()
