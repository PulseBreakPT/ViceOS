# ViceOS display-only release candidate

This candidate joins the staged native frontend, six display-only catalogues,
editorial section and image work, and the public parity check. Pages uses the
separate display-only profile for this release. The legacy profile still cannot
export until its original redistribution gate passes. The API profile and Pages
environment permissions are unchanged.

## What is in the candidate

- UI, editorial content and independently reviewed media references from the
  test build. Publisher media are linked or loaded at the publisher; packs
  are not copied.
- Community outfit `all-black-suit-in-vice-style` keeps its old address.
  The new profile credits masterdogwalker and links to the original post and
  reference page; it does not reproduce the photo, garment-price table or copy.
- GTA Town's six catalogues populate from the original HTTPS source in the
  browser. No copied upstream response, tier table, per-vehicle statistic dump
  or full source sitemap is emitted. Local editorial notes and verified
  embed links are separate. Embedded vehicle photos remain click-to-load.
- Source links on search results and quiz/ranking views are real links; the
  ordinary per-entry credits still apply.

## Reproduce the review

From the repository root, using a fresh local directory:

```sh
python scripts/export_display_candidate.py --out /tmp/viceos-review-data
python scripts/check_display_candidate.py /tmp/viceos-review-data
python -m unittest tests.test_display_candidate tests.test_release_preview_parity
node --test frontend/test/*.test.mjs
python scripts/validate_data.py
```

The exporter stages its output and only leaves a candidate directory after
the independent data guard passes. Keep temporary copies of the live provider
responses outside the artifact, and compare the current public manifests with
the rendered projection using `scripts/release_preview_parity.py`. Producer
data and diagnostic inputs are not build assets.

For the next release review, build in a clean checkout with
`REACT_APP_STATIC_MODE=true`, `REACT_APP_ROUTER_MODE=hash`,
`REACT_APP_GTA_TOWN_DISPLAY_ONLY=true` and `PUBLIC_URL=/ViceOS/` using the
candidate data copied to `frontend/public/data` **only in that checkout**.
Verify the frontend bundle, image references, provenance, source credits,
six cross-origin live requests, existing progress, deep links, mobile/desktop,
and behavior if any upstream is unavailable. Re-run the data guard against
the final build, not only the data used to create it. Validate the existing
branch/environment protections and review how the production workflow
selects a compliant display-only build before enabling a public rollout.
A passing fingerprint check is not universal proof of permission, and
route parity does not mean every legacy paragraph or image was copied.
