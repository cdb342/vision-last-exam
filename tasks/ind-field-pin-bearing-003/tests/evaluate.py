def accept(key, fields, gt):
    distance, _, sites = gt['links'][key]
    x, y, u, v, a, b = map(int, fields)
    if (x - u)**2 + (y - v)**2 < distance**2:
        return False
    for i, j, shift in [(x, y, a), (u, v, b)]:
        if not (0 <= i < 640 and 0 <= j < 640 and abs(shift) <= 6):
            return False
        delta = sites.get(str(j * 640 + i))
        if delta is None or abs(delta - shift) > 6:
            return False
    return True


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
