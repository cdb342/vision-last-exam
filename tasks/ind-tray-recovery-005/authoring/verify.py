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

masks=load('instances.json')
a=[]
for j,k in enumerate('ABBCCA'):
    u,v=ref[2*j:2*j+2]
    z=read(k+'_z.png')
    flat=np.zeros(z.size+1,'u1')
    flat[masks[k]]=1
    raw=np.bitwise_xor.accumulate(flat)[:-1].reshape(z.shape)
    mask=(cv2.erode(raw,disk(2))>0)&(z>0)
    assert gt['valid'][k]=={str(int(p)):int(z.flat[p])for p in np.flatnonzero(mask)}
    K,R,T,s=gt['cal'][k]
    a.append((np.linalg.solve(np.reshape(K,(3,3)),[u,v,1])*z[v,u]*s-T)@np.reshape(R,(3,3)))
pairs=np.asarray(a).reshape(3,2,3)
assert np.linalg.norm(pairs[:,0]-pairs[:,1],axis=1).max()<=3
def normal(tri):
    p,q,r=tri
    return np.cross(q-p,r-p)
n=normal(pairs.mean(axis=1))
for tri in itertools.product(*pairs):
    assert min(math.dist(*x)for x in itertools.combinations(tri,2))>=gt['edge']
    w=normal(tri)
    assert np.linalg.norm(w)/2>=gt['area']
    assert np.dot(n,w)>=math.cos(math.radians(6))*np.linalg.norm(w)*np.linalg.norm(n)
print("Depth and region tables reproduced. All eight fallback triangles pass.")
