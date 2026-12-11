# ViceOS Adaptive Density Engine

Adaptive is the default and Comfortable is available in Settings and menu preferences. Both modes use the same registered routes, record contents, source links, image assignments, theme tokens, and spoiler protections. The 175 registered routes and dynamic detail renderers share the layout policy. Individual view selection is stored in the catalogue URL; density preference is stored on the current device.

| Capability | Implementation |
|---|---|
| Screen utilization | Compact header height, horizontal gutters and section rhythm |
| Adaptive density | Shared density policy with reversible device preference |
| Compact header | Content-sized transparent banners with unchanged artwork/contrast |
| Smart spacing | Scoped layout spacing tokens and tighter rows |
| Typography | Fluid display headings; readable body text preserved |
| Grid | Available-width based card columns |
| Card | No reserved empty metadata rows; same ranking and actions |
| Content priority | Home directory immediately after hero; source order retained in dossiers |
| Compact list | Alternate presentation of identical catalogue cards and data |
| Toolbar | Compact search, filters, sorting and view switch |
| Sticky controls | Desktop catalogue toolbar; no sticky toolbar in short/mobile view |
| Media | Shorter preview aspect ratios, original lightbox and credits retained |
| Sidebar | Earlier tablet/desktop two-column dossier and calculator layouts |
| Mobile | Compact touch controls, single-column fallback below 360 px |
| Tablet | Content-responsive grids, 820 px browser checks |
| Desktop | Wider useful area without covering navigation rail |
| Editorial | Flat article sections, reading width, complete text |
| Progressive disclosure | Existing technical references, source expansions and filters retained; guide section jumps |
| Rendering | Existing lazy loading, responsive image sources, pagination and immutable media cache retained; no additional data fetch for list view |
| Layout quality | Route navigation, readability, overflow, link/content integrity and real browser measurements |

## Measurement

CI on pull requests builds an isolated static release candidate and runs the same browser gate used by Pages. The 390×844, 820×1180 and 1440×900 viewports cover every registered route plus representative available local catalogue and sheet dossiers. Each loaded route is measured in Comfortable and Adaptive using the same DOM, data and viewport. The report records median header height, first primary content position (where applicable), page height, and count of fully visible primary units. These are measurements of the two modes in the new candidate, not an external historical benchmark. The audit verifies the density preference survives reload, catalogue list/grid toggling preserves record IDs, and existing full navigation tests still pass. It fails on route errors, horizontal overflow, unreadable content or lost content/links. The existing display-only provider policy is unchanged.

The release artifact contains no diagnostic reports. Reports are available in CI artifacts. No claim is made that every live provider slug has been individually rendered, or that quantitative targets have been reached before a successful browser run. Mobile measurements cover the selected device viewport, not every possible device. 
