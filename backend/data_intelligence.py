"""Conservative, offline GTA VI source reconciliation and reviewed map staging."""
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import unicodedata
from urllib.parse import urlsplit

MAX_BYTES = 8 * 1024 * 1024
MAX_ROWS = 30_000
SLUG = re.compile(r"[a-z0-9][a-z0-9_-]{0,179}\Z", re.I | re.ASCII)
KINDS = {"vehicles", "weapons", "missions", "trophies", "cheats", "challenges", "locations", "collectibles"}
CORE = KINDS - {"locations", "collectibles"}
POLICIES = {"reviewed_import", "reference_only", "conditional", "permission_required"}


class DataError(ValueError):
    """Input rejected before writes to staging or content."""


def key_object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise DataError("Duplicate JSON key")
        out[key] = value
    return out


def reject_nonfinite(_value):
    raise DataError("Non-finite JSON number")


def read_document(path):
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise DataError("Input exceeds the size limit")
    try:
        return json.loads(raw, object_pairs_hook=key_object, parse_constant=reject_nonfinite), sha256(raw).hexdigest()
    except (RecursionError, UnicodeError, json.JSONDecodeError) as err:
        raise DataError("Invalid UTF-8 JSON") from err


def identifier(value):
    if not isinstance(value, str) or not SLUG.fullmatch(value):
        raise DataError("Invalid item identifier")
    return value


def text(value, limit=500):
    if not isinstance(value, str) or not value.strip() or len(value) > limit or any(ord(c) < 32 for c in value):
        raise DataError("Invalid text field")
    return value


def local_position(row, keys=("x", "y"), bound=1024):
    xy = []
    for key in keys:
        v = row.get(key)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= bound:
            raise DataError("Position outside the documented coordinate space")
        xy.append(v)
    return tuple(xy)


def name_key(value):
    value = unicodedata.normalize("NFKD", text(value)).casefold()
    return "".join(c for c in value if c.isalnum())


def https_url(value, *, host=None):
    value = text(value, limit=2000)
    if any(c.isspace() for c in value) or "\\" in value:
        raise DataError("Unsafe evidence URL")
    try:
        url = urlsplit(value)
        if url.scheme != "https" or not url.hostname or url.username or url.password or url.port not in {None, 443}:
            raise DataError("Unsafe evidence URL")
        if host is not None and url.hostname != host:
            raise DataError("Unexpected source hostname")
    except ValueError as err:
        raise DataError("Invalid evidence URL") from err
    return value


def index_rows(rows, field):
    if not isinstance(rows, list) or not rows or len(rows) > MAX_ROWS:
        raise DataError("Dataset must have a bounded, non-empty row list")
    out = {}
    for r in rows:
        if not isinstance(r, dict):
            raise DataError("Row must be an object")
        k = identifier(r.get(field))
        if k in out:
            raise DataError(f"Duplicate row identifier: {k}")
        name_key(r.get("name"))
        out[k] = r
    return out


def validate_registry(doc):
    if not isinstance(doc, dict) or doc.get("schema_version") != 1 or not isinstance(doc.get("sources"), list):
        raise DataError("Unknown source registry schema")
    seen = set()
    for source in doc["sources"]:
        if not isinstance(source, dict):
            raise DataError("Invalid source record")
        uid = identifier(source.get("id"))
        if uid in seen or source.get("policy") not in POLICIES:
            raise DataError("Duplicate source ID or unknown import policy")
        seen.add(uid)
        for key in ("name", "attribution", "limitation"):
            text(source.get(key))
        https_url(source.get("url"))
        if source.get("licence_url"):
            https_url(source["licence_url"])
        try:
            date.fromisoformat(source["checked"])
        except (ValueError, KeyError, TypeError) as err:
            raise DataError("Invalid date in source registry") from err
        if source["policy"] == "reviewed_import":
            for key in ("licence", "licence_url", "revision"):
                text(source.get(key))
            for variant, digest in source.get("sha256", {}).items():
                if variant not in {"locations", "places"} or not re.fullmatch(r"[a-f0-9]{64}", digest):
                    raise DataError("Invalid pinned snapshot digest")
    if set(doc.get("legacy_static_release_blockers", [])) - seen:
        raise DataError("Unknown release blocker source")


