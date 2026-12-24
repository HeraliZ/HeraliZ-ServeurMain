"""Ponts droits : une route passe l'eau (ou un ravin) tout droit, exactement dans l'axe nord-sud ou est-ouest, d'une rive à l'autre ; elle tourne avant et après.

redresser(P, ch, R, G, GE, x0, z0, ...) -> (P, [dict du pont...]) : P et le résultat sont des lignes à un point tous les demi-blocs.
Un tracé déjà droit sur l'eau n'est pas touché : on peut repasser autant de fois qu'on veut."""
import math,numpy as np
from scipy import ndimage as nd
from courbes import *
def parite(ch): return .5 if int(round(2*ch))%2 else 0.                 # chaussée de 9 ou 7 cases : axe au milieu d'une case ; de 6, 4 ou 2 : entre deux cases
class Terrain:
    """Dessus du sol et eau de l'île, lus par cases."""
    def __init__(s,G,GE,x0,z0): s.G,s.GE,s.x0,s.z0=G,GE,int(x0),int(z0); s.H,s.W=G.shape; s.eau=(GE>-90)&(G<GE)
    def case(s,P): i=np.floor(np.asarray(P,float)-[s.x0,s.z0]).astype(int); return np.clip(i[:,1],0,s.H-1),np.clip(i[:,0],0,s.W-1)
    def mouille(s,P): return s.eau[s.case(P)]
    def sol(s,P): return s.G[s.case(P)]
    def bande(s,axe,c,a,b,demi):
        """Le long d'une ligne d'axe x (z = c) ou z (x = c), de a à b : eau sur toute la largeur, hauteur du sol (mini), surface de l'eau."""
        l0,l1=int(math.floor(c-demi+1e-6)),int(math.ceil(c+demi-1e-6)); k0,k1=(l0-s.z0,l1-s.z0) if axe=='x' else (l0-s.x0,l1-s.x0); o=s.x0 if axe=='x' else s.z0; a,b=int(a)-o,int(b)-o
        if min(k0,a)<0 or k1>=(s.H if axe=='x' else s.W) or b>=(s.W if axe=='x' else s.H): return None
        q=(slice(k0,k1),slice(a,b)) if axe=='x' else (slice(a,b),slice(k0,k1)); e,g,y=s.eau[q],s.G[q],s.GE[q]
        if axe!='x': e,g,y=e.T,g.T,y.T
        return e.any(0),g.min(0),np.where(e,y,-99.).max(0)
def passages(t,P,h=None,creux=8.5,ecart=16):
    """Traversées de la ligne P : [(i0, i1, surface de l'eau ou None)]. h : profil de la route, pour les ravins secs plus profonds que « creux »."""
    e=t.mouille(P); v=e.copy()
    if h is not None: v|=(h-t.sol(P)>5.0)
    if not v.any(): return []
    v=nd.binary_closing(np.pad(v,40),iterations=ecart)[40:-40]; L,n=nd.label(v); o=[]
    for q in nd.find_objects(L):
        a,b=q[0].start,q[0].stop-1; w=e[a:b+1]
        if w.any():
            i=np.flatnonzero(w)+a; o.append((int(i[0]),int(i[-1]),float(t.GE[t.case(P[i])].max())))
        elif h is not None and float((h-t.sol(P))[a:b+1].max())>creux: o.append((a,b,None))
    return o
def est_droit(P,i0,i1,marge=5):
    """Axe ('x' ou 'z') si la ligne est déjà exactement droite sur toute la traversée."""
    a,b=max(0,i0-marge),min(len(P)-1,i1+marge); Q=P[a:b+1]
    for k,n in((1,'x'),(0,'z')):
        if np.ptp(Q[:,k])<.02: return n
    return None
