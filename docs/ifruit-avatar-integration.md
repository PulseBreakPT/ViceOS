# iFruit avatar integration

Status: staged code only; no binary files transferred, no assets approved for publication.

Source: https://www.instagram.com/p/Dg5zU4Eh89N/ (@grandtheftauto6). The maintainer supplied the collage and requested the 16 crops; public reuse basis for the third-party compilation is still to be documented. The crop pack contains 256 × 256 WebP circular images, with transparent corners, exact character slugs, and a per-file digest manifest. Roxy is mapped to `roxy-rashad`.

## Release checklist

1. Transfer the exact prepared ZIP's 16 WebP files to the feature branch only after the media publication register has a documented basis for each requested use; do not copy pending images into the public build. Record the original source, exact digest, credit, crop modification and bounded character header/relationship placement.
2. Place approved files in `frontend/public/static/ifruit-avatars/` and set only those matching entries in `frontend/src/lib/ifruitAvatars.json` to `approved`. Keep pending entries inactive; do not use the avatars as main portraits, banners or generic galleries.
3. Check every file against the supplied manifest, confirm 256 × 256 dimensions and transparent corners, validate exact names, and test masked records, missing assets and the GitHub Pages base path.
4. Verify header and relationship chips at mobile, tablet, desktop and TV widths, verify source link and no regressions to existing gallery, run CI and release-media validation, and merge only after passing. Verify the deployed release.

Prepared roster: jason-duval, lucia-caminos, vicki, brian-heder, cal-hampton, donnie-carter, mia-caminos, andy, nate-bozer, bae-luxe, roxy-rashad, kenton-rees, stefanie-gates, wyman, dwnply, lori-heder.
