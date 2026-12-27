"""Use the same matching in all three slices, with exact integer IoU tests."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.optimize import linear_sum_assignment


def raster(vertices):
    if type(vertices) is not list or not 3 <= len(vertices) <= 300:
        return None
    for pair in vertices:
        if (type(pair) is not list or len(pair) != 2
                or any(type(i) is not int or not 0 <= i < 224 for i in pair)):
            return None
    image = Image.new("1", (224, 224))
    ImageDraw.Draw(image).polygon(list(map(tuple, vertices)), fill=1)
    return np.asarray(image, dtype=bool)


def qualifies(a, b):
    return 20 * np.count_nonzero(a & b) >= 11 * np.count_nonzero(a | b)


def count(answer, gt):
    if type(answer) is not list or len(answer) != len(gt):
        return -1
    if any(type(row) is not list or len(row) != 3 for row in answer):
        return -1
    good = np.ones((len(answer), len(gt)), dtype=bool)
    for j in (1, 0, 2):
        targets = [raster(row[j]) for row in gt]
        seen = set()
        for i, row in enumerate(answer):
            a = raster(row[j])
            if a is None:
                return -1
            key = np.packbits(a).tobytes()
            if key in seen:
                return -1
            seen.add(key)
            for k in np.flatnonzero(good[i]):
                good[i, k] = qualifies(a, targets[k])
    return int(good[linear_sum_assignment(~good)].sum())


def judge(answer, gt):
    return count(answer, gt) == len(gt)
