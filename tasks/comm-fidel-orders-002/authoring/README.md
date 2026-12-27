# The seven orders

[HHD-Ethiopic v1.0, 25 May 2023](https://zenodo.org/records/7978722) · [DOI 10.5281/zenodo.7978722](https://doi.org/10.5281/zenodo.7978722) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The record names anonymous-Author. The [associated study](https://openreview.net/pdf?id=dUFf0pgkC7) by Birhanu Hailu Belay and colleagues describes the source manuscripts and supervision of the transcriptions. These lines are from the random test set (19th to 20th century material), not the separate 18th century test set. Published images are binary scans of historical handwriting. This adaptation selects and enlarges lines for a comparison of the forms that encode the seven orders, with the consonantal identity dropped. It does not use the dataset's original text recognition metric.

## Reproduction
Run `python3 -B authoring/generate.py EMPTY_OUTPUT authoring/sample` with Pillow 11.3.0. The 16 line scans, text records, CSV and aggregate fields come from the same publication. All syllable letters are included, including the 17 previously skipped after development trials. No model output filters the source text. Only ፡ is removed. Source agreement does not establish every historical reading independently.

Run `python3 -B authoring/audit.py` for an independent source check.
