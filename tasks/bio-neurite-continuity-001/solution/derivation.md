# Continuity audit

The reference uses hand-labelled three-dimensional IDs. Starting from the source ID at each seed, recover the full mask on each plane and list its eight-connected components individually. The following audit includes every plane. The final column counts overlap in pixels with the same ID in the adjacent section one step closer to the starting plane. Every listed component outside the starting plane shares at least 200 pixels with a predecessor. By induction, every requested component can be followed within the supplied slab. The input has no marked outlines.

| Target | ID | Section | Profiles | Areas | Overlaps toward seed |
|---|---|---|---|---|---|
| A | 82 | 01 | 1 | 17094 | seed |
| A | 82 | 02 | 1 | 12033 | 11633 |
| A | 82 | 03 | 3 | 563, 641, 2177 | 500, 400, 2118 |
| A | 82 | 04 | 2 | 420, 712 | 209, 228 |
| A | 82 | 05 | 2 | 352, 759 | 305, 631 |
| A | 82 | 06 | 2 | 375, 929 | 280, 578 |
| A | 82 | 07 | 2 | 329, 1699 | 232, 534 |
| A | 82 | 08 | 2 | 433, 3031 | 270, 1575 |
| A | 82 | 09 | 2 | 467, 3412 | 296, 2565 |
| A | 82 | 10 | 3 | 430, 985, 2140 | 305, 712, 1936 |
| B | 232 | 01 | 2 | 858, 1697 | 697, 1167 |
| B | 232 | 02 | 2 | 3012, 2632 | 2531, 2218 |
| B | 232 | 03 | 2 | 4965, 7231 | 4517, 6146 |
| B | 232 | 04 | 2 | 6829, 9593 | 6368, 8178 |
| B | 232 | 05 | 1 | 17938 | seed |
| B | 232 | 06 | 1 | 16841 | 15015 |
| B | 232 | 07 | 1 | 14629 | 12345 |
| B | 232 | 08 | 3 | 6882, 2458, 869 | 5117, 2292, 869 |
| B | 232 | 09 | 2 | 6590, 1060 | 5624, 766 |
| B | 232 | 10 | 2 | 6470, 557 | 5840, 541 |
| C | 71 | 01 | 1 | 1374 | seed |
| C | 71 | 02 | 1 | 1086 | 916 |
| C | 71 | 03 | 1 | 932 | 593 |
| C | 71 | 04 | 1 | 1061 | 813 |
| C | 71 | 05 | 1 | 2048 | 728 |
| C | 71 | 06 | 1 | 2431 | 1746 |
| C | 71 | 07 | 2 | 2179, 598 | 1444, 231 |
| C | 71 | 08 | 2 | 1690, 510 | 1604, 363 |
| C | 71 | 09 | 2 | 1354, 593 | 1165, 478 |
| C | 71 | 10 | 2 | 1153, 662 | 1024, 500 |

To reconstruct the profiles visually, follow A's broad diagonal section toward its two narrowing ends. Its middle briefly gives a third island. Trace B backwards from 05 to recover both arms in 03, then forward to see the long connecting region break up again. Follow C's hook as the narrow neck gives way to a second section. Compare the membrane on both sides of each apparent connection. At close contacts, check preceding and following slices to distinguish attachment from adjacency.

All 24 polygon fills reproduce their original connected components exactly. Every profile is required.
