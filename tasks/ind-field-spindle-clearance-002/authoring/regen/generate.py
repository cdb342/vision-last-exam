"""Rebuild into a new directory, without reading the released labels or media."""

from pathlib import Path as P
import ctypes as c, hashlib, json, lzma, os, subprocess as sp, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

if len(sys.argv) != 3:
    raise SystemExit("python generate.py NEW_OUTPUT_DIR IBMPlexSans.ttf")
here = P(__file__).resolve().parent
font = P(sys.argv[2]).resolve()


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


assert sha(font) == "3b031aa4216174205bd8471f88a49b91f093169e9e87bd5262242bc5967fe2e3"
source = here / "solids.xz"
assert sha(source) == "e4a02ee4986d6b49848b52a4e8be6761ca8788cfacc605df6e626e79f6792eed"
t = P(sys.argv[1]).resolve()
t.mkdir(parents=True, exist_ok=False)
A = t / "environment/assets"
for folder in (A, t / "authoring", t / "tests"):
    folder.mkdir(parents=True)
lib = t / "render.so"
sp.run(
    ["gcc", "-O3", "-shared", "-fPIC", str(here / "draw.c"), "-lm", "-o", str(lib)],
    check=True,
)
data = []
with lzma.open(source) as stream:
    for i in range(19):
        v = np.load(stream, allow_pickle=False)
        f = np.load(stream, allow_pickle=False)
        data.append(v[f])
ink = "#18334a"
light = "#d4dfe5"
red = "#bf4529"
teal = "#007d79"
grey = "#506779"


def text(d, x, y, s, n=22, c=ink, a="lm"):
    d.text((x, y), str(s), font=ImageFont.truetype(str(font), n), fill=c, anchor=a)


def canvas(w, h, title):
    im = Image.new("RGB", (w, h), "#fafafa")
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 58), fill=ink)
    text(d, 24, 28, title, 26, "white")
    return im, d


draw = c.CDLL(str(lib)).render
draw.argtypes = [
    c.c_int,
    c.c_void_p,
    c.c_int,
    c.c_void_p,
    c.c_void_p,
    c.c_void_p,
    c.c_int,
]
draw.restype = None


def rend(which, phi, theta, n=520, roll=0):
    a, b = np.deg2rad([phi, theta])
    u = np.array([np.cos(a), np.sin(a), 0])
    r = np.array([np.sin(a) * np.cos(b), -np.cos(a) * np.cos(b), np.sin(b)])
    W = np.deg2rad(roll)
    R = np.array(
        [[np.cos(W), -np.sin(W), 0], [np.sin(W), np.cos(W), 0], [0, 0, 1]]
    ) @ np.stack([u, np.cross(r, u), r])
    V = np.concatenate([data[i] for i in which]).reshape(-1, 3) @ R.T
    l, h = V.min(0), V.max(0)
    sc = 0.95 * n / (h - l)[:2].max()
    z = np.full((n, n), -1e5, np.float32)
    ids = np.zeros_like(z, "u1")
    L = np.zeros_like(z)
    for i in which:
        tr = np.ascontiguousarray((data[i] @ R.T - (l + h) / 2) * sc + n / 2, dtype="d")
        draw(
            len(tr),
            tr.ctypes.data,
            n,
            z.ctypes.data,
            ids.ctypes.data,
            L.ctypes.data,
            i + 1,
        )
    v = L[:, :, None] * np.array([205, 215, 223])
    v[ids == 0] = [250, 250, 250]
    if marking:
        for j, idx in enumerate([15, 16, 17]):
            v[ids == idx + 1] = L[ids == idx + 1, None] * np.array(
                [[255, 97, 64], [0, 207, 190], [124, 113, 254]][j]
            )
    return Image.fromarray(np.clip(v, 0, 255).astype("u1")), ids, z


marking = False
m = dict(zip("ABCDEFGHJKL", [10, 2, 13, 4, 14, 9, 1, 12, 15, 16, 17]))
other = set(range(19)) - set(m.values())
requires = {"A": "F", "B": "G", "C": "H", "D": "B", "E": "C", "H": "A"}


