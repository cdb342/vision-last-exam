Design a temporary external alignment jig for an instrumented mock-up. The same assembly is scanned in twelve independent setups. /workspace/kit.png gives two isolated views per part. The centers of the marked disks in /workspace/index.png identify those physical components. More hardware is present. For setup n read /workspace/Fn.png and /workspace/Bn.png replacing n by the actual number 1 to 12. The two orthographic views are exactly opposed. The rear view is horizontally reversed, so front pixel (x,y) sees rear pixel (639-x,y). Pixel centers have integer coordinates from the upper left. +x right, +y down.
The corresponding /workspace/fn_z.png and /workspace/bn_z.png files are 16-bit raw integer height readings. For an axis through a given pixel, the outboard surface separation g is front reading plus paired rear reading minus 640. Zero height is empty. Work in the calibrated grid units of each setup.
Each independent order gives a setup number followed by the required FRONT and REAR component letters, a pin land spacing parameter L and a minimum center distance D. Choose TWO parallel axes. The entire closed radius-4 disk at each site must lie on the specified visible component in each of the two respective images. Test all integer offsets of squared distance <=16. Both sites must have g >=20 at center, and their center-to-center Euclidean distance must be >=D.
Along each axis set z=0 at the front surface, increasing toward the rear. The two external sleeves occupy [-20,0] and [g,g+20]. The pin bears only on [-20+t,t] and [L+t,L+20+t]. Pick an integer axial shift t for each pin. Each sleeve must overlap its corresponding bearing band by at least 14 units. Through clearance between the sleeves has already been provided; the task tests sleeve placement and bilateral engagement only. The reference uses disks of radius 8 and extra separation margin.
Orders (ID L D):
1CE   166  43
1FA   150  46
1FH   167  38
1GB   118  53
1GD   172  51
2AD   435  70
2AF   162  94
2CE   131  38
2FD   334  45
2FG   385  79
2HC   302  67
3CE   154  81
4BA   344  81
4DA   292  91
4DB   151  32
4DF   288  42
4EC   280  53
4EF   372  39
4EH   354  77
4FA   179  142
4GA   530  33
4GB   249  73
4GF   445  78
5DH   288  52
5FA   150  148
5GA   340  55
5GF   342  100
6AF   178  194
6BG   201  119
6CE   170  93
6DB   82  38
6DG   122  57
6GB   80  82
7AF   153  140
7AG   396  97
7CE   164  31
7FG   365  68
7HC   197  77
7HD   393  31
7HE   210  47
8AF   246  153
8CE   202  86
8DG   168  29
8FH   208  36
9AF   166  133
9BG   96  55
9CD   233  41
9FG   382  80
9HG   457  27
10EC   160  88
10HF   168  28
11CE   146  120
11GB   125  53
12CH   335  71
12DF   285  37
12FA   156  110
12GA   466  115
12GB   154  35
12GF   384  176
Submit every order as ID x1 y1 x2 y2 t1 t2. Use only FRONT coordinates and integers. Axis order is arbitrary with the corresponding shifts.

Write only /workspace/answer.txt as UTF-8 plain text of at most 8192 bytes. Use one line per ID, in any order, with whitespace-separated fields. Blank lines are ignored. Use the exact case shown. No header, comments, duplicate IDs or extra fields. All 59 lines must pass. No partial credit or omitted IDs. Reward is 1 for a complete valid solution and 0 otherwise.
