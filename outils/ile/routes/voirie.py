"""Voirie de la nouvelle île (routes, rues, chemins) : profil complet et symétrique, carrefours arrondis, ronds-points, impasses, talus, ponts, passages à niveau.

La largeur, la bordure et le trottoir viennent de la distance à l'axe : ils sont donc toujours complets et égaux des deux côtés.
Hauteurs en « dessus » : 70.0 = on marche à y 70 (dernier bloc plein y 69) ; pas d'un huitième de bloc (couches de sol).
"""
import math, numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from courbes import *
# ch : demi-chaussée ; tr : trottoir (bordure comprise) ; ht : hauteur du trottoir ; acc : accotement ; R rayon mini ; pente maxi ; bombe : le milieu un huitième plus haut
GENRES={
 'avenue':        dict(ch=4.5,tr=3.5,ht=.25,acc=0.,R=45,pente=.06,axe='continu',rive=False,mat='neuf',bombe=.125),
 'rue':           dict(ch=3.5,tr=2.5,ht=.25,acc=0.,R=20,pente=.09,axe='tirets',rive=False,mat='use',bombe=0.),
 'ruelle':        dict(ch=2.0,tr=1.0,ht=.125,acc=0.,R=8,pente=.13,axe=None,rive=False,mat='pave',bombe=0.),
 'nationale':     dict(ch=4.5,tr=0.,ht=0.,acc=2.0,R=70,pente=.07,axe='tirets',rive=True,mat='neuf',bombe=.125),
 'departementale':dict(ch=3.5,tr=0.,ht=0.,acc=1.5,R=45,pente=.08,axe='tirets',rive=True,mat='use',bombe=.125),
 'piste':         dict(ch=3.0,tr=0.,ht=0.,acc=1.5,R=50,pente=.08,axe=None,rive=False,mat='sable',bombe=0.),
 'neige':         dict(ch=3.0,tr=0.,ht=0.,acc=1.5,R=45,pente=.09,axe=None,rive=False,mat='gravier',bombe=0.),
 'chemin':        dict(ch=2.0,tr=0.,ht=0.,acc=1.0,R=16,pente=.115,axe=None,rive=False,mat='terre',bombe=0.),
 'sentier':       dict(ch=1.0,tr=0.,ht=0.,acc=0.,R=8,pente=.22,axe=None,rive=False,mat='terre',bombe=0.),
}
RIEN,CHAUSSEE,BORDURE,TROTTOIR,ACCOT,FOSSE,ILOT,PLACE=range(8)
class Route:
    def __init__(s,nom,genre,P,ferme=False,**o):
        s.nom,s.genre,s.ferme=nom,genre,ferme; s.o=dict(GENRES[genre]); s.o.update(o); s.axe=Axe(P,.5,ferme); s.ancres=[]; s.ponts=[]
