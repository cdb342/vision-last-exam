"""Post hoc broad scale check with only self-overlap masked, no column offset."""
import json
import runpy

import cv2 as cv
import numpy as np

from controls import images, rotations, body, strokes, windows, task, names


def scan(rect):
    x, y, w, h = rect
    sample = strokes(images["E"])[y:y+h, x:x+w]
    peaks = []
    for n in names:
        mark = body(images[n])
        avoid = np.zeros_like(mark)
        if n == "E":
            avoid[y:y+h, x:x+w] = 1
        for q, (pose, im, mask, start, width, _) in enumerate(rotations(n, mark)):
            ii = cv.integral(np.rot90(avoid, -q).copy())
            for s in range(10, 31):
                patch = cv.resize(sample, None, fx=s/20, fy=s/20)
                ph, pw = patch.shape
                sim = cv.matchTemplate(im, patch, cv.TM_CCORR_NORMED)
                overlap = ii[ph:, pw:] + ii[:-ph, :-pw] - ii[ph:, :-pw] - ii[:-ph, pw:]
                yy, xx = np.ogrid[:sim.shape[0], :sim.shape[1]]
                xc, yc = xx+pw//2, yy+ph//2
                frac = (xc-start)/(width-1)
                valid = (mask[yc, xc] > 0) & (overlap == 0) & (frac >= 0) & (frac < 1)
                sim[~valid] = -1
                _, peak, _, (j, i) = cv.minMaxLoc(sim)
                if peak > 0:
                    key = pose + "LMR"[int(3*frac[0,j])]
                    peaks.append((peak, key, int(xc[0,j]), int(yc[i,0]), s))
    out = []
    for lo, hi, step in [(10,30,1), (12,28,1), (14,26,1), (14,26,2), (16,26,2), (18,22,2), (20,20,1)]:
        score, key, u, v, s = max(z for z in peaks if z[-1] in range(lo,hi+1,step))
        out.append(dict(grid=[lo/20, hi/20, step/20], first=key, score=round(score, 6),
                        location=[u,v], scale=s/20))
    return out


if __name__ == "__main__":
    rows = [dict(window=i, **v) for i, rect in enumerate(windows, 1) for v in scan(rect)]
    gt = json.loads((task / "tests/gt.json").read_text())
    grade = runpy.run_path(str(task / "tests/evaluate.py"))["grade"]
    for row in rows:
        k = row["first"]
        row["reward"] = grade(dict(mate=k[0], turn=int(k[1:-1]), third=k[-1]), gt)["reward"]
    print(json.dumps(rows, indent=1))
