"""Recompute the support from the opposed front/back identity intersection and depth scans."""
from pathlib import Path
import json,sys,hashlib,re
import numpy as np
import cv2
t=Path(sys.argv[1])
here=Path(__file__).resolve().parent
def read(f):return json.loads(f.read_text())
old=t/'authoring/astra-xhigh'
gt=read(t/'tests/gt.json')
masks=read(here/'face-pairs.json')
orders={k:(int(L),int(D)) for k,L,D in re.findall(r'^(\d+[A-H]{2})\s+(\d+)\s+(\d+)$',(t/'instruction.md').read_text(),re.M)}
assert orders.keys()==gt['rows'].keys()==masks.keys()
trials={}
for m in read(old/'development.json')+[dict(key='xhigh')]:
    key=m['key']
    f=here/(key+'.txt') if key!='xhigh' else old/'answer.txt'
    if key!='xhigh':assert hashlib.sha256(f.read_bytes()).hexdigest()==m['answer_sha256']
    trials[key]={k:list(map(int,s)) for k,*s in (l.split() for l in f.read_text().splitlines() if l.strip())}
def disk(r):
    x=np.arange(-r,r+1)
    return (x[:,None]**2+x**2<=r*r).astype('uint8')
def support(m,r):
    return cv2.erode(m,disk(r),borderType=cv2.BORDER_CONSTANT,borderValue=0)>0
def paircount(pts,D):
    # Count distinct unordered pairs. Retain the maximum separation as witness.
    count=0
    best=-1
    for j in range(0,len(pts),128):
        u=pts[j:j+128]
        q=(u[:,None,0]-pts[:,0])**2+(u[:,None,1]-pts[:,1])**2
        count+=int((q>=D*D).sum())
        a,b=np.unravel_index(q.argmax(),q.shape)
        if q[a,b]>best:
            best=int(q[a,b])
            witness=[u[a].tolist(),pts[b].tolist()]
    return dict(centers=len(pts),pairs=count//2,max_sq=best,example=witness)
def move(row,pts,D):
    p,q=np.array(row[:4]).reshape(2,2)
    a=((pts-p)**2).sum(1)
    b=((pts-q)**2).sum(1)
    cost=np.unique(np.r_[a,b])
    lo,hi=-1,len(cost)-1
    def feasible(r):
        ys=pts[b<=r]
        for x in pts[a<=r]:
            h=np.flatnonzero(((ys-x)**2).sum(1)>=D*D)
            if len(h):return [x.tolist(),ys[h[0]].tolist()]
    while hi-lo>1:
        j=(lo+hi)//2
        if feasible(cost[j]):hi=j
        else:lo=j
    return dict(min_sq=int(cost[hi]),example=feasible(cost[hi]))
fail={name:[] for name in trials}
result={}
for k,(L,D) in orders.items():
    j=k[:-2]
    def z(side):return cv2.imread(str(t/f'environment/assets/{side}{j}_z.png'),-1).astype('int32')
    gap=z('f')+z('b')[:,::-1]-640
    assert L==masks[k][3] and D==gt['links'][k][0]
    runs=masks[k][4]
    m=np.zeros(640*640,'uint8')
    for a,b in zip(runs[::2],runs[1::2]):m[a:b]=1
    m=m.reshape(640,640)
    ok=support(m,4)
    land=(gap>=20)&(abs(gap-L)<=12)
    legal=ok&land
    zero=legal&(abs(gap-L)<=6)
    pts=np.argwhere(legal)[:,::-1]
    zp=np.argwhere(zero)[:,::-1]
    assert {str(y*640+x):int(gap[y,x])-L for x,y in pts}==gt['links'][k][2]
    hull=cv2.convexHull(zp.astype('int32')).reshape(-1,2)
    sol=paircount(hull,D)
    assert sol['pairs']>0
    entry=dict(L=L,D=D,legal=len(pts),zero=len(zp),zero_witness=sol['example'])
    special=k in ('4DA','9BG','11CE','12GB')
    if special:
        entry.update(coverage=int(m.sum()),disk=int(ok.sum()),depth_only=int(land.sum()),all_stats=paircount(pts,D),zero_stats=paircount(zp,D),trials={})
    for name,trial in trials.items():
        row=trial[k]
        u,v,a,b=row[:4]
        dist=(a-u)**2+(b-v)**2
        good=dist>=D*D
        checks=[]
        for x,y,shift in [(u,v,row[4]),(a,b,row[5])]:
            g=int(gap[y,x])
            good=bool(good and legal[y,x] and abs(shift)<=6 and abs(g-L-shift)<=6)
            checks.append(dict(x=x,y=y,t=shift,g=g,covered=int((m[y-4:y+5,x-4:x+5]*disk(4)).sum()),center=bool(m[y,x]),front=20-abs(shift),rear=max(0,20-abs(g-L-shift))))
        if not good:fail[name].append(k)
        if special:entry['trials'][name]=dict(checks=checks,dist_sq=dist,repair=move(row,pts,D),zero_repair=move(row,zp,D))
    result[k]=entry
assert set(fail['xhigh'])=={k for k,b in read(old/'report.json')['scores'].items() if not b}
print(json.dumps(dict(orders=result,failed=fail),indent=1))
