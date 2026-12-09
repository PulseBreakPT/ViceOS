"""Source-labelled in-game brand references and tracked-player trophy statistics."""
from collections import defaultdict, Counter
from pathlib import Path
import json
from open_dataset_editorial import norm, valid_url, add_source

DATA=Path(__file__).parent/"data"
BRANDS="https://www.gta6brands.com/data/"
SIX="https://sixbureau.com/pt/data"
EXPECTED={"brands":117,"trophy-rates":1980,"trophy-players":36}

def load():
    out={}
    for kind,count in EXPECTED.items():
        doc=json.loads((DATA/f"open_wave3_{kind}.json").read_text(encoding="utf-8"))
        rows=doc["rows"]
        if len(rows)!=count or not all(valid_url(r.get("source_url",r.get("source"))) for r in rows):
            raise ValueError(f"Invalid source snapshot {kind}")
        ids=[r["id"] if kind=="brands" else (r["date_utc"],r["platform"],r.get("trophy_number")) for r in rows]
        if len(set(ids))!=count:
            raise ValueError(f"Duplicate source identities {kind}")
        if kind=="brands":
            if doc["source"]!=BRANDS or "non-commercial projects" not in doc["terms"] or any(r["category"]!="ingame" for r in rows):
                raise ValueError("Brand source terms or category changed")
        else:
            if doc["source"]!=SIX or doc["terms"]!="Free download and use with credit, see source dataset index":
                raise ValueError("Trophy source terms changed")
            if kind=="trophy-rates" and any(not isinstance(r["unlock_rate_percent"],(int,float)) or not 0<=r["unlock_rate_percent"]<=100 for r in rows):
                raise ValueError("Invalid reported trophy rate")
        out[kind]=rows
    return out

def overlay(records,base,data=None):
    data=load() if data is None else data
    by_id={(e["category"],e["slug"]):e for e in base}
    names=defaultdict(set)
    for ident,e in [*by_id.items(),*records.items()]:
        if norm(e.get("name")):
            names[(ident[0],norm(e["name"]))].add(ident)
    counts=Counter()
    def resolve(cat,name):
        matches=names[(cat,norm(name))]
        return next(iter(matches)) if norm(name) and len(matches)==1 else None
    def record(target):
        if target not in records:
            e=by_id[target]
            records[target]={"key":target[0],"slug":target[1],"name":e["name"],"summary":None,"status":e.get("status","community"),"source":e.get("source") or {"name":"ViceOS","url":"https://github.com/PulseBreakPT/ViceOS"},"sections":[],"metrics":[],"sources":[]}
        return records[target]
    def section(rec,title,body,items,spoiler=False):
        if not any(s.get("title")==title for s in rec["sections"]):
            rec["sections"].append({"title":title,"spoiler":spoiler,"blocks":[{"t":"p","text":body},{"t":"facts","items":items}]})
    brands=defaultdict(list)
    for row in data["brands"]:
        target=resolve("brands",row["brand"])
        if target:
            brands[target].append(row)
        else:
            counts["brands_unresolved"]+=1
    for target,rows in brands.items():
        rec=record(target)
        add_source(rec,"GTA 6 Brands tracker · 9 Dec 2026",BRANDS)
        for row in rows:
            add_source(rec,"Reported source · "+row["source_name"],row["source_url"])
        section(rec,"GTA 6 Brands · in-game evidence","Community brand tracker references. New/returning are tracker classifications, not independently verified game status. No official real-world partnership is implied.",[["Tracker classification",", ".join(sorted({r["status_label"] for r in rows}))]],bool(by_id.get(target,{}).get("spoiler")) or bool(rec.get("entity",{}).get("spoiler")))
        counts["brands_linked"]+=len(rows)
    latest={}
    for row in data["trophy-rates"]:
        # Never reveal hidden trophy names from the statistics dataset.
        if not row.get("trophy_name") or row.get("secret"):
            counts["trophy_hidden_or_unnamed"]+=1
            continue
        target=resolve("trophies",row["trophy_name"])
        if not target:
            counts["trophy_unresolved"]+=1
            continue
        key=(target,row["platform"])
        if key not in latest or row["date_utc"]>latest[key]["date_utc"]:
            latest[key]=row
    grouped=defaultdict(list)
    for (target,platform),row in latest.items():
        grouped[target].append(row)
    for target,rows in grouped.items():
        rec=record(target)
        add_source(rec,"Six Bureau · daily trophy rates",SIX)
        add_source(rec,"Six Bureau trophy rates dataset","https://sixbureau.com/data/trophy-rates.json")
        items=[]
        for row in sorted(rows,key=lambda r:r["platform"]):
            add_source(rec,"Exophase · "+row["platform"],row["source"])
            items.append([row["platform"]+" · "+row["date_utc"],str(row["unlock_rate_percent"])+"%"])
        section(rec,"Tracked-player unlock rates","Latest available daily observations in the imported Six Bureau snapshot. Percentages describe Exophase-tracked players, not all GTA VI owners. Existing trophy instructions and grades are unchanged.",items,True)
        counts["trophy_sheets"]+=1
    return dict(counts)
