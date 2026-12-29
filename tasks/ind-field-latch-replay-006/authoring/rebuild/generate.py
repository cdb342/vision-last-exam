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


def movie(w, h, fps, sound=None):
    args = [
        os.environ.get("IMAGEIO_FFMPEG_EXE", "ffmpeg"),
        "-nostdin",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-r",
        str(fps),
        "-i",
        "-",
    ]
    args += ["-an"] if not sound else ["-i", str(sound), "-c:a", "aac", "-b:a", "384k"]
    return sp.Popen(
        args
        + [
            "-threads",
            "5",
            "-c:v",
            "libx264",
            "-crf",
            "17",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            "-map_metadata",
            "-1",
            str(A / "log.mp4"),
        ],
        stdin=sp.PIPE,
    )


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


def rend(which, phi, theta, n=520, roll=0, exclude=None):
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
        if i == exclude:
            continue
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
    return Image.fromarray(np.clip(v, 0, 255).astype("u1")), ids, z


def enc(mask):
    return np.flatnonzero(np.diff(np.r_[False, mask.ravel() > 0, False])).tolist()


import wave

root = t
signals = here / "forces.json"
assert (
    sha(signals) == "493a2a342f6352d194052bbb89c6810b4b63651a4c248bf188d7f4c2c27036a2"
)
D = {
    k: np.asarray(v, dtype="float64")
    for k, v in json.loads(signals.read_text()).items()
}
fps = 24
rate = 48000
cycle = 3
N = 16
lanes = "ABCDEF"
rng = np.random.default_rng(11486)
T = np.arange(3400) / rate


def impulse():
    f = rng.uniform(1200, 8300, 38)
    p = rng.uniform(-np.pi, np.pi, (1, 38))
    a = rng.normal(size=(1, 38))
    return (
        (a * np.sin(np.pi * 2 * T[:, None] * f + p)).sum(1)
        / 5
        * np.exp(-T * rng.uniform(68, 100))
        * (1 - np.exp(-T * 4500))
    )


common = np.stack([impulse(), impulse()], axis=1)


def stereo():
    mono = impulse()
    return (
        0.55 * common
        + 0.42 * np.stack([mono, np.roll(mono, rng.integers(5, 47))], axis=1)
        + np.stack([impulse(), impulse()], axis=1) * 0.8
    )


ref = [stereo() for _ in range(12)]
dur = 6 + 3 * N
sound = rng.normal(0, 0.003, (rate * dur, 2))


def strike(i, t, amp, drift=0):
    y = ref[i]
    if drift:
        x = np.arange(len(y))
        y = np.stack([np.interp(x * drift, x, w) for w in y.T], 1)
    n = round(rate * t)
    sound[n : n + len(y)] += amp * 0.058 * y


for k in range(12):
    strike(k, k * 0.5 + 0.20, 1.65)
logs = []
rows = {}
paint = []
for j in range(N):
    stuff = []
    results = ["" for _ in range(4)]
    offsets = rng.permutation([-0.007, 0, 0.009, 0.018, 0.024, 0.035])
    masks = rng.permutation([1, 1, 1, 0, 0, 0])
    for i, key in enumerate(lanes):
        k = int(
            rng.choice(
                [6, 13, 14, 15, 17, 18, 19, 20, 21, 22, 28, 35, 40, 46, 49, 51, 52]
            )
        )
        v = D["signal_" + str(k)]
        b = int(np.argmax(np.maximum.accumulate(v) - v))
        a = int(np.argmax(v[: b + 1]))
        mid = (a + b) / 2 / (len(v) - 1)
        t = 1.12 + offsets[i] + 0.062 * rng.integers(-2, 3)
        pos = t - 1.65 * mid
        proof = bool(rng.random() < 0.57)
        detent = bool(masks[i])
        t = float(t + rng.uniform(-0.009, 0.009))
        valid = bool(rng.random() < 0.73)
        if not valid:
            t += rng.choice([0.165, -0.165])
        other = pos + 1.65 * mid + rng.choice([0.247, -0.239])
        for ev, typ in [(t, detent), (other, not detent)]:
            strike(
                2 * i + int(not typ),
                6 + 3 * j + ev,
                rng.uniform(0.54, 1.3),
                rng.choice([0.979, 0.992, 1.0, 1.012, 1.021]),
            )
        logs.append([j + 1, key, k, pos, t, other, detent, proof])
        group = (
            0
            if detent and valid and proof
            else 1
            if detent and valid
            else 2
            if valid
            else 3
        )
        results[group] += key
        stuff.append((v, pos, proof))
    rows[str(j + 1)] = [x or "-" for x in results]
    paint.append(stuff)
wav = root / "force.wav"
with wave.open(str(wav), "wb") as w:
    w.setparams((2, 2, rate, 0, "NONE", "NONE"))
    w.writeframes((sound * 31000).clip(-32000, 32000).astype("<i2").tobytes())
