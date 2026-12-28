import json, hashlib, subprocess, sys, tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def score(raw):
    with tempfile.TemporaryDirectory() as tmp:
        answer = Path(tmp) / "answer.json"
        if raw is not None:
            answer.write_bytes(raw)
        subprocess.run(
            [sys.executable, "-B", root / "tests/evaluate.py", answer, tmp], check=True
        )
        report = json.loads((Path(tmp) / "report.json").read_text())
        assert report["reward"] == int((Path(tmp) / "reward.txt").read_text())
        return report


def controls():
    gt = json.loads((root / "tests/gt.json").read_text())

    def encode(obj):
        return json.dumps(obj).encode()

    assert score(encode(gt))["reward"] == 1
    assert score(encode(dict(reversed(list(gt.items())))))["reward"] == 1
    bad = [
        None,
        b"",
        b"{",
        b"null",
        b"[]",
        b"NaN",
        b"Infinity",
        b"1e999",
        b"\xff",
        b'{"A":[],"A":[]}',
        b" " * 1048577 + encode(gt),
        encode(dict(gt, C=[])),
        encode({"A": gt["A"]}),
        encode(dict(gt, B=gt["B"][:-1])),
        encode(dict(gt, A=gt["A"][::-1])),
    ]
    for text in ("", gt["A"][0] + "1", gt["A"][0][1:], 1, True, None):
        bad.append(encode(dict(gt, A=[text] + gt["A"][1:])))
    for raw in bad:
        assert score(raw)["reward"] == 0
    n = 0
    for rows in gt.values():
        for i, row in enumerate(rows):
            for j, c in enumerate(row):
                rows[i] = row[:j] + str(int(c) % 7 + 1) + row[j + 1 :]
                assert score(encode(gt))["reward"] == 0
                n += 1
            rows[i] = row
    print("2 positives,", len(bad), "negative controls and", n, "mutations passed")


if __name__ == "__main__":
    controls()


def replay():
    evidence = root / "authoring/astra-xhigh"
    run = json.loads((evidence / "run.json").read_text())
    for name, h in json.loads((evidence / "tested-files.json").read_text()).items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == h, name
    raw = (evidence / "answer.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == run["answer_sha256"]
    assert (
        hashlib.sha256((evidence / "report.json").read_bytes()).hexdigest()
        == run["report_sha256"]
    )
    result = score(raw)
    assert result == json.loads((evidence / "report.json").read_text())
    assert (
        result["reward"] == run["reward"] == int((evidence / "reward.txt").read_text())
    )
    print("v0.19.0 xhigh", result)


if __name__ == "__main__":
    replay()
