"""HUB dossier references. Do not copy restricted third-party datasets or embed unreviewed media."""
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

DATA = Path(__file__).parent / "data"
REVISION = "fa199cc412d1ef2db51bf594ffde01d658455d64"
CREDITS = "https://www.rockstargames.com/VI/credits"
HUB = "https://github.com/PulseBreakPT/hub/blob/" + REVISION + "/backend/data/"
ALIASES = {"andrew":"andrew-chucks", "dr-bill":"doctor-bill",
           "cast-katerina-rosselli":"katerina-rosselli", "donnie":"donnie-carter",
           "dunk":"dunk-porter"}
# The Hitman credit alone does not establish that the character is Niko Bellic.
# Never join these identities on a shared performer.
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def norm(value):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", str(value or "").casefold()))


def https(value):
    if not isinstance(value, str):
        return False
    try:
        p = urlsplit(value)
        return p.scheme == "https" and bool(p.hostname) and not p.username and not p.password
    except ValueError:
        return False


def load_rows():
    result = {}
    for kind in ("character", "vehicle"):
        rows = []
        for part in (1, 2):
            doc = json.loads((DATA / f"hub_{kind}_refs_{part}.json").read_text(encoding="utf-8"))
            if doc["revision"] != REVISION:
                raise ValueError("Unexpected HUB revision")
            rows.extend(doc["rows"])
        if len({r["slug"] for r in rows}) != len(rows):
            raise ValueError(f"Duplicate HUB {kind} slug")
        result[kind + "s"] = rows
    return result


def append_source(rec, url, label):
    if not https(url):
        return False
    sources = rec.setdefault("sources", [])
    if any(s.get("url") == url for s in sources):
        return False
    sources.append({"name": label, "url": url})
    return True


def paragraph(rec, title, value, spoiler=False):
    sections = rec.setdefault("sections", [])
    if not value or any(value == b.get("text") for s in sections for b in s.get("blocks", [])):
        return False
    if any(s["title"] == title for s in sections):
        return False
    sections.append({"title":title,"spoiler":spoiler,"blocks":[{"t":"p","text":value}]})
    return True