def kit():
    ref = Image.new("RGB", (1500, 1080))
    for j, ang in enumerate(
        [(20, 25), (194, -17), (112, 26), (295, 33), (52, -36), (241, 51)]
    ):
        im, ids, z = rend(range(19), *ang, 500)
        d = ImageDraw.Draw(im)
        for k, i in list(m.items())[:8]:
            dt = cv2.distanceTransform((ids == i + 1).astype("uint8"), 2, 5)
            if dt.max() < 7:
                continue
            y, x = map(int, np.unravel_index(dt.argmax(), dt.shape))
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=red, outline="white")
            text(d, x, y - 1, k, 15, "white", "mm")
        ref.paste(im, (j % 3 * 500, j // 3 * 540 + 12))
    ref.save(A / "index.png")
    sheet = Image.new("RGB", (1440, 960), "#fafafa")
    d = ImageDraw.Draw(sheet)
    for j, (k, i) in enumerate(list(m.items())[:8]):
        x = j % 4 * 360
        y = (j // 4) * 478
        for a, ang in enumerate([(12, 30), (185, -25)]):
            im, _, _ = rend([i], *ang, 223)
            sheet.paste(im, (x + 69, y + 14 + 227 * a))
        text(d, x + 20, y + 36, k, 34, teal)
        d.line((x + 1, y, x + 1, y + 465), light, 2)
    sheet.save(A / "kit.png")


def enc(mask):
    return np.flatnonzero(np.diff(np.r_[False, mask.ravel() > 0, False])).tolist()


def disk(r):
    a = np.arange(-r, r + 1)
    return (a[:, None] ** 2 + a[None, :] ** 2 <= r * r).astype("u1")


def erode(mask, r):
    return cv2.erode(mask.astype("u1"), disk(r)).astype(bool)


kit()
rng = np.random.default_rng(6161)
rows = {}
paths = {}
audit = {}
w = 672


def fit(mask, n):
    h = (
        cv2.erode(
            mask.astype("u1"),
            np.ones((1, n + 1), "u1"),
            anchor=(0, 0),
            borderType=0,
            borderValue=0,
        )
        > 0
    )
    vert = (
        cv2.erode(
            mask.astype("u1"),
            np.ones((n + 1, 1), "u1"),
            anchor=(0, 0),
            borderType=0,
            borderValue=0,
        )
        > 0
    )
    for dx in [-1, 1]:
        for dy in [-1, 1]:
            yy, xx = np.where(
                (h if dx == 1 else np.roll(h, n, axis=1))
                & (vert if dy == 1 else np.roll(vert, n, axis=0))
            )
            if len(xx):
                return [int(xx[0]), int(yy[0]), dx, dy]


def best(mask):
    a, b = 0, 190
    while a + 1 < b:
        n = (a + b) // 2
        if fit(mask, n):
            a = n
        else:
            b = n
    return a, fit(mask, a)


orders = []
for j in range(1, 10):
    ang = [
        float(rng.uniform(-180, 180)),
        float(rng.uniform(-60, 60)),
        w,
        float(rng.uniform(-180, 180)),
    ]
    im, ids, z = rend(range(19), *ang)
    Z = np.where(ids > 0, np.rint(z), 0).astype("uint16")
    im.save(A / f"pose{j}.png")
    Image.fromarray(Z).save(A / f"z{j}.png")
    safe = (cv2.dilate(Z, disk(15)).astype(int) - Z <= 17) & (
        cv2.dilate(Z, disk(43)).astype(int) - Z <= 52
    )
    strong = (cv2.dilate(Z, disk(18)).astype(int) - Z <= 13) & (
        cv2.dilate(Z, disk(47)).astype(int) - Z <= 45
    )
    audit[j] = [ang, {}]
    for label, i in list(m.items())[:8]:
        name = str(j) + label
        mask = ids == i + 1
        n, r = best(strong & erode(mask, 7))
        if n < 15:
            continue
        l = int(n * 0.8)
        x, y, dx, dy = r
        rows[name] = [x, y, x + dx * l, y, x, y + dy * l]
        orders.append(f"{name}  {l}")
        paths[name] = [l, enc(safe & erode(mask, 4))]
        audit[j][1][label] = [enc(mask), n]
print("orders", len(rows))
assert len(rows) >= 34
(t / "authoring/ownership.json").write_text(json.dumps(audit))

gt = dict(rows=rows, tol=0, paths=paths)
(t / "tests/gt.json").write_text(json.dumps(gt, separators=(",", ":")) + "\n")
print("Generated", len(gt["rows"]), "rows")
expected = json.loads((here / "expected.json").read_text())
for path, digest in expected.items():
    actual = sha(t / path)
    print(path, actual, actual == digest, flush=True)
    if actual != digest:
        print("Expected", digest)
if any(sha(t / path) != digest for path, digest in expected.items()):
    raise SystemExit("Hash mismatch. Check the toolchain and encoder.")
