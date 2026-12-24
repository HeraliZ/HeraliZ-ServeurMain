"""Des plans de voirie aux blocs : terrain, chaussées, trottoirs, ponts, mobilier ; et les marquages fins dessinés (rubans)."""
import math, sys, numpy as np
from scipy import ndimage as nd
from voirie import *
AIR='minecraft:air'
class Volume:
    """Morceau de carte : b[y,z,x], palette commune."""
    def __init__(s,x0,z0,X,Z,y0=40,H=90): s.b=np.zeros((H,Z,X),np.uint16); s.x0,s.z0,s.y0=x0,z0,y0; s.n=[AIR]; s.t={AIR:0}
    def id(s,e):
        i=s.t.get(e)
        if i is None: i=s.t[e]=len(s.n); s.n.append(e)
        return i
    def pose(s,x,y,z,e):
        j,k,i=y-s.y0,z-s.z0,x-s.x0
        if 0<=j<s.b.shape[0] and 0<=k<s.b.shape[1] and 0<=i<s.b.shape[2]: s.b[j,k,i]=s.id(e)
    def lire(s,x,y,z):
        j,k,i=y-s.y0,z-s.z0,x-s.x0; return s.n[s.b[j,k,i]] if 0<=j<s.b.shape[0] and 0<=k<s.b.shape[1] and 0<=i<s.b.shape[2] else AIR
    def colonne(s,k,i,y0,y1,e):
        a,b=max(0,int(y0)-s.y0),min(s.b.shape[0],int(y1)-s.y0)
        if b>a: s.b[a:b,k,i]=s.id(e)

def bruit(H,W,ech,graine,octaves=3):
    """Bruit doux 0..1 (réparti également), taches de taille « ech »."""
    r=np.random.RandomState(graine); o=np.zeros((H,W))
    for k in range(octaves):
        e=max(1.0,ech/2**k); g=nd.gaussian_filter(r.randn(H,W),e,mode='wrap'); o+=g/g.std()/2**k
    f=np.argsort(np.argsort(o.ravel())).reshape(H,W)/(H*W-1.0); return f

def terrain(V,v,surf='minecraft:grass_block[snowy=false]',sous='minecraft:dirt',roche='minecraft:stone',plage=None):
    H,W=v.H,v.W; t=np.round(v.sol).astype(int); eau=int(math.floor(v.eau))
    for k in range(H):
        for i in range(W):
            y=t[k,i]; V.colonne(k,i,V.y0,y-4,roche); V.colonne(k,i,y-4,y-1,sous); V.colonne(k,i,y-1,y,surf if y>eau+(1 if plage else 0) else (plage or 'minecraft:gravel'))
            if y<=eau: V.colonne(k,i,y,eau+1,'minecraft:water[level=0]')

