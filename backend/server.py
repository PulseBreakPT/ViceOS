import asyncio
import hashlib
import json
import logging
import os
import random
import re
from contextlib import asynccontextmanager, suppress
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Literal
from uuid import uuid4

import requests
from dotenv import load_dotenv
from fastapi import APIRouter, FastAPI, HTTPException, Query, Request, Response
from fastapi.middleware.gzip import GZipMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field
from pymongo import ASCENDING, IndexModel, ReplaceOne
from starlette.middleware.cors import CORSMiddleware

import catalog
import records
import sitemap
from site_intelligence import contextual_facets, search_relevance

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / ".env")
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("companion")

client = AsyncIOMotorClient(os.environ["MONGO_URL"])
db = client[os.environ["DB_NAME"]]

INDEXES = {
    "entities": [IndexModel([("category", ASCENDING), ("slug", ASCENDING)], name="category_slug", unique=True),
                 IndexModel([("category", ASCENDING), ("order", ASCENDING), ("name", ASCENDING)], name="category_order_name")],
    "pins": [IndexModel([("id", ASCENDING)], name="id", unique=True), IndexModel([("kind", ASCENDING)], name="kind")],
}
REMOTE = {**{f"gtatown_{n}.json": f"https://gtatown.com/creators/data/{n}.json" for n in catalog.GT_FILES},
          **{f"ogm_{n}.json": f"https://raw.githubusercontent.com/fbritoferreira/gta6/main/public/data/{n}.json" for n in catalog.OGM_FILES}}
RESYNC_AFTER = timedelta(days=7)
KEYS = {"entities": ("category", "slug"), "pins": ("id",)}
LIVE = {"retired": {"$ne": True}}
HIDE = {"_id": 0, "search": 0, "rev": 0, "retired": 0}
CARD = {**HIDE, "extra": 0, "fields": 0}
STATE = {"official": {}, "meta": {}, "geometry": b"", "pins_payload": None, "ents": [], "pins": [], "sig": None}
VEHICLE_STATS = [("speed", "Speed"), ("acceleration", "Acceleration"), ("handling", "Handling"), ("offroad", "Off-road"), ("strength", "Strength")]
SOURCE_PATHS = set(json.loads((catalog.DATA / "source_sitemap.json").read_text())["paths"])


def data_version():
    h = hashlib.sha1((ROOT_DIR / "catalog.py").read_bytes())
    for f in sorted([*catalog.DATA.glob("*.json"), *records.DIR.glob("*/*.json"), ROOT_DIR / "records.py"]):
        h.update(f"{f.name}:{f.stat().st_size}:{int(f.stat().st_mtime)}".encode())
    return h.hexdigest()


async def seed(force=False):
    version = data_version()
    meta = await db.meta.find_one({"_id": "catalog"})
    ents, pins, built, official = await asyncio.to_thread(catalog.build)
    if force or not meta or meta.get("version") != version:
        for name, docs in (("entities", ents), ("pins", pins)):
            ops = [ReplaceOne({k: d[k] for k in KEYS[name]}, {**d, "rev": version, "retired": False}, upsert=True) for d in docs]
            await db[name].bulk_write(ops, ordered=False)
            await db[name].update_many({"rev": {"$ne": version}}, {"$set": {"retired": True}})
        await db.meta.update_one({"_id": "catalog"}, {"$set": {"version": version, "seeded_at": datetime.now(timezone.utc).isoformat()}}, upsert=True)
        logger.info("seeded %s entities, %s pins", len(ents), len(pins))
    meta = await db.meta.find_one({"_id": "catalog"}) or {}
    STATE.update(official=official, geometry=(catalog.DATA / "map_geometry.json").read_bytes(), pins_payload=None,
                 meta={**built, "synced_at": meta.get("synced_at"), "seeded_at": meta.get("seeded_at")}, ents=ents, pins=pins, sig=None,
                 heists=sitemap.heists(pins, built["kinds"]), answers=sitemap.answers(ents, pins, official, built))
    await asyncio.to_thread(sitemap.ensure_pages)
    m = manifest()
    await asyncio.to_thread(sitemap.write_reports, {"route-manifest": m, "navigation-tree": sitemap.nav_tree(m), "entity-relations": sitemap.relations(ents),
                                                    "route-coverage": sitemap.coverage(m, SOURCE_PATHS), "source-sitemap": {"reference": f"{sitemap.SRC}/sitemap-index.xml", "paths": sorted(SOURCE_PATHS)}})


