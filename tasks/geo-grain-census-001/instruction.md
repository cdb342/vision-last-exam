Trace 44 individual sediment grains through three equally spaced, aligned 224 by 224 X-ray sections A.png, B.png and C.png. The list in seeds.json gives one [x,y] location per target in B, in arbitrary order. Each location is the centroid of the filled B region rounded to the nearest pixel index, with halves rounded up. Only these grains are requested. X.png and outlines.png show a different field with example boundaries.

Follow each B grain into A and C using continuity of shape, texture and position. Trace its full external profile on each section, filling internal texture and small holes. Keep touching grains separate. The neighboring profiles may shift or change size. A seed identifies the target in B and is not separately graded.

Write /workspace/answer.json as an unordered array of exactly 44 triples. Each triple is [polygon_A,polygon_B,polygon_C] for one grain. Each polygon is a list of 3 to 300 [x,y] pairs in boundary order. Coordinates are integer pixel indices from 0 to 223 inclusive. The top left pixel is (0,0), x increases rightward and y downward. Pillow ImageDraw.polygon closes and fills the boundary including its edges. Within each section all 44 filled regions must be distinct.

All 44 triples must match the reference triples one-to-one for reward 1. Otherwise the reward is 0. For a match, the pixel intersection area divided by the union area must be at least 0.55 in each of A, B and C for the same reference grain. There is no averaging across sections or allowance for omitted grains.

Submit a single UTF-8 JSON file of at most 1 MiB. Use finite numbers and integer coordinates. Booleans and floating-point coordinates are invalid.
