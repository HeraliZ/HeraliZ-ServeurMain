"""Ce que le mod dessine par-dessus les blocs de route : lignes blanches, bordure et trottoir continus, rive de goudron lisse.
bandes(v) : liste de dict(t type, l largeur en cm, d tirets (plein, vide) en cm, r rive blanche, p points [x, y, z] en blocs) ; ecrire(...) : fichier du jar ; triangles(...) : images de contrôle.
Types : « l » ligne blanche, « j » ligne jaune, « a » rive de goudron (points = bord extérieur, le dehors à droite), « t » trottoir (points = bord de la chaussée, le dehors à droite)."""
import json,math,numpy as np
from scipy.spatial import cKDTree
from voirie import *
from bords import _suites
def simplifier(P,tol=.03):
    """Douglas-Peucker sur (x, y, z) : indices gardés."""
    n=len(P); g=np.zeros(n,bool); g[0]=g[-1]=True; pile=[(0,n-1)]
    while pile:
        a,b=pile.pop()
        if b-a<2: continue
        d=P[b]-P[a]; l=np.linalg.norm(d); q=P[a+1:b]-P[a]; e=np.linalg.norm(q-np.outer(q@d/max(l*l,1e-9),d),axis=1) if l>1e-6 else np.linalg.norm(q,axis=1); k=int(np.argmax(e))
        if e[k]>tol or b-a>60: k=k if e[k]>tol else (b-a)//2-1; k+=a+1; g[k]=True; pile+=[(a,k),(k,b)]
    return np.flatnonzero(g)
def hauteurs(v,X):
    """Hauteur de la chaussée en des points quelconques, mêlée aux croisements comme pour les blocs."""
    H=np.zeros(len(X)); W=np.zeros(len(X)); a,b=X.min(0)-12,X.max(0)+12
    for r in v.routes:
        P=r.axe.P
        if (P.max(0)<a).any() or (P.min(0)>b).any(): continue
        D,i=r.axe.arbre.query(X,distance_upper_bound=float(r.CH.max())+7); o=np.isfinite(D)
        if not o.any(): continue
        k=i[o]; w=1/(np.maximum(D[o]-r.CH[k],0)+.35)**3; H[o]+=w*r.axe.h[k]; W[o]+=w
    return np.where(W>0,H/np.maximum(W,1e-12),np.nan)
