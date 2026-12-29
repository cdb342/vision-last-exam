# Which material is under both sleeves?

For [4DA](4DA.svg), the two calibrated readings at front (414,214) and rear (225,214) are 380 and 552. The resulting gap is exactly 292, so both sleeves have full 20-unit engagement at shift zero. But **none of the 49 pixels** of the disk have D visible from the front and A visible from behind on the same ray. The issue cannot be fixed by adjusting axial shift. There are 409 rays with the exact same gap in setup 4. Just 106 of them are valid centers for 4DA. For instance (421,246) is valid at that gap.

![4DA support](4DA.svg)

Gray is the intersection of the two required visible components in the front grid. Green is the set of legal centers at zero shift. Red shows the xhigh pair, blue a nearest zero-shift repair. Circles show the specified radius. Open [views.html](views.html) locally in a checkout to compare the front and mirrored rear RGB crops at the same coordinates.

A zero-shift repair is (414,243) and (312,263). Gaps 297 and 298 give rear engagement 15 and 14. Squared separation 10,804 exceeds 91². Starting with 3,354 rays through both requested parts, radius-4 erosion leaves 2,055 centers. The engagement condition leaves 1,831 with a freely chosen shift or 1,160 at zero. The latter give 90,051 distinct unordered pairs. Thus the gap alone is insufficient, though there is ample freedom once the support is identified.

| Order | Pixels on both required parts at the failed xhigh site | Legal centers, free / zero | Pairs at zero | Minimum maximum move in px, free shift, High a / High b / xhigh | xhigh at zero |
|---|---:|---:|---:|---:|---:|
| [4DA](4DA.svg) | 0/49 | 1831 / 1160 | 90051 | √1685 / √1282 / √833 | 29 |
| [9BG](9BG.svg) | 5/49 | 1621 / 1176 | 36720 | √164 / √305 / √50 | √52 |
| [11CE](11CE.svg) | 47/49 | 2588 / 1391 | 183050 | 2 / √5 / 1 | 1 |
| [12GB](12GB.svg) | 0/49 | 475 / 292 | 1774 | √2197 / √1384 / √1073 | √1402 |

For 12GB only 475 of 10,016 rays meeting the scalar gap limits also meet disk support. The xhigh repair requires at least 32.76 px, even with free shifts. In contrast 11CE can be fixed by a single pixel. The two High answers are development records, with a different row allowance. We compare individual rows using the released constraints and do not count those runs as new trials.

## Reproduction

From here run `python3 -B paired.py ../..` with Python 3.11, NumPy and OpenCV. Compare stdout with [results.json](results.json). [face-pairs.json](face-pairs.json) is the intermediate camera and visible identity record with the hash in [the regeneration manifest](../regen/expected.json). It is withheld from solvers. [Regenerate it from the meshes](../regen/README.md) to check that intermediate independently. The two High answer digests are checked against [development.json](../astra-xhigh/development.json).

For an axis, the conditions are |t| ≤ 6 and |g − L − t| ≤ 6. Hence |g − L| ≤ 12 for some integer shift, or ≤ 6 at zero. Require g ≥ 20 and the whole disk in the intersection. The script rereads both depth planes, compares every resulting signed offset to the published table and supplies zero-shift witnesses for all 59 rows. It minimizes the larger squared Euclidean center displacement over both axis assignments, testing the exact separation constraint. Shifts may be reselected without a movement penalty. All example repairs were also replayed through the submitted evaluator.

The coupled identity map must be inferred from appearance. The registration, depth and calibration are supplied. This isolates a repeatable single-order failure and does not measure trained observers, prove that human inspection fails, or establish that general hidden-state inversion is necessary. Exact completion amplifies failures across orders.
