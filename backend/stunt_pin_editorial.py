"""Optional, exact-identity gameplay notes for existing in-game map pins."""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

DATA = Path(__file__).parent / "data" / "stunt_pin_notes.json"
CREATOR = "HarryNinetyFour · GTA VI gameplay"


def add_notes(pins, rows=None):
    rows = json.loads(DATA.read_text(encoding="utf-8")) if rows is None else rows
    by_id = {pin["id"]: pin for pin in pins if pin["kind"] == "stunt"}
    matched = set()
    for row in rows:
        key = row["id"]
        pin = by_id.get(key)
        ref = row["source"]
        url = urlsplit(ref["url"])
        if (not pin or key in matched or pin["name"] != row["name"]
                or not re.fullmatch(r"stunt-jump-[0-9]{3}", key)
                or not 70 <= len(row["description"]) <= 300
                or ref["name"] != CREATOR or url.scheme != "https"
                or url.netloc != "www.youtube.com" or url.path != "/watch" or url.fragment
                or not re.fullmatch(r"v=qBVzHjqIE_0&t=[0-9]+s", url.query)):
            raise ValueError(f"Unverified stunt pin note: {key}")
        matched.add(key)
        # Keep a future upstream description or attribution; do not overwrite
        # better documentation or accidentally relabel the source of a pin.
        if not pin.get("description") and not pin.get("reference_source"):
            pin["description"] = row["description"]
            pin["reference_source"] = dict(ref)
    return matched
