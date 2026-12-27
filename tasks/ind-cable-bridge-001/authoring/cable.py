"""Measure isolated cable crossings from the original S3 COCO polygons."""
import zipfile,sys,json,hashlib,math,io
from pathlib import Path as P
import cv2,numpy as np
from PIL import Image
cv2.setNumThreads(1)
z=zipfile.ZipFile(sys.argv[1]);raw=z.read('S3/annotations.json')
assert hashlib.sha256(raw).hexdigest()=='1e05f82a9ce2caad4999a0d70fa7dc55536f1d9494bf7f3995ab1f07dc0005cd'
a=json.loads(raw)
def outline(poly):
 p=np.zeros((960,1280),np.uint8)
 cv2.fillPoly(p,[np.rint(np.array(poly).reshape(-1,2)).astype(np.int32)],1)
 return p
def ordered(x):
 return sorted(x['segmentation'],key=lambda v:min(v[::2]))
def get(k):
 return [r for r in a['annotations']if r['image_id']==k]
def stats(k):
 data=get(k);comps=[list(map(outline,ordered(r)))for r in data]
 ids=[r['id']for r in data]
 full=[np.maximum.reduce(p)for p in comps]
 gaps=[];small=10**8;wm=9999;diameter=999.
 for i,parts in enumerate(comps):
  for part in parts:
   y,x=np.where(part);small=min(small,int(len(x)));wm=min(wm,int(np.ptp(x)))
   diameter=min(diameter,float(cv2.distanceTransform(part,2,5).max()))
  for j,(l,r)in enumerate(zip(parts,parts[1:])):
   d=cv2.distanceTransform(1-l,2,5)
   d[r==0]=1e5
   y,x=np.unravel_index(d.argmin(),d.shape)
   ly,lx=np.where(l);idx=np.argmin((ly-y)**2+(lx-x)**2)
   yy=ly[idx];xx=lx[idx]
   m,n=round((xx+x)/2),round((yy+y)/2)
   cover=[t for t,w in enumerate(full)if w[n,m]]
   base=[t for t,w in enumerate(full)if t!=i and np.any(w[n-3:n+4,m-3:m+4]) and w[n-3:n+4,m-3:m+4].all()]
   gaps.append([i,j,int(m),int(n),cover,base,round(float(d[y,x]),1)])
 return [len(ids),len(gaps),sum(len(e[-2])!=1 for e in gaps),small,wm,round(diameter,1),max(q[-1]for q in gaps),gaps]
if __name__=='__main__':
 result={i['id']:stats(i['id'])for i in a['images']}
 print(json.dumps(result))
