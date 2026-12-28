"""Audit the packaged source sample and replay the actual verifier."""
import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SAMPLE = HERE / "sample"
GT = json.loads((ROOT / "tests/gt.json").read_text())
CHECKS = []


def runs(image):
    result = []
    pixels = image.load()
    for x in range(image.width):
        ys = [y for y in range(image.height) if pixels[x, y] < 128]
        if not ys:
            continue
        if result and result[-1][1] == x:
            result[-1][1] += 1
            result[-1][2].extend(ys)
        else:
            result.append([x, x + 1, ys])
    return [[x, end, max(ys) - min(ys) + 1, len(ys)] for x, end, ys in result]


def vowel_order_table():
    """Read the order from Unicode names without using ord(character) % 8."""
    endings = ("A", "U", "I", "AA", "EE", "E", "O")
    rows = []
    for start in range(0x1200, 0x1358, 8):
        chars = [chr(start + i) for i in range(7)]
        names = [unicodedata.name(c, "") for c in chars]
        if not all("SYLLABLE" in name for name in names):
            continue
        stems = names[0].split()[-1][:-1]
        assert all(name.split()[-1] == stems + endings[i] for i, name in enumerate(names))
        rows.append(chars)
    return [
        [series[index] for series in rows]
        for index in range(7)
    ]


def audit_source():
    records = json.loads((SAMPLE / "index.json").read_text())
    assert len(records) == 16
    table = {
        char: str(order + 1)
        for order, series in enumerate(vowel_order_table())
        for char in series
    }
    rebuilt = {"A": [], "B": []}
    retained = 0
    for index, (key, item) in enumerate(records.items()):
        plate, row = ("A", index + 1) if index < 8 else ("B", index - 7)
        name = Path(item["file"]).name
        image_path = SAMPLE / name
        text_name = Path(item["gfile"]).name
        assert name == f"test_rand_{int(key):05}.png"
        assert hashlib.sha256(image_path.read_bytes()).hexdigest() == item["sha256"]
        assert (SAMPLE / text_name).read_text().strip() == item["txt"].strip()
        assert item["csv"].split(",", 1)[0] == name
        assert item["csv"].split(",", 1)[1].strip() == item["txt"].strip()
        image = Image.open(image_path).convert("L")
        assert runs(image) == item["runs"]
        assert len(item["txt"].strip()) == len(item["runs"])
        letters = [c for c in item["txt"].strip() if c != "፡"]
        code = "".join(table[c] for c in letters)
        rebuilt[plate].append(code)
        retained += len(code)
    assert retained == 197 and rebuilt == GT
    for name in ("A.png", "B.png"):
        image = Image.open(ROOT / "environment/assets" / name)
        assert image.size == (1640, 1392) and image.mode == "1"
        assert not image.getexif() and not image.info

if __name__ == '__main__':
    audit_source()
    print('Source audit passed')
