# Panel A · relative fracture poses

The current task scores the two angles in each of 14 exterior joins. The front/back correspondences and the join graph are supplied. See [the audit](evidence.md), [the frozen refit plan](refit.md), [archived trial results](trials.json) and [attribution](../NOTICE). Run the following from the task root with Python 3.11+.

    python authoring/orient.py
    python authoring/recheck.py /path/to/dataset_gold_standard.zip
    python authoring/compare.py > comparison.html

The first command derives the 14 pairs and angle references from the recorded provenance. The second reads the original archive independently, checks the transformations and counts alternate routes. The third writes a local comparison of two competing assemblies using the included photographs. Open the output in a browser. Only the first two angles per join are scored. Separations in the visualization are estimated at the same 4-pixel scale for both placements.

## Rebuild photographs from the source release

Download dataset_gold_standard.zip from [Daxinzhuang-18K v1](https://zenodo.org/records/21553799). Expected MD5 is 104561fe294ec7e2a6c8d77eb58d317f. Use Python 3.11, NumPy, Pillow and OpenCV in a clean working directory. The following commands regenerate the two original study panels and check the recovered photographs, assignments and connectivity.

    python authoring/generate.py /path/to/dataset_gold_standard.zip rebuilt
    python authoring/verify.py /path/to/dataset_gold_standard.zip rebuilt/development rebuilt/unseen

The submitted panel is development. The historical name unseen comes from an earlier grouping study. Both panels have since been examined. Only the first is proposed here. The generated grouping files do not replace tests/gt.json. Compare the development provenance with authoring/provenance.json. The separate JD workbook uses different identifiers and was not counted as independent evidence. Every recorded edge in the selected groups is retained. No unrecorded edge is treated as a negative example.
