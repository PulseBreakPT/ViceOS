"""Export public, read-only ViceOS data for static hosting (no DB or network)."""
import json
import sys
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
import catalog
import records
import sitemap

out = ROOT / "frontend" / "public" / "data"
out.mkdir(parents=True, exist_ok=True)

def write(name, data):
    path = out / (name + ".json")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False), encoding="utf-8")

ents, pins, meta, off = catalog.build()
source_paths = set(catalog.load("source_sitemap.json")["paths"])
manifest = sitemap.build(ents, source_paths)
recs = records.load()
write("meta", meta)
write("official", off)
write("routes", sitemap.light(manifest))
write("coverage", sitemap.coverage(manifest, source_paths, rows=False))
write("heists", {"items": sitemap.heists(pins, meta["kinds"]), "source": catalog.SRC_OGM})
write("answers", {"items": sitemap.answers(ents, pins, off, meta)})
write("map/geometry", catalog.load("map_geometry.json"))
index = {k["key"]: i for i, k in enumerate(meta["kinds"])}
write("map/pins", {"kinds": meta["kinds"], "pins": [[p["id"], index[p["kind"]], p["x"], p["y"], p["name"]] for p in pins if p["kind"] in index]})
# Full pin records in one file, fetched only when a marker is selected.
write("map/details", {p["id"]: p for p in pins})
cats = defaultdict(list)
for e in ents:
    cats[e["category"]].append(e)
for cat, items in cats.items():
    write("catalog/" + cat, items)
write("search-index", [{k: v for k, v in e.items() if k not in ("extra", "fields")} for e in ents])
write("records", {f"{k}/{s}": r for (k, s), r in recs.items()})
pages = {}
for rt in manifest["routes"]:
    doc = sitemap.load_page(rt)
    doc.pop("record_template", None)
    if rt.get("rkey"):
        doc["records"] = [*doc.get("records", []), *[records.card(r) for (k, _), r in recs.items() if k == rt["rkey"]]]
    pages[rt["path"]] = doc
write("pages", pages)
groups = {}
for e in cats["vehicles"]:
    cls = e["facets"].get("class")
    if not cls:
        continue
    g = groups.setdefault(cls, {"name": cls, "slug": catalog.slugify(cls), "standout": 0, "slugs": []})
    g["slugs"].append(e["slug"])
    g["standout"] += e["facets"].get("kind") == "Standout"
write("collections", {"items": sorted(groups.values(), key=lambda g: g["name"])})
for cat, stats, groupkey in [("vehicles", ["overall", "speed", "acceleration", "handling", "offroad", "strength"], "type"), ("weapons", ["overall", "damage", "fire_rate", "accuracy", "range"], "class")]:
    groups = sorted({e["facets"][groupkey] for e in cats[cat] if e["facets"].get(groupkey)})
    write("tiers/" + cat, {stat: {"all": sitemap.tiers(ents, cat, stat, None, groupkey), "groups": {g: sitemap.tiers(ents, cat, stat, g, groupkey) for g in groups}} for stat in stats})
for name, data in {"route-manifest": manifest, "navigation-tree": sitemap.nav_tree(manifest), "entity-relations": sitemap.relations(ents), "route-coverage": sitemap.coverage(manifest, source_paths), "source-sitemap": {"reference": f"{sitemap.SRC}/sitemap-index.xml", "paths": sorted(source_paths)}}.items():
    write("reports/" + name, data)
assert (out / "routes.json").stat().st_size > 100
assert len(ents) and len(pins) and pages.get("/")
print(f"Exported {len(ents)} catalogue entities, {len(pins)} pins, {len(pages)} routes, {len(recs)} records.")
