"""Build the wall-letter index. Original photographs and PAGE data CC BY-SA 4.0."""
import sys,json,shutil,xml.etree.ElementTree as E
from pathlib import Path as P
from PIL import Image,ImageDraw,ImageOps
out=P(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
src=P(sys.argv[2]) if len(sys.argv)>2 else P(__file__).resolve().parent
if not (src/'5.xml').exists():src=src/'sample'
def key(w):return w.findtext('{*}TextEquiv/{*}Unicode','') or ''
def pts(w):return [tuple(map(int,k.split(','))) for k in w.find('{*}Coords').get('points').split()]
def box(w):
 x,y=zip(*pts(w));return (min(x),min(y),max(x),max(y))
def ctr(w):
 l,t,r,b=box(w);return (l+r)/2,(t+b)/2
def link(f):
 p=E.parse(f);d={}
 for w in p.findall('.//{*}Word'):
  if not key(w):continue
  poly=pts(w);l,t,r,b=box(w);draw=Image.new('1',(r-l+1,b-t+1));ImageDraw.Draw(draw).polygon([(x-l,y-t) for x,y in poly],fill=1)
  g=[]
  for z in p.findall('.//{*}Glyph'):
   a,h=ctr(z)
   if l<=a<=r and t<=h<=b and draw.getpixel((a-l,h-t)):g.append(z)
  g=sorted(g,key=ctr)
  if ''.join(key(z) for z in g)==key(w) and all(key(z) for z in g):d[w]=g
 return d
import collections
plates={'A':(5,[415,555,514,464,568,556,664,618,278]),
        'B':(12,[50,103,54,105,184,154,643,645,647]),
        'C':(12,[224,174,661,667,670,671,223,680,687])}
ans={};log=[];counts=[];alphabet='ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ'
for code,(page,words) in plates.items():
 slots=[];ans[code]=[];d=link(src/f'{page}.xml')
 fname=out/(code+'.jpg');stored=src/fname.name
 if stored.exists():shutil.copyfile(stored,fname)
 else:
  im=Image.open(src/f'{page}.jpg');meta=E.parse(src/f'{page}.xml').find('.//{*}Page')
  assert im.size==(int(meta.get('imageWidth')),int(meta.get('imageHeight')))
  plate=Image.new('RGB',(1580,2160),'#162336')
 for ix,num in enumerate(words):
  ((w,g),)=[(w,g) for w,g in d.items() if w.get('id')=='r'+str(num)]
  assert all(z in alphabet for z in key(w)) and all(1<=len(key(v))<=4 for v in g)
  assert len(set(ctr(v)[0] for v in g))==len(g)
  text='.'.join(key(v) for v in g)
  ans[code].append(text);slots.append(str(len(g)))
  l=min(box(v)[0] for v in g)-20;t=min(box(v)[1] for v in g)-14
  r=max(box(v)[2] for v in g)+20;b=max(box(v)[3] for v in g)+14
  if not stored.exists():
   assert 0<=l<r<=im.width and 0<=t<b<=im.height
   q=ImageOps.autocontrast(im.crop((l,t,r,b)).convert('L'),cutoff=1).convert('RGB')
   scale=min(755/q.width,220/q.height,1.9)
   q=q.resize((round(q.width*scale),round(q.height*scale)),Image.Resampling.LANCZOS)
   x=(790-q.width)//2;y=240*ix+(240-q.height)//2
   plate.paste(q,(x,y))
   draw=ImageDraw.Draw(q)
   for j,z in enumerate(g):
    poly=[(round((a-l)*q.width/(r-l)),round((h-t)*q.height/(b-t))) for a,h in pts(z)]
    draw.line(poly+[poly[0]],fill=('#e92635','#167bfc')[j%2],width=2)
   plate.paste(q,(790+x,y))
   if ix:ImageDraw.Draw(plate).line([(0,ix*240),(1579,ix*240)],fill='#637182',width=1)
  log.append(f"|{code}{ix+1}|{w.get('id')}|{l},{t},{r},{b}|{','.join(v.get('id') for v in g)}|{text}|")
 counts.append(f"{code}   "+' '.join(slots))
 if not stored.exists():plate.save(fname,quality=84,subsampling=2,optimize=True)
 assert Image.open(fname).size==(1580,2160) and not Image.open(fname).getexif()
allletters=collections.Counter(''.join(u for v in ans.values() for u in v))
tally=' '.join(c+str(allletters[c]) for c in alphabet if allletters[c])
(out/'gt.json').write_text(json.dumps(ans,ensure_ascii=False))
