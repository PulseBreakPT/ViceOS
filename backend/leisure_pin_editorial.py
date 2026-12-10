"""Individually verified gameplay observations for existing map panels."""
import json
from pathlib import Path
import re

from card_pin_editorial import _add_notes

DATA = Path(__file__).parent / "data" / "leisure_pin_notes.json"
KINDS = {
    "magazine": r"(?:magazine|comics)-[0-9]{3}",
    "bookswap": r"book-swap-[0-9]{3}",
    "arcade": r"(?:arcade|pool|mini-golf)-[0-9]{3}",
    "underwater": r"underwater-[0-9]{3}",
    "streetart": r"ahol-street-art-[0-9]{3}",
    "mural": r"mural-[0-9]{3}",
}


def add_leisure_pin_notes(pins, groups=None):
    if groups is None:
        groups = json.loads(DATA.read_text(encoding="utf-8"))
    if set(groups) != set(KINDS):
        raise ValueError("Unexpected leisure map categories")
    selected = [pin for pin in pins if pin["kind"] in KINDS]
    staged = [dict(pin) for pin in selected]
    applied = set().union(*(
        _add_notes(staged, groups[kind], kind, re.compile(pattern))
        for kind, pattern in KINDS.items()
    ))
    alternate = [pin for pin in staged if pin["id"] == "book-swap-010"]
    if alternate:
        pin, = alternate
        if pin["name"] != "Book: Killer Prom" or pin["kind"] != "bookswap":
            raise ValueError("Unexpected Killer Prom alternate reference")
        pin["description"] = ("Alternate reference for the same Killer Prom swap in the roadside turtle-shaped "
                              "library on Dolphin Drive, Key Lento. It is not a second reading objective.")
    for pin, draft in zip(selected, staged):
        if pin != draft:
            pin.update(draft)
    return applied