def disque(m,r): return nd.distance_transform_edt(~m)<=r
class Voirie:
    def __init__(s,sol,x0=0,z0=0,eau=None,bio=None,rail=None):
        """sol : dessus du terrain [z,x] ; eau : dessus de l'eau (y du dernier bloc d'eau + 0,9), -99 où il n'y en a pas ; rail : objet Voie."""
        s.sol0=np.asarray(sol,np.float32); s.H,s.W=s.sol0.shape; s.x0,s.z0=int(x0),int(z0); s.eau=np.full(s.sol0.shape,-99.,np.float32) if eau is None else np.broadcast_to(np.asarray(eau,np.float32),s.sol0.shape)
        s.bio=bio; s.rail=rail; s.routes=[]; s.places=[]; s.ilots=[]; s._flou=None; s.carrefours=[]; s.niveaux=[]
    # ------------------------------------------------------------------------------------------------ dessin
    def route(s,nom,genre,pts=None,ferme=False,axe=None,**o):
        """Route par ses points de passage (x, z), ou par un axe déjà lissé (points tous les demi-blocs)."""
        q=dict(GENRES[genre]); q.update(o); P=np.asarray(axe,float) if axe is not None else courbe(pts,q['R'],.5,ferme); r=Route(nom,genre,P,ferme,**o); s.routes.append(r); return r
    def rond_point(s,x,z,r=15,genre='rue',**o):
        """Anneau de rayon r (axe), îlot vert au milieu ; les rues qui y arrivent s'arrêtent sur l'anneau."""
        a=np.linspace(0,2*np.pi,int(2*np.pi*r*2),endpoint=False); q=Route('Rond-point',genre,np.stack([x+r*np.cos(a),z+r*np.sin(a)],1),True,**{'R':r,'pente':.03,'rond':(x,z,r),'bombe':0.,**o}); q.o['axe']=None; s.routes.append(q); s.ilots.append((x,z,r-q.o['ch'])); return q
    def place(s,poly,mat='pave',y=None): s.places.append((np.asarray(poly,float),mat,y))
    def dans(s,P): i=np.floor(np.asarray(P,float)-[s.x0,s.z0]).astype(int); return np.clip(i[:,0],0,s.W-1),np.clip(i[:,1],0,s.H-1)
    def sous(s,P,flou=2.0):
        if s._flou is None: s._flou=nd.gaussian_filter(s.sol0,flou)
        return nd.map_coordinates(s._flou,[P[:,1]-s.z0-.5,P[:,0]-s.x0-.5],order=1,mode='nearest')
    def eau_sous(s,P): x,z=s.dans(P); e=s.eau[z,x]; return np.where(s.sol0[z,x]<e,e,-99.)
    # ------------------------------------------------------------------------------------------------ croisements et profils
    def _croiser(s):
        s.carrefours=[]; B=[(r.axe.P.min(0),r.axe.P.max(0)) for r in s.routes]
        for j,b in enumerate(s.routes):
            for i in range(j):
                a=s.routes[i]
                if (B[i][0]-B[j][1]>14).any() or (B[j][0]-B[i][1]>14).any(): continue
                D,k=a.axe.arbre.query(b.axe.P,distance_upper_bound=20); pres=np.flatnonzero(D<1.2); lim=a.o['ch']+a.o['tr']+3
                gr=np.split(pres,np.flatnonzero(np.diff(pres)>12)+1) if len(pres) else []; idx=[int(g[np.argmin(D[g])]) for g in gr if len(g)]
                if not b.ferme: idx+=[q for q in(0,b.axe.n-1) if D[q]<lim and not any(abs(q-e)<30 for e in idx)]
                for q in idx:
                    if q in(0,b.axe.n-1) and D[q]>.4 and not b.ferme:       # le bout rejoint l'axe de l'autre route
                        m=max(2,int(min(24,b.axe.n//3))); w=np.linspace(1,0,m)**2; sg=slice(0,m) if q==0 else slice(b.axe.n-1,b.axe.n-1-m,-1); P=b.axe.P.copy(); P[sg]+=(a.axe.P[k[q]]-b.axe.P[q])[None]*w[:,None]; b.axe=Axe(P,.5,False)
                    s.carrefours.append((i,int(k[q]),j,q,a.axe.P[k[q]]))
    def _rails(s):
        """Croisements avec la voie ferrée : au ras des rails, ou pont si l'écart est trop grand."""
        v=s.rail; s.niveaux=[]
        for r in s.routes:
            D,k=v.axe.arbre.query(r.axe.P); m=np.flatnonzero(D<1.0)
            for gr in (np.split(m,np.flatnonzero(np.diff(m)>16)+1) if len(m) else []):
                q=int(gr[np.argmin(D[gr])]); i=int(k[q]); t=v.axe.T[i]; u=r.axe.T[q]; sn=max(.4,abs(t[0]*u[1]-t[1]*u[0])); y=float(v.h[i]); e=float(s.sous(r.axe.P[q:q+1])[0])-y; mode=r.o.get('rail')
                if v.G[i]=='P': mode='libre'
                elif mode is None: mode='dessous' if v.G[i]=='T' or e<-6 else 'dessus' if e>5.5 else 'niveau'
                if mode=='niveau': r.ancres.append((q,y+.31,4.0/sn))
                elif mode=='dessus': r.ancres.append((q,y+8.5,5.0/sn))
                elif mode=='dessous': r.ancres.append((q,min(y-6.5,float(s.sous(r.axe.P[q:q+1])[0])),5.0/sn))
                s.niveaux.append((r,q,i,mode,sn))
    def profils(s):
        s._croiser()
        if s.rail is not None: s._rails()
        for j,r in enumerate(s.routes):
            A=r.axe; sol=s.sous(A.P); e=s.eau_sous(A.P); eau=nd.binary_dilation(e>-90,iterations=3); pl=None
            if (e>-90).any():
                em=nd.maximum_filter1d(e,int(26/A.pas)); pl=np.where(nd.binary_dilation(eau,iterations=int(5/A.pas)),em+r.o.get('tirant',2.6 if r.genre in('chemin','piste','sentier') else 3.6),-99.)
                i=np.arange(len(sol)); ok=~eau; sol=np.interp(i,i[ok],sol[ok]) if ok.any() else np.full(len(sol),float(em.max())+3)
            anc=[(q,float(s.routes[i].axe.h[k]),s.routes[i].o['ch']+s.routes[i].o['tr']+1) for i,k,b,q,_ in s.carrefours if b==j]+list(r.ancres)
            A.h=profil(sol,A.pas,r.o['pente'],r.o.get('lissage',13.),anc,r.ferme,pl); r.sol=s.sous(A.P); v=(A.h-r.sol>r.o.get('vide',4.6))|(e>-90)
            v=nd.binary_closing(np.pad(v,30),iterations=20)[30:-30]; L,n=nd.label(v); r.ponts=[(max(0,x[0].start-5),min(A.n-1,x[0].stop+5)) for x in nd.find_objects(L) if (x[0].stop-x[0].start)*A.pas>=4]
    # ------------------------------------------------------------------------------------------------ emprise
    def emprise(s):
        H,W=s.H,s.W; f=lambda v,t=np.float32: np.full((H,W),v,t); s.zone=f(0,np.uint8); s.qui=f(-1,np.int16); s.d=f(np.inf); s.ab=f(0); s.nb=f(0,np.uint8); s.pont=f(False,bool); ch=f(False,bool); marge=f(np.inf); HW=f(0); PW=f(0); tr=f(0); acc=f(0)
        for j,r in enumerate(s.routes):
            o=r.o; R=o['ch']+max(o['tr'],o['acc'])+7; P=r.axe.P; a0,a1=int(max(0,P[:,1].min()-s.z0-R)),int(min(H,P[:,1].max()-s.z0+R+2)); b0,b1=int(max(0,P[:,0].min()-s.x0-R)),int(min(W,P[:,0].max()-s.x0+R+2))
            if a1<=a0 or b1<=b0: continue
            # colonnes proches de l'axe seulement (une route traverse toute l'île : on ne calcule pas son cadre entier)
            m=np.zeros((a1-a0,b1-b0),bool); x=np.floor(P[::2,0]-s.x0-b0).astype(int); z=np.floor(P[::2,1]-s.z0-a0).astype(int); k=(x>=0)&(x<m.shape[1])&(z>=0)&(z<m.shape[0]); m[z[k],x[k]]=True
            q=int(math.ceil(R))+1; m=nd.uniform_filter(m.astype(np.float32),2*q+1,mode='constant')>1e-7; zz,xx=np.nonzero(m); Z,X=zz+a0,xx+b0
            d,a,i,bout=r.axe.projeter(X+.5+s.x0,Z+.5+s.z0,R); ok=np.isfinite(d); Z,X,d,a,i=Z[ok],X[ok],d[ok],a[ok],i[ok]
            m=np.abs(d)-o['ch']; h=np.interp(a,r.axe.s,r.axe.h) if not r.ferme else r.axe.h[np.minimum(i,r.axe.n-1)]; w=1/(np.maximum(m,0)+.35)**3; HW[Z,X]+=w*h; PW[Z,X]+=w
            ch[Z,X]|=m<=0; s.nb[Z,X]+=(m<=1.0).astype(np.uint8); t=m<marge[Z,X]; Zt,Xt=Z[t],X[t]; marge[Zt,Xt]=m[t]; s.qui[Zt,Xt]=j; s.d[Zt,Xt]=d[t]; s.ab[Zt,Xt]=a[t]; tr[Zt,Xt]=o['tr']; acc[Zt,Xt]=o['acc']
            for p0,p1 in r.ponts: t=(np.abs(d)<=o['ch']+max(o['tr'],1.0)+.5)&(i>=p0)&(i<=p1); s.pont[Z[t],X[t]]=True
        with np.errstate(invalid='ignore',divide='ignore'): haut=np.where(PW>0,HW/PW,np.nan)
        for i,k,j,q,c in s.carrefours:                                     # coins arrondis : fermeture par un disque, autour du croisement seulement
            z,x=int(c[1]-s.z0),int(c[0]-s.x0); r=int(max(s.routes[i].o['ch'],s.routes[j].o['ch'])+16); a,b,c0,d0=max(0,z-r),min(H,z+r),max(0,x-r),min(W,x+r)
            if b<=a or d0<=c0: continue
            S=(slice(a,b),slice(c0,d0)); ray=5.5 if s.routes[j].o['ch']>=3 else 3.0; ouv=np.pad(ch[S],8,mode='edge'); fer=nd.distance_transform_edt(disque(ouv,ray))>ray; zz,xx=np.ogrid[a:b,c0:d0]; ch[S]|=fer[8:-8,8:-8]&((zz-z)**2+(xx-x)**2<=(r-1)**2)
        s.zone[ch]=CHAUSSEE; D,(iz,ix)=nd.distance_transform_edt(~ch,return_indices=True); s.D=D.astype(np.float32); iz,ix=iz.astype(np.int32),ix.astype(np.int32); del D
        T=np.where(ch,0,tr[iz,ix]); A=np.where(ch,0,acc[iz,ix]); s.zone[(~ch)&(T>0)&(s.D<=T+.2)]=TROTTOIR; s.zone[(~ch)&(T>0)&(s.D<=1.01)]=BORDURE; s.zone[(~ch)&(T==0)&(A>0)&(s.D<=A+.2)]=ACCOT; del T,A
        for x,z,r in s.ilots:                                             # l'îlot central d'un rond-point : herbe, avec sa bordure
            a,b,c0,d0=(int(q) for q in(max(0,z-s.z0-r-2),min(H,z-s.z0+r+3),max(0,x-s.x0-r-2),min(W,x-s.x0+r+3)))
            if b<=a or d0<=c0: continue
            S=(slice(a,b),slice(c0,d0)); zz,xx=np.ogrid[a:b,c0:d0]; m=((zz+.5+s.z0-z)**2+(xx+.5+s.x0-x)**2<=(r+1)**2)&~ch[S]; s.zone[S][m]=np.where(s.D[S][m]>1.01,ILOT,BORDURE)
        s.h=np.where(np.isfinite(haut),haut,haut[iz,ix]).astype(np.float32); s.qui=np.where(s.qui>=0,s.qui,s.qui[iz,ix]); s.carref=nd.binary_dilation(s.nb>=2)&(s.zone==CHAUSSEE); s.mat_place={}
        if s.places:
            from PIL import Image,ImageDraw
            for n,(P,mat,y) in enumerate(s.places):
                im=Image.new('L',(W,H)); ImageDraw.Draw(im).polygon([(float(x-s.x0),float(z-s.z0)) for x,z in P],fill=1); m=np.asarray(im).astype(bool)&~ch&(s.zone!=BORDURE); s.zone[m]=PLACE; s.mat_place[n]=(m,mat)
                if m.any(): s.h[m]=float(np.median(s.h[m])) if y is None else y
        ht=np.array([r.o['ht'] for r in s.routes]+[0.],np.float32); bo=np.array([r.o['bombe'] for r in s.routes]+[0.],np.float32); c2=np.array([r.o['ch']*.52 for r in s.routes]+[0.],np.float32); z=s.zone; b=s.h.copy()
        m=(z==TROTTOIR)|(z==BORDURE)|(z==PLACE)|(z==ILOT); b[m]+=ht[s.qui[m]]; m=(z==CHAUSSEE)&(np.abs(s.d)<c2[s.qui])&~s.carref; b[m]+=bo[s.qui[m]]; s.top=(np.round(b*8)/8).astype(np.float32)
    # ------------------------------------------------------------------------------------------------ terrain
    def terrasser(s,remblai=.5,deblai=.72,portee=64):
        """Raccorde le terrain au bord des routes (et de la voie) par des talus réguliers, des deux côtés. Renvoie le nouveau dessus du terrain."""
        z=s.zone; pris=(z>0)&~s.pont; s.sol=s.sol0.copy(); s.plate=np.zeros(z.shape,bool)
        if s.rail is not None: s._plate_rail(remblai,deblai)
        base=s.sol.copy(); D,(iz,ix)=nd.distance_transform_edt(~pris,return_indices=True); D=D.astype(np.float32); bord=s.h[iz,ix]; hors=(z==0)&(D<=portee)&~s.pont
        haut=bord+deblai*np.maximum(0,D-1.6); bas=bord-remblai*np.maximum(0,D-1.2); n=np.where(hors&~s.plate,np.clip(base,bas,haut),base)
        s.touche=((hors&~s.plate)|(np.abs(base-s.sol0)>.05))&(np.abs(n-s.sol0)>.05); s.sol=n.astype(np.float32); s.sol[pris]=s.top[pris]; s.Db=D
        f=nd.gaussian_filter(s.sol,1.3); m=hors&(D>1.5)&(D<=14)&s.touche&~s.plate; s.sol[m]=f[m]
        e=(s.eau>-90)&(s.sol0<s.eau)&~pris; s.sol[e]=np.minimum(s.sol[e],s.sol0[e]); return s.sol          # jamais de remblai dans l'eau
    def _plate_rail(s,remblai,deblai,demi=4.6):
        v=s.rail; H,W=s.H,s.W; P=v.P; R=60; s.rlat=np.full((H,W),np.inf,np.float32); s.ri=np.zeros((H,W),np.int32); s.rhy=np.zeros((H,W),np.float32); m=np.zeros((H+2*R,W+2*R),bool); x=np.floor(P[::3,0]-s.x0).astype(int)+R; z=np.floor(P[::3,1]-s.z0).astype(int)+R; k=(x>=0)&(x<W+2*R)&(z>=0)&(z<H+2*R)
        if not k.any(): return
        m[z[k],x[k]]=True; m=(nd.uniform_filter(m.astype(np.float32),2*R+1,mode='constant')>1e-7)[R:-R,R:-R]; Z,X=np.nonzero(m); d,a,i,_=v.axe.projeter(X+.5+s.x0,Z+.5+s.z0,R); ok=np.isfinite(d); Z,X,d,a,i=Z[ok],X[ok],d[ok],a[ok],np.minimum(i[ok],v.n-1)
        hy=np.interp(a,np.arange(v.n+1),np.append(v.h,v.h[0])); g=v.G[i]; s.rlat[Z,X]=d; s.ri[Z,X]=i; s.rhy[Z,X]=hy; l=~np.isin(g,['T','P']); b=np.floor(hy-.30); D=np.maximum(0,np.abs(d)-demi); t=s.sol[Z,X]
        n=np.where(np.abs(d)<=demi,b,np.clip(t,b-remblai*D,b+deblai*D)); s.sol[Z[l],X[l]]=n[l]; p=l&(np.abs(d)<=demi); s.plate[Z[p],X[p]]=True; s.sol[s.plate&(s.zone>0)]=0
    def calculer(s): s.profils(); s.emprise(); s.terrasser(); return s
    def resume(s): return [(r.nom,r.genre,round(r.axe.L),'R',round(float(rayons(r.axe.P,.5,8.,r.ferme).min())),'pente',round(float(np.abs(np.diff(r.axe.h)).max()/.5),3),'ponts',[round((b-a)*.5) for a,b in r.ponts]) for r in s.routes]
