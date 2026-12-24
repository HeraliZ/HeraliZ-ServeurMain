"""Recherche du meilleur tracé de route sur le relief : pente tenue, lacets quand ça monte trop, routes existantes réutilisées, peu de ponts."""
import math, numpy as np
from numba import njit
MV=[(a,b) for a in range(-3,4) for b in range(-3,4) if (a or b) and math.gcd(abs(a),abs(b))==1]
MV.sort(key=lambda m:math.atan2(m[1],m[0])); MV=np.array(MV,np.int64); ND=len(MV); ANG=np.arctan2(MV[:,1],MV[:,0]); LON=np.hypot(MV[:,0],MV[:,1])
ECA=np.abs((ANG[:,None]-ANG[None]+np.pi)%(2*np.pi)-np.pi)
@njit(cache=True)
def _haut(tas,cle,n):
    i=n
    while i>0:
        p=(i-1)>>1
        if cle[p]<=cle[i]: break
        cle[p],cle[i]=cle[i],cle[p]; tas[p],tas[i]=tas[i],tas[p]; i=p
@njit(cache=True)
def _bas(tas,cle,n):
    i=0
    while True:
        a=2*i+1
        if a>=n: break
        if a+1<n and cle[a+1]<cle[a]: a+=1
        if cle[i]<=cle[a]: break
        cle[a],cle[i]=cle[i],cle[a]; tas[a],tas[i]=tas[i],tas[a]; i=a
@njit(cache=True)
def chercher(h,cout,gx,gz,dep,arr,ray,pas,pmax,ktour,kpente,klat,MV,ANG,LON,ECA,amax):
    """dep, arr : (ligne, colonne) ; ray : on est arrivé à moins de ray cases. Renvoie la suite des cases (ligne, colonne)."""
    Z,X=h.shape; ND=MV.shape[0]; N=Z*X*ND; G=np.full(N,np.float32(1e18)); prev=np.full(N,-1,np.int64); ferme=np.zeros(N,np.uint8)
    cap=4_000_000; tas=np.empty(cap,np.int64); cle=np.empty(cap,np.float32); n=0
    for d in range(ND):
        s=(dep[0]*X+dep[1])*ND+d; G[s]=0; tas[n]=s; cle[n]=0; n+=1; _haut(tas,cle,n-1)
    fin=-1
    while n>0:
        s=tas[0]; n-=1; tas[0]=tas[n]; cle[0]=cle[n]; _bas(tas,cle,n)
        if ferme[s]: continue
        ferme[s]=1; d=s%ND; c=s//ND; z=c//X; x=c%X
        if (z-arr[0])**2+(x-arr[1])**2<=ray*ray: fin=s; break
        for e in range(ND):
            t=ECA[d,e]
            if t>amax: continue
            zz=z+MV[e,1]; xx=x+MV[e,0]
            if zz<0 or xx<0 or zz>=Z or xx>=X: continue
            q=(zz*X+xx)*ND+e
            if ferme[q]: continue
            L=LON[e]*pas; dh=abs(h[zz,xx]-h[z,x]); p=max(0.0,dh-.6)/L; r=p/pmax
            k=1+kpente*r*r if r<=1 else 1+kpente+14*(r-1)+60*(r-1)*(r-1)
            m=max(1,int(LON[e]*1.5)); cs=0.0; lat=0.0; ux=MV[e,0]/LON[e]; uz=MV[e,1]/LON[e]
            for i in range(1,m+1):
                f=i/m; a=int(round(z+MV[e,1]*f)); b=int(round(x+MV[e,0]*f)); cs+=cout[a,b]; g=-gx[a,b]*uz+gz[a,b]*ux; lat+=g*g
            cs/=m; lat/=m
            g=G[s]+L*(k+klat*min(lat,1.5))*cs+ktour*t*t
            if g<G[q]:
                G[q]=g; prev[q]=s; est=math.sqrt((zz-arr[0])**2+(xx-arr[1])**2)*pas*.30
                if n<cap: tas[n]=q; cle[n]=g+est; n+=1; _haut(tas,cle,n-1)
    if fin<0: return np.empty((0,2),np.int64),1e18
    l=[]; s=fin
    while s>=0: c=s//ND; l.append((c//X,c%X)); s=prev[s]
    o=np.empty((len(l),2),np.int64)
    for i in range(len(l)): o[i,0]=l[len(l)-1-i][0]; o[i,1]=l[len(l)-1-i][1]
    return o,G[fin]
class Grille:
    def __init__(s,sol,pas=8):
        from scipy import ndimage as nd
        s.pas=pas; n=4096//pas; r=sol.pas; k=int(round(pas/r)); s.n=n; f=lambda a,op: op(a.reshape(n,k,n,k),axis=(1,3)) if k>1 else a
        s.h=f(sol.flou(3.0),np.mean).astype(np.float64); s.mer=f(sol.mer.astype(float),np.mean)>.35; s.riv=f(sol.riv.astype(float),np.max)>0
        g=nd.gaussian_filter(s.h,.8); s.gz,s.gx=np.gradient(g,pas); s.cout=np.ones((n,n)); w=nd.distance_transform_edt(np.pad(s.riv|s.mer,1,mode='edge'))[1:-1,1:-1]*pas; s.cout[s.riv]=2.2+.45*np.maximum(0,w[s.riv]-10); s.cout[s.mer]=22.0
        c=nd.binary_dilation(s.mer,iterations=2)&~s.mer; s.cout[c]=np.maximum(s.cout[c],1.8)
        d=nd.distance_transform_edt(~s.mer); s.large=nd.distance_transform_edt(s.mer)
    def case(s,x,z): return int((z+2048)//s.pas),int((x+2048)//s.pas)
    def pos(s,c): return np.stack([(c[:,1]+.5)*s.pas-2048,(c[:,0]+.5)*s.pas-2048],1)
    def aller(s,a,b,pmax=.08,ray=20,ktour=26.0,kpente=1.6,klat=5.0,marge=560,cout=None,amax=1.0):
        """Trajet de a=(x,z) à b=(x,z) ; ray : blocs autour de l'arrivée."""
        z0=max(0,int((min(a[1],b[1])-marge+2048)//s.pas)); z1=min(s.n,int((max(a[1],b[1])+marge+2048)//s.pas)); x0=max(0,int((min(a[0],b[0])-marge+2048)//s.pas)); x1=min(s.n,int((max(a[0],b[0])+marge+2048)//s.pas))
        S=(slice(z0,z1),slice(x0,x1)); c=(s.cout if cout is None else cout)[S].copy(); d=s.case(*a); e=s.case(*b)
        o,g=chercher(s.h[S].copy(),c,s.gx[S].copy(),s.gz[S].copy(),(d[0]-z0,d[1]-x0),(e[0]-z0,e[1]-x0),ray/s.pas,float(s.pas),pmax,ktour,kpente,klat,MV,ANG,LON,ECA,amax)
        return (s.pos(o+np.array([z0,x0])) if len(o) else np.empty((0,2))),float(g)
