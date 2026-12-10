"""Reviewed guide text for existing BASE challenges and Knife Flight map pins."""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit, unquote

DATA_DIR = Path(__file__).parent / "data"
BASE_GUIDE = ("PowerPyx: GTA VI BASE jump list", "https://www.powerpyx.com/gta-6-all-base-jump-locations/")
KNIFE_GUIDE = ("PowerPyx · GTA VI Knife Flight", "https://www.powerpyx.com/gta-6-all-knife-flight-locations/")


def valid_reference(key, name, reference):
    u = urlsplit(reference["url"])
    if u.scheme != "https":
        return False
    if key.startswith("base-jump-"):
        return (reference["name"] == "PS5Trophies · GTA VI BASE jump"
                and u.netloc == "www.youtube.com" and u.path == "/watch" and not u.fragment
                and re.fullmatch(r"v=mCiDsn9LMkQ&t=[0-9]+s", u.query))
    label = re.sub(r"^Knife Flight: | Knife Flights?$", "", name)
    if key == "knife-flight-030":
        label = "Aurium Condominiums"
    return (reference["name"] == KNIFE_GUIDE[0] and u.netloc == "www.powerpyx.com"
            and u.path == "/gta-6-all-knife-flight-locations/" and not u.query
            and unquote(u.fragment) == ":~:text=" + label)


def add_flight_notes(pins, rows=None):
    if rows is None:
        rows = json.loads((DATA_DIR / "flight_pin_notes.json").read_text(encoding="utf-8"))
    by_id = {pin["id"]: pin for pin in pins if pin["kind"] in {"basejump", "knife"}}
    seen = set()
    for row in rows:
        key = row["id"]
        pin = by_id.get(key)
        expected = "basejump" if key.startswith("base-jump-") else "knife"
        if (not pin or key in seen or pin["kind"] != expected or pin["name"] != row["name"]
                or not re.fullmatch(r"(?:base-jump|knife-flight)-[0-9]{3}", key)
                or not 75 <= len(row["description"]) <= 300
                or not valid_reference(key, row["name"], row["source"])):
            raise ValueError(f"Unverified flight note: {key}")
        seen.add(key)
        if not pin.get("description") and not pin.get("reference_source"):
            pin["description"] = row["description"]
            pin["reference_source"] = dict(row["source"])
    return seen


def restore_flight_guides(records, entities):
    rows = json.loads((DATA_DIR / "flight_display_guides.json").read_text(encoding="utf-8"))
    by_key = {(e["category"], e["slug"]) for e in entities}
    allowed = {("activities", s) for s in ("basejump", "knife", "parachute")}
    for row in rows:
        key = (row["key"], row["slug"])
        if key not in allowed or key not in by_key:
            raise ValueError(f"Flight guide must target a real catalogue identity: {key}")
        previous = records.get(key)
        if previous is None:
            records[key] = row
            continue
        if key == ("activities", "parachute") and [s["title"] for s in previous["sections"]] == ["Catalogue reference"]:
            # New catalogue identity; replace its generated count-only stub.
            records[key] = {**row, "source": previous["source"],
                            "sources": [previous["source"], *row["sources"]]}
            continue
        headings = {section["title"] for section in previous.setdefault("sections", [])}
        previous["sections"].extend(section for section in row["sections"] if section["title"] not in headings)
        sources = previous.setdefault("sources", [])
        seen_urls = {source["url"] for source in sources}
        sources.extend(source for source in row["sources"] if source["url"] not in seen_urls)
