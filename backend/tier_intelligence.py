"""Deterministic companion score; keep parity with frontend/src/lib/tierIntelligence.mjs."""
from math import floor, isfinite

MODEL_VERSION = "tier-intelligence-v2"
PROFILES = {
    "vehicles": {
        "overall": {"speed":25,"acceleration":25,"handling":25,"offroad":10,"strength":15},
        "road": {"speed":35,"acceleration":30,"handling":35},
        "terrain": {"offroad":45,"handling":25,"strength":20,"acceleration":10},
        "durability": {"strength":65,"handling":35},
    },
    "weapons": {
        "overall": {"damage":35,"fire_rate":20,"accuracy":25,"range":20},
        "close": {"damage":45,"fire_rate":35,"accuracy":20},
        "precision": {"accuracy":45,"range":35,"damage":20},
        "sustained": {"fire_rate":50,"damage":30,"range":20},
    },
}
METRICS = {
    "vehicles": ["speed","acceleration","handling","offroad","strength"],
    "weapons": ["damage","fire_rate","accuracy","range"],
}
TIER_RULES = [("S",10,700),("A",30,600),("B",60,500),("C",85,350),("D",100,0)]

def modes(category):
    return [*PROFILES.get(category, {}), *METRICS.get(category, [])]

def valid_stat(x):
    return type(x) in (float, int) and isfinite(x) and 0 <= x <= 10

def score_entry(entry, category, by="overall"):
    if by not in modes(category):
        return None
    weights = PROFILES[category].get(by, {by:100})
    keys = list(weights)
    stats = entry.get("stats") or {}
    known = [k for k in keys if valid_stat(stats.get(k))]
    coverage = sum(weights[k] for k in known)
    minimum = 3 if by == "overall" else 1 if len(keys) == 1 else 2
    if len(known) < minimum or coverage < 60:
        return None
    values = [(k, floor(stats[k]*100+0.5)) for k in known]
    total = sum(weights[k]*v for k,v in values)
    low = min(v for _,v in values)
    numerator = 85*total+15*low*coverage-60*(100-coverage)*coverage
    denominator = 100*coverage
    cents = max(0, (2*numerator+denominator)//(2*denominator))
    order = sorted(values, key=lambda x:(-x[1],x[0]))
    return {"score":cents/100,"cents":cents,"coverage":coverage,"known":len(known),
            "expected":len(keys),"missing":[k for k in keys if k not in known],
            "strongest":order[0][0],"weakest":order[-1][0]}

def rank_equipment(rows, category, by="overall", group=None, group_key=None):
    if by not in modes(category):
        return None
    group_key = group_key or ("type" if category=="vehicles" else "class")
    eligible = [e for e in rows if e.get("category")==category and not e.get("spoiler")]
    pool=[]
    for e in eligible:
        scored=score_entry(e,category,by)
        if scored:
            pool.append({"slug":e["slug"],"category":category,"name":e["name"],
                         "subtitle":e.get("subtitle"),"facets":e.get("facets") or {},
                         "source":e.get("source"),**scored})
    pool.sort(key=lambda e:(-e["cents"],e["name"],e["slug"]))
    n=len(pool)
    tiers=[{"tier":tier,"items":[]} for tier,_,_ in TIER_RULES]
    peers={}
    for item in pool:
        cls=item["facets"].get("class") or item["facets"].get("type")
        if cls:
            peers.setdefault(cls,[]).append(item)
    for items in peers.values():
        pos, prev=0,None
        for i,item in enumerate(items):
            if item["cents"]!=prev:
                pos=i+1
            prev=item["cents"]
            item.update(classRank=pos,classTotal=len(items))
    def visible(e):
        return not group or (e.get("facets") or {}).get(group_key)==group
    i=0
    while i<n:
        j=i+1
        while j<n and pool[j]["cents"]==pool[i]["cents"]:
            j+=1
        k=next(k for k,(_,pct,minimum) in enumerate(TIER_RULES)
               if pool[i]["cents"]>=minimum and (n<5 or 100*(i+j)<=2*n*pct))
        for p in range(i,j):
            item={key:value for key,value in pool[p].items() if key!="cents"}
            if visible(item):
                tiers[k]["items"].append({**item,"rank":i+1,"globalTotal":n})
        i=j
    total=sum(len(t["items"]) for t in tiers)
    return {"model":MODEL_VERSION,"total":total,"globalTotal":n,
            "unranked":sum(visible(e) for e in eligible)-total,"tiers":tiers}
