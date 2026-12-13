"""Conservative, offline application of the reviewed Open GTA 6 Map overlay."""
from copy import deepcopy
from math import isfinite
from urllib.parse import urlencode

LEGACY = {"scoop": "Scoop Container", "kittylab": "Kitty Litter Lab",
          "loot": "Yellow Loot Box", "doubloon": "Doubloon",
          "watch": "Luxury Watch", "clothing": "Clothing Pickups",
          "easteregg": "Easter Egg"}
FIELDS = {"id", "kind", "x", "y", "name", "type", "description", "area",
          "region", "confidence", "edition", "real_life", "real_life_lat",
          "real_life_lng", "real_life_street_view_pano", "service", "same_as"}

def number(value):
    return type(value) in (int, float) and isfinite(value)

def valid_row(row, kinds):
    return (isinstance(row, dict) and isinstance(row.get("id"), str)
            and bool(row["id"]) and isinstance(row.get("name"), str)
            and bool(row["name"].strip()) and row.get("kind") in kinds
            and all(number(row.get(k)) and 0 <= row[k] <= 1024 for k in ("x", "y")))

def apply(raw, overlay):
    if overlay.get("schema") != 1:
        raise ValueError("Unsupported Open Map overlay")
    result = deepcopy(raw)
    kinds = {k["key"] for k in result["categories"]["kinds"]}
    ids = {x["id"] for key in ("locations", "places") for x in result[key]}
    if len(ids) != sum(len(result[k]) for k in ("locations", "places")):
        raise ValueError("Duplicate base Open Map identity")
    for key in ("locations", "places"):
        for row in overlay[key]:
            if not valid_row(row, kinds) or set(row) - FIELDS or row["id"] in ids:
                raise ValueError(f"Invalid or duplicate overlay row: {row.get('id')}")
            ids.add(row["id"])
            result[key].append(deepcopy(row))
    by_id = {row["id"]: row for key in ("locations", "places") for row in result[key]}
    for id_, patch in overlay["patches"].items():
        if id_ not in by_id or set(patch) - {"edition"}:
            raise ValueError(f"Invalid Open Map patch: {id_}")
        for key, value in patch.items():
            if not by_id[id_].get(key):
                by_id[id_][key] = value
    for alias, target in overlay["aliases"].items():
        if alias in ids or target not in ids:
            raise ValueError(f"Invalid Open Map alias: {alias}")
        by_id[target].setdefault("upstream_ids", []).append(alias)
    return result

def real_world(row):
    """External map link, not proof of an official match or an in-game location."""
    name = row.get("real_life")
    if not isinstance(name, str) or not name.strip() or row.get("id") == "L304":
        return None
    lat, lng = row.get("real_life_lat"), row.get("real_life_lng")
    pano = row.get("real_life_street_view_pano")
    if isinstance(pano, str) and pano.strip():
        params = {"api": 1, "map_action": "pano", "pano": pano}
        url = "https://www.google.com/maps/@" + "?" + urlencode(params)
    elif number(lat) and number(lng) and -90 <= lat <= 90 and -180 <= lng <= 180:
        url = "https://www.google.com/maps/search/?" + urlencode({"api": 1, "query": f"{lat},{lng}"})
    else:
        url = "https://www.google.com/maps/search/?" + urlencode({"api": 1, "query": name})
    return {"name": name, "url": url, "status": "Community match"}
