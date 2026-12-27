def judge(answer,gt):
 if type(answer)!=list or len(answer)!=14:return False
 if not all(type(s)==str and len(s)==4 and all(c in 'あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん' for c in s) for s in answer):return False
 return answer == gt
