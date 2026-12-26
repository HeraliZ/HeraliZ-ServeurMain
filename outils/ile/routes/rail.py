"""Voie ferrée de la nouvelle île : boucle en courbes larges, gares droites et plates, remblais, tranchées, ponts, tunnels, passages à niveau.
Écrit reseau_vN.json (même format que Reseau.java) et les blocs de collision « voie_pleine » (même calcul que VoieServeur)."""
import math, json, numpy as np
from scipy import ndimage as nd
from courbes import *
RAIL,PLANCHER,FILE,PLATELAGE=0.32,1.12,1.0,2.5
HAUT,BAS_SOL,PROF_SOL,BAS_PONT=2.05,3.9,1.45,2.25
QUAI=RAIL+PLANCHER                                                       # quai = dessus du ballast + 1,44
DEMI_GARE=88                                                             # demi-longueur droite et plate autour du milieu du quai (rame : 161,6)

class Gare:
    """x, z : milieu du quai SUR L'AXE de la voie ; cap 0 est, 90 sud, 180 ouest, 270 nord ; cote +1 quai à droite, -1 à gauche ; yquai entier (dessus du quai)."""
    def __init__(s,nom,x,z,cap,cote=1,yquai=None,style='village',cyr=None,demi=DEMI_GARE):
        s.demi=demi; s.nom,s.x,s.z,s.cap,s.cote,s.yquai,s.style,s.cyr=nom,float(x),float(z),cap,cote,yquai,style,cyr or nom; a=math.radians(cap); s.t=np.array([round(math.cos(a),6),round(math.sin(a),6)])

