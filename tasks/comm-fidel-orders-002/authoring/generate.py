from pathlib import Path as P
from PIL import Image,ImageDraw
import hashlib,json,sys,unicodedata as ud
s=P(sys.argv[2])if len(sys.argv)>2 else P(__file__).resolve().parent/'sample'
o=P(sys.argv[1]);o.mkdir(exist_ok=True,parents=True)
records=json.load(open(s/'index.json'))
assert len(records)==16
chart=[''.join(chr(k+j)for j in range(7))for k in range(0x1200,0x1358,8) if all('SYLLABLE' in ud.name(chr(k+j),'')for j in range(7))]
table={c:str(n+1)for series in chart for n,c in enumerate(series)}
gt={};rows=[];counts=[];total=0;skips=[]
excluded={'A3':{6},'A4':{6,12,14},'A5':{11},'A7':{4,5},
          'B1':{4,11},'B2':{3,13},'B3':{1,12,13},'B5':{12},'B8':{6,12}}
assert sum(map(len,excluded.values()))==17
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
  label=pn+str(j+1);omit=excluded.get(label,set())
  letters=[(c,x,X)for c,(x,X,_,_)in zip(line,a)if c!='፡']
  assert omit<=set(range(1,len(letters)+1))
  kept=[c for t,(c,_,_)in enumerate(letters,1) if t not in omit]
  code=''.join(table[c] for c in kept)
  assert code==''.join(str(1+ord(c)%8)for c in kept)
  gt[pn].append(code);total+=len(code)
  shown=''.join(c if i not in omit else '·' for i,(c,_,_) in enumerate(letters,1))
  rows.append(f'|{label}|{k}|{shown}|{code}|')
  skips.append(f'|{label}|{len(letters)}|'+(', '.join(map(str,sorted(omit))) or 'none')+f'|{len(kept)}|')
  scale=min((W-90)/im.width,(H-35)/im.height)
  r=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.NEAREST)
  sheet.paste(r,(45,j*H+(H-r.height)//2))
  ink=runs(r);assert len(ink)==len(line)
  acts=[(x,X)for (x,X,_,_),c in zip(ink,line)if c!='፡']
  draw=ImageDraw.Draw(sheet)
  for m in omit:
   a0,a1=acts[m-1]
   x=45+(a0+a1)//2;y=(j+1)*H-12
   assert min(x-45-a0,a1+45-x)>=5
   assert y>j*H+(H-r.height)//2+r.height
   draw.rectangle((x-5,y,x+5,y+5),fill=0)
 counts.append([len(q)for q in gt[pn]])
 sheet.convert('1').save(o/(pn+'.png'),compress_level=0)
assert total==199
limit=22;print(total,limit,counts)
(o/'gt.json').write_text(json.dumps(gt))
(o/'meta.json').write_text(json.dumps(dict(title='Recover the seven Ethiopic syllable orders across manuscript hands',slug='comm-fidel-orders-002',source_platform='HHD-Ethiopic / Zenodo',source_id='10.5281/zenodo.7978722, test_rand',source_license='CC-BY-4.0',capability='III. Super-Decoding',rule=f'Recover the order strings with at most {limit} single-digit edits across {total} signs.')))
(o/'instruction.md').write_text("""A collection catalogues handwritten Ethiopic by the order of each written syllable within its series. In this script the same basic letter changes shape to indicate different vowels or the sixth-order form. Recover the sequence of column numbers in each line, skipping the positions specified below. Use the actual written form even when two forms could sound alike.

A.png and B.png each show eight independent lines from top to bottom. Read each line from left to right. Count every syllabic letter once. Ignore the Ethiopic word separator ፡, including when one dot is faint or merges with the other. Ignore stray specks. Small feet, loops, internal gaps and strokes attached to a letter can distinguish the orders. Preserve fragmentary words at both ends. The scans were binarized by the source project.

Seventeen uncertain letters have been set aside. Each has a small black dash below it in the margin. The table gives their exact positions. Count from 1 in each original line, ignoring all separators but counting every letter, including the skipped ones. Omit their digits entirely from the answer. The dashes are editorial marks and do not touch the handwriting. For example, if the sequence of orders were 13562 with positions 2 and 4 set aside, return "152".

|Line|Original letters|Positions to skip|Digits to report|
|---|---|---|---|
"""+'\n'.join(skips)+"""

Here is the lookup table. Each row is a series in column order 1 through 7. For example, the printed text ማም፡ሌ would give "465". Use the columns, without copying any letters. If you transcribe a letter to Unicode first, its column in this table equals 1 + (ord(letter) % 8). All target letters belong to these rows.

|1|2|3|4|5|6|7|
|---|---|---|---|---|---|---|
"""+'\n'.join('|'+'|'.join(row)+'|'for row in chart)+f"""

Write /workspace/answer.json as a JSON object with exactly two keys "A" and "B". Each value must be a list of eight nonempty strings of digits 1 through 7 in line order. Return only the digits for the retained letters, with no placeholders. Each string may have up to 40 digits. Score each line separately by minimum edit distance. An inserted, deleted or substituted digit costs 1. To pass, the sum over all 16 lines must be at most {limit} for the {total} target letters.
""")
(o/'judge.py').write_text("""def judge(answer,gt):
 if type(answer)!=dict or set(answer)!={'A','B'}:return False
 score=0
 for k in 'AB':
  if type(answer[k])!=list or len(answer[k])!=8:return False
  for x,y in zip(answer[k],gt[k]):
   if type(x)!=str or not 1<=len(x)<=40 or any(c not in '1234567'for c in x):return False
   row=list(range(len(y)+1))
   for i,c in enumerate(x):
    new=[i+1]
    for j,d in enumerate(y):new.append(min(new[-1]+1,row[j+1]+1,row[j]+int(c!=d)))
    row=new
   score+=row[-1]
 return score<="""+str(limit)+'\n')
(o/'notes.md').write_text("""# Recovering the orders

HHD-Ethiopic, v1.0, DOI 10.5281/zenodo.7978722. Anonymous Zenodo deposit. Study by Birhanu Hailu Belay and colleagues. Images and source transcriptions under CC BY 4.0. These are enlarged, rearranged line excerpts from the random test set.

Work left to right and separate the short two-dot breaks from full-height signs. Look for recurring bases and compare them within a hand before assigning a column. The second word of A5 after the two opening letters contains the same seven-letter formation as B2 following its first separator. The two copies of the formation give the same seven order digits despite different pen angles. A2 has two nearly matching sequences ending in ሎሙ. In A6 the same final letter follows ሆ instead. In B7 compare the forms in the series of ሠ in the final two groups. The right-hand appendage of a letter should not be counted as a separate sign.

The reference values were derived from the individual ground-truth text, checked against both the CSV and aggregate text, then converted by the displayed seven-column lookup. Only the syllable order is scored. The character assignment can vary without penalty if the order is the same. Each line has one distinct horizontal band of ink columns per transcribed character, including each punctuation group. The table gives the source test_rand number. In the writing column separators have been removed and a centered dot represents a letter set aside. These letters contribute nothing to the target strings.

|Line|ID|Writing|Orders|
|---|---|---|---|
"""+'\n'.join(rows))
