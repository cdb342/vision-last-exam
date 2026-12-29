"""Retrospective diagnostic. Standard library only for sizing. Keep seed midpoints."""
import math,json,sys
from pathlib import Path
t=Path(sys.argv[1])
def read(f):return json.loads(f.read_text())
seeds=read(t/'environment/assets/seeds.json')
def capped(rows,ratio):
    result={}
    for k,targets in seeds.items():
        result[k]=[]
        for l,u,r,b in rows[k]:
            x,y=(l+r+1)//2,(u+b+1)//2
            assert [x,y] in targets
            diameter=ratio*min(math.hypot(i-x,j-y) for i,j in targets if [i,j]!=[x,y])
            # Cap each side length at the nearest-seed distance.
            w=min(r-l,round(diameter))
            h=min(b-u,round(diameter))
            result[k].append([x-(w+1)//2,y-(h+1)//2,x+w//2,y+h//2])
    return result
if __name__=='__main__':
    sys.path.insert(0,str(t/'tests'))
    from judge import score,judge
    gt=read(t/'tests/gt.json')
    for trial in ['astra-xhigh','history-v030']:
        rows=read(t/'authoring'/trial/'answer.json')
        for ratio in [.9,1,1.1,1.2]:
            a=capped(rows,ratio)
            print(trial,ratio,[score(a[k],gt[k]) for k in gt],judge(a,gt),sum(x!=y for k in rows for x,y in zip(rows[k],a[k])))
    # Seed-only controls. Start with centered squares and clip to the image.
    for k,targets in seeds.items():
        out=[]
        for n in range(50,151):
            boxes=[]
            for x,y in targets:
                z=round(n/100*min(math.hypot(i-x,j-y) for i,j in targets if [i,j]!=[x,y]))
                boxes.append([max(0,x-(z+1)//2),max(0,y-(z+1)//2),min(400,x+z//2),min(400,y+z//2)])
            out.append((score(boxes,gt[k]),n))
        print(k,'best nearest distance only',max(out))
