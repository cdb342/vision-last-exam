# Rebuild the released simulation

The seed 6161 fixes nine camera poses. The z-buffer gives the first visible solid and a rounded depth at each pixel. Radius-4 erosion of part membership and two dilations of depth (radius 15 with rise 17 and radius 43 with rise 52) give the valid center mask. A stricter mask and a binary search set the two arm lengths and one feasible witness for each of 44 orders. The release stores accepted centers as half-open linear runs.

From this folder on Debian 12 x86-64 with GCC, curl and Python 3.11 in a clean virtual environment, use a new destination. The script refuses to overwrite an existing directory.

```sh
python3 -m pip install numpy==2.3.2 Pillow==11.3.0 opencv-python-headless==5.0.0.93
curl -fLsS 'https://raw.githubusercontent.com/google/fonts/8409f033cd7dee08914990602f0df5f5e70e0c14/ofl/ibmplexsans/IBMPlexSans%5Bwdth,wght%5D.ttf' -o font.ttf
OPENBLAS_NUM_THREADS=1 python3 generate.py /tmp/rebuild-290 font.ttf
```

IBM Plex Sans is an external rendering dependency ([OFL](https://github.com/google/fonts/blob/8409f033cd7dee08914990602f0df5f5e70e0c14/ofl/ibmplexsans/OFL.txt)). The font and mesh checksums are checked before rendering. The generator reads neither the answer nor released images. It reads expected.json only after writing the new files. All 20 PNGs (including nine depth planes), ownership.json and tests/gt.json matched byte for byte.

## Geometry

[TheRobotStudio SO-ARM100 STEP](https://github.com/TheRobotStudio/SO-ARM100/blob/141aea7bcac2744d92998e30268c413202a56f96/STEP/SO100/Follower_Specific/SO_5DOF_ARM100_Assembly.step), Apache-2.0. See [license](../LICENSE) and [adaptation notice](../../NOTICE). The supplied modification is a tessellation of 19 solids in assembly coordinates. To avoid CAD kernel differences, the simulation starts from the exact triangles used at release. solids.xz is a single LZMA-compressed data stream of 19 pairs of NumPy arrays (vertices and zero-based triangle indices, no pickle). It contains no rendered scenes, poses, IDs per pixel or answers. draw.c rasterizes the projected triangles with a depth buffer at pixel centers. No compiler, geometry or generator is installed in the solver workspace.
