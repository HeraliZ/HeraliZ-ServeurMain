"""Terrain sous les routes : le vrai (ile/terrain/terrain.npz) s'il existe, sinon le dernier essai de l'équipe terrain."""
import os,sys,numpy as np
from pathlib import Path
from scipy import ndimage as nd
ICI=Path(__file__).resolve().parent; sys.path.insert(0,str(ICI.parent))
import plan as PL
MER=62
class Sol:
    """y(x,z) : dessus du terrain (nombre à virgule) ; mer : mer ; riv : eau douce ; pas : taille d'une case."""
    def __init__(s,source=None):
        f=ICI.parent/'terrain/terrain.npz'; 
        if source is None and f.exists():
            d=np.load(f); s.source='terrain.npz'; h=d['h'].astype(np.float32)+1; n=d['n'].astype(np.float32)/8 if 'n' in d.files else 0; s.y=h+n; e=d['eau']; s.eau=e.astype(np.int16); s.pas=1.0
            s.mer=(s.eau==MER)&(d['h']<MER); s.riv=(s.eau>=0)&(d['h']<s.eau)&~s.mer if e.dtype!=bool else np.zeros(h.shape,bool)
        else:
            g=Path(source) if source else max((p for p in (ICI.parent/'terrain/cache').glob('e*.npz')),key=lambda p:p.stat().st_mtime); d=np.load(g); s.source=g.name; s.pas=4096/d['h'].shape[0]
            s.mer=d['d']<=0; s.y=(MER+1+d['h']).astype(np.float32); s.riv=(d['A']>9000)&~s.mer if 'A' in d.files else np.zeros(s.y.shape,bool)
        s.n=s.y.shape[0]; s._f={}
    def flou(s,sig):
        if sig not in s._f: s._f[sig]=nd.gaussian_filter(s.y,sig/s.pas) if sig>0 else s.y
        return s._f[sig]
    def lire(s,P,flou=6.0): P=np.asarray(P,float); return nd.map_coordinates(s.flou(flou),[(P[:,1]+2048)/s.pas-.5,(P[:,0]+2048)/s.pas-.5],order=1,mode='nearest')
    def masque(s,m,P): P=np.asarray(P,float); i=np.clip(((P+2048)/s.pas).astype(int),0,s.n-1); return m[i[:,1],i[:,0]]
def fond(sol,taille=1600):
    """Relief ombré en couleurs, pour dessiner les tracés dessus."""
    from PIL import Image
    k=max(1,sol.n//1024); h=sol.flou(4)[::k,::k]-63; pas=sol.pas*k; gz,gx=np.gradient(h*1.5,pas); l=np.array([-.45,.72,-.53]); s=np.clip((-gx*l[0]+l[1]-gz*l[2])/np.sqrt(gx*gx+gz*gz+1),0,1)
    t=np.clip(h/110,0,1)[...,None]; c=np.array([.55,.66,.42])*(1-t)+np.array([.74,.66,.55])*t; im=c*(.35+.9*s[...,None]); m=sol.mer[::k,::k]; im[m]=(.30,.50,.66); im[sol.riv[::k,::k]]=(.35,.55,.75)
    return Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).resize((taille,taille),Image.LANCZOS)
