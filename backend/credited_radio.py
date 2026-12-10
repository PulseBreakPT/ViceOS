"""Publish original station articles sourced from the publisher's credits."""

import json
from pathlib import Path

from listening_dossiers import CREDITS

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "credited_radio.json"
MUSIC = ROOT / "content" / "pages" / "music.json"


def rows():
    return json.loads(DATA.read_text(encoding="utf-8"))


def summaries():
    page = json.loads(MUSIC.read_text(encoding="utf-8"))
    return {s["title"]: s for s in page["radio_credits"]["sections"]}


def add_credited_radio(dossiers, station_catalogue):
    stations = rows()
    preview_slugs = {s["slug"] for s in station_catalogue}
    repeat = {s["slug"] for s in stations} & preview_slugs
    if len(stations) != 14 or len({r["slug"] for r in stations}) != 14 or repeat:
        raise ValueError(f"Unverified or duplicate credit station slugs: {repeat}")
    existing = summaries()
    expected = set(existing) - {"The Sniper of La Perle"}
    if {r["name"] for r in stations} != expected:
        raise ValueError("Credited station identities no longer match the Music guide")
    for n,r in enumerate(stations, start=len(preview_slugs)):
        slug, name = r["slug"], r["name"]
        identity = ("radio", slug)
        if identity in dossiers or not r["hosts"] or len(r["examples"]) != 2 or r["songs"] < len(r["examples"]):
            raise ValueError(f"Invalid credited radio dossier: {slug}")
        intro = existing[name]["blocks"][0]
        if intro["claim_source"]["url"] != CREDITS:
            raise ValueError(f"Missing primary radio evidence: {slug}")
        source = {"name":"Rockstar Games · GTA VI credits","url": CREDITS,
                  "locus": f"Radio: {name.upper()}", "status": "official", "checked":"2026-12-10"}
        hosts = " and ".join(h["performer"] for h in r["hosts"])
        sections = [
            {"title":"Station profile","blocks":[intro]},
            {"title":"Host credits","blocks":[{"t":"list","track":False,"items":[
                {"title":h["performer"],"text":"Credited performing as themselves." if h["role"] in
                 ("Himself","Herself") else f"Credited as {h['role']}."} for h in r["hosts"]
            ]}]},
            {"title":"Selected music credits","blocks":[
                {"t":"p","text":f"Rockstar lists {r['songs']} song entries for this station. These are selected examples from the credits, not a full playlist or a web preview.","claim_source":source},
                {"t":"list","track":False,"items":[{"title":e["title"],"text":e["credit"]} for e in r["examples"]]},
            ]},
        ]
        if name == "The Vault Radio":
            sections.append({"title":"Unlock the station","blocks":[
                *existing[name]["blocks"][1:], {"t":"list","track":False,"items":[
                    {"title":"Confirmed poster location","ref":["collectibles","playlist"]}]}]})
        if name == "Honey FM":
            sections.append({"title":"Liquid City","blocks":[
                {"t":"p","text":"Rockstar separately credits a host and original music for Liquid City. Read it as a programme on Honey FM, not a separate station.","claim_source":source}]})
        dossiers[identity] = {"key":"radio","slug":slug,"name":name,"status":"official",
                              "source":source,"sources":[source],"metrics":[],
                              "summary":intro["text"],"sections":sections,
                              "entity":{"subtitle":f"Hosted by {hosts}","order":n,
                                        "fields":[["Hosts",hosts]],
                                        "extra":{"creditsOnly":True}}}


def publish_credited_radio_index(page):
    """Use article links instead of repeating 14 station summaries on Music."""
    refs = {r["name"]: r["slug"] for r in rows()}
    guide = page["radio_credits"]
    page["radio_credits"] = {**guide, "sections": [s for s in guide["sections"] if s["title"] not in refs]}
    page["credited_station_links"] = [{"name":name,"slug":slug} for name,slug in refs.items()]
