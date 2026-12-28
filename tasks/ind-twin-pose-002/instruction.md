Recover the full rigid pose of both copies of the supplied industrial part in a cluttered scene. Use the complete sensor frame. Return the pose of the entire part including its occluded geometry. Use only the supplied observations and geometry. You may use code.

Files under /workspace
- rgb.png and depth.png are registered 720 by 540 images. Raw depth times 0.1 gives camera Z in millimetres. Zero means missing.
- part.ply is the CAD mesh in mm (ASCII). surface.ply is the evaluation mesh in the same coordinates (binary little-endian, float32 XYZ vertices).
- Camera axes point right, down, forward. Integer pixel indices start at the upper left. Project with u=1075.65091572 X/Z + 363.06888344 and v=1073.90347929 Y/Z + 311.72159802.

Write /workspace/answer.txt as a UTF-8 JSON array of exactly 2 pose record(s), in any order, up to 65536 bytes. Each record has exactly two distinct keys "R" (flat array of nine numbers, row-major) and "t" (three numbers, mm). Transform a model column vector p by p_camera = R p + t. Use finite numbers, translations within ±1000000 mm per axis, and proper rotations with both |det(R)-1| and the Frobenius norm of R^T R - I at most 0.0001.

A pass requires a one-to-one matching of all returned poses to the recorded instances. For each match the largest Euclidean displacement over corresponding vertices of surface.ply must be strictly less than 10% of the model diameter (92.2527 mm). Only identity symmetry is registered. No partial credit.
