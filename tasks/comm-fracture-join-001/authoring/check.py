"""Reproduce the authoring checks with Python 3.11, NumPy and OpenCV."""
import hashlib
import itertools
import json
import math
import runpy
import sys
from pathlib import Path

import cv2 as cv
import numpy as np

cv.setNumThreads(1)
here = Path(__file__).resolve().parent
root = here.parent
images = {}
for filename, rec in json.loads((here / "plates.json").read_text()).items():
    path = root / "environment/assets" / filename
    assert hashlib.sha256(path.read_bytes()).hexdigest() == rec["inputSHA256"]
    images[path.stem] = cv.imread(str(path), cv.IMREAD_GRAYSCALE)


def body(image, threshold=140):
    binary = (cv.GaussianBlur(image, (5, 5), 0) < threshold).astype("uint8")
    closed = cv.morphologyEx(binary, cv.MORPH_CLOSE, np.ones((7, 7), "uint8"))
    _, labels, stats, _ = cv.connectedComponentsWithStats(closed)
    return (labels == 1 + np.argmax(stats[1:, 4])).astype("uint8")


def strokes(image):
    fine = cv.GaussianBlur(image.astype("float32"), (0, 0), 1.25)
    return np.maximum(0, fine - cv.GaussianBlur(fine, (0, 0), 6))


# Input-only diagnostic. Use E's curl as a visual cue for the end of
# a three-sign sequence. Windows are (left, top, width, height).
windows = [(114, 248, 50, 86), (112, 270, 50, 63), (116, 288, 47, 43),
           (110, 245, 60, 90), (110, 256, 58, 78)]


def scan(rect, min_scale=0.7, depth=(65, 155)):
    x, y, w, h = rect
    sample = strokes(images["E"])[y:y + h, x:x + w]
    scores = {}
    x0, _, width, _ = cv.boundingRect(body(images["X"]))
    offset = x0 + (width - 1) / 2 - 100  # X center relative to the 贞 column
    for name in "ABCDEFGH":
        mark = body(images[name])
        ink = strokes(images[name]) * cv.erode(mark, np.ones((9, 9), "uint8"))
        for quarter in range(4):
            im = np.rot90(ink, -quarter).copy()
            mask = np.rot90(mark, -quarter).copy()
            start, _, width, _ = cv.boundingRect(mask)
            top = mask.argmax(axis=0)
            for scale in np.arange(min_scale, 1.31, 0.1):
                patch = cv.resize(sample, None, fx=scale, fy=scale)
                similarity = cv.matchTemplate(im, patch, cv.TM_CCORR_NORMED)
                rows, cols = np.ogrid[:similarity.shape[0], :similarity.shape[1]]
                yc = rows + patch.shape[0] // 2
                xc = cols + patch.shape[1] // 2
                dist = yc - top[xc]
                ok = (dist >= depth[0]) & (dist <= depth[1]) & (mask[yc, xc] > 0)
                fraction = (xc + offset - start) / (width - 1)
                for index, third in enumerate("LMR"):
                    key = f"{name}{90 * quarter}{third}"
                    data = np.where(ok & (np.floor(3 * fraction) == index), similarity, -1)
                    peak = float(data.max())
                    if peak > scores.get(key, (-2,))[0]:
                        i, j = np.unravel_index(data.argmax(), data.shape)
                        scores[key] = peak, int(xc[0, j]), int(yc[i, 0]), round(float(scale), 2)
    assert len(scores) == 96
    order = sorted(scores, key=scores.get, reverse=True)
    print(rect, "top two", *(f"{k} {scores[k][0]:.4f}" for k in order[:2]),
          "F270 L/M/R", *(f"{scores['F270' + s][0]:.4f}" for s in "LMR"),
          "peak x/y/scale", scores[order[0]][1:])


def register(plate):
    """Separate reference audit against the published two-piece assembly."""
    detector = cv.SIFT_create(nfeatures=2600, contrastThreshold=0.018)
    target, desc = detector.detectAndCompute(plate, None)
    fits = {}
    for name in "XABCDEFGH":
        kp, feat = detector.detectAndCompute(images[name], None)
        matches = cv.BFMatcher(cv.NORM_L2, crossCheck=True).match(feat, desc)
        xy = np.float32([kp[m.queryIdx].pt for m in matches])
        uv = np.float32([target[m.trainIdx].pt for m in matches])
        fit, keep = cv.estimateAffinePartial2D(xy, uv, ransacReprojThreshold=3, maxIters=5500)
        count = len(np.unique(np.round(uv[keep.ravel() == 1]), axis=0))
        fits[name] = count, fit
        print(name, "distinct matching locations", count)
    winner = max("ABCDEFGH", key=lambda n: fits[n][0])
    mx, mf = fits["X"][1], fits[winner][1]
    relative = cv.invertAffineTransform(mx) @ np.vstack([mf, [0, 0, 1]])
    print(winner, "clockwise relative to X",
          round(math.degrees(math.atan2(relative[1, 0], relative[0, 0])) % 360, 2))
    for threshold in (100, 120, 140, 160, 180):
        def projected(name):
            v, u = np.nonzero(body(images[name], threshold))
            return fits[name][1][0] @ np.stack([u, v, np.ones(len(u))])
        x = projected("X")
        f = projected(winner)
        print(threshold, "center fraction", round(((x.min() + x.max()) / 2 - f.min()) / np.ptp(f), 4))


if __name__ == "__main__":
    for region in windows:
        scan(region)
    print("Sensitivity at the second window")
    scan(windows[1], min_scale=0.6)
    scan(windows[1], depth=(0, 1000))
    if len(sys.argv) > 1:
        plate = cv.imread(sys.argv[1], cv.IMREAD_GRAYSCALE)
        assert plate is not None
        register(plate)
    gt = json.loads((root / "tests/gt.json").read_text())
    grade = runpy.run_path(str(root / "tests/evaluate.py"))["grade"]
    options = [dict(mate=n, turn=r, third=s) for n, r, s in
               itertools.product("ABCDEFGH", range(0, 360, 90), "LMR")]
    assert [x for x in options if grade(x, gt)["reward"]] == [gt]
    for run in json.loads((here / "trials.json").read_text()):
        assert grade(run["result"], gt) == run["verdict"]
        if run["version"] == "submitted prompt":
            assert hashlib.sha256((root / "instruction.md").read_bytes()).hexdigest() == run["prompt_sha256"]
    print("One accepted answer out of 96. Archived grades reproduced.")
