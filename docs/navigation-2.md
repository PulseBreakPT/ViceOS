# SSS Navigation 2.0

The existing routes, banners, records and visual identity remain in place. The six navigation groups are a view over the canonical registry, not a second router. The main menu, desktop rail, home category cards, contextual links, and full page index use the same hierarchy. Every registered route is exposed in the menu and `/sitemap`, including non-navigation and spoiler-marked routes. Spoiler-aware recommendations and database content retain existing preferences. Future routes fall into a deterministic category fallback rather than silently disappearing.

Quick access ranks saved categories and recent named pages before default shortcuts. History and category memory use existing device-local storage. Individual records remain accessible through their original catalogues and search; the full index enumerates named routes, not every dynamic record.

Release checks traverse every menu group and topic in Chromium, collect real visible links, compare all destinations against the current release manifest, click a catalogue link, verify the full index and exercise its search. Both 390px and 1440px viewports must pass, in addition to the pre-existing route rendering gate. The source-level tests regenerate the route fixture from the current backend registry. Publication is not confirmed until the actual deployment workflow passes.
