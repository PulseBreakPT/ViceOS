# GTA6 HQ character-source review

ViceOS inspected revision `e5a5b74b8bbc15e7b5412a3f18a7385231c4f7d8` of
`xpbeats00-sudo/gta6-hq` as a research lead. The repository exposed 82 character
rows and 79 paths under `images/characters`, but no root licence file was found.
Its README and data structure do not grant permission to redistribute compiled
prose or media. The existing source-registry policy therefore remains
`reference_only`.

## Reconciliation result

| Surface | Reviewed | Existing identity match | Unresolved | Imported |
| --- | ---: | ---: | ---: | ---: |
| Character rows | 82 | 74 | 8 | 0 |
| Character image paths | 79 | 73 | 6 | 0 |

The 18 non-exact image matches are explicit canonical-name decisions, such as
`donnie` to `donnie-carter`, `kat` to `katerina-rosselli`, and `the-hitman` to
`niko-bellic`. They prevent duplicate dossiers; they do not prove that the
upstream image is licensed, authentic, or suitable for publication.

The unresolved dossier leads are Camillo, Declan, Dobbs, Joe, Kent Paul, Macca
the Gator, Ms. Sharleen and Phil. ViceOS did not create fichas for them because
the reviewed repository is not independent record-level evidence. The six
unresolved image paths are the same set excluding Declan and Dobbs, for which no
character image path was present in the inspected tree.

No upstream text, JSON rows, images, coordinates, prices or statistics were
copied. A future import requires both reliable entity corroboration and an
explicit compatible licence or permission for each media asset.