def compare_catalogue(incoming, baseline, kind):
    if kind not in CORE:
        raise DataError("Unsupported core catalogue")
    prefix = f"https://gtatown.com/creators/data/{kind}"
    if not isinstance(incoming, dict) or not isinstance(baseline, dict) or incoming.get("url") != prefix:
        raise DataError("Creator catalogue source or type mismatch")
    old = index_rows(baseline.get("entries"), "slug")
    new = index_rows(incoming.get("entries"), "slug")
    fields = incoming.get("fields")
    if not isinstance(fields, list) or not all(isinstance(k, str) for k in fields) or set(fields) != set(baseline.get("fields", [])):
        raise DataError("Creator catalogue schema drift")
    if incoming.get("count") != len(new):
        raise DataError("Creator row count mismatch")
    names = defaultdict(set)
    for k, item in old.items():
        names[name_key(item["name"])].add(k)
    output = {"rows": len(new), "identical": 0, "changed": 0, "new_unverified": 0, "possible_alias": 0,
              "not_in_source": len(old.keys() - new.keys()), "field_conflicts": Counter(), "review": []}
    for k, row in sorted(new.items()):
        if set(row) != set(fields):
            raise DataError("Creator row fields do not match schema")
        https_url(row.get("url"), host="gtatown.com")
        if k not in old:
            matches = sorted(names[name_key(row["name"])])
            status = "possible_alias" if matches else "new_unverified"
            output[status] += 1
            if len(output["review"]) < 40:
                output["review"].append({"slug": k, "status": status, "candidate_ids": matches[:6]})
            continue
        changed = sorted(f for f in set(row) | set(old[k]) if row.get(f) != old[k].get(f))
        if not changed:
            output["identical"] += 1
        else:
            output["changed"] += 1
            output["field_conflicts"].update(changed)
            if len(output["review"]) < 40:
                output["review"].append({"slug": k, "status": "changed", "fields": changed})
    return output


