"""Enumerate all integer 3 px edge changes. Check the reference uncertainty."""
import sys,itertools
from verify import gold,qualifies,mid,groups
count={k:[0,0,0,0] for k in ('all','small','overlap','both')}
for k,boxes in gold.items():
    for b in boxes:
        record=[0,0,0,0]
        for d in itertools.product(range(-3,4),repeat=4):
            x,y,u,v=a=[p+q for p,q in zip(b,d)]
            if not (0<=x<u<=400 and 0<=y<v<=400):continue
            same=mid(a)==mid(b)
            ok=qualifies(a,b)
            record[0]+=1
            record[1]+=ok
            record[2]+=same
            record[3]+=same and ok
        for name in groups(k,b):count[name]=[a+b for a,b in zip(count[name],record)]
print('3px [valid, passed, seed-preserving, passed]',count)
