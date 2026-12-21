import json, re, unicodedata
from cos import track
def key(a,t): return re.sub(r"[^a-z0-9]","",unicodedata.normalize("NFKD",(a+t)).encode("ascii","ignore").decode().lower())
seeds=json.load(open("seeds.json"))
BAD={"DJ Deeon","T. Jacques","Dave DK","Alex Neri"}
fix={("Morgan Page","Outside the City Voltique"):"5585891-voltique-outside-the-city-voltique-remix",("Random Factor","Convergence John Tejada"):"5602831-random-factor-convergence-john-tejada-remix"}
S=[]
for s in seeds:
    c=fix.get((s["artist"],s["title"]),s["cid"])
    if not c or s["artist"] in BAD or (s["artist"]=="Vincent Casanova" and s["title"]=="Northern Lights") or (s["artist"]=="Gene On Earth" and s["title"]=="BHDD"): continue
    w={"ref":1.5,2:1.0,0:-1.0,1:-0.35}[s["kind"]]
    if s["artist"]=="Vincent Casanova" and s["title"]=="Unlimited Access": w=1.0  # original, not the 2026 remix
    S.append({**s,"cid":c,"w":w})
print(len(S),"seeds")
seedc={s["cid"] for s in S}
cand={}
for s in S:
    t=track(s["cid"]); s["yt"]=t["yt"]
    for x in t["similar"]:
        if x["sim"] is None: continue
        c=cand.setdefault(x["cid"],{"cid":x["cid"],"artist":x["artist"],"title":x["title"],"yt":x["yt"],"pos":[],"neg":[]})
        (c["pos"] if s["w"]>0 else c["neg"]).append([s["artist"]+" – "+s["title"],s["w"],x["sim"]])
rated={key(s["artist"],s["title"]) for s in seeds}
s008=json.load(open("/home/user/deepdig/s008.json"))
rated|={key(t["artist"],t["title"]) for t in s008}
out=[]
for c in cand.values():
    if c["cid"] in seedc or not c["pos"]: continue
    k=key(c["artist"],c["title"])
    if any(r and (r in k or k in r) for r in rated if len(r)>6): continue
    P=sum(w*sim for _,w,sim in c["pos"]); best=max(w*sim for _,w,sim in c["pos"]); n=len(c["pos"])
    N=max([abs(w)*sim for _,w,sim in c["neg"]]+[0])
    c["score"]=round(best+0.12*(n-1)-0.6*N,4); c["n"]=n
    out.append(c)
out.sort(key=lambda c:-c["score"])
json.dump(out,open("cand.json","w"),ensure_ascii=False)
print(len(out),"candidates")
for c in out[:40]: print(c["score"],c["n"],c["artist"],"-",c["title"],"|",[p[0].split(" – ")[0] for p in c["pos"]][:4],"neg",len(c["neg"]))
