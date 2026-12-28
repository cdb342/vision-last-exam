# Crown boundary checks · v0.3.0

The target is the released photographic interpretation. The [study](https://doi.org/10.1371/journal.pcbi.1009180) considered IoU thresholds from 0.3 to 0.6 and used 0.4 for detection. Its Fig. 7 compares two annotators on 71 images and documents variation in crown extent. That study used aggregate metrics. It does not show that 189 of 189 individual boxes can be recovered. LiDAR supports canopy presence and cannot settle individual outlines.

## Resolution screen

Both images have 0.1 m pixels. Use one pixel for an edge location and one more for a neighboring fringe pixel, a two-pixel (0.20 m) stress radius. This is a design margin, not a calibrated confidence interval. The photos, 0.40 threshold, one-to-one matching and every retained coordinate are unchanged. All 171 seeded crowns must match. Unseeded neighbors are still visible.

For a source box of width w and height h, retain it if shrinking by two pixels on all sides leaves at least 40% of its area. Do this before constructing the new seed list. The generating script uses only the published source data. All 82 BONA and 89 of 107 NIWO boxes pass. For example, a 5 × 9 box can shrink to 1 × 5 (IoU 1/9), so the old interpretation of a small displacement could fail the entire submission. The rule excludes that case. Every retained box matches under *every* valid integer combination of edge changes from −2 to +2. This is verified by enumeration using exact fractions and the released verifier, rather than assuming contraction is worst.

| Group | Original | Retained | Valid single-box tests | Lowest IoU |
|---|---:|---:|---:|---:|
| All | 189 | 171 | 102,175 | 0.4000 |
| Shorter side ≤15 px | 53 | 35 | 21,000 | 0.4000 |
| Overlaps another original box | 104 | 98 | 58,625 | 0.4242 |
| Both | 17 | 11 | 6,375 | 0.4242 |

Groups overlap. Size is a reporting stratum only. Invalid out-of-image coordinates are excluded. The verifier also passes all 625 whole-inventory tests applying a shared four-edge displacement and clipping at image boundaries. For independent perturbations the original associations still form a complete matching provided submitted boxes remain valid and distinct. The guarantee ends at the stated radius. At three pixels of inward displacement, 28 retained boxes would fall below 0.40.

## Overlap stress

1. Remove every pixel shared with any other **original** rectangle from each retained rectangle, then rebox the remaining pixels. Minimum IoU is 24/29 (0.828), and the complete inventory still passes.
2. For each retained box and each intersecting original neighbor, move a single edge to cede the entire overlap, choosing the cut that preserves the most area. Across 147 directed pairs the minimum IoU is 0.600. These are separate single-neighbor cuts. Neither test measures a human observer's boundary error.
3. As a shortcut control, centered squares of a common side length (2–100 pixels, clipped at the border) achieve at best 75/82 and 75/89 even choosing a different best length per plot.

## Historical check and reproduction

[Previous task](https://github.com/cdb342/vision-last-exam/tree/bcecb9e440985724260d2ca4d2d458c4b76dd7da/tasks/geo-canopy-census-001) · [previous answer](previous-answer.json). The previous run had 18 unmatched references in NIWO. The 18 excluded by geometry comprise ten prior misses and eight prior matches. Eight prior misses remain. The screen was introduced after review of the earlier version. Its computation uses no predictions. No earlier trial counts as evidence on the new version.

Run from the task root with Python 3.11 using `python3 -B authoring/stress.py` for [all box-level results](stress.json) and `python3 -B authoring/replay.py` for the two trial versions and verifier controls. The original shuffled inventory is [original.json](original.json), byte-identical to the earlier release GT. IDs refer to that original order starting at one. See [source rebuild](README.md) for XML and RGB provenance.
