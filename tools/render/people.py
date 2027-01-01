# figure umane procedurali: capsule affusolate fuse in un campo di distanza, poi marching cubes
import numpy as np
from skimage.measure import marching_cubes
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def cone(P,a,b,ra,rb,sq=1.):
    a=np.array(a);b=np.array(b);d=b-a;t=np.clip(((P-a)@d)/(d@d),0,1);v=P-a-t[...,None]*d
    if sq!=1: v=v*np.array([1,1/sq,1])
    return np.sqrt((v**2).sum(-1))-(ra+(rb-ra)*t)
def rot(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def ik(a,b,l1,l2,pole):
    a=np.array(a,float);b=np.array(b,float);d=b-a;L=np.linalg.norm(d);L2=min(L,(l1+l2)*.995);d=d/L;b=a+d*L2
    x=(l1*l1-l2*l2+L2*L2)/(2*L2);h=np.sqrt(max(l1*l1-x*x,1e-6));p=np.array(pole,float);p-=d*(p@d);p/=np.linalg.norm(p);return a+d*x+p*h,b
def dancer(ph,style,fem,H):
    """ph in [0,1): un giro = due battiti. Ritorna [(nome,verts,faces)]"""
    w=2*np.pi*ph; s=np.sin; c=np.cos
    sway=.065*s(w); dip=.035*(1-c(2*w))/2+.015; tw=.28*s(w+.5)
    hip=np.array([sway,.02*c(w),.93-dip]); Rh=rot(-tw*.6); Rs=rot(tw)
    chest=np.array([sway*.25,-.02+.015*s(2*w),1.30-dip*.9]); neck=chest+np.array([-sway*.15,-.01,.17]); head=neck+np.array([.03*s(w+.8),-.03-.018*c(2*w),.155])
    hw=.095 if fem else .088; sw=.165 if fem else .2
    P={}
    hl,hr=hip+Rh@[-hw,0,-.02],hip+Rh@[hw,0,-.02]
    lift=max(0,s(w))*.05; lift2=max(0,-s(w))*.05
    fl,fr=np.array([-.11,-.06,.08+lift2*.9]),np.array([.11,.05,.08+lift*.9])
    kl,fl=ik(hl,fl,.43,.43,[-.12,-1,0]); kr,fr=ik(hr,fr,.43,.43,[.12,-1,0])
    sl,sr=chest+Rs@[-sw,0,.12],chest+Rs@[sw,0,.12]
    A={0:([-.24,-.27,1.10+.05*s(2*w)],[.26,-.25,1.14+.05*c(2*w)]),
       1:([-.22+.05*s(w),-.16,1.84+.04*s(2*w)],[.27,-.26,1.08+.06*s(2*w)]),
       2:([-.33+.05*s(w),-.10,1.80+.04*c(2*w)],[.30+.05*s(w),-.12,1.86+.03*s(2*w)]),
       3:([-.30,.0,.98],[.20,-.30,1.25])}[style]
    hL,hR=np.array(A[0])+[sway*.5,0,0],np.array(A[1])+[sway*.5,0,0]
    up=.285;lo=.27
    eL,hL=ik(sl,hL,up,lo,[-.55,.1,-1]);eR,hR=ik(sr,hR,up,lo,[.55,.1,-1])
    h=.017; ax=[np.arange(-.75,.75,h),np.arange(-.55,.55,h),np.arange(-.02,2.2,h)]
    G=np.stack(np.meshgrid(*ax,indexing='ij'),-1)
    skin=cone(G,neck-[0,0,.04],head-[0,0,.05],.055,.05); skin=smin(skin,np.sqrt((((G-head)/[.074,.094,.115])**2).sum(-1))*.09-.09,.03)
    for a,e,hh in((sl,eL,hL),(sr,eR,hR)):
        m=.85 if fem else 1.1; skin=smin(skin,np.minimum(cone(G,a,e,.052*m,.04*m),cone(G,e,hh,.041*m,.027*m)),.03); d=(hh-e)/np.linalg.norm(hh-e); skin=smin(skin,cone(G,hh,hh+d*.10,.032,.02),.02)
    for k,f in((kl,fl),(kr,fr)): skin=smin(skin,cone(G,k,f,.055,.036),.03)
    waist=(hip*.5+chest*.5)+[0,0,-.01]
    if fem:
        top=smin(cone(G,hip,waist,.125,.095,.8),cone(G,waist,chest+[0,0,.05],.098,.125,.78),.06); top=smin(top,cone(G,sl,sr,.05,.05),.05)
        for q in(-.07,.07): top=smin(top,np.sqrt(((G-(chest+Rs@[q,-.085,.03]))**2).sum(-1))-.062,.04)
        hem=np.array([hip[0]*.4+.03*s(w-.7),.0,.56]); sk=cone(G,hip+[0,0,.02],hem,.125,.20,.85)
        an=np.arctan2(G[...,1],G[...,0]); sk=np.maximum(sk+.012*s(an*9+w)*np.clip((.95-G[...,2])*3,0,1),hem[2]-G[...,2]); cl=smin(top,sk,.05)
        hair=smin(np.sqrt((((G-head-[0,.018,.02])/[.09,.108,.122])**2).sum(-1))*.1-.1,cone(G,head+[0,.06,0],head+[-.05*s(w-.6),.10,-.27],.085,.04),.05)
        hair=np.maximum(hair,-(np.sqrt((((G-head-[0,-.09,-.045])/[.07,.07,.1])**2).sum(-1))*.08-.08))
    else:
        cl=smin(cone(G,hip,waist,.145,.14,.72),cone(G,waist,chest+[0,0,.06],.14,.165,.7),.06); cl=smin(cl,cone(G,sl,sr,.075,.075),.06)
        for a,e,hh in((sl,eL,hL),(sr,eR,hR)): cl=smin(cl,cone(G,a,a+(e-a)*.95,.072,.06),.03); cl=smin(cl,cone(G,e,e+(hh-e)*.75,.056,.045),.02)
        for j,k,f in((hl,kl,fl),(hr,kr,fr)): cl=smin(cl,np.minimum(cone(G,j,k,.095,.072),cone(G,k,f,.07,.07)),.04)
        hair=np.maximum(np.sqrt((((G-head-[0,.012,.022])/[.085,.104,.118])**2).sum(-1))*.1-.1,-(G[...,2]-head[2]+.03+(G[...,1]-head[1])*.9))
    shoe=np.minimum(cone(G,fl+[0,.03,-.045],fl+[-.03,-.15,-.055],.04,.03),cone(G,fr+[0,.03,-.045],fr+[.03,-.15,-.055],.04,.03))
    out=[]
    for n,f in(('skin',skin),('cloth',cl),('hair',hair),('shoe',shoe)):
        v,fc,_,_=marching_cubes(f,0,spacing=(h,)*3); v=(v+[a[0] for a in ax])*(H/1.72); out.append((n,v,fc[:,::-1]))
    return out
