import json, re
from collections import Counter
c=json.load(open("cand.json"))
def art(a): return re.sub(r"\s*\(\d+\)","",re.split(r" feat\.? | & | vs\.? | x ",a,flags=re.I)[0]).strip().lower()
sel=[];A=Counter();B=Counter()
for x in c:
    if not x["yt"]: continue
    top=max(x["pos"],key=lambda p:p[1]*p[2])[0]
    if A[art(x["artist"])]>=1 or B[top]>=14: continue
    A[art(x["artist"])]+=1;B[top]+=1;x["top"]=top;sel.append(x)
    if len(sel)>=150: break
json.dump(sel,open("sel.json","w"),ensure_ascii=False)
print(len(sel)); print(B.most_common())
