"""Build bridge audit from TUM S3. Invoke with S3.zip and empty output directory."""
from cable import *
import random
out=P(sys.argv[2]);out.mkdir(exist_ok=True)
def thick(p,r):
 y,x=np.ogrid[-r:r+1,-r:r+1]
 return cv2.erode(p,np.uint8(x*x+y*y<=r*r))
def choices(p):
 y,x=np.where(p);return np.column_stack((x,y))
def anchor(p,side):
 xy=choices(thick(p,6)).tolist()
 return min(xy,key=lambda pt:(pt[0]*side,pt[1]))
def nearest(p,c):
 pts=choices(thick(p,7))
 return pts[np.argmin(np.sum((pts-c)**2,axis=1))].tolist()
randomizer=random.Random(57783)
selected=[]
for idx in sorted(r['id'] for r in a['images']):
 if len(get(idx))!=5:continue
 n,count,unconfirmed,area,width,depth,longest,gaps=stats(idx)
 if count>=6 and unconfirmed==0 and area>=1000 and width>=45 and depth>=8 and longest<=30:selected.append((idx,gaps))
randomizer.shuffle(selected)
gold={};oracle={};pins={};notes={};distances=[]
for key,(idx,gaps) in zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ',selected):
 rows=get(idx);left=list(range(5));right=left.copy()
 randomizer.shuffle(left);randomizer.shuffle(right)
 parts=[[outline(t) for t in ordered(row)] for row in rows]
 for ps in parts:
  boxes=[cv2.boundingRect(p)for p in ps]
  assert all(u[0]<v[0] and u[0]+u[2]<v[0]+v[2]for u,v in zip(boxes,boxes[1:]))
 pins[key]=[[anchor(parts[i][0],1)for i in left],[anchor(parts[i][-1],-1)for i in right]]
 for side,labels in zip(pins[key],[left,right]):
  for (x,y),index in zip(side,labels):
   assert [i for i,ps in enumerate(parts) if any(p[y,x] for p in ps)]==[index]
 oracle[key]=[];gold[key]=[]
 for i in left:
  row=rows[i];chain=[];witness=[]
  for v,j,x,y,cover,base,diameter in gaps:
   if v!=i:continue
   top,=base
   assert cover==base
   before=nearest(parts[i][j],[x,y]);after=nearest(parts[i][j+1],[x,y])
   span=math.dist(before,after);distances.append(span)
   if span>=60:print(idx,i,j,x,y,round(span,1),before,after)
   chain.append(left.index(top)+1)
   witness.append([chain[-1],*before,*after])
  oracle[key].append([right.index(i)+1,witness])
  polys=[np.rint(np.array(poly).reshape(-1,2)).astype(int).tolist()for poly in ordered(row)]
  gold[key].append([right.index(i)+1,chain,polys])
 source,=[r['file_name']for r in a['images']if r['id']==idx]
 raw=z.read('S3/JPEGImages/'+source);im=Image.open(io.BytesIO(raw))
 assert im.size==(1280,960) and not im.getexif() and not im.info.get('comment')
 (out/(key+'.jpg')).write_bytes(raw)
 notes[key]=dict(image=source,sha256=hashlib.sha256(raw).hexdigest(),left=[rows[i]['id'] for i in left],right=[rows[i]['id']for i in right])
print(len(selected),len(distances),max(distances))
for name,obj in [('gt',gold),('oracle',oracle),('pins',pins),('source',notes)]:
 (out/(name+'.json')).write_text(json.dumps(obj,separators=(',',':'))+'\n')
