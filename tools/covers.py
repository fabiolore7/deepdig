import json,os,urllib.request
from PIL import Image
import numpy as np
U={"s008-01":"qhAfki7a10znKRpNu8YFGSdzCD1zIow8-mDEaNhuwxI/rs:fit/g:sm/q:90/h:600/w:600/czM6Ly9kaXNjb2dz/LWRhdGFiYXNlLWlt/YWdlcy9SLTE1OTE2/MC0xNjE3MTcwMzA0/LTMzOTUuanBlZw.jpeg","s008-02":"16aZoUPQB1twtGj5tzgZNzXcoLuhZE1zhgtKkdKmXUg/rs:fit/g:sm/q:90/h:600/w:600/czM6Ly9kaXNjb2dz/LWRhdGFiYXNlLWlt/YWdlcy9SLTE4MDM2/OTAtMTMzNDkyOTc2/NC5qcGVn.jpeg","s008-03":"M-e2aVcatkq_ymHy8IC1Eq_OZRIYHbmjs35iLBx61sc/rs:fit/g:sm/q:90/h:600/w:600/czM6Ly9kaXNjb2dz/LWRhdGFiYXNlLWlt/YWdlcy9SLTE3NjU2/NzcxLTE2MTQ2OTQ0/MjktODY1MS5qcGVn.jpeg","753577":"3WPuW5HSV2tfYRTW2qoOfhFDN4Pn7RXvPCzdSJxKRAs/rs:fit/g:sm/q:90/h:600/w:595/czM6Ly9kaXNjb2dz/LWRhdGFiYXNlLWlt/YWdlcy9SLTgzMTUx/OS0xNjMxMDgyOTI5/LTUyMDIuanBlZw.jpeg","284884":"Wbuc85SnzWg4Q8oLTNmHFlWLWRK2ZEGwBvABt33vT3k/rs:fit/g:sm/q:90/h:600/w:600/czM6Ly9kaXNjb2dz/LWRhdGFiYXNlLWlt/YWdlcy9SLTExNTEy/MzItMTM5ODYxNTcz/Ni04NjY5LmpwZWc.jpeg","1356743":"RMj2g81M2FBn3Hl-Mx291XTisI3gNIMuQYPba5z_tJ0/rs:fit/g:sm/q:90/h:545/w:553/czM6Ly9kaXNjb2dz/LWRhdGFiYXNlLWlt/YWdlcy9SLTc0NDQ2/NC0xNDE1Nzk3MTc0/LTI0OTAuanBlZw.jpeg"}
# dalle copertine dei video YouTube (id, scelto a mano dal foglio provini)
Y={"s008-05":"edA_TtsUWjU","s008-06":"dwu8jp8nM_s","s008-07":"NWXafoUoZ7A","s008-08":"pIILffIOvEo","s008-09":"zTLdG29Y_aA","s008-10":"l9C4klwxVdg","778550":"-ZviX6I3yAk","139416":"DLJ7glwlWQM","5622844":"rl8wcEZcI8M","759687":"xJOM864rQxs","53473":"_Sh-fH1P9yY","1621983":"7WcddqpLcvY"}
e=json.load(open("/home/user/deepdig/prova/eps.json"));out="/home/user/deepdig/prova/covers";os.makedirs(out,exist_ok=True);S=Image.new("RGB",(6*300,3*300))
for n,k in enumerate(e):
    a=k if k.startswith("s0") else k.split("-")[0]
    if a in U:
        p=f"dg/{a}.jpg"
        if not os.path.exists(p): open(p,"wb").write(urllib.request.urlopen("https://i.discogs.com/"+U[a],timeout=20).read())
        im=Image.open(p).convert("RGB")
    else:
        im=Image.open(Y[a]+".jpg").convert("RGB");w,h=im.size
        if w/h<1.5 and a!='778550': im=im.crop((0,int(h/2-w*9/32),w,int(h/2+w*9/32)));w,h=im.size
        im=im.crop(((w-h)//2,0,(w+h)//2,h)); 
        A=np.asarray(im).astype(int);bgc=A[2,2];D=(abs(A-bgc).sum(2)>40)
        if a=="s008-10": # quadro con margini neri
            ys,xs=np.where((A.sum(2)>90)&(np.arange(len(A))[:,None]>len(A)*.06));im=im.crop((xs.min(),max(ys.min(),0),xs.max()+1,ys.max()+1))
    w,h=im.size;m=min(w,h);im=im.crop(((w-m)//2,(h-m)//2,(w+m)//2,(h+m)//2)).resize((300,300),Image.LANCZOS);im.save(f"{out}/{a}.webp",quality=80);S.paste(im,(n%6*300,n//6*300));e[k]["cover"]=a
from concurrent.futures import ThreadPoolExecutor
import io
q=json.load(open("/home/user/deepdig/queue.json"))["tracks"];bad=[]
def g(t):
    if t["id"] in e:return
    try:
        im=Image.open(io.BytesIO(urllib.request.urlopen(f"https://i.ytimg.com/vi/{t['yt']}/mqdefault.jpg",timeout=20).read())).convert("RGB");w,h=im.size
        im.crop(((w-h)//2,0,(w+h)//2,h)).resize((176,176),Image.LANCZOS).save(f"{out}/{t['yt']}.webp",quality=76)
    except Exception as x:bad.append((t["yt"],str(x)))
list(ThreadPoolExecutor(6).map(g,q));print("mancanti",bad)
json.dump(e,open("/home/user/deepdig/prova/eps.json","w"),ensure_ascii=False,indent=0);S.resize((1200,600)).save("/tmp/c.png")
