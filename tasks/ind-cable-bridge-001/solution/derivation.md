# Solving the bridge inspection

Start at each left seed. Continue through crossings using local curvature and insulation color. At black-on-black or blue-on-blue crossings, examine the edges of the insulating sleeves. The upper sleeve has uninterrupted edges and highlights. The lower one's edging stops and resumes on the opposite side. The unbroken sleeve can be traced back to its own left seed. Reconcile the exits across all five traces. For each interruption place one probe a short way back from each occlusion edge, on the centerline of the exposed material, and verify the span.

## Source construction

The hand-annotated COCO instance joins both terminals and contains separate segmentation polygons for the exposed runs. Order the runs by increasing left bound and check the right bounds also increase. For each adjacent pair, the midpoint of a shortest gap between their filled boundaries lands on exactly one other instance. That instance is the blocker. The build requires the 7 by 7 neighborhood at that midpoint to be inside the blocker. The class and terminals are thus determined without estimating depth from shading alone.

The simulated head has a probe radius of four pixels and 100 pixels of travel. For a witness, erode both neighboring run masks by the radius-seven disk and choose the closest retained center in each to the midpoint. All witness spans are under 80 pixels. The grader tests set membership rather than distance from these examples.

With the S3 ZIP from the dataset record, run `python3 authoring/loom.py S3.zip OUT` with NumPy 2.3.2, Pillow 11.3.0 and OpenCV 5.0.0. This reconstructs the photographs, anchor list, answer, source index and polygons. The selection takes all five-cable images with six or more gaps that satisfy the stated isolation check, smallest run area at least 1000 pixels, horizontal extent at least 45, inscribed distance at least eight and nearest gap widths at most 30. No trial data are used by the generator.
