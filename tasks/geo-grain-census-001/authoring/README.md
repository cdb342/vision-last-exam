# Rebuilding the 44 tracks

Use the [ImageGrains 2.0 archive](https://zenodo.org/records/17866827) credited in NOTICE. Extract the CT directory under field/pebble/ in IG2_data.zip. With Python 3.11, OpenCV, NumPy and Pillow, run `python generate.py PATH_TO_CT OUTPUT`. The four source JPEG/mask pairs are checked against source.json in that order. Compare the decoded PNGs and zones.json to environment/assets, gt.json to tests/gt.json and ids.json to authoring/ids.json.

The source provides individual 2D instance masks. We construct the three-plane inventory. Before matching, fill enclosed, four-connected background components of one or two pixels whose entire four-neighbor boundary belongs to a single instance. This never overwrites another label. On A this fills (106,98), (68,221) and (69,221) in (x,y) order. B and C are unchanged. X remains the original tracing example.

For each B instance centered in [12,211] on both axes, take the strongest overlapping A and C instances separately. Both IoUs must be at least 0.46, no runner-up may exceed 0.13 and more than 59% of each adjacent area must fall in B. Each profile must fit in indices 2 through 221, contain at least 68 pixels, have mean brightness strictly above 176 and be reproducible as one filled polygon. No mean is rounded for selection.

All 43 prior tracks survive. One additional track, source IDs [248,78,69], now has a representable A profile. Its A area changes from 171 to 172 pixels. Each row of ids.json gives three source IDs in reference order. The input supplies only counts by 12-pixel B cell. Forty cells have a single target and two cells have two. The order of submission is immaterial.

For this field the 12-pixel partition gives a check independent of the track selection. Restrict the original 164 B instances to listed cells using rounded centroids. Apply just the B area, intensity and margin cuts in the prompt. Exactly the intended 44 remain. The 16-pixel partition admitted additional qualifying B instances, so we used the finer partition before blind testing. This check is specific to the published masks. A solver must still estimate their boundaries from the images.
