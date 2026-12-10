# ViceOS SSS Intelligence v1

The twelve capabilities share the existing route registry, catalogue adapter, React components and editorial data. No new framework or model inference is introduced.

| Engine | Implementation |
|---|---|
| Context | Route intent and reading density, including dynamic dossiers, on the shared layout. |
| Visual | Shared heading sizing; previously established image-specific contrast and always-visible text retained. |
| Layout | Reading widths, safe text wrapping and existing component hierarchy. |
| Image | Unique reviewed route assignments retained; canonical gallery identities, pre-indexed widths and responsive image sources. |
| Data | Category/slug deduplication, source-preserving display, read-only local release coverage and duplicate audit. |
| Navigation | Explicit editorial relations and children before general siblings; spoiler-safe suggestions. |
| Search | Exact, prefix and token matches before bounded title synonyms and single edits; matching backend implementation. |
| Filter | Contextual disjunctive counts with selected zero-result values retained for removal. |
| Responsive | Shared reading and toolbar rules; source sizes for cards; 390px/1440px release checks. |
| Performance | Stop closed search requests, score each search candidate once, reuse existing immutable media cache. |
| Quality | Automated route/template/banner, data coverage and browser release gates. |
| Editorial | Existing category-specific section ordering retained; verified summaries normalized, no invented text. |

The browser audit intercepts only the candidate site's own files in an isolated Chromium context at the production origin, preserving actual provider CORS rules. It tests every named route in both viewport sizes and one available unmasked local catalogue entry per routable category. It checks route errors, map readiness, overflow and hidden essential text; it is not a full WCAG certification, exhaustive interaction test, or a render of every dynamic slug. Live provider availability is a dependency; the existing redistribution gate remains unchanged. Missing summaries, artwork and sources appear in the local QA report rather than being fabricated. No QA reports are copied into the public build. A failed gate prevents upload/deployment.

CI reports are diagnostic, not proof of success until the corresponding workflow completes.
