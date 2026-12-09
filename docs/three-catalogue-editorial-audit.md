# Hub / VicePortal / ViceOS editorial comparison

Reviewed 9 December 2026. **ViceOS is the only destination.** Hub and VicePortal are leads and coverage comparators, not republication licences or independent confirmation of the same upstream record.

- Hub: published entries snapshot, 9,307 active rows filtered by publication status; includes thousands of map and collectible rows.
- VicePortal: model built from commit db71b10ea5fa6d4005b32f9c41eaef56493cebb9, 11,435 entries, including imported map records, songs and the archive.
- ViceOS: base commit 324e798d944c86c2aea9a7cfe2dd454bd7cb4e13, 3,762 catalogue entities, 9,819 separate pins and 928 record payloads. These totals use different units and must not be subtracted as a missing-content count.

| Topic | Hub | VicePortal | ViceOS decision |
| --- | --- | --- | --- |
| Vehicles | 560 names on vehicle paths | 560 vehicle names | Same 560 after normalization; do not reimport. At the baseline, 556 have record payloads. That number does not assess editorial depth or photography. |
| Rail | Named rail directory and challenge guide | Rail Tour and transport pins | Add original notes to six matched existing stations and the existing Rail Tour challenge. Leave ambiguous generic markers unchanged. |
| Range medal progress | Venue and medal breakdown | Trophy, venue locations and progress entry | Add the two-venue breakdown and distinguish the full set from Marksman and Pro Marksman in existing entries. |
| Official fixes | Dated, detailed index | No equivalent located in the catalogue | ViceOS already has a dated official Fixes summary. Compare by claim before proposing more detail; do not add another fix page. |
| Fishing | Detailed tackle directory | Pro Angler entry | ViceOS already has fish dossiers, including Candy Fish. A cross-species tackle guide is a separate opportunity, not a reason to duplicate species. |
| Bret's requests | Separate guides for all 15 decks | A general Target Deck entry | Keep as a review candidate for ViceOS; check the underlying names, reveal conditions and spoiler policy before integration. |

For the first batch, only the [reported train](https://www.powerpyx.com/gta-6-all-train-stations-locations/), [ferry](https://www.powerpyx.com/gta-6-all-ferry-terminals-locations/), [challenge](https://www.powerpyx.com/gta-6-all-challenges-guide/) and [medal](https://www.powerpyx.com/gta-6-all-shooting-range-gold-medal-challenges/) gameplay details were used. No station order, timetable, new map point, image or third-party dataset was imported. No original text or frontend from either comparator is included.