p = movie(1260, 834, fps, wav)
for i in range(12):
    im, d = canvas(
        1260, 834, "ACOUSTIC SETUP    /    IN PLACE SINGLE STRIKE REFERENCES"
    )
    text(d, 630, 308, "PRESS    " + lanes[i // 2], 80, ink, "mm")
    text(d, 630, 500, ["DETENT", "TOOL STOP"][i % 2], 54, teal, "mm")
    p.stdin.write(im.tobytes() * 12)
motor = [2, 8, 15, 16, 17, 18]
rig = sorted(set(range(19)) - set(motor))
seats = {}
poses = {}
chart = Image.new("RGB", (1800, 1200))
for n in range(6):
    im, m, z = rend(range(19), 60 * n, 23 * (-1) ** n, 600)
    c = ImageDraw.Draw(im)
    for lab, idx in zip(lanes, motor):
        dist = cv2.distanceTransform((m == idx + 1).astype("u1"), 2, 5)
        if dist.max() < 7:
            continue
        y, x = map(int, np.unravel_index(dist.argmax(), m.shape))
        c.ellipse((x - 10, y - 10, x + 10, y + 10), fill=red, outline="white")
        text(c, x, y - 1, lab, 16, "white", "mm")
    chart.paste(im, (600 * (n % 3), 600 * (n // 3)))
chart.save(A / "mounts.png")
for j, stuff in enumerate(paint):
    im, d = canvas(
        1260,
        834,
        f"RETAINING RING   /   PRESS CYCLE    {j + 1}          +          AXIAL FORCE                                           s",
    )
    for i, (v, pos, proof) in enumerate(stuff):
        x = 70 + 620 * (i % 2)
        y = 283 + 245 * (i // 2)
        text(d, x - 33, y - 100, lanes[i], 26, teal, "mm")
        for k in range(16):
            xx = x + k * 34
            d.line((xx, y, xx, y - 202), light if k % 5 else "#899da7")
            if k % 5 == 0:
                text(d, xx, y + 14, k / 5, 15, grey, "mm")
        for k in range(7):
            d.line((x, y - 31 * k, x + 510, y - 31 * k), light, 1)
        d.line(
            [
                (x + round((pos + 1.65 * u / (len(v) - 1)) * 170), y - round(vv * 6.2))
                for u, vv in enumerate(v)
            ],
            ink,
            2,
        )

    for fr in range(61):
        f = im.copy()
        d = ImageDraw.Draw(f)
        for i, (v, pos, proof) in enumerate(stuff):
            x = 70 + 620 * (i % 2)
            y = 283 + 245 * (i // 2)
            xx = x + round(170 * fr / 24)
            d.line((xx, y - 158, xx, y), red, 1)
        p.stdin.write(f.tobytes())
    present = [motor[i] for i, (_, _, yes) in enumerate(stuff) if yes]
    im, d = canvas(1260, 834, "PULL CHECK      /     CYCLE   " + str(j + 1))
    for attempt in range(90):
        a = rng.uniform(0, 360)
        e = rng.uniform(-43, 43)
        poses[j + 1] = [
            (a, e, 610, rng.uniform(-180, 180)),
            (a + rng.uniform(140, 208), -e, 610, rng.uniform(-180, 180)),
        ]
        views = [rend(sorted(rig + present), *ang) for ang in poses[j + 1]]
        arr = []
        for idx in present:
            dist = [
                cv2.distanceTransform((z[1] == idx + 1).astype("u1"), 2, 0)
                for z in views
            ]
            vmax = max(w.max() for w in dist)
            if vmax < 10:
                break
            v, y, x = map(int, np.unravel_index(np.argmax(dist), (2, 610, 610)))
            arr.append((v + 1, x, y, [enc(w > 4) for w in dist]))
        if len(arr) == len(present):
            break
    else:
        raise ValueError(j, present)
    # Hold the projection fixed when removing B for an author-side control.
    if j in (2, 3):
        assert motor[1] in present
        for cam, (pic, ids, _) in enumerate(views, 1):
            stem = root / f"cycle-{j + 1}-cam-{cam}"
            empty, _, _ = rend(
                sorted(rig + present), *poses[j + 1][cam - 1], exclude=motor[1]
            )
            mask = ids == motor[1] + 1
            assert np.array_equal(np.asarray(pic)[~mask], np.asarray(empty)[~mask])
            pic.save(str(stem) + "-held.png")
            empty.save(str(stem) + "-empty.png")
            Image.fromarray(mask.astype("uint8") * 255).save(str(stem) + "-mask.png")
    for i, (pic, _, _) in enumerate(views):
        im.paste(pic, (10 + 630 * i, 140))
        text(d, 20 + 630 * i, 103, "CAM " + str(i + 1), 22)
        d.rectangle((9 + 630 * i, 139, 620 + 630 * i, 750), outline=grey)
    key = str(j + 1)
    seats[key] = {}
    for idx, (cam, x, y, ms) in zip(present, arr):
        k = lanes[motor.index(idx)]
        rows[key].append(f"{k}:{cam},{x},{y}")
        seats[key][k] = ms
    if not present:
        rows[key].append("-")
    p.stdin.write(im.tobytes() * 11)
    print(j + 1, rows[key], flush=True)
p.stdin.close()
assert not p.wait()
(A.parents[1] / "authoring/poses.json").write_text(json.dumps(poses))
(A.parents[1] / "authoring/ledger.json").write_text(json.dumps(logs))

wav.unlink()
(root / "tests/gt.json").write_text(
    json.dumps(dict(rows=rows, tol=0, seats=seats), separators=(",", ":")) + "\n"
)
expected = json.loads((here / "expected.json").read_text())
for k, v in expected.items():
    print(k, sha(root / k), sha(root / k) == v)
if any(sha(root / k) != v for k, v in expected.items()):
    raise SystemExit("Mismatch. Inspect the package versions, encoder and platform.")
