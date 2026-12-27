"""Rebuild from extracted ImageGrains CT images and masks. See README.md."""
from pathlib import Path
import hashlib
import json
import random
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw


def regularize(labels):
    """Fill enclosed one- and two-pixel background components with a sole owner."""
    out = labels.copy()
    _, cc, stats, _ = cv2.connectedComponentsWithStats(
        (labels == 0).astype('uint8'), connectivity=4)
    for j, (x, y, w, h, area) in enumerate(stats[1:], 1):
        if area > 2 or x == 0 or y == 0 or x + w == 224 or y + h == 224:
            continue
        component = cc == j
        ring = cv2.dilate(component.astype('uint8'), cv2.getStructuringElement(
            cv2.MORPH_CROSS, (3, 3))).astype(bool) & ~component
        owners = np.unique(labels[ring])
        if len(owners) == 1 and owners[0] > 0:
            out[component] = owners[0]
    return out


def outline(region):
    curves, _ = cv2.findContours(region.astype('uint8'), cv2.RETR_EXTERNAL,
                                cv2.CHAIN_APPROX_SIMPLE)
    if len(curves) != 1:
        return None
    points = curves[0].reshape(-1, 2).tolist()
    if not 3 <= len(points) <= 300:
        return None
    canvas = Image.new('1', (224, 224))
    ImageDraw.Draw(canvas).polygon(list(map(tuple, points)), fill=1)
    return points if np.array_equal(np.asarray(canvas), region) else None


def neighbor(region, labels):
    areas = np.bincount(labels.ravel())
    inter = np.bincount(labels[region], minlength=len(areas))
    union = region.sum() + areas - inter
    best = 1 + np.argmax(inter[1:] / union[1:])
    if 100 * inter[best] < 46 * union[best]:
        return None
    if np.sum(100 * inter[1:] > 13 * union[1:]) != 1:
        return None
    if 100 * inter[best] <= 59 * areas[best]:
        return None
    return int(best)


def build(source, dest):
    photos, planes = [], []
    dest.mkdir(exist_ok=True)
    hashes = json.loads(Path(__file__).with_name('source.json').read_text())
    for name, index in zip('ABCX', [11, 13, 15, 56]):
        key = f'{index:04}_1'
        files = []
        for tail in ('.jpg', '_mask.tif'):
            f, = source.rglob('*' + key + tail)
            files.append(f)
        assert [hashlib.sha256(f.read_bytes()).hexdigest() for f in files] == hashes[key]
        image = Image.open(files[0]).convert('L')
        image.save(dest / (name + '.png'))
        photos.append(np.asarray(image))
        raw = np.asarray(Image.open(files[1])).astype(int)
        plane = regularize(raw) if name != 'X' else raw
        print(name, 'pixels filled', np.argwhere(raw != plane).tolist())
        planes.append(plane)

    border = cv2.dilate(planes[3].astype('float32'), np.ones((3, 3), 'uint8')) != planes[3]
    example = np.repeat(photos[3][:, :, None], 3, axis=2)
    example[border] = (255, 15, 90)
    Image.fromarray(example).save(dest / 'outlines.png')

    records = []
    for i in np.unique(planes[1])[1:]:
        b = planes[1] == i
        y, x = np.nonzero(b)
        if not all(12 * len(v) <= v.sum() <= 211 * len(v) for v in (x, y)):
            continue
        ids = [neighbor(b, planes[0]), int(i), neighbor(b, planes[2])]
        if None in ids:
            continue
        regions = [plane == label for plane, label in zip(planes, ids)]
        if any(r.sum() < 68 or photo[r].sum() <= 176 * r.sum()
               or r[2:222, 2:222].sum() != r.sum() for photo, r in zip(photos, regions)):
            continue
        polygons = list(map(outline, regions))
        if all(polygons):
            center = [int(v.mean() + .5) for v in (x, y)]
            records.append((ids, center, polygons))
    assert len(records) == 44
    random.Random(5937).shuffle(records)
    from collections import Counter
    ids, centers, polygons = zip(*records)
    counts = Counter((x // 12, y // 12) for x, y in centers)
    zones = [[x, y, count] for (x, y), count in sorted(counts.items())]
    for file, column in [('ids', ids), ('zones', zones), ('gt', polygons)]:
        (dest / (file + '.json')).write_text(json.dumps(column) + '\n')


if __name__ == '__main__':
    build(Path(sys.argv[1]), Path(sys.argv[2]))
