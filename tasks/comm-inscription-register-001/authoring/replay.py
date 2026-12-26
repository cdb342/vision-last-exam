"""Audit the Bessarion sample and replay the actual verifier."""
import copy
import json
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ElementTree
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SAMPLE = HERE / "sample"
GT = json.loads((ROOT / "tests/gt.json").read_text())
ALPHABET = set("ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ")
CHECKS = []
PLATES = {
    "A": (5, [415, 555, 514, 464, 568, 556, 664, 618, 278]),
    "B": (12, [50, 103, 54, 105, 184, 154, 643, 645, 647]),
    "C": (12, [224, 174, 661, 667, 670, 671, 223, 680, 687]),
}
GROUP_COUNTS = {
    "A": [4, 3, 3, 6, 4, 2, 8, 6, 11],
    "B": [6, 4, 7, 7, 3, 3, 7, 7, 8],
    "C": [6, 10, 5, 7, 7, 8, 6, 4, 5],
}


def points(node):
    return [tuple(map(int, pair.split(","))) for pair in node.find("{*}Coords").get("points").split()]


def bounds(node):
    xs, ys = zip(*points(node))
    return min(xs), min(ys), max(xs), max(ys)


def center(node):
    left, top, right, bottom = bounds(node)
    return (left + right) / 2, (top + bottom) / 2


def inside(x, y, polygon):
    result = False
    for (x1, y1), (x2, y2) in zip(polygon, polygon[1:] + polygon[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            result = not result
    return result


def text(node):
    return node.findtext("{*}TextEquiv/{*}Unicode", "") or ""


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


def audit_source():
    assert set(GT) == {"A", "B", "C"}
    parsed = {}
    for plate, (page, word_ids) in PLATES.items():
        if page not in parsed:
            parsed[page] = ElementTree.parse(SAMPLE / f"{page}.xml")
        document = parsed[page]
        words = {node.get("id"): node for node in document.findall(".//{*}Word")}
        glyphs = document.findall(".//{*}Glyph")
        rebuilt = []
        actual_counts = []
        for index, word_id in enumerate(word_ids, 1):
            word = words[f"r{word_id}"]
            polygon = points(word)
            left, top, right, bottom = bounds(word)
            selected = []
            for glyph in glyphs:
                x, y = center(glyph)
                if left <= x <= right and top <= y <= bottom and inside(x, y, polygon):
                    selected.append(glyph)
            selected.sort(key=lambda node: center(node)[0])
            groups = [text(node) for node in selected]
            assert groups and all(1 <= len(group) <= 4 for group in groups)
            assert all(char in ALPHABET for group in groups for char in group)
            assert "".join(groups) == text(word)
            actual_counts.append(len(groups))
            rebuilt.append(".".join(groups))
            if index > 1:
                assert center(selected[0])[0] != center(selected[-1])[0]
        assert actual_counts == GROUP_COUNTS[plate]
        assert len(rebuilt) == 9 and rebuilt == GT[plate]
    assert [len(GT[plate]) for plate in "ABC"] == [9, 9, 9]
    assert sum(len(row.split(".")) for rows in GT.values() for row in rows) == 157
    assert sum(len(group) for rows in GT.values() for row in rows for group in row.split(".")) == 209

    for name in "ABC":
        asset = Image.open(ROOT / f"environment/assets/{name}.jpg")
        sample = (SAMPLE / f"{name}.jpg").read_bytes()
        assert (ROOT / f"environment/assets/{name}.jpg").read_bytes() == sample
        assert asset.size == (1580, 2160) and asset.mode == "RGB" and not asset.getexif()


def audit_regeneration():
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            [sys.executable, "-B", str(HERE / "generate.py"), tmp, str(SAMPLE)],
            cwd=ROOT,
            stdout=subprocess.DEVNULL,
            check=True,
        )
        for name in ("A.jpg", "B.jpg", "C.jpg"):
            assert (Path(tmp) / name).read_bytes() == (ROOT / "environment/assets" / name).read_bytes()
        assert (Path(tmp) / "gt.json").read_bytes() == (ROOT / "tests/gt.json").read_bytes()


def wrong_rows(answer):
    return [f"{plate}{index + 1}" for plate, rows in GT.items() for index, row in enumerate(rows) if answer[plate][index] != row]


def corrupt_rows(number):
    answer = copy.deepcopy(GT)
    positions = [(plate, index) for plate in "ABC" for index in range(9)]
    for plate, index in positions[-number:]:
        answer[plate][index] = "Α.Α" if answer[plate][index] != "Α.Α" else "Β.Β"
    return answer


def main():
    audit_source()
    audit_regeneration()
    check("reference", GT, 1)
    check("reordered keys", {key: GT[key] for key in "CBA"}, 1)
    check("missing", None)
    check("empty", {})
    check("duplicate", raw=b'{"A":1,' + json.dumps(GT, ensure_ascii=False).encode()[1:])
    check("encoding", raw=bytes([255]))
    check("size", raw=json.dumps(GT, ensure_ascii=False).encode() + b" " * 1048576)
    check("nonfinite", copy.deepcopy(dict(GT, B=[float("nan")] + GT["B"][1:])))
    check("extra key", dict(GT, extra=0))
    check("missing key", {key: GT[key] for key in "AB"})
    check("short list", dict(GT, C=GT["C"][:-1]))
    for tag, value in [
        ("wrong row type", 1), ("empty string", ""), ("over 64 characters", "Α" * 65),
        ("group over four", "Α.ΑΑΑΑΑ"), ("lowercase", "α.β"),
        ("space", "Α. Β"), ("trailing period", "Α.Β."),
    ]:
        obj = copy.deepcopy(GT)
        obj["B"][0] = value
        check(tag, obj)
    for tag, changed, reward in [("boundary 24", 3, 1), ("boundary 23", 4, 0)]:
        obj = corrupt_rows(changed)
        assert len(wrong_rows(obj)) == changed
        check(tag, obj, reward)

    solve = (ROOT / "solution/solve.sh").read_text()
    payload = solve.split("<<'END_JSON'\n", 1)[1].split("\nEND_JSON", 1)[0]
    check("oracle script payload", json.loads(payload), 1)

    expected = [23, 21, 18]
    for number in range(1, 4):
        answer = json.loads((HERE / f"trial-{number}.json").read_text())
        wrong = wrong_rows(answer)
        correct = 27 - len(wrong)
        assert correct == expected[number - 1]
        check(f"trial {number}", answer, 0)
        print("Trial", number, "correct", correct, "wrong rows", wrong)

    print(len(CHECKS), "verifier checks passed; source audit and regeneration matched")


if __name__ == "__main__":
    main()
