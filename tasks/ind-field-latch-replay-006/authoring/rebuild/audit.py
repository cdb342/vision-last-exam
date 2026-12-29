"""Run with the submitted task directory. Check event timing and decoded camera evidence."""

from pathlib import Path
import json, sys, math, hashlib
import cv2, numpy as np

here = Path(__file__).resolve().parent
t = Path(sys.argv[1]).resolve()


def load(f):
    return json.loads(f.read_text())


gt = load(t / "tests/gt.json")
archive = t / "authoring/astra-xhigh"
answers = {
    a[0]: a[1:]
    for a in (
        line.split()
        for line in (archive / "answer.txt").read_text().splitlines()
        if line.strip()
    )
}
sys.path.insert(0, str(t / "tests"))
from evaluate import accept

D = load(here / "forces.json")


def category(sets, lane):
    return next(
        typ
        for typ, group in zip(["detent", "detent", "stop", "miss"], sets[:4])
        if lane in group
    )


ledger = load(t / "authoring/ledger.json")
assert len(set((j, k) for j, k, *_ in ledger)) == len(ledger) == 96
margin = []
for j, k, i, pos, p, q, primary, held in ledger:
    v = np.array(D["signal_" + str(i)])
    # Independent suffix minimum formulation of the ordered force drop.
    m = np.minimum.accumulate(v[::-1])[::-1]
    u = np.argmax(v - m)
    w = u + np.argmin(v[u:])
    mid = pos + 1.65 * (u + w) / (2 * (len(v) - 1))
    delta = [abs(p - mid), abs(q - mid)]
    margin.extend(abs(x - 0.060) for x in delta)
    assert max(delta) > 0.060
    hit = (
        ("detent" if primary else "stop")
        if delta[0] <= 0.060
        else ("stop" if primary else "detent")
        if delta[1] <= 0.060
        else "miss"
    )
    row = gt["rows"][str(j)]
    assert category(answers[str(j)], k) == category(row, k) == hit
    assert held == (k in gt["seats"][str(j)])
    assert (
        k in row[0 if held else 1]
        if hit == "detent"
        else k in row[2 if hit == "stop" else 3]
    )
    if k == "B" and j in [3, 4]:
        print(
            j,
            k,
            hit,
            "held",
            held,
            "mid / detent / stop (ms)",
            *[round(1000 * x, 2) for x in [mid, *([p, q] if primary else [q, p])]],
        )
print(
    "Correct timing classes",
    len(ledger),
    "minimum margin (ms)",
    round(min(margin) * 1000, 3),
)
print("Failed cycles", [k for k, v in answers.items() if not accept(k, v, gt)])
cap = cv2.VideoCapture(str(t / "environment/assets/log.mp4"))
assert cap.get(cv2.CAP_PROP_FPS) == 24
for j in (3, 4):
    first = 144 + 72 * (j - 1) + 61
    cap.set(cv2.CAP_PROP_POS_FRAMES, first)
    frames = []
    for _ in range(11):
        ok, frame = cap.read()
        assert ok
        frames.append(frame)
    for cam in [1, 2]:

        def image(name):
            return cv2.imread(str(here / f"cycle-{j}-cam-{cam}-{name}.png"))

        mask = image("mask")[:, :, 0] > 0
        a, b = image("held"), image("empty")
        assert np.array_equal(a[~mask], b[~mask])
        x0 = 10 + 630 * (cam - 1)
        rgb = np.stack([f[140:750, x0 : x0 + 610] for f in frames])
        # Independent integer-disk intersection against the visible B silhouette.
        safe = np.ones_like(mask)
        pad = np.pad(mask, 4)
        for dx in range(-4, 5):
            for dy in range(-4, 5):
                if dx * dx + dy * dy <= 16:
                    safe &= pad[4 + dy : 614 + dy, 4 + dx : 614 + dx]
        ends = gt["seats"][str(j)]["B"][cam - 1]
        assert (
            np.flatnonzero(np.diff(np.r_[False, safe.ravel(), False])).tolist() == ends
        )
        print(
            j,
            cam,
            "frames",
            first,
            first + 10,
            "visible",
            int(mask.sum()),
            "legal",
            int(safe.sum()),
            "changed",
            int((a != b).any(2).sum()),
        )
        if mask.any():
            x, y, w, h = cv2.boundingRect(mask.astype("uint8"))
            losses = [
                np.abs(rgb[:, mask].astype(np.int16) - im[mask]).mean((1, 2))
                for im in [a, b]
            ]
            print(
                "bbox x y w h",
                x,
                y,
                w,
                h,
                "MAE range (held, empty)",
                [(round(float(z.min()), 2), round(float(z.max()), 2)) for z in losses],
            )
        else:
            assert np.array_equal(a, b)
    fix = answers[str(j)] + [next(z for z in gt["rows"][str(j)] if z.startswith("B:"))]
    assert accept(str(j), fix, gt)
cap.release()
