"""Voirie de la nouvelle île (routes, rues, chemins) : profil complet et symétrique, carrefours arrondis, ronds-points, talus, ponts, passages à niveau.

La largeur, la bordure et le trottoir viennent de la distance à l'axe : ils sont donc toujours complets et égaux des deux côtés.
Hauteurs en « dessus » : 70.0 = on marche à y 70 (dernier bloc plein y 69) ; pas d'un huitième de bloc (couches de sol).
Une fenêtre (morceau de carte) suffit pour dessiner ; les hauteurs des routes sont toujours calculées sur la route entière.
"""
import math, numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from courbes import *
# ch : demi-chaussée ; tr : trottoir (bordure comprise) ; ht : hauteur du trottoir ; acc : accotement ; R rayon mini ; pente maxi ; bombe : le milieu un huitième plus haut ; axe : 0 rien, 1 tirets, 2 double ligne
GENRES={
 'avenue':        dict(ch=4.5,tr=3.5,ht=.125,acc=0.,R=26,pente=.06,axe=2,rive=0,mat='neuf',bombe=0.),
 'rue':           dict(ch=3.5,tr=2.5,ht=.125,acc=0.,R=12,pente=.10,axe=1,rive=0,mat='use',bombe=0.),
 'ruelle':        dict(ch=2.0,tr=1.0,ht=0.,acc=0.,R=5,pente=.16,axe=0,rive=0,mat='pave',bombe=0.),
 'nationale':     dict(ch=4.5,tr=0.,ht=0.,acc=2.0,R=70,pente=.075,axe=1,rive=1,mat='neuf',bombe=0.),
 'departementale':dict(ch=3.5,tr=0.,ht=0.,acc=1.5,R=45,pente=.09,axe=1,rive=1,mat='use',bombe=0.),
 'piste':         dict(ch=3.0,tr=0.,ht=0.,acc=1.5,R=30,pente=.09,axe=0,rive=0,mat='sable',bombe=0.),
 'neige':         dict(ch=3.0,tr=0.,ht=0.,acc=1.5,R=30,pente=.10,axe=0,rive=0,mat='neige',bombe=0.),
 'chemin':        dict(ch=2.0,tr=0.,ht=0.,acc=1.0,R=9,pente=.125,axe=0,rive=0,mat='terre',bombe=0.),
 'sentier':       dict(ch=1.0,tr=0.,ht=0.,acc=0.,R=5,pente=.25,axe=0,rive=0,mat='sentier',bombe=0.),
}
MATIERES_ROUTE=['neuf','use','pave','sable','neige','gravier','terre','sentier','beton','medina']
RIEN,CHAUSSEE,BORDURE,TROTTOIR,ACCOT,LISIERE,ILOT,PLACE=range(8)        # LISIERE : case à moitié sous le trottoir dessiné, laissée au ras de la chaussée
class Route:
    """Une route : son axe (points tous les demi-blocs) et son profil en travers, qui peut changer le long de l'axe (traversée d'un hameau)."""
    def __init__(s,nom,genre,P,ferme=False,troncons=(),**o):
        s.nom,s.genre,s.ferme=nom,genre,ferme; s.o=dict(GENRES[genre]); s.o.update(o); s.axe=Axe(P,.5,ferme); s.ancres=[]; s.paliers=[]; s.ponts=[]; s.ouvrages=[]; n=s.axe.n; q=s.o
        s.CH,s.TR,s.HT,s.AC,s.BO=(np.full(n,float(q[k]),np.float32) for k in('ch','tr','ht','acc','bombe')); s.LI=np.full(n,int(q['axe'] or 0),np.int8); s.RI=np.full(n,int(q['rive']),np.int8); s.MA=np.full(n,MATIERES_ROUTE.index(q['mat']),np.int8)
        for a,b,c in troncons:                                            # (abscisse de début, de fin, réglages)
            i,j=max(0,int(a/.5)),min(n,int(b/.5)+1); t=np.arange(j-i)*.5; e=np.minimum(t,t[::-1])
            if 'tr' in c: s.TR[i:j]=c['tr']
            if 'ht' in c: s.HT[i:j]=c['ht']*np.clip(e/3.0,0,1)
            for k,A in(('acc',s.AC),('bombe',s.BO),('rive',s.RI),('axe',s.LI)):
                if k in c: A[i:j]=c[k]
            if 'mat' in c: s.MA[i:j]=MATIERES_ROUTE.index(c['mat'])
