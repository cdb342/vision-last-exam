"""Match every rectangle once. The inclusive 2/5 comparison is exact."""


def raw_match(a, b):
    x, y, r, t = a
    u, v, m, n = b
    inter = max(0, min(r, m) - max(x, u)) * max(0, min(t, n) - max(y, v))
    return 5 * inter >= 2 * ((r - x) * (t - y) + (m - u) * (n - v) - inter)


def axis(low, high):
    for i in range(max(0, low - 2), low + 3):
        for j in range(max(i + 1, high - 2), min(400, high + 2) + 1):
            if (i + j + 1) // 2 == (low + high + 1) // 2:
                yield i, j


def qualifies(a, b):
    # Even the outer envelope must intersect the prediction.
    if (a[2] <= b[0] - 2 or a[3] <= b[1] - 2
            or a[0] >= b[2] + 2 or a[1] >= b[3] + 2):
        return False
    return any(raw_match(a, (x, y, u, v))
               for x, u in axis(b[0], b[2])
               for y, v in axis(b[1], b[3]))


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
