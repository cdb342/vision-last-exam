from PIL import Image,ImageDraw
import numpy as np
def raster(p):
 if type(p)!=list or not 3<=len(p)<=1200:return None
 if any(type(v)!=list or len(v)!=2 or type(v[0])!=int or type(v[1])!=int or not (0<=v[0]<752 and 0<=v[1]<264) for v in p):return None
 a=Image.new('L',(752,264))
 ImageDraw.Draw(a).polygon([tuple(v) for v in p],fill=1)
 return np.asarray(a,dtype=bool)
def score(a,b):
 preds=[raster(p) for p in a];refs=[raster(p) for p in b]
 if any(v is None for v in preds):return -1
 edges=[[i for i,y in enumerate(refs) if 2*int(np.count_nonzero(x&y))>=int(np.count_nonzero(x|y))] for x in preds]
 used={}
 def add(i,seen):
  for j in edges[i]:
   if j in seen:continue
   seen.add(j)
   if j not in used or add(used[j],seen):
    used[j]=i
    return True
  return False
 return sum(add(i,set()) for i in range(len(preds)))
def judge(answer,gt):
 if type(answer)!=dict or set(answer)!=set(gt):return False
 for key,labels in gt.items():
  if type(answer[key])!=list or len(answer[key])!=len(labels):return False
  for got,ref in zip(answer[key],labels):
   if type(got)!=list or len(got)!=len(ref) or score(got,ref)!=len(ref):return False
 return True
