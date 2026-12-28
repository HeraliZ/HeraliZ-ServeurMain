import sys; sys.path.insert(0,'/home/user/HeraliZ-ServeurMain/outils/ile')
import numpy as np, plan
from scipy import ndimage as nd
from PIL import Image,ImageDraw,ImageFont
d=np.load(__import__('sys').argv[1]); P=4
h=d['h'][::P,::P].astype(np.float32)-62; eau=d['eau'][::P,::P]>-90; N=h.shape[0]
terre=(h>=0)&~eau
zz,xx=np.mgrid[0:N,0:N]*P-2048
ville=np.full((N,N),1e4,np.float32)
for z in plan.ZONES: ville=np.minimum(ville,np.hypot(xx-z['x'],zz-z['z'])-z['r']-40)
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
w=S(0,120,ville)*S(0,14,nd.distance_transform_edt(terre)*P/3)          # rien aux villes ni au bord de l'eau
poids=(h>=0).astype(np.float32); base=nd.gaussian_filter(np.maximum(h,0)*poids,30)/np.maximum(nd.gaussian_filter(poids,30),1e-3)
def adoucir(part,plafond):
    fin=nd.gaussian_filter(np.maximum(h,0),2.5)                            # bosses et marches gommées
    c=base+(fin-base)*part; c=np.where(c>plafond,plafond+(c-plafond)*0.45,c)
    return np.where(terre,h+(np.maximum(c,1)-h)*w,h)
A={"Aujourd'hui":h,"A : adouci":adoucir(0.55,45),"B : presque plat":adoucir(0.28,28)}
def stats(q):
    g=np.hypot(*np.gradient(nd.gaussian_filter(q,1),float(P))); r=nd.maximum_filter(q,25)-nd.minimum_filter(q,25)
    return dict(raide=100*(g[terre]>.25).mean(),plat=100*(g[terre]<.10).mean(),den=np.median(r[terre]),haut=q.max())
F='/home/user/HeraliZ-ServeurMain/modules/noyau/src/client/resources/assets/heraliz_noyau/font/dmsans_bold.ttf'
f=lambda s:ImageFont.truetype(F,s)
pente=np.array([[62,120,64],[62,120,64],[196,176,84],[214,116,52],[176,40,40]],float); px=[0,.10,.25,.5,1.0]
def im(q):
    g=np.hypot(*np.gradient(nd.gaussian_filter(q,1),float(P)))
    c=np.stack([np.interp(g,px,pente[:,k]) for k in range(3)],-1)
    gy,gx=np.gradient(q,float(P)); s=np.clip(.92-(gx*.75+gy*.75),.45,1.35)
    c=c*s[...,None]; c[~terre]=(40,66,92); c[(eau)&(h>=0)]=(58,104,140); return Image.fromarray(np.clip(c,0,255).astype(np.uint8)).resize((760,760),Image.LANCZOS)
W=760*3+80; o=Image.new('RGB',(W,1270),(17,19,23)); D=ImageDraw.Draw(o)
D.text((20,16),"Relief de l'île : aujourd'hui et deux propositions",font=f(34),fill=(240,240,240))
D.text((20,60),"Calcul sur le vrai terrain (pas une capture du jeu). Vert : plat ou douce pente. Jaune et orange : ça monte. Rouge : très raide. Villes et bord de l'eau inchangés.",font=f(19),fill=(170,175,185))
for i,(n,q) in enumerate(A.items()):
    x=20+i*780; o.paste(im(q),(x,100)); s=stats(q)
    D.text((x,870),n,font=f(28),fill=(245,200,90))
    D.text((x,908),"terrain plat : %.0f %%    pentes raides : %.0f %%"%(s['plat'],s['raide']),font=f(20),fill=(225,228,232))
    D.text((x,936),"dénivelé habituel sur 100 blocs : %.0f blocs    sommet : %.0f blocs"%(s['den'],s['haut']),font=f(20),fill=(225,228,232)); print(n,s)
# coupe : de Marbois à la radio, hauteur x3
p0,p1=(-1380,-180),(1230,1330); n=1500; t=np.linspace(0,1,n); cx=(p0[0]+(p1[0]-p0[0])*t+2048)/P; cz=(p0[1]+(p1[1]-p0[1])*t+2048)/P
D.text((20,985),"Coupe de Marbois (à gauche) à la centrale (à droite), hauteurs grossies 5 fois",font=f(22),fill=(240,240,240))
for (n_,q),c in zip(A.items(),((214,90,60),(230,190,80),(110,190,110))):
    y=nd.map_coordinates(q,[cz,cx],order=1); L=[(20+i*(W-40)/n,1225-max(v,-4)*5*((W-40)/3016)) for i,v in enumerate(y)]; D.line(L,fill=c,width=4)
    k=list(A).index(n_); D.line([(1150+k*330,1000),(1200+k*330,1000)],fill=c,width=6); D.text((1210+k*330,987),n_,font=f(20),fill=c)
D.line([(20,1225),(W-20,1225)],fill=(58,104,140),width=2)
import os
R='/home/user/HeraliZ-ServeurMain/maquettes/relief_28dec'; os.makedirs(R,exist_ok=True); o.save(R+'/relief.jpg',quality=90)
