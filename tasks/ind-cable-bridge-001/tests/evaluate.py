from PIL import Image, ImageDraw


def disk(poly, x, y):
    if not (4 <= x < 1276 and 4 <= y < 956):
        return False
    mask = Image.new('1', (1280, 960))
    ImageDraw.Draw(mask).polygon([tuple(v) for v in poly], fill=1)
    return all(mask.getpixel((x + i, y + j))
               for i in range(-4, 5) for j in range(-4, 5) if i*i + j*j <= 16)


def grade(answer, gold):
    if type(answer) is not dict or answer.keys() != gold.keys():
        return {}
    scores = {}
    for tray, records in gold.items():
        rows = answer[tray]
        if type(rows) is not list or len(rows) != 5:
            return {}
        exits = set()
        for k, ((exit_id, chain, polys), row) in enumerate(zip(records, rows), 1):
            if type(row) is not list or len(row) != 2:
                return {}
            end, bridges = row
            if type(end) is not int or end not in range(1, 6) or type(bridges) is not list:
                return {}
            exits.add(end)
            key = tray + str(k)
            scores[key + '/end'] = end == exit_id
            scores[key + '/count'] = len(bridges) == len(chain)
            for j, mark in enumerate(bridges):
                if type(mark) is not list or len(mark) != 5 or any(type(v) is not int for v in mark):
                    return {}
                top, x, y, u, v = mark
                if not (1 <= top <= 5 and 0 <= x < 1280 and 0 <= u < 1280
                        and 0 <= y < 960 and 0 <= v < 960):
                    return {}
                if j < len(chain):
                    tag = key + '/' + str(j + 1)
                    scores[tag + '/top'] = top == chain[j]
                    scores[tag + '/span'] = (x-u)**2 + (y-v)**2 <= 100**2
                    scores[tag + '/before'] = disk(polys[j], x, y)
                    scores[tag + '/after'] = disk(polys[j + 1], u, v)
        if len(exits) != 5:
            return {}
    return scores


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate key")
    return dict(pairs)


def invalid(_):
    raise ValueError("invalid number")


if __name__ == "__main__":
    from decimal import Decimal
    from pathlib import Path
    import json
    import sys

    src, log = map(Path, sys.argv[1:])
    log.mkdir(parents=True, exist_ok=True)
    gold = json.loads(Path(__file__).with_name("gt.json").read_text())
    report = {"reward": 0, "state": "invalid"}
    try:
        if src.is_symlink() or not src.is_file() or src.stat().st_size > 65536:
            raise ValueError("missing or oversized")
        answer = json.loads(src.read_text("utf-8"), object_pairs_hook=unique,
                            parse_float=Decimal, parse_constant=invalid)
        scores = grade(answer, gold)
        if scores:
            report = {"reward": int(all(scores.values())), "state": "scored", "scores": scores}
    except (OSError, ValueError, ArithmeticError, IndexError, KeyError, TypeError, RecursionError):
        pass
    (log / "reward.txt").write_text(str(report["reward"]) + "\n")
    (log / "report.json").write_text(json.dumps(report) + "\n")
