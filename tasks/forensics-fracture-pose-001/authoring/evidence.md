# Panel A • Independent evidence for forensics-fracture-pose-001

## Solvability evidence

The known contact graph and paired, common-scale photographs expose complementary fracture arcs, surface markings and neighboring-piece constraints. Match reversed arcs by rigid motions, reject substantial collisions between non-neighbors and compare both faces and the weakest seam in each connected group. For E06 → E07 the best local silhouette match buries E02 under E05, while the next match at 146.67° and 68.84° avoids these collisions and agrees with the source within 1° on both angles. Short-loop consistency, local refitting and integer resolution support the preset 15° and 20° margins for direct joins, although local shape alone does not prove a unique global solution.

## Ground truth

The [gold release](https://zenodo.org/records/21553799) supplies physical joins and recorded planar poses. See [NOTICE](../NOTICE). Archive MD5 104561fe294ec7e2a6c8d77eb58d317f and ZIP CRC passed. Reconstruction from all 111 records reproduced the stratification, display mapping and all 34 RGBA rasters in panel A. All 14 positive edges and all 28 values agree to five decimals. The historical grouping protocol describes the parent task. The frozen pose protocol and instruction govern this task. No model responses determined labels, edge selection or margins.

For each side convert recorded action (x,y,c,s) to complex position p = x + iy and orientation u = (c − is) i^q, where q counts counterclockwise display quarter-turns. In the y-down display, take the arguments of u_b/u_a and (p_b − p_a)/u_a modulo 360°. Use alpha-weighted centers. An answer contains 14 ordered pairs of integer degrees. Take shortest circular differences against the unrounded-to-integer references. Every rotation must be within 15° and every bearing within 20°, inclusive.

## Tolerance audit

Drop each direct edge in turn and compose a shortest remaining route. In A, 6 edges in two triangles can be cross-checked, with maxima of 4.584° rotation, 3.339° bearing and 24.017 pixels of displacement. The shortest center separation of 109.93 pixels gives a conservative angular scale of arcsin(24.02/109.93) ≈ 12.62°, before at most 0.5° integer rounding. All 35 two-hop checks in the archive (including those six) fall within both margins, at most 11.46° and 10.88°. They share edges. Only 11/25 longer detours pass. Eight edges in A, including E06 → E07, have no detour. Four local refinements per join initialized at the source pose (two faces at 2 or 6 pixels, each face alone at 4 pixels) shifted angles by at most 6.30° and 7.24°. This tests local stability. It cannot establish independent observer error or global uniqueness. [SherdFusion](https://github.com/qingfeng-hash/SherdFusion/blob/1d168bd47af5bac7ed314777b3c6590bd48e4805/gold_standard_end_to_end/search_diffusion.py#L20-L22) evaluates rotation, translation and IoU under a different protocol. Neither of the angular margins is presented as its published standard.

## Frozen offline baseline

GPT-6.3 Astra xhigh completed one independent run with web search off, no attached Docker networks and a valid answer. It scored 0 with 13/14 pairs correct. On pair 4 (source record 40) it gave [184,51] against [147.38703,68.97045]. Only the 36.61297° rotation error exceeds tolerance. The bearing error is 17.97045°. The geometry is consistent with selecting a shorter alternative contact. There was no timeout or schema error. The three High submissions scored 0 with 6, 9 and 7 correct pairs, missing respectively {2,3,4,6,7,8,10,11}, {4,6,7,8,11} and {2,3,6,7,8,10,11}. The same items fail at 10°/10° and 30°/30°. These are replays of four existing answers. No new model calls were made.

## Alternatives and limitations

A search using only input contours proposed a passing pose first on 7/14 edges and within ten poses on 11/14. For each submitted or reference pose keep the two angles fixed and optimize the unscored separation along the bearing ray. Average bidirectional boundary support on both faces, weighting each sample by exp(−d²/(2σ²)) minus a linear penalty for penetration from σ to 2σ, capped at 1. Distances are native pixels. For pair 4 at σ = 4 the best separations are 168.5 and 214 pixels respectively. The approximate exterior lengths within six pixels are 249.5 vs 152.5 and interior lengths 245.5 vs 149.5. The alternative has less exterior overlap, and σ = 2 favors it. Interior registration has up to 11.16 pixels of per-piece 95th percentile contour discrepancy.

All High runs found another layout for E01, E09, E10 and E14. Their triangular rotation residuals are 0°, 5° and 1°. At σ = 4 their summed boundary scores exceed the expert layout's. For each edge sample 10, 20 and 35 pixels inside each piece along the boundary normal at contacts within ten pixels. Average the per-edge median absolute RGB differences. On the interior faces, reference discrepancies of 26.21, 16.88 and 16.12 are below all three alternatives. Individual edges and exterior comparisons can reverse this. The alternative E03, E04, E12 layout in High 1 and 3 has weaker two-face support and larger interior differences.

Post hoc only, taking each complete group from the submission with the strongest weakest seam among the four existing responses yielded 14/14 at σ = 4 and 8, and 9/14 at σ = 2. Mean and median across the three group scores also gave 14/14. The earlier exterior-only method gave 11/14. This analysis uses a finite pool selected after seeing results. It is neither an additional blind trial nor an exhaustive proof. Only High 3 supplied a passing fourth pair and only xhigh supplied the passing four-fragment alternative for E01/E09/E10/E14.

## Controls

Harbor 0.31.0 returned oracle 1 and nop 0. The single-task, simulated PR and full-corpus checks against VLE 81a66303fcff3117163111497158fa69c49dcbb6 passed without warnings. All 141 file-level probes and 10,080 one-field integer substitutions passed. Uniform independent guesses have success probability (30 × 40 / 360²)^14. A repeated prompt example and a constant answer both fail. These are deterministic controls, not an additional prompt-only model run. The PR reports the scope of human involvement. No timed human solve is claimed.

## Per-pair comparisons

Entries are clockwise rotation / bearing, in degrees. Photo IDs refer to the displayed exterior. The answer file hashes, original outputs, circular errors and settings are in [trials.json](trials.json).

| Pair | Exterior | Source ID | Reference | High 1 | High 2 | High 3 | xhigh |
|---:|---|---:|---|---|---|---|---|
| 1 | E02 → E06 | 39 | 90.09125 / 205.95452 | 88 / 215 | 87 / 209 | 86 / 204 | 87 / 207 |
| 2 | E04 → E03 | 44 | 273.43775 / 162.6949 | 236 / 294 | 272 / 163 | 235 / 296 | 273 / 164 |
| 3 | E04 → E12 | 43 | 263.12451 / 221.7397 | 178 / 351 | 263 / 221 | 180 / 352 | 262 / 221 |
| 4 | E06 → E07 | 40 | 147.38703 / 68.97045 | 179 / 43 | 183 / 47 | 147 / 71 | 184 / 51 |
| 5 | E07 → E05 | 41 | 277.49408 / 262.90516 | 278 / 264 | 278 / 264 | 278 / 264 | 278 / 264 |
| 6 | E09 → E01 | 37 | 168.54084 / 198.49098 | 309 / 31 | 311 / 33 | 306 / 31 | 169 / 199 |
| 7 | E10 → E01 | 35 | 13.84224 / 129.3567 | 183 / 325 | 180 / 323 | 180 / 324 | 14 / 129 |
| 8 | E10 → E09 | 36 | 209.88506 / 178.64595 | 234 / 42 | 234 / 41 | 235 / 42 | 211 / 179 |
| 9 | E11 → E08 | 27 | 243.02536 / 73.15684 | 244 / 74 | 244 / 72 | 245 / 73 | 243 / 73 |
| 10 | E12 → E03 | 45 | 12.60507 / 186.17343 | 58 / 57 | 13 / 187 | 54 / 54 | 13 / 188 |
| 11 | E14 → E10 | 34 | 43.54479 / 278.50612 | 90 / 86 | 93 / 84 | 92 / 72 | 39 / 275 |
| 12 | E15 → E11 | 26 | 106.04282 / 262.14574 | 110 / 264 | 105 / 263 | 105 / 263 | 105 / 264 |
| 13 | E16 → E13 | 53 | 57.91436 / 212.21362 | 54 / 213 | 57 / 208 | 54 / 214 | 56 / 210 |
| 14 | E17 → E16 | 52 | 176.56225 / 63.79724 | 174 / 64 | 175 / 63 | 174 / 65 | 176 / 62 |

## Sensitivity to the contact scale

| Contact scale | Pair 4 reference | Pair 4 xhigh | Correct pairs after regrouping four old answers |
|---|---:|---:|---:|
| 2 px | 85.01 | 109.17 | 9/14 |
| 4 px | 190.76 | 137.01 | 14/14 |
| 8 px | 250.99 | 160.71 | 14/14 |

These scores measure geometric support only. The original verifier uses angles. The strongest local contour pose rejected by the neighboring sherds is a separate search result, not the xhigh answer. The four-sherd layout below can close a triangle in more than one way. Angular closure alone is inconclusive.

| E01, E09, E10, E14 | Rotation closure error | Total contact score at 4 px | Interior color gap at 10 / 20 / 35 px |
|---|---:|---:|---|
| Reference | 4.58° | 718.53 | 26.21 / 16.88 / 16.12 |
| High 1 | 0.00° | 774.5 | 47.5 / 23.46 / 18.79 |
| High 2 | 5.00° | 808.11 | 43.21 / 22.09 / 19.75 |
| High 3 | 1.00° | 730.46 | 46.17 / 22.46 / 19.41 |
| xhigh | 6.00° | 734.72 | 32.54 / 21.58 / 16.42 |
