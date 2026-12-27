# Verification · v0.4.0

The photographic sheets, group outlines and reference strings are unchanged. All 27 rows must now match in full, including the placement of every group separator. A letter mismatch and a grouping-only mismatch are reported separately.

## Ground truth

[Bessarion PAGE annotations and photographs](https://github.com/Archaeocomputers/Bessarion/tree/34f693d11a5d76a4d0f7ad6edfd2c46b974e2da2) by Sfikas et al., pages 5 and 12, CC BY-SA 4.0. The sheets and derived transcriptions retain this license.

A ray-crossing check independently assigns each glyph center to a word polygon and orders the glyphs by horizontal position. The 157 groups concatenate to the 27 published word readings, totaling 209 letters. The word and glyph records belong to the same edition. The image sizes, group counts and global tally also agree.

In each mismatch record, the periods separate adjacent groups. Removing only those periods distinguishes grouping errors from changed letters.

The checks establish fidelity to the source records. They do not constitute a second expert reading or an independent human solvability study. Model errors did not change this frozen version.

## Grading

Harbor 0.31.0 returned 1 for the reference solution and 0 for the empty agent. 19 verifier cases and 339 single-field mutations were checked. All mutations were rejected. Invalid inputs return zero without a failing process exit. See [case outcomes](cases.json). Group counts and a global letter tally constrain spelling but do not assign the letters to the individual outlines. Even the placements of the single Ξ among 209 letters would have only a 1/209 uniform chance.

## Reproduction

From the task root run `python3 -B authoring/replay.py` to reproduce the three current rewards, including negative input controls. Run `python3 -B authoring/audit.py` with Pillow installed for the source check.

[Current xhigh evidence](astra-xhigh/README.md) · [Archived v0.3.0 High and xhigh evidence](previous-v0.3.0/README.md)