def _doux(u): u=np.clip(u,0,1); return u*u*u*(u*(6*u-15)+10)
def essai(t,P,ia,ib,sa,sb,axe,c,sens,R,raide):
    """Ligne qui quitte P en ia, prend le pont (droit de sa à sb) et retrouve P en ib : la plus souple possible."""
    k=0 if axe=='x' else 1; A=np.empty(2); B=np.empty(2); A[k],B[k]=(sa,sb) if sens>0 else (sb,sa); A[1-k]=B[1-k]=c
    n=max(2,int(round(abs(B[k]-A[k])))); D=A+(B-A)*np.linspace(0,1,n+1)[:,None]
    def raccord(i,j,X,avant):
        """Morceau de P entre i et j, décalé doucement pour toucher X."""
        Q=P[i:j+1]
        if len(Q)<3: return np.zeros((0,2))
        q=int(np.argmin(np.hypot(*(Q-X).T))); Q=Q[:q+1] if avant else Q[q:]; m=len(Q)
        if m<3: return np.zeros((0,2))
        u=np.linspace(0,1,m); f=_doux(u) if avant else _doux(1-u); d=X-(Q[-1] if avant else Q[0]); return Q+d*f[:,None]
    a=raccord(ia,ib,A,True); b=raccord(ia,ib,B,False)
    if len(a)<8 and ia>0 or len(b)<8 and ib<len(P)-1: return None
    a=reechantillonner(a,1.0) if len(a)>2 else np.zeros((0,2)); b=reechantillonner(b,1.0) if len(b)>2 else np.zeros((0,2)); Q=np.concatenate([a[:-1],D,b[1:]]); na=max(0,len(a)-1); fixe=np.zeros(len(Q),bool); fixe[na:na+len(D)]=True
    fixe[:3 if ia>0 else 1]=True; fixe[-3 if ib<len(P)-1 else -1:]=True
    X=tendre(Q,fixe,R,longueur=raide,ferme=False,pas=1.0,tours=26); r=rayons(X,1.0,5.0); r[na:na+len(D)]=1e5; return X,float(r.min()),na,na+len(D)-1
