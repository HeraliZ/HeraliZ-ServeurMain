"""Courbes lisses et profils en long pour les routes et la voie ferrée de la nouvelle île."""
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

def reechantillonner(P,pas):
    """Points régulièrement espacés de « pas » le long de la ligne P (n,2)."""
    P=np.asarray(P,float); d=np.hypot(*np.diff(P,axis=0).T); s=np.concatenate([[0],np.cumsum(d)]); k=np.concatenate([[True],np.diff(s)>1e-9]); s,P=s[k],P[k]
    n=max(2,int(round(s[-1]/pas))+1); t=np.linspace(0,s[-1],n)
    return np.stack([np.interp(t,s,P[:,0]),np.interp(t,s,P[:,1])],1)

def tangentes(P,k=2,ferme=False):
    if ferme: d=np.roll(P,-k,0)-np.roll(P,k,0)
    else:
        i=np.arange(len(P)); d=P[np.minimum(i+k,len(P)-1)]-P[np.maximum(i-k,0)]
    return d/np.maximum(np.hypot(d[:,0],d[:,1]),1e-9)[:,None]

def rayons(P,pas,ecart=4.0,ferme=False):
    """Rayon de courbure en chaque point (1e5 en ligne droite), mesuré sur « ecart » blocs de part et d'autre."""
    k=max(1,int(round(ecart/pas))); n=len(P); i=np.arange(n)
    a,c=(np.roll(P,k,0),np.roll(P,-k,0)) if ferme else (P[np.maximum(i-k,0)],P[np.minimum(i+k,n-1)])
    ab,bc,ca=np.hypot(*(P-a).T),np.hypot(*(c-P).T),np.hypot(*(a-c).T); u,v=P-a,c-a
    aire=np.abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])/2; r=np.minimum(1e5,ab*bc*ca/np.maximum(4*aire,1e-9))
    if not ferme: r[:k]=r[min(k,n-1)]; r[n-k:]=r[max(0,n-k-1)]
    return r

def lisser(P,sigma,ferme=False):
    """Lissage gaussien ; les deux bouts ne bougent pas (prolongés par symétrie)."""
    if ferme: return nd.gaussian_filter1d(P,sigma,axis=0,mode='wrap')
    m=min(len(P)-1,int(4*sigma)+1); Q=np.concatenate([2*P[0]-P[m:0:-1],P,2*P[-1]-P[-2:-m-2:-1]]); return nd.gaussian_filter1d(Q,sigma,axis=0,mode='nearest')[m:m+len(P)]

def courbe(pts,rayon_min=40.0,pas=0.5,ferme=False):
    """Ligne souple qui suit les points de passage sans jamais tourner plus court que rayon_min (ou au mieux)."""
    P=[tuple(map(float,p)) for p in pts]
    if ferme: P=P+[P[0]]
    B=reechantillonner(P,pas); 
    if ferme: B=B[:-1]
    sig=2.0; L=len(B)*pas; mieux=None
    while sig*pas<L/3+4:
        Q=lisser(B,sig,ferme); Q=reechantillonner(np.concatenate([Q,Q[:1]]) if ferme else Q,pas)
        if ferme: Q=Q[:-1]
        r=rayons(Q,pas,ferme=ferme).min()
        if mieux is None or r>mieux[0]: mieux=(r,Q)
        if r>=rayon_min: return Q
        sig*=1.18
    return mieux[1]

def enveloppe(h,pente,pas):
    """Profil le plus proche de h dont la pente ne dépasse jamais « pente » : milieu des deux enveloppes."""
    p=pente*pas; bas=h.copy(); haut=h.copy()
    for i in range(1,len(h)): bas[i]=min(bas[i],bas[i-1]+p); haut[i]=max(haut[i],haut[i-1]-p)
    for i in range(len(h)-2,-1,-1): bas[i]=min(bas[i],bas[i+1]+p); haut[i]=max(haut[i],haut[i+1]-p)
    return (bas+haut)/2

