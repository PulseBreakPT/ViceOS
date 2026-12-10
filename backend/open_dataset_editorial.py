"""Read-only, attributed open-data overlays. No automatic entity creation or coordinate conversion."""
from collections import Counter, defaultdict
from pathlib import Path
import json
import re
import unicodedata
from urllib.parse import urlsplit

DATA = Path(__file__).parent / "data"
GANG = "https://gta6gang.com/pages/gta6-open-data.html"
ATLAS = "https://atlasgta.com/data/index.json"
GANG_LICENCE = "https://creativecommons.org/licenses/by/4.0/"
ATLAS_LICENCE = "https://creativecommons.org/licenses/by-sa/4.0/"
GANG_COUNTS = {"vehicles":231,"weapons":149,"animals":255,"stores":377,"songs":832}
ATLAS_COUNTS = {"animals":57,"characters":46,"cheats":61,"collectibles":39,"completion":35,"interiors":37,"locations":1005,"missions":88,"properties":19,"trophies":55,"vehicles":324,"weapons":198}
# Only publish factual fields supplied in the licensed exports. No third-party
# stats, prices, prose, code sequences, game assets or raw coordinates are reused.
GANG_FIELDS = {
    "vehicles": {"type":"Type","vehicle_class":"Class","make":"Manufacturer","model":"Model","model_year":"Model year"},
    "weapons": {"brand":"Brand","kind":"Kind","weapon_class":"Class","fire_style":"Fire style","ammo":"Ammo type","variant_of":"Variant of"},
    "animals": {"group":"Animal group"},
    "stores": {"kind":"Store kind","group":"Service group","district":"District","county":"County"},
}
ATLAS_FIELDS = {
    "animals":{"class":"Class","habitat_regions":"Habitat regions","can_hunt":"Huntable","can_fish":"Fishable","can_photograph":"Photographable"},
    "characters":{"role":"Role","region":"Region","first_seen":"First seen","affiliations":"Reported affiliations"},
    "cheats":{"category":"Category","status":"Source status","tested_by_us":"Tested by source"},
    "collectibles":{"type_label":"Type","set_total":"Set total","required_count":"Required count","counts_for_completion":"Counts for completion"},
    "completion":{"category_label":"Category","target_count":"Target count","target_total":"Target total","requires_everything":"Requires everything"},
    "interiors":{"interior_type":"Interior type","chain":"Chain","can_do":"Activities","neighbourhood":"Neighbourhood","region":"Region"},
    "locations":{"kind":"Kind","services":"Services","enterable":"Enterable","activities":"Activities"},
    "missions":{"strand":"Mission strand","giver":"Giver","replayable":"Replayable"},
    "properties":{"property_type":"Property type","vehicle_capacity":"Vehicle capacity","resellable":"Resellable"},
    "trophies":{"tier":"Tier","hidden":"Hidden","missable":"Missable"},
    "vehicles":{"class":"Class","manufacturer":"Manufacturer","storable":"Storable","customisable":"Customisable","seats":"Seats","mission_locked":"Mission locked","base_model":"Base model"},
    "weapons":{"class":"Class","manufacturer":"Manufacturer","ammo_type":"Ammo type","mission_locked":"Mission locked","base_model":"Base model"},
}
CATEGORY = {"stores":"shops","songs":"radio"}
SPOILER_CATEGORIES = {"missions","trophies","cheats","completion","collectibles"}

def norm(value):
    return "".join(c for c in unicodedata.normalize("NFKD", str(value or "")).casefold() if c.isalnum() and ord(c)<128)

def valid_url(value):
    if not isinstance(value, str) or any(c.isspace() for c in value) or "\\" in value:
        return False
    try:
        p = urlsplit(value)
        return p.scheme == "https" and bool(p.hostname) and not p.username and not p.password and p.port in (None,443)
    except ValueError:
        return False

def rows_from_disk():
    for provider, counts in (("gta6gang",GANG_COUNTS),("atlas",ATLAS_COUNTS)):
        for kind,count in counts.items():
            path=DATA / f"open_{provider}_{kind}.json"
            doc=json.loads(path.read_text(encoding="utf-8"))
            if provider=="atlas":
                if doc["licence_url"]!=ATLAS_LICENCE or doc["source"]!=ATLAS:
                    raise ValueError(f"Unreviewed licence: {path.name}")
                doc=doc["document"]
            elif doc["license"]!=GANG_LICENCE:
                raise ValueError(f"Unreviewed licence: {path.name}")
            rows=doc["cheats" if provider=="atlas" and kind=="cheats" else "rows"]
            if len(rows)!=count or not all(isinstance(row,dict) for row in rows):
                raise ValueError(f"Unexpected row count or format: {path.name}")
            ids=[row.get("id") or row.get("slug") for row in rows]
            if any(not isinstance(i,str) or not i for i in ids) or len(set(ids))!=len(ids):
                raise ValueError(f"Invalid or duplicate source identities: {path.name}")
            yield provider,kind,rows

def add_source(rec,name,url,licence=None):
    if not valid_url(url):
        return
    sources=rec.setdefault("sources",[])
    if not any(s.get("url")==url for s in sources):
        entry={"name":name,"url":url}
        if licence:
            entry["licence"]=licence
        sources.append(entry)

