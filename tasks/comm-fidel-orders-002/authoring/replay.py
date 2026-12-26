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


def check(name, obj=None, expected=0, raw=None):
    with tempfile.TemporaryDirectory() as tmp:
        answer = Path(tmp) / "answer.json"
        if raw is not None:
            answer.write_bytes(raw)
        elif obj is not None:
            answer.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
        subprocess.run(
            [sys.executable, "-B", str(ROOT / "tests/evaluate.py"), str(answer), tmp],
            check=True,
        )
        report = json.loads((Path(tmp) / "report.json").read_text())
        reward = int((Path(tmp) / "reward.txt").read_text())
        assert report["reward"] == reward == expected, (name, report)
        CHECKS.append(name)


def edit_distance(a, b):
    previous = list(range(len(b) + 1))
    for i, left in enumerate(a, 1):
        current = [i]
        for j, right in enumerate(b, 1):
            current.append(min(current[-1] + 1, previous[j] + 1, previous[j - 1] + int(left != right)))
        previous = current
    return previous[-1]


def audit_source():
    records = json.loads((SAMPLE / "index.json").read_text())
    assert len(records) == 16
    omitted = {
        "A3": {6}, "A4": {6, 12, 14}, "A5": {11}, "A7": {4, 5},
        "B1": {4, 11}, "B2": {3, 13}, "B3": {1, 12, 13}, "B5": {12}, "B8": {6, 12},
    }
    assert sum(map(len, omitted.values())) == 17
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
        skip = omitted.get(f"{plate}{row}", set())
        kept = [c for pos, c in enumerate(letters, 1) if pos not in skip]
        code = "".join(table[c] for c in kept)
        rebuilt[plate].append(code)
        retained += len(code)
    assert retained == 199 and rebuilt == GT
    for name in ("A.png", "B.png"):
        image = Image.open(ROOT / "environment/assets" / name)
        assert image.size == (1640, 1392) and image.mode == "1"
        assert not image.getexif() and not image.info


def main():
    audit_source()
    check("reference", GT, 1)
    check("reordered keys", {"B": GT["B"], "A": GT["A"]}, 1)
    check("missing", None)
    check("empty", {})
    check("duplicate", raw=b'{"A":1,' + json.dumps(GT).encode()[1:])
    check("encoding", raw=bytes([255]))
    check("size", raw=json.dumps(GT).encode() + b" " * 1048576)
    check("nonfinite", copy.deepcopy(dict(GT, A=[float("nan")] + GT["A"][1:])))
    check("extra key", dict(GT, extra=0))
    check("missing key", {"A": GT["A"]})
    check("short list", dict(GT, A=GT["A"][:-1]))
    for tag, value in [
        ("empty string", ""), ("non digit zero", "0"), ("non digit eight", "8"),
        ("unicode digit", "１"), ("too long", "1" * 41), ("wrong type", 1),
    ]:
        obj = copy.deepcopy(GT)
        obj["A"][0] = value
        check(tag, obj)
    for tag, added in [("boundary 22", 22), ("boundary 23", 23)]:
        obj = copy.deepcopy(GT)
        obj["A"][0] += "7" * added
        check(tag, obj, int(added <= 22))

    solve = (ROOT / "solution/solve.sh").read_text()
    payload = solve.split("<<'END_JSON'\n", 1)[1].split("\nEND_JSON", 1)[0]
    check("oracle script payload", json.loads(payload), 1)

    expected_trials = [(36, 30, 23), (None,)]
    trial_totals = []
    for number in range(1, 4):
        answer = json.loads((HERE / f"trial-{number}.json").read_text())
        per_line = [
            [edit_distance(answer[plate][i], GT[plate][i]) for i in range(8)]
            for plate in "AB"
        ]
        total = sum(map(sum, per_line))
        assert total > 22
        assert total == (36, 30, 23)[number - 1]
        check(f"trial {number}", answer, 0)
        trial_totals.append(total)
        print("Trial", number, "edit distances", per_line, "total", total)

    assert expected_trials[0] == tuple(trial_totals)
    print(len(CHECKS), "verifier checks passed; source sample rebuilt")


if __name__ == "__main__":
    main()