def chaussees(V,v,graine=1):
    """Pose la voirie : matière selon l'usure (grandes plaques et reprises dans le sens de la route), jamais un bloc au hasard."""
    H,W=v.H,v.W; B1=bruit(H,W,14,graine); B2=bruit(H,W,3.0,graine+7,2); B3=bruit(H,W,2.2,graine+13,2); R=np.random.RandomState(graine+5); T=R.rand(4096)
    haz=lambda a,b,c: T[(int(a)*73856093^int(b)*19349663^int(c)*83492791)&4095]
    V.mat=np.full((H,W),'',dtype=object)
    for k,i in np.argwhere(v.zone>0):
        z=v.zone[k,i]; r=v.routes[v.qui[k,i]]; o=r.o; top=float(v.top[k,i]); s_=v.ab[k,i]; d=v.d[k,i]; pont=v.pont[k,i]; m=o['mat']
        if z==CHAUSSEE:
            if m in('neuf','use'):
                troncon=haz(int(s_//46),v.qui[k,i],3); m='neuf' if troncon<(.75 if o['mat']=='neuf' else .38) else 'use'
                rep=haz(int(s_//9),int((d+o['ch'])//3.6),11+v.qui[k,i])
                if rep<.10 and not v.carref[k,i]: m='use' if m=='neuf' else 'neuf'
                bord=o['ch']-abs(d)
                if o['tr']==0 and bord<.8 and B3[k,i]>.80: m='gravier'
        elif z==TROTTOIR: m='trottoir'
        elif z==BORDURE: m='bordure'
        elif z==ACCOT: m='gravier' if (v.D[k,i]<1.1 or B2[k,i]>.45) else None
        if r.genre=='chemin' and z==CHAUSSEE:
            if abs(d)<.55 and B2[k,i]>.30: m='herbe'
            elif B3[k,i]>.86: m='gravier'
        yb=int(math.floor(top+1e-6)); f=int(round((top-yb)*8))
        if f==8: yb,f=yb+1,0
        if m is None or m=='herbe': plein,couche='minecraft:grass_block[snowy=false]',None
        else: plein,couche=MATS[m]
        if not pont:
            base=int(round(float(v.sol0[k,i])))
            for y in range(yb,yb+9): V.pose(V.x0+i,y,V.z0+k,AIR)
            V.colonne(k,i,min(base,yb)-4,yb-1,'minecraft:dirt'); 
            if z!=ACCOT and m!='herbe': V.colonne(k,i,yb-2,yb-1,'minecraft:gravel')
        V.pose(V.x0+i,yb-1,V.z0+k,(couche%8 if couche and z!=ACCOT else plein) if f==0 or couche is None or z==ACCOT else (MATS['tablier'][0] if pont else 'minecraft:gravel'))
        if f and couche: V.pose(V.x0+i,yb,V.z0+k,couche%f)
        V.mat[k,i]=m or 'herbe'

def ponts(V,v,style='beton'):
    """Ponts : tablier, corniche, garde-corps continu des deux côtés, piles, culées."""
    for j,r in enumerate(v.routes):
        for p0,p1 in r.ponts:
            o=r.o; st=o.get('pont',style); larg=o['ch']+max(o['tr'],1.0)+.5; pas=r.axe.pas; L=(p1-p0)*pas; s0,s1=p0*pas,p1*pas
            H,W=v.H,v.W; P=r.axe.P[p0:p1+1]; a0,a1=int(max(0,P[:,1].min()-v.z0-larg-3)),int(min(H,P[:,1].max()-v.z0+larg+4)); b0,b1=int(max(0,P[:,0].min()-v.x0-larg-3)),int(min(W,P[:,0].max()-v.x0+larg+4))
            zz,xx=np.mgrid[a0:a1,b0:b1]; d,a,i,_=r.axe.projeter(xx+.5+v.x0,zz+.5+v.z0,larg+3); ok=np.isfinite(d)&(a>=s0-.5)&(a<=s1+.5)
            hh=np.interp(a,r.axe.s,r.axe.h); n=max(1,int(round(L/(13 if st=='pierre' else 17)))); port=L/n; dans=ok&(np.abs(d)<=larg)
            corps='minecraft:stone_bricks' if st=='pierre' else 'heraliz_decors:beton_banche'
            for (q,w) in np.argwhere(dans):
                k,i_=a0+q,b0+w; top=float(v.q(hh[q,w])); yb=int(math.floor(top+1e-6)); f=int(round((top-yb)*8)); 
                if f==8: yb,f=yb+1,0
                s_=a[q,w]-s0; dd=abs(d[q,w]); sol=int(round(float(min(v.sol0[k,i_],v.sol[k,i_] if not v.pont[k,i_] else 999)))); X,Z=v.x0+i_,v.z0+k
                for y in range(yb+(1 if f else 0),yb+9): V.pose(X,y,Z,AIR)
                rive=dd>larg-1.0
                if rive:                                                     # corniche et garde-corps, d'un bout à l'autre, des deux côtés
                    V.pose(X,yb-1,Z,corps); 
                    if f: V.pose(X,yb,Z,MATS['tablier'][1]%f if st!='pierre' else corps)
                    yg=yb+(1 if f and st=='pierre' else 0); V.pose(X,yg if not(f and st!='pierre') else yb+1,Z,'@parapet'+st)
                elif v.zone[k,i_]==0:
                    V.pose(X,yb-1,Z,corps)
                    if f: V.pose(X,yb,Z,MATS['trottoir'][1]%f)
                    else: V.pose(X,yb-1,Z,MATS['trottoir'][0])
                # dessous
                if st=='pierre':
                    u=abs(((s_%port)/port)*2-1); pied=max(sol,int(v.eau)+1); fleche=max(0,min(port*.46,yb-2-pied)); arc=yb-2-fleche*(1-math.sqrt(max(0,1-(u*1.06)**2))); bas=int(round(arc)) if .06<s_/L<.94 or n>1 else sol
                    pile=min(s_%port,port-s_%port)<1.15
                    V.colonne(k,i_,sol if pile else max(sol,bas),yb-1,corps)
                else:
                    V.pose(X,yb-2,Z,corps)
                    if dd<=o['ch']+.2 and (int(dd+.5)%3==0): V.pose(X,yb-3,Z,corps)
                    m=min(s_%port,port-s_%port); bout=s_<2.0 or s_>L-2.0
                    if bout: V.colonne(k,i_,min(sol,yb-2)-1,yb-1,corps)
                    elif m<=1.0 and dd<=o['ch']-.6: V.colonne(k,i_,sol-2,yb-2,corps)
                    elif m<=1.6 and dd<=o['ch']+.4: V.pose(X,yb-3,Z,corps)
    # garde-corps : murets reliés entre voisins
    idp=[i for i,e in enumerate(V.n) if e.startswith('@parapet')]
    if idp:
        M=np.isin(V.b,idp)
        for y,z,x in np.argwhere(M):
            e=V.n[V.b[y,z,x]]; st=e[8:]; nom='minecraft:stone_brick_wall' if st=='pierre' else 'heraliz_decors:beton_banche_mur'
            c={n:bool(0<=z+dz<M.shape[1] and 0<=x+dx<M.shape[2] and any(0<=y+dy<M.shape[0] and M[y+dy,z+dz,x+dx] for dy in(0,))) for n,(dz,dx) in dict(north=(-1,0),south=(1,0),west=(0,-1),east=(0,1)).items()}
            droit=(c['north'] and c['south'] and not c['west'] and not c['east']) or (c['west'] and c['east'] and not c['north'] and not c['south'])
            V.pose(V.x0+x,V.y0+y,V.z0+z,'%s[east=%s,north=%s,south=%s,up=%s,waterlogged=false,west=%s]'%(nom,*(('low' if c[k] else 'none') for k in('east','north','south')),'false' if droit else 'true','low' if c['west'] else 'none'))
        for i in idp: V.n[i]='minecraft:air'