class Voie:
    def __init__(s,etapes,rayon=150.0):
        """etapes : suite de Gare et de points de passage (x, z), dans le sens de la marche ; la boucle se referme toute seule. Commence par une gare."""
        assert isinstance(etapes[0],Gare); s.gares=[e for e in etapes if isinstance(e,Gare)]; n=len(etapes); k=0; P=[]
        while k<n:
            g=etapes[k]; m=k+1; via=[]
            while m<n and not isinstance(etapes[m],Gare): via.append(np.array(etapes[m][:2],float)); m+=1
            h=etapes[m%n]; a,b=np.array([g.x,g.z]),np.array([h.x,h.z])
            pts=[a+g.t*DEMI_GARE,a+g.t*(DEMI_GARE+55)]+via+[b-h.t*(DEMI_GARE+55),b-h.t*DEMI_GARE]
            c=courbe(pts,rayon,1.0); P+=[np.array([a+g.t*u for u in np.arange(-DEMI_GARE,DEMI_GARE)]),c[:-1]]; k=m
        s.P=np.concatenate(P); s.P=reechantillonner(np.concatenate([s.P,s.P[:1]]),1.0)[:-1]
        def droites(P):
            for g in s.gares:                                            # les gares restent exactement droites (quai de 170 + 6)
                v=P-np.array([g.x,g.z]); l=v@g.t; q=v[:,0]*-g.t[1]+v[:,1]*g.t[0]; m=(np.abs(l)<=DEMI_GARE)&(np.abs(q)<9); P[m]=np.array([g.x,g.z])+l[m][:,None]*g.t
            return P
        def tenus(P):
            m=np.zeros(len(P),bool); pr=np.full(len(P),1e9)
            for g in s.gares: v=P-np.array([g.x,g.z]); l=v@g.t; q=v[:,0]*-g.t[1]+v[:,1]*g.t[0]; d=np.maximum(0,np.abs(l)-DEMI_GARE); m|=(np.abs(l)<=DEMI_GARE)&(np.abs(q)<9); pr=np.minimum(pr,np.hypot(d,q))
            return m,np.where(pr<170,min(rayon,115),rayon)                 # près d'une gare le train roule lentement : courbes un peu plus serrées permises
        for _ in range(2):
            s.P=droites(s.P); m,r=tenus(s.P); s.P=tendre(s.P,m,rayon,rayon_local=r); s.P=reechantillonner(np.concatenate([s.P,s.P[:1]]),1.0)[:-1]
        s.P=droites(s.P)
        s.n=len(s.P); s.axe=Axe(s.P,1.0,True); s.R=rayons(s.P,1.0,10.0,True)
        for g in s.gares: g.i=int(np.argmin(np.hypot(*(s.P-np.array([g.x,g.z])).T)))
    def poser(s,sol,eau,pente=0.02,tirant=5.0,lissage=45.0,raide=()):
        """sol : hauteur du terrain (dessus) sous chaque point ; eau : vrai si le point est sur l'eau, hauteur eau_y. Choisit les hauteurs et le genre de chaque point."""
        eau,eau_y=eau; s.solv=np.asarray(sol,float).copy(); i=np.arange(s.n); pl=None; t=s.solv.copy()
        if eau.any(): pl=np.where(nd.binary_dilation(np.concatenate([eau]*3),iterations=6)[s.n:2*s.n],eau_y+tirant,-99.0); t=np.interp(i,i[~eau],t[~eau])
        g3=lambda a,sig: nd.gaussian_filter1d(a,sig,mode='wrap')
        h=g3(t+.56,lissage)
        def cones(h):
            for g in s.gares:
                d=np.abs(i-g.i); d=np.minimum(d,s.n-d); d=np.maximum(0,d-g.demi); y=g.yquai-QUAI; h=np.clip(h,y-pente*d,y+pente*d)
            return h
        # terrain écrêté : une montagne se perce, un ravin se franchit ; le profil ne suit pas les pointes
        for _ in range(3):
            q=np.concatenate([h,h,h]); h=cones(enveloppe(q,pente,1.0)[s.n:2*s.n]); h=g3(np.clip(t+.56,h-9,h+7),lissage)
        q=np.concatenate([h,h,h]); h=enveloppe(q,pente,1.0)[s.n:2*s.n]
        if pl is not None:
            u=np.concatenate([pl]*3)
            for k in range(1,len(u)): u[k]=max(u[k],u[k-1]-pente)
            for k in range(len(u)-2,-1,-1): u[k]=max(u[k],u[k+1]-pente)
            h=np.maximum(h,u[s.n:2*s.n])
        h=cones(h)
        for _ in range(4): h=cones(g3(h,18))
        s.h=h; s.axe.h=h; e=h-s.solv; G=np.full(s.n,'p',dtype='<U1'); G[e>1.6]='r'; G[e<-1.0]='t'
        f3=lambda m,op,k: op(np.concatenate([m]*3),iterations=k)[s.n:2*s.n]
        T=f3(f3((e>8.0)|eau,nd.binary_closing,14),nd.binary_opening,3)|eau; U=f3(f3(e<-11.0,nd.binary_closing,18),nd.binary_opening,6)
        T=f3(T,nd.binary_dilation,5); G[T]='T'; G[U&~T]='P'
        for g in s.gares:
            for k in range(-g.demi,g.demi):
                if G[(g.i+k)%s.n] in'TP': G[(g.i+k)%s.n]='r'
        s.G=G; return s
    def troncons(s,lettre):
        """[(début, longueur)] des suites d'un genre, sur la boucle."""
        m=s.G==lettre; 
        if m.all() or not m.any(): return []
        d=int(np.argmin(m)); r=np.roll(m,-d); L,n=nd.label(r); return [(int((x[0].start+d)%s.n),int(x[0].stop-x[0].start)) for x in nd.find_objects(L)]
    def json(s,f):
        pts=[]
        for (x,z),y in zip(s.P,s.h): pts+=[round(float(x),2),round(float(y),3),round(float(z),2)]
        o={'points':pts,'genre':''.join(s.G),'gares':[{'nom':g.nom.upper(),'cyr':g.cyr.upper(),'i':g.i,'cap':float(g.cap),'cote':g.cote,'yquai':int(g.yquai)} for g in s.gares]}
        json.dump(o,open(f,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); return o

    @classmethod
    def lire(cls,d,gares=()):
        """Voie figée, relue de reseau.json : {"points": [[x, y, z]...], "genre": "pprr..."}."""
        s=cls.__new__(cls); Q=np.asarray(d['points'],float); s.P=Q[:,[0,2]]; s.h=Q[:,1]; s.G=np.array(list(d['genre'])); s.n=len(s.P); s.axe=Axe(s.P,1.0,True); s.axe.h=s.h; s.R=rayons(s.P,1.0,10.0,True); s.gares=[]
        for g in gares:
            q=Gare(g['nom'],g['x'],g['z'],g['cap'],g['cote'],g['yquai'],g.get('style','village'),g.get('cyr'),g.get('demi',DEMI_GARE)); q.i=int(np.argmin(np.hypot(*(s.P-np.array([q.x,q.z])).T))); s.gares.append(q)
        return s
