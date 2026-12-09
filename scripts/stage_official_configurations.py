"""Add labelled first-party media without rehosting or inferring vehicle variants."""
from stage_gallery_expansion import add_images, media
from export_display_candidate import MARKER, read, write

GALLERY = "https://www.rockstargames.com/VI/media/screenshots"
EDITION = "https://www.rockstargames.com/VI/editions/ultimate-edition"
GANADO = ("ULTIMATE_EDITION_VAPID_GANADO_RETRO_BUILD_01.062dgvkwdynw5.jpg",
          "Jason drives the yellow Ganado with red striping in the official Retro Build screenshot.")
BATCH = {
    "vehicles/shitzu-squalo": [
        ("ULTIMATE_EDITION_SQUALO_03.0quncwrsw97j1.jpg", "People sit on the back of the Squalo beside a dolphin."),
        ("ULTIMATE_EDITION_SQUALO_04.00vlesedwtiuy.jpg", "An overhead scene from Rockstar’s Squalo series with three boats crossing dark water."),
    ],
    "vehicles/vapid-stanier-55": [
        ("VINTAGE_VICE_CITY_PACK_VAPID_STANIER_03.0dzlk-r0ehlu4.jpg", "A close-up of the yellow-and-white Stanier’s front fender and wheel."),
    ],
    "shops/rideout-customs-vehicle-mod-shop-001": [
        ("ULTIMATE_EDITION_RIDEOUT_CUSTOMS_01.065-ms8~k8vbq.jpg", "A low, gold custom car with large wheels in the Rideout Customs showcase."),
    ],
    "shops/one-eyed-willie-s-auto-shop-vehicle-mod-shop-015": [
        ("ULTIMATE_EDITION_ONE_EYED_WILLIE_02.0dgnw_y_1bqao.jpg", "A close-up of the green Canis grille from the One-Eyed Willie’s gallery."),
    ],
    "shops/electric-fang-tattoo-tattoo-001": [
        ("ULTIMATE_EDITION_ELECTRIC_FANG_04.0p0qga4w7y5yl.jpg", "Jason’s back tattoo in the purple-lit Electric Fang shop."),
    ],
    "clothing/stock-305-clothing-001": [
        ("ULTIMATE_EDITION_STOCK_305_01.0vuq0m5_1j-17.jpg", "Jason and Lucia pose beside a sticker-covered vehicle outside Stock 305."),
    ],
    "story-relationships/jason-duval-s-circle": [
        ("Jason_and_Lucia_11.13lmeyci.i-yw.jpg", "Jason and Lucia in a car, seen through the open driver-side window."),
        ("Jason_and_Lucia_13.0q.hw42xbhptg.jpg", "Jason and Lucia embrace outside at sunset."),
    ],
}


def apply(folder):
    if read(folder, "meta").get("catalogueDistribution") != MARKER:
        raise ValueError("This overlay expects the display-only export.")
    dossiers = read(folder, "records")
    for identity, photos in BATCH.items():
        add_images(dossiers[identity], photos)

    # Keep the existing pickup, and its reviewed base photo widget. Rockstar
    # documents this appearance as a customization, not another garage model.
    key = "vehicles/vapid-ganado-70"
    vehicle = dossiers.setdefault(key, {"key": "vehicles", "slug": "vapid-ganado-70", "sources": []})
    vehicle.pop("media_only", None)
    vehicle.setdefault("name", "’70 Vapid Ganado")
    vehicle.setdefault("status", "official")
    vehicle.setdefault("metrics", [])
    source = {"name": "Rockstar Games: Ultimate Edition", "url": EDITION}
    vehicle.setdefault("source", source)
    vehicle.setdefault("summary", "Jason’s pickup is a Vapid Ganado. The pictured Retro Build is the Ultimate Edition customization for his existing truck, not a second base model.")
    summary = "Rockstar shows this version with yellow paint and a red stripe. The Ultimate Edition adds a cab spoiler, rear aerials and a special livery. These are configuration details, not measurements or claims about a separate unlockable model."
    if not any(s.get("title") == "The Retro Build" for s in vehicle.setdefault("sections", [])):
        vehicle["sections"].append({"title": "The Retro Build", "blocks": [{"t": "p", "text": summary,
            "claim_source": {**source, "status": "official", "locus": "Ganado Retro Build"}}]})
    vehicle["configuration_gallery"] = [dict(media(*GANADO), mediaTitle="Vapid Ganado · Ultimate Edition Retro Build",
                                            caption="Ultimate Edition customization, not the stock Vapid Ganado.")]
    for ref in (source, {"name": "Rockstar Games: official gallery", "url": GALLERY}):
        if not any(r.get("url") == ref["url"] for r in vehicle.setdefault("sources", [])):
            vehicle["sources"].append(ref)
    write(folder, "records", dossiers)
