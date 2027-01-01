import json,urllib.request,urllib.parse
# Tracklist lette dalle schede Discogs; gli id YouTube sono verificati via oEmbed. Uso: python3 tools/eps.py dalla radice.
E={
"s008-01":("","Treibstoff","Treibstoff 34",2003,[("A","Sunride","62ZTJMwG1Lc","6:52"),("B","Jungle Bells","-liMlWTeTMg","8:13")]),
"s008-02":("","Ware","ware79",2009,[("A1","Ribbon Twist","ffy9CVmbHfo","9:57"),("B1","Hello, Android","-P58X4E8B1M","6:25"),("B2","Boost Express","fA-7FzwjsYk","7:08")]),
"s008-03":("","Ghost Recs","GRECS001",2021,[("A1","Pressure Station","YAIxMZR3Ds0","6:11"),("A2","Active Society","IjR2nVUSfCY","6:07"),("B1","Maximum Taste","G0bZGEuLe2g","6:21"),("B2","Lifestyle Guru","6JzfnDt5-Pc","6:19")]),
"753577-":("The Capsule EP","Freak n' Chic","FNC17",2006,[("A","The Capsule","hggGAH-Lk8Y","6:39"),("B1","Are You Sudated","bGvjOkxCxN8","6:12"),("B2","It's Scary Down Here","vnc2ZQt6zx8","8:01")]),
"s008-05":("","Aus Music","AUS1031",2010,[("A","Void 23","edA_TtsUWjU","9:08"),("B1","Void 23 (Carl Craig Re-Edit)","TJak95XokUc","9:09")]),
"s008-06":("","Truth Be Told","TBT001",2015,[("A1","Radio Raheem","dwu8jp8nM_s","6:48"),("A2","C.A.C.","gRApAeyGmK4","5:57"),("B1","7 Turn Arounds feat. Eddie Fowlkes","G4L2fnQGFaw","6:35"),("B2","Orion feat. Markus Fix","7kK5esG7oZk","6:00")]),
"s008-07":("","Traffic Signs","TS4",2005,[("A","Infiltrate","NWXafoUoZ7A","7:16"),("B","Hold It","3A97ZiEkE48","7:17")]),
"s008-08":("","TRMNL","TRMNL-003",2022,[("A1","Rave Vision","pIILffIOvEo","7:02"),("B1","Line 56","nKS1HnzAc6A","7:02"),("B2","Cotton Candy","W8PJcV7DdV8","7:47")]),
"s008-09":("Percutron EP","Top Cut Records","TOPCUT001",2022,[("A1","Percutron","zTLdG29Y_aA","7:15"),("A2","Booster","2fOUmwszXKY","7:09"),("B1","Tell Me","","7:10"),("B2","Devil Inside","","7:18")]),
"s008-10":("","Peach Discs","PEACH007",2019,[("A","All We Have Is Speed","l9C4klwxVdg","8:55"),("B","All We Have Is Glue","Jc6u2MXgMQw","8:17")]),
"778550-":("Go Ahead EP","Agave Records","AGAVE0822",2008,[("A1","Go Ahead","-ZviX6I3yAk","6:05"),("A2","Make It Don't Fake It","",""),("B1","Ordinary Unusual","uKLbMQu0ey8","5:28"),("B2","Tech Romance","CzpELPvfRe8","5:30")]),
"139416-":("","M_nus","MINUS 35",2005,[("A1","48 Hour Crack In Your Bass","DLJ7glwlWQM","7:24"),("A2","Lockjaw","8d9ZM8hYRkQ","5:56"),("B1","Panna Cotta Eyes","a0bejQoOYqw","5:34"),("B2","Oblivicleas","LJ_jwO9vA5E","5:42")]),
"5622844-":("Synapse EP","Winder Records","WINDER09",2022,[("A1","Synapse","rl8wcEZcI8M","7:41"),("A2","Panache","NFZ9iGhaU_0","7:42"),("B1","The Night Before","5oeC1IjozeY","7:43"),("B2","Tidals","pHzy2xurjBY","7:30")]),
"759687-":("Blood Source EP","Quagmire","Qua001",2007,[("A","Q Of Munich","xJOM864rQxs","11:35"),("B","Concave Haldon","UAmmD7jJkCY","12:25")]),
"53473-":("Pak Bang","Klakson","Klakson 14",2006,[("A1","Get Sum Bang","qK7KldfwBBo","5:01"),("A2","Homma Pyki","hkuvPl5VgwE","4:08"),("B1","Ondspiral","_Sh-fH1P9yY","6:53"),("B2","Pak Track","EBfY72sXXhk","4:44")]),
"1356743-":("Candymachine (Part 1)","Unleash","UNLEASH 021",2006,[("A","Faces","9qOjcio2H_Q","7:25"),("B","Indicia","giYWaqYIWYU","7:10")]),
"1621983-":("Manger Bouger","Rakya Records","ZORA002",2017,[("A1","Manger Bouger","7WcddqpLcvY","6:34"),("A2","Bonnebosq Collector","RQ-djWZrZGY","6:18"),("B1","Who's The Wolfman","36Sa4ZEgDaw","6:31"),("B2","Who's The Wolfman (TC Studio Remix)","KB6ryIZ_iAI","6:39")]),
"284884-":("Lost Memory EP","GoodLife","GL030",2007,[("A1","12 Years Later","4ywa5x_awEY","7:11"),("B1","Lost Memory","9seH6A0eHfw","7:10")]),
}
q=json.load(open("queue.json"))["tracks"]
def s(d): return sum(int(x)*m for x,m in zip(d.split(":"),(60,1))) if d else 0
out={}
for k,(rel,lab,cat,yr,tr) in E.items():
    t=[x for x in q if x["id"]==k or (k.endswith("-") and x["id"].startswith(k))]; assert len(t)==1,k
    t=t[0]; ids=[x[2] for x in tr]
    for v in ids:
        if not v: continue
        try: d=json.load(urllib.request.urlopen("https://www.youtube.com/oembed?format=json&url="+urllib.parse.quote("https://www.youtube.com/watch?v="+v))); print(" ok",v,d["title"],"|",d["author_name"])
        except Exception as e: print(" !!",k,v,e)
    main=ids.index(t["yt"]) if t["yt"] in ids else None
    if main is None: print("MAIN?",k,t["yt"],t["title"])
    out[t["id"]]={"rel":rel,"label":lab,"cat":cat,"year":yr,"main":main,"tracks":[[a,b,c,s(d)] for a,b,c,d in tr]}
json.dump(out,open("prova/eps.json","w"),ensure_ascii=False,indent=0)
print(len(out),"ep",sum(len(e["tracks"]) for e in out.values()),"brani", sum(1 for e in out.values() for t in e["tracks"] if not t[2]),"senza video")
