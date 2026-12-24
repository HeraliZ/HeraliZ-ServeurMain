"""Ce que le mod dessine par-dessus les blocs de route : lignes blanches, bordure et trottoir continus, rive de goudron lisse.
bandes(v) : liste de dict(t type, l largeur en cm, d tirets (plein, vide) en cm, r rive blanche, p points [x, y, z] en blocs) ; ecrire(...) : fichier du jar ; triangles(...) : images de contrôle.
Types : « c » chaussée lisse (points = axe, q = écarts de hauteur des deux bords et reste d'arrondi), « l » ligne blanche, « j » ligne jaune, « a » rive (points = bord extérieur, le dehors à droite ; s : surface à combler dans un arrondi de carrefour), « t » trottoir (points = bord de la chaussée, le dehors à droite).
Hauteurs : celles du tracé ; le mod ajoute partout la même marge (7 cm, un peu plus en pente) pour passer juste au-dessus des blocs."""
import json,math,numpy as np
from scipy.spatial import cKDTree
from voirie import *
from bords import _suites
def simplifier(P,tol=.03):
    """Douglas-Peucker sur (x, y, z...) : indices gardés."""
    n=len(P); g=np.zeros(n,bool); g[0]=g[-1]=True; pile=[(0,n-1)]
    while pile:
        a,b=pile.pop()
        if b-a<2: continue
        d=P[b]-P[a]; l=np.linalg.norm(d); q=P[a+1:b]-P[a]; e=np.linalg.norm(q-np.outer(q@d/max(l*l,1e-9),d),axis=1) if l>1e-6 else np.linalg.norm(q,axis=1); k=int(np.argmax(e))
        if e[k]>tol or b-a>60: k=k if e[k]>tol else (b-a)//2-1; k+=a+1; g[k]=True; pile+=[(a,k),(k,b)]
    return np.flatnonzero(g)
class Noeuds:
    """Groupes de carrefours voisins et leurs routes : loin d'eux, une route a simplement la hauteur de son axe (rien à mêler)."""
    def __init__(s,v,rayon=30.):
        s.v=v; C=np.array([c[4] for c in v.carrefours]) if v.carrefours else np.zeros((0,2)); s.C=C; n=len(C); g=np.arange(n)
        def racine(a):
            while g[a]!=a: g[a]=g[g[a]]; a=g[a]
            return a
        if n:
            for a,b in cKDTree(C).query_pairs(rayon): a,b=racine(a),racine(b); g[a]=b
        s.g=np.array([racine(a) for a in range(n)],int); s.routes={}
        for q,c in zip(s.g,v.carrefours): s.routes.setdefault(int(q),set()).update((c[0],c[2]))
        s.arbre=cKDTree(C) if n else None
    def pres(s,X,d=26.):
        """[(numéro du groupe, indices des points de X à moins de d d'un de ses carrefours)]."""
        if s.arbre is None or not len(X): return []
        e,i=s.arbre.query(X,distance_upper_bound=d); o=np.flatnonzero(np.isfinite(e)); q=s.g[i[o]]; return [(int(k),o[q==k]) for k in np.unique(q)]
    def hauteurs(s,X,base):
        H=np.array(base,float)
        for k,o in s.pres(X): h=hauteurs(s.v,X[o],[s.v.routes[j] for j in s.routes[k]]); H[o]=np.where(np.isfinite(h),h,H[o])
        return H
def hauteurs(v,X,routes=None):
    """Hauteur de la chaussée en des points quelconques, mêlée aux croisements comme pour les blocs."""
    H=np.zeros(len(X)); W=np.zeros(len(X)); a,b=X.min(0)-12,X.max(0)+12
    for r in v.routes if routes is None else routes:
        P=r.axe.P
        if (P.max(0)<a).any() or (P.min(0)>b).any(): continue
        D,i=r.axe.arbre.query(X,distance_upper_bound=float(r.CH.max())+7); o=np.isfinite(D)
        if not o.any(): continue
        k=i[o]; w=1/(np.maximum(D[o]-r.CH[k],0)+.35)**3; H[o]+=w*r.axe.h[k]; W[o]+=w
    return np.where(W>0,H/np.maximum(W,1e-12),np.nan)
