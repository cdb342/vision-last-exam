import sys,json,itertools
import numpy as np
from pathlib import Path as P
base=P(__file__).parent
gt=json.loads((base/'gt.json').read_text())
X=np.load(base/'vertices.npy',allow_pickle=False).astype(float)
I=np.eye(3)
def unique(pairs):
 d=dict(pairs)
 if len(d)!=len(pairs):raise ValueError('duplicate key')
 return d
def mat(o):
 if not isinstance(o,dict) or set(o)!={'R','t'}:raise ValueError('pose keys')
 for k,n in [('R',9),('t',3)]:
  if type(o[k])!=list or len(o[k])!=n or any(type(v)not in(int,float)for v in o[k]):raise ValueError(k)
 R=np.array(o['R'],float).reshape(3,3);t=np.array(o['t'],float)
 if not np.isfinite(t).all()or not np.isfinite(R).all()or abs(R).max()>2 or abs(t).max()>1e6:raise ValueError('numeric range')
 if abs(np.linalg.det(R)-1)>1e-4 or np.linalg.norm(R.T@R-I)>1e-4:raise ValueError('invalid rotation')
 return R,t
def dist(o,ref):
 r,t=mat(o);u,v=mat(ref)
 return float(min(np.linalg.norm(X@(r-u@s[:3,:3]).T+(t-v-u@s[:3,3]),axis=1).max()for s in [np.eye(4)]+[np.reshape(a,(4,4)) for a in gt['sym']]))
def grade(text):
 a=json.loads(text,object_pairs_hook=unique)
 n=len(gt['poses'])
 if type(a)!=list or len(a)!=n:raise ValueError('wrong pose count')
 M=[[dist(o,p)for p in gt['poses']]for o in a]
 e,idx=min((max(M[i][j]for i,j in enumerate(p)),p)for p in itertools.permutations(range(n)))
 return dict(reward=int(e<gt['diameter']*.1),pairwise_mm=M,assignment=idx,bottleneck_mm=e,percent_d=100*e/gt['diameter'],all_pass_pct=[j for j in range(5,51,5)if e<gt['diameter']*j/100])
if __name__=='__main__':
 a,log=map(P,sys.argv[1:])
 try:
  if a.is_symlink()or not a.is_file()or a.stat().st_size>65536:raise ValueError('missing or invalid file')
  result=grade(a.read_text(encoding='utf8'))
 except (OSError,ValueError,RecursionError,OverflowError,TypeError)as exc:result=dict(reward=0,error=str(exc)[:160])
 (log/'report.json').write_text(json.dumps(result,indent=2))
 (log/'reward.txt').write_text(str(result['reward'])+'\n')
