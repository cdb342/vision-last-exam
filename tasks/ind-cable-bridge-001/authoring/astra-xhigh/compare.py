"""Recompute disagreement details from the answer, GT, coordinates and report."""
from pathlib import Path
from PIL import Image,ImageDraw
import json,re,sys,math,itertools
def compare(t,logs):
    def read(p):return json.loads(p.read_text())
    a=read(logs/'answer.json')
    g=read(t/'tests/gt.json')
    scores=read(logs/'report.json')
    assert scores['state']=='scored' and scores['reward']==0
    if t.name.startswith('ind-'):
        bad=[k for k,v in scores['scores'].items() if not v]
        mismatches=[]
        counts=[0]*6
        for key in g:
            for idx,((ref,chain,polys),(end,probes)) in enumerate(zip(g[key],a[key]),1):
                counts[0]+=ref==end
                counts[1]+=len(chain)==len(probes)
                for j,probe in enumerate(probes):
                    blocker,x,y,u,v=probe
                    counts[2]+=blocker==chain[j]
                    counts[3]+=math.dist((x,y),(u,v))<=100
                    for delta,(xx,yy) in enumerate([(x,y),(u,v)]):
                        im=Image.new('1',(1280,960))
                        ImageDraw.Draw(im).polygon([tuple(p) for p in polys[j+delta]],fill=1)
                        def outside(x0,y0):
                            return [[x0+i,y0+r] for i in range(-4,5) for r in range(-4,5)
                                    if i*i+r*r<=16 and not im.getpixel((x0+i,y0+r))]
                        lost=outside(xx,yy)
                        counts[4]+=not lost
                        counts[5]+=49-len(lost)
                        if lost:
                            move=min((i*i+r*r,xx+i,yy+r) for i in range(-5,6) for r in range(-5,6)
                                     if not outside(xx+i,yy+r) and math.dist((xx+i,yy+r),[(u,v),(x,y)][delta])<=100)
                            pixels=[q for q in range(960) if im.getpixel((xx,q))]
                            mismatches.append(dict(tray=key,entry=idx,gap=j+1,position=['before','after'][delta],
                                submitted=[xx,yy],outside=lost,legal_one_example=list(move[1:]),column_range=[min(pixels),max(pixels)]))
        return dict(passed=dict(zip(['terminals','gap_counts','blockers','spans','disks','disk_pixels_with_multiplicity'],counts)),failed_rules=bad,misses=mismatches)
    out={}
    src=read(t/'authoring/source.json')
    for key,plants in g.items():
        points=json.loads(next(r for r in (t/'instruction.md').read_text().splitlines() if r.startswith(key+' (')).split('samples) ')[1])
        def index(groups):return {n:(i,j) for i,p in enumerate(groups) for j,leaf in enumerate(p) for n in leaf}
        ref,got=index(plants),index(a[key])
        assert set(ref)==set(got)==set(range(1,len(points)+1))
        out[key]=dict(reference_leaves=len(set(ref.values())),submitted_leaves=len(set(got.values())),samples=len(points))
        for depth,kind in [(1,'plant'),(2,'leaf')]:
            splits,merges=[],[]
            for i,j in itertools.combinations(sorted(ref),2):
                same=ref[i][:depth]==ref[j][:depth]
                together=got[i][:depth]==got[j][:depth]
                if same!=together:
                    (splits if same else merges).append([i,j])
            examples=[]
            for group,label in [(splits,'split'),(merges,'merge')]:
                if not group:continue
                i,j=group[0]
                examples.append(dict(error=label,ids=[i,j],xy=[points[i-1],points[j-1]],source_plant_leaf=[src[key]['raw_keys'][i-1],src[key]['raw_keys'][j-1]]))
            out[key][kind]=dict(false_splits=len(splits),false_merges=len(merges),examples=examples)
    return out
if __name__=='__main__':
    root=Path(__file__).resolve().parents[2]
    print(json.dumps(compare(root,Path(__file__).parent),indent=2))
