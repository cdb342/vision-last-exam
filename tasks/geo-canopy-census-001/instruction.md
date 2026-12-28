Recover the crown extents for two aerial forest inventories. A.png and B.png are 400 by 400 RGB orthophotos. A resolution screen selected a subset of the published inventory. Only seeded trees are targets. Unseeded neighbors remain visible. The inventory retained 82 centers for A and 89 for B in seeds.json, grouped by plot. Each [x,y] is the midpoint of a recorded crown rectangle rounded to the nearest integer, with halves rounded up. These are geometric centers, which can fall in a gap in the foliage. The seeds identify which individuals to measure. Do not add trees or merge adjacent crowns.

Fit a tight axis-aligned rectangle to the visible foliage and branch spread of each crown. Look for radial branch texture, changes in color and intervening gaps. Exclude cast shadows and rocks. Boxes may overlap. Clip partially visible trees to the image before measuring.

Write /workspace/answer.json as one JSON object with exactly the keys "A" and "B". Return exactly 82 distinct rectangles for A and 89 for B, in any order within each plot. A rectangle is [left,top,right,bottom] in integer pixel-edge coordinates with the upper left corner at (0,0), x increasing rightward and y downward. Require 0 <= left < right <= 400 and 0 <= top < bottom <= 400. Area is width times height.

Each plot needs a complete one-to-one matching to its recorded rectangles. A pair qualifies when its intersection area divided by its union area is at least 0.40. The centers are location aids only and are not separately graded. All 171 crowns must match for reward 1. Otherwise the reward is 0.

Submit a single UTF-8 JSON file of at most 1 MiB. Use unique object keys and finite numbers. Coordinates must be JSON integers, not booleans or floating-point numbers.
