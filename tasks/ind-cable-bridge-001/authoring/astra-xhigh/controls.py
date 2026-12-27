"""Exercise the evaluator as a separate process. Pass the path of the task."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import json,sys,re,subprocess,random,math
root=Path(sys.argv[1]).resolve()
code=root/'tests/evaluate.py'
text=(root/'instruction.md').read_text()
truth=json.loads((root/'solution/solve.sh').read_text().splitlines()[-2])
cable=root.name.startswith('ind-')
cases={}
def add(name,answer,score=0):
    cases[name]=(json.dumps(answer,separators=(',',':')).encode(),score)
def raw(name,value,score=0):
    cases[name]=(value,score)
def change(name,fn,score=0):
    a=deepcopy(truth)
    fn(a['A'])
    add(name,a,score)
add('reference',truth,1)
add('reversed_object',dict(reversed(list(truth.items()))),1)
add('missing_plate',{k:v for k,v in truth.items() if k!='A'})
add('extra_plate',dict(truth,Z=[]))
add('space_suffix',{**truth,'A ':truth['A']})
for name,value in [('missing',None),('empty',b''),('whitespace',b'\n'),('symlink','link'),('bad_utf8',b'\xff'),('bad_json',b'{'),('null',b'null'),('top_array',b'[]'),('too_deep',b'['*2000+b']'*2000)]:
    raw(name,value)
ref=cases['reference'][0]
raw('duplicate_key',b'{"A":0,'+ref[1:])
raw('duplicate_key_reversed',ref[:-1]+b',"A":0}')
raw('at_size_limit',ref.ljust(65536),1)
raw('over_size_limit',ref.ljust(65537))
for v in (b'NaN',b'Infinity',b'-Infinity',b'null',b'true',b'1.0',b'1e999',b'{}',b'"1"',b'[]',b'0',b'-1'):
    raw('nested_'+v.decode(),re.sub(rb'(?<=[\[,])1(?=[,\]])',v,ref,count=1))
change('missing_group',lambda a:a.pop())
change('extra_group',lambda a:a.append([]))
change('wrong_type',lambda a:a.__setitem__(0,None))
rng=random.Random(97831)
blind={}
if cable:
    for row in text.splitlines():
        if ' LEFT [[' not in row:continue
        k,rest=row.split(' LEFT ')
        left,right=map(json.loads,rest.split(' RIGHT '))
        free=list(range(len(right)))
        blind[k]=[]
        for pt in left:
            pos=min(free,key=lambda j:math.dist(pt,right[j]))
            free.remove(pos)
            blind[k].append([pos+1,[]])
    assert len(blind)==9
    change('duplicate_exit',lambda a:a[0].__setitem__(0,a[1][0]))
    def swap(a): a[0][0],a[1][0]=a[1][0],a[0][0]
    change('swap_exits',swap)
    change('change_blocker',lambda a:a[0][1][0].__setitem__(0,1))
    change('swap_order',lambda a:a[0][1].reverse())
    change('missing_gap',lambda a:a[0][1].pop())
    change('extra_gap',lambda a:a[0][1].append(a[0][1][0]))
    change('bad_coordinate',lambda a:a[0][1][0].__setitem__(1,-1))
    change('giant_coordinate',lambda a:a[0][1][0].__setitem__(1,10**100))
    change('coincident_probes',lambda a:a[0][1][0].__setitem__(slice(1,3),a[0][1][0][3:]))
    change('reversed_probes',lambda a:a[0][1][0].__setitem__(slice(1,5),a[0][1][0][3:]+a[0][1][0][1:3]))
    from PIL import Image,ImageDraw
    gold=json.loads((root/'tests/gt.json').read_text())
    def usable(poly,x,y):
        im=Image.new('1',(1280,960))
        ImageDraw.Draw(im).polygon([tuple(pt) for pt in poly],fill=1)
        return [(x+i,y+j) for i in range(-80,81) for j in range(-80,81)
                if im.getpixel((x+i,y+j)) and all(im.getpixel((x+i+a,y+j+b)) for a in range(-4,5) for b in range(-4,5) if a*a+b*b<=16)]
    first=truth['A'][0][1][0]
    top,x,y,u,v=first
    p,q=gold['A'][0][2][:2]
    before=usable(p,x,y);after=set(usable(q,u,v))
    exact=next([top,i,j,i+dx,j+dy] for i,j in before for dx,dy in [(100,0),(96,-28),(80,-60),(60,-80),(96,28)] if (i+dx,j+dy) in after)
    change('span_100',lambda a:a[0][1].__setitem__(0,exact),1)
    beyond=next([top,i,j,i+dx,j+dy] for i,j in before for dx,dy in [(101,0),(97,-28),(81,-60),(61,-80),(97,28),(96,-29),(80,-61),(60,-81),(96,29)] if (i+dx,j+dy) in after)
    change('span_above_100',lambda a:a[0][1].__setitem__(0,beyond))
    change('alternate_probe',lambda a:a[0][1][0].__setitem__(1,x+1),1)
    inside=set(before)
    from itertools import product
    im=Image.new('1',(1280,960))
    ImageDraw.Draw(im).polygon([tuple(pt) for pt in p],fill=1)
    edge=next((i,j) for i,j in product(range(x-20,x+21),range(y-20,y+21)) if im.getpixel((i,j)) and (i,j) not in inside)
    change('center_inside_disk_protrudes',lambda a:a[0][1][0].__setitem__(slice(1,3),edge))
else:
    for row in text.splitlines():
        if ' samples) [[' not in row:continue
        points=json.loads(row.split('samples) ')[1])
        ids=sorted(range(1,len(points)+1),key=lambda j:points[j-1][1])
        blind[row[0]]=[[[item] for item in ids[i*len(ids)//3:(i+1)*len(ids)//3]] for i in range(3)]
    assert len(blind)==4
    shuffled=deepcopy(truth)
    for plants in shuffled.values():
        rng.shuffle(plants)
        for plant in plants:
            rng.shuffle(plant)
            for leaf in plant:rng.shuffle(leaf)
    add('shuffled_all_levels',shuffled,1)
    change('duplicate_sample',lambda a:a[0][0].append(a[1][0][0]))
    change('remove_sample',lambda a:a[0][0].pop())
    change('out_of_bounds',lambda a:a[0][0].__setitem__(0,999))
    change('empty_leaf',lambda a:a[0].append([]))
    change('merge_two_leaves',lambda a:a[0][0].extend(a[0].pop()))
    change('split_leaf',lambda a:a[0].append([a[0][0].pop()]))
    change('correct_leaves_wrong_parent',lambda a:a[0].append(a[1].pop()))
    def swap(a): a[0][0][0],a[0][1][0]=a[0][1][0],a[0][0][0]
    change('swap_two_samples',swap)
add('prompt_only_geometry',blind)
results={}
with TemporaryDirectory() as name:
    d=Path(name)
    (d/'valid').write_bytes(ref)
    for key,(payload,expected) in cases.items():
        a=d/'answer.json'
        a.unlink(missing_ok=True)
        if payload=='link':a.symlink_to(d/'valid')
        elif payload is not None:a.write_bytes(payload)
        log=d/key
        subprocess.run([sys.executable,'-B',str(code),str(a),str(log)],check=True)
        results[key]=int((log/'reward.txt').read_text())
        assert results[key]==expected==json.loads((log/'report.json').read_text())['reward'],key
print(json.dumps(results))
