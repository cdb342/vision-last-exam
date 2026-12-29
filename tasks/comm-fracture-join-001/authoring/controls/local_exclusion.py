"""Follow-up to controls.py. Keep E eligible, excluding only overlapping boxes."""
import json
import runpy

import cv2 as cv
import numpy as np

from controls import images, rotations, body, strokes, windows, task, names


def scan(rect):
    x, y, w, h = rect
    sample = strokes(images["E"])[y:y+h, x:x+w]
    left, _, span, _ = cv.boundingRect(body(images["X"]))
    offset = left + (span-1)/2 - 100
    peaks = []
    for n in names:
        mark = body(images[n])
        avoid = np.zeros_like(mark)
        if n == "E":
            avoid[y:y+h, x:x+w] = 1
        for q, (pose, im, mask, start, width, _) in enumerate(rotations(n, mark)):
            ii = cv.integral(np.rot90(avoid, -q).copy())
            for s in range(7, 14):
                patch = cv.resize(sample, None, fx=s/10, fy=s/10)
                ph, pw = patch.shape
                sim = cv.matchTemplate(im, patch, cv.TM_CCORR_NORMED)
                overlap = ii[ph:, pw:] + ii[:-ph, :-pw] - ii[ph:, :-pw] - ii[:-ph, pw:]
                yy, xx = np.ogrid[:sim.shape[0], :sim.shape[1]]
                xc, yc = xx+pw//2, yy+ph//2
                frac = (xc+offset-start)/(width-1)
                valid = (mask[yc, xc] > 0) & (overlap == 0) & (frac >= 0) & (frac < 1)
                sim[~valid] = -1
                _, peak, _, (j, i) = cv.minMaxLoc(sim)
                if peak > 0:
                    key = pose + "LMR"[int(3*frac[0,j])]
                    peaks.append((peak, key, int(xc[0,j]), int(yc[i,0]), s/10))
    score, key, u, v, scale = max(peaks)
    return dict(first=key, score=round(score, 6), location=[u,v], scale=scale)


if __name__ == "__main__":
    rows = [scan(rect) for rect in windows]
    gt = json.loads((task / "tests/gt.json").read_text())
    grade = runpy.run_path(str(task / "tests/evaluate.py"))["grade"]
    for row in rows:
        k = row["first"]
        row["reward"] = grade(dict(mate=k[0], turn=int(k[1:-1]), third=k[-1]), gt)["reward"]
    print(json.dumps(rows, indent=1))
