"""Original editorial notes, verified poster references, and official station credits."""

import json
from pathlib import Path
import re

from card_pin_editorial import _add_notes

DATA = Path(__file__).parent / "data"
CREDITS = "https://www.rockstargames.com/VI/credits"
HELP = "https://support.rockstargames.com/articles/3y2wC6RnyZReZ1B30vU8gg/in-game-radio-not-working-in-grand-theft-auto-vi"
PLAYLIST = "https://www.powerpyx.com/gta-6-all-unique-playlist-collectible-locations/"
PCG = "https://www.pcgamer.com/games/grand-theft-auto/gta-6-unique-playlists/"
STILLS = "https://www.powerpyx.com/wp-content/uploads/gta6-card-unique-playlist-location-"
PIN = re.compile(r"playlist-[0-9]{3}")


def load(name):
    return json.loads((DATA / (name + ".json")).read_text(encoding="utf-8"))


def add_playlist_notes(pins):
    rows = load("playlist_observations")
    _add_notes(pins, rows, "playlist", PIN)
    captures = {r["id"]: r["confirmed_capture"] for r in rows if r["confirmed_capture"]}
    for p in pins:
        if p["id"] in captures and p.get("reference_source"):
            p["reference_source"] = {"name": "PowerPyx · Original WAiNK scan",
                                     "url": f"{STILLS}{captures[p['id']]}.jpg"}


def add_station_editorial(dossiers, station_catalogue):
    rows = load("rockstar_radio_dossiers")
    credits = {"name": "Rockstar Games · GTA VI station credits", "url": CREDITS}
    sources = {s["slug"]: s for s in station_catalogue}
    if set(sources) != {r["slug"] for r in rows} or len(rows) != len(sources):
        raise ValueError("Radio dossiers must match existing official station identities")
    for row in rows:
        slug = row["slug"]
        station = sources[slug]
        key = ("radio", slug)
        if key in dossiers or not isinstance(row["count"], int) or row["count"] < len(row["examples"]):
            raise ValueError(f"Unexpected radio dossier identity or count: {key}")
        preview = {"name": "Rockstar Games · Station preview", "url": station["source"]}
        dossiers[key] = {"key": "radio", "slug": slug, "name": station["name"], "status": "official",
                        "source": credits, "sources": [credits, preview], "metrics": [],
                        "sections": [
                            {"title": "Behind the microphone", "blocks": [
                                {"t": "p", "text": row["story"], "claim_source": credits}
                            ]},
                            {"title": "In the station credits", "blocks": [
                                {"t": "p", "text": f"Rockstar lists {row['count']} song entries under {row['official_heading']}. "
                                                   "These are selected examples from the credits, distinct from the publisher’s short preview.",
                                 "claim_source": credits},
                                {"t": "list", "track": False, "items": [
                                    {"title": track["song"], "text": track["artist"]} for track in row["examples"]
                                ]},
                            ]},
                        ]}


        single = row.get("single")
        if single:
            single_sources = single["sources"]
            dossiers[key]["sources"].extend(single_sources)
            dossiers[key]["sections"].insert(1, {
                "title": "Listen to the single",
                "blocks": [{"t": "p", "text": single["summary"], "claim_source": single_sources[0]}],
            })


def add_playlist_editorial(dossiers):
    guide = dossiers["collectibles/playlist"]
    poster_names = {
        "playlist-001": "Drip Drops",
        "playlist-002": "TWA Ponya Tattoo",
        "playlist-003": "Aunt Zola’s Soul Food",
        "playlist-004": "Jack of Hearts",
        "playlist-007": "The Vault nightclub",
    }
    posters = {r["id"]: r for r in load("playlist_observations") if r["confirmed_capture"]}
    if posters.keys() != poster_names.keys():
        raise ValueError("The playlist itinerary must match the five confirmed scans")
    guide["sections"].append({
        "title": "The five confirmed scans",
        "blocks": [
            {"t": "p", "text": "Use the WAiNK option on the phone camera at each poster. Scan the four Sniper posters and the separate red entrance-hall poster at The Vault.",
             "claim_source": {"name": "PowerPyx · Poster locations", "url": PLAYLIST}},
            {"t": "p", "text": "If you have only three Sniper scans and the Jack of Hearts booth is locked, return after the chapter-three visit.",
             "claim_source": {"name": "PC Gamer · On-location gameplay", "url": PCG}},
            {"t": "list", "track": False, "items": [
                {"title": name, "text": posters[pin]["description"], "map_pin": pin,
                 "claim_source": {"name": "PowerPyx · Gameplay capture",
                                  "url": f"{STILLS}{posters[pin]['confirmed_capture']}.jpg"}}
                for pin, name in poster_names.items()
            ]},
        ],
    })
    programme_credits = {"name": "Rockstar Games · The Sniper of La Perle credits", "url": CREDITS}
    guide["sections"].append({
        "title": "Who’s behind The Sniper of La Perle?",
        "blocks": [
            {"t": "p", "text": "Rockstar credits Kodak Black as host and Michaël Brun as presenter. They have separate credits as recording artists, too: John Wicks’s “Haiti” features Kodak Black, while Brun is credited with J Balvin, SAINt JHN, Charly Black and J Perry on “Jessica”.",
             "claim_source": programme_credits}
        ],
    })
    if not any(s.get("url") == CREDITS for s in guide.get("sources", [])):
        guide.setdefault("sources", []).append(programme_credits)
    progress = dossiers["guides/completion-reference-playlists"]
    progress["sections"].append({"title": "Find the unlock in the right menu", "blocks": [
        {"t": "p", "text": "Listen from a car or through your character’s headphones. Look for The Sniper of La Perle under On Demand and The Vault under Radio. If Sniper is still at three out of four, revisit the four confirmed poster locations rather than following extra Vault markers. The game tracks the playlist, not which individual Sniper posters you have scanned.",
         "claim_source": {"name": "PowerPyx · Collectible and listening guide", "url": PLAYLIST}},
        {"t": "p", "text": "If no radio stations appear at all, check whether you have finished Gone Fishing. If the dial is there but licensed music is silent, check Settings → Audio → Mute Licensed Music. Neither step substitutes for a poster scan.",
         "claim_source": {"name": "Rockstar Support · Radio troubleshooting", "url": HELP}},
    ]})
