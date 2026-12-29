"""Trace every seed using only the supplied PNGs and seed coordinates.
Inputs: path to solver assets. Outputs: two deterministic sets and a spacing control.
"""
import sys,json
from pathlib import Path
import numpy as np
import cv2

def trace(im,pts):
    z=im.astype('float32')
    z=cv2.GaussianBlur(z,(5,5),1.2)
    theta=np.arange(64)*np.pi/32
    v=np.stack([np.cos(theta),np.sin(theta)],1)
    out={'color':[],'valley':[],'spacing':[]}
    for p in pts:
        # Shared scale prior based on distance to the two nearest other seeds.
        nn=np.sort(np.linalg.norm(pts-p,axis=1))
        scale=np.clip(.25*(nn[1]+nn[2]),6,32)
        rs=np.arange(0,int(1.9*scale)+4)
        xy=p+v[:,None,:]*rs[None,:,None]
        colors=cv2.remap(z,xy.astype('float32'),None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        bright=colors.mean(2)
        r=rs[(rs>=.4*scale)&(rs<=1.8*scale)]
        color=np.linalg.norm(colors[:,r+2]-colors[:,r-2],axis=2)
        valley=.5*(bright[:,r+2]+bright[:,r-2])-bright[:,r]
        for name,signal in [('color',color),('valley',valley),('spacing',None)]:
            if signal is None:
                half=np.repeat(scale,2)
            else:
                penalty=((r/scale-1)/.55)**2
                strength=signal/(signal.std()+1e-6)-penalty
                radii=r[strength.argmax(1)]
                half=np.array([np.median(radii[abs(v[:,i])>.75]) for i in range(2)])
            out[name].append(np.clip(np.rint(np.r_[p-half,p+half]),0,400).astype(int).tolist())
    return out

if __name__=='__main__':
    path=Path(sys.argv[1])
    result={}
    for k,pts in json.loads((path/'seeds.json').read_text()).items():
        for name,rows in trace(cv2.imread(str(path/(k+'.png'))),np.array(pts)).items():
            result.setdefault(name,{})[k]=rows
    print(json.dumps(result,separators=(',',':')))
