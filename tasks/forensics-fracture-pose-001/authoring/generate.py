"""Python 3.11.2, Pillow and NumPy. Regenerate both fixed study panels."""
from pathlib import Path as P
import zipfile,json,random,hashlib,io,sys
from PIL import Image
import numpy as np
z=P(sys.argv[1]);o=P(sys.argv[2])
assert hashlib.md5(z.read_bytes()).hexdigest()=='104561fe294ec7e2a6c8d77eb58d317f'
arc=zipfile.ZipFile(z);data='dataset_gold_standard/'
gt=json.loads(arc.read(data+'gt_all.json'))
def num(s):return int(s.split('_')[0].split('-')[1])
assert len(gt)==111
graph={}
for r in gt:
 a,b=map(num,[r['img_a'],r['img_b']])
 assert r['side']=='exterior' and a!=b
 graph.setdefault(a,set()).add(b)
 graph.setdefault(b,set()).add(a)
full=[];used=set()
for a in sorted(graph):
 if a in used:continue
 stack=[a];g=set()
 while stack:
  v=stack.pop()
  if v not in g:stack+=list(graph[v]);g.add(v)
 full.append(sorted(g));used|=g
small=[q for q in full if len(q)==3];large=[q for q in full if len(q)==4]
assert len(small)==6 and len(large)==4
for i,name in enumerate(('development','unseen')):
 group=small[i*3:i*3+3]+large[i*2:i*2+2]
 ids=sorted(sum(group,[]));d=o/name;env=d/'assets';env.mkdir(parents=True,exist_ok=True)
 assert len(ids)==len(set(ids))==17
 g={};files={}
 for side,head in [('exterior','E'),('interior','I')]:
  rng=random.Random(str(21444861+i)+head)
  m=ids.copy();rng.shuffle(m);g[head]=m
  for k,j in enumerate(m,1):
   fn=f'JDX-{j}_{side}.png';raw=arc.read(data+'dataset/'+fn)
   pic=Image.open(io.BytesIO(raw));assert pic.mode=='RGBA' and pic.size==(1024,1024)
   v=np.array(pic)
   v[v[:,:,3]==0,:3]=0
   spin=rng.randrange(4)
   n=f'{head}{k:02}.png';Image.fromarray(np.rot90(v,spin)).save(env/n,compress_level=6)
   files[n]=dict(source=fn,md5=hashlib.md5(raw).hexdigest(),turns_ccw=spin,sha256=hashlib.sha256((env/n).read_bytes()).hexdigest())
 q={'backs':[g['I'].index(j)+1 for j in g['E']],'groups':sorted([sorted(g['E'].index(x)+1 for x in l)for l in group])}
 records=[r for r in gt if num(r['img_a'])in ids]
 ref=dict(groups=group,ids=g,files=files,records=records)
 for s,b in [('gt',q),('provenance',ref)]:
  (d/(s+'.json')).write_text(json.dumps(b,indent=2)+'\n')
 print(name,len(records),sum(p.stat().st_size for p in env.glob('*')),flush=True)
