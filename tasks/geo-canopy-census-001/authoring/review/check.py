"""Compare precomputed RGB tracings, controls and historical Astra with source boxes."""
from pathlib import Path
import sys,json,itertools
from functools import lru_cache
import numpy as np
here=Path(__file__).resolve().parent
t=Path(sys.argv[1])
def read(f):return json.loads(f.read_text())
gold=read(t/'tests/gt.json')
old=read(t/'authoring/original.json')
seeds=read(t/'environment/assets/seeds.json')
runs=read(here/'traces.json')
runs['Astra']=read(t/'authoring/history-v030/answer.json')
def overlap(a,b):
    return max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
def area(a):return (a[2]-a[0])*(a[3]-a[1])
def iou(a,b):
    i=overlap(a,b)
    return i/(area(a)+area(b)-i)
def mid(a):return [(a[0]+a[2]+1)//2,(a[1]+a[3]+1)//2]
@lru_cache(None)
def variants(a,r):
    return [b for d in itertools.product(range(-r,r+1),repeat=4) if min(b:=[x+y for x,y in zip(a,d)])>=0 and max(b)<=400 and mid(b)==mid(a)]
def score(rows,gt,r):
    graph=[[j for j,b in enumerate(gt) if overlap(a,b)>0 and any(iou(a,z)>=.4 for z in variants(tuple(b),r))] for a in rows]
    owner={}
    def add(i,seen):
        for j in graph[i]:
            if j in seen:continue
            seen.add(j)
            if j not in owner or add(owner[j],seen):
                owner[j]=i
                return True
        return False
    return sum(add(i,set()) for i in range(len(rows)))
for name,run in runs.items():
    details=[]
    for k,gt in gold.items():
        assert list(map(mid,gt))==seeds[k]
        rows=run[k]
        assert len(set(map(tuple,rows)))==len(gt)
        print(name,k,'matching r=0,1,2',*[score(rows,gt,r) for r in range(3)])
        for p,a,b in zip(seeds[k],rows,gt):
            small=min(b[2]-b[0],b[3]-b[1])<=15
            shared=any(overlap(b,z)>0 and z!=b for z in old[k])
            details.append((small,shared,max(abs(x-y) for x,y in zip(a,b)),iou(a,b)))
            if k=='B' and p==[99,82]:
                print('example',a,b,round(iou(a,b),4),round(iou(a,b[:3]+[88]),4))
    for s,h in [(None,None),(True,None),(None,True),(True,True),(False,None)]:
        data=[a[2:] for a in details if (s is None or s==a[0]) and (h is None or h==a[1])]
        e,i=np.array(data).T
        print(s,h,len(i),int(sum(i>=.4)),int(sum(e<=2)),np.percentile(e,[50,90]))
for k,gt in gold.items():
    for r in range(3):
        print('fixed',k,r,max((score([[max(0,x-d//2),max(0,y-d//2),min(400,x+(d+1)//2),min(400,y+(d+1)//2)] for x,y in seeds[k]],gt,r),d) for d in range(2,101)))
