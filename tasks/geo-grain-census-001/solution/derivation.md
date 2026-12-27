# Reference reconstruction

Start on B at each supplied centroid. Compare the example pair to see how to follow external boundaries around internal changes in intensity. Look for local valleys splitting adjacent grains. Use a closed contour and fill the interior. Visit the same neighborhood on A and C, allowing the profile to change size and move. Compare candidate outlines to B using both relative overlap and coverage. Check for a competing local continuation before committing to a triple.

The selection on the original labels gives each B grain a unique strongest neighbor on each side. Each selected overlap is at least 0.46 and all runner-up overlaps are at most 0.13. This is an audit of the reference tracks. Solvers get the target locations and do not need to reproduce the selection algorithm. Each triple has to match on every plane. Simultaneously displacing every reference profile by one pixel horizontally, vertically or diagonally still passes the 11/20 overlap test on every plane. This models sampling uncertainty. It does not establish agreement between human tracers.

The oracle emits the native pixel outlines from the reproducible label pipeline described in authoring/README.md. Only the verifier sees the target outlines during grading.
