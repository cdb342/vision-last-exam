"""Optional shape diagnostic. Run from task root with Pillow."""

from PIL import Image, ImageOps
import json
from pathlib import Path
from collections import Counter

sample = Path(__file__).resolve().parent / "sample"
records = json.loads((sample / "index.json").read_text())
glyph = {}
for i, r in enumerate(records.values()):
    key = "AB"[i // 8] + str(i % 8 + 1)
    page = Image.open(sample / Path(r["file"]).name).convert("L")
    n = 0
    for c, (x, X, *_) in zip(r["txt"].strip(), r["runs"]):
        if c == "፡":
            continue
        n += 1
        crop = ImageOps.invert(page.crop((x, 0, X, page.height)))
        comps = []
        left = {
            (j % crop.width, j // crop.width)
            for j, v in enumerate(crop.tobytes())
            if v >= 128
        }
        while left:
            queue = [left.pop()]
            part = set()
            while queue:
                u, v = queue.pop()
                part.add((u, v))
                fresh = left & {
                    (u + dx, v + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                }
                queue.extend(fresh)
                left -= fresh
            comps.append(part)
        for part in comps:
            if len(part) <= 5:
                for point in part:
                    crop.putpixel(point, 0)
        mask = crop.crop(crop.getbbox()).resize((48, 48), Image.Resampling.NEAREST)
        glyph[f"{key}.{n}"] = (c, {j for j, v in enumerate(mask.tobytes()) if v >= 128})


def iou(a, b):
    return len(a & b) / len(a | b)


def order(c):
    return ord(c) % 8 + 1


score = Counter()
for k, (c, a) in glyph.items():
    peers = [(iou(a, b), j, v) for j, (v, b) in glyph.items() if j != k]
    same = [q for q in peers if q[2] == c]
    other = [q for q in peers if order(q[2]) != order(c)]
    if not same:
        continue
    hit = max(same)
    miss = max(other)
    score["total"] += 1
    score["nearer"] += miss[0] > hit[0]
    if k in ("A2.13", "B7.2"):
        print(k, c, hit, miss)
print(score)
