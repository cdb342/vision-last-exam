# Wall ligature register

Giorgos Sfikas, Panagiotis Dimitrakopoulos, George Retsinas, Christophoros Nikou and Pinelopi Kitsiou. [Bessarion, DAS 2024](https://www.cs.uoi.gr/~sfikas/DAS2024-bessarion.pdf). The [Bessarion dataset](https://github.com/Archaeocomputers/Bessarion/tree/34f693d11a5d76a4d0f7ad6edfd2c46b974e2da2) supplies both the images and the PAGE polygons and transcriptions. [Repository license](https://github.com/Archaeocomputers/Bessarion/blob/34f693d11a5d76a4d0f7ad6edfd2c46b974e2da2/LICENSE.md) · [Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/). The adapted images, target coordinates and derived readings remain available under CC BY-SA 4.0. No additional restrictions on these materials are intended. Preserve attribution and the same license for adaptations.

* 5 · [photograph](https://raw.githubusercontent.com/Archaeocomputers/Bessarion/34f693d11a5d76a4d0f7ad6edfd2c46b974e2da2/dataset/image_resources_raw/Agia%20Triada%20-%20Molyvdoskepasti/XX%20-%20Molyvdoskepasti%20dytika%20toy%20Ieroy%20Vimatos/epigrafi2.jpg) · [PAGE data](https://raw.githubusercontent.com/Archaeocomputers/Bessarion/34f693d11a5d76a4d0f7ad6edfd2c46b974e2da2/dataset/image_resources_raw/Agia%20Triada%20-%20Molyvdoskepasti/XX%20-%20Molyvdoskepasti%20dytika%20toy%20Ieroy%20Vimatos/epigrafi2.xml)
* 12 · [photograph](https://raw.githubusercontent.com/Archaeocomputers/Bessarion/34f693d11a5d76a4d0f7ad6edfd2c46b974e2da2/dataset/image_resources_raw/Moni%20XX%20-%20Gkrimpovo/DSC_0381.JPG) · [PAGE data](https://raw.githubusercontent.com/Archaeocomputers/Bessarion/34f693d11a5d76a4d0f7ad6edfd2c46b974e2da2/dataset/image_resources_raw/Moni%20XX%20-%20Gkrimpovo/DSC_0381.xml)

A uses epigrafi2 at Agia Triada, Molyvdoskepasti. B and C use DSC_0381 at
Moni XX, Gkrimpovo.  From the task root, run
`python3 -B authoring/generate.py EMPTY_DIRECTORY` with Python 3.11 or 3.12
and Pillow 11.3.0.  The bundled `sample/` supplies `5.xml`, `12.xml` and the
three precomposed photographic sheets, so no download or full page photograph
is needed for reproduction.  The generator verifies and reproduces the three
task JPEGs and `tests/gt.json` byte for byte.  With the full source archive,
the same generator accepts a second directory containing `5.jpg`, `5.xml`,
`12.jpg` and `12.xml`.  The worksheets and adapted transcriptions remain
under CC BY-SA 4.0.

The generator links Glyph centers inside Word polygons, orders the glyphs horizontally and requires exact Unicode agreement with the separate whole-word record. Both annotation levels belong to one Bessarion project, not independent specialist readings. Rows were inspected at full or half resolution, omitting notably degraded examples. For example DSC_0381 words r660 and r673 were excluded because the lettering is faint. Both C2 and C4 read ΚΑΘΗΓΟΥΜΕΝΟΥ, but the grouping differs, giving a direct cross-check. In A2 the terminal construction ΤΕΛ is a single group. In B6 the outline identifies ΓΙ together, and B5 gives a different construction ΑΓ. The global tally comes from the chosen words and is provided to help resolve uncommon spellings. Up to three entire readings can differ.

For each word take the union of the glyph bounds plus 20 horizontal and 14 vertical pixels on both sides. The sample was converted to grayscale, contrast-stretched with 1 percent cutoff, resized with Lanczos and placed twice on the sheet. Only the second copy shows the original PAGE polygons in alternating red and blue. No strokes were redrawn. JPEG quality 84. The generated notes enumerate original word IDs, individual glyph IDs, crop coordinates and their readings. The split into named groups is given in the image, so no subjective decision about how to segment a ligature is graded.

## Reproduce the checks

Run `python3 -B authoring/replay.py` from the task root with Python 3.11 or
3.12 and Pillow 11.3.0.  It independently checks the PAGE word and glyph
geometry, reconstructs all 27 rows, regenerates the task files in a temporary
directory, exercises the verifier at the 24-row threshold and rescoring the
three saved blind answers.  See `verification.md` for the results and
limitations, and `../NOTICE` for attribution and share-alike terms.
