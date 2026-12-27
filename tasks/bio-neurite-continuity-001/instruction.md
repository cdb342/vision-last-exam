Trace three continuous nerve processes through a slab of tissue. The ten electron micrographs section_01.jpg through section_10.jpg are consecutive physical sections in depth order, with a common 752 by 264 field. Each starting point below identifies one process in a section where it has a single profile.

* A starts at (226,93) in section 01.
* B starts at (575,166) in section 05.
* C starts at (341,212) in section 01.

For each process, find every separate profile belonging to it in sections 03, 06, 08 and 10. The intersection of a single three-dimensional process with one plane can be several disconnected islands. Adjacent sections may show them joining, splitting or disappearing. A profile is a connected cross section enclosed by the outer membrane. Include structures inside it, without cutting holes. Never bridge two islands just because they belong to the same process. All target profiles remain inside this field. Each can be followed to the starting profile within the supplied ten sections.

Write /workspace/answer.json as an object with the three keys "A", "B" and "C". Each value is an array of four entries ordered by section [03,06,08,10]. Each entry is a list of one to six polygons, one per separate profile, in any order. Even a single polygon must be wrapped in a list. A polygon is a list of 3 to 1200 vertices [x,y] in boundary order, with implicit closure. Use integer pixel indices with 0 <= x < 752 and 0 <= y < 264, origin at the top left, x increasing rightward and y downward.

Polygons are filled including their boundary with Pillow ImageDraw.polygon. Match predictions to expert profiles by maximum one-to-one matching separately in each process and section. Each predicted polygon must match one reference profile, and every reference profile must be matched. A match requires intersection area divided by union area of at least 0.50. Missing or extra profiles fail the task. No partial credit.

Submit a single UTF-8 JSON file (at most 1 MiB) with unique object keys and finite numbers. Use exactly the stated schema. Object key order and whitespace do not matter.
