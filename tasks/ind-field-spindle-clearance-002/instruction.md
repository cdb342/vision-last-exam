Plan orthogonal witness strokes for an axial finishing head over a stationary assembly. /workspace/kit.png gives two independent views per removable part A-H. /workspace/index.png identifies these same parts in six assembled views (red disk center marks that unit). Other hardware stays in place. /workspace/pose1.png through /workspace/pose9.png are rolled orthographic inspections; corresponding RAW single-channel 16-bit PNGs /workspace/z1.png through /workspace/z9.png give the frontmost surface height. Higher is closer to the spindle, 0 is empty. Each pose is an independent setup. Image pitch and Z steps are the same in that setup. Integer pixel centers start at (0,0) at upper left. Right and down positive. Use the recorded heights without scaling.
For each order, choose a common corner P, a horizontal endpoint Q and a vertical endpoint R. The head follows the heights along BOTH arms PQ and PR. Each arm must have at least the stated length in grid steps. Either sign allowed on either axis. At EVERY integer sample including endpoints:
1. The entire closed radius-4 disk centered there must belong to visible material of the named component, with no gap, other hardware or background inside it.
2. Within radius 15, no height may exceed the center height plus 17. Within radius 43, no height may exceed the center height plus 52. This checks both shank and holder. Use all integer pixel offsets with squared distance <= squared radius. No interpolation or inter-pose consistency is required.
Order IDs are pose digit plus part. Minimum length per arm follows. All orders admit solutions with contact radius 7, larger shank and holder and extra travel.
1C  29
1D  62
1E  22
1G  19
2A  57
2B  63
2D  27
2E  65
2F  62
2G  43
2H  48
3C  29
3E  31
3F  28
3G  27
4A  18
4C  16
4D  16
4E  32
4F  55
4G  68
5A  111
5G  36
5H  20
6A  40
6F  18
6G  28
7B  22
7C  35
7D  27
7E  22
7G  47
7H  21
8A  53
8B  60
8C  76
8D  40
8F  54
8G  45
8H  31
9C  41
9D  22
9E  32
9G  24
One line per order: ID Px Py Qx Qy Rx Ry. Integers only. Submit every order.

Write only /workspace/answer.txt as UTF-8 plain text of at most 8192 bytes. Use one line per ID, in any order, with whitespace-separated fields. Blank lines are ignored. Use the exact case shown. No header, comments, duplicate IDs or extra fields. All 44 lines must pass. No partial credit or omitted IDs. Reward is 1 for a complete valid solution and 0 otherwise.
