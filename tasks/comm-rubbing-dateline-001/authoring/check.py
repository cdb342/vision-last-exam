"""Recheck plate hashes, alignment and scores with Python, NumPy and OpenCV."""
import hashlib
import itertools
import json
import math
import runpy
from pathlib import Path

import cv2
import numpy as np

root = Path(__file__).resolve().parents[1]
records = root / "authoring"
assets = root / "environment/assets"
plates = json.loads((records / "plates.json").read_text())
for name, plate in plates.items():
    assert hashlib.sha256((assets / name).read_bytes()).hexdigest() == plate["inputSHA256"]


def features(name):
    image = cv2.imread(str(assets / name), cv2.IMREAD_GRAYSCALE)
    detector = cv2.SIFT_create(nfeatures=2600, contrastThreshold=0.018)
    return detector.detectAndCompute(image, None)


source, left = features("B.png")
target, right = features("A.png")
matches = cv2.BFMatcher(cv2.NORM_L2, crossCheck=True).match(left, right)
a = np.float32([source[m.queryIdx].pt for m in matches])
b = np.float32([target[m.trainIdx].pt for m in matches])
matrix, keep = cv2.estimateAffinePartial2D(a, b, ransacReprojThreshold=3, maxIters=5500)
angle = math.degrees(math.atan2(matrix[1, 0], matrix[0, 0])) % 360
locations = np.unique(np.round(b[keep.ravel() == 1]), axis=0)
print(f"{len(locations)} distinct inlier locations, clockwise angle {angle:.2f} degrees")
gt = json.loads((root / "tests/gt.json").read_text())
assert round(angle / 90) * 90 % 360 == gt["turn"]

grade = runpy.run_path(str(root / "tests/evaluate.py"))["grade"]
days = ["甲乙丙丁戊己庚辛壬癸"[i % 10] + "子丑寅卯辰巳午未申酉戌亥"[i % 12] for i in range(60)]
options = [dict(day=d, turn=r) for d, r in itertools.product(days, range(0, 360, 90))]
assert [x for x in options if grade(x, gt)["reward"]] == [gt]
for run in json.loads((records / "trials.json").read_text()):
    assert grade(run["result"], gt) == run["verdict"]
    assert hashlib.sha256((root / "instruction.md").read_bytes()).hexdigest() == run["prompt_sha256"]
print("One accepted pair among 240 candidates. Three archived scores reproduced.")
