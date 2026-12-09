"""Reconcile individually reviewed GTA VI wildlife roster references.

Source names are factual identifiers. No guide prose, images or coordinates
are imported. Only exact normalized names or the reviewed spelling alias match.
Hunting-ground pins are not species records and retain their existing identity.
"""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

DIR = Path(__file__).parent / "data" / "wildlife-review"
GROUPS = {"Cats & Dogs", "Birds", "Mammals", "Reptiles & Amphibians", "Aquatic"}
CHECKLIST = "https://www.powerpyx.com/gta-6-100-completion-checklist-guide/"
MEDIA = "https://www.rockstargames.com/VI/media"

def norm(s):
    return re.sub(r"[^a-z0-9]", "", str(s or "").lower())

def read_rows():
    rows = []
    for path in sorted(DIR.glob("*.json")):
        row = json.loads(path.read_text(encoding="utf-8"))
        if row["slug"] != path.stem or row["group"] not in GROUPS:
            raise ValueError(f"Invalid wildlife identity: {path}")
        rows.append(row)
    if len(rows) != len({r["slug"] for r in rows}):
        raise ValueError("Duplicate wildlife review")
    return rows

def overlay(out, base, rows=None):
    rows = read_rows() if rows is None else rows
    base_by_id = {(e["category"], e["slug"]): e for e in base}
    names = defaultdict(set)
    for key, e in base_by_id.items():
        if key[0] == "animals" and e.get("facets", {}).get("type") != "Hunting ground":
            names[norm(e["name"])].add(key)
    for key, rec in out.items():
        if key[0] == "animals" and base_by_id.get(key, {}).get("facets", {}).get("type") != "Hunting ground":
            names[norm(rec["name"])].add(key)
    counts = Counter()
    seen = set()
    for row in rows:
        identity = ("animals", row["slug"])
        matches = set().union(*(names[norm(n)] for n in [row["name"], *row["aliases"]]))
        if len(matches) > 1 or (not matches and (identity in out or identity in base_by_id)):
            counts["ambiguous"] += 1
            continue
        key = next(iter(matches), identity)
        if key in seen:
            counts["ambiguous"] += 1
            continue
        seen.add(key)
        group, name = row["group"], row["name"]
        source = {**row["sources"][0], "checked": row["checked"], "status": "reported"}
        summary = f"{name} is listed in the {group} section of the GTA VI animal log by two community catalogues."
        method = ("For aquatic log entries, approach the animal while swimming and use the study prompt."
                  if group == "Aquatic" else "Use the binoculars from the items wheel and register the animal through the study prompt.")
        if group == "Cats & Dogs":
            search = "Start in residential areas; the guides describe domestic animals as random town encounters. No individual spawn is verified here."
        elif group == "Birds":
            search = "Look above ground, in trees and in the air as well as on land. No individual spawn or time window is verified here."
        elif group == "Reptiles & Amphibians":
            search = "Water-adjacent areas are a general search lead for this log category, not a confirmed spawn point for this particular animal."
        else:
            search = "The exact spawn, rarity, and time window for this entry have not been independently established."
        if key not in out:
            existing = base_by_id.get(key)
            out[key] = {"key": "animals", "slug": key[1],
                        "name": existing["name"] if existing else name,
                        "summary": existing.get("summary") or summary if existing else summary,
                        "status": existing.get("status", "community") if existing else "community",
                        "source": existing.get("source") or source if existing else source,
                        "sections": [], "metrics": [], "sources": []}
            if not existing:
                out[key]["entity"] = {"subtitle": group, "facets": {"type": group},
                                      "extra": {"animal_log_group": group, "image_status": "unreviewed"}}
                counts["new"] += 1
            else:
                counts["matched"] += 1
        else:
            counts["matched"] += 1
        rec = out[key]
        for s in [rec["source"], *row["sources"], {"name": "PowerPyx · completion guide", "url": CHECKLIST}]:
            if s.get("url") and not any(x.get("url") == s["url"] for x in rec.setdefault("sources", [])):
                rec["sources"].append(s)
        if not any(s["title"] == "Animal log evidence" for s in rec["sections"]):
            facts = [["Log name", name], ["Log category", group],
                     ["Evidence level", "Community reported; two catalogue references"],
                     ["100% requirement", "Any 100 of the 255 animal entries"],
                     ["Individual screenshot", "Not reviewed in this batch"]]
            if row["aliases"]:
                facts.append(["Alternate source spelling", ", ".join(row["aliases"])])
            rec["sections"].extend([
                {"title": "Animal log evidence", "blocks": [{"t": "p", "text": summary, "claim_source": source},
                                                          {"t": "facts", "items": facts}]},
                {"title": "Study and discovery", "blocks": [{"t": "p", "text": method + " " + search, "claim_source": source},
                                                            {"t": "p", "text": "Check the animal log for the registered entry. Hunting is not required for the general animal-study completion counter.", "claim_source": {"name": "PowerPyx", "url": CHECKLIST}}]}
            ])
        names[norm(name)].add(key)
    return dict(counts)
