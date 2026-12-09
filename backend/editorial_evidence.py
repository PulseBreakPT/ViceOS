"""Reviewed field evidence and relationships for the isolated editorial profile."""
from collections import defaultdict
from datetime import date
from pathlib import Path

from data_intelligence import DataError, https_url, identifier, read_document, text

INPUT = Path(__file__).parent / "data" / "editorial_evidence_review.json"
SOURCES = {
    "rockstar-ultimate": "https://www.rockstargames.com/VI/editions/ultimate-edition",
    "rockstar-gta-plus": "https://www.rockstargames.com/VI/gta-plus",
}
STATES = {"official", "unverified", "conflicting"}
FIELDS = {"name", "summary", "manufacturer", "type", "edition", "story"}
REQUIRED_FIELDS = FIELDS - {"story"}


def list_of(data, key, upper=100):
    value = data.get(key)
    if not isinstance(value, list) or not value or len(value) > upper:
        raise DataError(f"Invalid editorial list: {key}")
    return value


def checked(value):
    try:
        if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
            raise ValueError()
    except ValueError as err:
        raise DataError("Invalid reviewed date") from err
    return value


def source_for(claim):
    source_id = identifier(claim.get("source_id"))
    url = SOURCES.get(source_id)
    if not url:
        raise DataError("Evidence source is not registered")
    locus = text(claim.get("locus"), 180)
    return {"source_id": source_id, "name": "Rockstar Games", "url": https_url(url, host="www.rockstargames.com"),
            "locus": locus, "checked": checked(claim.get("checked")), "status": "official",
            "scope": "Grand Theft Auto VI promotional material; not a licence for game art."}


def load_review():
    return read_document(INPUT)[0]


def generate(doc):
    """Emit only reviewed text. A rejected or ambiguous claim never reaches search."""
    if not isinstance(doc, dict) or doc.get("schema_version") != 1 or doc.get("game") != "gta-vi":
        raise DataError("Unsupported game or evidence schema")
    edition_group = {}
    catalogue, dossiers = {}, {}
    public_claims, withheld_claims = 0, 0
    for article in list_of(doc, "editorials"):
        if not isinstance(article, dict) or article.get("category") != "vehicles":
            raise DataError("Unreviewed editorial category")
        slug = identifier(article.get("slug"))
        if slug in catalogue:
            raise DataError("Duplicate editorial identity")
        published, body, claim_ids, conflicted = {}, [], set(), set()
        for claim in list_of(article, "claims", upper=40):
            if not isinstance(claim, dict):
                raise DataError("Malformed field claim")
            claim_id = identifier(claim.get("id"))
            field, state = claim.get("field"), claim.get("status")
            if not isinstance(field, str) or not isinstance(state, str) or field not in FIELDS or state not in STATES or claim_id in claim_ids:
                raise DataError("Unknown field, evidence state, or duplicate claim")
            claim_ids.add(claim_id)
            if state != "official":
                withheld_claims += 1
                if state == "conflicting" and field != "story":
                    conflicted.add(field)
                continue
            value = text(claim.get("text"), 1000)
            evidence = source_for(claim)
            if field == "story":
                title = text(claim.get("title"), 90)
                body.append({"title": title, "blocks": [{"t": "p", "text": value, "claim_source": evidence}]})
            elif field in published:
                raise DataError("An active field has multiple candidates; resolve before staging")
            else:
                published[field] = (value, evidence)
            public_claims += 1
        if conflicted & published.keys():
            raise DataError("A published field has unresolved conflicting evidence")
        if not REQUIRED_FIELDS <= published.keys() or not body:
            raise DataError("Editorial is missing a source-backed headline, facet, or section")
        scalars = {key: pair[0] for key, pair in published.items()}
        edition_group[slug] = published["edition"]
        name, lead = scalars["name"], scalars["summary"]
        primary = published["summary"][1]
        record_source = {"name": primary["name"], "url": primary["url"], "licence": "Primary source"}
        catalogue[slug] = {"category": "vehicles", "slug": slug, "name": name, "subtitle": scalars["manufacturer"],
                           "summary": lead, "editorial_summary": lead, "status": "official", "spoiler": False, "image": None,
                           "tags": [], "facets": {k: scalars[k] for k in ("type", "manufacturer", "edition")},
                           "stats": {}, "fields": [], "extra": {}, "order": 0, "source": record_source, "record": True,
                           "pin": 0, "search": f"{name} {scalars['manufacturer']} {scalars['edition']}".lower(),
                           "verification_note": "Original editorial text based on the linked publisher material. Local proof, not the full catalogue."}
        index = {x["url"]: x for x in [e for _, e in published.values()] + [s["blocks"][0]["claim_source"] for s in body]}
        dossiers[slug] = {"key": "vehicles", "slug": slug, "name": name, "summary": lead, "status": "official",
                          "source": record_source, "metrics": [], "gallery": [], "sections": body,
                          "checked": primary["checked"], "field_provenance": {key: pair[1] for key, pair in published.items()},
                          "sources": [{"name": index[url]["name"], "url": url} for url in sorted(index)],
                          "verification_note": "Only the details supported by the linked publisher material are included in this preview."}

    links, seen = defaultdict(list), set()
    for edge in list_of(doc, "relationships", upper=100):
        if not isinstance(edge, dict) or edge.get("type") != "same-edition":
            raise DataError("Unsupported relationship")
        left, right = identifier(edge.get("from")), identifier(edge.get("to"))
        canonical = tuple(sorted((left, right)))
        if left == right or canonical in seen or left not in catalogue or right not in catalogue:
            raise DataError("Self-linked, duplicate, or missing editorial target")
        a, b = edition_group[left], edition_group[right]
        if a != b:
            # Evidence may be specific to different headings on the same source page.
            if a[0] != b[0] or a[1]["source_id"] != b[1]["source_id"]:
                raise DataError("The related items do not share the verified edition")
        seen.add(canonical)
        for source, target in [(left, right), (right, left)]:
            links[source].append({"title": catalogue[target]["name"], "ref": ["vehicles", target],
                                  "text": f"Also listed in the {a[0]}",
                                  "relationship": "same-edition", "claim_source": edition_group[target][1]})
    for slug, rows in links.items():
        dossiers[slug]["sections"].append({"title": "More from this edition", "blocks": [{"t": "list", "items": rows}]})

    return catalogue, dossiers, {"published_claims": public_claims, "withheld_claims": withheld_claims,
                                 "relationship_pairs": len(seen)}


def overlay_existing(records):
    """Expose verified publisher facts without replacing the existing article or its data."""
    rows, dossiers, _ = generate(load_review())
    for slug, dossier in dossiers.items():
        record = records.get(("vehicles", slug))
        if record is None:
            continue
        row = rows[slug]
        fields = {
            "publisher model": ("name", row["name"]),
            "manufacturer": ("manufacturer", row["facets"]["manufacturer"]),
            "vehicle type": ("type", row["facets"]["type"]),
            # The publisher listing applies to a specific bonus; it is not the base vehicle's edition facet.
            "listed reward": ("edition", row["facets"]["edition"]),
        }
        original = record.setdefault("field_provenance", {})
        for label, (field, value) in fields.items():
            original.setdefault(label, {**dossier["field_provenance"][field], "value": value})
