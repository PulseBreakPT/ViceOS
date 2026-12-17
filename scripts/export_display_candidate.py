"""Build the display-only ViceOS data candidate, offline and outside public assets.

The legacy exporter and release gate remain unchanged. The resulting directory
is for review; a successful export is not approval to deploy it.
"""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import tempfile
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
import catalog
import records
import sitemap

MARKER = "gtatown-display-only-v1"
EXPECTED_WIDGETS = Path(__file__).with_name("reviewed_vehicle_photo_links.txt")


def gta_town_primary(row):
    """Distinguish credited primary data from links in editorial footnotes."""
    source = row.get("source") or {}
    host = urlsplit(source.get("url") or "").hostname or ""
    return (host == "gtatown.com" or host.endswith(".gtatown.com")
            or source.get("name") == "GTA Town"
            or source.get("licence") == "Data: GTA Town")


def write(directory, key, obj):
    path = directory / (key + ".json")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n",
                    encoding="utf-8")


def write_map_detail_shards(directory, details):
    version = sha256((directory / "map/details.json").read_bytes()).hexdigest()
    buckets = [{} for _ in range(32)]
    for pin_id, detail in details.items():
        value = 2166136261
        for byte in pin_id.encode("utf-8"):
            value = ((value ^ byte) * 16777619) & 0xFFFFFFFF
        buckets[value % 32][pin_id] = detail
    for index, bucket in enumerate(buckets):
        write(directory, f"map/detail-shards/{version}/{index:02}", bucket)
    return version


def read(directory, key):
    return json.loads((directory / (key + ".json")).read_text(encoding="utf-8"))


