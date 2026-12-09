# Display-only GTA Town integration: verified transport

Historical record of the isolated transport test in PR #31. The later integrated implementation and release checks in main supersede this original release prerequisite; this document does not instruct a rollback or weaken the current gate.

This is an isolated release prerequisite, not a deployment mode. The existing
GitHub Pages release policy is unchanged. Nothing in this change republishes or
imports a GTA Town dataset, alters an existing record, or injects the adapter
into production.

## What was proven

On 9 December 2026 Chromium, running an isolated module from the
`https://pulsebreakpt.github.io` origin, fetched the six public JSON resources
from GTA Town directly. The publisher returned HTTP 200 and explicitly allowed
the cross-origin requests. No request passed through a ViceOS data endpoint;
the browser did not write the rows to local storage.

| Category | Direct records | Existing slugs matched |
| --- | ---: | ---: |
| Vehicles | 560 | 560 |
| Weapons | 208 | 208 |
| Missions | 198 | 198 |
| Trophies | 55 | 55 |
| Cheats | 61 | 61 |
| Challenges | 80 | 80 |

Using the same historical input privately, the JavaScript normalizer matched
every field emitted by Python for the 1,162 core entities. Manufacturer
aggregates are separate; this assertion does not include them. No raw or
transformed data is committed in this change.

The adapter checks the publisher and exact file URL, format, freshness, payload
limits, duplicates and per-record links. It rejects errors instead of falling
back to a copied snapshot. The publisher supplies the records; this is not an
assertion that every gameplay fact has been independently confirmed.

Run synthetic failure and normalization tests with:

```sh
node --test frontend/test/gtatownLive.test.mjs
```

## Remaining release gate

The [GTA Town website licence](https://gtatown.com/licence/data) distinguishes
on-page display with a visible record link from distribution of datasets.
A future release must use a separate, reviewed build that:

1. Stops distributing the legacy raw and generated extracts. Review existing Git
   exposure and the entire artifact, including search, rankings, collections,
   manufacturer aggregates, guides and source-derived editorial records.
2. Connects the direct upstream provider to the native catalogues and derives
   filters, comparisons, tiers, collections and search for the visitor at
   runtime. Keep spoiler flags, identifiers, saved progress, and per-record
   linked `Data: GTA Town` credits; test retry and offline behavior.
3. Passes the redistribution check on the actual release artifact, verifies
   permitted and independent assets separately, tests routes and tools, and
   confirms the new deployment. Do not remove the standing gate on the
   strength of this transport test.

The two catalogue generations are not interchangeable without those steps.
