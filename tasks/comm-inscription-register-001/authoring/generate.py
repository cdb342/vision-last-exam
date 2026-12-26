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
(out/'meta.json').write_text(json.dumps(dict(title='Reconstruct a diplomatic glyph register for two Greek wall inscriptions',slug='comm-inscription-register-001',source_platform='Bessarion / Sfikas et al. (DAS 2024)',source_id='Bessarion@34f693d-epigrafi2-DSC_0381',source_license='CC-BY-SA-4.0',capability='III. Super-Decoding',rule='Recover at least 24 of 27 complete inscription excerpts including their division into outlined groups.')))
(out/'instruction.md').write_text("""Reconstruct the readings of a lost Greek epigraphic register. A.jpg, B.jpg and C.jpg each have nine horizontal rows. A is from one site and B and C are from a second site. In every row the left photograph shows the original writing. The right repeats it with a thin outline around each group of letters to be read. Read only those outlined groups, from left to right. Their outlines alternate red and blue, starting with red. Ignore anything outside the outlines. The two copies have identical scale.

Give the one to four letters represented by each group in their order in the word. Watch for shared strokes, inserted or superscript letters, conventional scribal signs and cursive forms. Some excerpts contain shortened words. Do not supply missing letters from the full word. Preserve the actual spelling, even for homophones and names. Ignore accents, breathings, abbreviation bars and punctuation. Use uppercase Greek ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ with Σ for lunate and final sigma. Separate adjacent groups with one ASCII period. For example, a row containing a single Κ, a combined ΑΙ and a final Σ would read "Κ.ΑΙ.Σ".

The numbers of groups per row, from top down, are
"""+'\n'.join(counts)+"""

Here is the total number of occurrences of each letter over all 27 rows together. This is a reading aid, not a separate scoring condition.
"""+tally+"""

Write /workspace/answer.json as a JSON object with exactly the keys "A", "B", "C". Each value must be an array of nine strings in top-to-bottom order. Use one string per row with periods as shown and no spaces. At least 24 of the 27 rows must be correct in full, including the grouping.""")
(out/'judge.py').write_text("""def judge(answer,gt):
 if type(answer)!=dict or set(answer)!=set(gt):return False
 n=0
 for k,rows in gt.items():
  if type(answer[k])!=list or len(answer[k])!=9:return False
  for a,b in zip(answer[k],rows):
   if type(a)!=str or not 1<=len(a)<=64:return False
   if any(not 1<=len(v)<=4 or any(c not in 'ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ' for c in v) for v in a.split('.')):return False
   n+=int(a==b)
 return n>=24
""")
(out/'notes.md').write_text("""# 分组释读

Bessarion，Sfikas 等，DAS 2024，CC BY-SA 4.0。A 取自 epigrafi2，B 和 C 取自 DSC_0381。自每个 Word 手工多边形内筛出 Glyph 框中心，沿横向排序，要求字组串联与 Word 原始转写严格一致。两级标注出自同一项目。每个原照片段与右列的轮廓片段逐像素共用底图。坐标范围为原图裁切，右下角不包含。观察右列划分后在左列读字，先认清多次出现的合字，再用逐字统计排查异体或拼写问题。全局频次由构建程序从原转写产生。最多容许三条记录有争议。表中列出每条的原标注标识和逐组答案。

|图及行|词|原裁切|组 ID|释读|
|---|---|---|---|---|
"""+'\n'.join(log))
print(sum(f.stat().st_size for f in out.glob('*.jpg')),ans,tally)
