"""Marquages au sol fins et courbes (rubans dessinés par le mod, comme la voie ferrée) : axe, rives, passages piétons, cédez-le-passage, places."""
import math, numpy as np
from scipy import ndimage as nd
from voirie import *
def rubans(v,graine=3):
    """Liste de quadrilatères : (4 points x,y,z ; 4 uv ; couleur 0 blanc 1 jaune)."""
    Q=[]; ch=(v.zone==CHAUSSEE)|v.pont; Din=nd.distance_transform_edt(ch)
    def cell(p): return int(math.floor(p[1]-v.z0)),int(math.floor(p[0]-v.x0))
    def haut(p):
        k,i=cell(p); return float(v.top[k,i]) if 0<=k<v.H and 0<=i<v.W and (v.zone[k,i]>0 or v.pont[k,i]) else None
    for j,r in enumerate(v.routes):
        a=r.axe; o=r.o; N=np.stack([-a.T[:,1],a.T[:,0]],1); demi=o['ch']
        def pt(s,d): 
            x=min(max(s/a.pas,0),a.n-1); i=int(x); f=x-i; k=min(i+1,a.n-1); p=a.P[i]*(1-f)+a.P[k]*f; n=N[i]*(1-f)+N[k]*f; return p+n*d
        def libre(s,d,rive):
            p=pt(s,d); k,i=cell(p)
            if not(0<=k<v.H and 0<=i<v.W) or not ch[k,i]: return False
            if rive and Din[k,i]>1.9: return False
            for h in range(j):                                           # la route prioritaire garde ses lignes, l'autre s'arrête avant
                b=v.routes[h]; D,_=b.axe.arbre.query(p); 
                if D<b.o['ch']+.7: return False
            return True
        def bande(s0,s1,d0,d1,coul,rive=False,force=False):
            m=max(1,int(math.ceil((s1-s0)/.5)))
            for q in range(m):
                a0,a1=s0+(s1-s0)*q/m,s0+(s1-s0)*(q+1)/m
                if not force and not libre((a0+a1)/2,(d0+d1)/2,rive): continue
                c=[pt(a0,d0),pt(a0,d1),pt(a1,d1),pt(a1,d0)]; y=haut(pt((a0+a1)/2,(d0+d1)/2))
                if y is None: continue
                Q.append(([(p[0],y+.012,p[1]) for p in c],[(d0,a0),(d1,a0),(d1,a1),(d0,a1)],coul))
        L=a.L
        if o['axe']=='tirets':
            s=2.0
            while s<L-2: bande(s,min(L,s+3.0),-.09,.09,0); s+=7.5
        elif o['axe']=='continu':
            bande(0,L,-.20,-.06,0); bande(0,L,.06,.20,0)
        if o['rive']:
            for e in(-1,1): d0,d1=sorted((e*(demi-.45),e*(demi-.62))); bande(0,L,d0,d1,0,True)
        # carrefours : passages piétons en ville, cédez-le-passage à la campagne
        for (i,k,jj,q,c) in v.carrefours:
            if jj!=j: continue
            b=v.routes[i]; bord=b.o['ch']+(b.o['tr'] if o['tr']>0 else 0); ville=o['tr']>0
            for sens in(1,-1):
                sq=q*a.pas; sd=sq+sens*(bord+.4)
                if not(1<sd<L-1): continue
                if ville:
                    d=-demi+.55
                    while d<demi-.3: 
                        s0,s1=sorted((sd,sd+sens*2.6)); bande(s0,s1,d,d+.5,0,force=True); d+=1.0
                else:
                    e=-sens; d=.35                                       # ligne en damier sur la voie qui arrive (à droite)
                    while d<demi-.6: s0,s1=sorted((sd,sd+sens*.45)); bande(s0,s1,*sorted((e*d,e*(d+.5))),0,force=True); d+=.85
        for (sa,cote,n,larg) in r.o.get('places',()):                     # places de stationnement en épi droit ou créneaux
            for t in range(n+1): bande(sa+t*larg-.06,sa+t*larg+.06,*sorted((cote*(demi-2.1),cote*demi)),0,force=True)
    return Q
def triangles_rubans(Q):
    P,U,T,K=[],[],[],[]
    for q,uv,c in Q:
        for tr in((0,1,2),(0,2,3)): P.append([q[k] for k in tr]); U.append([(uv[k][0]*1.0,uv[k][1]*1.0) for k in tr]); T.append(4+c); K.append(1.0)
    return (np.array(P).reshape(-1,3,3),np.array(U).reshape(-1,3,2),np.array(T,np.int64),np.array(K))
