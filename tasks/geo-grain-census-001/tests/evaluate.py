"""Offline evaluator for the inventory. Fail closed on invalid submissions."""
import json
import sys
from pathlib import Path

from judge import judge


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate key")
    return obj


def invalid(value):
    raise ValueError(value)


def evaluate(path):
    if not path.is_file() or path.is_symlink() or path.stat().st_size > 1048576:
        return False
    answer = json.loads(path.read_text(encoding="utf-8"),
                        object_pairs_hook=unique, parse_constant=invalid)
    return judge(answer, reference)


source, logs = map(Path, sys.argv[1:])
reference = json.loads(Path(__file__).with_name("gt.json").read_text())
try:
    accepted = evaluate(source)
except (OSError, ValueError, TypeError, ArithmeticError, RecursionError):
    accepted = False
logs.mkdir(parents=True, exist_ok=True)
reward = int(accepted)
report = {"reward": reward, "status": "accepted" if accepted else "rejected"}
(logs / "report.json").write_text(json.dumps(report) + "\n")
(logs / "reward.txt").write_text(str(reward) + "\n")
