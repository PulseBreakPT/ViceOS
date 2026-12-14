"""Generate version-owned dossier shards for a static preview. No network."""
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path


def compact(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def prepare(out):
    data = (out / "records.json").read_bytes()
    version = hashlib.sha256(data).hexdigest()
    records = json.loads(data)
    categories = defaultdict(dict)
    for key, row in records.items():
        category, sep, slug = key.partition("/")
        if not (sep and slug and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", category)):
            raise ValueError(f"Unexpected record key: {key}")
        if (row.get("key"), row.get("slug")) != (category, slug):
            raise ValueError(f"Record identity mismatch: {key}")
        categories[category][key] = row
    if sum(map(len, categories.values())) != len(records):
        raise ValueError("Record shard coverage mismatch")
    shard_dir = out / "record-shards" / version
    shard_dir.mkdir(parents=True)
    for category, rows in sorted(categories.items()):
        (shard_dir / f"part-{category}.json").write_bytes(compact({
            "version": version, "category": category, "records": rows
        }))
    return {"version": version, "categories": sorted(categories)}


if __name__ == "__main__":
    print(compact(prepare(Path(sys.argv[1]))).decode())
