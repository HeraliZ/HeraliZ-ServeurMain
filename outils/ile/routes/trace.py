#!/usr/bin/env python3
"""Réseau des routes de l'île : quelles routes, par où elles passent, avec quelle pente. Écrit reseau.json, l'image de contrôle et les couloirs à terrasser.

    $PY trace.py            (relit le terrain, le plan et la voie ferrée ; tout est recalculé : environ une minute)
"""
import json,sys,time,math; sys.path.insert(0,'atelier/ile/routes')
from sol import *; from chemin import *; from courbes import *; import rail_trace as RT
from scipy.spatial import cKDTree
# classe : largeur de chaussée, rayon mini en plaine et en montagne, pente maxi, ondulation (amplitude, longueur)
CLASSES={'nationale':dict(l=9,R=70,Rm=30,p=.07,o=(5.0,150)),'departementale':dict(l=7,R=45,Rm=17,p=.08,o=(6.0,120)),'piste':dict(l=6,R=50,Rm=25,p=.08,o=(8.0,150)),'chemin':dict(l=4,R=18,Rm=9,p=.115,o=(4.0,70)),'neige':dict(l=6,R=45,Rm=20,p=.09,o=(6.0,120))}
# (départ, arrivée, classe, nom)
LIAISONS=[('tcherno','clairval','nationale','N1'),('clairval','valmont','nationale','N2'),('valmont','port','nationale','N3'),('port','marbois','nationale','N4'),('clairval','aerodrome','nationale','N5'),
 ('clairval','gaz','nationale','N6'),('clairval','mirage','nationale','N7'),('gaz','radio','nationale','N8'),('tcherno','valmont','nationale','N9'),('aerodrome','base_sentinelle','nationale','N10'),('aerodrome','belcourt','nationale','N11'),
 ('mirage','base_sentinelle','piste','P1'),('mirage','radio','departementale','D1'),('belcourt','silo','departementale','D2'),('marbois','mine','departementale','D3'),('mine','clairval','departementale','D3'),('belcourt','marbois','departementale','D4'),
 ('tcherno','epave','departementale','D5'),('epave','phare','departementale','D5'),('port','chateau','departementale','D6'),('phare','chateau','departementale','D6'),('base_sentinelle','prison','departementale','D7'),('tcherno','gaz','departementale','D8'),('silo','marbois','departementale','D9'),
 ('clairval','barrage','departementale','D10'),('barrage','aerodrome','departementale','D10'),
 ('mirage','oasis_sud','piste','P2'),('oasis_sud','carriere','piste','P3'),('clairval','bunker_bois','chemin','C1'),('valmont','bunker_bois','chemin','C1'),('belcourt','observatoire','chemin','C2'),('barrage','bunker_pic','chemin','C3'),
 ('clairval','casse','chemin','C4'),('gaz','casse','chemin','C4'),('tcherno','camping','chemin','C5'),('marbois','epave_avion','chemin','C6'),('aerodrome','ferme_vent','chemin','C7'),('base_sentinelle','ferme_vent','chemin','C7'),('radio','labo','chemin','C8'),
 ('carriere','gaz','chemin','C9'),('mine','bunker_bois','chemin','C10')]
