# v0.19.0 · source and difficulty audit

## Selection before the new trial

The reference is the expert-reviewed HHD-Ethiopic test transcription. All nine published columns must reproduce the **entire character string** after dropping whitespace, ፡, . and ፤. No edit alignment, majority voting or substitution is used. The release letters determine the orders. The columns corroborate selection only. The [study](https://github.com/bdu-birhanu/HHD-Ethiopic/blob/17e06e4f962516f5c652121653b584b1d1083477/Paper_ICDAR_2024.pdf) describes expert review (p. 8) and information sharing among some annotators (p. 22). These are correlated observations and were used for selection. They cannot estimate held-out performance on this task.

Four previous lines met that criterion (B4, B6, B7, B8). Twelve others were replaced in full. Each replacement comes from the same test split, has distinct ink spans for its symbols, and includes at least four orders. B5 and B3 include other examples of B7.2 and B8.6. No new trial answers were used to pick lines. All 197 letters are scored. There are no skipped signs. Uniform independent guesses succeed with probability 7⁻¹⁹⁷.

[Source CSV](https://github.com/bdu-birhanu/HHD-Ethiopic/blob/17e06e4f962516f5c652121653b584b1d1083477/Dataset/human-level-predictions/6375_new_all.csv) · [per-line register](../solution/derivation.md). The CSV line number is the numeric source ID plus two. Run the following from the task root with the downloaded CSV and Pillow installed.

```sh
python3 -B authoring/consensus.py /path/to/6375_new_all.csv
python3 -B authoring/audit.py
python3 -B authoring/diagnose.py
python3 -B authoring/replay.py
```

The CSV check verifies its Git blob ID and all 1,773 character comparisons. The source audit uses Unicode syllable names to recover the orders independently. Both plates were reconstructed and all 4,565,760 pixels checked, including margins. The verifier accepts the reference and reversed JSON key order, rejects 21 negative controls and rejects a one-digit change at each of 197 positions.

## Local comparisons at original scan coordinates

Intervals are zero-based and exclude the right endpoint. Positions count letters from one and ignore word separators.

- [A2](sample/test_rand_00569.png), x [580,605), final ብ (6). Compare በ (1) at x [69,96) in the same line. Both look like arches. Check the short left projection and the unequal lower terminals, then compare the much more conspicuous left projection on [B5](sample/test_rand_05330.png) at x [305,324), also ብ. The line ends at this letter, so no following characters can resolve the reading.
- [B7](sample/test_rand_05837.png), x [31,52), ሮ (7). The small enclosed space on the upper right and the detached lower terminal distinguish this instance from the open right edge of [B4](sample/test_rand_03933.png), x [516,549), ር (6). The other ሮ at B5.1, x [3,19), has a much heavier upper-right mark. Magnification preserves these differences between handwritten instances.
- [B8](sample/test_rand_06252.png), x [167,189), ኃ (4). A lower-left component of 26 ink pixels is separated from the main 151-pixel body just after a separator. [B3](sample/test_rand_05114.png), x [258,291), shows the same letter in three components (75, 93 and 291 pixels). A connected component is not necessarily a character.

A simple geometry check illustrates why taking the closest outline can fail. Within each source span remove 8-connected components of at most five pixels for this diagnostic only. Resize the tight ink box to 48 × 48 by nearest neighbor and divide shared ink area by union area. A2.13 overlaps A2.2 (different order) by 0.766 versus B5.14 (same character) by 0.441. B7.2 overlaps B4.11 by 0.544 versus B5.1 by 0.479. Across 163 positions with another occurrence of the same character, 52 have a closer different-order example than any identical character. This illustrates shape variation under one simple comparison. It is not a human accuracy estimate or a lower bound on what an algorithm can do.

**Separate corpus examples.** Outside both versions, at [CSV L546](https://github.com/bdu-birhanu/HHD-Ethiopic/blob/17e06e4f962516f5c652121653b584b1d1083477/Dataset/human-level-predictions/6375_new_all.csv?plain=1#L546) three columns give በ for ብ and six agree with the source. At [L460](https://github.com/bdu-birhanu/HHD-Ethiopic/blob/17e06e4f962516f5c652121653b584b1d1083477/Dataset/human-level-predictions/6375_new_all.csv?plain=1#L460) four give ኅ for ኃ and five agree. In each example the rest of the line agrees after normalization. These illustrative cases concern the same distinctions on other scans. No new reader test with the supplied chart and zoom was conducted.

## History

- [v0.18.0 frozen task and replay](https://github.com/cdb342/vision-last-exam/tree/9df88e25bd86165562d9c45df9716d1015372b6d/tasks/comm-fidel-orders-002). All 216 orders were scored. Three xhigh trials failed with 34, 42 and 42 errors. The earlier manifests refer only to that commit.
- [v0.17.0](previous-v0.17.0/README.md). 199 scored positions, 17 exclusions and an edit allowance. High 0/3 and xhigh 1/3. Neither historical version contributes trials to v0.19.0.

## Current trial

One fresh GPT-6.3 Astra xhigh run, reward 0. Harbor 0.31.0, Docker networks disconnected before inference, fresh session with web search disabled, terminal and PNG viewer only. The agent saw the instruction and plates. No prior answers, source labels, tests or solution were supplied. No retries. The tested snapshot is `e928599604e812c8922e4311a51545fd8196562c`. Later changes are confined to reviewer documentation and evidence in authoring/.

[Answer](astra-xhigh/answer.json) · [Run metadata](astra-xhigh/run.json) · [Report](astra-xhigh/report.json) · [Position differences, submitted → reference](astra-xhigh/errors.json)

The fresh answer got all lengths right and missed 20 digits across 12 lines. It gave 7 for B7.2 but 6 for B5.1 (both ሮ, 7), and 4 for B3.7 but 1 for B8.6 (both ኃ, 4). It also read A5.2, A6.3 and B2.4 correctly as 4, but gave 1 for the same letter ያ at B7.6. It got A2.13 correct. These are within-answer comparisons, independent of any all-or-nothing aggregation.
