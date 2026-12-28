"""Pose les routes, les rues et la voie ferrée sur l'île : appliquer(T, reseaux) -> (T, poses).

T : tableaux du terrain [z + 2048, x + 2048] (h, n, mat, eau...), modifiés sur place, plus `occupe` : 1 chaussée, 2 trottoir ou accotement, 3 talus et bas-côté (pas d'arbre), 4 voie ferrée, 5 pont.
reseaux : {"general": reseau.json, "villes": [{"classe", "points", ...}]} ; poses : tableau [x, y, z, identifiant de blocs.py] de tout ce qui dépasse du sol (ponts, tunnels, voie, panneaux).
"""
import json,math,sys,time,warnings
from pathlib import Path
ICI=Path(__file__).resolve().parent
for _p in (str(ICI),str(ICI.parent)):
    if _p not in sys.path: sys.path.insert(0,_p)
import numpy as np
from scipy import ndimage as nd
import blocs as B
from voirie import *
import matieres_routes as MR
import ponts as PO
import ouvrages as OU
import rail_ponts as RP
import mobilier as MO
from rail import Voie,Gare,RAIL
DEMI=2048
class Tampon:
    """Blocs posés au-dessus ou en dessous du sol ; le dernier posé à un endroit l'emporte."""
    def __init__(s): s.b={}; s.objets=[]; s._id={}
    def id(s,e):
        i=s._id.get(e)
        if i is None: i=s._id[e]=B.ID('air' if e=='air' else e)
        return i
    def pose(s,x,y,z,e): s.b[(int(x),int(y),int(z))]=s.id(e)
    def lire(s,x,y,z): return s.b.get((int(x),int(y),int(z)))
    def tableau(s):
        if not s.b: return np.zeros((0,4),np.int32)
        k=np.array(list(s.b.keys()),np.int32); v=np.array(list(s.b.values()),np.int32); return np.concatenate([k,v[:,None]],1)
# ------------------------------------------------------------------------------------------------ bruits (mêmes partout, quelle que soit la fenêtre)
_T=np.random.RandomState(5).rand(65536)
def hachage(a,b,c=0): return _T[(a.astype(np.int64)*73856093^b.astype(np.int64)*19349663^np.int64(c)*83492791)&65535]
def bruit(X,Z,ech,g=0,octaves=2):
    """Bruit doux 0..1 aux points (X, Z)."""
    o=0.0; p=0.0
    for k in range(octaves):
        e=ech/2**k; x,z=X/e+17.3*k,Z/e-9.1*k; i,j=np.floor(x).astype(np.int64),np.floor(z).astype(np.int64); u,w=x-i,z-j; u=u*u*(3-2*u); w=w*w*(3-2*w); q=lambda a,b: hachage(i+a,j+b,g+31*k)
        o=o+((q(0,0)*(1-u)+q(1,0)*u)*(1-w)+(q(0,1)*(1-u)+q(1,1)*u)*w)/2**k; p+=1/2**k
    return o/p
