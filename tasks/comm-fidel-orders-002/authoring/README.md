# The seven orders

[HHD-Ethiopic v1.0, 25 May 2023](https://zenodo.org/records/7978722) · [DOI 10.5281/zenodo.7978722](https://doi.org/10.5281/zenodo.7978722) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The record names anonymous-Author. The [associated study](https://openreview.net/pdf?id=dUFf0pgkC7) by Birhanu Hailu Belay and colleagues describes the source manuscripts and supervision of the transcriptions. These lines are from the random test set (19th to 20th century material), not the separate 18th century test set. Published images are binary scans of historical handwriting. This adaptation selects and enlarges lines for a comparison of the forms that encode the seven orders, with the consonantal identity dropped. It does not use the dataset's original text recognition metric.

## Reproduction

With Python 3.11 or 3.12 and Pillow 11.3.0, run
`python3 -B authoring/generate.py EMPTY_OUTPUT authoring/sample` from the task
root.  The bundled `sample/` contains the 16 original PNG files, their
per-line `.gt.txt` files and `index.json`; all names, SHA-256 values, CSV rows,
aggregate text and detected column runs are recorded.  The generator checks
those records and rebuilds the two task PNGs and `tests/gt.json` byte for byte.
The artwork retains the full image including margins and extends the canvas
with plain white.  Enlargements use nearest-neighbor interpolation.  The two
public PNGs do not contain the text targets or metadata.

Run `python3 -B authoring/replay.py` to audit the source sample and reproduce
the verifier tests and three saved blind-answer scores.  The archive's test
split is named `hhd-Ethiopic/test.zip` inside the outer Zenodo package; its
recorded outer MD5 is `5c10be5831dbf4d05bca9b2f8192872a`.  The `test_rand` rows
are selected from `image_text_pairs_test_rand.csv` and
`test_text_rand_gt.txt` by the zero-based number in the PNG filename.  The
per-line and aggregate versions are labels from one publication and serve as
a consistency check, not three independent expert readings.

## Selection and evidence

The selection prefers legible lines with separated characters. Exclude numerals, exceptional columns outside the regular seven-order rows and punctuation other than the two-dot word separator. Require agreement of all three published labels. For every included line the number of disjoint horizontal runs of columns containing ink matches the number of written signs, including punctuation. Each punctuation run is small in comparison with the neighboring letters. setup.py stores column bounds, height and ink area per run. gen.py computes these again with a separate pixel scan and checks the source hash. It also checks every column number both by table position and by Unicode arithmetic. Repeated formations across the plates can be compared directly as described in the notes. An order error at one syllable need not spoil the rest of the line.

## Exclusions

Small dashes in the margin identify the letters not to report. The generator applies this list before building any target strings. A3.6, A4.6, A4.12, A4.14, A7.4, A7.5, B1.4, B1.11, B2.13, B3.1, B3.12, B3.13, B5.12, B8.6 and B8.12 are excluded because of possible alternate readings of feet, loops or fragmentary words. In particular B1.4 may show an alternative spelling of the personal name, in conflict with the released text. Two further exclusions at A5.11 and B2.3 cover similar forms of the first and sixth orders in a series with short strokes. The exemption list uses one-based indices after removing punctuation. No underlying writing is retouched. Neither the oracle strings nor the judge use any readings of these 17 letters. The source publication itself is preserved in the authoring sample. The scored sequences cover 199 letters. The maximum of 22 edit operations is unchanged.

The replay script reads the source PNGs anew, redetects the ink column runs,
checks the omission list and recovers the 199 retained orders from Unicode
syllable-name endings.  This avoids the code-point position formula used in
generation.  It does not independently establish every manuscript reading.
See `verification.md` and `../NOTICE` for the checks, blind trials and license.
