# Rebuilding the six-lane inspection

The two released cycles discussed below **both contain B**. Cycle 3 has a timed tool stop. Cycle 4 has neither strike on time. Neither category encodes retention. The empty-seat images below are controlled renders with B removed, never additional observations. They keep the other bodies, original projection, frame, light and depth test fixed. In particular, deleting B does not recenter the assembly.

## Read the released views first

In the released MP4, use zero-based frames 349–359 for cycle 3 and 421–431 for cycle 4. The two crop origins are (10,140) and (640,140). All positions and rectangles below use the local 610 × 610 grid. Follow the same mounting position from the loaded kit using the neighboring perforated block and the gap to the left plate. Inspect the gap instead of counting holes, which remain visible with either state.

| Cycle and camera | B present, pre-encode | Same view without B | Visible pixels of B |
|---|---|---|---|
| 3 · 1 | ![](cycle-3-cam-1-held.png) | ![](cycle-3-cam-1-empty.png) | ![](cycle-3-cam-1-mask.png) |
| 4 · 1 | ![](cycle-4-cam-1-held.png) | ![](cycle-4-cam-1-empty.png) | ![](cycle-4-cam-1-mask.png) |
| 4 · 2 | ![](cycle-4-cam-2-held.png) | ![](cycle-4-cam-2-empty.png) | ![](cycle-4-cam-2-mask.png) |

[Open the magnified comparisons locally](compare.html). The white regions show B's visible surface before the disk clearance test.

- **3, camera 1.** At the narrow fork between the two larger bodies, B fills the space with a dark tapered web above a light diagonal rib. Removing B reveals a pale triangular sliver with a dark notch. The larger perforated face remains. The point (363,453) works. Camera 2 is completely occluded. The [held](cycle-3-cam-2-held.png) and [absent](cycle-3-cam-2-empty.png) images are identical.
- **4, camera 1.** Just under the top rail, between the left plate and the rounded block with holes, B fills an inverted triangular gap in gray. Removal exposes the bright background, with the rail and holes unchanged. Use (389,165). In camera 2, look at the slim pale return below the perforated end. The surface is split into small patches. This is a second view of the same state.

| Cycle · camera | Visible bounds x,y,w,h | B pixels | Pixels changed on removal | Legal radius-4 centers | Mean absolute channel error on B, held / absent |
|---|---|---:|---:|---:|---:|
| 3 · 1 | 334,402,69,81 | 1,015 | 1,008 | 296 | 1.93 / 49.22 |
| 3 · 2 | none | 0 | 0 | 0 | undefined |
| 4 · 1 | 371,154,62,73 | 862 | 594 | 241 | 2.27 / 46.79 |
| 4 · 2 | 214,353,45,96 | 449 | 441 | 48 | 1.87 / 80.54 |

Errors compare decoded video with the two renders on a 0–255 scale. Values round to the same hundredth across all eleven repeated frames of each view. Outside B's original visible support the paired unencoded renders are identical. The identity mask is privileged author information. This comparison localizes the evidence after registration. It does not solve the unknown registration or measure human performance.

The most informative camera exposes 0.27% or 0.23% of its area as B. A reader must transfer the installation identity across independently rolled views with other carriers missing. The repeated frames add no viewpoint. Once localized, especially in cycle 4, the gap can be conspicuous at high zoom. There is no independent trained-human test. The archived omissions identify a failure mode and do not establish a human limit. No difficulty claim rests on the 96 timing categories.

## Generation and physical assumptions

- **Measured source.** [Doltsinis, Krestenitis and Doulgeri, DS.04.CERTH.SnapFitForceProfiles](https://doi.org/10.5281/zenodo.1209203), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [forces.json](forces.json) contains the 17 candidate annular test series from the author's numeric source export, indexed by signal number. Samples are serialized as numbers in order. The simulator maps each trace onto 1.65 seconds and places it on the chart. This timing, the sounds, held flags and pairings are synthetic. No original experimental success or failure label is inferred.
- **Controlled mechanics.** A peak and later force decrease provide a reproducible insertion landmark. A brief elastic impact motivates the decaying modal bursts. A common response, lane-specific mixtures and channel delays give correlated stereo signals. The five replay speeds, gain variation and noise are controlled perturbations. They are not measured transfer functions. A stop can be timed while a part remains held by friction. Independently sampling a held state prevents recovering it from timing. This is a discrete inspection simulation. It does not integrate contact forces or predict the physical state of a commercial assembly.
- **Event parameters.** Seed 11486, 48 kHz stereo, 24 fps, twelve half-second references and sixteen three-second cycles. Six offsets are shuffled about 1.12 s with a multiple of 62 ms. Primary jitter is ±9 ms. Off-time primaries have a further ±165 ms shift. The other event is +247 or −239 ms from the landmark. The on-time draw has probability 0.73 and the held draw 0.57. Three lanes per cycle have a primary detent. The timing tolerance is 60 ms. See [generator](generate.py) for the exact random draw order and distributions.
- **Views.** Nineteen tessellated solids in [TheRobotStudio SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100/blob/141aea7bcac2744d92998e30268c413202a56f96/STEP/SO100/Follower_Specific/SO_5DOF_ARM100_Assembly.step) assembly coordinates, [Apache 2.0](../LICENSE). [Adaptation notice](../../NOTICE). The supplied solids.xz stores vertices and zero-based triangle indices in 19 consecutive NumPy pairs inside an XZ stream. The synthetic fixture uses solids 2, 8, 15, 16, 17 and 18 as A–F. Orthographic views model a distant inspection camera, with depth-buffer occlusion at pixel centers. Each cycle samples azimuth, elevation within ±43°, opposite azimuth offset 140–208°, and independent rolls. Rendering is repeated until every held part has a distance transform maximum ≥10 in at least one view. Each allowed point lies more than 4 px from the nearest off-part pixel. The audit checks the same sets via all 49 integer offsets.

## Reproduction

Use Linux x86-64, GCC, Python 3.11 and a clean environment. Run here with a new output directory. The generator needs no released answer, ledger, masks, frames or poses. It uses the comparison hashes only after completing the render.

```sh
python3 -m pip install numpy==2.3.2 Pillow==11.3.0 opencv-python-headless==5.0.0.93 imageio-ffmpeg==0.6.0
export IMAGEIO_FFMPEG_EXE="$(python3 -c 'import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())')"
curl -fLsS 'https://raw.githubusercontent.com/google/fonts/8409f033cd7dee08914990602f0df5f5e70e0c14/ofl/ibmplexsans/IBMPlexSans%5Bwdth,wght%5D.ttf' -o font.ttf
OPENBLAS_NUM_THREADS=1 python3 -B generate.py /tmp/rebuild-298 font.ttf
python3 -B audit.py ../..
```

The [IBM Plex Sans font](https://github.com/google/fonts/blob/8409f033cd7dee08914990602f0df5f5e70e0c14/ofl/ibmplexsans/OFL.txt) is an external dependency. The reference encoder is static FFmpeg 7.0.2 Linux x86-64, SHA-256 `e7e7fb30477f717e6f55f9180a70386c62677ef8a4d4d1a5d948f4098aa3eb99`. Codec builds or CPU features may change encoded bytes. Two clean rebuilds matched all five [release hashes](expected.json) and each other on all twelve comparison PNGs. [Audit output](audit.txt) checks the measured-signal timing against the archived answer, reads the released video, verifies the two-camera disk masks for B and passes both corrected lines through the submitted evaluator. The only changes in those lines are the appended B records. No private inputs are required.