HERBE_ICI=255
NOMS_MAT={'herbe':HERBE_ICI,'neuf':MR.ASPHALTE,'use':MR.ASPHALTE_USE,'pave':MR.PAVE,'sable':MR.PISTE,'neige':MR.NEIGE_R,'gravier':MR.GRAVIER_R,'terre':MR.TERRE_R,'sentier':MR.TERRE_R,'beton':MR.BETON,'medina':MR.DALLE_MEDINA}
CODE=np.array([NOMS_MAT[m] for m in MATIERES_ROUTE],np.uint8)
import cours_gares as CG
def peindre(v,bio,sol=None):
    """Matière de chaque case de voie (code de matieres_routes), 0 : garder celle du terrain. Usure par grandes plaques et reprises dans le sens de la route."""
    k,i=np.nonzero(v.zone); z=v.zone[k,i]; X,Z=(i+v.x0).astype(float),(k+v.z0).astype(float); q=v.qui[k,i]; ix=v.ix[k,i]; d=np.where(np.isfinite(v.d[k,i]),v.d[k,i],0); ab=v.ab[k,i]; o=np.zeros(len(k),np.uint8); D=v.D[k,i]; b=bio[k,i]; carr=v.carref[k,i]
    ch=np.zeros(len(k),np.float32); ma=np.zeros(len(k),np.int64); gr=np.zeros(len(k),np.int64); tr=np.zeros(len(k),np.float32); G=list(GENRES)
    for j in np.unique(q):
        r=v.routes[j]; m=q==j; n=np.minimum(ix[m],r.axe.n-1); ch[m]=r.CH[n]; ma[m]=r.MA[n]; tr[m]=r.TR[n]; gr[m]=G.index(r.genre)
    n1=bruit(X,Z,3.2,7); n2=bruit(X,Z,4.5,13); c=z==CHAUSSEE; code=CODE[ma]; asph=(ma<=1)&c; ad=np.abs(d)
    t=hachage(ab//46,q,3); neuf=np.where(ma==0,t<.75,t<.38); rep=(hachage(ab//9,(d+ch)//3.6,11)<.10)&~carr; neuf=neuf^rep; o[asph]=np.where(neuf,MR.ASPHALTE,MR.ASPHALTE_USE)[asph]
    m=asph&(tr<=.4)&(ch-ad<2.3); o[m]=np.where(ma==0,MR.ASPHALTE,MR.ASPHALTE_USE)[m]      # le long des rives, un seul goudron : celui de la bande lisse que le mod dessine dessus
    m=c&~asph; o[m]=code[m]
    TE,NE=MATIERES_ROUTE.index('terre'),MATIERES_ROUTE.index('neige')          # rue ou piste de neige : de la neige tassée partout, jamais de goudron ; les ornières se voient à leur creux
    pis=c&(ma==MATIERES_ROUTE.index('sable')); o[pis&(np.abs(ad-1.45)<.55)]=MR.PISTE_ORNIERE
    # un chemin de terre qui débouche sur une route : les premiers mètres sont goudronnés, puis le goudron s'effrite
    for a,ka,j,qj,p in v.carrefours:
        A,R=v.routes[a],v.routes[j]
        if R.MA[qj]>=3 and R.MA[qj]!=NE and A.MA[ka]<=1 and R.genre!='sentier':
            m=np.flatnonzero((np.abs(X-p[0])<24)&(np.abs(Z-p[1])<24)&c&(q==j)&(ma>=3)); s=np.abs(ix[m]*.5-qj*.5)-A.CH[ka]; o[m[s<6.5+5.5*(n1[m]-.25)]]=MR.ASPHALTE_USE
    o[z==BORDURE]=MR.BORDURE; o[z==TROTTOIR]=MR.TROTTOIR; o[z==LISIERE]=0; m=(ma==MATIERES_ROUTE.index('pave'))&(tr<=1.05)&((z==BORDURE)|(z==TROTTOIR)|(z==LISIERE)); o[m]=MR.PAVE          # ruelle pavée : des pavés d'un mur à l'autre
    m=(ma==NE)&((z==BORDURE)|(z==TROTTOIR)|(z==LISIERE)); o[m]=MR.NEIGE_R                                                                                                     # rue enneigée : la neige couvre aussi les trottoirs, plus de dalles en dents de scie
    a=z==ACCOT; froid=(b==10)|(b==11); sec=(b==8)
    n_=np.zeros(len(k),np.int64) if sol is None else sol[k,i]; sable=np.isin(n_,(5,7,10,21)); blanc=np.isin(n_,(6,19,20))          # sable ou neige sous le chemin
    def doux(m,sig):
        """Contour d'une matière sans crans d'une case : le masque est lissé puis coupé à la moitié."""
        M=np.zeros(v.zone.shape,np.float32); M[k[m],i[m]]=1; return nd.gaussian_filter(M,sig,mode='constant')[k,i]>.5
    st=(ma==TE)|(ma==MATIERES_ROUTE.index('sentier')); t=st&(c&(o!=MR.ASPHALTE_USE)|a&(n2<.55)); d_=doux(t|st&c,1.0); q=st&(c|a)&(o!=MR.ASPHALTE_USE); o[q]=np.where(d_[q],np.where((sec|sable)[q],MR.PISTE,np.where((froid|blanc)[q],MR.NEIGE_R,MR.TERRE_R)),0)      # chemins et sentiers : une seule matière (terre ; sable tassé dans le désert ; neige tassée au froid), au bord irrégulier mais sans dents
    g=a&~st; m=doux((c|(z==BORDURE)|(z==TROTTOIR))|g&((D<1.25)|(n2>.45)),1.1)&g; o[m]=MR.GRAVIER_R; o[m&sec]=MR.PISTE; o[a&froid]=MR.NEIGE_R; w=g&(ma==MATIERES_ROUTE.index('sable')); o[w]=np.where(m[w],MR.PISTE,0)
    for m,mat in v.mat_place.values():
        t=np.zeros(v.zone.shape,bool); t[m]=True; o[t[k,i]&(z==PLACE)]=NOMS_MAT.get(mat,MR.PAVE)
    o[o==HERBE_ICI]=0
    return k,i,o
def surface(T): return T['h'].astype(np.float32)+1+T['n'].astype(np.float32)/8
def pont_droit(v,X,c,o,nom):
    """Rue ou sentier d'une équipe de ville qui passe l'eau : le pont est remis droit, dans l'axe, et la rue tourne avant et après. Rend la ligne corrigée."""
    e=v.eau_sous(X)>-90
    if not e.any(): return X
    import droit as DR
    g=GENRES[c]; ch=float(o.get('ch',g['ch'])); grand=c in('avenue','rue','nationale','departementale'); l=[]
    Y,p=DR.redresser(X,ch,min(float(o.get('R',g['R'])),24.),v.G,v.GE,v.gx,v.gz,portee=42 if grand else 16,decal=10 if grand else 6,rive=5. if grand else 2.5,raide=9. if grand else 5.,dit=l.append,contourner=not grand)
    if l: print('[routes] %s : pont resté en biais (%s)'%(nom,'; '.join(l)))
    return Y
def accoster(v,X,ch,n):
    """Un petit chemin qui rejoint une grande route s'y arrête au plus court : il ne la longe jamais en mordant sur son bord."""
    for sens in(0,1):
        X=X[::-1]
        for r in v.routes[:n]:
            if (X[-1]<r.axe.P.min(0)-12).any() or (X[-1]>r.axe.P.max(0)+12).any(): continue
            d,i=r.axe.arbre.query(X,distance_upper_bound=14); ok=np.isfinite(d); w=np.zeros(len(X),bool); w[ok]=d[ok]<r.CH[i[ok]]+r.AC[i[ok]]+ch+1; k=len(X)-(np.flatnonzero(~w)[-1]+1) if (~w).any() else len(X)
            if k*.5<=float(r.CH.min()+r.AC.min())+ch+6 or k==len(X): continue
            a=X[len(X)-k-1]; q=r.axe.P[int(r.axe.arbre.query(a)[1])]; m=max(2,int(np.hypot(*(q-a))/.5)); X=np.concatenate([X[:len(X)-k-1],a+(q-a)*np.linspace(0,1,m)[:,None]]); break
        for r in v.routes[:n]:                                            # et jamais contre la culée d'un pont : il arrive quelques mètres plus loin
            for u in r.o.get('ouvrages') or ():
                c=0 if u['axe']=='x' else 1; L=float(r.CH.max())
                for bout,sg in((u['a'],-1),(u['b'],1)):
                    t=(X[:,c]-bout)*sg; la=np.abs(X[:,1-c]-u['c'])
                    if not(la[-1]<L+3 and -3<t[-1]<15): continue
                    dedans=(la<L+8)&(t>-8)&(t<16); k=len(X)-(np.flatnonzero(~dedans)[-1]+1) if (~dedans).any() else len(X)
                    if k==len(X): continue
                    p=[0,0]; p[c],p[1-c]=bout+sg*17,u['c']; q=r.axe.P[int(r.axe.arbre.query(p)[1])]; a=X[len(X)-k-1]; m=max(2,int(np.hypot(*(q-a))/.5)); X=np.concatenate([X[:len(X)-k-1],a+(q-a)*np.linspace(0,1,m)[:,None]])
    return X
PLATS=('petit_','poste_barrage','arctique_garde','militaire_poste_garde','gaz_garde','hameau_porte')
def paliers(v):
    """Un barrage, un poste de garde ou un accident posé SUR une route est plat : la route l'est donc aussi sur toute sa longueur, à sa hauteur, et monte ou descend avant et après. Le chemin d'un bunker arrive à la hauteur de sa porte."""
    R=sys.modules.get('registre'); TOUS=getattr(R,'TOUS',None) or {}
    for nom,m in list(sys.modules.items()):
        if not nom.startswith('ville_'): continue
        for q in getattr(m,'POSES',None) or ():
            o=q[5] if len(q)>5 and isinstance(q[5],dict) else {}; b=TOUS.get(q[0]); route=bool(o.get('route')) and q[0].startswith(PLATS); bunker=q[0].startswith('bunker_') and o.get('y') is not None
            if b is None or not(route or bunker): continue
            l,_,d=b['taille']; l,d=(d,l) if q[4]%2 else (l,d); a=np.array([q[2],q[3]],float); c=a+(l,d); com={'y':None if o.get('y') is None else float(o['y'])+1,'nom':q[0]}
            for r in v.routes:
                P=r.axe.P
                if (P.max(0)<a).any() or (P.min(0)>c).any(): continue
                g,n=nd.label(((P>=a)&(P<c)).all(1))
                for w in nd.find_objects(g):
                    i,j=w[0].start,w[0].stop-1
                    if j-i<8 or bunker and not(r.genre in('chemin','sentier') and (i<6 or j>len(P)-7)): continue
                    r.paliers.append((i,j,com))
def chantier(T,reseaux,fen=None):
    """Toutes les voies, calculées (emprise, hauteurs, talus) mais pas encore posées."""
    sol=surface(T); eau=np.where(T['eau']>T['h'],T['eau']+.9,-99.).astype(np.float32); g=reseaux.get('general') or {}; rail=Voie.lire(g['rail'],g.get('gares',())) if g.get('rail') else None
    v=Voirie(sol,-DEMI,-DEMI,eau,None,rail,fen); S=(slice(v.z0+DEMI,v.z0+DEMI+v.H),slice(v.x0+DEMI,v.x0+DEMI+v.W)); v.meuble=np.isin(T['bio'][S],(2,8,10,11))|np.isin(T['mat'][S],(5,6,7,10,19,20,21))        # neige et sable
    for q in g.get('routes',()):
        t=[(a,b,{**TRAVERSEE,'axe':1}) for _,a,b in q.get('traversees',())] if GENRES[q['classe']]['rive'] else []; o={k:q[k] for k in('pont','rail','tirant','ouvrages') if q.get(k)}
        v.route(q['nom'],q['classe'],axe=reechantillonner(q['points'],.5),troncons=t,**o)
    ng=len(v.routes)
    if g.get('gares'):                                                   # cours des gares : terrain plat sous les quais, place devant
        for P,mat,y in CG.cours(g['gares']): v.place(P,mat,y)
    for n,q in enumerate(reseaux.get('villes',())):
        c=q.get('classe','rue'); P=q.get('points') or []; nom=q.get('nom') or '%s_%d'%(q.get('ville',''),n)
        try:
            if c=='rond_point': v.rond_point(*q['centre'],q.get('rayon',15),q.get('genre','rue'))
            elif c=='place': v.place(P,q.get('mat','pave'),q.get('y'))
            else:
                o={k:q[k] for k in('ch','tr','mat','pente','pont') if k in q}; c=c if c in GENRES else 'rue'; P=np.asarray(P,float)
                if len(P)<2: continue
                fin=np.median(np.hypot(*np.diff(P,axis=0).T))<=2.6; ferme=q.get('ferme',False); X=reechantillonner(P,.5) if fin else ligne_ville(P,o.get('R',GENRES[c]['R']),.5,ferme)
                if X is None or len(X)<4: continue
                if not ferme and c in('chemin','sentier'): X=accoster(v,X,float(o.get('ch',GENRES[c]['ch'])),ng)
                if not ferme: X=pont_droit(v,X,c,o,nom)
                if not ferme and c not in('chemin','sentier') and g.get('gares') and not o.get('pont'): X=CG.finir(np.asarray(X,float),g['gares'])
                v.route(nom,c,None,ferme,X,**o)
        except Exception as e: print('[routes] rue %s (%s) sautée : %s: %s'%(nom,q.get('ville'),type(e).__name__,e))
    paliers(v)
    with warnings.catch_warnings(): warnings.simplefilter('ignore'); v.calculer()
    if rail is not None:                                                  # passages à niveau dans le tracé du train
        for r,q,i,mode,sn in v.niveaux:
            if mode!='niveau': continue
            L=(float(r.CH[q])+max(float(r.TR[q]),float(r.AC[q]))+.6)/sn
            for j in range(int(-L)-1,int(L)+2):
                if rail.G[(i+j)%rail.n] not in 'TP': rail.G[(i+j)%rail.n]='x'
    return v
def poser(T,v,general=None):
    """Écrit le chantier dans T et rend le tampon des blocs hors sol."""
    H,W=v.H,v.W; S=(slice(v.z0+DEMI,v.z0+DEMI+H),slice(v.x0+DEMI,v.x0+DEMI+W)); h,n,mat,eau,occ,bio=T['h'][S],T['n'][S],T['mat'][S],T['eau'][S],T['occupe'][S],T['bio'][S]
    def ecrire(m,y):
        e=np.round(y*8).astype(np.int32); h[m]=e//8-1; n[m]=e%8; w=eau[m]; w[w<=h[m]]=-99; eau[m]=w
    z=v.zone; pris=(z>0)&~v.pont; m=v.touche&~pris&~v.pont; ecrire(m,v.sol[m]); occ[m&(np.abs(v.sol-v.sol0)>.2)]=3; occ[(v.Db<=2.6)&~pris]=3
    gz,gx=np.gradient(nd.gaussian_filter(v.sol,.8)); r=np.hypot(gx,gz); t=m&(r>1.25)&(np.abs(v.sol-v.sol0)>.6); froid=(bio==10)|(bio==11); mat[t]=np.where(bio[t]==8,7,14)     # talus très raide : roche (grès dans le désert)
    ecrire(pris,v.top[pris]); k,i,c=peindre(v,bio,mat.copy()); q=~v.pont[k,i]; k,i,c=k[q],i[q],c[q]; g=c>0; mat[k[g],i[g]]=c[g]; occ[pris]=np.where((z[pris]==CHAUSSEE),1,2)
    V=Tampon()
    if v.rail is not None:
        p=v.plate; ecrire(p&~pris,v.sol[p&~pris]); mat[p&~pris]=MR.PLATE_RAIL; occ[p]=4
        a=np.abs(v.rlat); x=(v.rail.G[v.ri]=='x')&(a<=2.55)&p; e=np.floor(v.rhy[x]-.30); ecrire(x,e); mat[x]=MR.PLATE_RAIL; V.croisements=[(int(b)+v.x0,int(a)+v.z0) for a,b in zip(*np.nonzero(x))]
        PO.tunnels(V,v)
    # sous les ponts : le terrain ne dépasse jamais du tablier
    for r in v.routes:
        for u in r.ouvrages:
            c=r.axe.P[u['m']]; a,b=int(c[1]-v.z0),int(c[0]-v.x0); m=(u['p1']-u['p0'])*.25+60
            if not(-m<a<H+m and -m<b<W+m): continue
            if u['axe']: OU.batir(V,v,T,r,u,OU.choisir(v,r,u,OU.pays(T,c)))
            else:                                                         # traversée restée en biais (petit chemin sans place) : passerelle qui suit le tracé
                t=PO.pont(V,v,r,u['p0'],u['p1'],'bois' if r.genre in('chemin','sentier','neige') else 'beton')
                if len(t.k): o=h[t.k,t.i]>=t.yb-2; a,b=t.k[o],t.i[o]; h[a,b]=t.yb[o]-3; n[a,b]=0; w=eau[a,b]; w[w<=h[a,b]]=-99; eau[a,b]=w; occ[t.k,t.i]=5
    if v.rail is not None: RP.viaducs(V,v,T)
    soutenir(V,v,T)
    if v.rail is not None: voie_pleine(V,v,T)
    MO.poser(V,v,T,general)
    MO.objets(V,T)
    return V
def soutenir(V,v,T):
    """Remblai coupé net (rivière, route ou maison trop proche pour un talus) : le côté devient un vrai mur de soutènement en pierre, jamais une paroi de terre ou de gravier."""
    S=(slice(v.z0+DEMI,v.z0+DEMI+v.H),slice(v.x0+DEMI,v.x0+DEMI+v.W)); h,n,occ,bio=T['h'][S].astype(np.int32),T['n'][S],T['occupe'][S],T['bio'][S]; m=(v.touche|(v.zone>0)|(v.plate if v.rail is not None else False))&(v.sol>v.sol0+.6)&(occ!=5); fond=np.full(h.shape,9999,np.int32)
    for dz,dx in((1,0),(-1,0),(0,1),(0,-1)):
        a=np.full(h.shape,9999,np.int32); s=(slice(max(0,dz),v.H+min(0,dz)),slice(max(0,dx),v.W+min(0,dx))); t=(slice(max(0,-dz),v.H+min(0,-dz)),slice(max(0,-dx),v.W+min(0,-dx))); a[t]=(h+(n>=4))[s]; fond=np.minimum(fond,a)
    saut=np.where(m,h-fond,0); net=saut>=3; net|=(saut>=2)&nd.binary_dilation(net,np.ones((3,3),bool),iterations=2); g,n_=nd.label(net,np.ones((3,3))); t=np.bincount(g.ravel(),minlength=n_+1); net&=t[g]>=4; k,i=np.nonzero(net); k_=0          # un talus raide reste en herbe ; seules les vraies parois deviennent des murs
    for a,b in zip(k.tolist(),i.tolist()):
        x,z=b+v.x0,a+v.z0; mur=OU.D_+'pierre_sable' if bio[a,b]==8 else OU.P_+'stone_bricks'; haut=int(h[a,b])-(1 if v.zone[a,b]==CHAUSSEE and n[a,b]==0 else 0)
        for y in range(max(int(fond[a,b])+1,haut-14),haut+1):
            if V.lire(x,y,z) in(None,0): V.pose(x,y,z,mur); k_+=1
    v.murs=k_; v.murs_l=[(b+v.x0,a+v.z0,int(h[a,b]-fond[a,b]),int(v.qui[a,b]),bool(v.plate[a,b]) if v.rail is not None else False) for a,b in zip(k.tolist(),i.tolist())]
def voie_pleine(V,v,T):
    """Blocs de collision invisibles sous la voie dessinée : même calcul que VoieServeur (« /train voie remplir tout »), seulement dans l'air."""
    R=v.rail; n=R.n; P,hh=R.P,R.h; i=np.arange(n); m=(P[:,0]>v.x0-6)&(P[:,0]<v.x0+v.W+6)&(P[:,1]>v.z0-6)&(P[:,1]<v.z0+v.H+6)&(R.G!='P'); i=i[m]
    if not len(i): return
    def point(s): s=np.mod(s,n); a=np.floor(s).astype(int)%n; f=s-np.floor(s); b=(a+1)%n; return P[a]*(1-f)[...,None]+P[b]*f[...,None],hh[a]*(1-f)+hh[b]*f
    t=point(i+.75)[0]-point(i-.75)[0]; t/=np.hypot(*t.T)[:,None]; g=R.G[i]; demi=np.where(g=='x',2.5,np.where(g=='T',2.25,3.9)); C={}
    for ox in range(-5,6):
        for oz in range(-5,6):
            bx,bz=np.floor(P[i,0]).astype(int)+ox,np.floor(P[i,1]).astype(int)+oz; cx,cz=bx+.5-P[i,0],bz+.5-P[i,1]; le=cx*t[:,0]+cz*t[:,1]; lat=np.abs(-cx*t[:,1]+cz*t[:,0]); k=(np.abs(le)<=.55)&(lat<=demi)
            if not k.any(): continue
            y=point((i+le)[k])[1]; l=lat[k]; q=g[k]; pont=q=='T'; prof=np.where(pont,y-np.floor(y-.25),1.45); d=np.where(l<=2.05,np.where(np.abs(l-1.0)<=.5,y+RAIL,y),y-prof*(l-2.05)/(np.where(pont,2.25,3.9)-2.05)); d=np.where(q=='x',y+RAIL-.01,d); b=np.where(q=='x',y-1,np.where(pont,np.floor(y-.25),y-1.45))
            for X,Z,a,e in zip(bx[k],bz[k],d,b): c=C.get((X,Z)); C[(X,Z)]=(a,e) if c is None else (max(c[0],a),min(c[1],e))
    h,nn=T['h'],T['n']
    for (X,Z),(d,b) in C.items():
        if d-b<1/32 or not(-DEMI<=X<DEMI and -DEMI<=Z<DEMI): continue
        yh,yb=int(math.floor(d-1e-4)),int(math.floor(b+1e-4)); a,c=int(Z)+DEMI,int(X)+DEMI; plein=int(h[a,c])+(1 if nn[a,c] else 0) if T['occupe'][a,c]!=5 else -99
        for y in range(yh,max(yb,yh-3)-1,-1):
            e=V.b.get((int(X),y,int(Z)))
            if e is None and y<=plein or e is not None and e>1: continue
            f=d-y if y==yh else 1.0
            if f>=1/32: V.pose(X,y,Z,'heralisz_utils:voie_pleine[hauteur=%d]'%(min(16,max(1,int(round(f*16))))-1))
    for X,Z in getattr(V,'croisements',()):                               # passage à niveau : une case du bord que la voie ne couvre pas reste de la chaussée, à sa hauteur
        a,c=Z+DEMI,X+DEMI; y=int(h[a,c])+1
        if any((V.b.get((X,q,Z)) or 0)>1 for q in(y,y+1)): continue
        t=int(round(float(v.top[Z-v.z0,X-v.x0] if v.zone[Z-v.z0,X-v.x0]>0 else v.sol[Z-v.z0,X-v.x0])*8)); h[a,c]=t//8-1; nn[a,c]=t%8; T['mat'][a,c]=MR.ASPHALTE_USE if v.zone[Z-v.z0,X-v.x0]==CHAUSSEE else MR.GRAVIER_R
def appliquer(T,reseaux,fen=None):
    t0=time.time()
    if 'occupe' not in T: T['occupe']=np.zeros_like(T['mat'],np.uint8)
    v=chantier(T,reseaux,fen); t1=time.time(); V=poser(T,v,reseaux.get('general')); appliquer.v=v; appliquer.V=V
    if fen is None: pour_le_mod(v,sorted(({str(q.get('ville') or '') for q in reseaux.get('villes',())}|set(reseaux.get('presentes',())))-{''}))
    print('[routes] %d voies, %d ponts, %d passages à niveau, %d blocs hors sol, %.0f s (calcul %.0f s)'%(len(v.routes),sum(len(r.ponts) for r in v.routes),sum(q[3]=='niveau' for q in v.niveaux),len(V.b),time.time()-t0,t1-t0),flush=True); return T,V.tableau()
def pour_le_mod(v,villes):
    """Les deux fichiers que le mod lit (voie et lignes) : écrits seulement pour l'île COMPLÈTE. Un essai avec une fenêtre, ou sans toutes les villes, n'écrit rien."""
    d=ICI/'pour_le_mod'; d.mkdir(exist_ok=True); f=d/'villes.json'; avant=[n for n in (json.loads(f.read_text()) if f.exists() else []) if (ICI.parent/'villes'/(n+'.py')).exists()]; manque=sorted(set(avant)-set(villes))
    if v.rail is None or len(villes)<12 or manque: print('[routes] île incomplète (%d villes%s) : fichiers du mod laissés tels quels'%(len(villes),', manque '+', '.join(manque) if manque else '')); return
    try:
        import lignes as LI
        B=LI.bandes(v); LI.ecrire(B,d/'ile.json.neuf'); ecrire_train(v.rail,d/'reseau_v4.json.neuf'); (d/'ile.json.neuf').replace(d/'ile.json'); (d/'reseau_v4.json.neuf').replace(d/'reseau_v4.json'); f.write_text(json.dumps(villes)); print('[routes] fichiers du mod écrits : %d bandes, %d villes'%(len(B),len(villes)))
    except Exception as e: print('[routes] fichiers du mod non écrits : %s: %s'%(type(e).__name__,e))
NOMS_TABLEAU={'Clairval-le-Lac':'Le Lac'}                                  # assez court pour les panneaux de quai
def ecrire_train(R,f):
    p=[]
    for (x,z),y in zip(R.P,R.h): p+=[round(float(x),2),round(float(y),3),round(float(z),2)]
    json.dump({'points':p,'genre':''.join(R.G),'gares':[{'nom':NOMS_TABLEAU.get(g.nom,g.nom).upper(),'cyr':NOMS_TABLEAU.get(g.nom,g.nom).upper(),'i':g.i,'cap':float(g.cap),'cote':g.cote,'yquai':int(g.yquai)} for g in R.gares]},open(f,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
