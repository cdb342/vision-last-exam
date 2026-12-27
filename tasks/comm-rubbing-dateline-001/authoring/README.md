# Reading the opening day on Heji 10116

## What to inspect

1. Rotate B a quarter turn counterclockwise. Compare the long sloping break near the top of A and the diamond-shaped sign in the right half. Both features and the low left column now agree. A similarity fit from B to A gives 270.93° clockwise at 20 distinct matching locations. Only one permitted quarter turn fits.
2. Follow the longer text downward, then to the right. In A, find 卜 at the low horizontal break on the left and check the continuation 爭貞 in the adjacent column. Read the two graphs immediately above 卜. The light cross of the stem is easier to trace by comparing the two prints. Exclude the mark below 卜 and numbers farther right.
3. For the branch, inspect the box and its lower strokes in A (x 78–144, y 480–562) and upright B (x 47–113, y 507–589). Coordinates are approximate, from the upper left. Compare the first and third day pairs in the rightmost column of cycle.png. The first branch 子 has a crossed interior and two separated strokes below. The third 寅 has a central shaft through the enclosure and a fork. This is a comparison across hands. An apparent vertical in the worn area explains why 寅 is tempting. Both are legal pairings with 甲, so calendar arithmetic alone cannot decide.
4. The reference reading is 甲子. The first two published sources below read the opening this way, and the third discusses prior misreadings. The date is an editorial transcription with a fixed gold standard. The numerical fit establishes the orientation only. The images may go back to a common rubbing. Their agreement cannot count as two independent votes on a stroke.

## Evidence external to the solving environment

- [Shang Chengzuo, 殷契佚存考釋, entry 126, PDF p. 48](https://upload.wikimedia.org/wikipedia/commons/8/8f/SSID-13354371_殷契佚存考釋.pdf#page=48). Compare the printed plate identified in [NOTICE](../NOTICE).
- [David N. Keightley, inscription 23, p. 172, note 108](https://www1.ihp.sinica.edu.tw/storage/w2_file/1498TVgfzRI.pdf#page=30). The note ties the reading jiazi to Heji 10116.
- [浮流, 繭山龍泉堂藏甲骨初步校理, item 3](https://www.fdgwz.org.cn/Web/Show/11039). The concordance links 續 1.44.4 and 佚 126. It discusses the blurred opening and credits Shang Chengzuo and Yan Yiping with the reading. The modern artifact photograph is excluded from this task.

## Reproduction

Run `python authoring/check.py` from the task folder with NumPy and OpenCV. It checks the image hashes, estimates the orientation, enumerates all 240 valid day and turn combinations and replays the three archived JSON values. Feature counts may vary slightly with the OpenCV build. No image matching is used by the grader.

[Plate records](plates.json) give one-based PDF pages, source hashes, grayscale render sizes, crop rectangles (left, top, right, bottom), masks in crop coordinates and clockwise rotations. For each crop mask the numbered margin if specified, fit within 760 × 850 without enlargement, save an intermediate grayscale JPEG at quality 95, decode and rotate into the lossless PNG. The proof hash describes that intermediate JPEG. The input hash describes the distributed file.

[Trial summaries](trials.json) cover only the three frozen airgapped xhigh attempts. The original task digest predates the expanded NOTICE, license description and authoring files. The image bytes, instruction, Dockerfile, reference and grading files match the tested version. Separate High controls returned 甲寅 with the correct turn when asked for an additional critique and 癸巳 with 90° in a joint text-only control. Neither control is counted as an xhigh attempt.
