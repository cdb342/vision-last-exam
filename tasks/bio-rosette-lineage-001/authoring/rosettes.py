"""Build the index of leaf punches. Supply the PhenoBench v1.1.0 val directory and a new output directory."""
from pathlib import Path
import hashlib, sys, json
from PIL import Image
import numpy as np
import cv2 as cv
cv.setNumThreads(1)
spec = {
    'A': ('06-05_00109_P0037822.png', 396, [50, 51, 52]),
    'B': ('06-05_00052_P0037822.png', 150, [80, 125, 136]),
    'C': ('06-05_00135_P0037991.png', 464, [324, 325, 326]),
    'D': ('06-05_00046_P0037822.png', 412, [16, 17, 18]),
}
src, out = map(Path, sys.argv[1:])
out.mkdir(exist_ok=False)
gold, queries, provenance = {}, {}, {}
for plate, (name, left, rows) in spec.items():
    files = [src / kind / name for kind in ['images','semantics','plant_instances','leaf_instances']]
    rgb, sem, plants, leaves = [np.asarray(Image.open(f)) for f in files]
    assert rgb.shape == (1024,1024,3)
    Image.fromarray(rgb[:,left:left+560]).save(out/(plate+'.png'))
    coords = []
    for plant in rows:
        y,x = np.where(plants == plant)
        assert min(x)>left and max(x)<left+559 and min(y)>0 and max(y)<1023
        assert (sem[y,x]==1).all()
        for leaf in sorted(set(leaves[y,x])-{0}):
            mask = np.uint8((plants == plant) & (leaves == leaf))
            n = int(mask.sum())
            if n < 1600: continue
            _, lab, stats, _ = cv.connectedComponentsWithStats(mask, connectivity=8)
            j = 1+int(stats[1:,4].argmax())
            if int(stats[j,4])*10 < 9*n: continue
            inside = cv.erode(np.uint8(lab==j), np.ones((15,15), np.uint8))
            for yy,xx in zip(*np.where(inside)):
                if (int(yy)-12)%28 == 0 and (int(xx)-left-12)%28 == 0:
                    coords.append((int(xx)-left,int(yy),plant,int(leaf)))
    def rank(rec):
        x,y = rec[:2]
        return hashlib.sha256(f'field-{plate}-{x}-{y}'.encode()).digest()
    coords.sort(key=rank)
    queries[plate] = [rec[:2] for rec in coords]
    groups = {}
    for index, (_,_,plant,leaf) in enumerate(coords,1):
        groups.setdefault(plant,{}).setdefault(leaf,[]).append(index)
    gold[plate] = [[a for a in v.values()] for v in groups.values()]
    provenance[plate] = dict(photo=name,left=left,sha256={f.parent.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files},raw_keys=[[p,l] for x,y,p,l in coords])
    print(plate,len(coords),[list(map(len,group)) for group in gold[plate]])
for name,obj in [('points',queries),('gt',gold),('source',provenance)]:
    (out/(name+'.json')).write_text(json.dumps(obj,separators=(',',':'))+'\n')
