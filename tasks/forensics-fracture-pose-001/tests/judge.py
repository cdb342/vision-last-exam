from fractions import Fraction
def judge(answer,reference):
 if type(answer)!=list or len(answer)!=len(reference):return False
 for p,q in zip(answer,reference):
  if type(p)!=list or len(p)!=2:return False
  for x,y,r in zip(p,q,[15,20]):
   if type(x)!=int or not 0<=x<360:return False
   a=abs(Fraction(str(y))-x)
   if min(a,360-a)>r:return False
 return True
