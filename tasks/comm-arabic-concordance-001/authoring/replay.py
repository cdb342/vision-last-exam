"""Replay all xhigh answers. Optionally rebuild the index from the two PAGE XMLs."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unicodedata
from xml.dom import minidom

ROOT = Path(__file__).resolve().parents[1]
PROMPT = ROOT / "instruction.md"
EVIDENCE = ROOT / "authoring/astra-xhigh"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def normalize(text):
    folded = text.translate(str.maketrans("أإآؤئىة", "اااوييه"))
    return "".join(c for c in unicodedata.normalize("NFD", folded)
                   if c.isalpha() and c != "ـ")


def reconstruct(directory):
    queries = re.findall(r"^\d+\. (.+)$", PROMPT.read_text(encoding="utf-8"), re.M)
    assert len(queries) == 14
    index = [[] for _ in queries]
    for filename, digest in [
        ("311387.xml", "55b553a8b349c3d8739140a25efe638a37d9f0801e77664fcd3a71beef8b6e98"),
        ("311388.xml", "bfe61e1ed4c93280e76bbefa47473d68d8bc9322374b45d8fab7e71b17e38ad0"),
    ]:
        path = directory / filename
        assert sha(path) == digest, filename
        doc = minidom.parse(str(path))
        zone, = (z for z in doc.getElementsByTagName("TextRegion")
                 if "type:MainZone;" in z.getAttribute("custom"))
        rows = []
        for line in zone.getElementsByTagName("TextLine"):
            points = line.getElementsByTagName("Baseline")[0].getAttribute("points")
            ys = [int(p.split(",")[1]) for p in points.split()]
            text = line.getElementsByTagName("Unicode")[0].firstChild.data
            rows.append((sum(ys) / len(ys), normalize(text)))
        rows.sort()
        assert len(rows) == len({y for y, _ in rows}) == 35
        for hits, query in zip(index, queries):
            key = normalize(query)
            hits.append([i for i, (_, row) in enumerate(rows, 1) if key in row])
    return index


def associations(index):
    return {(q, page, line) for q, pair in enumerate(index, 1)
            for page, lines in zip("AB", pair) for line in lines}


def replay(i, directory, gold):
    run = read(directory / "run.json")
    answer = directory / "answer.json"
    assert run.get("trial", 1) == i
    assert run["model"] == "gpt-6.3-astra" and run["effort"] == "xhigh"
    assert run["web_search"] is False and run["docker_networks"] == []
    assert run["agent_exit_code"] == 0 and run["exception_info"] is None
    assert run["instruction_sha256"] == sha(PROMPT)
    assert run["answer_sha256"] == sha(answer)
    assert run["report_sha256"] == sha(directory / "report.json")
    with tempfile.TemporaryDirectory() as temp:
        subprocess.run([sys.executable, "-B", ROOT / "tests/evaluate.py", answer, temp],
                       check=True)
        for name in ("report.json", "reward.txt"):
            assert (Path(temp) / name).read_bytes() == (directory / name).read_bytes()
    actual = associations(read(answer))
    missing = sorted(gold - actual)
    extra = sorted(actual - gold)
    assert read(directory / "metrics.json") == {
        "missing": list(map(list, missing)), "extra": list(map(list, extra))}
    errors = len(missing) + len(extra)
    reward = read(directory / "report.json")["reward"]
    assert reward == run["reward"] == int(errors <= 2)
    print(f"Trial {i}  missing={missing}  extra={extra}  errors={errors}  reward={reward}")
    return run["commit_tested"], run["harbor_task_checksum"], run["harbor_lock_digest"]


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) > 2:
        sys.exit("Use python3 authoring/replay.py [XML_DIRECTORY] with assertions enabled")
    gt = read(ROOT / "tests/gt.json")
    gold = associations(gt)
    assert len(gold) == 35
    if len(sys.argv) == 2:
        assert reconstruct(Path(sys.argv[1])) == gt
        print("PAGE XML index matches GT across all 980 comparisons and 35 hits.")
    runs = [replay(i, folder, gold) for i, folder in
            enumerate((EVIDENCE, EVIDENCE / "2", EVIDENCE / "3"), 1)]
    assert len(set(runs)) == 1
