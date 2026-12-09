# External source reconciliation

The existing data-intelligence engine remains the import gate. This second-stage audit reads explicitly authorised private snapshots and produces only aggregate review counts. No external records, artwork, source claims or identifiers are published, and no existing records are changed.

```sh
python scripts/source_reconciliation.py --list-contracts
python scripts/source_reconciliation.py
python scripts/source_reconciliation.py --input nothgm:vehicles <40-character-upstream-commit> /private/vehicles.tsv
```

The supplied revision is an operator assertion, not a verified signature. Acquire each input through authorised means, verify the upstream commit and its licence before reading it, and keep snapshots outside the repository. The audit records SHA-256 for reproducibility. Never commit snapshots or report artifacts containing restricted data. Each contract has its exact upstream path in the code; other games and unsupported formats are not accepted as contracts. The parser cannot independently authenticate the game or file origin. Source schemas were inspected on the upstream repositories; no licence permission is inferred from public accessibility.

The contracts cover DurtyFree vehicles, weapons and animal tunings; NotHGM vehicle model/display names; OutlawDB's six GTA VI CSV categories; Spawn Atlas vehicle models; Vehicles Master names; and LeonidaLab's regional prices. Technical models remain technical references. OutlawDB includes fields from prior GTA titles and mixed wildlife/business types; no price or location claims are imported. A name match is only a review candidate, and manufacturer conflicts and duplicate source identifiers are counted rather than merged. Sources sharing the same underlying evidence are not treated as independent confirmations.

Open GTA 6 Map, GTADB and GTA Town retain their existing audited workflows. LeonidaLab MCP remains a reference tool, not a dataset. Vice-City.app remains disabled until its key and terms are confirmed. No new network integration, automated import or publishing permission is granted by this change. The existing GTA Town redistribution blocker remains in force. To promote any claim, use the existing reviewed evidence process after independent factual and licensing checks.

Run `python scripts/validate_data.py` for offline regression tests. This report does not verify image authenticity, actual game availability, or completeness.
