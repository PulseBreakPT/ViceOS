"""Search relevance shared conceptually with frontend siteIntelligence.mjs."""
import unicodedata

ALIASES = {
    "cars": "vehicle", "car": "vehicle", "automobiles": "vehicle", "automobile": "vehicle", "vehicles": "vehicle",
    "guns": "weapon", "gun": "weapon", "weapons": "weapon",
    "achievements": "trophy", "achievement": "trophy", "trophies": "trophy",
    "outfits": "clothing", "outfit": "clothing", "cash": "money",
    "collectables": "collectible", "collectibles": "collectible", "collectable": "collectible", "options": "settings",
}

def equivalent(a, b):
    return ALIASES.get(a, a) == ALIASES.get(b, b)

def one_edit(a, b):
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        diff = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
        return len(diff) == 1 or (len(diff) == 2 and diff[1] == diff[0] + 1 and a[diff[0]] == b[diff[1]] and a[diff[1]] == b[diff[0]])
    if len(a) > len(b):
        a, b = b, a
    i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), len(a))
    return a[i:] == b[i + 1:]

def fuzzy_title(query, title):
    q, t = normalize_search(query).split(), normalize_search(title).split()
    if not q or len(q) > 8 or not t:
        return -1
    if all(any(equivalent(x, y) for y in t) for x in q):
        return 5
    if all(any(equivalent(x, y) or (min(len(x), len(y)) >= 4 and one_edit(x, y)) for y in t) for x in q):
        return 6
    return -1

def contextual_facets(rows, filters):
    """Count each facet against the search and all other selected dimensions."""
    result = {}
    for row in rows:
        values = row.get("facets") or {}
        failed = [key for key, allowed in filters.items() if str(values.get(key, "")) not in allowed]
        if len(failed) > 1:
            continue
        for key, value in values.items():
            if value is None or value == "" or (failed and key != failed[0]):
                continue
            bucket = result.setdefault(key, {})
            value = str(value)
            bucket[value] = bucket.get(value, 0) + 1
    return result

def normalize_search(value):
    decomposed = unicodedata.normalize("NFKD", str(value or ""))
    chars = (c.lower() if c.isalnum() else " " for c in decomposed
             if not unicodedata.category(c).startswith("M"))
    return " ".join("".join(chars).split())

def search_relevance(query, title, secondary=""):
    q, t, s = map(normalize_search, (query, title, secondary))
    if not q:
        return -1
    if t == q:
        return 0
    if t.startswith(q):
        return 1
    if q in t:
        return 2
    tokens = q.split()
    if all(x in t for x in tokens):
        return 3
    if all(x in t + " " + s for x in tokens):
        return 4
    return fuzzy_title(q, t)
