# WAiNK and garden flamingo map review

- Before: every ID in the two manifests already existed on the map with a
  blank description. Each now has independently written location or framing
  guidance, and a distinct gameplay evidence link.
- Manifest: [WAiNK](../backend/data/waink_pin_notes.json) and
  [flamingos](../backend/data/flamingo_pin_notes.json). The URL for each
  public panel is `https://pulsebreakpt.github.io/ViceOS/#/map?pin=<id>`.
  Filenames are relative to the pinned source in
  [the loader](../backend/card_pin_editorial.py).
- Checked 118 stills against their pinned Git blob hashes and the exact IDs,
  names, types and coordinates. Two flamingo images, in Tequesta and Leonard County, showed the
  approaches but did not reliably identify the ornaments; those panels stay
  blank. Two WAiNK points lacked unique matched stills.
- Compared category context with [GTA Town WAiNK](https://gtatown.com/collectibles/waink-locations)
  and [GTA Town flamingos](https://gtatown.com/collectibles/cocaine-flamingos),
  and firsthand guides for [WAiNK](https://www.powerpyx.com/gta-6-all-waink-scan-locations/)
  and [flamingos](https://www.powerpyx.com/gta-6-all-cocaine-flamingo-locations/).
  The map marker roster isn't a count of the scans eligible for completion.
- Existing IDs, captions, categories, coordinates, progress keys, and map credit
  are unchanged. No images or external datasets copied into the release.
- Export and UI acceptance: candidate scope guard and route parity; exact
  per-point text, evidence link and map attribution at desktop and mobile
  widths before merge; compare production map payloads and recheck after release.
