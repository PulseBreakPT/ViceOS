# ViceOS data review

The first stage is an offline, fail-closed gate, not a bulk scraper. It leaves the
existing catalogue, search index, slugs, save keys and published site unchanged.

| Operation | Command |
| --- | --- |
| Catalogue baseline | `python scripts/data_intelligence.py audit` |
| Compare the supplied creator files | `python scripts/data_intelligence.py audit /private/vehicles.json /private/collectibles.json` |
| Compare an approved upstream revision | `python scripts/data_intelligence.py ogm locations /private/locations.json` |
| Stage selected distinct map candidates only | `python scripts/data_intelligence.py ogm locations /private/locations.json --approve-id REVIEWED_ID --output /private/new-plan.json` |
| Validate a curated GTADB landmark plan | `python scripts/data_intelligence.py gtadb-review /private/landmarks.json /private/review.json` |
| Check the standing static release gate | `python scripts/data_intelligence.py --check-release audit` |
| Run offline tests and build | `python scripts/validate_data.py && python scripts/export_static.py` |

The audit accepts at most one file per known creator category. Exact slugs are
compared at the field level. Changed fields, name matches without a stable ID
and missing upstream records are review events, not inserts, merges or
deletions. Compiled map attachments cannot be staged; compare them against the
original point provider and establish the coordinate reference first.

An OGM snapshot can be staged only if its bytes match a reviewed digest from
the source registry. Unknown IDs and nearby or same-name candidates are not
published automatically, and approved IDs are checked against one another.
The plan contains the upstream commit, checksum, licence link, attribution,
base checksum and selected geometry. It omits images and copied descriptions.
Generate it to a new path outside the repository; the CLI does not change the
catalogue or overwrite a previous plan. Review the plan before applying its
proposed changes in a PR. Roll back an accepted release with a normal revert,
never by silently replacing a snapshot or changing its historic IDs.

Legacy standalone GitHub and GitHub Pages distribution is a separate release
decision. The release check exits with status 3 while its source registry
records a standing blocker. Recording a source's URL or demonstrating a green
CI does not grant redistribution rights. This phase doesn't change production
workflows or credentials. Public API adapters, image matching, independent
per-claim confirmation and publication changes are not enabled in this phase.

## Release exposure and isolated editorial proof

`python scripts/release_scope.py --artifact /private/exported-data` reports
which of the known JSON surfaces carry rows matching a creator snapshot's
category, identifier, label and exact source URL. It also distinguishes
collection-index references and authored records that need their own review.
The check does not declare publisher permission or scan transpiled JavaScript,
HTML, other hosts or Git history.

Add `--preview /private/new-local-data` to generate a separate, curated
dataset from curated prose and a direct Rockstar reference rather than from
the existing catalogue. It can be opened in an isolated ViceOS test build at
`#/garage/vehicles/venturas-blvd-elegy`. It intentionally omits the technical
statistics, comparisons, map, collections, progress catalogues, full navigation
and third-party artwork. This demonstrates separation, **not** release parity.
Never replace the live data folder with this proof. Existing source licensing
and public copies still have to be resolved separately.

## Reviewed evidence and typed links

The isolated preview uses `backend/data/editorial_evidence_review.json`.
Each emitted field has a registered publisher, a locator on the source page,
a checked date and a verification state. The visible article exposes evidence
next to each sourced paragraph and under **Evidence by field**. Conflicting
or unverified values are not exported or indexed. A conflict with an active
singleton field blocks staging. The appearance of a model in an edition
listing does not establish a regular spawn, purchase price or measured speed.

The initial four reviewed entries reuse existing catalogue identities. The two
reviewed same-edition relationships are written in both directions. Target,
entitlement and source mismatches are rejected rather than inferred. This
preview does not promote game artwork, technical tables or third-party exports.

The normal application export receives a narrower metadata overlay on those
same four existing dossiers. It verifies the publisher's name, maker, type and
listed reward without overwriting existing prose, edition filters or technical
figures. The reward label refers to the publisher's configuration, not every
instance of the base model. The isolated preview alone demonstrates the new
bidirectional edition links.

## GTA Town source directory

The [GTA Town research directory](gtatown-research-directory.md) lists the supplied references by category and distinguishes source links from permission to redistribute an export.
