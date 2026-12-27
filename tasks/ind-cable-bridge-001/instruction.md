An optical inspection station must follow five loose cables across each of nine separate trays A.jpg to I.jpg. For each cable, identify its opposite terminal, list every place the cable passes UNDER another cable, and place a pair of optical probes straddling each such interruption. The probes inspect the visible surface on either side of the hidden portion. This is an image-plane planning exercise.

Each JPEG is 1280 by 960. Pixel centers are integer [x,y] with (0,0) at upper left, x increasing rightward and y downward. Below are two independent lists of interior reference pixels near cable ends for each tray. Identify cables by the order of the LEFT list (1 to 5). The RIGHT list independently numbers the exit terminals (1 to 5). Each physical cable links one left point to one right point. The lists are in arbitrary order, and IDs do not persist across trays.

A LEFT [[278, 719], [305, 209], [224, 409], [225, 379], [238, 688]] RIGHT [[1113, 713], [1099, 432], [1100, 762], [817, 747], [1079, 175]]
B LEFT [[296, 257], [226, 361], [204, 625], [219, 489], [490, 247]] RIGHT [[1047, 309], [1036, 745], [997, 206], [1058, 576], [1097, 613]]
C LEFT [[224, 691], [261, 580], [270, 335], [349, 215], [314, 546]] RIGHT [[937, 281], [1050, 782], [974, 257], [1124, 662], [1028, 407]]
D LEFT [[202, 516], [380, 379], [269, 557], [230, 653], [274, 529]] RIGHT [[1028, 582], [1115, 484], [1068, 521], [1096, 769], [998, 287]]
E LEFT [[255, 678], [429, 304], [346, 708], [206, 582], [216, 481]] RIGHT [[1078, 231], [978, 254], [1058, 726], [1030, 745], [1025, 235]]
F LEFT [[310, 211], [447, 213], [205, 370], [274, 575], [311, 665]] RIGHT [[1093, 320], [1084, 182], [812, 755], [990, 749], [1112, 662]]
G LEFT [[373, 498], [207, 410], [265, 571], [269, 550], [306, 791]] RIGHT [[1076, 449], [999, 483], [1101, 440], [917, 200], [1070, 775]]
H LEFT [[273, 575], [272, 674], [212, 462], [308, 207], [388, 244]] RIGHT [[1056, 290], [1077, 182], [1077, 714], [812, 756], [1083, 615]]
I LEFT [[230, 411], [113, 741], [259, 244], [194, 368], [151, 198]] RIGHT [[1081, 259], [1075, 647], [1070, 422], [1078, 810], [1056, 658]]

Follow each cable from its left reference to its right reference. A continuous stretch of exposed cable between interruptions is a run. Passing over another cable does not interrupt a run. A cable above the target creates a gap in its visible surface. List every such gap along the target in traversal order, including repeated passes beneath the same cable. In these trays each gap has a single blocker. Shadows, printed stripes, changes in insulation color and terminal fittings do not constitute gaps.

For each gap return [blocker,x,y,u,v]. The blocker is the LEFT ID of the cable passing over the target. The first probe at (x,y) must be on the run immediately before the gap, the second at (u,v) on the run immediately after it. Their Euclidean separation must be at most 100 pixels. Each entire closed disk of radius 4 pixels must fit on the respective visible run, including all integer offsets (i,j) with i²+j² <= 16. Avoid edges. The official visible-run polygons are filled including their boundaries using Pillow ImageDraw.polygon at integer vertices. Any qualifying placements are valid. The same run may be used for more than one gap.

Return one JSON object with exactly the keys A through I. For each key supply five rows in LEFT order. Each row is [exit,gaps] with an integer RIGHT ID and an array of gap records. Each RIGHT ID must occur once per tray. Use an empty gap list if the cable is never underneath another. Use integers for all fields, IDs from 1 to 5, x and u from 0 to 1279 and y and v from 0 to 959. All exits, gap counts, blocker identities, orders and probe pairs must pass.

Save only the requested JSON in /workspace/answer.json (UTF-8, at most 65536 bytes). Use exactly the specified fields and lengths, distinct object keys and finite numbers. Where integers are required use JSON integer literals. Booleans are never numbers. Object key order and whitespace do not matter. All requirements must pass together. Reward is 1 for a complete valid result and 0 otherwise.
