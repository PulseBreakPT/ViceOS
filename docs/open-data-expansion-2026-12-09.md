# Open data expansion — 9 December 2026

This batch commits 17 complete, attributed entity datasets (3,808 source rows) and two additional review snapshots. Source rows are not unique game entities. The GTA Atlas material and its adapted evidence blocks remain under CC BY-SA 4.0; GTA6Gang material is CC BY 4.0. Preserve the source and licence links. Do not infer a licence for game artwork or upstream content.

## Imported and connected to record loader
- GTA6Gang: vehicles (231), weapons (149), animals (255), stores (377), songs (832). https://gta6gang.com/pages/gta6-open-data.html — CC BY 4.0.
- GTA Atlas: animals (57), characters (46), cheats (61), collectibles (39), completion (35), interiors (37), locations (1005), missions (88), properties (19), trophies (55), vehicles (324), weapons (198). https://atlasgta.com/data/index.json — CC BY-SA 4.0; credit GTA Atlas and GTA VI Map Tiles and Landmarks Data (CC BY 4.0), map.gtadb.org. No map tiles copied.

## Additional review snapshots
- GTA6Gang fact ledger: 188 claims, statuses preserved; not automatically published as confirmed facts.
- GTA VI Radio: full returned JSON with 22 stations; attribution GTA VI Radio and Rockstar credits. Review against existing song list, do not sum overlapping tracks.

## Other previously identified leads
These are leads from the earlier 41-resource discovery, not a claim that every URL or licence was independently verified in this batch. Existing integrations and policies remain governed by backend/data/source_registry.json. Do not import data from an unverified lead until its provenance and redistribution terms have been established.

| Lead | Disposition |
|---|---|
| https://gtatown.com/creators/data | Existing integration; no new bulk redistribution permitted |
| https://vice-city.app/developers | Access/terms review required |
| https://github.com/outlawdb/datasets/ | Existing registry; file-specific rights review |
| https://github.com/fbritoferreira/gta6 | Existing map source |
| https://www.gta6brands.com/data/ | 117 sourced in-game observations retained from 551; factual index only; non-commercial terms, source prose excluded |
| https://mapheist.com/en/data/ | 141 CC BY 4.0 points imported; exact named entities receive references, coordinates remain staged |
| https://sixbureau.com/pt/data | 1,980 trophy rate rows and 36 player-count observations; credit retained, latest non-hidden exact trophy matches displayed |
| https://leonidabay.com/en/open-data | Existing reviewed source; no new import |
| https://gta6.guide/data/ | Pending verification |
| https://gta6help.com/map/data/ | Index verified; bulk places JSON inaccessible through retrieval; upstream terms and coordinate system need review |
| https://gta6safecodes.com/data | 48 game codes and 40 robbery rows imported under CC BY 4.0; exact mission/robbery links only |
| https://fullsweepmap.com/developers/ | Pending API and licence review |
| https://gta6maps.io/gta-6/map-data | 798 CC BY 4.0 sourced markers imported; no coordinate conversion; exact identities only |
| https://github.com/LeonidaLab/ | Existing registry leads |
| https://jeanropke.github.io/GTAVIMap/ | Pending verification |
| https://github.com/NotHGM/gta6-hash-database | Existing reference-only policy |
| https://github.com/DurtyFree/gta-vi-data-dumps | Existing reference-only policy |
| https://github.com/Zia-ullah-khan/gta6-car-spawn-maps | Existing reference-only policy |
| https://github.com/OnlyMoisties/gta6-native-db | Technical lead; no game dumps imported |
| https://github.com/peyton78hockey-rgb/gta6-vehicles-master | Existing reference-only policy |
| https://github.com/lmdatech/gta6-leonida-atlas | Pending verification |
| https://github.com/darpanarora82/gta6-tracker | Pending verification |
| https://github.com/gta6map/gta6map.github.io | Pending verification |
| https://github.com/psviethoa/gta6-text-lang | Text rights review; no game text dump imported |
| https://github.com/RAGEngineer/GTAVI-Native-Database | Technical lead; no bulk import |
| https://gtasix.how/data/ | 94 current CC BY 4.0 facts imported after confirming the updated manifest; review only |
| https://github.com/xpbeats00-sudo/gta6-hq | Reviewed at `e5a5b74b8bbc15e7b5412a3f18a7385231c4f7d8`: 82 character rows and 79 image paths reconciled; no licence file found, so 0 claims and 0 images imported |
| https://github.com/OpenVI-CE-Team/GTA6-StringsDatabase | Technical lead; no game text dump imported |
| https://github.com/holdmysocks/SixNG | Tooling lead; not a licensed catalogue |
| https://github.com/HolyRoses/gta6-explorer | Tooling lead; not a licensed catalogue |
| https://github.com/CherryXIV/GTA-VI-RadioSimulator | Pending verification; no audio imported |
| https://github.com/appdoze/gta6-save-cli | Pending upstream provenance/rights review |
| https://github.com/SaveRift/SaveRift-Ecosystem | Pending GTA VI-specific rights review |
| https://api.gtadb.org/ | Existing GTADB lead; coordinate and attribution review |
| https://huggingface.co/datasets/OpenMOSS-Team/GTAVI-preview | Pending media rights review |
| https://github.com/DavidAslanyan/gta6-impact-monitor | Pending verification |
| https://github.com/oguzhanozfe/gta-vi-port-research | Technical lead; no game dumps imported |
| https://github.com/Ahmet-Dedeler/awesome-gta6-reverse-engineering | Directory lead, not a dataset |

## Reconciliation

Only exact, unambiguous entity matches receive source-labelled sections. Existing fields, images, entity IDs and official status stay unchanged. Store branches require corroborating district; map positions are not converted. Unmatched rows are retained for manual review; no automatic creation of new game entities. Song credits are deduplicated within each matched station. New tests are included in normal CI. No claim is made of independent confirmation of every source assertion, or completion of all 41 resources.

## Second wave
Five additional complete snapshots, 1,121 source rows, with original attribution and status preserved. Total: 4,929 rows across 22 datasets, plus the separate ledger and radio review snapshots. Exact identity matching and source-specific coordinates are enforced. No new map pins are created from unverified coordinates. GTA VI HOW facts are staged, not automatically presented as game facts. No new artwork is reused. CI reports linked rows and distinct enriched sheets, separately from raw import totals.

## Consensus-created sheets
Eight wildlife identities absent from the existing catalogue are now created as individual community sheets only because GTA6Gang and GTA Atlas use the same normalized name and the same stable slug. The engine blocks an addition when an existing name, slug or alias already covers it, or when providers disagree on the identity. The sheets retain both provider references and licences, carry no guessed image or coordinate, and do not present either catalogue as independent primary confirmation.

## Third wave: brands and trophy statistics
2,133 factual source observations imported across three snapshots. All 117 in-game brand observations have HTTPS source references; 434 external marketing entries were excluded. The 1,980 rates and 36 population rows describe tracked Exophase players, not the whole game population. Historic series and population counts remain staged; only latest exact non-hidden trophy matches appear in sheets. GTA Town's static redistribution blocker remains in force: permission or a reviewed replacement of restricted data is required before Pages deployment. No bypass or alteration of release policy.
