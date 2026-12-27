"""Run from the task directory with python authoring/orient.py. Input is the generated panel provenance."""
import math,json
from pathlib import Path as P
def reconstruct(v):
 data=[]
 for r in v['records']:
  a,b=[v['ids']['E'].index(int(r['img_'+k].split('_')[0][4:]))+1 for k in 'ab']
  ta,tb=[v['files']['E%02d.png'%j]['turns_ccw'] for j in (a,b)]
  (x,y,c,s),(u,w,h,t)=r['A_action'],r['B_action']
  theta=math.degrees(math.atan2(s,c))-90*ta
  rotation=theta-math.degrees(math.atan2(t,h))+90*tb
  bearing=theta+math.degrees(math.atan2(w-y,u-x))
  data.append(((a,b),[round(k%360,5)%360 for k in (rotation,bearing)]))
 return sorted(data)
if __name__=='__main__':
 v=json.loads(P('authoring/provenance.json').read_text());print(json.dumps(reconstruct(v)))
