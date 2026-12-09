"""Original HUB editorial articles, matched to existing ViceOS identities."""
import json
from pathlib import Path
from collections import Counter

SNAPSHOT = Path(__file__).parent / "data" / "hub_editorial.json"

def clean(value):
    return value.replace("**", "").strip()

def overlay(records, base, snapshot=None):
    doc = snapshot if snapshot is not None else json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    by_id = {(e["category"], e["slug"]): e for e in base}
    report = Counter()
    seen = set()
    for row in doc["entries"]:
        key, slug = row["key"], row["slug"]
        candidates = {(key, s) for s in [slug, *row.get("aliases", [])]}
        matches = candidates & (records.keys() | by_id.keys())
        if len(matches) != 1:
            report["ambiguous" if matches else "unmatched"] += 1
            continue
        target = next(iter(matches))
        if target in seen:
            report["duplicate_target"] += 1
            continue
        seen.add(target)
        source = {"name":"HUB · original editorial", "url":row["source"]}
        if target not in records:
            e = by_id[target]
            records[target] = {"key":key, "slug":target[1], "name":e["name"],
                "summary":None, "status":e.get("status","community"),
                "source":e.get("source") or source, "sections":[], "metrics":[], "sources":[]}
            report["created"] += 1
        else:
            report["enriched"] += 1
        rec = records[target]
        sources = rec.setdefault("sources", [])
        for item in (rec["source"], source):
            if item.get("url") not in {s.get("url") for s in sources}:
                sources.append(item)
        sections = rec.setdefault("sections", [])
        existing = {clean(b["text"]) for s in sections for b in s.get("blocks",[]) if b.get("t")=="p"}
        for n, (heading, paragraph) in enumerate(row["article"]["sections"]):
            blocks=[]
            for text in ([row["article"]["lede"]] if n==0 else [])+[paragraph]:
                text=clean(text)
                if text and text not in existing:
                    blocks.append({"t":"p","text":text})
                    existing.add(text)
            if blocks:
                title="HUB · "+heading
                if any(s["title"]==title for s in sections):
                    title += " (editorial)"
                sections.append({"title":title,"blocks":blocks})
                report["paragraphs"] += len(blocks)
        rec["hub_reference"]={"revision":doc["hub_revision"],"source":row["source"],"source_slug":slug}
    return dict(report)
