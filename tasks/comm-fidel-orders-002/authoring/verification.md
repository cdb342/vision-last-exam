# Verification · v0.18.0

Restored all 17 positions excluded after inspecting earlier development answers. All 216 letters now count. The scans differ from the previous plates only in the removal of 17 editorial dashes in the margins (1,122 pixels). Every line length and every digit must match. There are no exemptions or edit allowance.

## Ground truth

[HHD-Ethiopic v1.0](https://zenodo.org/records/7978722), test_rand, CC BY 4.0. The per-line source texts, CSV rows and aggregate text agree. They are three exports from one publication. No model reading replaces a source letter.

The independent audit verifies the original PNG hashes, ink runs and text records, then derives all column numbers from the Unicode syllable-name endings A, U, I, AA, EE, E and O. This reproduces all 216 reference digits independently of the generator’s code-point arithmetic. The 199 positions shared with the preceding version retain their source values.

[Per-position differences](astra-xhigh/positions.json) separate the 17 restored signs from the original 199 by one-based index within each row, excluding only the separator.

The checks establish fidelity to the source records. They do not constitute a second expert reading or an independent human solvability study. Model errors did not change this frozen version.

## Grading

Harbor 0.31.0 returned 1 for the reference solution and 0 for the empty agent. 19 verifier cases and 216 single-field mutations were checked. All mutations were rejected. Invalid inputs return zero without a failing process exit. See [case outcomes](cases.json). The line lengths and chart specify the encoding but supply no line readings. Uniform independent column guesses have probability 7⁻²¹⁶ of a complete match.

## Reproduction

From the task root run `python3 -B authoring/replay.py` to reproduce the three current rewards, including negative input controls. Run `python3 -B authoring/audit.py` with Pillow installed for the source check.

[Current xhigh evidence](astra-xhigh/README.md) · [Archived v0.17.0 High and xhigh evidence](previous-v0.17.0/README.md)
