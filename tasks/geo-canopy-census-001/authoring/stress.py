"""Check original and selected crown boxes independently, in integer pixels."""

import json, itertools, sys, hashlib
from fractions import Fraction
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "tests"))
from judge import judge, qualifies, score

base = root / "authoring/original.json"
assert (
    hashlib.sha256(base.read_bytes()).hexdigest()
    == "4322613bac0dbbc6e12d7d781007e044fff8d9a16b6302eb63a07d24a8959120"
)
old = json.loads(base.read_text())
new = json.loads((root / "tests/gt.json").read_text())
seeds = json.loads((root / "environment/assets/seeds.json").read_text())


def pixels(a):
    l, t, r, b = a
    return set(itertools.product(range(l, r), range(t, b)))


def bounds(p):
    xs, ys = zip(*p)
    return [min(xs), min(ys), max(xs) + 1, max(ys) + 1]


def size(a):
    l, t, r, b = a
    return (r - l) * (b - t)


def overlap(a, b):
    l, t, r, d = a
    x, y, u, v = b
    inter = max(0, min(r, u) - max(x, l)) * max(0, min(d, v) - max(y, t))
    return Fraction(inter, size(a) + size(b) - inter)


def variants(a):
    for delta in itertools.product(range(-2, 3), repeat=4):
        b = [x + y for x, y in zip(a, delta)]
        if min(b) >= 0 and max(b) <= 400 and b[0] < b[2] and b[1] < b[3]:
            yield b


results = {}
ablate = {}
summaries = {}
for k, full in old.items():
    masks = [pixels(a) for a in full]
    rows = []
    trimmed = []
    keep = []
    for i, a in enumerate(full):
        l, t, r, b = a
        w = r - l
        h = b - t
        worst = Fraction(max(0, w - 4) * max(0, h - 4), w * h)
        count = passes = 0
        obs = Fraction(1)
        for box in variants(a):
            count += 1
            ratio = overlap(a, box)
            assert qualifies(a, box) == (ratio >= Fraction(2, 5))
            passes += qualifies(a, box)
            obs = min(obs, ratio)
        assert obs == worst
        ink = masks[i]
        others = set().union(*(ink & m for j, m in enumerate(masks) if j != i))
        trim = bounds(ink - others)
        if passes == count:
            keep.append(a)
            trimmed.append(trim)
        rows.append(
            dict(
                id=f"{k}{i + 1}",
                box=a,
                keep=passes == count,
                small=min(w, h) <= 15,
                overlapping=bool(others),
                shared_pixels=len(others),
                worst=str(worst),
                tested=count,
                passed=passes,
                trimmed=trim,
                trim_iou=str(overlap(a, trim)),
            )
        )
    assert keep == new[k]
    assert seeds[k] == [[(l + r + 1) // 2, (t + b + 1) // 2] for l, t, r, b in keep]
    results[k] = rows
    ablate[k] = trimmed
    assert all(qualifies(a, b) for a, b in zip(keep, trimmed))

    def squares(d):
        return [
            [
                max(0, x - d // 2),
                max(0, y - d // 2),
                min(400, x + d - d // 2),
                min(400, y + d - d // 2),
            ]
            for x, y in seeds[k]
        ]

    best = max((score(squares(d), keep), d) for d in range(2, 101))
    summaries[k] = {"best_seed_square_matches": best[0], "side": best[1]}
for subset in ["all", "small", "overlapping", "both"]:
    rs = [
        r
        for rows in results.values()
        for r in rows
        if subset == "all"
        or (r["small"] and r["overlapping"] if subset == "both" else r[subset])
    ]
    selected = [r for r in rs if r["keep"]]
    summaries[subset] = dict(
        original=len(rs),
        retained=len(selected),
        tested=sum(r["tested"] for r in selected),
        min_iou=str(min(Fraction(r["worst"]) for r in selected)),
        min_trim=str(min(Fraction(r["trim_iou"]) for r in selected)),
    )
# Completely cede a shared strip to each neighbor, one neighbor at a time.
splits = []
for k, full in old.items():
    for a, b in itertools.permutations(full, 2):
        if a not in new[k] or not overlap(a, b):
            continue
        l, t, r, d = a
        x, y, u, v = b
        options = [[u, t, r, d], [l, t, x, d], [l, v, r, d], [l, t, r, y]]
        cut = max((z for z in options if z[0] < z[2] and z[1] < z[3]), key=size)
        assert overlap(cut, b) == 0 and qualifies(a, cut)
        splits.append(overlap(cut, a))
summaries["neighbor_cut"] = {"ordered_pairs": len(splits), "min_iou": str(min(splits))}
assert judge(ablate, new)
for delta in itertools.product(range(-2, 3), repeat=4):
    shifted = {
        k: [[max(0, min(400, x + y)) for x, y in zip(b, delta)] for b in boxes]
        for k, boxes in new.items()
    }
    assert judge(shifted, new)
assert qualifies([0, 0, 10, 10], [0, 0, 4, 10]) and not qualifies(
    [0, 0, 10, 10], [0, 0, 3, 10]
)
print(json.dumps({"summary": summaries, "boxes": results}, indent=2))
