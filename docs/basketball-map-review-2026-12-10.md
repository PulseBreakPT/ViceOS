# Basketball editorial review · 10 December 2026

**Baseline:** Pages tree from PR #74, commit `ebdd0a6550531661ecbada8b1e0af96d4804b60e`. All 100 hoop panels had an empty description; no editorial evidence link. No new entities or media. Existing positions, IDs, displayed numbers, Open GTA 6 Map credit and progress keys are unchanged.

**Map manifest:** each row of [hoop_pin_notes.json](../backend/data/hoop_pin_notes.json) names the stable ID and current title, the exact new text and the individual evidence file. Before: no text. Canonical permalink: `https://pulsebreakpt.github.io/ViceOS/#/map?pin=<id>`. The audited source revision and exact evidence-link rules are in [hoop_pin_editorial.py](../backend/hoop_pin_editorial.py). Gameplay frames were inspected for visible landmarks and read-only; none were redistributed or embedded. GTA Town's basketball index verified the series scope, not the numbering/provenance of each photo. PowerPyx and ViceOS use different orderings, so article numbers were not used as identity.

- 98 existing map panels with independently written notes. At the two overpass courts, the upstream evidence for `basketball-055` and `basketball-056` was byte-identical. PowerPyx's close maps and separate gameplay frames (37a/37 and 38a/38) distinguish the southeastern end of the east court and southern end of the west court respectively. The airfield hangar in `basketball-006` matches the distinctive grid windows and door seen in PowerPyx's 82 frame.
- Pending: `basketball-082` (Hoop 16, Hamlet), insufficient evidence to assign the correct basket in its prison yard; `basketball-036` (Hoop 65, Vice Beach), upstream art is not a qualifying gameplay reference. Neither was assigned an inferred note or image.

| Existing sheet | Before | Added | Evidence |
| --- | --- | --- | --- |
| [Basketball hoops](https://pulsebreakpt.github.io/ViceOS/#/activities/hoop) | 90 of 100; score once at each | In-game regional menu path, R3, Exploration layer and numbering caveat | [PowerPyx: map and regional tracker](https://www.powerpyx.com/gta-6-all-basketball-hoop-locations/) |
| [Basketball Rookie](https://pulsebreakpt.github.io/ViceOS/#/challenges/basketball-rookie) | Three different hoops in one in-game day; no precise grouping | One-stop four-hoop site in Port Gellhorn with a three-basket route | [PowerPyx: the four hoop positions](https://www.powerpyx.com/wp-content/uploads/gta-6-basketball-hoop-83-86a.jpg) |
| [Basketball Pro](https://pulsebreakpt.github.io/ViceOS/#/challenges/basketball-pro) | 100 hoops; work county by county | All five regional totals and how to continue after completing the 90-hoop checklist | [PowerPyx: regional breakdown](https://www.powerpyx.com/gta-6-all-basketball-hoop-locations/) |

The Python acceptance test checks fixed IDs, locations, credits, evidence paths, blank exceptions, safe failure and idempotence. Validate generated files and run browser checks before merge; GitHub records the PR status and actual Pages release.