def write_base(out):
    base, pins, kinds, official = catalog.base_entities(include_legacy=False)
    authored = records.load(base)
    dossiers = {key: value for key, value in authored.items() if not gta_town_primary(value)}
    from hoop_pin_editorial import restore_hoop_challenge_prose
    restore_hoop_challenge_prose(dossiers, authored)
    from challenge_field_guides import stage_challenge_guides
    stage_challenge_guides(dossiers)
    from fish_editorial import restore_display_dossiers
    restore_display_dossiers(dossiers, base)
    from clothing_display import restore as restore_clothing
    restore_clothing(dossiers, base)
    from flight_pin_editorial import restore_flight_guides
    restore_flight_guides(dossiers, base)
    from leisure_guides import reading_records
    reading_records(dossiers, base)
    from business_observations import add_business_editorial, add_pool_venue_editorial, stage_thirsty_wolf_reference
    add_business_editorial(dossiers)
    add_pool_venue_editorial(dossiers)
    stage_thirsty_wolf_reference(dossiers, base, pins)
    from shop_observations import add_shop_editorial
    add_shop_editorial(dossiers)
    from listening_dossiers import add_station_editorial
    add_station_editorial(dossiers, official["radio"])
    from credited_radio import add_credited_radio
    add_credited_radio(dossiers, official["radio"])
    ents, _, meta, _ = catalog.assemble(base, pins, kinds, official, dossiers)
    if any(gta_town_primary(row) for row in ents):
        raise ValueError("GTA Town catalogue payload in display bootstrap")
    meta["catalogueDistribution"] = MARKER
    # Public sitemap links can be cited where relevant. Do not copy the full
    # upstream path inventory or the precomputed relations derived from it.
    source_paths = set(catalog.load("source_sitemap.json")["paths"])
    manifest = sitemap.build(ents, source_paths, reviewed_records=dossiers)
    write(out, "meta", meta)
    write(out, "official", official)
    write(out, "routes", sitemap.light(manifest))
    coverage = sitemap.coverage(manifest, source_paths, rows=False)
    coverage.pop("unmapped")
    write(out, "coverage", coverage)
    write(out, "heists", {"items": sitemap.heists(pins, meta["kinds"]), "source": catalog.SRC_OGM})
    write(out, "answers", {"items": sitemap.answers(ents, pins, official, meta, include_legacy=False)})
    write(out, "map/geometry", catalog.load("map_geometry.json"))
    idx = {item["key"]: i for i, item in enumerate(meta["kinds"])}
    from underwater_discoveries import prepare_dives
    aliases = prepare_dives(pins)
    from top_fun_trials import apply_top_fun_pins
    apply_top_fun_pins(pins)
    from listening_dossiers import add_playlist_notes
    add_playlist_notes(pins)
    from racing_events import apply_racing_notes
    apply_racing_notes(pins)
    from kenton_dive_notes import apply_dive_field_notes
    apply_dive_field_notes(pins)
    from vehicle_request_guides import apply_request_pin_notes
    apply_request_pin_notes(pins)
    from trophy_field_guides import apply_range_panels
    apply_range_panels(pins)
    from fishing_evidence import apply_fishing_evidence
    apply_fishing_evidence(pins)
    from style_scan_map import apply_style_scan_panels
    apply_style_scan_panels(pins)
    from card_coordinate_notes import apply_verified_cards
    apply_verified_cards(pins)
    from helipad_field_notes import apply_helipad_notes
    apply_helipad_notes(pins)
    from shop_rail_field_notes import apply_field_panels
    apply_field_panels(pins)
    from ev_field_notes import apply_ev_notes
    apply_ev_notes(pins)
    from style_location_notes import apply_style_locations
    apply_style_locations(pins)
    from bus_gym_field_notes import apply_bus_gym_locations
    apply_bus_gym_locations(pins)
    from effigy_field_notes import apply_effigy_field_notes
    apply_effigy_field_notes(pins)
    from bottle_shore_editorial import apply_bottle_panels
    apply_bottle_panels(pins)
    from standout_sighting_editorial import apply_sighting_panels
    apply_sighting_panels(pins)
    from civic_field_editorial import apply_civic_panels
    apply_civic_panels(pins)
    from meteorite_field_editorial import apply_meteorite_field_panels
    apply_meteorite_field_panels(pins)
    # Correct an inherited spelling in the public map after validating source identities.
    sculpture = next((p for p in pins if p["id"] == "waink-sculpture-021"), None)
    if sculpture and (sculpture["kind"], sculpture["name"]) == ("waink", "Grassrivers Visitor Center Status"):
        sculpture["name"] = "Grassrivers Visitor Center Statue"
    details = {p["id"]: p for p in pins}
    write(out, "map/details", details)
    details_version = write_map_detail_shards(out, details)
    write(out, "map/pins", {"kinds": meta["kinds"], "aliases": aliases, "detailsVersion": details_version, "pins": [
        [p["id"], idx[p["kind"]], p["x"], p["y"], p["name"]] for p in pins if p["kind"] in idx
    ]})
    cats = defaultdict(list)
    for row in ents:
        cats[row["category"]].append(row)
    for key in catalog.GT_FILES:
        cats.setdefault(key, [])
    for key, items in cats.items():
        write(out, f"catalog/{key}", items)
    write(out, "search-index", [{k: v for k, v in e.items() if k not in ("extra", "fields")} for e in ents])
    write(out, "records", {f"{c}/{slug}": dossier for (c, slug), dossier in dossiers.items()})
    pages = {}
    for route in manifest["routes"]:
        doc = sitemap.load_page(route)
        if route["path"] == "/music":
            from credited_radio import publish_credited_radio_index
            publish_credited_radio_index(doc)
        doc.pop("record_template", None)
        doc["records"] = [row for row in doc.get("records", []) if not gta_town_primary(row)]
        if route.get("rkey"):
            doc["records"] += [records.card(entry) for (key, _), entry in dossiers.items() if key == route["rkey"]]
        pages[route["path"]] = doc
    write(out, "pages", pages)
    write(out, "collections", {"items": []})
    write(out, "reports/route-manifest", manifest)
    write(out, "reports/navigation-tree", sitemap.nav_tree(manifest))
    write(out, "reports/entity-relations", sitemap.relations(ents))
    write(out, "reports/route-coverage", coverage)
    write(out, "reports/source-sitemap", {"reference": coverage["reference"], "notice": "View the upstream sitemap directly; ViceOS does not distribute a copy.", "paths": []})


