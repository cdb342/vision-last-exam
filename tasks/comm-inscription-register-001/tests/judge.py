def judge(answer,gt):
 if type(answer)!=dict or set(answer)!=set(gt):return False
 n=0
 for k,rows in gt.items():
  if type(answer[k])!=list or len(answer[k])!=9:return False
  for a,b in zip(answer[k],rows):
   if type(a)!=str or not 1<=len(a)<=64:return False
   if any(not 1<=len(v)<=4 or any(c not in 'ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ' for c in v) for v in a.split('.')):return False
   n+=int(a==b)
 return n>=24
