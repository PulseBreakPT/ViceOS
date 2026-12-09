"""Stage exactly 100 existing, unambiguous vehicles from an explicitly CC BY dataset.

No catalogue changes or automatic publication. Only licensed reference fields;
never copy prose, images or rankings. A community report is not direct gameplay proof.
"""
from collections import defaultdict, Counter
import json
from hashlib import sha256
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from data_intelligence import DataError, read_document, text

SOURCE = "https://leonidabay.com/datos/vehiculos.json"
LICENSE = "https://creativecommons.org/licenses/by/4.0/"
GANG_SOURCE = "https://gta6gang.com/data/vehicles.json"

def tokens(s):
    if not isinstance(s, str):
        return []
    s = unicodedata.normalize("NFKD", s.casefold())
    return re.findall(r"[a-z0-9]+", "".join(c for c in s if not unicodedata.combining(c)))

def key(name, maker):
    brand = tokens(maker)
    model = tokens(name)
    if not brand or not model:
        return None
    positions = [i for i in range(len(model) - len(brand) + 1) if model[i:i+len(brand)] == brand]
    if len(positions) > 1:
        return None
    if positions:
        i = positions[0]
        model = model[:i] + model[i+len(brand):]
    return (tuple(brand), tuple(model)) if model else None

def exact_url(value, host, prefix):
    if not isinstance(value, str) or not re.fullmatch(r"https://" + re.escape(host) + re.escape(prefix) + r"[A-Za-z0-9_-]+(?:\.html)?", value):
        raise DataError("Unexpected record URL")
    return value

def select(bay, gang, catalogue, existing):
    if bay.get("licencia") != LICENSE or bay.get("actualizado") != "2026-12-08":
        raise DataError("Unexpected Leonida Bay license or revision; re-review")
    if gang.get("license") != LICENSE or gang.get("generated") != "2026-11-28":
        raise DataError("Unexpected GTA6Gang license or revision; re-review")
    rows, gangrows = bay["filas"], gang["rows"]
    if bay.get("total") != len(rows) or gang.get("row_count") != len(gangrows):
        raise DataError("Source count mismatch")
    indexed, other, current = defaultdict(list), defaultdict(list), defaultdict(list)
    for row in rows:
        k = key(row.get("nombre_en"), row.get("fabricante"))
        if k:
            indexed[k].append(row)
    for row in gangrows:
        k = key(row.get("name"), row.get("make"))
        if k:
            other[k].append(row)
    for row in catalogue:
        k = key(row.get("name"), row.get("manufacturer"))
        if k:
            current[k].append(row)
    candidates, skipped = [], Counter()
    for k, entries in current.items():
        if len(entries) != 1 or len(indexed.get(k, [])) != 1:
            skipped["ambiguous_or_unmatched"] += 1
            continue
        row, source = entries[0], indexed[k][0]
        if row.get("spoiler") or str(row.get("class", "")).startswith("Standout:") or source.get("estado") != "juego":
            skipped["spoiler_variant_or_unverified"] += 1
            continue
        if source.get("fecha_comprobacion") != "2026-12-08":
            continue
        loc = source.get("donde_aparece")
        fee = source.get("precio_registro_dolares_juego")
        inspiration = source.get("modelo_real_en")
        if not loc or not isinstance(loc, str) or len(loc) > 350:
            continue
        if fee in (None, ""):
            fee = None
        elif not re.fullmatch(r"[0-9]{1,9}", str(fee)) or int(fee) <= 0:
            continue
        else:
            fee = int(fee)
        if inspiration is not None and (not isinstance(inspiration, str) or len(inspiration) > 350):
            continue
        url = exact_url(source["url_en"], "leonidabay.com", "/en/vehicles/")
        result = {"slug": row["slug"], "name": row["name"], "manufacturer": row["manufacturer"],
                  "source_name": source["nombre_en"], "source_url": url,
                  "location": text(loc, 350), "registration": fee,
                  "inspiration": text(inspiration, 350) if inspiration else None,
                  "source_class": text(source["clase_en"], 150),
                  "upstream_note": text(source["fuente_en"], 300)}
        # A second catalogue can support identity, but not the price/location or an independent claim.
        if len(other.get(k, [])) == 1:
            g = other[k][0]
            result["secondary"] = {"name": text(g["name"]), "source": text(g["source"]), "url": text(g["source_url"], 1000)}
        candidates.append(result)
    # Favor new editorial dossiers with a positive fee and corroborating identity.
    candidates.sort(key=lambda r: (r["slug"] in existing, not bool(r["secondary"] if "secondary" in r else None),
                                    r["registration"] is None, r["inspiration"] is None, r["slug"]))
    if len(candidates) < 100:
        raise DataError(f"Only {len(candidates)} eligible rows; refusing to invent or pad to 100")
    return candidates[:100], len(candidates), dict(skipped)

if __name__ == "__main__":
    bay, b_hash = read_document(sys.argv[1])
    gang, g_hash = read_document(sys.argv[2])
    catalogue, _ = read_document(ROOT / "backend/data/gtatown_vehicles.json")
    existing = {p.stem for p in (ROOT / "backend/content/records/vehicles").glob("*.json")}
    rows, eligible, skipped = select(bay, gang, catalogue["entries"], existing)
    output = {"schema_version": 1, "game": "gta-vi", "source": SOURCE, "licence": LICENSE,
              "revision": "2026-12-08", "sha256": b_hash, "secondary_sha256": g_hash,
              "eligible": eligible, "skipped": skipped, "rows": rows}
    print("BATCH_BEGIN")
    print(json.dumps({k:v for k,v in output.items() if k != "rows"}, ensure_ascii=True))
    for row in rows:
        print("BATCH_ROW " + json.dumps(row, ensure_ascii=True, separators=(",",":")))
    print("BATCH_END")
