# Verification of the seven-order plates

## Source and reference

The sixteen source lines are from `test_rand` in HHD-Ethiopic v1.0, DOI
10.5281/zenodo.7978722.  The package includes a compact `sample/` containing
the original PNG files, their individual `.gt.txt` files and `index.json`.
Each index entry records the source paths, SHA-256 hash, published CSV row,
aggregate text and detected horizontal ink runs.  The two public task images
were then regrouped, enlarged with nearest-neighbor interpolation and marked
with seventeen small editorial dashes.  The generator reproduces both task
PNGs and `tests/gt.json` byte for byte from this sample.

`authoring/replay.py` independently reads every original PNG back, hashes it,
recomputes the horizontal ink runs, compares the per-line text with both the
published CSV row and aggregate transcription, removes the word separator,
applies the seventeen exclusions and converts the remaining characters to
orders using the vowel suffixes in their Unicode syllable names.  This avoids
the `ord(character) % 8` relation used by `generate.py`.  The rebuilt strings
contain 199 retained signs and equal `tests/gt.json`.

The per-line and aggregate source labels belong to one publication.  They
therefore establish internal consistency rather than three independent expert
collations.  The seventeen discarded positions are documented in README.md;
the source reading is retained in `sample/` and is not edited in the task
images.  No new assertion is made about the disputed historical readings.

## Verifier and blind trials

The verifier compares each of sixteen strings by Levenshtein edit distance and
accepts exactly the inclusive sum limit of 22 for 199 retained digits.  Its
replay checks reference and key-order acceptance, missing and empty files,
duplicate object keys, invalid UTF-8, the 1 MiB limit, non-finite values,
schema and type errors, non-ASCII digits, strings longer than 40 digits, and
the exact 22/23 edit boundary.  The oracle payload is also rescored.

GPT-6.3 Astra High produced three separate blind answers in offline Docker
workspaces without web search or access to the reference.  The saved JSON
files preserve those answer values.  Replaying them against the unchanged
verifier gives:

| Trial | A line distances | B line distances | Total | Pass |
|---|---|---|---:|---|
| 1 | 2, 3, 1, 2, 2, 2, 2, 1 | 1, 1, 6, 3, 4, 2, 3, 1 | 36 | 0 |
| 2 | 0, 1, 1, 3, 3, 1, 1, 0 | 0, 0, 7, 2, 4, 2, 2, 3 | 30 | 0 |
| 3 | 2, 0, 1, 2, 1, 1, 1, 1 | 2, 1, 4, 1, 1, 2, 2, 1 | 23 | 0 |

The closest blind answer is one edit over the inclusive limit.  All three
answers contain real order confusions in multiple lines, including B3, rather
than schema failures.  The source reading is the reference; disagreement of
the model does not by itself prove a source error.  Retained positions that
remain useful for expert review include A1.8, A6, B3 and B7.4; the blindness
and per-model results are reported as difficulty evidence.

## Reproduction

From the task root, with Python 3.11 or 3.12 and Pillow 11.3.0:

```sh
python3 -B authoring/replay.py
out=$(mktemp -d)
python3 -B authoring/generate.py "$out" authoring/sample
cmp environment/assets/A.png "$out/A.png"
cmp environment/assets/B.png "$out/B.png"
cmp tests/gt.json "$out/gt.json"
```

Unlike the historical extraction notes, the repository sample is sufficient
for both reproducibility checks.  The source archive is only needed to
re-extract the sample from Zenodo.  See the attribution in `../NOTICE`.
