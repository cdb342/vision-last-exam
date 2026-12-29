# Reference reconstruction

For each plot, start with one rectangle per seed. Interpret the seed as a box midpoint, including for clipped trees. Compare the green radial textures and the dark gaps between them on the enlarged original. On the closed canopy in A, trace the spread toward neighboring centers without treating their perpendicular bisectors as hard borders. In B, use the difference between the branch texture and the offset cast shadow. Reject the shadow when estimating width. Keep a common center while varying width and height separately and use the integer pixel edges of the resulting support.

The target is agreement with a published photo interpretation. Crown edges can be uncertain. The overlap criterion allows extent error on every tree, while a missing individual fails the inventory. The original study tested overlap thresholds from 0.3 to 0.6 and selected 0.4 for crown detection. On these two plots, independently moving each edge by up to two pixels preserves the match for each of the 171 selected boxes. This check models pixel quantization, not inter-observer agreement.

For reproducible grading, the oracle emits the selected inventory in native XML coordinates. It is a reference export, not a claim of automatic recovery from RGB. See authoring/README.md for data and checks.

For v0.4.0, compare each estimate to the permitted fringe of its reference. Enumerate the edge positions within two pixels that preserve the seed and image bounds, including the original. Build one bipartite graph for each plot with one node per recorded tree. An edge exists if any permitted box achieves IoU of at least 0.40. Find a maximum matching. The answer must cover every node. The reference output uses the unmodified expert rectangles throughout.