def bandes(v):
    B=[]; arbres=[(r.axe.arbre,r.CH,r.axe.P.min(0)-8,r.axe.P.max(0)+8) for r in v.routes]
    def ajouter(t,X,y,l,d=None,r=0,m=0):
        o=np.isfinite(y)
        if o.sum()<2: return
        P=np.column_stack([X[:,0],y,X[:,1]])[o]; k=simplifier(P); B.append(dict(t=t,l=int(round(l*100)),d=d,r=r,m=m,p=P[k]))
    places=[(np.array(P),y) for P,m,y in v.places]
    def dans_place(X):
        o=np.zeros(len(X),bool)
        for P,_ in places:
            a,b=P.min(0)-1,P.max(0)+1; m=((X>=a)&(X<=b)).all(1)
            if not m.any(): continue
            q=X[m]; c=np.zeros(len(q),bool); n=len(P)
            for i in range(n):
                (x1,z1),(x2,z2)=P[i],P[(i+1)%n]; t=(z1>q[:,1])!=(z2>q[:,1])
                with np.errstate(divide='ignore',invalid='ignore'): c^=t&(q[:,0]<(x2-x1)*(q[:,1]-z1)/(z2-z1)+x1)
            o[m]|=c
        return o
    for q in v.bords:                                                    # bords : trottoir ou rive
        n=len(q['P']); y=hauteurs(v,q['P']); dehors=dans_place(q['P']+q['N']*.8); dur=q['MA']<3; tr=np.where(q['pont'],np.maximum(q['TR'],1.0),q['TR']); ville=(tr>.4)&dur&~dehors; camp=(tr<=.4)&(q['MA']<=1)
        for m,t in((ville,'t'),(camp,'a')):
            for g in _suites(m,q['ferme']):
                if len(g)<4: continue
                w=np.round(tr[g]*10)/10; r=np.array([v.routes[j].RI[min(k,v.routes[j].axe.n-1)] for j,k in zip(q['j'][g],q['k'][g])]); c=np.flatnonzero((np.diff(w)!=0)|(((np.diff(r)!=0)|(np.diff(q['MA'][g])!=0))&(t=='a')))+1
                for h in np.split(np.arange(len(g)),c):
                    h=np.append(h,h[-1]+1) if h[-1]+1<len(g) else h; k=g[h]
                    if q['ferme'] and len(g)==n and len(c)==0: k=np.append(k,k[0])
                    if len(k)<3: continue
                    ajouter(t,q['P'][k],y[k],float(w[h[0]]) if t=='t' else 1.5,r=int(r[h[0]]) if t=='a' else 0,m=int(q['MA'][k[len(k)//2]]) if t=='a' else 0)
    for j,r in enumerate(v.routes):                                       # lignes de l'axe, arrêtées aux carrefours
        a=r.axe; n=a.n
        if not (r.LI>0).any(): continue
        lib=r.LI>0; e=np.arange(n)
        for i,k,jj,q,_ in v.carrefours:
            for me,moi,autre,ka in((jj==j,q,i,k),(i==j,k,jj,q)):
                if not me: continue
                o=v.routes[autre]; suite=(ka<=14 or ka>=o.axe.n-15) and (moi<=14 or moi>=n-15) and not o.ferme and not r.ferme; larg=float(o.CH[min(ka,o.axe.n-1)])
                if suite: continue
                lib&=np.abs(e-moi)*.5>larg+(3.6 if r.TR[moi]>.4 and o.CH[0]>=3 else 1.2) if (jj==j or larg>=3) else True
        if v.rail is not None:
            for rr,q,i,mode,sn in v.niveaux:
                if rr is r and mode=='niveau': lib&=np.abs(e-q)*.5>4.0/sn
        N=np.stack([-a.T[:,1],a.T[:,0]],1)
        for g in _suites(lib,r.ferme):
            if len(g)<10: continue
            for u in(1,2):
                for h in _suites(r.LI[g]==u,False):
                    if len(h)<10: continue
                    k=g[h]
                    if u==1: ajouter('l',a.P[k],a.h[k],.16,[300,450])
                    else:
                        for s in(-.13,.13): ajouter('l',a.P[k]+N[k]*s,a.h[k],.13)
    for i,k,j,q,_ in v.carrefours:                                        # passages piétons en ville, cédez-le-passage à la campagne
        A,R=v.routes[i],v.routes[j]; k=min(k,A.axe.n-1)
        for S,m,O,mo in((R,q,A,k),(A,k,R,q)):
            if S.CH[m]<3 or O.CH[mo]<3 or S.o.get('rond') or S.MA[m]>1: continue
            if (mo<=14 or mo>=O.axe.n-15) and (m<=14 or m>=S.axe.n-15) and not O.ferme and not S.ferme: continue
            for sens in(-1,1):
                ville=S.TR[m]>.4
                if not ville and S is A: continue                         # la route prioritaire ne s'arrête pas
                if ville and S is A and (min(mo,O.axe.n-1-mo)<=14) and False: continue
                d0=float(O.CH[mo])+(.9 if ville else .5); a0=m+sens*int(d0/.5); a1=m+sens*int((d0+2.6)/.5)
                if not(3<=min(a0,a1) and max(a0,a1)<S.axe.n-3): continue
                if O.ferme and False: continue
                N=np.stack([-S.axe.T[:,1],S.axe.T[:,0]],1); ch=float(S.CH[a0]); ix=np.arange(min(a0,a1),max(a0,a1)+1)
                if ville:
                    d=-ch+.55
                    while d<ch-.4: ajouter('l',S.axe.P[ix]+N[ix]*(d+.25),S.axe.h[ix],.5); d+=1.0
                else:
                    c=S.axe.P[a0]; t=N[a0]*(-sens); s=np.linspace(.3,ch-.45,8); ajouter('l',c+t*s[:,None],np.full(8,S.axe.h[a0]),.42,[55,35])
    return B
def ecrire(B,f,reseau='reseau_v4'):
    o=[]
    for b in B:
        q=np.round(b['p']*100).astype(int); d=np.diff(q,axis=0,prepend=np.zeros((1,3),int)); e={'t':b['t'],'l':b['l'],'p':[int(u) for u in d.ravel()]}
        if b.get('d'): e['d']=b['d']
        if b.get('r'): e['r']=1
        if b.get('m'): e['m']=1
        o.append(e)
    json.dump({'reseau':reseau,'bandes':o},open(f,'w'),separators=(',',':'))
# ------------------------------------------------------------------------------------------------ maillage de contrôle : le même que celui du mod
KERB,HAUT_T,JUPE=.32,.20,.12
def triangles(B,cx,cz,rayon,dessus):
    """dessus(x, z) : hauteur du dessus des blocs. Textures : 4 blanc, 5 jaune, 6 bordure, 7 trottoir, 8 goudron."""
    P_,U,T,K=[],[],[],[]
    def quad(q,uv,tex,c=1.0):
        a,b,_,d=map(np.array,q); n=np.cross(b-a,d-a); l=np.linalg.norm(n)
        if l<1e-9: return
        n/=l; s=(n[1]**2 if n[1]>=0 else n[1]**2*.5)+n[0]**2*.6+n[2]**2*.8
        for tr in((0,1,2),(0,2,3)): P_.append([q[k] for k in tr]); U.append([uv[k] for k in tr]); T.append(tex); K.append(s*c)
    for b in B:
        p=b['p']
        if (np.hypot(p[:,0]-cx,p[:,2]-cz).min()>rayon+40): continue
        S=np.concatenate([[0],np.cumsum(np.hypot(np.diff(p[:,0]),np.diff(p[:,2])))]); L=S[-1]
        if L<.05: continue
        def pt(s): s=min(max(s,0),L); return np.array([np.interp(s,S,p[:,c]) for c in range(3)])
        def rep(s): a,c=pt(s+.75),pt(s-.75); t=a-c; l=max(1e-9,math.hypot(t[0],t[2])); return pt(s),np.array([-t[2]/l,0,t[0]/l])
        pas=.5 if b['t'] in 'lj' else 1.0; s=0.; prec=None
        while s<L-1e-3:
            e=min(L,(math.floor(s/pas+1e-6)+1)*pas); (A,na),(C,nc)=rep(s) if prec is None else prec,rep(e); prec=(C,nc); s0,s=s,e
            if math.hypot(A[0]-cx,A[2]-cz)>rayon: continue
            v0,v1=s0%1.0,(s0%1.0)+(e-s0); y=lambda q,h: np.array([q[0],q[1]+h,q[2]])
            if b['t'] in 'lj':
                if b.get('d'):
                    m=((s0+e)/2)%((b['d'][0]+b['d'][1])/100)
                    if m>b['d'][0]/100: continue
                w=b['l']/200; h=dessus((A[0]+C[0])/2,(A[2]+C[2])/2)
                if h is None: continue
                q=[A-na*w,A+na*w,C+nc*w,C-nc*w]; quad([(u[0],h+.02,u[2]) for u in q],[(0,v0),(1,v0),(1,v1),(0,v1)],4 if b['t']=='l' else 5)
            elif b['t']=='a':
                for d0,d1,h0,h1 in((-1.5,-.75,.03,.055),(-.75,0,.055,.075)): quad([y(A+na*d0,h0),y(A+na*d1,h1),y(C+nc*d1,h1),y(C+nc*d0,h0)],[(d0%1,v0),(d0%1+.75,v0),(d0%1+.75,v1),(d0%1,v1)],8+b.get('m',0))
                quad([y(A,.075),y(A,-JUPE),y(C,-JUPE),y(C,.075)],[(0,v0),(.2,v0),(.2,v1),(0,v1)],8+b.get('m',0))
                if b.get('r'): quad([y(A-na*.62,.074),y(A-na*.46,.08),y(C-nc*.46,.08),y(C-nc*.62,.074)],[(0,v0),(1,v0),(1,v1),(0,v1)],4)
            else:
                w=b['l']/100; quad([y(C,HAUT_T),y(C,-JUPE),y(A,-JUPE),y(A,HAUT_T)],[(0,v1),(.32,v1),(.32,v0),(0,v0)],6); quad([y(A,HAUT_T),y(A+na*KERB,HAUT_T),y(C+nc*KERB,HAUT_T),y(C,HAUT_T)],[(0,v0),(KERB,v0),(KERB,v1),(0,v1)],6)
                n=max(1,int(math.ceil((w-KERB)/1.0-.05))); l=(w-KERB)/n
                for i in range(n): d0,d1=KERB+i*l,KERB+(i+1)*l; quad([y(A+na*d0,HAUT_T),y(A+na*d1,HAUT_T),y(C+nc*d1,HAUT_T),y(C+nc*d0,HAUT_T)],[(0,v0),(min(1,l),v0),(min(1,l),v1),(0,v1)],7)
                quad([y(A+na*w,HAUT_T),y(A+na*w,-JUPE*2),y(C+nc*w,-JUPE*2),y(C+nc*w,HAUT_T)],[(0,v0),(.4,v0),(.4,v1),(0,v1)],6)
                for q_,n_,bt,sg in((A,na,s0<1e-6,1),(C,nc,e>L-1e-6,-1)):
                    if bt: r=[y(q_,HAUT_T),y(q_,-JUPE*2),y(q_+n_*w,-JUPE*2),y(q_+n_*w,HAUT_T)]; quad(r if sg>0 else r[::-1],[(0,0),(1,0),(1,.4),(0,.4)],6)
    if not P_: return np.zeros((0,3,3)),np.zeros((0,3,2)),np.zeros(0,np.int64),np.zeros(0)
    return np.array(P_,float),np.array(U,float),np.array(T,np.int64),np.array(K,float)
