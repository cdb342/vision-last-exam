"""Match every rectangle once. The inclusive 2/5 comparison is exact."""


def qualifies(a, b):
    x, y, r, t = a
    u, v, m, n = b
    inter = max(0, min(r, m) - max(x, u)) * max(0, min(t, n) - max(y, v))
    return 5 * inter >= 2 * ((r - x) * (t - y) + (m - u) * (n - v) - inter)


def score(rows, ref):
    graph = [[j for j, b in enumerate(ref) if qualifies(a, b)] for a in rows]
    owner = {}

    def augment(i, seen):
        for j in graph[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in owner or augment(owner[j], seen):
                owner[j] = i
                return True
        return False

    return sum(augment(i, set()) for i in range(len(rows)))


def judge(answer, gt):
    if type(answer) is not dict or answer.keys() != gt.keys():
        return False
    for key, ref in gt.items():
        rows = answer[key]
        if type(rows) is not list or len(rows) != len(ref):
            return False
        for row in rows:
            if (type(row) is not list or len(row) != 4
                    or any(type(z) is not int for z in row)):
                return False
            x, y, r, b = row
            if not (0 <= x < r <= 400 and 0 <= y < b <= 400):
                return False
        if len(set(map(tuple, rows))) != len(ref) or score(rows, ref) != len(ref):
            return False
    return True
