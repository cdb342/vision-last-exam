from pathlib import Path as P
import numpy as np,json,os
from PIL import Image
t=P(__file__).resolve().parents[2];s=t/'environment/assets'
logs=P(__file__).parent
hi=[json.loads(r['answer']) for r in json.loads((logs/'high-history.json').read_text())]
a,b=(s/'part.ply').read_text().split('end_header')
v=int(a.split('element vertex ')[1].split()[0]);lines=b.strip().splitlines()
p=np.loadtxt(lines[:v])[:,:3];f=np.loadtxt(lines[v:],dtype=int)[:,1:]
gt=json.load(open(t/'tests/gt.json'))['poses']
obs=np.asarray(Image.open(s/'depth.png'),float)*.1
# Integer rays only. Nearest surface depth from perspective-correct interpolation.
def zbuffer(q):
 z=np.full_like(obs,np.inf)
 xy=q[:,:2]/q[:,2:]*[1075.65091572,1073.90347929]+[363.06888344,311.72159802]
 a,b,c=xy[f].transpose(1,0,2)
 lo=np.ceil(np.minimum(np.minimum(a,b),c)).astype(int);hi=np.floor(np.maximum(np.maximum(a,b),c)).astype(int)
 ba=b-a;ca=c-a
 det=ba[:,0]*ca[:,1]-ba[:,1]*ca[:,0]
 for r in range(int((hi[:,1]-lo[:,1]).max())+1):
  for k in range(int((hi[:,0]-lo[:,0]).max())+1):
   ids=np.where((hi[:,1]-lo[:,1]>=r)&(hi[:,0]-lo[:,0]>=k)&(abs(det)>1e-9))[0]
   if not len(ids):continue
   x,y=(lo[ids]+[k,r]).T
   dx,dy=x-a[ids,0],y-a[ids,1]
   h=(dx*ca[ids,1]-dy*ca[ids,0])/det[ids];g=(dy*ba[ids,0]-dx*ba[ids,1])/det[ids]
   m=(h>=0)&(g>=0)&(g+h<=1)
   zz=1/((1-h-g)/q[f[ids,0],2]+h/q[f[ids,1],2]+g/q[f[ids,2],2])
   np.minimum.at(z,(y[m],x[m]),zz[m])
 return z
out={}
for name,pose in [('GT',gt),('High1',hi[0]),('High2',hi[1]),('xhigh',json.load(open(logs/'answer.txt')))]:
 pts=[p@np.array(row['R']).reshape(3,3).T+row['t']for row in pose]
 z=np.minimum(*[zbuffer(q) for q in pts]);mask=(obs>0)&np.isfinite(z)
 dd=obs[mask]-z[mask]
 out[name]=[len(dd),int((abs(dd)<=5).sum()),*[int((dd>k).sum())for k in [5,10,20]]]
print(out);assert out==json.loads((logs/'projection-counts.json').read_text())
