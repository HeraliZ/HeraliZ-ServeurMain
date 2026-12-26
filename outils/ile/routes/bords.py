"""Bords exacts de la chaussée : une ligne continue et lisse de chaque côté de chaque route, arrondie aux carrefours, refermée aux impasses.
Les blocs se rangent d'après elle (aucun trottoir ne mord sur la chaussée) et le mod dessine dessus la bordure, le trottoir, la rive de goudron et les lignes blanches."""
import math, numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage
def _doux(X,sig=2.0):
    """Lissage léger qui laisse les deux bouts en place."""
    m=min(len(X)-1,8)
    if m<2: return X
    Q=np.concatenate([2*X[0]-X[m:0:-1],X,2*X[-1]-X[-2:-m-2:-1]]); return ndimage.gaussian_filter1d(Q,sig,axis=0,mode='nearest')[m:m+len(X)]
def _droite(T): return np.stack([-T[...,1],T[...,0]],-1)
def _suites(m,ferme):
    """Suites d'indices vrais de m ; une suite qui passe par la couture d'une boucle est d'un seul tenant."""
    i=np.flatnonzero(m)
    if not len(i): return []
    g=np.split(i,np.flatnonzero(np.diff(i)>1)+1)
    if ferme and len(g)>1 and g[0][0]==0 and g[-1][-1]==len(m)-1: g=[np.concatenate([g[-1],g[0]])]+g[1:-1]
    return g
