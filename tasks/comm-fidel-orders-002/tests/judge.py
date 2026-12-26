def judge(answer,gt):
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
 return score<=22