TRAVERSEE=dict(tr=2.5,ht=.125,acc=0.,bombe=0.,rive=0)                     # dans un hameau, la route devient une rue
def disque(m,r): return nd.distance_transform_edt(~m)<=r
def ligne_ville(pts,R,pas=.5,ferme=False):
    """Rue tracée par une équipe de ville : passe par TOUS ses points en courbe douce, les angles trop vifs sont arrondis au rayon R."""
    P=np.asarray(pts,float); k=np.concatenate([[True],np.hypot(*np.diff(P,axis=0).T)>.5]); P=P[k]
    if len(P)<2: return None
    if ferme and np.hypot(*(P[0]-P[-1]))>.5: P=np.concatenate([P,P[:1]])
    if len(P)==2: return reechantillonner(P,pas)
    E=np.concatenate([[P[-2]],P,[P[1]]]) if ferme else np.concatenate([[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]); Q=[]
    for i in range(1,len(E)-2):                                          # Catmull-Rom centripète : pas de boucle ni de dépassement
        p0,p1,p2,p3=E[i-1:i+3]; t0=0.; t1=t0+max(1e-3,np.hypot(*(p1-p0)))**.5; t2=t1+max(1e-3,np.hypot(*(p2-p1)))**.5; t3=t2+max(1e-3,np.hypot(*(p3-p2)))**.5; t=np.linspace(t1,t2,max(3,int(np.hypot(*(p2-p1))/pas)+1),endpoint=False)[:,None]
        a1=(t1-t)/(t1-t0)*p0+(t-t0)/(t1-t0)*p1; a2=(t2-t)/(t2-t1)*p1+(t-t1)/(t2-t1)*p2; a3=(t3-t)/(t3-t2)*p2+(t-t2)/(t3-t2)*p3; b1=(t2-t)/(t2-t0)*a1+(t-t0)/(t2-t0)*a2; b2=(t3-t)/(t3-t1)*a2+(t-t1)/(t3-t1)*a3; Q.append((t2-t)/(t2-t1)*b1+(t-t1)/(t2-t1)*b2)
    Q=reechantillonner(np.concatenate(Q+[P[-1:]]),1.0)
    if ferme: return reechantillonner(np.concatenate([lisser(Q[:-1],2.0,True),Q[:1]]),pas)[:-1]
    if len(Q)>8 and rayons(Q,1.0,4.0).min()<R: f=np.zeros(len(Q),bool); f[0]=f[-1]=True; Q=tendre(Q,f,R,longueur=2.5,ferme=False,pas=1.0,tours=14)
    return reechantillonner(Q,pas)
class Voirie:
    def __init__(s,sol,x0=-2048,z0=-2048,eau=None,bio=None,rail=None,fen=None):
        """sol : dessus du terrain [z,x] ; eau : dessus de l'eau (y du dernier bloc d'eau + 0,9), -99 où il n'y en a pas ; fen : (x0,z0,x1,z1) du morceau à dessiner ; rail : objet Voie."""
        s.G=np.asarray(sol,np.float32); s.GE=np.full(s.G.shape,-99.,np.float32) if eau is None else np.asarray(eau,np.float32); s.gx,s.gz=int(x0),int(z0)
        f=fen or (x0,z0,x0+s.G.shape[1],z0+s.G.shape[0]); s.x0,s.z0=int(f[0]),int(f[1]); s.W,s.H=int(f[2]-f[0]),int(f[3]-f[1]); S=(slice(s.z0-s.gz,s.z0-s.gz+s.H),slice(s.x0-s.gx,s.x0-s.gx+s.W)); s.sol0=s.G[S]; s.eau=s.GE[S]
        s.bio=bio; s.meuble=None; s.rail=rail; s.routes=[]; s.places=[]; s.ilots=[]; s._flou=None; s.carrefours=[]; s.niveaux=[]
    # ------------------------------------------------------------------------------------------------ dessin
    def route(s,nom,genre,pts=None,ferme=False,axe=None,**o):
        """Route par ses points de passage (x, z), ou par un axe déjà lissé (points tous les demi-blocs)."""
        q=dict(GENRES[genre]); q.update(o); P=np.asarray(axe,float) if axe is not None else ligne_ville(pts,q['R'],.5,ferme)
        if P is None or len(P)<4: return None
        r=Route(nom,genre,P,ferme,**o); s.routes.append(r); return r
    def rond_point(s,x,z,r=15,genre='rue',**o):
        """Anneau de rayon r (axe), îlot vert au milieu ; les rues qui y arrivent s'arrêtent sur l'anneau."""
        a=np.linspace(0,2*np.pi,int(2*np.pi*r*2),endpoint=False); q=Route('Rond-point',genre,np.stack([x+r*np.cos(a),z+r*np.sin(a)],1),True,**{'R':r,'pente':.03,'rond':(x,z,r),'bombe':0.,**o,'axe':0}); s.routes.append(q); s.ilots.append((x,z,r-q.o['ch'])); return q
    def place(s,poly,mat='pave',y=None): s.places.append((np.asarray(poly,float),mat,y))
    def _case(s,P): i=np.floor(np.asarray(P,float)-[s.gx,s.gz]).astype(int); return np.clip(i[:,1],0,s.G.shape[0]-1),np.clip(i[:,0],0,s.G.shape[1]-1)
    def sous(s,P,flou=2.0):
        if s._flou is None: s._flou=nd.gaussian_filter(s.G,flou)
        P=np.asarray(P,float); return nd.map_coordinates(s._flou,[P[:,1]-s.gz-.5,P[:,0]-s.gx-.5],order=1,mode='nearest')
    def eau_sous(s,P): c=s._case(P); e=s.GE[c]; return np.where(s.G[c]<e,e,-99.)
    # ------------------------------------------------------------------------------------------------ croisements et profils
    def _croiser(s):
        s.carrefours=[]; B=[(r.axe.P.min(0),r.axe.P.max(0)) for r in s.routes]
        for j,b in enumerate(s.routes):
            for i in range(j):
                a=s.routes[i]
                if (B[i][0]-B[j][1]>14).any() or (B[j][0]-B[i][1]>14).any(): continue
                D,k=a.axe.arbre.query(b.axe.P,distance_upper_bound=20); pres=np.flatnonzero(D<1.2)
                gr=np.split(pres,np.flatnonzero(np.diff(pres)>12)+1) if len(pres) else []; idx=[int(g[np.argmin(D[g])]) for g in gr if len(g)]
                if not b.ferme: idx+=[q for q in(0,b.axe.n-1) if np.isfinite(D[q]) and D[q]<a.CH[k[q]]+a.TR[k[q]]+3 and not any(abs(q-e)<30 for e in idx)]
                for q in idx:
                    if q in(0,b.axe.n-1) and D[q]>.4 and not b.ferme:       # le bout rejoint l'axe de l'autre route
                        m=max(2,int(min(24,b.axe.n//3))); w=np.linspace(1,0,m)**2; sg=slice(0,m) if q==0 else slice(b.axe.n-1,b.axe.n-1-m,-1); P=b.axe.P.copy(); P[sg]+=(a.axe.P[k[q]]-b.axe.P[q])[None]*w[:,None]; b.axe.P=P; b.axe.arbre=cKDTree(P); b.axe.T=tangentes(P,2,False)
                    s.carrefours.append((i,int(k[q]),j,q,a.axe.P[k[q]]))
    def _ancres_places(s,r):
        """Un bout de rue qui arrive sur une place à hauteur imposée (cour de gare) s'y raccorde."""
        o=[]
        if r.ferme: return o
        for P,mat,y in s.places:
            if y is None: continue
            a,b=P.min(0)-3,P.max(0)+3
            for q in(0,r.axe.n-1):
                c=r.axe.P[q]
                if (c>=a).all() and (c<=b).all(): o.append((q,float(y),4.0))
        return o
    def _rails(s):
        """Croisements avec la voie ferrée : au ras des rails, ou pont si l'écart est trop grand."""
        v=s.rail; s.niveaux=[]
        for r in s.routes:
            D,k=v.axe.arbre.query(r.axe.P,distance_upper_bound=4); m=np.flatnonzero(D<1.0)
            for gr in (np.split(m,np.flatnonzero(np.diff(m)>16)+1) if len(m) else []):
                q=int(gr[np.argmin(D[gr])]); i=int(k[q]); t=v.axe.T[i]; u=r.axe.T[q]; sn=max(.4,abs(t[0]*u[1]-t[1]*u[0])); y=float(v.h[i]); e=float(s.sous(r.axe.P[q:q+1])[0])-y; mode=r.o.get('rail')
                if v.G[i]=='P':                                           # au-dessus d'un tunnel : toujours plus haut que sa voûte
                    mode='libre'
                    if e<9.6: r.ancres.append((q,y+9.6,6.0/sn))
                elif mode is None: mode='dessous' if v.G[i]=='T' or e<-6 else 'dessus' if e>5.5 else 'niveau'
                if mode=='niveau': r.ancres.append((q,y+.31,4.0/sn))
                elif mode=='dessus': r.ancres.append((q,y+8.5,5.0/sn))
                elif mode=='dessous':
                    r.ancres.append((q,min(y-6.5,float(s.sous(r.axe.P[q:q+1])[0])),min(5.0,float(r.CH[q])+1.5)/sn))
                    for c in range(-int((float(r.CH[q])+6.)/sn),int((float(r.CH[q])+6.)/sn)+1):          # la route passe entre les massifs, jamais dedans : le pont du train va assez loin de chaque côté
                        if v.G[(i+c)%v.n] in('p','r'): v.G[(i+c)%v.n]='T'
                s.niveaux.append((r,q,i,mode,sn))
    def profils(s):
        """Hauteurs de toutes les routes. Un pont est plat, à hauteur entière, d'une rive à l'autre ; la route monte vers lui et en redescend."""
        import droit as DR
        s._croiser(); s._terrain=DR.Terrain(s.G,s.GE,s.gx,s.gz); s._appuis={}
        if s.rail is not None: s._rails()
        for r in s.routes: r.raide=1.0; r.lisse=None; r.vus=False
        for j in range(len(s.routes)): s._hauteur(j)
        s._accorder()
    def _hauteur(s,j):
        """Profil d'une route : terrain lissé, carrefours avec les routes déjà calculées, voie ferrée, places, ponts."""
        import droit as DR
        r=s.routes[j]; A=r.axe; anc=[(q,float(s.routes[k0].axe.h[k]),float(s.routes[k0].CH[k]+s.routes[k0].TR[k])+1) for k0,k,b,q,_ in s.carrefours if b==j]+list(r.ancres)+s._ancres_places(r)+[(k,y,3.) for k,y in s._appuis.get(j,{}).items()]
        if r.lisse is None:
            sol=s.sous(A.P); e=s.eau_sous(A.P); mouille=e>-90; i=np.arange(len(sol)); T=DR.passages(s._terrain,A.P) if mouille.any() else []; r.lisse=sol; r.ouvrages=[]
            if mouille.any(): ok=~nd.binary_dilation(mouille,iterations=3); r.lisse=np.interp(i,i[ok],sol[ok]) if ok.any() else np.full(len(sol),float(e.max())+3)
            for q in r.o.get('ouvrages') or ():                           # ponts décidés dans le tracé général
                k=0 if q['axe']=='x' else 1; M=np.array([q['a'],q['c']] if k==0 else [q['c'],q['a']],float); N=np.array([q['b'],q['c']] if k==0 else [q['c'],q['b']],float); a,b=sorted((int(A.arbre.query(M)[1]),int(A.arbre.query(N)[1])))
                if np.hypot(*(A.P[a]-(M if A.arbre.query(M)[1]==a else N)))>2: print('[routes] pont absent de sa route',r.nom,q); continue
                w=[x[2] for x in T if x[0]<=b and x[1]>=a]; r.ouvrages.append(s._ouvrage(r,a,b,max(w) if w else None,q['h'],q))
            for i0,i1,surf in T:
                if not any(u['p0']<=i1 and u['p1']>=i0 for u in r.ouvrages): r.ouvrages.append(s._ouvrage(r,i0,i1,surf,surf+s._tirant(r,(i1-i0)*A.pas)))
            r.sol=sol; r.ponts=[(u['p0'],u['p1']) for u in r.ouvrages]
            for u in r.ouvrages:                                          # sur le pont : trottoirs d'un nombre entier de cases, jamais de lignes de rive décalées
                if r.TR[u['m']]>.4: r.TR[u['p0']:u['p1']+1]=max(1.,math.floor(float(r.TR[u['m']])))
        calc=lambda plus: profil(r.lisse,A.pas,r.o['pente'],r.o.get('lissage',13.),anc+plus+[(u['m'],u['h'],u['demi']) for u in r.ouvrages],r.ferme,None,r.o['pente']*r.raide)
        if r.paliers and not r.vus:                                       # ce qui est posé sur la route et la veut plate (voir appliquer.paliers)
            r.vus=True; h=calc([]); g=[]
            for a,b,c in r.paliers:
                y=float(h[(a+b)//2])
                if c['y'] is None: c['y']=float(round(y))
                if abs(y-c['y'])>2.6: print('[routes] %s : %s est à %.0f, la route passe à %.1f (%d, %d)'%(r.nom,c['nom'],c['y'],y,*A.P[(a+b)//2])); continue
                g.append((a,b,c))
            r.paliers=g
            for u in r.ouvrages:                                          # un pont juste à côté se met à la même hauteur : pas de bosse entre les deux
                for a,b,c in g:
                    if not u.get('fixe') and max(a-u['p1'],u['p0']-b)*A.pas<26 and 0<c['y']-u['h']<=1.6: u['h']=c['y']
        A.h=calc([((a+b)//2,c['y'],(b-a)*A.pas/2+1.5) for a,b,c in r.paliers])
    def _accorder(s,tol=.08,tours=7):
        """Deux routes qui se rejoignent sont à la même hauteur, au doigt près. Celle qui arrive prend une pente un peu plus forte ; si cela ne suffit pas, l'autre s'abaisse ou monte vers elle."""
        R=s.routes; inv={}
        for i,k,j,q,_ in s.carrefours: inv.setdefault(i,[]).append((k,j))
        for tour in range(tours):
            E=[(i,k,j,q,float(R[j].axe.h[q]-R[i].axe.h[k])) for i,k,j,q,_ in s.carrefours]; E=[x for x in E if abs(x[4])>tol]
            if not E: break
            file=set()
            for i,k,j,q,d in E:
                petit=R[j].genre in('chemin','sentier')
                if R[j].raide<(3.9 if petit else 1.4): R[j].raide={1.0:1.25,1.25:1.45,1.45:2.0,2.0:3.0,3.0:4.0}[R[j].raide]; file.add(j)
                elif petit and R[i].genre not in('chemin','sentier'): continue          # un sentier ne déplace jamais une route
                else: s._appuis.setdefault(i,{})[k]=float(R[i].axe.h[k]+d*(.7 if tour<tours-2 else 1.)); file.add(i)
            vus=set()
            while file:                                                   # de la plus importante à la moindre ; ce qui en dépend suit
                j=min(file); file.discard(j)
                if j in vus: continue
                vus.add(j); av=R[j].axe.h.copy(); s._hauteur(j); d=np.abs(R[j].axe.h-av); file|={b for k,b in inv.get(j,()) if d[k]>.01 and b not in vus}
        for i,k,j,q,_ in s.carrefours:
            d=float(R[j].axe.h[q]-R[i].axe.h[k])
            if abs(d)>.25: print('[routes] %s et %s se rejoignent avec %.1f bloc(s) de marche en (%d, %d)'%(R[i].nom,R[j].nom,abs(d),*R[i].axe.P[k]))
    def _tirant(s,r,large):
        """Hauteur du dessus du pont au-dessus de l'eau."""
        if r.o.get('tirant'): return float(r.o['tirant'])
        if r.genre=='sentier': return 2.2
        if r.genre in('chemin','neige','piste','ruelle'): return 3.0 if large<16 else 4.0
        return 3.7 if large<=10 else 4.3 if large<=17 else 4.9
    def _ouvrage(s,r,i0,i1,surf,h,q=None):
        """Un pont : indices de rive à rive (culées comprises), hauteur entière, axe et ligne s'il est droit."""
        import droit as DR
        A=r.axe; ax=DR.est_droit(A.P,i0,i1,2); m=(i0+i1)//2; H=float(q['h']) if q else float(math.ceil(h-.3)); u=dict(i0=i0,i1=i1,p0=max(0,i0-5),p1=min(A.n-1,i1+5),m=m,h=H,surf=surf,axe=ax,style=q.get('style') if q else None,fixe=q is not None)
        if ax:
            k=0 if ax=='x' else 1; c=float(A.P[m][1-k]); sens=1 if A.P[i1][k]>A.P[i0][k] else -1; a,b=(int(q['a']),int(q['b'])) if q else (math.floor(min(A.P[i0][k],A.P[i1][k])+1e-6),math.ceil(max(A.P[i0][k],A.P[i1][k])-1e-6))
            if not q:                                                     # l'eau sur toute la largeur du pont, pas seulement sous l'axe
                w=DR.Terrain(s.G,s.GE,s.gx,s.gz).bande(ax,c,a-20,b+20,float(r.CH[m])+(2. if r.genre in('nationale','departementale','avenue','rue') else 1.))
                if w is not None:
                    e=w[0]; i=(a+b)//2-(a-20)
                    if not e[i]: n=np.flatnonzero(e); i=int(n[np.argmin(np.abs(n-i))]) if len(n) else i
                    lo=hi=i
                    while lo>0 and e[max(0,lo-3):lo].any(): lo-=1
                    while hi<len(e)-1 and e[hi+1:hi+4].any(): hi+=1
                    a,b=a-20+lo,a-20+hi+1
                L=b-a                                                     # largeur paire ou impaire selon le style : rien à corriger
            mg=6 if u['style']=='prison' else 3; ou=lambda t: int(np.argmin(np.abs(A.P[max(0,i0-60):i1+61,k]-t)+20*np.abs(A.P[max(0,i0-60):i1+61,1-k]-c)))+max(0,i0-60); j=sorted((ou(a-mg),ou(b+mg))); u.update(c=c,sens=sens,a=a,b=b,p0=j[0],p1=j[1],m=ou((a+b)/2))
        u['demi']=(u['p1']-u['p0'])*.25+3.0; return u
    # ------------------------------------------------------------------------------------------------ emprise
    def bande(s,r,R):
        """Colonnes de la fenêtre à moins de R de l'axe : (Z, X, écart signé, abscisse, indice)."""
        H,W=s.H,s.W; P=r.axe.P; a0,a1=int(max(0,P[:,1].min()-s.z0-R)),int(min(H,P[:,1].max()-s.z0+R+2)); b0,b1=int(max(0,P[:,0].min()-s.x0-R)),int(min(W,P[:,0].max()-s.x0+R+2)); vide=(np.zeros(0,int),)*2+(np.zeros(0),)*2+(np.zeros(0,int),)
        if a1<=a0 or b1<=b0: return vide
        q=int(math.ceil(R))+1; m=np.zeros((a1-a0+2*q,b1-b0+2*q),np.float32); x=np.floor(P[::2,0]-s.x0-b0).astype(int)+q; z=np.floor(P[::2,1]-s.z0-a0).astype(int)+q; k=(x>=0)&(x<m.shape[1])&(z>=0)&(z<m.shape[0]); m[z[k],x[k]]=1
        m=(nd.uniform_filter(m,2*q+1,mode='constant')>1e-7)[q:-q,q:-q]; Z,X=np.nonzero(m); Z=Z+a0; X=X+b0
        if not len(Z): return vide
        d,a,i,_=r.axe.projeter(X+.5+s.x0,Z+.5+s.z0,R); ok=np.isfinite(d); return Z[ok],X[ok],d[ok],a[ok],np.minimum(i[ok],r.axe.n-1)
    def emprise(s):
        H,W=s.H,s.W; f=lambda v,t=np.float32: np.full((H,W),v,t); s.zone=f(0,np.uint8); s.qui=f(-1,np.int16); s.d=f(np.inf); s.ab=f(0); s.ix=f(0,np.int32); s.nb=f(0,np.uint8); s.pont=f(False,bool); ch=f(False,bool); marge=f(np.inf); HW=f(0); PW=f(0); tr=f(0); acc=f(0); htr=f(0); bo=f(0)
        for j,r in enumerate(s.routes):
            R=float((r.CH+np.maximum(r.TR,r.AC)).max())+7; Z,X,d,a,i=s.bande(r,R)
            if not len(Z): continue
            c=r.CH[i]; m=np.abs(d)-c; h=np.interp(a,r.axe.s,r.axe.h) if not r.ferme else r.axe.h[i]; w=1/(np.maximum(m,0)+.35)**3; HW[Z,X]+=w*h; PW[Z,X]+=w
            ch[Z,X]|=m<=0; s.nb[Z,X]+=(m<=1.0).astype(np.uint8); t=m<marge[Z,X]; Zt,Xt=Z[t],X[t]; it=i[t]; marge[Zt,Xt]=m[t]; s.qui[Zt,Xt]=j; s.d[Zt,Xt]=d[t]; s.ab[Zt,Xt]=a[t]; s.ix[Zt,Xt]=it; tr[Zt,Xt]=r.TR[it]; acc[Zt,Xt]=r.AC[it]; htr[Zt,Xt]=r.HT[it]; bo[Zt,Xt]=np.where(np.abs(d[t])<r.CH[it]*.52,r.BO[it],0)
            for p0,p1 in r.ponts: t=(np.abs(d)<=c+np.maximum(r.TR[i],1.0)+.5)&(i>=p0)&(i<=p1); s.pont[Z[t],X[t]]=True
        with np.errstate(invalid='ignore',divide='ignore'): haut=np.where(PW>0,HW/PW,np.nan)
        del HW,PW
        # bords exacts : la ligne lisse du bord décide de chaque case (le mod dessine la bordure et la rive par-dessus)
        import bords as BO
        s.bords=BO.attributs(s,BO.contours(s)); lim=np.array([s.x0,s.z0]); L=[q for q in s.bords if (q['P'].max(0)>lim-12).all() and (q['P'].min(0)<lim+[W+12,H+12]).all()]
        s.D=np.where(ch,0.,99.).astype(np.float32)
        if L:
            P=np.concatenate([q['P'] for q in L]); A={k:np.concatenate([q[k] for q in L]) for k in('N','j','k','TR','HT','AC','MA')}; o=((P>lim-12)&(P<lim+[W+12,H+12])).all(1); P=P[o]; A={k:a[o] for k,a in A.items()}
            q=11; m=np.zeros((H+2*q,W+2*q),np.float32); x=np.floor(P[:,0]-s.x0).astype(int)+q; z=np.floor(P[:,1]-s.z0).astype(int)+q; o=(x>=0)&(x<W+2*q)&(z>=0)&(z<H+2*q); m[z[o],x[o]]=1; m=(nd.uniform_filter(m,2*q-3,mode='constant')>1e-7)[q:-q,q:-q]; Z,X=np.nonzero(m)
            if len(Z) and len(P):
                Q=np.stack([X+.5+s.x0,Z+.5+s.z0],1); e,i=cKDTree(P).query(Q,distance_upper_bound=9.5); o=np.isfinite(e); Z,X,Q,i=Z[o],X[o],Q[o],i[o]; N=A['N'][i]; v=Q-P[i]; ds=(v*N).sum(1); w=np.abs(N).sum(1)/2; t=A['TR'][i]; ac=A['AC'][i]; dur=A['MA'][i]<3; ville=(t>.4)
                c=np.where(ville,ds-w<-.02,np.where(dur,ds+w<=.05,ds<=0)); z=np.zeros(len(Z),np.uint8); r=~c&ville; z[r&(ds+w<=t+.08)]=TROTTOIR; z[r&(ds+w<=t+.08)&(ds-w<.62)]=BORDURE; z[r&(ds+w>t+.08)&(ds-w<t)]=LISIERE; z[~c&~ville&(ds<=ac+.2)]=ACCOT; z[c]=CHAUSSEE
                ch[Z,X]=c; s.zone[Z,X]=z; s.D[Z,X]=np.where(c,0,np.maximum(ds,.05)); l=z>0; Zl,Xl,il=Z[l],X[l],i[l]; htr[Zl,Xl]=np.where((z[l]==TROTTOIR)|(z[l]==BORDURE),A['HT'][il],0); bo[Zl[z[l]!=CHAUSSEE],Xl[z[l]!=CHAUSSEE]]=0; h=(z[l]!=CHAUSSEE)|(s.qui[Zl,Xl]<0); s.qui[Zl[h],Xl[h]]=A['j'][il[h]]; s.ix[Zl[h],Xl[h]]=A['k'][il[h]]
        s.zone[ch]=CHAUSSEE; m=(s.zone>0)&np.isnan(haut)
        if m.any(): i=nd.distance_transform_edt(np.isnan(haut),return_distances=False,return_indices=True); haut[m]=haut[i[0][m],i[1][m]]
        for x,z,r in s.ilots:                                             # l'îlot central d'un rond-point : herbe, avec sa bordure
            a,b,c0,d0=(int(q) for q in(max(0,z-s.z0-r-2),min(H,z-s.z0+r+3),max(0,x-s.x0-r-2),min(W,x-s.x0+r+3)))
            if b<=a or d0<=c0: continue
            S=(slice(a,b),slice(c0,d0)); zz,xx=np.ogrid[a:b,c0:d0]; m=((zz+.5+s.z0-z)**2+(xx+.5+s.x0-x)**2<=(r+1)**2)&~ch[S]; s.zone[S][m]=np.where(s.D[S][m]>1.01,ILOT,BORDURE); h=haut[S]; h[m&np.isnan(h)]=np.nanmedian(h) if np.isfinite(h).any() else 64
        s.h=haut.astype(np.float32); s.carref=nd.binary_dilation(s.nb>=2)&(s.zone==CHAUSSEE); s.mat_place={}
        if s.places:
            from PIL import Image,ImageDraw
            for n,(P,mat,y) in enumerate(s.places):
                im=Image.new('L',(W,H)); ImageDraw.Draw(im).polygon([(float(x-s.x0),float(z-s.z0)) for x,z in P],fill=1); m=np.asarray(im).astype(bool)&~ch&(s.zone!=BORDURE)&(s.zone!=TROTTOIR)
                if not m.any(): continue
                b=nd.binary_dilation(m,iterations=3)&(s.zone>0)&np.isfinite(s.h)&~m; yy=y if y is not None else float(np.median(s.h[b])) if b.any() else float(np.median(s.sol0[m]))
                s.zone[m]=PLACE; s.mat_place[n]=(np.nonzero(m),mat); s.h[m]=yy; htr[m]=.125 if b.any() and y is None else 0; s.qui[m]=np.where(s.qui[m]>=0,s.qui[m],0)
        z=s.zone; b=np.where(z>0,s.h,0); m=(z==TROTTOIR)|(z==BORDURE)|(z==PLACE)|(z==ILOT); b[m]+=htr[m]; m=(z==CHAUSSEE)&~s.carref; b[m]+=bo[m]; s.top=(np.round(b*8)/8).astype(np.float32); m=(z==TROTTOIR)|(z==BORDURE); s.top[m]=np.floor((s.h[m]+.10)*8)/8; m=z==LISIERE; s.top[m]=np.floor((s.h[m]+.06)*8)/8          # toujours sous le trottoir dessiné (chaussée + 0,20)
        NE=MATIERES_ROUTE.index('neige'); s.orniere=np.zeros(z.shape,bool)     # neige : deux ornières creusées d'un huitième, dans la même neige
        for j,r in enumerate(s.routes):
            if (r.MA==NE).any(): m=(s.qui==j)&(z==CHAUSSEE)&(np.abs(np.abs(s.d)-1.45)<.60)&~s.carref&~s.pont; m[m]=r.MA[np.minimum(s.ix[m],r.axe.n-1)]==NE; s.orniere|=m
        s.top[s.orniere]-=.125
    # ------------------------------------------------------------------------------------------------ terrain
    def terrasser(s,remblai=.5,deblai=.72,portee=64):
        """Raccorde le terrain au bord des routes (et de la voie) par des talus réguliers, des deux côtés, plus raides quand le relief l'est. Renvoie le nouveau dessus du terrain."""
        z=s.zone; pris=(z>0)&~s.pont; s.sol=s.sol0.copy(); s.plate=np.zeros(z.shape,bool); fl=nd.gaussian_filter(s.sol0,5.0); g=np.hypot(*np.gradient(fl)); re=np.clip(remblai+1.25*np.maximum(0,g-.25),remblai,2.6).astype(np.float32); de=np.clip(deblai+1.35*np.maximum(0,g-.35),deblai,3.2).astype(np.float32); s.raide=g.astype(np.float32); del fl
        if s.rail is not None: s._plate_rail(re,de)
        base=s.sol.copy(); D,(iz,ix)=nd.distance_transform_edt(~pris,return_indices=True); D=D.astype(np.float32); hors=(z==0)&(D<=portee)&~s.pont; Z,X=np.nonzero(hors); a,b=iz[Z,X],ix[Z,X]; bord=s.h[a,b]; d=D[Z,X]; r=re[Z,X]; e=de[Z,X]; rural=z[a,b]==ACCOT
        mou=s.meuble[Z,X] if s.meuble is not None else np.zeros(len(Z),bool); r=np.where(mou,np.minimum(r,np.clip(.17+1.4*np.maximum(0,g[Z,X]-.10),.17,2.6)),r); e=np.where(mou,np.minimum(e,np.clip(.19+1.5*np.maximum(0,g[Z,X]-.10),.19,3.2)),e)      # neige et sable : la route se fond dans le sol en pente très douce, sans fossé ni marche
        fosse=np.where(rural&~mou,-.5*np.clip(1-np.abs(d-1.6)/1.3,0,1),0); haut=bord+fosse+e*np.maximum(0,d-np.where(mou,.5,np.where(rural,2.6,1.4))); bas=bord-r*np.maximum(0,d-np.where(mou,.5,1.0)); t=np.clip(base[Z,X],np.minimum(bas,haut),haut); p=s.plate[Z,X]; t=np.where(p,base[Z,X],t)
        q=z[a,b]==PLACE; u=base[Z,X]-bord; k=np.clip((d-1.0)/np.clip(5*np.abs(u)+7,9,34),0,1); t=np.where(q&~p,bord+u*k*k*(3-2*k),t)          # autour d'une place ou d'une cour : pente douce, jamais un bord carré
        # au bord d'une falaise, un talus ne rattrape jamais le terrain : on ne remodèle pas la montagne. La route tient sur un mur, ou passe au pied de la roche
        H,W=z.shape; w=(np.abs(t-base[Z,X])>.6)&~q; id_=a.astype(np.int64)*W+b; loin=np.zeros(H*W,np.float32); np.maximum.at(loin,id_[w],d[w]); f=np.pad(loin.reshape(H,W)>14,12); f=nd.binary_dilation(nd.binary_closing(f,np.ones((3,3),bool),iterations=9),np.ones((3,3),bool),iterations=2)[12:-12,12:-12]; perche=f[a,b]&~q&~p; w=perche&(d>3.05); t[w]=base[Z,X][w]; s.falaise=np.zeros((H,W),bool); s.falaise[Z[perche],X[perche]]=True
        s.sol[Z,X]=t; s.touche=np.abs(s.sol-s.sol0)>.05; s.sol[pris]=s.top[pris]; s.Db=D
        f=nd.gaussian_filter(s.sol,1.2); m=hors&(D>(np.where(s.meuble,.9,2.6) if s.meuble is not None else 2.6))&(D<=16)&s.touche&~s.plate&~s.falaise; s.sol[m]=f[m]
        # la route coupe une crête : pas de lame de terre toute mince laissée debout entre elle et le vide
        f=nd.grey_opening(s.sol,size=(11,11)); m=hors&(D>2.6)&(D<=20)&~s.plate&(s.sol-f>2.5)&(s.sol0-f>2.5); s.sol[m]=f[m]; s.touche|=m
        q=(s.eau>-90)&(s.sol0<s.eau)&~pris; s.sol[q]=np.minimum(s.sol[q],s.sol0[q])
        if q.any():
            u=nd.binary_dilation(q,iterations=11)&(s.sol>s.sol0+.05)&~pris&~s.plate&~q
            if u.any(): Dw,(iz,ix)=nd.distance_transform_edt(~q,return_indices=True); Z,X=np.nonzero(u); lim=s.eau[iz[Z,X],ix[Z,X]]+.35+1.0*Dw[Z,X]; s.sol[Z,X]=np.maximum(s.sol0[Z,X],np.minimum(s.sol[Z,X],lim))      # le remblai descend jusqu'à la rive, il ne finit pas en mur
        return s.sol          # jamais de remblai dans l'eau
    def _plate_rail(s,re,de,demi=4.6):
        """Plate-forme de la voie : pleine et plate sous le ballast (|écart| <= 2,6), couches fines au-delà, talus des deux côtés. Rien sur les ponts ni dans les tunnels."""
        v=s.rail; H,W=s.H,s.W; P=v.P; R=60; s.rlat=np.full((H,W),np.inf,np.float32); s.ri=np.zeros((H,W),np.int32); s.rhy=np.zeros((H,W),np.float32); m=np.zeros((H+2*R,W+2*R),np.float32); x=np.floor(P[::3,0]-s.x0).astype(int)+R; z=np.floor(P[::3,1]-s.z0).astype(int)+R; k=(x>=0)&(x<W+2*R)&(z>=0)&(z<H+2*R)
        if not k.any(): return
        m[z[k],x[k]]=1; m=(nd.uniform_filter(m,2*R+1,mode='constant')>1e-7)[R:-R,R:-R]; Z,X=np.nonzero(m); d,a,i,_=v.axe.projeter(X+.5+s.x0,Z+.5+s.z0,R); ok=np.isfinite(d); Z,X,d,a,i=Z[ok],X[ok],d[ok],a[ok],np.minimum(i[ok],v.n-1)
        hy=np.interp(a,np.arange(v.n+1),np.append(v.h,v.h[0])); g=v.G[i]; s.rlat[Z,X]=d; s.ri[Z,X]=i; s.rhy[Z,X]=hy; l=~np.isin(g,['T','P']); b=np.where(np.abs(d)<=2.6,np.floor(hy-.30),np.round((hy-.62)*8)/8); D=np.maximum(0,np.abs(d)-demi); t=s.sol[Z,X]; r=re[Z,X]; e=de[Z,X]
        n=np.where(np.abs(d)<=demi,b,np.clip(t,b-r*D,b-.4*np.clip(1-np.abs(D-1)/1.2,0,1)+e*np.maximum(0,D-1.2))); q=(s.eau[Z,X]>-90)&(t<s.eau[Z,X])&(np.abs(d)>demi); n=np.where(q,np.minimum(n,t),n); s.sol[Z[l],X[l]]=n[l]; ad=np.abs(d); mou=(s.eau[Z,X]>-90)&(t<s.eau[Z,X]); ds,hb=s._bouts_rail(v)
        m=(g=='T')&(ds[i]<=16)&~mou                                       # bout d'un pont : le remblai redescend tout autour en quart de cône, jamais de mur de terre
        if m.any(): De=np.hypot(ds[i[m]],np.maximum(0,ad[m]-demi)); c=hb[i[m]]-.62-np.maximum(r[m],.62)*np.maximum(0,De-.6); c=np.where(ad[m]<4.2,np.minimum(c,hy[m]-2.75),c); s.sol[Z[m],X[m]]=np.maximum(t[m],c)
        m=(g=='P')&(ad<=24)&~mou                                          # au-dessus d'un tunnel : toujours de la terre sur la voûte
        if m.any(): De=np.hypot(np.maximum(0,ad[m]-5.6),np.where(ad[m]>6.4,np.maximum(0,6.-ds[i[m]]),0)); s.sol[Z[m],X[m]]=np.maximum(t[m],hy[m]+9.25-.72*De)
        p=l&(np.abs(d)<=demi); s.plate[Z[p],X[p]]=True
    def _bouts_rail(s,v):
        """Pour chaque point de la voie sur un pont ou dans un tunnel : distance au bout le plus proche, et hauteur de la voie à ce bout."""
        ds=np.full(v.n,1e6,np.float32); hb=np.array(v.h,np.float32)
        for q in 'TP':
            for a,L in v.troncons(q):
                k=np.arange(L); i=(a+k)%v.n; p=k<=L-1-k; ds[i]=np.where(p,k+1,L-k); hb[i]=np.where(p,v.h[(a-1)%v.n],v.h[(a+L)%v.n])
        return ds,hb
    def calculer(s): s.profils(); s.emprise(); s.terrasser(); return s
    def resume(s): return [(r.nom,r.genre,round(r.axe.L),'R',round(float(rayons(r.axe.P,.5,8.,r.ferme).min())),'pente',round(float(np.abs(np.diff(r.axe.h)).max()/.5),3),'ponts',[round((b-a)*.5) for a,b in r.ponts]) for r in s.routes]
