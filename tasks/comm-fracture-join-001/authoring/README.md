# Reconstructing the lower join

## Evidence available to the solver

Open [compare.html](compare.html) locally to compare two placements using only task PNGs. The column readings and circles are authoring annotations. All coordinates below refer to the displayed ink impressions, with the origin at the top left of the PNG.

- The prompt gives the common sequence 贞、王、旬. E shows a useful exemplar near x = 140. Its own column already includes 贞 above 王 and the curled 旬, so putting the same column of X immediately above it would repeat the first sign.
- X has a vessel-shaped 贞 near (100, 143) and a broad, nearly level break below. Orient the candidates by comparing their columns. Look for a continuation beginning with 王 above the curl of 旬. On F rotated 270° clockwise these occur at roughly (100, 97) and (106, 168). The impressions are worn, especially the first sign below the break.
- With X on the right, the apparent matching column near x = 283 begins with another 贞. 王 is farther down, with no room for the same curled sign below it. The near-flat edge alone is misleading. In fact none of 18 earlier edge-only settings ranked the published piece and turn first.
- On the left, aligning these columns moves X horizontally by about 0–6 pixels in the upright PNG frames. At threshold 140 the X center is at x = 109 and F spans x = 36 to 380. The implied fraction is about 0.21–0.23. Moving the center to the middle third would require a shift of at least 41.7 pixels from the unshifted position, about one column. The proposed right alignment shifts by about 183 pixels.

## Input-only comparison across all eight pieces

Run `python authoring/check.py` from the task folder with Python 3.11, NumPy and OpenCV. The first diagnostic uses no external image or stored answer. It is a retrospective way to test the proposed reading, not a blind baseline or a grading rule.

Five overlapping crops around the curl in E are compared with each candidate in four orientations at scales 0.7–1.3 in steps of 0.1. We isolate bright strokes by subtracting a wider blur, exclude a narrow outer margin, and use normalized cross-correlation. A peak predicts the horizontal position of the continuing column. Add the offset from the marked column of X to its center to assign a third. The search for the second sign below the break allows the peak 65–155 pixels below the local top, roughly one to two sign spacings in E. These are exploratory choices made after seeing the examples.

| E crop (x, y, w, h) | Best overall | F at 270° left | Middle | Right | Runner-up overall |
|---|---|---:|---:|---:|---|
| 114, 248, 50, 86 | F 270 L | .5911 | .4728 | .4621 | F 90 L .5875 |
| 112, 270, 50, 63 | F 270 L | .6669 | .4943 | .5128 | G 0 R .6291 |
| 116, 288, 47, 43 | F 270 L | .6962 | .5393 | .5757 | H 0 L .6534 |
| 110, 245, 60, 90 | F 270 L | .5781 | .4292 | .4302 | F 90 L .5650 |
| 110, 256, 58, 78 | F 270 L | .6271 | .4566 | .4764 | F 90 L .5757 |

All five regions favor the published placement. These are correlated checks. The first margin is small, so orientation should also be checked by reading the signs. For the second crop, extending the scales down to 0.6 preserves the winner. Removing the depth condition retrieves E itself first, then F 270 L. This is why the position in the sequence matters. Scores are similarities, not probabilities. No exhaustive uniqueness claim is made over arbitrary deformations or alternative readings.

## Independent reference for grading

[浮流, 繭山龍泉堂藏甲骨初步校理, item 10](https://www.fdgwz.org.cn/Web/Show/11039) identifies the lower join from a [photograph](https://www.fdgwz.org.cn/Content/ewebeditor/uploadfile/2023/07/20230731215400741085.jpg). The unidentified upper-right fragment is separate. The two relevant records correspond to Heji 36930 (Xu 3.32.5) and HeBu 12656 (Xu 6.4.2). The scholar establishes the join. We derived the task letter, rotation and third from the plate mapping.

For the separate reference check, pass a local copy of the article's [two-piece rubbing plate](https://www.fdgwz.org.cn/Content/ewebeditor/uploadfile/2023/07/20230731215401221086.jpg) as the optional first argument to check.py. SHA-256 of the 285 × 299 JPEG is `43f10b63cbdf1e817a6d2cb7de2bd2a15647b33b8d9a244d16660023e9c66a80`. Neither modern image is distributed. Registration is only for checking the key.

Mutual SIFT matches and a similarity fit with a three-pixel inlier cutoff gave 103 distinct target locations for X and 184 for F. Other candidates had 2–6. Relative to X the fitted angle was 271.4°, nearest to 270°. Projecting each ink body's outer limits onto the horizontal plate axis gave fractions .2195, .2210, .2212, .2212 and .2231 at gray thresholds 100, 120, 140, 160 and 180. Minor implementation differences can change the feature counts.

## Reproduction and controls

[NOTICE](../NOTICE) and [plates.json](plates.json) identify each PDF and page, grayscale raster dimensions, crop rectangle (left, top, right, bottom), clockwise turn and SHA-256 hashes. Render each page at the embedded image width in PyMuPDF grayscale, crop, encode with Pillow JPEG quality 95, decode, apply the quarter turn and save as PNG. All nine independently recovered grayscale arrays agree pixel for pixel with the task files.

[trials.json](trials.json) separates the original three attempts from a later control. The control gave measured aspect and diagonal span ratios from the reconstruction, a corner constraint, segmentation settings and a numerical search rule. All three control attempts passed. That additional information is absent from this submission. No older answers were discarded or pooled. The digest for each run is the historical task digest before NOTICE and authoring updates.
