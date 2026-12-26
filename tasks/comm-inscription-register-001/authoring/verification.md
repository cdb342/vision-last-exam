# Verification of the wall-letter register

## Source, license and reference

The photographs and PAGE annotations come from the Bessarion dataset at
commit `34f693d11a5d76a4d0f7ad6edfd2c46b974e2da2`, described by Sfikas and
colleagues at DAS 2024.  The source repository is licensed CC BY-SA 4.0.  The
task uses photograph `epigrafi2` (page 5) for A and `DSC_0381` (page 12) for B
and C.  The task and its adaptations remain available under the same license.

`authoring/sample/` includes the two source PAGE XML files and precomposed
sheets A, B and C.  `authoring/replay.py` does not call the generator's
word-to-glyph routine.  It reads the PAGE polygons independently, applies a
ray-casting point-in-polygon test to each Glyph center, checks that every
selected Word is covered by horizontally ordered Glyph records with the same
Unicode transcription, and reconstructs all 27 rows.  The check finds 157
outlined groups and 209 letters, matching the 27-row group-count table and
global tally in `instruction.md`.  The public JPEGs are 1580 by 2160 RGB with
no EXIF metadata, and equal the packaged sample bytes.

Both Word and Glyph annotations were produced within one Bessarion project.
They are two levels of one annotation source, not independent specialist
readings.  The manual crop selection, grayscale conversion, one-percent
contrast stretch, Lanczos resizing and alternating red/blue outline drawing
are documented in README.md and `generate.py`.  Regenerating from the bundled
sample reproduces the three task JPEGs and `tests/gt.json` byte for byte.

## Verifier, threshold and blind trials

The verifier requires all 27 strings to have the stated structure and counts
complete row equality, including `.` group boundaries.  The inclusive pass
threshold is 24 of 27 rows.  The replay checks 24 correct rows passing and 23
failing, in addition to missing and oversized files, invalid UTF-8, duplicate
keys, non-finite numbers, schema errors, lowercase Greek, spaces, empty
groups and groups longer than four characters.  The oracle payload is
rescored as well.

GPT-6.3 Astra High ran in three separate offline Docker workspaces with web
search disabled and no access to the reference, verifier or previous answers.
The output JSON files are saved unchanged.  Replaying the actual verifier on
them gives:

| Trial | Correct rows | Wrong rows | Pass |
|---|---:|---|---:|
| 1 | 23/27 | A3, B1, C5, C6 | 0 |
| 2 | 21/27 | A2, A3, A4, B1, B6, C9 | 0 |
| 3 | 18/27 | A2, A3, A4, A8, B1, B6, C3, C5, C9 | 0 |

All three answers are schema-valid.  B1 was missed in every trial.  B5 and B6
show why the outline matters: B5 groups `ΑΓ`, while B6 groups `ΓΙ`; the
normalized Greek transcription alone would not expose that distinction.
C2 and C4 both transcribe ΚΑΘΗΓΟΥΜΕΝΟΥ but divide the outlined groups
differently.  These rows, together with the degraded ligatures in A3, C5 and
C6, are the main places where an expert rereading would add evidence.  The
three-row tolerance in the task is intentional and is not presented as a
claim that every source reading has been independently confirmed.

## Fixed-version evidence

SHA-256 of the public task assets and reference:

| File | SHA-256 |
|---|---|
| `environment/assets/A.jpg` | `ebd1c6a18b10138db2e805c8d94cabceddf3735dbf954c053eeb156a107c5c92` |
| `environment/assets/B.jpg` | `978306611b9def0c1c5e7255cde3b82d64ee7f2868f3e09bc82f1663be422194` |
| `environment/assets/C.jpg` | `5c1be18a68adb74ae72fe56f8b41bf24f443094d10cd064947cf537e510ac119` |
| `tests/gt.json` | `d75ba940bc7a9b68ae887ccb46f7834a926e9b9ca078f08a6c3b3e611d948c43` |
| `authoring/sample/5.xml` | `5f3bbbbf2728d21793e5d9998ddefabe47ba76117cf1bbd9ab4f88da1ffe22e0` |
| `authoring/sample/12.xml` | `78e5bc9e50e420ce3007459a651bbd26326a976411cf39b42c098a0d9bd6161e` |

The submission adds attribution, reviewer documentation, scripts, the compact
annotation sample and the three saved answers.  The prompt, image bytes,
reference and grading code are unchanged from the blind-trial version.

## Reproduction

From the task root, with Python 3.11 or 3.12 and Pillow 11.3.0:

```sh
python3 -B authoring/replay.py
out=$(mktemp -d)
python3 -B authoring/generate.py "$out" authoring/sample
cmp environment/assets/A.jpg "$out/A.jpg"
cmp environment/assets/B.jpg "$out/B.jpg"
cmp environment/assets/C.jpg "$out/C.jpg"
cmp tests/gt.json "$out/gt.json"
```

See `../NOTICE` for required attribution and share-alike terms.