def profil(sol,pas,pente=0.08,lissage=14.0,ancres=(),ferme=False,plancher=None,pente_ancres=None):
    """Hauteur de la route le long de l'axe. sol : terrain sous l'axe ; ancres : [(indice, hauteur, demi-longueur plate)] ; plancher : hauteur minimale."""
    n=len(sol); s=np.asarray(sol,float); pa=pente_ancres or pente          # on peut rejoindre un pont ou un carrefour un peu plus raide que la pente de croisière
    def g(a,sig): return nd.gaussian_filter1d(a,sig/pas,mode='wrap' if ferme else 'nearest')
    h=g(s,lissage)
    if plancher is not None: h=np.maximum(h,plancher)
    i=np.arange(n)*pas; L=n*pas
    def cones(h):
        for k,y,plat in ancres:
            d=np.abs(i-k*pas); 
            if ferme: d=np.minimum(d,L-d)
            d=np.maximum(0,d-plat); h=np.clip(h,y-pa*d,y+pa*d)
        return h
    if ferme:
        q=np.concatenate([h,h,h]); h=enveloppe(q,pente,pas)[n:2*n]
    else: h=enveloppe(h,pente,pas)
    if plancher is not None:                                       # rampes d'approche : le pont se prépare de loin, à la même pente
        u=np.array(plancher,float); p=pente*pas
        for q in range(1,n): u[q]=max(u[q],u[q-1]-p)
        for q in range(n-2,-1,-1): u[q]=max(u[q],u[q+1]-p)
        h=np.maximum(h,g(u,4.0)+.15)
    h=cones(h)
    for _ in range(3): h=cones(g(h,5.0))                          # raccords arrondis en haut et en bas des pentes
    return h

class Axe:
    """Axe d'une route : points, tangentes, abscisses ; projection d'un paquet de colonnes sur l'axe."""
    def __init__(s,P,pas=0.5,ferme=False):
        s.P,s.pas,s.ferme=np.asarray(P,float),pas,ferme; s.T=tangentes(s.P,2,ferme); s.n=len(s.P); s.s=np.arange(s.n)*pas; s.L=s.s[-1]; s.arbre=cKDTree(s.P); s.h=None
    def projeter(s,X,Z,portee):
        """(écart signé : + à droite du sens de marche, abscisse, indice) des points (X,Z) ; écart infini au-delà de portee."""
        q=np.stack([X,Z],-1); D,i=s.arbre.query(q,distance_upper_bound=portee); ok=i<s.n; d=np.full(X.shape,np.inf); a=np.zeros(X.shape); j=np.where(ok,i,0)
        v=q-s.P[j]; t=s.T[j]; long_=v[...,0]*t[...,0]+v[...,1]*t[...,1]; lat=-v[...,0]*t[...,1]+v[...,1]*t[...,0]
        bout=(~np.bool_(s.ferme))&(((j==0)&(long_<-0.01))|((j==s.n-1)&(long_>0.01)))       # au-delà des bouts : distance au bout
        d=np.where(ok,np.where(bout,np.copysign(D,np.where(lat==0,1,lat)),lat),np.inf); a=np.clip(j*s.pas+long_,0,s.L)
        return d,a,j,bout&ok

def tendre(P0,fixe=None,rayon=150.0,longueur=45.0,ferme=True,pas=1.0,tours=30,rayon_local=None):
    """Ligne la plus souple qui reste près de P0 et passe EXACTEMENT par les points fixes, tangente comprise (gares, raccords) : énergie de flexion minimale.
    La consigne de proximité est relâchée peu à peu là où la courbe est trop serrée. rayon_local : rayon demandé point par point (facultatif)."""
    from scipy.sparse import diags,csc_matrix
    from scipy.sparse.linalg import splu
    n=len(P0); fixe=np.zeros(n,bool) if fixe is None else fixe; w=np.ones(n)/(longueur/pas)**4; dem=np.full(n,float(rayon)) if rayon_local is None else np.asarray(rayon_local,float)
    e=np.ones(n)
    if ferme: D=diags([e,-2*e,e,np.ones(1),np.ones(1)],[-1,0,1,n-1,-(n-1)],shape=(n,n)).tocsc()
    else:
        D=diags([e,-2*e,e],[-1,0,1],shape=(n,n)).tolil(); D[0,:]=0; D[n-1,:]=0; D=csc_matrix(D)
    A=D.T@D; mieux=None
    for _ in range(tours):
        W=np.where(fixe,1e4,w); P=splu(csc_matrix(A+diags(W))).solve(P0*W[:,None]); P[fixe]=P0[fixe]; r=rayons(P,pas,10.0,ferme); k=float((r/dem).min())
        if mieux is None or k>mieux[0]: mieux=(k,P)
        if k>=1: break
        f=nd.gaussian_filter1d((r<dem*1.02).astype(float),longueur/pas*1.1,mode='wrap' if ferme else 'nearest'); w=w*(1-.55*np.clip(f*12,0,1))
    return mieux[1]
