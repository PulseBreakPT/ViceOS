# Hub vehicle reconciliation

The Hub is a discovery source, not a licence for upstream data. We compared its
560 public vehicle paths at Hub commit `fa199cc412d1ef2db51bf594ffde01d658455d64`
with the 560 ViceOS vehicle entries at `be22a726626e35e4a5539390b5b4130c565b6c8c`.
All 560 source IDs matched; no new model identity was needed. Of the 439
vehicles without an editorial dossier, 156 have a new review. The others
are not silently labelled verified or given placeholder articles.

- A roster citation means the exact game's model name was uniquely found in
  the linked community walkthrough (normalized punctuation and accents).
  Neither a page position nor prose from the walkthrough is reproduced.
- The 44 individually matched Leonida Bay entries used manufacturer + exact
  model tokens and retained only selected licensed facts. 42 have a reported
  area, 31 a design reference and nine a reported registration fee. See the
  small manifest for the checked revision, SHA-256, source and CC BY 4.0
  attribution. No price, spawn, photograph or statistics came from the Hub.
- Existing dossier records win. Validate by running
  `python scripts/validate_data.py` and `python scripts/export_static.py` locally.
  Tests verify ID/class matching, duplicate rejection, source links, retention
  of all 560 catalogue entries and idempotent application.
- No photographs are downloaded for redistribution. The provider explicitly
  offers [website widgets](https://gtatown.com/embed). All 156 widget responses
  were checked for the exact canonical route and title, frame permission, and
  an exact standard vehicle image reference. 123 matched; 33 lacked a matching
  non-user-submitted image and were held back. An explicit button loads one
  isolated third-party iframe, without running the provider's scripts on
  ViceOS. The provider retains the photo and credit, and a direct link remains
  available if the widget can't load. No embeds are injected into catalogue
  cards, search results, hidden entries or existing galleries.
- This change does not clear the legacy release gate or change how Pages ships.
