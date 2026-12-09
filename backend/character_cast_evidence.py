"""Individually checked performer credits for existing ViceOS character IDs."""

from pathlib import Path
from functools import lru_cache
from data_intelligence import DataError, read_document, identifier, text

CREDITS = "https://www.rockstargames.com/VI/credits"

# These are credit pairings, not evidence for character biography or appearance.
# Keep the publisher's shorter credit label where it differs from our display name.
MAIN_CAST = {
    "jason-duval": ("Jason Duval", "Dylan Rourke"),
    "lucia-caminos": ("Lucia Caminos", "Manni L. Perez"),
    "cal-hampton": ("Cal", "Bobby Moynihan"),
    "brian-heder": ("Brian Heder", "Stephen Root"),
    "lori-heder": ("Lori Heder", "Orlagh Cassidy"),
    "kenton-rees": ("Kenton Rees", "Machel Montano"),
    "katerina-rosselli": ("Katerina Rosselli", "Edwina Rai"),
    "aldo-mendez": ("Captain Aldo Méndez", "Chris McKinney"),
    "drequan-priest": ("Dre’Quan", "Naiqui Macabroad"),
    "bae-luxe": ("Bae-Luxe", "Hood Brat"),
    "roxy-rashad": ("Roxy Rashad", "Krissy Celess"),
    "boobie-ike": ("Boobie Ike", "Mike Forbs"),
    "mia-caminos": ("Mia Caminos", "Roselyn Sanchez"),
    "raul-bautista": ("Raul Bautista", "Manny Perez"),
    "dwnply": ("DWNPLY", "Denzel Curry"),
}


@lru_cache(maxsize=1)
def batch_claims():
    path = Path(__file__).parent / "data" / "cast_evidence_batch_100.json"
    doc, _ = read_document(path)
    if doc.get("schema_version") != 1 or doc.get("game") != "gta-vi" or doc.get("source") != CREDITS:
        raise DataError("Invalid cast evidence schema")
    claims = doc.get("claims")
    if not isinstance(claims, dict) or len(claims) != 100 or set(claims) & set(MAIN_CAST):
        raise DataError("Cast batch must contain exactly 100 new, distinct existing identities")
    for slug, claim in claims.items():
        identifier(slug)
        text(claim["label"], 180)
        text(claim["performer"], 180)
        if claim["section"] not in {"Main Cast", "Full Cast"}:
            raise DataError("Invalid credit section")
    return claims


@lru_cache(maxsize=1)
def additional_claims():
    path = Path(__file__).parent / "data" / "cast_evidence_round_two.json"
    doc, _ = read_document(path)
    claims = doc.get("claims")
    if doc.get("schema_version") != 1 or doc.get("game") != "gta-vi" or doc.get("source") != CREDITS:
        raise DataError("Invalid additional cast evidence schema")
    if not isinstance(claims, dict) or set(claims) & (set(MAIN_CAST) | set(batch_claims())):
        raise DataError("Additional cast evidence cannot replace an existing credit")
    for slug, claim in claims.items():
        identifier(slug)
        text(claim["label"], 180)
        text(claim["performer"], 180)
        if claim["section"] != "Full Cast":
            raise DataError("Invalid additional credit section")
    return claims


def reviewed_cast_source(slug, performer):
    credit = MAIN_CAST.get(slug)
    if credit:
        label, actor = credit
        section = "Main Cast"
    else:
        claim = batch_claims().get(slug) or additional_claims().get(slug)
        if not claim:
            return None
        label, actor, section = claim["label"], claim["performer"], claim["section"]
    if actor != performer:
        return None
    return {
        "name": "Rockstar Games credits",
        "url": CREDITS,
        "locus": f"Cast / {section} / {label}",
        "checked": "2026-12-09",
        "status": "official",
        "scope": "Performer credit only; does not verify biography, affiliation, or portrait.",
    }