ROND=.05                                                                 # arrondi en travers : 5 cm au milieu
def bandes(v):
    B=[]; arbres=[(r.axe.arbre,r.CH,r.axe.P.min(0)-8,r.axe.P.max(0)+8) for r in v.routes]
    def ajouter(t,X,y,l,d=None,r=0,m=0,c=0,v=None,q=None,s=0,j=0):
        o=np.isfinite(y)
        if o.sum()<2: return
        P=np.column_stack([X[:,0],y,X[:,1]])[o]; q=None if q is None else np.asarray(q)[o]; k=simplifier(P if q is None else np.column_stack([P,q[:,0]*.7,q[:,1]*.7,q[:,2]*.05])); B.append(dict(t=t,l=int(round(l*100)),d=d,r=r,m=m,c=c,v=v,s=s,j=j,p=P[k],q=None if q is None else q[k]))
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
    # la chaussée : hauteur de l'axe et des deux bords (mêlées aux croisements), arrondi en travers effacé près d'un carrefour où l'on n'est pas prioritaire
    S=[]; Q=Noeuds(v)
    for j,r in enumerate(v.routes):
        n=r.axe.n; N=np.stack([-r.axe.T[:,1],r.axe.T[:,0]],1); y,yl,yr=(Q.hauteurs(X,r.axe.h) for X in(r.axe.P,r.axe.P-N*r.CH[:,None],r.axe.P+N*r.CH[:,None])); f=np.ones(n); hors=np.ones(n,bool); e=np.arange(n)
        N=np.stack([-r.axe.T[:,1],r.axe.T[:,0]],1); T3=[r.axe.P,r.axe.P-N*r.CH[:,None],r.axe.P+N*r.CH[:,None]]
        for a,k,b,q,_ in v.carrefours:
            if b!=j or v.routes[a].MA[min(k,v.routes[a].axe.n-1)]>1: continue
            o=v.routes[a]; suite=(k<=14 or k>=o.axe.n-15) and (q<=14 or q>=n-15) and not o.ferme and not r.ferme
            if suite: continue
            c=float(o.CH[k]); t,u=o.axe.T[k],r.axe.T[min(q,n-1)]; sn=max(.35,abs(t[0]*u[1]-t[1]*u[0])); z=np.abs(e-q)*.5; f=np.minimum(f,np.clip((z-c/sn-.3)/6,0,1)); w=np.flatnonzero(z<c/sn+float(r.CH[min(q,n-1)])*2.5+2)
            D=[o.axe.arbre.query(X[w])[0]<c-.1 for X in T3]; hors[w]&=~(D[0]&D[1]&D[2])
        for rr,q,_,mode,sn in v.niveaux:
            if rr is r and mode=='niveau': z=np.abs(e-q)*.5; hors&=z>2.6/sn; f=np.minimum(f,np.clip((z-2.6/sn)/4,0,1))
        S.append(dict(y=y-.02*(1-f),l=yl-y,r=yr-y,f=f,hors=hors))
    def surface(j,k,d):
        """Hauteur de la chaussée dessinée de la route j, à l'indice k et à l'écart d de l'axe (d > 0 : à droite)."""
        s=S[j]; c=v.routes[j].CH[k]; u=np.clip(d/c,-1,1); return s['y'][k]+np.where(u<0,-u*s['l'][k],u*s['r'][k])+ROND*(1-u*u)*s['f'][k]
    for j,r in enumerate(v.routes):
        for g in _suites((r.MA<=1)&S[j]['hors'],r.ferme):
            if len(g)<3: continue
            g=np.append(g,g[0]) if r.ferme and len(g)==r.axe.n else g; c=np.flatnonzero((np.diff((r.TR[g]>.4).astype(int))!=0)|(np.abs(np.diff(r.CH[g]))>.01))+1
            for h in np.split(np.arange(len(g)),c):
                h=np.append(h,h[-1]+1) if h[-1]+1<len(g) else h
                if len(h)<3: continue
                k=g[h]; ajouter('c',r.axe.P[k],S[j]['y'][k],2*float(r.CH[k[0]]),m=int(r.MA[k[0]]),q=np.stack([S[j]['l'][k],S[j]['r'][k],S[j]['f'][k]],1),j=int(r.TR[k[0]]<=.4))
    for q in v.bords:                                                    # bords : trottoir ou rive
        n=len(q['P']); y=Q.hauteurs(q['P'],[v.routes[j].axe.h[min(k,v.routes[j].axe.n-1)] for j,k in zip(q['j'],q['k'])]); dehors=dans_place(q['P']+q['N']*.8); dur=q['MA']<3; tr=np.where(q['pont'],np.maximum(q['TR'],1.0),q['TR']); ville=(tr>.4)&dur&~dehors&~((q['MA']==2)&(q['TR']<=1.05)&~q['pont']);          # ruelle pavée : des pavés d'un mur à l'autre, sans trottoir
        camp=(tr<=.4)&(q['MA']<=1); loin=np.zeros(n)
        for u,g in Q.pres(q['P']):
            loin[g]=9.
            for o in (v.routes[j] for j in Q.routes[u]):
                if o.MA[0]<=1: D,k=o.axe.arbre.query(q['P'][g],distance_upper_bound=9); w=np.isfinite(D); loin[g[w]]=np.minimum(loin[g[w]],D[w]-o.CH[k[w]])
        loin[loin>8]=0
        coin=(loin>.1)&(q['MA']<=1)&~q['pont']
        for g in _suites(coin,q['ferme']):                                # arrondis : le vide entre les deux chaussées
            if len(g)>=4: ajouter('a',q['P'][g],y[g],3.0,m=int(q['MA'][g[len(g)//2]]),s=1)
        for m,t in((ville,'t'),(camp&np.array([v.routes[j].RI[min(k,v.routes[j].axe.n-1)]>0 for j,k in zip(q['j'],q['k'])]),'a')):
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
        lib=(r.LI>0)&(r.MA<=1); e=np.arange(n)                             # une ligne d'axe se peint sur du goudron, pas sur des pavés ni sur la neige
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
                    ch=float(np.median(r.CH[k]))
                    if u==1: ajouter('l',a.P[k],surface(j,k,0.),.16,[300,450],c=ch)
                    else:
                        for s in(-.13,.13): ajouter('l',a.P[k]+N[k]*s,surface(j,k,s),.13,c=ch)
    for i,k,j,q,_ in v.carrefours:                                        # passages piétons en ville, cédez-le-passage à la campagne
        A,R=v.routes[i],v.routes[j]; k=min(k,A.axe.n-1)
        for S_,m,O,mo,js in((R,q,A,k,j),(A,k,R,q,i)):
            if S_.CH[m]<3 or O.CH[mo]<3 or S_.o.get('rond') or S_.MA[m]>1: continue
            if (mo<=14 or mo>=O.axe.n-15) and (m<=14 or m>=S_.axe.n-15) and not O.ferme and not S_.ferme: continue
            for sens in(-1,1):
                ville=S_.TR[m]>.4
                if not ville and S_ is A: continue                         # la route prioritaire ne s'arrête pas
                if ville and S_ is A and (min(mo,O.axe.n-1-mo)<=14) and False: continue
                d0=float(O.CH[mo])+(.9 if ville else .5); a0=m+sens*int(d0/.5); a1=m+sens*int((d0+2.6)/.5)
                if not(3<=min(a0,a1) and max(a0,a1)<S_.axe.n-3): continue
                if O.ferme and False: continue
                N=np.stack([-S_.axe.T[:,1],S_.axe.T[:,0]],1); ch=float(S_.CH[a0]); ix=np.arange(min(a0,a1),max(a0,a1)+1); e=min(max(m+sens*int((d0+6.5)/.5),2),S_.axe.n-3); tem=[float(q) for sg in(1,-1) for q in(*(S_.axe.P[e]+N[e]*ch*sg),*(N[e]*sg))]
                if ville:
                    d=-ch+.55
                    while d<ch-.4: ajouter('l',S_.axe.P[ix]+N[ix]*(d+.25),surface(js,ix,d+.25),.5,v=tem); d+=1.0
                else:
                    c=S_.axe.P[a0]; t=N[a0]*(-sens); s=np.linspace(.3,ch-.45,8); ajouter('l',c+t*s[:,None],surface(js,np.full(8,a0),-sens*s)+.55*abs(float(S_.axe.h[min(a0+1,S_.axe.n-1)]-S_.axe.h[a0]))/.5,.42,[55,35],v=tem)
    return B
def ecrire(B,f,reseau='reseau_v4'):
    o=[]
    for b in B:
        q=np.round(b['p']*100).astype(int); d=np.diff(q,axis=0,prepend=np.zeros((1,3),int)); e={'t':b['t'],'l':b['l'],'p':[int(u) for u in d.ravel()]}
        if b.get('d'): e['d']=b['d']
        if b.get('r'): e['r']=1
        if b.get('m'): e['m']=1
        if b.get('s'): e['s']=1
        if b.get('j'): e['j']=1
        if b.get('q') is not None: e['q']=[int(round(u*100)) for u in np.asarray(b['q']).ravel()]
        if b.get('c'): e['c']=int(round(b['c']*100))
        if b.get('v'): e['v']=[int(round(u*100)) for u in b['v']]
        o.append(e)
    json.dump({'reseau':reseau,'bandes':o},open(f,'w'),separators=(',',':'))
# ------------------------------------------------------------------------------------------------ maillage de contrôle : le même que celui du mod
KERB,HAUT_T,JUPE=.32,.14,.15
def marge(p): return .07+.55*min(.2,abs(p))
def triangles(B,cx,cz,rayon,dessus=None,cote=None):
    """Textures : 4 blanc, 5 jaune, 6 bordure, 7 trottoir, 8 goudron, 9 goudron usé."""
    from mobilier import haz
    P_,U,T,K=[],[],[],[]
    def quad(q,uv,tex,c=1.0):
        a,b,_,d=map(np.array,q); n=np.cross(b-a,d-a); l=np.linalg.norm(n)
        if l<1e-9: return
        n/=l; s=(n[1]**2 if n[1]>=0 else n[1]**2*.5)+n[0]**2*.6+n[2]**2*.8
        for tr in((0,1,2),(0,2,3)): P_.append([q[k] for k in tr]); U.append([uv[k] for k in tr]); T.append(tex); K.append(s*c)
    for nb,b in enumerate(B):
        p=b['p']
        if (np.hypot(p[:,0]-cx,p[:,2]-cz).min()>rayon+40): continue
        S=np.concatenate([[0],np.cumsum(np.hypot(np.diff(p[:,0]),np.diff(p[:,2])))]); L=S[-1]
        if L<.05: continue
        E=p if b.get('q') is None else np.column_stack([p,b['q']])
        def pt(s): s=min(max(s,0),L); return np.array([np.interp(s,S,E[:,c]) for c in range(E.shape[1])])
        def rep(s): a,c=pt(s+.75),pt(s-.75); t=a-c; l=max(1e-9,math.hypot(t[0],t[2])); return pt(s),np.array([-t[2]/l,0,t[0]/l]),marge(t[1]/l)
        s=0.; prec=None; run=-1; tc_=None
        while s<L-1e-3:
            e=min(L,math.floor(s+1e-6)+1.0); (A,na,oa),(C,nc,oc)=rep(s) if prec is None else prec,rep(e); prec=(C,nc,oc); s0,s=s,e
            if math.hypot(A[0]-cx,A[2]-cz)>rayon: continue
            v0,v1=0.,e-s0; Y=lambda q,n,d,h: (q[0]+n[0]*d,q[1]+h,q[2]+n[2]*d)
            if b['t'] in 'lj':
                w=b['l']/200
                for u0,u1 in((s0,min(e,s0+.5)),(s0+.5,e)):
                    if u1<=u0+1e-6: continue
                    if b.get('d') and ((u0+u1)/2)%((b['d'][0]+b['d'][1])/100)>b['d'][0]/100: continue
                    (A1,n1,o1),(C1,n2,o2)=rep(u0),rep(u1); quad([Y(A1,n1,-w,o1+.014),Y(A1,n1,w,o1+.014),Y(C1,n2,w,o2+.014),Y(C1,n2,-w,o2+.014)],[(0,u0-s0),(1,u0-s0),(1,u1-s0),(0,u1-s0)],4 if b['t']=='l' else 5)
            elif b['t']=='c':
                ch=b['l']/200; n=max(1,int(round(2*ch))); w=2*ch/n
                def H(q,o,d): u=d/ch; return q[1]+(-u*q[3] if u<0 else u*q[4])+ROND*(1-u*u)*q[5]+o
                for i in range(n):
                    d0,d1=-ch+i*w,-ch+(i+1)*w; m=b.get('m',0); neuf=haz(nb,int(s0//46),3)<(.75 if m==0 else .38); neuf^=haz(nb,int(s0//9),int(i//3),11)<.10
                    f=lambda q,n_,o,d: (q[0]+n_[0]*d,H(q,o,d),q[2]+n_[2]*d); quad([f(A,na,oa,d0),f(A,na,oa,d1),f(C,nc,oc,d1),f(C,nc,oc,d0)],[(0,v0),(w,v0),(w,v1),(0,v1)],8 if neuf else 9)
                if b.get('j'):
                    for sg in(-1,1): d=sg*ch; q=[f(A,na,oa,d),(A[0]+na[0]*d,A[1]-JUPE,A[2]+na[2]*d),(C[0]+nc[0]*d,C[1]-JUPE,C[2]+nc[2]*d),f(C,nc,oc,d)]; quad(q if sg>0 else q[::-1],[(0,v0),(.2,v0),(.2,v1),(0,v1)],8+b.get('m',0))
            elif b['t']=='a':
                if b.get('s'):
                    w=b['l']/100
                    for i in range(3): d0,d1=-w+i*w/3,-w+(i+1)*w/3; quad([Y(A,na,d0,oa-.012),Y(A,na,d1,oa-.012),Y(C,nc,d1,oc-.012),Y(C,nc,d0,oc-.012)],[(0,v0),(1,v0),(1,v1),(0,v1)],8+b.get('m',0))
                    quad([Y(A,na,0,oa-.012),Y(A,na,0,-JUPE),Y(C,nc,0,-JUPE),Y(C,nc,0,oc-.012)],[(0,v0),(.2,v0),(.2,v1),(0,v1)],8+b.get('m',0))
                if b.get('r'): quad([Y(A,na,-.62,oa+.03),Y(A,na,-.46,oa+.026),Y(C,nc,-.46,oc+.026),Y(C,nc,-.62,oc+.03)],[(0,v0),(1,v0),(1,v1),(0,v1)],4)
                if b.get('r') and cote is not None:                       # accotement lisse, comme RoutesRendu.accotement : la matière du bord, la même sur huit mètres
                    if int(s0+1e-6)//8!=run:
                        run=int(s0+1e-6)//8; tc_=None
                        for o_ in(1,4,7):
                            q_,n_,_=rep(min(run*8+o_,L)); tc_=tc_ or cote(q_[0]+n_[0]*1.15,q_[2]+n_[2]*1.15)
                    if tc_: quad([Y(A,na,0,oa-.004),Y(A,na,.72,oa-.004),Y(C,nc,.72,oc-.004),Y(C,nc,0,oc-.004)],[(0,v0),(.72,v0),(.72,v1),(0,v1)],tc_); quad([Y(A,na,.72,oa-.004),Y(A,na,1.02,-.09),Y(C,nc,1.02,-.09),Y(C,nc,.72,oc-.004)],[(.72,v0),(1,v0),(1,v1),(.72,v1)],tc_)
            else:
                w=b['l']/100; ta,tc=oa+HAUT_T,oc+HAUT_T; quad([Y(C,nc,0,tc),Y(C,nc,0,-JUPE),Y(A,na,0,-JUPE),Y(A,na,0,ta)],[(0,v1),(.32,v1),(.32,v0),(0,v0)],6); quad([Y(A,na,0,ta),Y(A,na,KERB,ta),Y(C,nc,KERB,tc),Y(C,nc,0,tc)],[(0,v0),(KERB,v0),(KERB,v1),(0,v1)],6)
                n=max(1,int(math.ceil((w-KERB)/1.0-.05))); l=(w-KERB)/n
                for i in range(n): d0,d1=KERB+i*l,KERB+(i+1)*l; quad([Y(A,na,d0,ta),Y(A,na,d1,ta),Y(C,nc,d1,tc),Y(C,nc,d0,tc)],[(0,v0),(min(1,l),v0),(min(1,l),v1),(0,v1)],7)
                quad([Y(A,na,w,ta),Y(A,na,w,-JUPE*2),Y(C,nc,w,-JUPE*2),Y(C,nc,w,tc)],[(0,v0),(.4,v0),(.4,v1),(0,v1)],6)
                for q_,n_,t_,bt,sg in((A,na,ta,s0<1e-6,1),(C,nc,tc,e>L-1e-6,-1)):
                    if bt: r=[Y(q_,n_,0,t_),Y(q_,n_,0,-JUPE*2),Y(q_,n_,w,-JUPE*2),Y(q_,n_,w,t_)]; quad(r if sg>0 else r[::-1],[(0,0),(1,0),(1,.4),(0,.4)],6)
    if not P_: return np.zeros((0,3,3)),np.zeros((0,3,2)),np.zeros(0,np.int64),np.zeros(0)
    return np.array(P_,float),np.array(U,float),np.array(T,np.int64),np.array(K,float)
