"""Author-only check. Run with Python 3.11, outside the solver container."""
from pathlib import Path
import json
import itertools
import math

root = Path(__file__).resolve().parents[1]
assets = root / "environment/assets"
gt = json.loads((root / "tests/gt.json").read_text())
ref = next(iter(gt["rows"].values()))

def load(name):
    return json.loads((root / "authoring" / name).read_text())

import cv2
import numpy as np

def unpack(runs,w):
    a=np.zeros(w*w+1,'u1')
    a[runs]=1
    return np.bitwise_xor.accumulate(a)[:-1].reshape(w,w).astype(bool)

def disk(r):
    a=np.arange(-r,r+1)
    return (a[:,None]**2+a[None,:]**2<=r*r).astype('u1')

def read(name):
    return cv2.imread(str(assets/name),-1)

a=load('search.json')
gap=read('front_z.png').astype(int)+read('rear_z.png')[:,::-1]-640
centers=cv2.erode(unpack(a['raw_pair'],640).astype('u1'),disk(4)).astype(bool)&(gap>=30)
assert np.array_equal(centers,unpack(gt['faces'],640))
assert gt['gaps']=={str(int(p)):int(gap.flat[p])for p in np.flatnonzero(centers)}
def hull(s):
    # Intersect the worst-case rear sleeve with the rear band at both extremes.
    ok=centers.copy()
    for e in [-2,2]:
        b=gt['L']+s
        ok &= np.minimum(b+20,gap+e+20)-np.maximum(b,gap+e)>=12
    return cv2.convexHull(np.argwhere(ok).astype('i')).reshape(-1,2)
spans=[]
for t in (0,3,6):
    spans.append(float(((hull(t)[:,None]-hull(-t)[None,:])**2).sum(-1).max())**.5)
assert np.allclose(a['maximum_span'],spans)
assert max(spans[:2])<gt['distance']<=spans[2]
print("Maximum baselines at 0, 3, 6:",spans)
