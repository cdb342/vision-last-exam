# How far must the three centers move?

Minimize the largest Euclidean displacement of P, Q and R, allowing all three to move. Each replacement center must have full radius-5 support. Q must project strictly inside PR and be within 2.5 px of its line. All 44 xhigh submissions meet the line constraints before repair. Of 14 failures, 11 have a valid repair moving every center by at most 4 px.

| Order | Submitted Q | Nearest individually valid Q, distance | Joint minimum | Example repair P / Q / R |
|---|---|---:|---:|---|
| [7EFI](7EFI.svg) | (321,226) | √82 | 70 | (437,225) / (391,226) / (214,242) |
| [7AFI](7AFI.svg) | (321,226) | √82 | 70 | (502,223) / (391,226) / (159,240) |
| [11DHI](11DHI.svg) | (470,233) | 5 | √26 | (327,192) / (475,234) / (523,251) |

![View 7, E to F to I](7EFI.svg)

Gray and green mark legal endpoint and middle centers. Red is the submitted trace and blue is a minimum repair. The circles indicate the five-pixel sampling radius. Open [views.html](views.html) in the checkout for all three overlays on the photographs.

**A direct lower bound for both view-7 orders.** All 1,505 legal F centers less than 70 px from (321,226) have y ≤ 217. Every legal E, A and I center has y ≥ 223, 220 and 230 respectively. A perpendicular foot inside either segment therefore has y ≥ 220. The vertical difference alone is at least 3 px, exceeding 2.5. The two repairs above attain 70. This remains true even if endpoint movement is unrestricted. The same submitted F point explains both failures.

For 11DHI, the nearest supported point is 5 px away. Enumerating candidates within 5 px of all three centers leaves no valid ordered line. Increasing the squared limit to 26 admits the witness above. This is a much smaller boundary correction.

From here run `python3 -B trace_audit.py ../..` with Python 3.11 and NumPy. Compare with [results.json](results.json). It uses the published integer support runs and the archived trials. Development answer hashes are checked against the submitted manifest. The search increases a squared displacement bound, then bisects to the first feasible integer. It prunes impossible vertical positions and directions, widening angular windows for numerical roundoff. The final projection and distance checks use integer arithmetic. Every example was separately checked with the task evaluator. These are diagnostic repairs with access to the reference masks, never solver outputs.

High 1c repeats the view-7 problem. High 1d passes those two rows. These are prior development runs, with different aggregate grading. The evidence isolates one shared geometric error. It also shows how much the all-orders scoring rule matters. No trained-human timing experiment was performed.
