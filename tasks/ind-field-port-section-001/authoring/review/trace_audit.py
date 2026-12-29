"""Independent exact grid search. Run with the task directory as argument."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
task=Path(sys.argv[1])
here=Path(__file__).resolve().parent
old=task/'authoring/astra-xhigh'
def read(f):return json.loads(f.read_text())
gt=read(task/'tests/gt.json')
def valid(p,q,r):
    x,y=r-p
    u,v=q-p
    norm=x*x+y*y
    dot=x*u+y*v
    return bool(0<dot<norm and 4*(x*v-y*u)**2<=25*norm)
def sites(key):
    runs=gt['sites'][key]
    j=np.concatenate([np.arange(a,b) for a,b in zip(runs[::2],runs[1::2])])
    return np.column_stack([j%720,j//720]).astype(np.int64)
def solve(name,x):
    opts=[]
    for part,p in zip(gt['cuts'][name],x):
        points=sites(part)
        d=((points-p)**2).sum(1)
        ix=np.argsort(d,kind='stable')
        opts.append((points[ix],d[ix]))
    lower=[int(d[0]) for _,d in opts]
    result=dict(original=x.tolist(),line_ok=valid(*x),min_sq=lower)
    if max(lower)==0 and result['line_ok']:
        return result
    def seek(s):
        (P,Q,R)=[a[:np.searchsorted(d,s,side='right')] for a,d in opts]
        # The foot must be inside the segment. Its y must be between
        # the endpoint y values. Integer centers outside this band by
        # three pixels cannot be within 2.5 pixels of that foot.
        Q=Q[(Q[:,1]>=min(P[:,1].min(),R[:,1].min())-2)&
            (Q[:,1]<=max(P[:,1].max(),R[:,1].max())+2)]
        if not len(Q):return None
        # For each P, sort directions toward R. A line through P within
        # 2.5 px of Q must lie in a cone of half-angle asin(2.5/|Q-P|).
        # Include a numerical guard and verify all candidates by integer arithmetic.
        for p in P:
            u,v=(Q-p).T
            i,j=(R-p).T
            angles=np.arctan2(j,i)
            ix=np.argsort(angles)
            a=angles[ix]
            a=np.r_[a-2*np.pi,a,a+2*np.pi]
            center=np.arctan2(v,u)
            half=np.arcsin(2.5/np.maximum(2.5,np.hypot(u,v)))+1e-8
            lo=a.searchsorted(center-half)
            hi=a.searchsorted(center+half,'right')
            for qi in np.flatnonzero(hi>lo):
                for ri in ix[np.arange(lo[qi],hi[qi])%len(ix)]:
                    if valid(p,Q[qi],R[ri]):return np.array([p,Q[qi],R[ri]])
    cap=max(1,max(lower))
    while (ans:=seek(cap)) is None:cap*=2
    lo=max(lower)-1
    while cap-lo>1:
        m=(lo+cap)//2
        hit=seek(m)
        if hit is None:lo=m
        else:cap,ans=m,hit
    assert valid(*ans) and max(((ans-x)**2).sum(1))==cap
    assert cap==max(lower) or seek(cap-1) is None
    return result|dict(optimal_sq=cap,repair=ans.tolist())
reports={}
for m in read(old/'development.json')+[dict(key='xhigh')]:
    key=m['key']
    f=here/(key+'.txt') if key!='xhigh' else old/'answer.txt'
    if key!='xhigh':assert hashlib.sha256(f.read_bytes()).hexdigest()==m['answer_sha256']
    rows={k:solve(k,np.array(a,dtype=np.int64).reshape(3,2)) for k,*a in (s.split() for s in f.read_text().splitlines() if s.strip())}
    assert set(rows)==set(gt['rows'])
    errors={k:r for k,r in rows.items() if 'repair' in r}
    if key=='xhigh':assert set(errors)=={k for k,v in read(old/'report.json')['scores'].items() if not v}
    reports[key]=dict(aligned=sum(r['line_ok'] for r in rows.values()),failed=errors)
for k in ("7EFI","7AFI"):
    p,q,r=map(sites,gt["cuts"][k])
    near=q[((q-[321,226])**2).sum(1)<4900]
    assert len(near)==1505 and near[:,1].max()==217
    assert min(p[:,1].min(),r[:,1].min())>=220
    assert reports["xhigh"]["failed"][k]["optimal_sq"]==4900
print(json.dumps(reports,indent=1))
