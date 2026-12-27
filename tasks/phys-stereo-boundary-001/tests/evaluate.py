from decimal import Decimal as D
import json
from pathlib import Path
import sys


def unique(items):
    if len(dict(items)) != len(items):
        raise ValueError
    return dict(items)


def invalid(value):
    raise ValueError


def grade(answer, gold):
    if type(answer) is not list or len(answer) != len(gold):
        return {}
    if any(type(v) not in (int, D) for v in answer):
        return {}
    return {str(i): (v == -1 if g == -1 else 0 <= v <= 449 and g-2 <= v <= g+2)
            for i, (v, g) in enumerate(zip(answer, gold), 1)}


if __name__ == '__main__':
    src, out = map(Path, sys.argv[1:])
    out.mkdir(parents=True, exist_ok=True)
    gold = json.loads(Path(__file__).with_name('gt.json').read_text(), parse_float=D)
    try:
        if src.is_symlink() or not src.is_file() or src.stat().st_size > 4096:
            raise ValueError
        data = json.loads(src.read_text('utf-8'), parse_float=D, parse_constant=invalid,
                          object_pairs_hook=unique)
        scores = grade(data, gold)
    except (OSError, ValueError, RecursionError, ArithmeticError, TypeError):
        scores = {}
    reward = int(bool(scores) and all(scores.values()))
    (out/'report.json').write_text(json.dumps(dict(reward=reward, scores=scores))+'\n')
    (out/'reward.txt').write_text(str(reward)+'\n')
