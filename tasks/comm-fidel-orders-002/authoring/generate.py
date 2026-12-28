from pathlib import Path as P
from PIL import Image
import hashlib,json,sys,unicodedata as ud
s=P(sys.argv[2])if len(sys.argv)>2 else P(__file__).resolve().parent/'sample'
o=P(sys.argv[1]);o.mkdir(exist_ok=True,parents=True)
records=json.load(open(s/'index.json'))
assert len(records)==16
chart=[''.join(chr(k+j)for j in range(7))for k in range(0x1200,0x1358,8) if all('SYLLABLE' in ud.name(chr(k+j),'')for j in range(7))]
table={c:str(n+1)for series in chart for n,c in enumerate(series)}
gt={};rows=[];counts=[];total=0
def runs(im):
 a=[];px=im.load()
 for x in range(im.width):
  yy=[y for y in range(im.height)if px[x,y]<128]
  if not yy:continue
  if a and a[-1][1]==x:a[-1][1]+=1;a[-1][2]+=yy
  else:a.append([x,x+1,yy])
 return [[x,X,max(v)-min(v)+1,len(v)]for x,X,v in a]
for pi,pn in enumerate('AB'):
 W,H=1640,174
 sheet=Image.new('L',(W,H*8),255);gt[pn]=[]
 for j,(k,d)in enumerate(list(records.items())[pi*8:pi*8+8]):
  file=P(d['file']).name;f=s/file;line=(s/P(d['gfile']).name).read_text().strip()
  assert file==f'test_rand_{int(k):05}.png' and d['csv'].split(',',1)[0]==file
  assert line==d['txt'].strip()==d['csv'].split(',',1)[1].strip()
  assert hashlib.sha256(f.read_bytes()).hexdigest()==d['sha256']
  im=Image.open(f).convert('L');a=runs(im);assert a==d['runs'] and len(a)==len(line)
  letters=line.replace('፡','')
  code=''.join(table[c] for c in letters)
  assert code==''.join(str(1+ord(c)%8) for c in letters)
  gt[pn].append(code)
  total+=len(code)
  rows.append(f'|{pn}{j+1}|{k}|{letters}|{code}|')
  scale=min((W-90)/im.width,(H-35)/im.height)
  r=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.NEAREST)
  sheet.paste(r,(45,j*H+(H-r.height)//2))
  ink=runs(r);assert len(ink)==len(line)
 counts.append([len(q)for q in gt[pn]])
 sheet.convert('1').save(o/(pn+'.png'),compress_level=0)
assert total==197
print(total,counts)
(o/'gt.json').write_text(json.dumps(gt))
(o/'lines.md').write_text('\n'.join(rows))
