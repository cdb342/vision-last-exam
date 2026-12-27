def partition(grouping, n):
    if type(grouping) is not list:
        return None
    seen = set()
    leaf_sets = set()
    plant_sets = set()
    for rosette in grouping:
        if type(rosette) is not list or not rosette:
            return None
        samples = set()
        for blade in rosette:
            if type(blade) is not list or not blade:
                return None
            for item in blade:
                if type(item) is not int or not 1 <= item <= n or item in seen:
                    return None
                seen.add(item)
                samples.add(item)
            leaf_sets.add(frozenset(blade))
        plant_sets.add(frozenset(samples))
    if len(seen) == n:
        return leaf_sets, plant_sets
    return None


def grade(answer, gold):
    if type(answer) is not dict or answer.keys() != gold.keys():
        return {}
    scores = {}
    for photo, expected in gold.items():
        n = sum(len(blade) for plant in expected for blade in plant)
        got = partition(answer[photo], n)
        if got is None:
            return {}
        ref = partition(expected, n)
        scores[photo + '/leaves'] = got[0] == ref[0]
        scores[photo + '/plants'] = got[1] == ref[1]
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