def facts(row,fields):
    out=[]
    for field,label in fields.items():
        value=row.get(field)
        if value is None or value=="" or value==[]:
            continue
        if isinstance(value,bool):
            value="Yes" if value else "No"
        elif isinstance(value,list) and all(isinstance(v,str) for v in value):
            value=" · ".join(value)
        elif not isinstance(value,(str,int,float)):
            continue
        value=str(value)
        if len(value)<=1000 and not any(ord(c)<32 for c in value):
            out.append([label,value])
    return out

def overlay(records,base,datasets=None):
    by_id={(e["category"],e["slug"]):e for e in base}
    names=defaultdict(set)
    for identity,e in [*by_id.items(),*records.items()]:
        if norm(e.get("name")):
            names[(identity[0],norm(e["name"]))].add(identity)
    counts=Counter()
    def resolve(cat,name,slug=None):
        matches=names[(cat,norm(name))]
        identity=(cat,slug)
        if identity in matches:
            return identity
        if len(matches)==1 and (not slug or identity not in by_id and identity not in records):
            return next(iter(matches))
        return None
    def record(target):
        if target not in records:
            e=by_id[target]
            records[target]={"key":target[0],"slug":target[1],"name":e["name"],"summary":None,
                "status":e.get("status","community"),"source":e.get("source") or {"name":"ViceOS","url":"https://github.com/PulseBreakPT/ViceOS"},
                "sections":[],"metrics":[],"sources":[]}
        return records[target]
    def attach(target,provider,kind,items,urls,source_ids):
        rec=record(target)
        source=GANG if provider=="gta6gang" else ATLAS
        label="GTA6Gang (CC BY 4.0)" if provider=="gta6gang" else "GTA Atlas (CC BY-SA 4.0)"
        licence=GANG_LICENCE if provider=="gta6gang" else ATLAS_LICENCE
        primary=rec.get("source") or {}
        add_source(rec,primary.get("name","Existing source"),primary.get("url"))
        add_source(rec,label,source,licence)
        add_source(rec,label+" licence",licence)
        if provider=="atlas":
            add_source(rec,"GTA VI Map Tiles and Landmarks Data (CC BY 4.0)","https://map.gtadb.org",GANG_LICENCE)
        for url in urls:
            add_source(rec,"Original reference (as reported by "+label+")",url)
        spoiler=target[0] in SPOILER_CATEGORIES or bool(by_id.get(target,{}).get("spoiler")) or bool(rec.get("entity",{}).get("spoiler"))
        title=label+" · "+kind.replace("_"," ").title()
        if not any(s.get("title")==title for s in rec["sections"]):
            blocks=[{"t":"p","text":"Reported by "+label+"; not independently tested by ViceOS."}]
            if items:
                blocks.append({"t":"facts","items":items})
            rec["sections"].append({"title":title,"spoiler":spoiler,"blocks":blocks})
        refs=rec.setdefault("open_dataset_references",[])
        known={(r["provider"],r["dataset"],r["id"]) for r in refs}
        for source_id in source_ids:
            if (provider,kind,source_id) not in known:
                refs.append({"provider":provider,"dataset":kind,"id":source_id,"licence":licence,"source":source})
        counts["linked_rows"]+=len(source_ids)
    for provider,kind,rows in (rows_from_disk() if datasets is None else datasets):
        counts["input_rows"]+=len(rows)
        if kind=="songs":
            grouped=defaultdict(list)
            for row in rows:
                target=resolve("radio",row.get("station"),row.get("station_id"))
                if not target:
                    counts["unresolved_rows"]+=1
                    continue
                grouped[target].append(row)
            for target,tracks in grouped.items():
                pairs=sorted({(r["artist"],r["title"]) for r in tracks if isinstance(r.get("artist"),str) and isinstance(r.get("title"),str)})
                items=[[artist,title] for artist,title in pairs]
                attach(target,provider,kind,items,[r.get("source_url") for r in tracks],[r["id"] for r in tracks])
            continue
        # A store name alone cannot identify a branch. Keep unreviewed branch
        # and map rows in staging unless a unique matching district is available.
        cat=CATEGORY.get(kind,kind)
        for row in rows:
            slug=row.get("slug") or row.get("id")
            target=resolve(cat,row.get("name"),slug)
            if target and kind in {"stores","locations","interiors"}:
                e=by_id.get(target,{})
                if kind=="stores":
                    district=row.get("district")
                    candidates=[e.get("extra",{}).get("district"),e.get("facets",{}).get("district")]
                    if not district or norm(district) not in {norm(v) for v in candidates if v}:
                        target=None
                elif target[1]!=slug:
                    target=None
            if not target:
                counts["unresolved_rows"]+=1
                continue
            fields=(GANG_FIELDS if provider=="gta6gang" else ATLAS_FIELDS).get(kind,{})
            if provider=="atlas" and target==("trophies","positive-mental-attitude"):
                # The time-limited balcony tutorial is not a trophy prerequisite.
                # Preserve the attributed Atlas row and other fields, not its older flag.
                fields={key: label for key, label in fields.items() if key!="missable"}
            items=facts(row,fields)
            if provider=="atlas":
                items+=facts(row,{"confidence":"Source confidence","last_verified":"Source verification date","last_checked":"Source check date"})
                urls=list(row.get("sources") or [])+[row.get("unlock_source"),row.get("sequence_source"),row.get("voice_actor_source")]
            else:
                urls=[row.get("page"),row.get("source_url")]
            attach(target,provider,kind,items,urls,[slug])
    return dict(counts)
