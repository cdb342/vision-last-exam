"""Recalculate displayed pairs, angles and detour residuals from the source archive."""
import math, cmath, hashlib, os, io, zipfile, json, random, collections
import numpy as np
from PIL import Image
from pathlib import Path as P
import sys, re
base = P(__file__).resolve().parent.parent
Z = P(sys.argv[1])
z = zipfile.ZipFile(Z)
root = 'dataset_gold_standard/'
assert hashlib.md5(Z.read_bytes()).hexdigest() == '104561fe294ec7e2a6c8d77eb58d317f' and z.testzip() is None
orig = json.loads(z.read(root + 'gt_all.json'))
assert len(orig) == 111
prompt = (base / 'instruction.md').read_text()
D = {'A': dict(pairs=json.loads(next((x for x in prompt.splitlines() if x.startswith('[[')))), backs=json.loads(re.search('are (\\[[0-9 ,]+\\])', prompt)[1]), files=json.loads((base / 'authoring/provenance.json').read_text())['files'], pixels={p.name: hashlib.sha256(Image.open(p).tobytes()).hexdigest() for p in (base / 'environment/assets').glob('*.png')})}

def ident(s):
    return int(s.split('_')[0][4:])

def deg(z):
    return math.degrees(cmath.phase(z)) % 360

def arg(a):
    return a / max(1e-10, abs(a))

def delta(a, b):
    return abs((a - b + 180) % 360 - 180)
adj = collections.defaultdict(dict)

def relation(r, turns={}):
    a, b = map(ident, [r['img_a'], r['img_b']])
    q = []
    for i, side in [(a, 'A'), (b, 'B')]:
        x, y, c, s = r[side + '_action']
        q.append((complex(x, y), complex(c, -s) * 1j ** turns.get(i, 0)))
    (A, u), (B, v) = q
    return (a, b, v / u, (B - A) / u)
for r in orig:
    a, b, u, t = relation(r)
    assert a not in adj[b] and r['side'] == 'exterior'
    adj[a][b] = (u, t)
    adj[b][a] = (1 / u, -t / u)
groups = []
seen = set()
for a in sorted(adj):
    if a in seen:
        continue
    component = {a}
    todo = [a]
    while todo:
        for b in adj[todo.pop()]:
            if b not in component:
                component.add(b)
                todo.append(b)
    groups.append(sorted(component))
    seen.update(component)

def sha(x):
    return hashlib.sha256(x).hexdigest()
result = dict(md5=hashlib.md5(Z.read_bytes()).hexdigest(), sha256=sha(Z.read_bytes()), recordCount=len(orig), components=collections.Counter(map(len, groups)))
for k, label in enumerate('A'):
    panel = D[label]
    selected = [c for n, m in [(3, 3), (4, 2)] for c in [c for c in groups if len(c) == n][k * m:(k + 1) * m]]
    ids = sorted(sum(selected, []))
    turns = {}
    assert len(ids) == 17
    sides = {}
    for face, side in [('E', 'exterior'), ('I', 'interior')]:
        rng = random.Random(str(21444861 + k) + face)
        fs = ids.copy()
        rng.shuffle(fs)
        sides[face] = fs
        for i, c in enumerate(fs, 1):
            f = face + f'{i:02}.png'
            cfg = panel['files'][f]
            name = f'JDX-{c}_{side}.png'
            q = rng.randrange(4)
            assert name == cfg['source'] and q == cfg['turns_ccw']
            raw = z.read(root + 'dataset/' + name)
            assert hashlib.md5(raw).hexdigest() == cfg['md5']
            im = Image.open(io.BytesIO(raw))
            assert im.size == (1024, 1024) and im.mode == 'RGBA'
            v = np.array(im.rotate(q * 90))
            v[v[:, :, 3] == 0, :3] = 0
            assert sha(v.tobytes()) == panel['pixels'][f]
            if face == 'E':
                turns[c] = q
    assert [sides['I'].index(c) + 1 for c in sides['E']] == panel['backs']

    def ix(i):
        return sides['E'].index(i) + 1
    rows = []
    for r in orig:
        a, b, u, t = relation(r, turns)
        if a not in ids:
            continue
        rows.append(dict(pair=[ix(a), ix(b)], source=r['pair_id'], angle=[round(deg(u), 5) % 360, round(deg(t), 5) % 360], dist=abs(t), raw=[a, b]))
    rows.sort(key=lambda x: x['pair'])
    assert [w['pair'] for w in rows] == panel['pairs']
    result[label] = dict(rows=rows, faces=34, groups=selected, centers='alpha')

def altpath(a, b, omit):
    q = collections.deque([(a, 1, 0, [a])])
    seen = {a}
    while q:
        c, u, t, path = q.popleft()
        if c == b:
            return [u, t, path]
        for d, (v, s) in sorted(adj[c].items()):
            if d in seen or {c, d} == omit:
                continue
            seen.add(d)
            q.append((d, u * v, t + u * s, path + [d]))
cycles = []
for r in orig:
    a, b, u, t = relation(r)
    alt = altpath(a, b, {a, b})
    if alt:
        v, s, path = alt
        label = next((k for k in 'A' if any((a in c for c in result[k]['groups']))), 'outside')
        cycles.append(dict(id=r['pair_id'], panel=label, route=path, drot=delta(deg(v), deg(u)), dbear=delta(deg(s), deg(t)), dpix=abs(t - s), dist=abs(t)))
result['cycles'] = cycles
result['independentLoops'] = len(orig) - len(adj) + len(groups)
assert [r['angle'] for r in result['A']['rows']] == json.loads((base / 'tests/gt.json').read_text())
print('All 34 photographs and all 14 reference pairs match.')
for label, edges in [('Panel A', [c for c in cycles if c['panel'] == 'A']), ('Two hops', [c for c in cycles if len(c['route']) == 3]), ('Longer paths', [c for c in cycles if len(c['route']) > 3])]:
    passed = sum((c['drot'] <= 15 and c['dbear'] <= 20 for c in edges))
    print(label, passed, '/', len(edges), 'max rotation, bearing, pixels:', *(round(max((c[f] for c in edges)), 4) for f in ('drot', 'dbear', 'dpix')))
