import json, re, time, urllib.request
from cos import track, get
sel=json.load(open("sel.json")); ids={x["cid"] for x in sel}
def dg(rid):
    for a in range(4):
        try:
            req=urllib.request.Request(f"https://api.discogs.com/releases/{rid}",headers={"User-Agent":"DeepdigPersonal/0.1"})
            with urllib.request.urlopen(req,timeout=30) as r: d=json.load(r); time.sleep(2.6); return d
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(30); continue
            if e.code==404: return None
            time.sleep(5)
        except Exception: time.sleep(5)
    return None
out=[]
for i,x in enumerate(sel):
    try: t=track(x["cid"])
    except Exception as e: print("cos fail",x["cid"],e,flush=True); continue
    x["nb"]=[[s["cid"],s["sim"]] for s in t["similar"] if s["cid"] in ids and s["sim"]]
    x["discogs"]=t["discogs"]
    if t["discogs"]:
        rid=re.search(r"release/(\d+)",t["discogs"]).group(1)
        d=None; x["discogs"]=f"https://www.discogs.com/release/{rid}"
        if d:
            lab=(d.get("labels") or [{}])[0]
            fm=d.get("formats") or []
            x["rel"]=d.get("title"); x["label"]=re.sub(r"\s*\(\d+\)$","",lab.get("name","")); x["cat"]=lab.get("catno","")
            x["year"]=d.get("year") or None; x["country"]=d.get("country","")
            x["format"]=", ".join(f.get("name","")+(" "+" ".join(f.get("descriptions",[])) if f.get("descriptions") else "") for f in fm)
            x["vinyl"]=any(f.get("name")=="Vinyl" for f in fm)
            x["styles"]=", ".join(d.get("styles",[]))
            x["forSale"]=d.get("num_for_sale"); x["lowest"]=d.get("lowest_price")
            x["tracklist"]=[[tr.get("position",""),tr.get("title",""),0] for tr in d.get("tracklist",[]) if tr.get("type_","track")=="track"]
            x["discogs"]=f"https://www.discogs.com/release/{rid}"
    out.append(x)
    if i%10==0: print(i,x["artist"],"-",x["title"],"|",x.get("label"),x.get("cat"),x.get("year"),"vinyl" if x.get("vinyl") else "",flush=True)
    json.dump(out,open("enriched.json","w"),ensure_ascii=False)
print("done",len(out))
