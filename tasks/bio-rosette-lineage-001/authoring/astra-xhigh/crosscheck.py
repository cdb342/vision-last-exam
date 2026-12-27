"""Cross-read PhenoBench PNGs via OpenCV. Pass the val and rosettes.py output directories."""
import cv2 as cv,numpy as np,sys,hashlib,json
from pathlib import Path
from itertools import combinations
raw,out=map(Path,sys.argv[1:])
def read(key):
    return json.loads((out/(key+'.json')).read_text())
src,gt,points=map(read,('source','gt','points'))
summary={}
for key,rec in src.items():
    images={}
    for k,h in rec['sha256'].items():
        f=raw/k/rec['photo']
        assert hashlib.sha256(f.read_bytes()).hexdigest()==h
        images[k]=cv.imread(str(f),cv.IMREAD_UNCHANGED)
    x0=rec['left']
    assert np.array_equal(cv.imread(str(out/(key+'.png'))),images['images'][:,x0:x0+560])
    pairs=[]
    mapped={}
    for i,leaves in enumerate(gt[key]):
        for j,items in enumerate(leaves):
            for a in items:
                assert a not in mapped
                mapped[a]=(i,j)
    assert set(mapped)==set(range(1,len(points[key])+1))
    for x,y in points[key]:
        x+=x0
        ids=[]
        for k in ['semantics','plant_instances','leaf_instances']:
            block=images[k][y-7:y+8,x-7:x+8]
            assert block.shape==(15,15)
            label,=np.unique(block)
            assert int(label)>0
            ids.append(int(label))
        assert ids[0]==1
        pairs.append(ids[1:])
    assert pairs==rec['raw_keys']
    contrast=0
    for i,j in combinations(range(len(pairs)),2):
        for depth in [1,2]:
            assert (pairs[i][:depth]==pairs[j][:depth])==(mapped[i+1][:depth]==mapped[j+1][:depth])
        contrast+=1
    d=np.asarray(points[key])
    d=((d[:,None,:]-d[None,:,:])**2).sum(2)
    np.fill_diagonal(d,10000000)
    # Count readings strictly closer to a different leaf than any reading on the same leaf.
    misleading=0
    for i,r in enumerate(pairs):
        same=[j for j,t in enumerate(pairs) if t==r and j!=i]
        if same and d[i,same].min()>d[i].min():
            misleading+=1
    summary[key]=dict(samples=len(pairs),leaf_count=len(set(map(tuple,pairs))),plants=len(set(p[0] for p in pairs)),square_pixels_verified=len(pairs)*225,comparisons_per_level=contrast,strictly_closer_to_another_leaf=misleading)
print(json.dumps(summary))
