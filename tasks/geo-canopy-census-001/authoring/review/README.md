# Boundary recovery from seeded RGB

**Version 0.4.0.** Both photographs, all 171 expert boxes and every seed match v0.3.0 byte for byte. The original 189 source records remain available. The margin revision removed no trees. The revised instruction and judge allow for a two-pixel uncertainty in where a reader places the foliage fringe. The current and earlier trial records are kept separate.

## What the images support

Two deterministic tracers use the RGB and supplied seeds only. At 64 directions from each point they look for either color change across the ray or a local brightness trough, pooling radial estimates separately near each axis. Both share a scale prior derived from the two nearest seeds. A spacing-only control omits the image. The outputs were fixed before comparison to the annotations. These are related automated checks designed after review of v0.3.0, with no independent human participants. The previous xhigh run is an additional held-out-from-GT reading on the old prompt.

| Estimate | Original / revised hits | Small (35) | Overlapping (98) | Both (11) | Median / 90th percentile largest edge error on small crowns |
|---|---:|---:|---:|---:|---:|
| RGB color change | 141 / 155 | 19 / 25 | 92 / 96 | 8 / 10 | 5 / 14.6 px |
| RGB brightness trough | 143 / 157 | 20 / 26 | 95 / 97 | 9 / 11 | 5 / 14 px |
| Spacing only | 141 / 153 | 19 / 25 | 94 / 96 | 8 / 10 | 5 / 15.2 px |
| Previous xhigh, same answer replayed | 160 / 170 | 25 / 34 | 95 / 98 | 8 / 11 | 4 / 7 px |

The group columns count the box assigned to the same seed. The totals also agree with maximum one-to-one matching. Small means a shorter side of at most 15 px. Overlap means positive area with another of the 189 original rectangles. These groups intersect. The two RGB methods both have a 4 px median largest edge error overall. They have little advantage over spacing alone, so the counts cannot establish precise manual recoverability. [Inspect all seeds and boxes](inspect.html) in a local checkout.

## Margin and limits

One pixel represents 0.10 m. The design allowance is one pixel for locating a sampled edge and one adjacent fringe pixel, yielding 0.20 m per reference edge. This is a resolution-based allowance, not a confidence interval. The [dataset paper, Fig. 7](https://doi.org/10.1371/journal.pcbi.1009180.g007) documents human disagreement in crown extent. Its 0.40 overlap convention applies to detection and cannot justify requiring every item on its own.

For each reference, generate the valid integer boxes inside that allowance that keep its rounded midpoint. Match a prediction to this single tree if any one such box has IoU ≥ 2/5. The unchanged reference is always eligible. Every edge of a submitted box can vary by at least three pixels from the recorded one, in either direction, even without preserving its midpoint. All 389,060 valid single-box perturbations within that radius pass, including 79,919 on small crowns and 223,783 on overlapping crowns. Distinct valid outputs retain the original one-to-one assignment in this range. At four pixels, 188 of 46,656 midpoint-preserving cases fail, all on small crowns. Greater errors may still pass depending on shape and direction.

For B (99,82), the published rectangle is [91,76,106,87]. The historical prediction [87,73,111,91] gives 55/144 with that rectangle and 5/12 if the bottom is moved to 88. Both reference interpretations now accept the prediction. Best IoU over the published box's allowed family is 95/144. At B (181,98), the historical 31 × 28 estimate for a 10 × 13 reference still fails. This is a different scale of error.

## Controls and reproduction

The most favorable uniform centered square per plot reaches 80/82 and 87/89. Varying width and height independently from 2 to 100 px tests 9,801 templates per plot. None attains full matching, even permitting reassignment after clipping. Best same-seed counts are 81/82 and 87/89. These strong priors limit what a high match count implies. This check does not rule out adaptive shortcuts.

Run from the task root under Python 3.11, NumPy 2.4.3 and OpenCV 4.13.0. The first step reads only the two PNGs and the seed list. Later steps use the withheld boxes to measure performance.

```sh
python3 -B authoring/review/trace.py environment/assets | cmp - authoring/review/traces.json
python3 -B authoring/review/check.py .
python3 -B authoring/review/verify.py .
python3 -B authoring/review/envelope.py .
python3 -B authoring/review/constant.py .
python3 -B tests/evaluate.py authoring/astra-xhigh/answer.json /tmp/crown-check
```

[Traces](traces.json) · [raw errors](results.txt) · [verification](verification.txt) · [three-pixel enumeration](envelope.txt) · [constant controls](constant.txt) · [fresh answer and scores](../astra-xhigh/). In results.txt, the two group flags mean small and overlapping. None includes both values. The three matching columns denote 0, 1 and 2 pixels of reference allowance. The independent check enumerates all four reference edge changes and uses breadth-first augmenting paths. The submitted judge uses factored axis ranges and depth-first search.

## One remaining miss and a retrospective correction

The fresh answer also misses only B (181,98) under v0.4.0. The model placed a 31 × 29 box around a 10 × 13 record. The best permitted overlap is 238/899 ≈ 0.265. The neighboring seed (163,106) is √388 ≈ 19.70 pixels away. A 20 × 20 estimate at the target seed is accepted even though it has substantially more area than the record.

After seeing the miss, I tested one global rule on each answer. Keep the rounded center and cap both side lengths at the nearest other seed distance, rounded to an integer. This heuristic approximates neighboring crowns of similar diameter. It can underestimate large or overlapping trees. The same rule at every seed changes 110 predictions on the fresh answer and 122 on the archived one. Both adjusted sets pass 171/171. Multipliers 0.9, 1.0, 1.1 and 1.2 all pass on both answers. This uses existing RGB-informed estimates and spacing. It is retrospective, selected after inspection and excluded from the trial counts. It provides a reproducible accepted reconstruction while making the difficulty claim weaker.

For controls, predicting only clipped squares sized by nearest-seed distance at 0.50–1.50 times spacing (step 0.01, per-plot best) scores 82/82 and 85/89. With a separate cap of 2–100 pixels, same-seed hits peak at 82 and 88. The latter is a same-seed diagnostic only. Many of these choices solve plot A without using RGB. The results do not establish that every crown needs visual inference. See [spacing checks](spacing.txt) and [seed-only cap sweep](prior.txt). Run `python3 -B authoring/review/spacing.py .` and `python3 -B authoring/review/prior.py .` from the task root.