class PlaceIndex:
    def __init__(self, pins):
        self.by_id = index_rows(pins, "id")
        self.by_name = defaultdict(list)
        self.grid = defaultdict(list)
        for pin in pins:
            self.by_name[name_key(pin["name"])].append(pin["id"])
            x, y = local_position(pin)
            self.grid[int(x // 4), int(y // 4)].append((x, y, pin["id"]))

    def near(self, x, y):
        cell_x, cell_y = int(x // 4), int(y // 4)
        return sorted(k for i in range(cell_x - 1, cell_x + 2) for j in range(cell_y - 1, cell_y + 2)
                      for px, py, k in self.grid[i, j] if math.hypot(px - x, py - y) <= 4)


def compare_compiled_map(doc, index, kind):
    if kind not in {"locations", "collectibles"} or not isinstance(doc, dict) or doc.get("url") != f"https://gtatown.com/creators/data/{kind}":
        raise DataError("Not a recognized creator map document")
    entries = index_rows(doc.get("entries"), "slug")
    if doc.get("count") != len(entries):
        raise DataError("Compiled map row count mismatch")
    counts = Counter()
    for slug, row in entries.items():
        https_url(row.get("url"), host="gtatown.com")
        xy = row.get("map_x"), row.get("map_y")
        if any(v is not None for v in xy):
            if None in xy:
                counts["incomplete_coordinate_pairs"] += 1
            else:
                local_position(row, ("map_x", "map_y"), 65536)
        source_id = re.search(r"(?:^|-)l(\d+)$", slug, re.I)
        matches = index.by_name[name_key(row["name"])]
        ids = [slug] + ([f"place-L{source_id[1]}"] if source_id else [])
        id_candidates = {key for key in ids if key in index.by_id}
        if id_candidates:
            counts["id_and_name" if id_candidates.intersection(matches) else "id_needs_context"] += 1
        elif len(matches) == 1:
            counts["name_only"] += 1
        elif matches:
            counts["ambiguous_name"] += 1
        else:
            counts["unresolved"] += 1
    return {"rows": len(entries), "candidates": dict(counts), "approved": 0,
            "note": "The compiled file is not licensed by GTA Town. Match candidates are not duplicate decisions; no map coordinates are copied or guessed."}


def plan_ogm(incoming, existing, all_pins, selection_kind):
    new = index_rows(incoming, "id")
    old = index_rows(existing, "id")
    index = PlaceIndex(all_pins)
    results = {}
    candidates = {}
    for item_id, item in sorted(new.items()):
        x, y = local_position(item)
        if item_id in old:
            results[item_id] = "identical" if item == old[item_id] else "existing_changed_review"
            continue
        # A distinct nearby marker might be legitimate, but is never approved mechanically.
        same_name = index.by_name[name_key(item["name"])]
        if same_name or index.near(x, y):
            results[item_id] = "identity_review"
            continue
        # Newly published data is opt-in. Carry factual geometry only, not photo or text rights.
        fields = {"id": item_id, "name": text(item["name"]), "x": x, "y": y, "kind": identifier(item.get("kind"))}
        for key in ("area", "type"):
            if item.get(key):
                fields[key] = text(item[key])
        fields.update({"description": "", "confidence": "community",
                       "source_urls": [f"https://fbritoferreira.github.io/gta6/{'l/' if selection_kind == 'locations' else '?id='}{item_id}"]})
        if selection_kind == "places":
            fields.update({"real_life": "", "service": ""})
        results[item_id] = "distinct_reviewed_import_candidate"
        candidates[item_id] = fields
    return old, candidates, Counter(results.values()), len(old.keys() - new.keys())


def assert_distinct_selection(old_index, selected, all_pins):
    spatial = PlaceIndex(all_pins)
    seen_names, seen_xy = set(), []
    for item in selected:
        uid, name = item["id"], name_key(item["name"])
        x, y = local_position(item)
        if uid in old_index or uid in spatial.by_id or f"place-{uid}" in spatial.by_id:
            raise DataError("Approved ID already exists")
        if name in seen_names or spatial.by_name[name] or spatial.near(x, y) or any(math.hypot(px - x, py - y) <= 4 for px, py in seen_xy):
            raise DataError("Selected candidates overlap; review manually")
        seen_names.add(name)
        seen_xy.append((x, y))


def project_game_xy(gx, gy):
    """The documented Open GTA 6 Map game-to-canvas conversion."""
    result = []
    for value, orientation in ((gx, 1), (gy, -1)):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not -16384 <= value <= 16384:
            raise DataError("Unrecognized GTADB game coordinate")
        result.append((16384 + orientation * value) / 32)
    return tuple(result)


def verify_gtadb_review(snapshot, review, index, origin):
    """Validate a reviewed, attributed plan against its original licensed evidence."""
    if not isinstance(snapshot, dict) or not isinstance(review, dict) or review.get("source") != origin:
        raise DataError("GTADB review source mismatch")
    try:
        date.fromisoformat(review.get("checked"))
    except (ValueError, TypeError) as err:
        raise DataError("GTADB review requires a checked date") from err
    results = []
    seen = set()
    for group in ("additions", "existing"):
        batch = review.get(group)
        if not isinstance(batch, list) or len(batch) > 200:
            raise DataError("Unbounded GTADB review batch")
        for claim in batch:
            if not isinstance(claim, dict):
                raise DataError("Malformed landmark claim")
            ref = identifier(claim.get("source_id"))
            if not re.fullmatch(r"L\d+", ref) or ref in seen:
                raise DataError("Ambiguous GTADB source ID")
            seen.add(ref)
            entry = snapshot.get(ref)
            if not isinstance(entry, list) or len(entry) < 7 or not isinstance(entry[1], list) or len(entry[1]) != 2:
                raise DataError("GTADB record missing original coordinates")
            label = text(entry[0])
            x, y = project_game_xy(*entry[1])
            text(claim.get("description"), 1000)
            if group == "additions":
                name = text(claim.get("name"))
                if name_key(name) != name_key(label.split(",")[0]) or [claim.get("game_x"), claim.get("game_y")] != entry[1]:
                    raise DataError("Addition is not an exact source match")
                if not isinstance(entry[6], list) or any(t in entry[6] for t in ("unconfirmed", "demolished")):
                    raise DataError("GTADB flags this addition for manual review")
                pid = f"place-{ref}"
                old = index.by_id.get(pid)
                if old:
                    if name_key(old["name"]) != name_key(name) or math.hypot(old["x"] - x, old["y"] - y) > 0.1:
                        raise DataError("Existing pin ID conflicts with the original")
                    outcome = "already_added"
                elif index.by_name[name_key(name)]:
                    raise DataError("Name already present under a different map ID")
                else:
                    outcome = "addition_verified"
            else:
                pid = identifier(claim.get("id"))
                old = index.by_id.get(pid)
                if not old or pid not in index.near(x, y):
                    raise DataError("Reviewed reference is not close to the right map pin")
                outcome = "reference_verified"
            results.append({"pin": pid, "external_id": ref, "status": outcome, "source": origin,
                            "game_coordinates": entry[1], "reviewed_fields": ["name", "coordinates", "description"] if group == "additions" else ["description"],
                            "evidence": "Community landmark dataset; commentary is reviewed separately."})
    return results
