"""Reviewed map notes for the three exact Pelican Valley quest pins."""

from card_pin_editorial import _evidence

BASE_NOTE = "One of the three skunk ape effigies."
QUEST_PINS = {
    "random-event-055": ((386.59375, 623.9375),
                         "At the northwest marker, look for the orange-brown figure tied against a broad trunk. Pale roots and a clump of long, pointed leaves sit directly below it."),
    "random-event-056": ((392.9375, 631.90625),
                         "At the southern marker, look into the shade between the close tree trunks. The dark figure extends sideways from the main trunk, with a reddish band around its middle."),
    "random-event-057": ((399, 628.15625),
                         "At the eastern marker, check the pale forked trunk in the more open clearing. The woven figure spreads along its branches, with the inspection prompt near its centre."),
}


def apply_effigy_field_notes(pins):
    by_id = {p["id"]: p for p in pins}
    pending = []
    for key, (point, note) in QUEST_PINS.items():
        pin = by_id.get(key)
        ref = _evidence(key, f"gta6-{key}.webp")
        if (pin is None or pin["kind"] != "event" or pin["name"] != "Skunk Ape Effigy"
                or (pin["x"], pin["y"]) != point):
            raise ValueError(f"Unverified Pelican Valley marker: {key}")
        if (pin.get("description"), pin.get("reference_source")) == (note, ref):
            continue
        if pin.get("description") != BASE_NOTE or pin.get("reference_source"):
            raise ValueError(f"Preserve newer Pelican Valley note: {key}")
        pending.append((pin, note, ref))
    for pin, note, ref in pending:
        pin.update(description=note, reference_source=ref)
    return {p["id"] for p, _, _ in pending}