def manifest():
    sig = sitemap.content_signature()
    if STATE["sig"] != sig:
        m = sitemap.build(STATE["ents"], SOURCE_PATHS)
        STATE.update(sig=sig, manifest=m, light=sitemap.light(m), by_path={rt["path"]: rt for rt in m["routes"]})
    return STATE["manifest"]


def fetch_remote():
    changed = False
    for name, url in REMOTE.items():
        r = requests.get(url, timeout=60, headers={"User-Agent": "gta-vi-companion/1.0"})
        r.raise_for_status()
        json.loads(r.text)
        target = catalog.DATA / name
        if not target.exists() or target.read_text() != r.text:
            target.write_text(r.text)
            changed = True
    return changed


async def resync_loop():
    while True:
        try:
            meta = await db.meta.find_one({"_id": "catalog"}) or {}
            last = meta.get("synced_at")
            if not last or datetime.now(timezone.utc) - datetime.fromisoformat(last) > RESYNC_AFTER:
                changed = await asyncio.to_thread(fetch_remote)
                await db.meta.update_one({"_id": "catalog"}, {"$set": {"synced_at": datetime.now(timezone.utc).isoformat()}}, upsert=True)
                await seed(force=changed)
                logger.info("source re-sync done (changed=%s)", changed)
        except Exception as exc:
            logger.error("source re-sync failed: %s", exc)
        await asyncio.sleep(12 * 3600)


@asynccontextmanager
async def lifespan(_app):
    for coll, models in INDEXES.items():
        with suppress(Exception):
            await db[coll].create_indexes(models)
    await seed()
    task = asyncio.create_task(resync_loop())
    yield
    task.cancel()
    with suppress(asyncio.CancelledError):
        await task
    client.close()


app = FastAPI(lifespan=lifespan)
api = APIRouter(prefix="/api")


def mask(doc, spoilers):
    if doc.get("spoiler") and not spoilers:
        doc = {**doc, "name": doc.get("masked_name") or "Hidden — spoiler", "summary": None, "masked": True, "fields": [], "stats": {}}
        doc.pop("extra", None)
    doc.pop("masked_name", None)
    return doc


@api.get("/")
async def root():
    return {"name": "GTA VI Companion API", "unofficial": True}


@api.get("/meta")
async def meta():
    return STATE["meta"]


@api.get("/official")
async def official():
    return STATE["official"]


