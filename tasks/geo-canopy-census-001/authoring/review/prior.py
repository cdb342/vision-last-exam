"""Seed-only diagnostic. Count centered boxes with and without a spacing cap."""
from spacing import *
import numpy as np
from verify import bands,gold,score
for k,targets in seeds.items():
    table=[]
    for (x,y),b in zip(targets,gold[k]):
        d=np.arange(1,101)
        l=np.maximum(0,x-(d+1)//2)
        u=np.maximum(0,y-(d+1)//2)
        r=np.minimum(400,x+d//2)
        v=np.minimum(400,y+d//2)
        ok=np.zeros(100,dtype=bool)
        for i,j,m,n in bands[tuple(b)]:
            a=np.maximum(0,np.minimum(r,m)-np.maximum(l,i))*np.maximum(0,np.minimum(v,n)-np.maximum(u,j))
            ok|=7*a>=2*((r-l)*(v-u)+(m-i)*(n-j))
        table.append(ok)
    near=np.array([min(math.hypot(i-x,j-y) for i,j in targets if [i,j]!=[x,y]) for x,y in targets])
    hits=[]
    for n in range(50,151):
        d=np.minimum(np.rint(near[:,None]*n/100).astype(int),np.arange(2,101))
        m=np.array(table)[np.arange(len(targets))[:,None],d-1].sum(0)
        hits.extend((int(y),n,x+2)for x,y in enumerate(m))
    print(k,'max same-seed hits, percent, cap',max(hits),'perfect',sum(a==len(targets) for a,b,c in hits))
