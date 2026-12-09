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
- No photographs are downloaded for redistribution. 123 individually checked
  off-site photo links appear in the existing Sources disclosure, not in the
  article layout. The 33 missing or unmatched photo references remain on hold.
  No widget, third-party scripts or iframe gets loaded in ViceOS. Existing
  native galleries remain unchanged.
- This change does not clear the legacy release gate or change how Pages ships.