@api.get("/catalog/{category}")
async def list_entities(category: str, q: str | None = None, f: list[str] = Query(default=[]), sort: str = "default",
                        page: int = Query(1, ge=1), limit: int = Query(24, ge=1, le=100), spoilers: bool = False, full: bool = False,
                        max_price: float | None = Query(None, ge=0), facets: bool = False):
    query = {"category": category, **LIVE}
    if max_price is not None:
        query["price"] = {"$gt": 0, "$lte": max_price}
        query["spoiler"] = {"$ne": True}
    term = (q or "").strip()[:120]
    candidates = []
    if term or facets:
        candidates = [row for row in STATE["ents"] if row.get("category") == category
                      and (spoilers or not row.get("spoiler"))
                      and (max_price is None or (not row.get("spoiler") and isinstance(row.get("price"), (int, float)) and 0 < row["price"] <= max_price))
                      and (not term or search_relevance(term, row.get("name"), row.get("search")) >= 0)]
    if term:
        query["slug"] = {"$in": [row["slug"] for row in candidates]}
        if not spoilers:
            query["spoiler"] = {"$ne": True}
    selected = {}
    for item in f:
        key, _, value = item.partition(":")
        if re.fullmatch(r"[a-z_]+", key) and value:
            query.setdefault(f"facets.{key}", {"$in": []})["$in"].append(value)
            selected.setdefault(key, []).append(value)
    field = sort.lstrip("-")
    spec = [("pin", 1), ("order", 1), ("name", 1)]
    if field in ("name", "count", "price") or re.fullmatch(r"stats\.[a-z_]+", field):
        spec = [(field, -1 if sort.startswith("-") else 1), ("name", 1)]
    total = await db.entities.count_documents(query)
    if sort == "-tier" and category in ("vehicles", "weapons"):
        overall = sitemap.tiers(STATE["ents"], category)
        positions = {e["slug"]: (i, -e["score"]) for i, t in enumerate(overall["tiers"]) for e in t["items"]}
        docs = await db.entities.find(query, HIDE if full else CARD).to_list(None)
        docs.sort(key=lambda e: (*positions.get(e["slug"], (len(overall["tiers"]), 0)), e["name"], e["slug"]))
        docs = docs[(page - 1) * limit:page * limit]
    else:
        docs = await db.entities.find(query, HIDE if full else CARD).sort(spec).skip((page - 1) * limit).limit(limit).to_list(limit)
    result = {"items": [mask(d, spoilers) for d in docs], "total": total, "page": page, "pages": max(1, -(-total // limit))}
    if facets:
        result["facets"] = contextual_facets(candidates, selected)
    return result


@api.get("/catalog/{category}/{slug}")
async def get_entity(category: str, slug: str, spoilers: bool = False):
    doc = await db.entities.find_one({"category": category, "slug": slug, **LIVE}, HIDE)
    if not doc:
        raise HTTPException(404, "Not found")
    related = []
    key = next((k for k in ("class", "type", "chapter", "category", "grade", "region", "genre", "group", "source") if k in doc["facets"]), None)
    if key:
        related = await db.entities.find({"category": category, f"facets.{key}": doc["facets"][key], "slug": {"$ne": slug}, **LIVE, **({} if spoilers else {"spoiler": {"$ne": True}})}, CARD).sort([("order", 1), ("name", 1)]).limit(8).to_list(8)
    links, areas = [], []
    if not (doc.get("spoiler") and not spoilers):
        f, want = doc["facets"], []
        if category in ("vehicles", "weapons") and f.get("manufacturer"):
            want.append(("Manufacturer", "brands", f"{catalog.slugify(f['manufacturer'])}-{category}"))
        if category == "characters" and f.get("region"):
            want.append(("Region", "locations", catalog.slugify(f["region"])))
        if category == "missions":
            want += [("Played as", "characters", s) for n, s in (("Jason", "jason-duval"), ("Lucia", "lucia-caminos")) if f.get("protagonist") in (n, "Both", "Either")]
        if f.get("area"):
            want.append(("District", "locations", catalog.slugify(f["area"])))
        for label, cat, s in want:
            hit = await db.entities.find_one({"category": cat, "slug": s, **LIVE, **({} if spoilers else {"spoiler": {"$ne": True}})}, {"_id": 0, "category": 1, "slug": 1, "name": 1, "facets": 1})
            if hit:
                links.append({"label": label, **hit})
        if category == "locations":
            area = doc.get("extra", {}).get("district") or doc["name"]
            rows = await db.entities.aggregate([{"$match": {"facets.area": area, **LIVE}}, {"$group": {"_id": "$category", "n": {"$sum": 1}}}]).to_list(50)
            areas = sorted(({"category": x["_id"], "count": x["n"], "area": area} for x in rows), key=lambda x: -x["count"])
    shown = mask(doc, spoilers)
    rec = None if shown.get("masked") or not doc.get("record") else records.load().get((category, slug))
    return {"entity": shown, "record": rec, "related": [mask(r, spoilers) for r in related], "links": links, "areas": areas}


@api.get("/search")
async def search(q: str = Query(min_length=2, max_length=120), spoilers: bool = False, per: int = Query(6, ge=1, le=20)):
    matches = []
    for row in STATE["ents"]:
        if row.get("spoiler") and not spoilers:
            continue
        rank = search_relevance(q, row.get("name"), row.get("search"))
        if rank >= 0:
            matches.append((rank, row))
    matches.sort(key=lambda hit: (hit[0], hit[1]["name"], hit[1]["slug"]))
    matches = matches[:600]
    groups = {}
    for rank, row in matches:
        item = {k: v for k, v in row.items() if k not in CARD and k != "masked_name"}
        groups.setdefault(row["category"], []).append((rank, item))
    out = [{"category": cat, "total": len(items), "best": items[0][0],
            "items": [item for _, item in items[:per]]} for cat, items in groups.items()]
    out.sort(key=lambda g: (g["best"], -g["total"]))
    return {"q": q, "total": len(matches), "groups": out}


@api.get("/progress-index")
async def progress_index():
    categories = ("missions", "trophies", "challenges", "vehicles", "outfits")
    entities = {key: [] for key in categories}
    for row in STATE["ents"]:
        if row.get("category") in entities:
            entities[row["category"]].append(row["slug"])
    kinds = {k["key"]: {**{field: k.get(field) for field in ("key", "name", "colour", "group")}, "ids": []}
             for k in STATE["meta"]["kinds"]}
    for pin in STATE["pins"]:
        if pin.get("kind") in kinds:
            kinds[pin["kind"]]["ids"].append(pin["id"])
    return {"entities": entities, "kinds": list(kinds.values())}


@api.get("/map/geometry")
async def map_geometry():
    return Response(STATE["geometry"], media_type="application/json", headers={"Cache-Control": "public, max-age=86400"})


@api.get("/map/pins")
async def map_pins():
    if STATE["pins_payload"] is None:
        kinds = STATE["meta"]["kinds"]
        index = {k["key"]: i for i, k in enumerate(kinds)}
        rows = await db.pins.find(LIVE, {"_id": 0, "id": 1, "kind": 1, "x": 1, "y": 1, "name": 1}).to_list(20000)
        STATE["pins_payload"] = {"kinds": kinds, "pins": [[r["id"], index[r["kind"]], r["x"], r["y"], r["name"]] for r in rows if r["kind"] in index]}
    return STATE["pins_payload"]


@api.get("/map/pins/{pin_id}")
async def map_pin(pin_id: str):
    doc = await db.pins.find_one({"id": pin_id, **LIVE}, {"_id": 0, "rev": 0, "retired": 0})
    if not doc:
        raise HTTPException(404, "Not found")
    return doc


async def quiz_pool(rng):
    off = STATE["official"]
    chars, regions, radio = off["characters"], off["regions"], off["radio"]
    qs = []

    def add(topic, prompt, pool, correct, explain=None):
        others = sorted({o for o in pool if o and o != correct})
        rng.shuffle(others)
        opts = others[:3] + [correct]
        rng.shuffle(opts)
        if len(opts) == 4:
            qs.append({"topic": topic, "prompt": prompt, "options": opts, "answer": opts.index(correct), "explain": explain})

    names = [c["name"] for c in chars]
    for c in chars:
        add("Characters", f"Who says: “{c['quotes'][0]}”", names, c["name"], c["tagline"])
        add("Characters", f"Which character is introduced with: “{c['tagline']}”", names, c["name"], c["intro"])
    for r in regions:
        add("Locations", f"Which part of Leonida is described as: “{r['tagline']}”", [x["name"] for x in regions], r["name"], r["body"])
        add("Locations", f"Which region carries the line “{r['eyebrow']}”?", [x["name"] for x in regions], r["name"], r["tagline"])
    for st in radio:
        add("Radio", f"Which station is hosted by {st['hosts']}?", [x["name"] for x in radio], st["name"], st["description"])
        add("Radio", f"What does {st['name']} play?", [x["genre"] for x in radio], st["genre"], st["description"])
    for t in rng.sample(off["album"]["tracks"], 10):
        add("Music", f"Who performs “{t['title']}” on Grand Theft Auto VI: The Album?", [x["artist"] for x in off["album"]["tracks"]], t["artist"])
    ents = [e for e in STATE["ents"] if not e["spoiler"]]
    for cat, topic, noun in (("vehicles", "Vehicles", "vehicle"), ("weapons", "Weapons", "weapon")):
        docs = [e for e in ents if e["category"] == cat and e.get("extra", {}).get("real_life")]
        pool = [d["extra"]["real_life"] for d in docs]
        for d in rng.sample(docs, min(8, len(docs))):
            add(topic, f"The {d['name']} is inspired by which real-life {noun}?", pool, d["extra"]["real_life"])
    weapons = [e for e in ents if e["category"] == "weapons"]
    for d in rng.sample(weapons, min(6, len(weapons))):
        add("Weapons", f"Which weapon class does the {d['name']} belong to?", list(STATE["meta"]["facets"]["weapons"]["class"]), d["facets"]["class"])
    makers = [e for e in ents if e["category"] == "vehicles" and e["facets"].get("manufacturer")]
    for d in rng.sample(makers, min(6, len(makers))):
        add("Vehicles", f"Which manufacturer makes the {d['name']}?", [x["facets"]["manufacturer"] for x in makers], d["facets"]["manufacturer"])
    rng.shuffle(qs)
    return qs


@api.get("/quiz")
async def quiz(n: int = Query(10, ge=3, le=20), topic: str | None = None, seed: str | None = Query(None, max_length=40), focus: str | None = Query(None, max_length=200)):
    qs = await quiz_pool(random.Random(seed) if seed else random)
    if topic:
        qs = [q for q in qs if q["topic"] == topic]
    if focus:
        weak = set(focus.split(","))
        first = [q for q in qs if q["topic"] in weak][: n // 2]
        qs = first + [q for q in qs if q not in first]
        qs = qs[:n]
        random.shuffle(qs)
    return {"questions": qs[:n], "topics": ["Characters", "Locations", "Radio", "Music", "Vehicles", "Weapons"]}


@api.get("/play/true-false")
async def true_false(n: int = Query(10, ge=3, le=20)):
    off, ents, out = STATE["official"], [e for e in STATE["ents"] if not e["spoiler"]], []

    def add(topic, text, truth, pool):
        ok = random.random() < 0.5
        wrong = [p for p in set(pool) if p and p != truth]
        if not ok and not wrong:
            return
        out.append({"topic": topic, "statement": text.format(truth if ok else random.choice(wrong)), "answer": ok, "explain": None if ok else text.format(truth)})

    veh = [e for e in ents if e["category"] == "vehicles" and e["facets"].get("manufacturer")]
    for e in random.sample(veh, 5):
        add("Vehicles", f"The {e['name']} is made by {{}}.", e["facets"]["manufacturer"], [x["facets"]["manufacturer"] for x in veh])
    wep = [e for e in ents if e["category"] == "weapons"]
    for e in random.sample(wep, 5):
        add("Weapons", f"The {e['name']} is filed under the {{}} class.", e["facets"]["class"], [x["facets"]["class"] for x in wep])
    for st in off["radio"]:
        add("Radio", f"{st['name']} is hosted by {{}}.", st["hosts"], [x["hosts"] for x in off["radio"]])
    for rg in off["regions"]:
        add("Locations", f"“{rg['eyebrow']}” is Rockstar's line for {{}}.", rg["name"], [x["name"] for x in off["regions"]])
    tro = [e for e in ents if e["category"] == "trophies"]
    for e in random.sample(tro, min(4, len(tro))):
        add("Trophies", f"“{e['name']}” is a {{}} trophy.", e["facets"]["grade"], [x["facets"]["grade"] for x in tro])
    random.shuffle(out)
    return {"statements": out[:n]}


@api.get("/play/rank")
async def play_rank():
    stat, label = random.choice(VEHICLE_STATS)
    pool = [e for e in STATE["ents"] if e["category"] == "vehicles" and not e["spoiler"] and e["stats"].get(stat) is not None]
    random.shuffle(pool)
    items, seen = [], set()
    for e in pool:
        if e["stats"][stat] not in seen:
            seen.add(e["stats"][stat])
            items.append({"slug": e["slug"], "category": "vehicles", "name": e["name"], "subtitle": e["subtitle"], "facets": e["facets"], "value": e["stats"][stat], "source": e["source"]})
        if len(items) == 4:
            break
    return {"stat": stat, "label": label, "items": items}


@api.get("/routes")
async def routes():
    manifest()
    return STATE["light"]


@api.get("/page")
async def page(path: str = Query(max_length=200)):
    manifest()
    rt = STATE["by_path"].get(path)
    if not rt:
        raise HTTPException(404, "Not found")
    doc = sitemap.load_page(rt)
    doc.pop("record_template", None)
    if rt.get("rkey"):
        doc["records"] = [*doc.get("records", []), *[records.card(r) for (k, _), r in records.load().items() if k == rt["rkey"]]]
    return doc


@api.get("/records/{key}/{slug}")
async def get_record(key: str, slug: str):
    rec = records.load().get((key, slug))
    if not rec:
        raise HTTPException(404, "Not found")
    return rec


@api.get("/coverage")
async def coverage():
    return sitemap.coverage(manifest(), SOURCE_PATHS, rows=False)


@api.get("/reports/{name}")
async def report(name: str):
    m = manifest()
    makers = {"route-manifest": lambda: m, "navigation-tree": lambda: sitemap.nav_tree(m), "entity-relations": lambda: sitemap.relations(STATE["ents"]),
              "route-coverage": lambda: sitemap.coverage(m, SOURCE_PATHS), "source-sitemap": lambda: {"reference": f"{sitemap.SRC}/sitemap-index.xml", "paths": sorted(SOURCE_PATHS)}}
    if name not in makers:
        raise HTTPException(404, "Not found")
    return Response(json.dumps(makers[name](), indent=1, ensure_ascii=False), media_type="application/json", headers={"Content-Disposition": f'inline; filename="{name}.json"'})


@api.get("/sitemap.xml")
async def sitemap_xml(request: Request):
    host = request.headers.get("x-forwarded-host") or request.headers.get("host")
    return Response(sitemap.sitemap_xml(manifest(), STATE["ents"], f"https://{host}"), media_type="application/xml")


@api.get("/heists")
async def heists():
    return {"items": STATE["heists"], "source": catalog.SRC_OGM}


@api.get("/answers")
async def answers():
    return {"items": STATE["answers"]}


@api.get("/tiers/{category}")
async def tiers(category: Literal["vehicles", "weapons"], by: str = "overall", group: str | None = None):
    if by not in sitemap.tier_intelligence.modes(category):
        raise HTTPException(400, "Unknown stat")
    return sitemap.tiers(STATE["ents"], category, by, group, "type" if category == "vehicles" else "class")


@api.get("/collections")
async def collections():
    groups = {}
    for e in STATE["ents"]:
        if e["category"] == "vehicles":
            g = groups.setdefault(e["facets"]["class"], {"name": e["facets"]["class"], "slug": catalog.slugify(e["facets"]["class"]), "standout": 0, "slugs": []})
            g["slugs"].append(e["slug"])
            g["standout"] += e["facets"]["kind"] == "Standout"
    return {"items": sorted(groups.values(), key=lambda g: g["name"])}


class MessageIn(BaseModel):
    kind: Literal["contact", "correction"]
    message: str = Field(min_length=10, max_length=4000)
    page: str | None = Field(None, max_length=300)
    source: str | None = Field(None, max_length=500)
    contact: str | None = Field(None, max_length=200)


@api.post("/messages", status_code=201)
async def post_message(body: MessageIn):
    doc = {"id": str(uuid4()), **body.model_dump(), "created_at": datetime.now(timezone.utc).isoformat()}
    await db.messages.insert_one({**doc})
    return {"ok": True, "id": doc["id"]}


app.include_router(api)
app.add_middleware(GZipMiddleware, minimum_size=1024)
app.add_middleware(CORSMiddleware, allow_credentials=True, allow_origins=os.environ.get("CORS_ORIGINS", "*").split(","), allow_methods=["*"], allow_headers=["*"])
