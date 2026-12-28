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


def correct(row, expected):
    if type(row) is not list or len(row) != 4:
        return False
    if any(type(x) is not int for x in row[:2]) or row[:2] != expected[:2]:
        return False
    for x, ref in zip(row[2:], expected[2:]):
        if type(x) not in (int, D) or x < 0:
            return False
        eps = max(D(18), D('0.12') * ref)
        if not ref - eps <= x <= ref + eps:
            return False
    return True


def grade(answer, gold):
    if type(answer) is not dict or answer.keys() != gold.keys():
        return {}
    if any(type(answer[k]) is not list or len(answer[k]) != len(v) for k, v in gold.items()):
        return {}
    return {k+str(j+1): correct(answer[k][j], ref)
            for k, rows in gold.items() for j, ref in enumerate(rows)}


if __name__ == '__main__':
    src, out = map(Path, sys.argv[1:])
    out.mkdir(parents=True, exist_ok=True)
    gold = json.loads(Path(__file__).with_name('gt.json').read_text(), parse_float=D)
    try:
        if src.is_symlink() or not src.is_file() or src.stat().st_size > 1048576:
            raise ValueError
        data = json.loads(src.read_text('utf-8'), parse_float=D, parse_constant=invalid,
                          object_pairs_hook=unique)
        scores = grade(data, gold)
    except (OSError, ValueError, RecursionError, ArithmeticError, TypeError):
        scores = {}
    reward = int(bool(scores) and all(scores.values()))
    (out/'report.json').write_text(json.dumps(dict(reward=reward, scores=scores))+'\n')
    (out/'reward.txt').write_text(str(reward)+'\n')
