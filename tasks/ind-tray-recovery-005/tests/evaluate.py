import sys,json,re,bisect,math
from pathlib import Path

def inside(mask,x,y,w,h):
    return 0 <= x < w and 0 <= y < h and bisect.bisect_right(mask,y*w+x)%2 == 1

def integer(x):
    if not re.fullmatch(r"-?[0-9]+",x): raise ValueError
    return int(x)

def grade(g,a):
    x=list(map(integer,a))
    if len(x)!=12:raise ValueError
    pts=[]
    ok={}
    for j,code in enumerate(('AB','BC','CA')):
        pair=[]
        for cam,(u,v) in zip(code, (x[4*j:4*j+2],x[4*j+2:4*j+4])):
            p=g['valid'][cam].get(str(v*720+u)) if 0<=u<720 and 0<=v<540 else None
            ok[code+':'+cam]=p is not None
            if p is None:continue
            K,R,T,scale=g['cal'][cam]
            z=p*scale
            vec=[(u-K[2])*z/K[0],(v-K[5])*z/K[4],z]
            pair.append([sum(R[3*k+i]*(vec[k]-T[k])for k in range(3))for i in range(3)])
        if len(pair)!=2:continue
        ok[code+'_closure']=math.dist(*pair)<=3.0
        pts.append(pair)
    if len(pts)==3:
        import itertools
        def normal(p,q,r):
            x,y,z=[i-j for i,j in zip(q,p)]
            a,b,c=[i-j for i,j in zip(r,p)]
            return (y*c-z*b,z*a-x*c,x*b-y*a)
        ref=normal(*[[(i+j)/2 for i,j in zip(*pair)]for pair in pts])
        cases=list(itertools.product(*pts))
        normals=[normal(*case)for case in cases]
        ok['spacing']=all(math.dist(q[i-1],q[i])>=g['edge']for q in cases for i in range(3))
        ok['area']=all(math.hypot(*v)>=2*g['area'] for v in normals)
        ok['stability']=math.hypot(*ref)>0 and all(sum(i*j for i,j in zip(n,ref))>=math.cos(math.radians(6))*math.hypot(*n)*math.hypot(*ref) for n in normals)
    return ok

def evaluate(gt,answer):
    lines=answer.strip().splitlines()
    if len(lines)!=1: raise ValueError
    fields=lines[0].split()
    if fields[0]!=next(iter(gt['rows'])): raise ValueError
    checks=grade(gt,fields[1:])
    return dict(reward=int(bool(checks) and all(checks.values())),checks=checks)

if __name__=="__main__":
    p,out=map(Path,sys.argv[1:])
    out.mkdir(parents=True,exist_ok=True)
    gt=json.loads(Path(__file__).with_name("gt.json").read_text())
    try:
        if p.is_symlink() or not p.is_file() or p.stat().st_size>1024: raise ValueError
        report=evaluate(gt,p.read_text("utf8"))
    except (ValueError,IndexError,KeyError,OverflowError,OSError):
        report=dict(reward=0,error="missing or malformed answer")
    (out/"report.json").write_text(json.dumps(report))
    (out/"reward.txt").write_text(str(report["reward"])+chr(10))
