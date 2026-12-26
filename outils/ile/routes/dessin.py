"""Rendu d'un chantier : blocs + rubans dessinés (marquages, voie ferrée) avec la bonne profondeur."""
import sys,math,os; S='atelier'
sys.path[:0]=[S+'/carte_routes/outils','maquettes/visuel_23dec/outils']
os.environ.setdefault('NUMBA_CACHE_DIR',S+'/ville/nbcache')
import numpy as np
from numba import njit
from PIL import Image,ImageDraw
from rendu import moteur as M, scene as Sc
from rendu.ressources import Pile
_P=None
def pile():
    global _P
    if _P is None: _P=Pile(S+'/b15_visuel/mc/jeu',[S+'/carte_routes/neuf/assets'])
    return _P
BETON_TEX='beton_banche'
COTES=('minecraft:block/gravel','heraliz_decors:block/sable_tasse','minecraft:block/snow')          # 11 à 13 : accotements lisses
TEX_ROUTE=('minecraft:block/light_gray_concrete','minecraft:block/smooth_stone','minecraft:block/black_wool','minecraft:block/green_wool')
ROUTE=('asphalte','trottoir[','bordure[','_route[')
def scene(V,biome='minecraft:plains'):
    sc=Sc.Scene(pile(),None,0,0,carre=(V.b,list(V.n),(V.x0,V.y0,V.z0),biome),mip=2)
    for i,n in enumerate(sc.noms):                                   # nos blocs de route n'assombrissent pas leurs voisins (getShadeBrightness = 1)
        if n.startswith('heraliz_decors:') and any(k in n for k in ROUTE): sc.s_ao[i]=1.0
    return sc
_T=None
def textures():
    """0 ballast, 1 traverse, 2 rail, 3 platelage, 4 ligne blanche, 5 ligne jaune, 6 bordure, 7 trottoir, 8 goudron."""
    global _T
    if _T is None:
        from pathlib import Path
        l=[pile().texture('heralisz_utils:block/'+n)[0] for n in('voie_ballast','voie_traverse','voie_rail','voie_passage')]; f=Path('modules/monde/src/client/resources/assets/heralisz_utils/textures/block/ligne_route.png')
        a=np.asarray(Image.open(f).convert('RGBA')); j=a.copy(); j[...,:3]=(a[...,:3]*np.array([1.,.78,.25])).astype(np.uint8); l+=[a,j]+[pile().texture(n)[0] for n in TEX_ROUTE]; l.append(pile().texture('heraliz_decors:block/'+BETON_TEX)[0]); l+=[pile().texture(n)[0] for n in COTES]; m=max(q.shape[0] for q in l); t=np.zeros((len(l),m,m,4)); sz=np.zeros(len(l),np.int64)
        for k,q in enumerate(l): n=min(q.shape[:2]); t[k,:n,:n,:q.shape[2]]=q[:n,:n].astype(float)/255; sz[k]=n; t[k,:n,:n,3]=1.0 if q.shape[2]<4 or k<4 else t[k,:n,:n,3]
        _T=(t,sz)
    return _T
