from bisect import bisect_right


def accept(key, fields, gt):
    x, y, u, v, a, b = map(int, fields)
    steps = [(x, y), (u, v), (a, b)]
    for (i, j), identifier in zip(steps, gt['cuts'][key]):
        if not (0 <= i < 720 and 0 <= j < 540):
            return False
        if bisect_right(gt['sites'][identifier], 720 * j + i) % 2 == 0:
            return False
    span = (a - x)**2 + (b - y)**2
    projection = (u - x) * (a - x) + (v - y) * (b - y)
    cross = (u - x) * (b - y) - (v - y) * (a - x)
    return 0 < projection < span and 4 * cross**2 <= 25 * span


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