def contours(v,rayon=5.5):
    """[dict(P points tous les demi-blocs, N normale vers l'extérieur, j route, k indice sur l'axe, ferme)], l'extérieur toujours à droite du sens de parcours."""
    R=v.routes; att=set()
    for i,k,j,q,_ in v.carrefours:
        ni,nj=R[i].axe.n,R[j].axe.n
        if not R[j].ferme:
            if q<=4: att.add((j,0))
            if q>=nj-5: att.add((j,1))
        if not R[i].ferme:
            if k<=14: att.add((i,0))
            if k>=ni-15: att.add((i,1))
    brut=[]                                                              # (P, N, j, k, fermé)
    for j,r in enumerate(R):
        P,T=r.axe.P,r.axe.T; N=_droite(T); n=len(P); c=r.CH[:,None]; K=np.arange(n); D=(P+N*c,N,K); G=((P-N*c)[::-1],-N[::-1],K[::-1])
        if r.ferme:
            for A in(D,G): brut.append((*A[:2],np.full(n,j),A[2],True))
            continue
        def bout(e):
            p,t,m=P[e],T[e],N[e]; ch=float(r.CH[e]); a=np.linspace(0,np.pi,max(6,int(ch*np.pi/.5))+1)[1:-1]; s=1 if e else -1; u=(np.cos(a)[:,None]*m+np.sin(a)[:,None]*t)*s; return p+ch*u,u,np.full(len(a),K[e])
        b1=None if (j,1) in att else bout(-1); b0=None if (j,0) in att else bout(0)
        L=[([D,b1,G,b0],True)] if b1 and b0 else [([D,b1,G],False)] if b1 else [([G,b0,D],False)] if b0 else [([D],False),([G],False)]
        for l,f in L: A=[np.concatenate([q[k] for q in l]) for k in range(3)]; brut.append((A[0],A[1],np.full(len(A[0]),j),A[2],f))
    B=[(r.axe.P.min(0)-r.CH.max()-1,r.axe.P.max(0)+r.CH.max()+1) for r in R]; S=[]
    for P,N,J,K,f in brut:                                               # on retire ce qui est dans la chaussée d'une autre route
        j=int(J[0]); a,b=P.min(0),P.max(0); m=np.ones(len(P),bool)
        for i,r in enumerate(R):
            if i==j or (B[i][0]>b).any() or (B[i][1]<a).any(): continue
            D,k=r.axe.arbre.query(P,distance_upper_bound=float(r.CH.max())+.2); o=np.isfinite(D); o[o]=D[o]<r.CH[k[o]]-.04; m&=~o
        if m.all(): S.append(dict(P=P,N=N,j=J,k=K,ferme=f)); continue
        for g in _suites(m,f):
            if len(g)>=3: S.append(dict(P=P[g],N=N[g],j=J[g],k=K[g],ferme=False))
    # raccords : la fin d'un bord rejoint le début du suivant, avec un arrondi
    O=[q for q in S if not q['ferme']]; lien={}; pris=set()
    if O:
        fin=np.array([q['P'][-1] for q in O]); deb=np.array([q['P'][0] for q in O]); D=np.hypot(fin[:,None,0]-deb[None,:,0],fin[:,None,1]-deb[None,:,1]); l=sorted((D[a,b],a,b) for a,b in zip(*np.nonzero(D<4.5)))
        for d,a,b in l:
            if a in lien or b in pris: continue
            lien[a]=b; pris.add(b)
    L=[q['P'].shape[0]*.5 for q in O]; arr={}; coupe_f=np.zeros(len(O)); coupe_d=np.zeros(len(O))
    for a,b in lien.items():
        A,Q=O[a]['P'],O[b]['P']; na,nb=min(5,len(A)-1),min(5,len(Q)-1); C=(A[-1]+Q[0])/2; u=A[-1-na]-A[-1]; w=Q[nb]-Q[0]; u=u/max(1e-9,np.hypot(*u)); w=w/max(1e-9,np.hypot(*w)); th=math.acos(max(-1,min(1,float(u@w))))
        petit=min(float(v.routes[int(O[a]['j'][-1])].CH[0]),float(v.routes[int(O[b]['j'][0])].CH[0])); r=rayon if petit>=3 else 3.0
        t=0.0 if th>2.75 else min(r/max(.2,math.tan(th/2)),.46*L[a],.46*L[b],13.0); coupe_f[a]=t; coupe_d[b]=t; arr[a]=(C,t)
    vus=set(); ch=[q for q in S if q['ferme']]
    def morceau(i):
        q=O[i]; n=len(q['P']); a=int(round(coupe_d[i]/.5)); b=n-int(round(coupe_f[i]/.5)); b=max(b,a+2); return {c:q[c][a:b] for c in('P','N','j','k')}
    def arc(a,b,M,Q):
        C,t=arr[a]; p,q=M['P'][-1],Q['P'][0]; lg=max(np.hypot(*(p-C))+np.hypot(*(q-C)),np.hypot(*(q-p))); n=max(2,int(lg/.5)); s=np.linspace(0,1,n+1)[1:-1]
        if t<=0: X=p+(q-p)*s[:,None]
        else: X=((1-s)**2)[:,None]*p+(2*s*(1-s))[:,None]*C+(s**2)[:,None]*q
        d=s<.5; return dict(P=X,N=np.zeros_like(X),j=np.where(d,M['j'][-1],Q['j'][0]),k=np.where(d,M['k'][-1],Q['k'][0]))
    debuts=[i for i in range(len(O)) if i not in pris]+list(range(len(O)))
    for i in debuts:
        if i in vus: continue
        l=[]; c=i; f=False
        while c not in vus:
            vus.add(c); M=morceau(c); l.append(M)
            if c not in lien: break
            n=lien[c]
            if n in vus: 
                if n==i: l.append(arc(c,n,M,morceau(n))); f=True
                break
            l.append(arc(c,n,M,morceau(n))); c=n
        ch.append({**{k:np.concatenate([q[k] for q in l]) for k in('P','N','j','k')},'ferme':f})
    for q in ch:                                                         # points réguliers, normales propres
        P=q['P']; f=q['ferme']; E=np.concatenate([P,P[:1]]) if f else P; d=np.hypot(*np.diff(E,axis=0).T); s=np.concatenate([[0],np.cumsum(d)]); g=np.concatenate([[True],np.diff(s)>1e-6]); s,E=s[g],E[g]; ix=np.arange(len(g))[g]%len(P); n=max(2,int(round(s[-1]/.5))); t=np.linspace(0,s[-1],n+1); t=t[:-1] if f else t
        X=np.stack([np.interp(t,s,E[:,0]),np.interp(t,s,E[:,1])],1); u=ix[np.clip(np.searchsorted(s,t,side='right')-1,0,len(ix)-1)]; X=ndimage.gaussian_filter1d(X,2.0,axis=0,mode='wrap') if f else _doux(X); a,b=(np.roll(X,-2,0),np.roll(X,2,0)) if f else (X[np.minimum(np.arange(len(X))+2,len(X)-1)],X[np.maximum(np.arange(len(X))-2,0)]); T=a-b; T/=np.maximum(np.hypot(*T.T),1e-9)[:,None]; q.update(P=X,N=_droite(T),j=q['j'][u].astype(int),k=q['k'][u].astype(int),s=t)
    return [q for q in ch if len(q['P'])>=4]
def attributs(v,C):
    """Réglages du profil le long de chaque bord : demi-chaussée, trottoir, accotement, matière, pont."""
    for q in C:
        n=len(q['P']); 
        for a in('CH','TR','HT','AC','MA'): q[a]=np.zeros(n,np.float32)
        q['pont']=np.zeros(n,bool)
        for j in np.unique(q['j']):
            r=v.routes[j]; m=q['j']==j; k=np.minimum(q['k'][m],r.axe.n-1)
            for a in('CH','TR','HT','AC','MA'): q[a][m]=getattr(r,a)[k]
            z=np.zeros(len(k),bool)
            for p0,p1 in r.ponts: z|=(k>=p0)&(k<=p1)
            q['pont'][m]=z
    return C