def eviter(t,P,i0,i1,ia,ib,ch,R,raide,decal=9):
    """Le tracé mord sur l'eau sans avoir à la passer : on le décale au sec, du plus petit écart possible. None si l'eau est vraiment en travers."""
    Q=P[ia:ib+1]; n=len(Q); m0,m1=max(0,i0-ia-6),min(n-1,i1-ia+6); T=tangentes(Q,4); N=np.stack([-T[:,1],T[:,0]],1); w=N[(m0+m1)//2]; k=np.arange(n); g=np.where(k<m0,_doux(k/max(1,m0)),np.where(k>m1,_doux((n-1-k)/max(1,n-1-m1)),1.))
    if (ia==0 and m0<4) or (ib==len(P)-1 and n-1-m1<4): pass
    for o in sorted(range(-decal,decal+1),key=abs):
        if not o: continue
        X=reechantillonner(Q+w*(o*g)[:,None],1.0); f=np.zeros(len(X),bool); f[:3]=f[-3:]=True
        if len(X)<9: return None
        X=tendre(X,f,R,longueur=raide,ferme=False,pas=1.0,tours=8); U=tangentes(X,2); M=np.stack([-U[:,1],U[:,0]],1)
        b=max(0,m0-4); h=min(len(X),m1+4)            # au sec partout sous le chemin, avec un peu de rive à l'endroit repris
        if not any(t.mouille(X+M*d).any() for d in(-ch,0.,ch)) and not any(t.mouille((X+M*d)[b//2:h//2]).any() for d in(-ch-.8,ch+.8)): return X
    return None
def redresser(P,ch,R,G,GE,x0,z0,h=None,bornes=(),portee=60,decal=12,creux=8.5,tirant=4.8,rive=6.0,raide=13.0,choix=None,dit=None,contourner=False):
    """bornes : indices de P à ne pas bouger (portes, carrefours) ; portee : longueur d'approche permise de chaque côté (blocs) ; decal : écart permis avec le tracé d'avant ; choix : {n° de traversée: (axe, c)}."""
    t=Terrain(G,GE,x0,z0); P=np.asarray(P,float); T=passages(t,P,h,creux); faits=[]; demi=ch+2.0; nouv=[]; q0=0
    if not T: return P,[]
    lim=[0]+sorted(int(b) for b in bornes)+[len(P)-1]; morceaux=[]; debut=0
    for n,(i0,i1,surf) in enumerate(T):
        ax=est_droit(P,i0,i1,3)
        lo=max([debut]+[b for b in lim if b<=i0]); suiv=T[n+1][0] if n+1<len(T) else len(P)-1; hi=min([(i1+suiv)//2 if n+1<len(T) else len(P)-1]+[b for b in lim if b>=i1]); ia,ib=max(lo,i0-int(portee/.5)),min(hi,i1+int(portee/.5)); m=(i0+i1)//2; d=P[i1]-P[i0]
        if i1-i0<6: d=P[min(len(P)-1,i1+8)]-P[max(0,i0-8)]
        d=d/max(1e-9,np.hypot(*d)); M=P[m]; mieux=None; L0=(i1-i0)*.5
        if ax and not(choix and n in choix): nouv.append(dict(axe=ax,c=float(P[m][1 if ax=='x' else 0]),deja=True)); continue
        if contourner and surf is not None:
            X=eviter(t,P,i0,i1,ia,ib,ch,R,raide)
            if X is not None: nouv.append(dict(axe=None,deja=False,contourne=True)); morceaux.append((ia,ib,X)); debut=ib; continue
        axes=[choix[n][0]] if choix and n in choix else [q for q,v in(('x',abs(d[0])),('z',abs(d[1]))) if v>.42]
        for axe in axes:
            k=0 if axe=='x' else 1; sens=1 if d[k]>0 else -1; base=math.floor(M[1-k])+parite(ch)
            for o in ([0] if choix and n in choix else range(-decal,decal+1)):
                c=choix[n][1] if choix and n in choix else base+o; a,b=int(math.floor(M[k]))-int(L0)-46,int(math.floor(M[k]))+int(L0)+46; w=t.bande(axe,c,a,b,demi)
                if w is None: continue
                e,g,y=w
                if surf is None: f=float(np.interp(m,np.arange(len(P)),h)); e=g<f-5.0
                e=nd.binary_closing(np.pad(e,12),iterations=3)[12:-12]; L,nn=nd.label(e)
                if not nn: continue
                pos=np.arange(a,b)+.5; z=min(nd.find_objects(L),key=lambda q:max(0,pos[q[0].start]-M[k],M[k]-pos[q[0].stop-1])); u0,u1=a+z[0].start,a+z[0].stop
                if u0<=a+1 or u1>=b-1 or max(0,u0-M[k],M[k]-u1)>14: continue
                r=essai(t,P,ia,ib,u0-rive,u1+rive,axe,c,sens,R,raide)
                if r is None: continue
                X,rm,na,nb=r; hors=np.concatenate([X[:max(0,na)],X[nb+1:]]); mou=int(t.mouille(hors).sum()) if len(hors) else 0; ec=cKDTree(P[ia:ib+1]).query(X)[0]; v=np.diff(np.unwrap(np.arctan2(*np.diff(X[::4],axis=0).T))); tourne=float(np.abs(v).sum())
                gs=t.sol(X); acc=float(np.abs(np.diff(nd.gaussian_filter1d(gs.astype(float),4))).mean()) if len(gs)>9 else 0
                cout=(u1-u0)*1.0+.30*float(np.max(ec))+26*max(0,1-rm/R)**1.0+9*tourne+4.0*mou+60*acc
                if mieux is None or cout<mieux[0]: mieux=(cout,axe,c,u0,u1,X,rm,float(np.max(ec)),mou,sens)
        if mieux is None:
            nouv.append(dict(axe=None,deja=False,i=(i0,i1),surf=surf)); 
            if dit: dit('traversée %d : aucune ligne droite possible'%n)
            continue
        _,axe,c,u0,u1,X,rm,ec,mou,sens=mieux; nouv.append(dict(axe=axe,c=float(c),a=float(u0),b=float(u1),sens=sens,rmin=rm,ecart=ec,eau_dehors=mou,surf=surf,deja=False)); morceaux.append((ia,ib,X)); debut=ib
    if not morceaux: return P,nouv
    o=[]; p=0
    for ia,ib,X in morceaux: o+=[P[p:ia],X]; p=ib+1
    o.append(P[p:]); Q=np.concatenate(o); return reechantillonner_droit(Q),nouv
def reechantillonner_droit(P,pas=.5):
    """Un point tous les demi-blocs, sans jamais arrondir les parties droites (les points restent sur la ligne)."""
    k=np.concatenate([[True],np.hypot(*np.diff(P,axis=0).T)>1e-6]); return reechantillonner(P[k],pas)
