TheRobotStudio SO-ARM100 Apache 2.0 https://github.com/TheRobotStudio/SO-ARM100/blob/141aea7bcac2744d92998e30268c413202a56f96/STEP/SO100/Follower_Specific/SO_5DOF_ARM100_Assembly.step . Modified via tessellation, synthetic rendering and inspection design. Solids 10 2 13 4 14 9 1 12 correspond to A-H. Not manufacturer process instructions. Virtual external fixture. Positions are checked from tessellated front and rear surface IDs. Paired masks eroded by radius 4. Independent span error consumes 2 of 8 available overlap units. search.json gives maximum achievable baseline at each stop in ascending order, measured between convex hull vertices. Reference uses radius 7 and one extra unit of rear margin.

## Local audit

Run `python3 authoring/verify.py` from the task directory using Python 3.11 with NumPy and OpenCV. This optional reviewer check uses the hidden author annotations. The agent has access only to the instruction and the files under environment/assets. The reference in solution/solve.sh is a known feasible answer. Grading is offline.

Source mesh rendered from SO100. Related experiments use the same robot. The task measures the stated simulated acceptance conditions only. No physical motion, load rating or manufacturer approval is asserted.
