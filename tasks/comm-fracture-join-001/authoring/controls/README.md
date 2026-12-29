# What depends on the hand-picked glyph?

These are retrospective diagnostics on one known item, after the review of `97ef4817`. Every run keeps the original three-field score. Each fraction counts settings on the same nine images. The five windows overlap and use the same curl on E. They are not five independent examples.

**Main finding.** With that cue, a wide scale search is enough even without the depth band or the X column offset. The apparent counterexample in the earlier [notes](../README.md) was a self-match. What remains open is how easily a solver identifies a useful cue from the full inputs.

## Reproduction

Run from this directory with Python 3.11, NumPy 2.4.3 and OpenCV 4.13.0. These CPU checks read the supplied PNGs and compute the predictions before loading the verifier and reference for scoring. No external plate or model is used. The outcome was known when designing the controls.

```sh
python3 -B controls.py
python3 -B local_exclusion.py
python3 -B range_check.py
python3 -B controls.py --wide
```

Compare stdout with [results.json](results.json), [local.json](local.json), [range.json](range.json) and [wide.json](wide.json) respectively. Floating point scores can differ slightly by build. A key such as F270L means candidate F, 270° clockwise, left third. Scores are similarities or negative errors, never probabilities. Only the top prediction is graded.

## Fixed E crops

The first five top scores under the original settings are 0.5911, 0.6669, 0.6962, 0.5781 and 0.6271. All reproduce the original check. Freeing the search depth without handling self-matches returns E itself in every case. The more informative control keeps all eight candidates, rotates a mask with E and excludes only target rectangles that would overlap the source rectangle. All five still return F270L, with the same scores. This correction preserves E as an eligible answer.

With local self-exclusion, **no depth band and zero horizontal correction**, the effect of scale is as follows.

| Range inclusive | Step | Exact | Winning scales on successes |
|---|---|---|---|
| 0.50–1.50 | 0.05 | 5/5 | 0.65 |
| 0.60–1.40 | 0.05 | 5/5 | 0.65 |
| 0.70–1.30 | 0.05 | 5/5 | 0.70 |
| 0.70–1.30 | 0.10 | 5/5 | 0.70 |
| 0.80–1.30 | 0.10 | 0/5 | — |
| 0.90–1.10 | 0.10 | 0/5 | — |
| 1.00 | single | 0/5 | — |

The narrower grids lose the match. A broad conventional grid recovers it without a finely tuned scale. The scale refers to a motif on another fragment, not rescaling the physical join.

In results.json, manual case fields are [window, min scale in tenths, max scale in tenths, depth, offset, keep E]. The pool either retains E including self-matches or omits E entirely. The more targeted self-exclusion above is a separate follow-up. Depth is unrestricted or 65–155 px from the local top. The anchor offset uses X's original marked column at x=100. Zero uses the peak directly.

## Automatic controls

Automatic case fields are [patch width, depth, source set, reducer]. For each source choose up to three disjoint squares maximizing summed squared high-pass signal with at least 80% interior coverage. X fits only two such squares at 72 px. All crop locations are in results.json. Search all quarter turns, excluding each patch's own image. For each pose and third, pool the individual patches' best normalized correlations by maximum or mean. This tests generic high-contrast selection. It does not identify the historical sign by meaning.

* X uses its own patch centers to estimate the shift to X's center. The pieces have no shared inscription area, which limits direct matching.
* ABCDEFGH uses every candidate as a source, excluding itself as a destination. It uses the peak column directly. Each target has the same number of contributing patches.
* E alone retains the human choice of reference fragment but selects the patches automatically. This partial control is reported separately.

| Source | 0.7–1.3 free | 0.7–1.3 band | 0.5–1.5 free | 0.5–1.5 band |
|---|---|---|---|---|
| X | 0/6 | 0/6 | 0/6 | 0/6 |
| ABCDEFGH | 0/6 | 0/6 | 0/6 | 0/6 |
| E | 0/6 | 0/6 | 0/6 | 0/6 |

Each scale grid uses 0.1 increments. Each cell combines three widths (40, 56, 72 px) and two reducers.

Seam case fields are [threshold, central width fraction, scale, method]. Fit X's lower profile to each candidate's upper profile in all four turns using the largest connected body. Slide the chosen central span fully inside the target width. Minimize RMS vertical residual after translation, optionally removing a linear trend. Raw and detrended settings each score 0/45. Straight but unrelated edges can fit well. This method ignores lettering and does not search arbitrary partial-contact boundaries.

The scale expansion and local exclusion are follow-ups to the first grid. These checks cover specific heuristics. They cannot establish that every generic method fails, that the manual cue is difficult for a trained reader, or that the task meets §2.1. The answer, prompt and original blind trials are unchanged.
