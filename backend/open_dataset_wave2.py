"""Validated second-wave evidence. Map coordinate systems are never mixed."""
from collections import Counter, defaultdict
from pathlib import Path
import json
from open_dataset_editorial import norm, valid_url, add_source, facts

DATA=Path(__file__).parent/"data"
LICENCE="https://creativecommons.org/licenses/by/4.0/"
SPECS={
    "mapheist":("points",141,"https://mapheist.com/en/data/"),
    "how_facts":("facts",94,"https://gtasix.how/data/"),
    "safe_codes":("rows",48,"https://gta6safecodes.com/data"),
    "robberies":("rows",40,"https://gta6safecodes.com/data"),
    "gta6maps":("markers",798,"https://gta6maps.io/gta-6/map-data"),
}

def load():
    out={}
    for kind,(key,count,source) in SPECS.items():
        doc=json.loads((DATA/f"open_review_{kind}.json").read_text(encoding="utf-8"))
        licence=json.dumps(doc.get("license",""))
        if LICENCE not in licence and "CC BY 4.0" not in licence:
            raise ValueError(f"Unreviewed licence: {kind}")
        rows=doc[key]
        ids=[r.get("id") or r.get("key") for r in rows]
        if len(rows)!=count or not all(isinstance(i,str) and i for i in ids) or len(set(ids))!=count:
            raise ValueError(f"Unexpected data: {kind}")
        out[kind]=rows
    return out

def overlay(records,base,datasets=None):
    data=load() if datasets is None else datasets
    by_id={(e["category"],e["slug"]):e for e in base}
    names=defaultdict(set)
    for ident,e in [*by_id.items(),*records.items()]:
        if norm(e.get("name")):
            names[norm(e["name"])].add(ident)
    counts=Counter()
    def resolve(name,categories):
        candidates={i for i in names[norm(name)] if i[0] in categories}
        return next(iter(candidates)) if norm(name) and len(candidates)==1 else None
    def attach(target,kind,row,items,urls):
        if not target:
            counts[kind+"_unresolved"]+=1
            return
        if target not in records:
            e=by_id[target]
            records[target]={"key":target[0],"slug":target[1],"name":e["name"],"summary":None,"status":e.get("status","community"),"source":e.get("source") or {"name":"ViceOS","url":"https://github.com/PulseBreakPT/ViceOS"},"sections":[],"metrics":[],"sources":[]}
        rec=records[target]
        source=SPECS[kind][2]
        label={"mapheist":"Mapheist","gta6maps":"GTA6Maps","safe_codes":"GTA 6 Safe Codes","robberies":"GTA 6 Safe Codes"}[kind]
        primary=rec.get("source") or {}
        add_source(rec,primary.get("name","Existing source"),primary.get("url"))
        add_source(rec,label+" (CC BY 4.0)",source,LICENCE)
        add_source(rec,"CC BY 4.0",LICENCE)
        for url in urls:
            add_source(rec,label+" reference",url)
        refs=rec.setdefault("open_dataset_references",[])
        if not any(r.get("provider")==label and r.get("dataset")==kind and r.get("id")==row["id"] for r in refs):
            refs.append({"provider":label,"dataset":kind,"id":row["id"],"licence":LICENCE,"source":source})
        title=f"{label} · {kind.replace('_',' ').title()} · {row['id']}"
        if not any(s.get("title")==title for s in rec["sections"]):
            spoiler=kind in {"safe_codes","robberies"} or bool(by_id.get(target,{}).get("spoiler")) or bool(rec.get("entity",{}).get("spoiler"))
            blocks=[{"t":"p","text":"Community reference, not independently verified in game by ViceOS. Existing data remains authoritative within this catalogue."}]
            if items:
                blocks.append({"t":"facts","items":items})
            rec["sections"].append({"title":title,"spoiler":spoiler,"blocks":blocks})
        counts[kind+"_linked"]+=1
    for kind,rows in data.items():
        counts[kind+"_input"]=len(rows)
        if kind=="how_facts":
            # News, commercial prices and claims of mixed dates require explicit
            # editorial review. Keep all source statuses intact in the snapshot.
            counts[kind+"_review"]=len(rows)
            continue
        for row in rows:
            if kind=="mapheist":
                cats={"character":{"characters"},"vehicle":{"vehicles"},"place":{"locations"},"venue":{"locations","shops"},"frame":{"locations"}}.get(row.get("kind"),set())
                target=resolve(row.get("game_name_en"),cats)
                items=facts(row,{"confidence":"Source confidence","region":"Source region","real_place_en":"Proposed real-world inspiration","updated":"Updated"})
                urls=[row.get("case_url_en")]
            elif kind=="gta6maps":
                # A name alone is not enough to distinguish branches or pin variants.
                # Require the exact existing slug and name in the locations catalogue.
                target=("locations",row["id"])
                e=by_id.get(target) or records.get(target)
                if not e or norm(e.get("name"))!=norm(row.get("name")):
                    target=None
                items=facts(row,{"region":"Source region","category":"Source category","status":"Source verification status"})
                urls=[]
            elif kind=="safe_codes":
                target=resolve(row.get("unlock"),{"missions"})
                items=facts(row,{"name":"In-game lock","code":"Reported game code","status":"Source agreement","region":"Region","last_checked":"Source checked"})
                urls=[row.get("url")]+[s.get("url") for s in row.get("sources",[]) if isinstance(s,dict)]
            elif kind=="robberies":
                target=resolve(row.get("name"),{"robberies"})
                items=facts(row,{"gang":"Reported gang","region":"Region","chapter":"Chapter","status":"Source agreement","last_checked":"Source checked"})
                urls=[row.get("url")]+[s.get("url") for s in row.get("sources",[]) if isinstance(s,dict)]
            else:
                raise ValueError(kind)
            attach(target,kind,row,items,urls)
    return dict(counts)
