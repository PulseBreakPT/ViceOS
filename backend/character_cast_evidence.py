"""Individually checked performer credits for existing ViceOS character IDs."""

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


def reviewed_cast_source(slug, performer):
    credit = MAIN_CAST.get(slug)
    if not credit or credit[1] != performer:
        return None
    return {
        "name": "Rockstar Games credits",
        "url": CREDITS,
        "locus": f"Cast / Main Cast / {credit[0]}",
        "checked": "2026-12-09",
        "status": "official",
        "scope": "Performer credit only; does not verify biography, affiliation, or portrait.",
    }
