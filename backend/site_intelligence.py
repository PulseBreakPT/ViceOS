"""Search relevance shared conceptually with frontend siteIntelligence.mjs."""
import unicodedata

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
    return -1