CACHE={}
class Reseau:
    def __init__(s,sol,voie):
        s.sol,s.v=sol,voie; s.G=Grille(sol); s.aretes=[]; s.pts=np.empty((0,2)); s.qui=[]; s.portes={}; s.gare_mask()
    def gare_mask(s):
        """Coût autour de la voie : on la croise franchement, on ne la longe pas, et jamais dans une gare."""
        G=s.G; c=np.ones((G.n,G.n)); P=s.v.P; zz,xx=np.mgrid[0:G.n,0:G.n]; T=cKDTree(P); d,i=T.query(np.stack([(xx+.5)*G.pas-2048,(zz+.5)*G.pas-2048],-1)); tun=np.isin(s.v.G[i],['P'])
        c[(d<16)&~tun]=3.0; c[(d<34)&(d>=16)&~tun]=1.6
        for g in s.v.gares:
            m=np.zeros(c.shape,bool); q=np.stack([(xx+.5)*G.pas-2048-g.x,(zz+.5)*G.pas-2048-g.z],-1); l=np.abs(q@g.t); w=np.abs(q[...,0]*-g.t[1]+q[...,1]*g.t[0]); c[(l<125)&(w<40)]=30.0
        s.crail=c
    def cout(s,a,b,classe):
        G=s.G; c=G.cout*s.crail; zz,xx=np.mgrid[0:G.n,0:G.n]; X=(xx+.5)*G.pas-2048; Z=(zz+.5)*G.pas-2048
        for z in PL.ZONES+PL.LIEUX:
            if z['id'] in(a,b): continue
            r=z['r']+(24 if z['r']>100 else 14); d=np.hypot(X-z['x'],Z-z['z']) if z['id']!='aerodrome' else np.maximum(np.abs(X-z['x'])-330,np.abs(Z-z['z'])-165)+r
            c[d<r]*=9.0
        if len(s.pts):
            T=cKDTree(s.pts); d,_=T.query(np.stack([X,Z],-1),distance_upper_bound=60); c=np.where(d<9,c*.30,np.where(d<40,c*1.9,c))   # reprendre une route existante, ou s'en écarter
        return c
    def relier(s,a,b,classe,nom):
        A,B=PL.ZONE[a],PL.ZONE[b]; G=s.G; C=CLASSES[classe]; c=s.cout(a,b,classe); pa,pb=(A['x'],A['z']),(B['x'],B['z'])
        P,g=G.aller(pa,pb,C['p'],ray=14,cout=c,ktour=30 if classe!='chemin' else 14,kpente=1.4,klat=5.0 if classe!='chemin' else 2.5,amax=1.05)
        if not len(P): print('PAS DE CHEMIN',a,b); return
        P=reechantillonner(P,4.0)
        # coupe aux portes des deux lieux
        def dehors(P,z):
            r=z['r']*(.95 if z['r']>100 else .75); 
            return np.hypot(P[:,0]-z['x'],P[:,1]-z['z'])>r if z['id']!='aerodrome' else np.maximum(np.abs(P[:,0]-z['x'])/320,np.abs(P[:,1]-z['z'])/150)>1
        m=dehors(P,A)&dehors(P,B); i=np.flatnonzero(m)
        if len(i)<4: return
        i0,i1=i[0],i[-1]; P=P[max(0,i0-1):i1+2]
        # parties déjà couvertes par une route existante
        if len(s.pts): T=cKDTree(s.pts); D,K=T.query(P); pris=D<15
        else: D=np.full(len(P),1e9); K=np.zeros(len(P),int); pris=np.zeros(len(P),bool)
        k=0; n=len(P)
        while k<n:
            if pris[k]: k+=1; continue
            e=k
            while e+1<n and not pris[e+1]: e+=1
            if (e-k)*4>=44:
                Q=P[k:e+1]; j0=None if k==0 else s.jonction(P,k,-1,D,K); j1=None if e==n-1 else s.jonction(P,e,1,D,K)
                s.ajouter(Q,classe,nom,a if k==0 else None,b if e==n-1 else None,j0,j1)
            k=e+1
    def jonction(s,P,k,sens,D,K):
        """Point de raccord sur la route existante, abordé d'équerre : (point, normale, arête, indice)."""
        q=int(K[k]); J=s.pts[q]; ar,i=s.qui[q]; A=s.aretes[ar]['P']; t=A[min(i+3,len(A)-1)]-A[max(i-3,0)]; t/=max(1e-9,np.hypot(*t)); n=np.array([-t[1],t[0]]); m=P[min(max(k-sens*6,0),len(P)-1)]; 
        if (m-J)@n<0: n=-n
        return J,n,ar,i
    def ajouter(s,Q,classe,nom,a,b,j0,j1):
        C=CLASSES[classe]; Q=np.asarray(Q,float); L=len(Q)
        def bout(Q,j):                                                   # arrive perpendiculairement
            J,n,_,_=j; d=(Q-J)@n; k=int(np.argmax(np.abs(d)>26)) if (np.abs(d)>26).any() else min(6,len(Q)-2); return np.concatenate([[J,J+n*7,J+n*14],Q[k:]])
        if j0: Q=bout(Q,j0)
        if j1: Q=bout(Q[::-1],j1)[::-1]
        Q=reechantillonner(Q,2.0); n=len(Q); fixe=np.zeros(n,bool); fixe[0]=fixe[-1]=True
        if j0: fixe[:6]=True
        if j1: fixe[-6:]=True
        # ondulation douce : jamais de longue ligne droite
        am,lo=C['o']; u=np.arange(n)*2.0; ph=(hash((nom,len(s.aretes)))%1000)/1000*6.28; T=tangentes(Q,4); N=np.stack([-T[:,1],T[:,0]],1); f=np.clip(np.minimum(u,u[::-1])/60,0,1)
        r0=rayons(nd.gaussian_filter1d(Q,12,axis=0,mode='nearest'),2.0,16.0); droit=nd.gaussian_filter1d(np.clip((r0-150)/400,0,1),12)
        Q=Q+N*((np.sin(u/lo*2*np.pi*.5+ph)+.55*np.sin(u/lo*2*np.pi*1.13+2.1*ph))*am*f*droit)[:,None]
        gz=nd.map_coordinates(np.hypot(s.G.gx,s.G.gz),[(Q[:,1]+2048)/8-.5,(Q[:,0]+2048)/8-.5],order=1); Rl=C['Rm']+(C['R']-C['Rm'])*np.clip(1-(nd.gaussian_filter1d(gz,8)-.10)/.22,0,1)
        P=tendre(Q,fixe,C['R'],longueur=11 if classe!='chemin' else 7,ferme=False,pas=2.0,tours=26,rayon_local=Rl); P=reechantillonner(P,2.0)
        i=len(s.aretes); s.aretes.append(dict(id=i,nom=nom,classe=classe,P=P,de=a,vers=b,j0=j0 and (j0[2],j0[3]),j1=j1 and (j1[2],j1[3])))
        s.pts=np.concatenate([s.pts,P]); s.qui+= [(i,k) for k in range(len(P))]