@njit(cache=True)
def raster(P,U,T,K,tex,tsz,cam,av,dr,ht,tx,ty,lum,fog,f0,f1,img,prof,ech):
    H,W=prof.shape
    for n in range(P.shape[0]):
        X=np.zeros(3);Y=np.zeros(3);Zc=np.zeros(3); ok=True
        for k in range(3):
            v=P[n,k]-cam; zc=v[0]*av[0]+v[1]*av[1]+v[2]*av[2]
            if zc<0.08: ok=False; break
            Zc[k]=zc; X[k]=((v[0]*dr[0]+v[1]*dr[1]+v[2]*dr[2])/(zc*tx)+1)/2*W-.5; Y[k]=(1-(v[0]*ht[0]+v[1]*ht[1]+v[2]*ht[2])/(zc*ty))/2*H-.5
        if not ok: continue
        x0=max(0,int(np.floor(X.min())));x1=min(W-1,int(np.ceil(X.max())));y0=max(0,int(np.floor(Y.min())));y1=min(H-1,int(np.ceil(Y.max())))
        A=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0])
        if abs(A)<1e-9 or x1<x0 or y1<y0: continue
        t=T[n]; S_=tsz[t]; e=ech[t]
        for j in range(y0,y1+1):
            for i in range(x0,x1+1):
                w0=((X[1]-i)*(Y[2]-j)-(X[2]-i)*(Y[1]-j))/A; w1=((X[2]-i)*(Y[0]-j)-(X[0]-i)*(Y[2]-j))/A; w2=1-w0-w1
                if w0<-1e-6 or w1<-1e-6 or w2<-1e-6: continue
                iz=w0/Zc[0]+w1/Zc[1]+w2/Zc[2]; zc=1/iz; sx=(2*(i+.5)/W-1)*tx; sy=(1-2*(j+.5)/H)*ty; dist=zc*np.sqrt(1+sx*sx+sy*sy)
                if dist>=prof[j,i]+2e-3*dist*(t==4 or t==5): continue
                u=(w0*U[n,0,0]/Zc[0]+w1*U[n,1,0]/Zc[1]+w2*U[n,2,0]/Zc[2])*zc*e; v=(w0*U[n,0,1]/Zc[0]+w1*U[n,1,1]/Zc[1]+w2*U[n,2,1]/Zc[2])*zc*e
                r=max(1.0,dist/14.0); nn=1 if r<1.5 else 3; c0=c1=c2=al=0.0
                for a in range(nn):
                    for b in range(nn):
                        uu=int(np.floor(u*S_+(a-(nn-1)/2)*r))%S_; vv=int(np.floor(v*S_+(b-(nn-1)/2)*r))%S_; q=tex[t,vv,uu,3]
                        c0+=tex[t,vv,uu,0]*q; c1+=tex[t,vv,uu,1]*q; c2+=tex[t,vv,uu,2]*q; al+=q
                al_=al/(nn*nn)
                if al_<.02: continue
                c0/=al; c1/=al; c2/=al; q=(dist-f0)/(f1-f0); q=0. if q<0 else 1. if q>1 else q; q=q*q*(3-2*q); s=K[n]
                a_=al_ if t==4 or t==5 else 1.0
                img[j,i,0]=img[j,i,0]*(1-a_)+a_*(c0*s*lum[0]*(1-q)+fog[0]*q); img[j,i,1]=img[j,i,1]*(1-a_)+a_*(c1*s*lum[1]*(1-q)+fog[1]*q); img[j,i,2]=img[j,i,2]*(1-a_)+a_*(c2*s*lum[2]*(1-q)+fog[2]*q)
                if t!=4 and t!=5: img[j,i,3]=0; prof[j,i]=dist
def image(sc,cam,lacet,tangage,L=1280,H=720,champ=70.0,heure=6000,vue=9,tri=()):
    heure=6000 if heure is None else heure
    """tri : listes (sommets, uv, texture, teinte) à dessiner par-dessus les blocs."""
    h=Sc.Heure(heure); a,b=math.radians(lacet),math.radians(tangage)
    av=np.array([-math.sin(a)*math.cos(b),-math.sin(b),math.cos(a)*math.cos(b)]); dr=np.array([-math.cos(a),0.,-math.sin(a)]); ht=np.cross(dr,av)
    ty=math.tan(math.radians(champ)/2); tx=ty*L/H; far=vue*16.; fog=h.brouillard(sc.biome,vue); mix=Sc.mix; debut,fin=mix(far*.62,far*.10,h.nuit),mix(far,far*.88,h.nuit)
    img,prof,masque=np.zeros((H,L,4)),np.full((H,L),1e9),np.zeros((H,L),np.uint8); qt,qb,t=np.full((H,L),-1,np.int32),np.zeros((H,L),np.int32),sc.teintes()
    M.rendre(L,H,np.array(cam,float),av,dr,ht,tx,ty,sc.b,np.array(sc.org,float),sc.ciel,sc.blocs,h.lumiere(),sc.s_nv,sc.s_v0,sc.s_wt,sc.s_full,sc.s_op,sc.s_ao,sc.s_eau,sc.s_off,sc.s_lum,sc.s_verre,sc.v_w,sc.v_q0,sc.v_qn,*sc.q,
             sc.td,sc.toff,sc.tw,sc.th,sc.tnl,t,sc.tex_eau,1.0,t[5],8/9,True,debut,fin,fog,(vue+1.5)*16.0,img,prof,masque,qt,qb)
    tex,sz=textures(); ech=np.ones(12)
    for P_,U,T,K in tri:
        if len(P_): raster(P_.astype(float),U.astype(float),T,K,tex,sz,np.array(cam,float),av,dr,ht,tx,ty,h.lumiere()[15,0],np.array(fog,float),debut,fin,img,prof,ech)
    jj,ii=np.mgrid[0:H,0:L]; D=av+((2*(ii+.5)/L-1)*tx)[...,None]*dr+((1-2*(jj+.5)/H)*ty)[...,None]*ht; D/=np.linalg.norm(D,axis=-1,keepdims=True)
    return np.clip(img[...,:3]+img[...,3:4]*Sc.ciel(D,h,sc.biome,vue,fog,cam,sc.pile,False),0,1)
def photo(sc,cam,la,ta,L=1280,H=720,sur=1.5,**k): return Sc.en_image(image(sc,cam,la,ta,int(L*sur),int(H*sur),**k)).resize((L,H),Image.LANCZOS)
