"""Export the two photographic plots, verify published labels and build the task."""
from pathlib import Path
import hashlib,sys,json,xml.etree.ElementTree as ET
from PIL import Image
o=Path(sys.argv[1]);o.mkdir(exist_ok=True)
src=Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).resolve().parent/'source'
rows=[('A','BONA_012_2019','8de0eaee613a69b863f64f71879d53e1843d00f7','cca6df7f9ac2a925d6bd43796e1eb21cb5b1f8d75b2421116154f0855492f524'),('B','NIWO_004_2018','f97d4f4dd2dfebe9b939fb3259adbe438fd27650','92d0bcc2230a5468411868234ac7096df8e9589c1f79869b4ef5ef5bf617b5c6')]
g={}
for key,n,h,pix in rows:
 xml=(src/'annotations'/(n+'.xml') if (src/'annotations').exists() else src/(n+'.xml')).read_bytes()
 assert hashlib.sha1(b'blob '+str(len(xml)).encode()+b'\0'+xml).hexdigest()==h
 z=ET.fromstring(xml);assert z.findtext('filename')==n+'.tif'
 f=src/'evaluation/RGB'/(n+'.tif')
 if not f.exists():f=src/(n+'.tif')
 if not f.exists():f=src/(key+'.png')
 a=Image.open(f)
 assert a.mode=='RGB' and a.size==(400,400)
 assert hashlib.sha256(a.tobytes()).hexdigest()==pix
 Image.frombytes(a.mode,a.size,a.tobytes()).save(o/(key+'.png'))
 g[key]=[[int(b.findtext(v)) for v in ('xmin','ymin','xmax','ymax')] for b in z.findall('object/bndbox')]
 assert all(0<=x<r<=400 and 0<=y<b<=400 for x,y,r,b in g[key])
 assert len(g[key])==len(set(map(tuple,g[key])))
assert list(map(len,g.values()))==[82,107]
import random
rng = random.Random(82107)
for items in g.values():
    rng.shuffle(items)
# A two-pixel error on each edge must preserve the original 2/5 IoU.
# The worst case is simultaneous contraction on all four edges.
def robust(box):
    l,t,r,b=box
    w,h=r-l,b-t
    return 5*max(0,w-4)*max(0,h-4) >= 2*w*h
g={k:[b for b in boxes if robust(b)] for k,boxes in g.items()}
assert list(map(len,g.values()))==[82,89]
seeds = {k: [[(l+r+1)//2, (t+b+1)//2] for l,t,r,b in boxes] for k,boxes in g.items()}
(o/'gt.json').write_text(json.dumps(g)+'\n')
(o/'seeds.json').write_text(json.dumps(seeds)+'\n')
