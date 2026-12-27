"""Independent cross-check. Run with the S3 ZIP and the loom.py output directory."""
from pathlib import Path
import hashlib,json,sys,zipfile,math
import numpy as np
from PIL import Image,ImageDraw
import cv2
cv2.setNumThreads(1)
data=Path(sys.argv[2])
def load(name):
    return json.loads((data/(name+'.json')).read_text())
source,answers,gt,pins=map(load,('source','oracle','gt','pins'))
z=zipfile.ZipFile(sys.argv[1])
doc=json.loads(z.read('S3/annotations.json'))
ids={m['id']:m for m in doc['annotations']}
def mask(poly):
    im=Image.new('L',(1280,960))
    ImageDraw.Draw(im).polygon(list(map(tuple,poly)),fill=1)
    return np.asarray(im)
def edge(m):
    y,x=np.where(m-cv2.erode(m,np.ones((3,3),np.uint8)))
    return np.column_stack([x,y]).astype(np.int32)
def exact(l,r):
    a,b=map(edge,(l,r))
    # Discard contour pixels farther than 40 in x from the opposite box.
    # The exact shortest distance is checked to be below this limit.
    a=a[(a[:,0]>=b[:,0].min()-40)&(a[:,0]<=b[:,0].max()+40)]
    b=b[(b[:,0]>=a[:,0].min()-40)&(b[:,0]<=a[:,0].max()+40)]
    d=((a[:,None,0]-b[:,0])**2+(a[:,None,1]-b[:,1])**2)
    assert d.min()<1600
    i,j=np.where(d==d.min())
    return np.unique(np.rint((a[i]+b[j])/2).astype(int),axis=0)
def margin(m,x,y):
    return max(r for r in range(13) if all(m[y+j,x+i] for j in range(-r,r+1) for i in range(-r,r+1) if i*i+j*j<=r*r))
ends=0
bridges=[]
for key,s in source.items():
    assert hashlib.sha256(z.read('S3/JPEGImages/'+s['image'])).hexdigest()==s['sha256']==hashlib.sha256((data/(key+'.jpg')).read_bytes()).hexdigest()
    image_id,=[a['id'] for a in doc['images'] if a['file_name']==s['image']]
    assert set(s['left'])==set(s['right'])=={a['id'] for a in doc['annotations'] if a['image_id']==image_id}
    runs=[]
    for number,(exit_id,order,polys) in enumerate(gt[key]):
        raw=ids[s['left'][number]]['segmentation']
        vertices=[[(round(x),round(y)) for x,y in zip(v[0::2],v[1::2])] for v in raw]
        vertices.sort(key=lambda v:max(x for x,y in v))
        assert vertices==[list(map(tuple,v)) for v in polys]
        runs.append(list(map(mask,vertices)))
    ins=pins[key][0];outs=pins[key][1]
    for pt in ins+outs:
        assert sum(int(part[pt[1],pt[0]]) for parts in runs for part in parts)==1
    layers=np.stack([np.maximum.reduce(r) for r in runs])
    for i,(parts,(exit_id,order,polys),(end,probes)) in enumerate(zip(runs,gt[key],answers[key])):
        assert end==exit_id and parts[0][tuple(ins[i][::-1])] and parts[-1][tuple(outs[end-1][::-1])]
        assert s['left'][i]==s['right'][end-1]
        ends+=1
        assert len(parts)-1==len(probes)==len(order)
        for j,(l,r,(top,x,y,u,v)) in enumerate(zip(parts,parts[1:],probes)):
            assert top==order[j] and i+1!=top
            centers=exact(l,r)
            hits=[(np.where(layers[:,my,mx])[0]+1).tolist() for mx,my in centers]
            bridges.append(dict(tray=key,entry=i+1,gap=j+1,blocker=top,centers=len(centers),unanimous=all(a==[top] for a in hits),radius=min(margin(l,x,y),margin(r,u,v)),span=math.dist((x,y),(u,v))))
print(json.dumps(dict(images=len(source),terminal_pairs=ends,bridges=len(bridges),distinct_shortest_midpoints=sum(b['centers'] for b in bridges),all_shortest_midpoints_agree=sum(b['unanimous'] for b in bridges),min_probe_radius=min(b['radius'] for b in bridges),max_span=max(b['span'] for b in bridges),exceptions=[b for b in bridges if not b['unanimous'] or b['radius']<4 or b['span']>100])))
