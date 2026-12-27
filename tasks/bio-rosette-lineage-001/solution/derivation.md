# Recovering the sample hierarchy

Plot the sample numbers on a separate overlay. In each photo follow the pale central ribs and the uninterrupted outline of each blade. Start at the tip and work inward. At an overlap, the continuous rim belongs to the foreground leaf. Check the original photo without the overlay when tracking a stalk across another leaf. Group the samples on each blade and follow its stalk toward the compact cluster of new growth from which it radiates. Merge blades that fan out from the same growth center. Check that each sample appears once.

## Reproduction

Run `python3 authoring/rosettes.py PATH_TO_PhenoBench/val NEW_DIRECTORY` using Python 3, NumPy 2.3.2, Pillow 11.3.0 and OpenCV 5.0.0. The publisher's v1.1.0 archive has MD5 5168bba762053725890478432cdbdb1d. The map in authoring/source.json gives the corresponding source hashes and the plant and leaf key of each observation, in prompt order. Add the horizontal crop offset to x for lookup.

Use three fully framed crop plants per view. Require a leaf area of at least 1600 pixels and a dominant eight-connected component containing at least 90 percent of the leaf. Probe that component on a regular 28-pixel lattice after eroding it by a 15 by 15 square. This excludes boundary samples, including those near annotated holes. Order samples by a hash of the image letter and coordinates, independent of instance ID. Group by plant and then leaf. The native RGB values at all retained pixels are unchanged.

An answer specifies two partitions of the same index set. Once the leaf partition and the plant partition are both fixed, each nonempty leaf has a unique plant. The verifier compares the two partitions as sets of sets. No ordering or dataset-specific numbering is scored.
