# Open Map Synchronization Engine

Source: [Open GTA 6 Map (fbritoferreira)](https://github.com/fbritoferreira/gta6), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The data is adapted to ViceOS layers and identities; the licence does not cover Rockstar screenshots. No screenshot or icon binaries are copied by this engine.

The original snapshots remain the stable baseline. `backend/data/open_map_sync.json` contains an immutable upstream revision, additive pins, edition metadata, aliases, unresolved identity conflicts and retired IDs. Existing names, coordinates, categories, curated descriptions, route slugs and saved progress IDs are preserved. Legacy layer conversions prevent parallel duplicate categories. New kinds, ambiguous replacements and removal candidates require editorial review. The exact-name coordinate match is intentionally conservative; it does not prove that every distinct upstream ID is a distinct objective. The upstream screenshot index is not an image licence.

Both backend and Pages exporters consume the same overlay through catalogue assembly. Florida links use reviewed community match fields; disputed matches are not linked. Existing geometry is preserved until geometry changes can be reconciled with the coordinate system. Existing same-as pairs and changed descriptions/classifications are not silently migrated.

Run `python scripts/sync_open_map.py` for dry-run or add `--write` to stage the overlay. The scheduled workflow runs twice per hour, subject to GitHub scheduling delays, validates the candidate and opens a review PR; it never pushes to main or bypasses CI. Repository settings must allow Actions to open PRs. PRs made with GITHUB_TOKEN may require a maintainer-triggered CI run before merge. No automatic publication is enabled.

A source revision with no relevant changes does not modify content beyond provenance. To roll back, revert the overlay commit. Upstream removals are not automatically deleted. No route optimizer, new minimap layout or screenshot publication is included in this initial integration.
