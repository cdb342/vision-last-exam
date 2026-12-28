def count(a,b,n):
 if type(a)!=list or not 1<=len(a)<=len(b)+2:return -1
 for r in a:
  if type(r)!=list or len(r)!=6 or any(type(x)!=int for x in r[:4]) or any(type(x) not in (int,float) or x<0 for x in r[4:]):return -1
  i,j,x,y=r[:4]
  if not 1<=i<j<=n or not 0<=min(x,y)<=max(x,y)<1024:return -1
 owner={}
 def fit(i,used):
  u,v,x,y,*angles=a[i]
  for j,(r,s,p,q,*ref) in enumerate(b):
   if j in used or (r,s)!=(u,v) or (p-x)**2+(q-y)**2>81:continue
   if any(abs(a0-b0)>max(18,.12*b0)+1e-8 for a0,b0 in zip(angles,ref)):continue
   used.add(j)
   if j not in owner or fit(owner[j],used):
    owner[j]=i
    return True
  return False
 return sum(fit(i,set()) for i in range(len(a)))
def judge(answer,gt):
 return type(answer)==dict and set(answer)==set(gt) and count(answer['A'],gt['A'],5)>=28 and count(answer['B'],gt['B'],7)>=24
