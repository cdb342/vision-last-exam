"""Independently enumerate the tolerance band and check the released matching routine."""
from pathlib import Path
from itertools import product
from fractions import Fraction
import sys,json,tempfile,subprocess
import numpy as np
here=Path(__file__).resolve().parent
t=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(t/'tests'))
from judge import score,judge,qualifies

def read(f):return json.loads(f.read_text())
gold=read(t/'tests/gt.json')
old=read(t/'authoring/original.json')
seeds=read(t/'environment/assets/seeds.json')
def area(a):return (a[2]-a[0])*(a[3]-a[1])
def overlap(a,b):return max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
def iou(a,b):
    n=overlap(a,b)
    return Fraction(n,area(a)+area(b)-n)
def mid(a):return [(a[0]+a[2]+1)//2,(a[1]+a[3]+1)//2]
def variants(b,r):
    # Independent full enumeration with no precomputed axis ranges.
    for delta in product(range(-r,r+1),repeat=4):
        x,y,u,v=a=tuple(i+j for i,j in zip(b,delta))
        if 0<=x<u<=400 and 0<=y<v<=400 and mid(a)==mid(b):yield a
bands={tuple(b):list(variants(b,2)) for rows in gold.values() for b in rows}
def best(a,b):return max(iou(a,z) for z in bands[tuple(b)])
def allowed(a,b):
    x,y,u,v=b
    if not overlap(a,(x-2,y-2,u+2,v+2)):return False
    return best(a,b)>=Fraction(2,5)
def independent(rows,refs):
    m=np.array([[allowed(a,b) for b in refs]for a in rows])
    # Find augmenting paths breadth-first with alternating assignment.
    assigned={}
    for root in range(len(rows)):
        seen={root:None}
        queue=[root]
        for i in queue:
            for j in np.flatnonzero(m[i]):
                if j not in assigned:
                    while True:
                        assigned[j]=i
                        if i==root:break
                        i,j=seen[i]
                    break
                a=assigned[j]
                if a not in seen:
                    seen[a]=(i,j)
                    queue.append(a)
            else:continue
            break
    return len(assigned)
def matches(boxes):
    counts={}
    for k,rows in boxes.items():
        counts[k]=independent(rows,gold[k])
        assert counts[k]==score(rows,gold[k])
    return counts
def groups(k,b):
    small=min(b[2]-b[0],b[3]-b[1])<=15
    shared=any(overlap(b,z)>0 and z!=b for z in old[k])
    return ['all']+['small']*small+['overlap']*shared+['both']*(small and shared)
def test():
    coverage={k:[0,0,0] for k in ['all','small','overlap','both']}
    for k,rows in gold.items():
        assert list(map(mid,rows))==seeds[k]
        for b in rows:
            cases=list(variants(b,4))
            for h in groups(k,b):
                row=coverage[h]
                row[0]+=1
                row[1]+=len(cases)
                row[2]+=sum(qualifies(a,b) for a in cases)
    print('midpoint-preserving 4px [targets, tests, passes]',coverage)
    for name,run in {**read(here/'traces.json'),'historical':read(t/'authoring/history-v030/answer.json')}.items():
        fields={h:[] for h in coverage}
        for k,rows in gold.items():
            for a,b in zip(run[k],rows):
                for h in groups(k,b):fields[h].append((iou(a,b)>=Fraction(2,5),allowed(a,b)))
        print(name,matches(run),{h:np.sum(rows,0).tolist() for h,rows in fields.items()})
    for k,refs in gold.items():
        # All square sizes, with both half-pixel rounding conventions.
        results=[]
        for d,flip in product(range(2,101),range(2)):
            half=(d+flip)//2
            rows=[[max(0,x-half),max(0,y-half),min(400,x+d-half),min(400,y+d-half)] for x,y in seeds[k]]
            results.append((score(rows,refs),d,flip))
        print('square',k,max(results))
    with tempfile.TemporaryDirectory() as name:
        f=Path(name)/'answer.json'
        def grade(s):
            if f.exists():f.unlink()
            if s is not None:f.write_text(s)
            subprocess.run([sys.executable,'-B',t/'tests/evaluate.py',f,name],check=True)
            return read(Path(name)/'report.json')['reward']
        assert grade(json.dumps(gold))==1
        assert grade(json.dumps({k:list(reversed(v))for k,v in gold.items()}))==1
        for bad in [None,'', '{}','[]','{"A":[],"A":[],"B":[]}', 'NaN', '{',' '*1048577]:
            assert grade(bad)==0
        for k,v in gold.items():
            for rep in (v[:-1],v+v[:1],[v[1]]+v[1:],[[False,0,2,2]]+v[1:],[[0,0,1.0,1]]+v[1:],[[0,0,0,0]]+v[1:]):
                assert grade(json.dumps(gold|{k:rep}))==0
            for j in range(len(v)):
                assert not judge(gold|{k:v[:j]+[[0,0,1,1]]+v[j+1:]},gold)
        example=[87,73,111,91]
        b=[91,76,106,87]
        print('B 99 82',str(iou(example,b)),str(iou(example,b[:3]+[88])),str(best(example,b)))
        for z in (b,b[:3]+[88]):assert qualifies(example,z)
        print('valid, reversed, 20 invalid and 171 replacements passed')
if __name__=='__main__':test()
