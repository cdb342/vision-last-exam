from bisect import bisect_right
import re


def accept(key, fields, gt):
    seats = gt['seats'][key]
    if fields[:4] != gt['rows'][key][:4]:
        return False
    if not seats:
        return fields[4:] == ['-']
    seen = set()
    for token in fields[4:]:
        hit = re.fullmatch(r'([A-F]):([12]),([0-9]+),([0-9]+)', token)
        if not hit or hit[1] in seen or hit[1] not in seats:
            return False
        seen.add(hit[1])
        camera, x, y = map(int, hit.groups()[1:])
        if not (0 <= x < 610 and 0 <= y < 610):
            return False
        if bisect_right(seats[hit[1]][camera - 1], 610 * y + x) % 2 == 0:
            return False
    return seen == seats.keys()


def evaluate(source, gt):
    if source.is_symlink() or not source.is_file() or source.stat().st_size > 8192:
        return {}
    data = [r.split() for r in source.read_text('utf-8').splitlines() if r.strip()]
    if len(data) != len(gt['rows']) or {r[0] for r in data} != gt['rows'].keys():
        return {}
    return {k: bool(accept(k, fields, gt)) for k, *fields in data}


if __name__ == '__main__':
    import json
    import sys
    from pathlib import Path
    source, out = map(Path, sys.argv[1:])
    out.mkdir(parents=True, exist_ok=True)
    gold = json.loads(Path(__file__).with_name('gt.json').read_text())
    try:
        scores = evaluate(source, gold)
    except (OSError, ValueError, TypeError, ArithmeticError, IndexError, KeyError):
        scores = {}
    reward = int(bool(scores) and all(scores.values()))
    report = {'reward': reward, 'scores': scores}
    (out / 'report.json').write_text(json.dumps(report) + '\n')
    (out / 'reward.txt').write_text(str(reward) + '\n')
