"""Rebuild from two archival scans and the published coordinate table."""
from pathlib import Path as P
import json,sys,csv,shutil
o=P(sys.argv[1]);base=P(__file__).resolve().parent
source=base/'source'
if not source.exists():
 source=P(sys.argv[2]) # extracted original 200022050 dataset directory
pages=['200022050_00010_1','200022050_00013_2']
for side,page in zip('AB',pages):
 raw=source/(page+'.jpg')
 if not raw.exists():raw=source/'images'/(page+'.jpg')
 shutil.copyfile(raw,o/(side+'.jpg'))
if (source/'review-index.json').exists():rows=json.loads((source/'review-index.json').read_text())
else:
 data=list(csv.DictReader(open(source/'200022050_coordinate.csv',encoding='utf8')))
 rows={'gt':[],'public':[],'evidence':[]}
 for side,page,indices in zip('AB',pages,[[130,168,192,301,353,394,423],[70,91,267,282,329,435,449]]):
  lines=[x for x in data if x['Image']==page]
  for i in indices:
   rec=lines[i:i+4]
   word=''.join(chr(int(x['Unicode'][2:],16)) for x in rec)
   rows['gt'].append(word)
   rows['public'].append([side,[[int(x['X'])+int(x['Width'])//2,int(x['Y'])+int(x['Height'])//2] for x in rec]])
   rows['evidence'].append([page,[x['Char ID'] for x in rec],word,i])
code='''def judge(answer,gt):
 if type(answer)!=list or len(answer)!=14:return False
 if not all(type(s)==str and len(s)==4 and all(c in 'あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん' for c in s) for s in answer):return False
 return answer == gt
'''
(o/'judge.py').write_text(code)
(o/'gt.json').write_text(json.dumps(rows['gt'],ensure_ascii=False))
(o/'meta.json').write_text(json.dumps(dict(title='Recover broken index entries from historical cursive Japanese',slug='comm-cursive-index-001',domain='D11',rule='All 14 entries of four kana each must match exactly at all 56 positions.')))
(o/'instruction.md').write_text("""Restore a damaged concordance for two pages of a historical Japanese book. The index stores short sequences of characters, not necessarily whole words. The page images A.jpg and B.jpg contain vertical cursive text. Read in context. Do not translate, modernize the historical spelling or infer missing voicing marks.

Each line below is one damaged index entry. It gives the page and four [x,y] anchors in reading order. Each anchor is the center of the annotation rectangle for one written character. It need not land on ink. Coordinates are original image pixels from the upper left, x rightward, y downward, indexed from zero. A sequence may include the end of one word and the start of the next. Map historical variant forms to standard hiragana according to their kana value. These selected positions use only the following unvoiced full-size characters, including nasal ん.

あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん

Write /workspace/answer.json as a JSON list of 14 strings, one per entry in the order below. Each string must have exactly four characters from this alphabet, without spaces or punctuation. All 56 characters must match the archival readings exactly, in order. A single wrong character fails the task. No alignment shifts are applied.

"""+'\n'.join(str(i+1)+'. '+page+' '+json.dumps(points) for i,(page,points) in enumerate(rows['public'])))
(o/'notes.md').write_text('原始标注为『日本古典籍くずし字データセット』（国文研所蔵／CODH加工）doi:10.20676/00000340，CC BY-SA 4.0。按原表 Unicode 逐字还原，框心取左上角加半宽、半高向下取整。以下列出母页、字编号、上下文、目标及页内行号。目标点不同时落入相邻框。为避免偏移，分组按图幅编号独立索引。全部 56 字均须精确匹配。公开标注不是本题独立审题记录。\n\n'+'\n\n'.join(map(str,rows['evidence'])))
