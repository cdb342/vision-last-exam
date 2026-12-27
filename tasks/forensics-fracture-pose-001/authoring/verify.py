from pathlib import Path as P
import sys,io,json,zipfile,hashlib
from PIL import Image
import numpy as np
import cv2
z=zipfile.ZipFile(sys.argv[1]);base='dataset_gold_standard/'
R=json.loads(z.read(base+'gt_all.json'))
def src(n):return z.read(base+'dataset/'+n)
def mark(n):return n.partition('_')[0]
parent={}
def root(i):
 return i if parent.setdefault(i,i)==i else root(parent[i])
for r in R:
 a,b=map(mark,[r['img_a'],r['img_b']])
 parent[root(b)]=root(a)
def im(n):
 rgba=np.asarray(Image.open(io.BytesIO(src(n))))
 return np.where(rgba[:,:,3:]==0,0,rgba)
def pose(p,w):
 Y,X=np.nonzero(p[:,:,3]);weight=p[Y,X,3].astype(float)
 z=(X+1j*Y);v=z-np.average(z,weights=weight)
 return (v*(w[2]-1j*w[3])+complex(*w[:2]))
def check(r):
 clouds=[pose(im(r['img_'+k]),r[k.upper()+'_action'])for k in 'ab']
 x0=min(c.real.min()for c in clouds)-1;y0=min(c.imag.min()for c in clouds)-1
 sx=round(max(c.real.max()for c in clouds)-x0)+4;sy=round(max(c.imag.max()for c in clouds)-y0)+4
 masks=[]
 for c in clouds:
  m=np.zeros((sy,sx),'uint8');m[np.int32(c.imag-y0),np.int32(c.real-x0)]=1
  masks.append(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),'uint8')))
 a,b=masks;v=cv2.findContours(a,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0];v=max(v,key=cv2.contourArea)[:,0];D=cv2.distanceTransform(1-b,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)-cv2.distanceTransform(b,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
 t=D[v[:,1],v[:,0]]
 return dict(id=r['pair_id'],overlap_pc=round(float((a&b).sum()*100/min(a.sum(),b.sum())),2),nearest_signed=float(t.min()),within6=int((abs(t)<=6).sum()),within12=int((abs(t)<=12).sum()))
results={};checked=set()
for path in sys.argv[2:]:
 d=P(path);gt=json.load(open(d/'gt.json'));v=json.load(open(d/'provenance.json'))
 names={}
 for file,attr in v['files'].items():
  j=attr['source'];assert j not in checked;checked.add(j)
  arr=cv2.imread(str(d/'assets'/file),cv2.IMREAD_UNCHANGED)[:,:,[2,1,0,3]]
  for n in range(attr['turns_ccw']):arr=cv2.rotate(arr,cv2.ROTATE_90_CLOCKWISE)
  assert np.array_equal(arr,im(j));names[file[:3]]=mark(j)
  assert ('exterior'in j)==file.startswith('E')
 ext=[names['E%02d'%k]for k in range(1,18)];arc=[r for r in R if mark(r['img_a'])in ext]
 assert arc==v['records']
 for k,b in enumerate(gt['backs']):assert ext[k]==names['I%02d'%b]
 assert len(set(gt['backs']))==17
 assert all(sum(x in g for g in gt['groups'])==1 for x in range(1,18))
 assert sum(gt['groups'],[]) and len(sum(gt['groups'],[]))==17
 for i in range(17):
  for j in range(17):
   assert (root(ext[i])==root(ext[j]))==any(i+1 in g and j+1 in g for g in gt['groups'])
 rv=[check(r)for r in arc];results[d.name]=dict(verified_files=len(names),relationships=len(arc),review=rv)
 print(d.name,len(arc),'within 6 range',min(e['within6']for e in rv),max(e['within6']for e in rv),'overlap max',max(e['overlap_pc']for e in rv))
P('verify.json').write_text(json.dumps(results,indent=1))
