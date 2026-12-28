"""Replay the current answer and check the screening against the previous one."""

from pathlib import Path
import json, sys, hashlib, tempfile, subprocess

here = Path(__file__).resolve().parent
root = here.parent
sys.path.insert(0, str(root / "tests"))
from judge import score, qualifies, judge


def read(p):
    return json.loads(p.read_text())


def run(raw):
    with tempfile.TemporaryDirectory() as temp:
        f = Path(temp) / "answer.json"
        if raw is not None:
            f.write_bytes(raw)
        subprocess.run(
            [sys.executable, "-B", root / "tests/evaluate.py", f, temp], check=True
        )
        r = read(Path(temp) / "report.json")
        assert int((Path(temp) / "reward.txt").read_text()) == r["reward"]
        return r


gt = read(root / "tests/gt.json")
old = read(here / "original.json")
old_answer = read(here / "previous-answer.json")


def matches(ans, ref):
    return {k: score(ans[k], v) for k, v in ref.items()}


assert matches(old_answer, old) == {"A": 82, "B": 89}
lost = [
    (k, b)
    for k, v in old.items()
    for b in v
    if not any(qualifies(a, b) for a in old_answer[k])
]
assert len(lost) == 18
assert sum(b not in gt[k] for k, b in lost) == 10
print("Old run: 10 of 18 misses removed, 8 retained.")
assert run(json.dumps(gt).encode())["reward"] == 1
assert run(json.dumps({k: v[::-1] for k, v in gt.items()}).encode())["reward"] == 1
for k, v in gt.items():
    for i in range(len(v)):
        alt = v.copy()
        alt[i] = [0, 0, 1, 1]
        assert not judge({**gt, k: alt}, gt)
bad = [
    None,
    b"{}",
    b"{",
    b"null",
    b"NaN",
    b"Infinity",
    b"[]",
    b"\xff",
    b'{"A":[],"A":[]}',
    b" " * 1048577 + json.dumps(gt).encode(),
    json.dumps(old_answer).encode(),
]
for z in [False, 1.0, -1, 401, None, "1"]:
    bad.append(json.dumps(dict(gt, A=[[z, 0, 4, 4]] + gt["A"][1:])).encode())
for value in bad:
    assert run(value)["reward"] == 0
print(
    "2 positive controls, 171 substitutions and", len(bad), "negative controls passed."
)
e = here / "astra-xhigh"
for name, h in read(e / "tested-files.json").items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == h, name
raw = (e / "answer.json").read_bytes()
assert hashlib.sha256(raw).hexdigest() == read(e / "run.json")["answer_sha256"]
assert run(raw) == read(e / "report.json")
print("New run", matches(json.loads(raw), gt), run(raw))
