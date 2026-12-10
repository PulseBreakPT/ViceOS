"""Reconcile the in-game dive checklist with existing ViceOS map identities."""

import json
from pathlib import Path

DATA = Path(__file__).parent / "data" / "underwater_discoveries.json"
GUIDE = "https://www.powerpyx.com/gta-6-all-underwater-discoveries-locations/"
STILLS = "https://www.powerpyx.com/wp-content/uploads/gta-6-underwater-discovery-location-"


def rows():
    return json.loads(DATA.read_text(encoding="utf-8"))


def evidence(row):
    return {"name": "PowerPyx · In-game Exploration map",
            "url": f"{STILLS}{row['map_image']}.jpg"}


def prepare_dives(pins, refs=None):
    """Add context without replacing source text, map IDs or saved progress."""
    refs = rows() if refs is None else refs
    ids = {p["id"]: p for p in pins}
    if ([r["number"] for r in refs] != list(range(1, 34))
            or len({r["pin"] for r in refs}) != 33
            or len({r["name"] for r in refs}) != 33):
        raise ValueError("An underwater discovery is missing or repeated")
    pending, aliases = [], {}
    for r in refs:
        key = r["pin"]
        if r["map_image"] != r["number"] * 2 - 1:
            raise ValueError("Unverified Exploration chart reference")
        p = ids.get(key)
        alias = "dossier" in r
        if not p or (alias and (p["kind"] != "x-easter-egg" or p["name"] != r["local_name"]
                                or not r["dossier"].startswith("secrets/")
                                or not r["dossier"].endswith("-" + key))) or (
                                    not alias and p["kind"] != "underwater"):
            raise ValueError(f"Unverified dive identity: {key}")
        if alias:
            aliases[key] = {"layer": "underwater", "name": r["name"]}
        if r.get("note"):
            pending.append((p, r))
    if len(aliases) != 8:
        raise ValueError("Underwater aliases must resolve to eight existing sites")
    for p, r in pending:
        if not p.get("description"):
            p["description"] = r["note"]
            p["reference_source"] = evidence(r)
        elif "dossier" in r:
            p["discovery"] = {"name": r["name"], "note": r["note"], "source": evidence(r)}
    return aliases


def add_dive_sections(dossiers):
    refs = rows()
    guide = dossiers["collectibles/underwater"]
    guide["sections"].append({
        "title": "All 33 in-game discoveries",
        "blocks": [
            {"t": "p", "text": "The ViceOS Underwater Discovery layer includes all 33 discoveries in the in-game list. Eight are also shown in Secrets; both layers use the same markers and found state. For Freighter Wreck, use the existing Sunken Cargo Ship waypoint as an approach reference and check the in-game Exploration chart for the discovery."},
            {"t": "list", "track": False, "items": [
                {"title": r["name"], **({"ref": r["dossier"].split("/")} if "dossier" in r else {}),
                 "text": "Mapped in ViceOS." if r["name"] != "Freighter Wreck" else "Approach waypoint from the existing Secrets map point; use the in-game chart to confirm the trigger.", "claim_source": evidence(r)}
                for r in refs
            ]},
        ],
    })
    for r in refs:
        if "dossier" not in r:
            continue
        d = dossiers[r["dossier"]]
        if d["name"] != r["local_name"] or d.get("spoiler"):
            raise ValueError(f"Unexpected dive dossier: {r['dossier']}")
        d["sections"].append({"title": "Underwater discovery",
                              "blocks": [{"t": "p", "text": r["note"], "claim_source": evidence(r)}]})
