import json,re,subprocess,sys,os
from PIL import Image
F=sys.argv[1];O="/home/user/deepdig/prova/room/"
h=json.load(open(F+"/hero.json"));sh=json.load(open(F+"/shelf.json"))
pc=lambda v:f"{v*100:.3f}%"
rect=lambda x0,y0,x1,y1:f"left:{pc(x0)};top:{pc(y0)};width:{pc(x1-x0)};height:{pc(y1-y0)}"
nf=h["nicheFloor"];m=h["mirror"];f=sh["floor"];e=sh["edge"]
G={"label":h["label"],"mirror":rect(*m[0],*m[1]),"next":rect(nf[0][0],nf[1][1],nf[1][0],nf[0][1]),"nextT":f"top:{pc(nf[0][1]+.003)}","arm":rect(.19,.735,.53,.9),"floor":rect(f[0][0],f[1][1],f[1][0],f[0][1]),"edge":rect(*e[0],*e[1])}
p="/home/user/deepdig/prova/index.html";s=open(p).read();s=re.sub(r"/\*GEO\*/.*?/\*END\*/",lambda _:"/*GEO*/"+json.dumps(G,separators=(",",":"))+"/*END*/",s);open(p,"w").write(s)
for n in["hero","shelf"]+[f"arm{i}" for i in range(6)]:
    if os.path.exists(f"{F}/{n}.png"):Image.open(f"{F}/{n}.png").convert("RGB").save(O+n+".webp",quality=86,method=6)
if os.path.exists(F+"/m_023.png"):
    subprocess.run(f"ffmpeg -v error -y -stream_loop 2 -framerate 12 -i {F}/m_%03d.png -vf \"minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc,trim=start_frame=48:end_frame=96,setpts=PTS-STARTPTS,pad=ceil(iw/2)*2:ceil(ih/2)*2\" -an -c:v libx264 -crf 21 -preset slow -pix_fmt yuv420p -movflags +faststart {O}mirror.mp4",shell=True,check=True)
print(G);os.system("ls -la "+O)