def overlay(records, base, data=None):
    rows = load_rows() if data is None else data
    base_by_id = {(e["category"], e["slug"]): e for e in base}
    names = defaultdict(set)
    performers = defaultdict(set)
    for identity, e in base_by_id.items():
        names[(identity[0], norm(e.get("name")))].add(identity)
    for identity, rec in records.items():
        names[(identity[0], norm(rec.get("name")))].add(identity)
        actor = rec.get("entity", {}).get("extra", {}).get("actor")
        if identity[0] == "characters" and actor:
            performers[norm(actor)].add(identity)
    counts = Counter()
    seen = set()
    for category in ("characters", "vehicles"):
        for row in rows.get(category, []):
            slug, name = row["slug"], row["name"]
            source = row["source"]
            if not SLUG.fullmatch(slug) or not name or not source.startswith(HUB):
                counts["invalid"] += 1
                continue
            identity = category, slug
            if identity in seen:
                raise ValueError("Repeated source identity")
            seen.add(identity)
            target = None
            title_matches = names[(category, norm(name))]
            if identity in title_matches:
                target = identity
            elif category == "characters" and slug in ALIASES:
                candidate = category, ALIASES[slug]
                credit = row.get("credit") or {}
                actor_matches = performers[norm(credit.get("performer"))]
                if actor_matches == {candidate}:
                    target = candidate
            elif identity not in records and identity not in base_by_id and len(title_matches) == 1:
                target = next(iter(title_matches))
            # Create an independently identified source-linked cast role only when the
            # credit label matches the displayed name and no existing actor or name collides.
            if target is None and category == "characters":
                credit = row.get("credit") or {}
                actor = credit.get("performer")
                official_link = any(isinstance(s, str) and (s == CREDITS or s.startswith(CREDITS + "#")) for s in row.get("sources", []))
                if (identity not in records and identity not in base_by_id and not title_matches
                        and actor and norm(credit.get("role")) == norm(name) and official_link
                        and not performers[norm(actor)]):
                    summary = f"The HUB cast snapshot lists {name} as a credited role. Individual story details and appearance are not independently confirmed."
                    records[identity] = {"key":category,"slug":slug,"name":name,
                        "kicker":"Credited role","summary":summary,"status":"community",
                        "source":{"name":"HUB cast snapshot","url":source},"metrics":[],"sections":[],"sources":[],
                        "entity":{"subtitle":"Credited role","spoiler":True,"facets":{"role":"Credited role"},
                                  "extra":{"actor":actor,"relations":[],"portrait_status":"missing"}}}
                    names[(category, norm(name))].add(identity)
                    performers[norm(actor)].add(identity)
                    target = identity
                    counts["new_cast_roles"] += 1
            if target is None:
                counts[category + "_unresolved"] += 1
                continue
            if target not in records:
                e = base_by_id[target]
                records[target] = {"key":category,"slug":target[1],"name":e["name"],
                    "summary":None,"status":e.get("status","community"),
                    "source":e.get("source") or {"name":"HUB dossier","url":source},
                    "sections":[],"metrics":[],"sources":[]}
                counts[category + "_new_sheets"] += 1
            rec = records[target]
            counts[category + "_linked"] += 1
            append_source(rec, rec["source"].get("url"), rec["source"].get("name","Existing source"))
            append_source(rec, source, "HUB · individual dossier evidence")
            if category == "characters":
                for url in row.get("sources", []):
                    if https(url):
                        append_source(rec, url, "HUB reference · " + urlsplit(url).hostname)
                # Retain authors' original HUB summary as community editorial only.
                # Do not replace the independently reviewed biography or official status.
                summary = row.get("summary", "").strip()
                if summary:
                    paragraph(rec, "HUB character notes",
                              "HUB editorial reference (not independently reverified): " + summary,
                              spoiler=bool(row.get("spoiler")) or bool(rec.get("entity", {}).get("spoiler")))
                credit = row.get("credit")
                if credit and target[0] == "characters":
                    actor = rec.get("entity", {}).get("extra", {}).get("actor")
                    if actor and norm(actor) == norm(credit["performer"]):
                        append_source(rec, CREDITS, "Rockstar Games cast credits")
                        if not any(s["title"] == "Cast credit" for s in rec["sections"]):
                            paragraph(rec, "HUB cast reference", f"The HUB credits snapshot lists {credit['role']} — {credit['performer']}. Check the linked publisher cast list for confirmation.", True)
                for photo in row.get("photos", []):
                    if https(photo.get("url")) and https(photo.get("source")):
                        append_source(rec, photo["source"], "Portrait evidence · " + str(photo.get("credit","Source")))
                        if append_source(rec, photo["url"], "View referenced portrait externally"):
                            counts["portrait_links"] += 1
            else:
                append_source(rec, row.get("reference"), "Data: GTA Town · individual vehicle reference")
                append_source(rec, row.get("crosscheck"), "Individual vehicle cross-reference")
                if row.get("photo_reference") and https(row["photo_reference"]):
                    if append_source(rec, row["photo_reference"], "View referenced vehicle image externally"):
                        counts["vehicle_image_links"] += 1
                if not rec["sections"]:
                    paragraph(rec, "Vehicle identification",
                              f"{rec['name']} is a catalogue entry. The linked individual HUB review and source record can be used to cross-check the exact model. Existing ViceOS statistics and specifications remain unchanged.")
            if not rec["sections"]:
                paragraph(rec, "Documentation status", "The linked source lists this role. No independent biography or portrait verification is claimed.")
            refs = rec.setdefault("hub_dossier_references", [])
            if not any(r["source_slug"] == slug for r in refs):
                refs.append({"revision":REVISION,"source_slug":slug,"source":source})
    return dict(counts)
