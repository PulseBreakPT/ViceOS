# GTA VI Companion (unofficial fan site) — PRD

## Problem statement
Unofficial, fan-made GTA VI encyclopedia/guide/tracker/map/tools site. English content, original code, official Rockstar images only,
certainty labels (official / community / speculative / unknown), device-local favorites and progress, data-testid on everything.

## Architecture
- React (3000) + FastAPI (8001) + MongoDB. Manifest-driven routes: `backend/sitemap.py` -> `/api/routes`; templates in `frontend/src/pages`.
- Entities: `backend/catalog.py` (GTA Town data files, Open GTA 6 Map, Rockstar official) seeded into Mongo.
- **Record sheets (fichas)**: `backend/content/records/<key>/<slug>.json`, loaded by `backend/records.py`.
  - `key` = entity category (vehicles, weapons, ...) or sheet key (`entity` of the sheet route, else slugified path e.g. `guides-gear`).
  - Fields: key, slug, name, kicker, summary, status, checked, source, credits, metrics [[value,label]], sections [{title, blocks}], sources, optional `entity` {subtitle, facets} to create a new catalog entity.
  - Block types: p, sub, facts, list, steps, table (S/A/B/C/D cells become tier badges), groups (accordion price lists), qa.
  - API: `/api/catalog/{cat}/{slug}` returns `record`; `/api/records/{key}/{slug}`; `/api/page` merges record cards into sheet `records`.
  - UI: `frontend/src/components/Record.jsx` (metrics strip, sticky section nav, numbered section cards, source card) used by `Detail.jsx` and `SheetRecord` in `Sheet.jsx`. Records sort first in catalogs with a "Full record" chip.
  - Adding a record = drop a JSON file in the folder, restart backend.
- Generator used for the samples: `/root/tools/gt/build.py` (parses saved GTA Town pages).

## Implemented
- 2026-12: site structure, 156 routes, design system, effects, responsive pass.
- 2026-12-09: 54 sample record sheets from GTA Town, one or more per category (24 entity categories + 27 sheet pages), each with "Data: GTA Town" link to its source page; map-derived ones also credit gtadb.org CC BY 4.0. Smoke-tested by API + screenshots (desktop and mobile); no testing-agent run.

- 2026-12-09 (2): 35 more records (5 each for vehicles, weapons, missions, characters, trophies, cheats, challenges; 89 total, list in `/root/tools/gt/more.json`).
  List items carry `ref: [category, slug]` and render as links to the local record (193 links). Steps in every record, plus lists in collectibles/activities/guides/robberies,
  are tickable with a progress bar; state in localStorage `vi.checks` (included in export/import). Smoke-tested by screenshot script only.

- 2026-12-09 (3): 31 more records (5 each for brands, radio, animals, shops, collectibles; 5 new secrets created as new entities via `entity`); 120 total.
  Tables carry `refs: {cellText: [category, slug]}` and accordion rows an optional third element `[category, slug]`, matched by unique entity name at build time (64 table links, 8 accordion links). Smoke-tested by screenshot script only.

## Backlog
- P1: `/progress/collections/aircraft` and `/progress/collections/all-terrain` render Not Found.
- P1: map search result tap times out in automation.
- P2: hairstyles/tattoos/makeup samples are thin (source has list rows only); leftover link stubs like "Full ranking" in some paragraphs.
- P2: fill remaining records per category; local links between records.
