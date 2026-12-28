import sys; sys.path.insert(0,'/home/user/HeraliZ-ServeurMain/outils/ile')
import numpy as np, plan
from scipy import ndimage as nd
from PIL import Image,ImageDraw,ImageFont
d=np.load(__import__('sys').argv[1]); P=4
h=d['h'][::P,::P].astype(np.float32)-62; eau=d['eau'][::P,::P]>-90; N=h.shape[0]
terre=(h>=0)&~eau
zz,xx=np.mgrid[0:N,0:N]*P-2048
ville=np.full((N,N),1e4,np.float32)
for z in plan.ZONES:                                                     # seulement la partie bâtie : le cercle de l'aérodrome mord sur la montagne
    r=np.hypot(xx-z['x'],zz-z['z'])<z['r']+40; plate=r&(np.abs(h-(z['y']-62))<13); plate=nd.binary_opening(plate,iterations=3)
    ville=np.minimum(ville,nd.distance_transform_edt(~plate)*P)
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# seules les montagnes bougent (choix du propriétaire, 28/12) : masque = terrain haut ou versants de ce terrain haut, à grande échelle
haut=nd.gaussian_filter(np.maximum(h,0),6)
mont=np.where(terre,S(24,36,nd.maximum_filter(haut,31)),0).astype(np.float32); mont=nd.gaussian_filter(mont,8)
dist,(iz,ix)=nd.distance_transform_edt(~eau|(h<-40),return_indices=True); niveau=np.where(d['eau'][::P,::P]>-90,d['eau'][::P,::P].astype(np.float32)-62,0)[iz,ix]
bas=nd.distance_transform_edt(~((h<0)|(eau&(d['eau'][::P,::P]-62<16))))*P/4            # l'eau de montagne descend avec le terrain ; mer et rivières de plaine : fixes
w=mont*S(0,90,ville)*S(0,10,bas)
def baisser(seuil,part,rayon):
    """Au-dessus de seuil, il ne reste que « part » de la hauteur ; puis tout est arrondi. Jamais sous le niveau de l'eau voisine."""
    c=np.where(h>seuil,seuil+(h-seuil)*part,h); terre_=(h>=0).astype(np.float32)
    for r in (rayon,rayon*0.5): c=np.where(h>=0,nd.gaussian_filter(np.maximum(c,0)*terre_,r)/np.maximum(nd.gaussian_filter(terre_,r),1e-3),c)
    nb=np.where(niveau>seuil,seuil+(niveau-seuil)*part,niveau); c=np.where(dist*P<24,np.maximum(np.minimum(c,nb+1+dist*P*.35),nb+1),c)
    return np.where(terre,h+(np.maximum(c,1)-h)*w,h)
A={"Aujourd'hui":h,"C : montagnes adoucies":baisser(22,0.40,7),"D : collines rondes":baisser(18,0.22,11)}
M=terre&(mont>.5)
def stats(q):
    g=np.hypot(*np.gradient(nd.gaussian_filter(q,1),float(P))); r=nd.maximum_filter(q,25)-nd.minimum_filter(q,25)
    return dict(raide=100*(g[M]>.5).mean(),pente=100*np.median(g[M]),den=np.median(r[M]),haut=q.max(),change=100*(np.abs(q-h)[terre]>1).mean())
F='/home/user/HeraliZ-ServeurMain/modules/noyau/src/client/resources/assets/heraliz_noyau/font/dmsans_bold.ttf'
f=lambda s:ImageFont.truetype(F,s)
pente=np.array([[62,120,64],[62,120,64],[196,176,84],[214,116,52],[176,40,40]],float); px=[0,.10,.25,.5,1.0]
def im(q):
    g=np.hypot(*np.gradient(nd.gaussian_filter(q,1),float(P)))
    c=np.stack([np.interp(g,px,pente[:,k]) for k in range(3)],-1)
    gy,gx=np.gradient(q,float(P)); s=np.clip(.92-(gx*.75+gy*.75),.45,1.35)
    c=c*s[...,None]; c[~terre]=(40,66,92); c[(eau)&(h>=0)]=(58,104,140); return Image.fromarray(np.clip(c,0,255).astype(np.uint8)).resize((760,760),Image.LANCZOS)
W=760*3+80; o=Image.new('RGB',(W,1270),(17,19,23)); D=ImageDraw.Draw(o)
D.text((20,16),"Relief de l'île : seules les montagnes changent",font=f(34),fill=(240,240,240))
D.text((20,60),"Calcul sur le vrai terrain (pas une capture du jeu). Vert : plat ou douce pente. Jaune et orange : ça monte. Rouge : très raide. Le reste de l'île ne bouge pas.",font=f(19),fill=(170,175,185))
for i,(n,q) in enumerate(A.items()):
    x=20+i*780; o.paste(im(q),(x,100)); s=stats(q)
    D.text((x,870),n,font=f(28),fill=(245,200,90))
    D.text((x,908),"plus haut sommet : %.0f blocs au-dessus de la mer"%s['haut'],font=f(20),fill=(225,228,232))
    D.text((x,936),"en montagne : pente habituelle %.0f %%, versants très raides %.0f %%"%(s['pente'],s['raide']),font=f(20),fill=(225,228,232)); print(n,s)
# coupe : de Marbois à la radio, hauteur x3
p0,p1=(-1500,-640),(1000,-640); n=1500; t=np.linspace(0,1,n); cx=(p0[0]+(p1[0]-p0[0])*t+2048)/P; cz=(p0[1]+(p1[1]-p0[1])*t+2048)/P
D.text((20,985),"Coupe des montagnes, d'ouest en est, vraies proportions grossies 1,5 fois",font=f(22),fill=(240,240,240))
for (n_,q),c in zip(A.items(),((214,90,60),(230,190,80),(110,190,110))):
    y=nd.map_coordinates(q,[cz,cx],order=1); L=[(20+i*(W-40)/n,1225-max(v,-4)*1.5*((W-40)/2500)) for i,v in enumerate(y)]; D.line(L,fill=c,width=4)
    k=list(A).index(n_); D.line([(1150+k*330,1000),(1200+k*330,1000)],fill=c,width=6); D.text((1210+k*330,987),n_,font=f(20),fill=c)
D.line([(20,1225),(W-20,1225)],fill=(58,104,140),width=2)
import os
R='/home/user/HeraliZ-ServeurMain/maquettes/relief_28dec'; os.makedirs(R,exist_ok=True); o.save(R+'/relief.jpg',quality=90)