def image(s,f,taille=2000):
    im=fond(s.sol,taille); d=ImageDraw.Draw(im); k=taille/4096; q=lambda p:((p[0]+2048)*k,(p[1]+2048)*k); C={'nationale':((190,30,30),6),'departementale':((235,150,20),5),'piste':((250,235,120),5),'chemin':((90,55,25),3),'neige':((255,255,255),4)}
    for z in PL.ZONES+PL.LIEUX: x,y,r=(z['x']+2048)*k,(z['z']+2048)*k,z['r']*k; d.ellipse((x-r,y-r,x+r,y+r),outline=(255,255,255),width=2)
    for a in s.aretes:
        l=[q(p) for p in a['P']]; c,w=C[a['classe']]; d.line(l,fill=(30,30,30),width=w+2); 
    for a in s.aretes: l=[q(p) for p in a['P']]; c,w=C[a['classe']]; d.line(l,fill=c,width=w)
    v=s.v
    for i in range(0,v.n,4):
        a,b=q(v.P[i]),q(v.P[(i+4)%v.n]); d.line([a,b],fill=(150,40,220) if v.G[i]=='P' else (20,20,20),width=3)
    for g in v.gares: x,y=q((g.x,g.z)); d.rectangle((x-7,y-7,x+7,y+7),fill=(255,230,0),outline=(0,0,0))
    F=ImageFont.load_default(18)
    for z in PL.ZONES+PL.LIEUX: d.text(((z['x']+2048)*k,(z['z']+2048)*k),z['nom'],fill=(255,255,255),font=F,anchor='mm',stroke_width=2,stroke_fill=(0,0,0))
    im.save(f,quality=88)
from PIL import ImageDraw,ImageFont
def tout():
    t=time.time(); sol=Sol(); v=RT.faire(sol); r=Reseau(sol,v); print(sol.source,'voie %.1f s'%(time.time()-t),flush=True)
    for l in LIAISONS: r.relier(*l)
    print('%d tronçons, %.1f km, %.1f s'%(len(r.aretes),sum(len(a['P'])*2 for a in r.aretes)/1000,time.time()-t)); return r
if __name__=='__main__':
    r=tout(); image(r,ICI/'planches/reseau.jpg')
    import pickle; pickle.dump(dict(aretes=r.aretes),open(ICI/'cache/aretes.pkl','wb'))