def apply_widget_links(out, reviewed):
    approved = reviewed.read_text(encoding="utf-8").splitlines()
    if sorted(set(approved)) != approved or not all(re.fullmatch(r"[a-z0-9][a-z0-9-]{0,179}", slug) for slug in approved):
        raise ValueError("Invalid reviewed vehicle link list")
    dossiers = read(out, "records")
    for slug in approved:
        row = dossiers.setdefault("vehicles/" + slug, {"key": "vehicles", "slug": slug, "media_only": True,
                                "status": "community", "sections": [], "metrics": [], "sources": []})
        if row.get("spoiler"):
            continue
        url = "https://gtatown.com/embed/w/vehicle/" + slug
        known = row.setdefault("sources", [])
        link = {"name": "Vehicle photo on GTA Town", "url": url}
        existing = next((i for i, source in enumerate(known) if source.get("url") == url), None)
        if existing is None:
            known.append(link)
        else:
            known[existing] = link
    write(out, "records", dossiers)


def prepare(out):
    from stage_verified_media import apply as media
    from stage_wyman_media import apply as wyman
    from stage_verified_location_wildlife_media import apply as locations
    from stage_landmark_photos import apply as landmarks
    from stage_verified_cast_gaps import apply as cast
    from stage_gallery_expansion import apply as gallery
    from stage_tracker_portraits import apply as portraits
    from stage_public_cast_parity import apply as cast_parity
    from stage_public_sections_parity import apply as sections
    write_base(out)
    for overlay in (media, locations, wyman, landmarks, cast, gallery, portraits, cast_parity, sections):
        overlay(out)
    apply_widget_links(out, EXPECTED_WIDGETS)
    from stage_official_configurations import apply as configurations
    configurations(out)
    from vehicle_observations import add_vehicle_profiles
    dossiers = read(out, "records")
    add_vehicle_profiles(dossiers)
    from standout_collection_field_notes import append_notes as add_standout_collection_notes
    add_standout_collection_notes(dossiers)
    from field_observations import add_field_editorial
    add_field_editorial(dossiers)
    from underwater_discoveries import add_dive_sections
    add_dive_sections(dossiers)
    from top_fun_trials import add_top_fun_editorial
    add_top_fun_editorial(dossiers)
    from listening_dossiers import add_playlist_editorial
    add_playlist_editorial(dossiers)
    from racing_events import add_racing_editorial
    add_racing_editorial(dossiers)
    from kenton_dive_notes import add_dive_dossiers
    add_dive_dossiers(dossiers)
    from vehicle_request_guides import add_request_dossier_notes
    add_request_dossier_notes(dossiers)
    from hidden_trophy_guides import stage_hidden_guides
    stage_hidden_guides(dossiers)
    from trophy_field_guides import add_trophy_and_range_guides
    add_trophy_and_range_guides(dossiers)
    from fishing_evidence import append_fishing_evidence
    append_fishing_evidence(dossiers)
    from style_scan_map import extend_luxury_watch_reference, extend_style_reference
    extend_style_reference(dossiers)
    from card_coordinate_notes import append_card_variant_guide
    append_card_variant_guide(dossiers)
    from helipad_field_notes import append_helipad_guide
    append_helipad_guide(dossiers)
    from shop_rail_field_notes import append_field_articles
    append_field_articles(dossiers)
    from licensed_illustrations import append_licensed_illustrations
    append_licensed_illustrations(dossiers)
    extend_luxury_watch_reference(dossiers)
    from aircraft_interiors_editorial import append_observations
    append_observations(dossiers)
    from bottle_shore_editorial import append_bottle_series
    append_bottle_series(dossiers)
    from standout_sighting_editorial import append_sighting_articles
    append_sighting_articles(dossiers)
    from civic_field_editorial import append_civic_articles
    append_civic_articles(dossiers)
    from meteorite_field_editorial import append_meteorite_connections
    append_meteorite_connections(dossiers)
    from playable_sports_notes import append_sports_notes
    append_sports_notes(dossiers)
    from edition_claims import append_independent_stanier_claim
    append_independent_stanier_claim(dossiers)
    write(out, "records", dossiers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="A fresh local output directory outside this repository")
    args = parser.parse_args()
    out = args.out.resolve()
    if out.exists() or out.is_relative_to(ROOT):
        parser.error("--out must be a fresh directory outside the repository")
    from check_display_candidate import check, legacy_index

    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        data = Path(temp) / "data"
        prepare(data)
        legacy, _ = legacy_index(ROOT / "backend" / "data")
        report = check(data, legacy)
        if not report["passed"]:
            raise SystemExit(json.dumps(report, indent=2))
        data.rename(out)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
