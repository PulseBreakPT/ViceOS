"""Install individually verified first-party media references in a clean ViceOS staging export.

No image binaries, contributor photos, snapshots, statistics or substitutions.
Pass the isolated staging data directory (with display-only boot marker).
"""
from collections import Counter
import json
from pathlib import Path
import re
import sys

OFFICIAL = "https://www.rockstargames.com"
MEDIA = OFFICIAL + "/VI/media/screenshots"
PEOPLE = OFFICIAL + "/VI/only-in-leonida"
CAST = OFFICIAL + "/VI/credits"
ULTIMATE = OFFICIAL + "/VI/add-ons/ultimate-edition"
VINTAGE = OFFICIAL + "/VI/add-ons/vintage-vice-city"
PLUS = OFFICIAL + "/VI/gta-plus"
CHECKED = "2026-12-09"
# A manufacturer and class are deliberately not populated from a review lead.
# The displayed version and filename are from the respective first-party gallery.
VEHICLES = (
    ("vapid-stanier-55", "’55 Vapid Stanier", "VINTAGE_VICE_CITY_PACK_VAPID_STANIER_01.004m_8d1~qngy.jpg", VINTAGE, "The Vintage Vice City Pack shows this 1955 Stanier with its Shore Court garage."),
    ("vapid-dominator-buggy-67", "’67 Vapid Dominator Buggy", "ULTIMATE_EDITION_VAPID_BUGGY_01.0jxfiql~371ik.jpg", ULTIMATE, "Rockstar shows the buggy configuration, not the standard Dominator body."),
    ("grotti-cheetah-95", "’95 Grotti Cheetah", "ULTIMATE_EDITION_GROTTI_CHEETAH_01.0a.wy3s_ogjey.jpg", ULTIMATE, "This is the 1995 Cheetah from Rockstar’s Ultimate Edition gallery."),
    ("shitzu-squalo", "Shitzu Squalo", "ULTIMATE_EDITION_SQUALO_01.0cim7hj58ypb1.jpg", ULTIMATE, "The edition gallery identifies the Shitzu Squalo by name."),
    ("dinka-enduro-72", "’72 Dinka Enduro", "ULTIMATE_EDITION_SAFEHOUSE_VEHICLES_02.0-2n5rm9n8.rq.jpg", MEDIA, "Rockstar’s Ultimate Edition screenshot titles this motorcycle Dinka Enduro."),
    ("crest-kayak", "Crest Kayak", "ULTIMATE_EDITION_SAFEHOUSE_VEHICLES_03.0c9.qtpdi.tf..jpg", MEDIA, "The Ultimate Edition screenshot gallery identifies this watercraft as the Crest Kayak."),
    ("principe-alvino-v1", "Principe Alvino V1", "Jason_Duval_01.07m377xeb6jhq.jpg", MEDIA, "The original Jason Duval 01 screenshot shows the Principe and Alvino V1 badges on the green number 76 bike. This picture illustrates the model in that livery, not the Burnished Alvino variant."),
    ("venturas-blvd-elegy", "Venturas BLVD Elegy", "benefit-car.018spofrgq78n.jpg", PLUS, "Rockstar shows the widebody GTA+ configuration, not the base ’90 Elegy."),
)
CHARACTERS = (
    ("bae-luxe", "Bae-Luxe", "Real_Dimez_01.0djwwboo8-glx.jpg", "Bae-Luxe holding headphones in a recording studio.", "Hood Brat"),
    ("roxy-rashad", "Roxy Rashad", "Real_Dimez_03.02o2si7.op.ye.jpg", "Roxy Rashad at the wheel, with Dre’Quan in the passenger seat.", "Krissy Celess"),
)

def source(url, credit="Rockstar Games"):
    return {"name": credit, "url": url}

def image(filename, alt):
    if not re.fullmatch(r"[A-Za-z0-9._~\-]+\.jpg", filename):
        raise ValueError(f"Invalid asset filename: {filename}")
    return {"src": "/VI/_next/static/media/" + filename, "alt": alt, "credit": "Image © Rockstar Games"}

