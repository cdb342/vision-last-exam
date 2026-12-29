"""Centered rectangle controls under v0.4.0. No access to pixels."""
from verify import *
def controls():
    for k,refs in gold.items():
        w,h=np.mgrid[2:101,2:101].reshape(2,-1)
        x1,y1,x2,y2=(w+1)//2,(h+1)//2,w//2,h//2
        lo,hi=0,len(w)
        totals=np.zeros_like(w)
        full=np.ones_like(w,dtype=bool)
        def accepts(px,py,b,idx):
            # Clipped fixed templates, midpoint rounded half up before clipping.
            x=np.maximum(0,px-x1[idx])
            y=np.maximum(0,py-y1[idx])
            u=np.minimum(400,px+x2[idx])
            v=np.minimum(400,py+y2[idx])
            ar=(u-x)*(v-y)
            out=np.zeros_like(x,dtype=bool)
            for i,j,a,c in bands[tuple(b)]:
                hit=np.maximum(0,np.minimum(u,a)-np.maximum(i,x))*np.maximum(0,np.minimum(v,c)-np.maximum(j,y))
                out|=7*hit>=2*(ar+(a-i)*(c-j))
            return out
        for (px,py),b in zip(seeds[k],refs):
            totals+=accepts(px,py,b,slice(None))
        j=int(totals.argmax())
        print(k,'best direct',int(totals[j]),int(w[j]),int(h[j]))
        # Necessary condition for arbitrary matching: every reference must
        # have some edge. Test extremal areas first to prune candidates.
        for b in sorted(refs,key=area)[::len(refs)-1]+sorted(refs,key=area):
            ix=np.flatnonzero(full)
            if not len(ix):break
            # Even with clipping a reference can only qualify if its area
            # is >= 40% of the prediction and vice versa.
            lo=min(area(a) for a in bands[tuple(b)])
            hi=max(area(a) for a in bands[tuple(b)])
            can=np.zeros_like(ix,dtype=bool)
            for px,py in seeds[k]:
                cand=np.flatnonzero(~can)
                j=ix[cand]
                if not len(j):break
                x=np.maximum(0,px-x1[j])
                y=np.maximum(0,py-y1[j])
                u=np.minimum(400,px+x2[j])
                v=np.minimum(400,py+y2[j])
                ar=(u-x)*(v-y)
                near=(x<b[2]+2)&(u>b[0]-2)&(y<b[3]+2)&(v>b[1]-2)&(2*ar<=5*hi)&(5*ar>=2*lo)
                if near.any():can[cand[near]]=accepts(px,py,b,j[near])
            full[ix]=can
        wins=[]
        for j in np.flatnonzero(full):
            rows=[[max(0,x-x1[j]),max(0,y-y1[j]),min(400,x+x2[j]),min(400,y+y2[j])] for x,y in seeds[k]]
            if len(set(map(tuple,rows)))==len(refs) and score(rows,refs)==len(refs):wins.append([int(w[j]),int(h[j])])
        print(k,'templates',len(w),'survive necessary condition',int(full.sum()),'perfect',wins)
if __name__=='__main__':controls()