def build(slug, category, name, filename, alt, reference, summary, actor=None):
    pic = image(filename, alt)
    credit = source(reference)
    extra = {}
    if actor:
        extra = {"actor": actor, "images": [pic], "portrait_status": "sourced", "portrait_source": credit}
    row = {"category": category, "slug": slug, "name": name, "status": "official", "record": True, "image": pic["src"],
           "image_caption": pic["credit"], "spoiler": False, "order": 12 if actor else 0, "source": credit,
           "summary": summary, "subtitle": "Real Dimez" if actor else "",
           "facets": {"role":"Supporting cast", "region":"Vice City"} if actor else {},
           "search": f"{name} {actor or ''} {slug}".lower(), "tags":[], "fields":[], "stats":{}, "extra":extra, "pin":0}
    sections = [{"title": "Biography" if actor else "Pictured configuration",
                 "blocks": [{"t":"p", "text": summary}]}]
    if actor:
        sections.append({"title":"Cast credit","blocks":[{"t":"p","text":f"Rockstar credits {actor} as {name}."}]})
    rec = {"key": category, "slug":slug, "name":name, "status":"official", "summary":summary,
           "checked":CHECKED, "source":credit, "sections":sections, "metrics":[],
           "sources":[credit, source(MEDIA if actor else reference, "Official screenshots")]}
    if actor:
        rec["sources"].append(source(CAST, "Rockstar Games credits"))
    else:
        rec["gallery"] = [pic]
        rec["sources"] = [credit]
    return row, rec

def apply(folder):
    folder = Path(folder)
    def read(rel, default=None):
        file = folder / rel
        return json.loads(file.read_text()) if file.is_file() else default
    def write(rel,data):
        (folder / rel).write_text(json.dumps(data,ensure_ascii=False,separators=(",",":"),allow_nan=False))
    meta = read("meta.json")
    if meta.get("catalogueDistribution") != "gtatown-display-only-v1":
        raise ValueError("This overlay expects the independent staging bootstrap")
    idx = {(e["category"], e["slug"]): e for e in read("search-index.json")}
    records = read("records.json")
    items = [build(k, "vehicles", n, f, n + " in GTA VI", src, line) for k,n,f,src,line in VEHICLES]
    items += [build(k, "characters", n, f, alt, PEOPLE, f"{n} performs alongside the other half of Real Dimez. Rockstar’s character overview places the duo on Dre’Quan Priest’s Only Raw Records label.", actor) for k,n,f,alt,actor in CHARACTERS]
    photos = [row["image"] for row,_ in items]
    assert len(set(photos)) == len(photos)
    cats = {}
    for row, rec in items:
        cat, slug = row["category"], row["slug"]
        path = f"catalog/{cat}.json"
        rows = cats.setdefault(cat, {e["slug"]:e for e in read(path,[])})
        previous = rows.get(slug)
        if previous is not None:
            row = {**row, **previous, "image":previous.get("image") or row["image"]}
        rows[slug] = row
        idx[(cat,slug)] = {k:v for k,v in row.items() if k not in ("extra","fields")}
        key = f"{cat}/{slug}"
        existing_record = records.setdefault(key, rec)
        if cat == "vehicles" and not existing_record.get("gallery"):
            existing_record["gallery"] = rec["gallery"]
            if not any(s.get("url") == rec["source"]["url"] for s in existing_record.get("sources", [])):
                existing_record.setdefault("sources", []).append(rec["source"])
    for cat,rows in cats.items():
        write(f"catalog/{cat}.json", list(rows.values()))
    write("search-index.json",list(idx.values()))
    write("records.json", records)
    meta["counts"] = dict(Counter(category for category,_ in idx))
    write("meta.json", meta)
    return len(items)

if __name__ == "__main__":
    print(f"Verified media entries in staging overlay: {apply(sys.argv[1])}")
