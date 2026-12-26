"""Ponts de route de l'île. Tous sont droits, exactement nord-sud ou est-ouest, plats et à hauteur entière, d'une rive à l'autre : c'est la route qui tourne et qui monte, avant et après.
Un pont = une seule matière. Repère : u le long du pont (de a à b : l'ouverture entre les deux culées), w en travers (0 : case du milieu), d distance à l'axe.

pierre  arches surbaissées, bandeau clair, avant-becs, piliers       gres     le même en grès, pour le désert       viaduc  arcades hautes en plein cintre
beton   poutres et piles larges tous les 14 à 18 blocs                treillis poutres d'acier rouillé, croix, portiques aux deux bouts
bois    passerelles et ponts de chemin (chevalets si c'est haut)      ponton   débarcadère sur pilotis
glace   grand pont métallique de l'Arctique, en arc, congères         prison   pont suspendu de la prison, vedette de l'île"""
import math,numpy as np
import blocs as B, diagonales as DI
from voirie import *
P_='minecraft:'; D_='heraliz_decors:'; U_='heralisz_utils:'; L_='heraliz_loot:'
COUCHE={'neuf':'asphalte','use':'asphalte_use','pave':'pave','medina':'pave','sable':'sable_tasse','neige':'gravier','gravier':'gravier','terre':'terre','sentier':'terre','beton':'beton'}
def haz(*a):
    h=2166136261
    for v in a: h=((h^(int(v)&0xffffffff))*16777619)&0xffffffff
    h^=h>>13; h=(h*1274126177)&0xffffffff; return ((h^(h>>16))&0xffff)/65536.0
def couche(m,f=8): return D_+'couche_%s[niveau=%d]'%(COUCHE.get(m,m),f)
PIERRE=dict(corps=P_+'stone_bricks',mousse=P_+'mossy_stone_bricks',clair=P_+'smooth_quartz',dalle=P_+'smooth_quartz_slab',clair_esc=P_+'smooth_quartz_stairs',cape=P_+'stone_brick_slab',esc=P_+'stone_brick_stairs',mur=P_+'stone_brick_wall')
GRES=dict(corps=D_+'pierre_sable',mousse=D_+'pierre_sable',clair=D_+'pierre_sable',dalle=D_+'pierre_sable_dalle',cape=D_+'pierre_sable_dalle',clair_esc=D_+'pierre_sable_escalier',esc=D_+'pierre_sable_escalier',mur=D_+'pierre_sable_mur')
BETON=dict(corps=D_+'beton_banche',mousse=D_+'beton_banche',clair=D_+'beton_banche',dalle=D_+'beton_banche_dalle',cape=D_+'beton_banche_dalle',clair_esc=D_+'beton_banche_escalier',esc=D_+'beton_banche_escalier',mur=D_+'beton_banche_mur')
FER=D_+'tole_grise'
NEIGE=D_+'couche_neige[niveau=%d]' if D_+'couche_neige' in B.DEFS else P_+'snow[layers=%d]'
class Toile:
    """Ce que diagonales.py attend d'un volume, en coordonnées du monde."""
    def __init__(s,V): s.V=V; s.avis=[]
    def dedans(s,x,y,z): return True
    def libre(s,x,y,z): i=s.V.lire(x,y,z); return i is None or i<=1
    def nom_de(s,x,y,z): i=s.V.lire(x,y,z); return B.NOMS[i] if i and i>1 else 'minecraft:air'
    def pose(s,x,y,z,e): s.V.pose(x,y,z,e.replace('d:',D_,1) if e.startswith('d:') else e)
class Pont:
    def __init__(s,V,v,T,r,u):
        s.V,s.v,s.T,s.r,s.u=V,v,T,r,u; s.t=Toile(V); s.axe=u['axe']; s.H=int(u['h']); s.a,s.b=int(u['a']),int(u['b']); s.L=s.b-s.a; m=u['m']; s.ch=float(r.CH[m]); tr=float(r.TR[m]); grand=r.genre in('nationale','departementale','avenue','rue')
        s.kerb=int(tr) if tr>.4 else 1 if grand else 0; s.W=s.ch+s.kerb; s.imp=int(round(2*s.ch))%2==1; s.k=int(math.floor(u['c'])); s.mat=MATIERES_ROUTE[int(r.MA[m])]; c_=r.axe.P[m]; s.mat='sable' if s.mat in('terre','sentier') and int(T['bio'][int(c_[1])+2048,int(c_[0])+2048])==8 else s.mat; s.eau=None if u['surf'] is None else int(math.floor(u['surf'])); s.g=int(abs(s.a*7+s.k*13))
        s.up,s.um,s.wp,s.wm=('east','west','south','north') if s.axe=='x' else ('south','north','east','west'); s.long='x' if s.axe=='x' else 'z'; s.trav='z' if s.axe=='x' else 'x'
        s.lat=[(w,abs(w+(0 if s.imp else .5))) for w in range(-40,41)]
    # ---------------------------------------------------------------- repère
    def P(s,u,w): return (int(u),s.k+int(w)) if s.axe=='x' else (s.k+int(w),int(u))
    def pose(s,u,y,w,e): x,z=s.P(u,w); s.V.pose(x,y,z,e)
    def cote(s,n,c):
        """Case en travers dont le centre est à la distance n (n = W + 0,5 : garde-corps), côté c = 1 ou -1."""
        return int(round(c*n)) if s.imp else int(round(n-.5)) if c>0 else -int(round(n+.5))
    def larg(s,D): return [(w,d) for w,d in s.lat if d<D]
    def sol(s,u,w):
        """Premier bloc libre au-dessus du terrain (après les talus de la route)."""
        x,z=s.P(u,w); i,j=min(4095,max(0,z+2048)),min(4095,max(0,x+2048)); return int(s.T['h'][i,j])+1
    def rabattre(s,u,w,y):
        """Le terrain ne dépasse pas y (premier bloc libre) dans cette colonne."""
        x,z=s.P(u,w); i,j=z+2048,x+2048
        if 0<=i<4096 and 0<=j<4096 and s.T['h'][i,j]+1+(s.T['n'][i,j]>0)>y: s.T['h'][i,j]=y-1; s.T['n'][i,j]=0; e=s.T['eau']; e[i,j]=e[i,j] if e[i,j]>s.T['h'][i,j] else -99
    def col(s,u,w,y0,y1,e):
        for y in range(int(y0),int(y1)): s.pose(u,y,w,e)
    def plein(s,u,w,y1,e,sous=2): s.col(u,w,min(s.sol(u,w),y1)-sous,y1,e)
    def vers(s,c): return s.wp if c>0 else s.wm                           # façade tournée vers l'extérieur, côté c
    def garde(s,u,y,w,bouts=(False,False)):
        """Garde-corps : un panneau plein bord, du côté du vide, dans le sens du pont (l'état east, north... dit de quel côté de la case il est, pas vers où il continue)."""
        c=s.wp if w>=0 else s.wm; s.pose(u,y,w,D_+'garde_corps[%s]'%','.join('%s=%s'%(k,'true' if k==c else 'false') for k in('east','north','south','west')))
    def prop(s,u,y,w,nom,face,dans=None): x,z=s.P(u,w); s.V.objets.append((x,int(y),z,nom,face))
    # ---------------------------------------------------------------- parties communes
    def degager(s,haut=8,marge=1):
        """Air au-dessus du tablier, terrain rabattu dessous, sol réservé."""
        for u in range(s.a-3,s.b+3):
            for w,d in s.larg(s.W+1+marge+.1):
                x,z=s.P(u,w)
                for y in range(s.H,s.H+haut): s.V.pose(x,y,z,'air')
                s.rabattre(u,w,s.H-1 if s.a<=u<s.b else s.H)
                if 0<=z+2048<4096 and 0<=x+2048<4096: s.T['occupe'][z+2048,x+2048]=5
    def chaussee(s,u0,u1,corps,bord=None):
        """Dessus du pont : chaussée, bordures, et la dalle qui les porte."""
        for u in range(u0,u1):
            for w,d in s.larg(s.W+1.1):
                if d<s.ch: s.pose(u,s.H-1,w,couche(s.mat)); s.pose(u,s.H-2,w,corps)
                elif d<s.W: s.pose(u,s.H-1,w,couche('beton')); s.pose(u,s.H-2,w,corps)
                else: s.pose(u,s.H-1,w,bord or corps); s.pose(u,s.H-2,w,bord or corps)
    def culee(s,S,ailes=2,parapet='plein',epais=3):
        """Culées et murs en retour : le pont sort du talus, et le parapet s'abaisse dans l'accotement (la route est encore droite à cet endroit)."""
        for bout in(-1,1):
            for k in range(epais+ailes):
                u=s.a-1-k if bout<0 else s.b+k; fin=k==epais+ailes-1
                for w,d in s.larg(s.W+1.1):
                    if k<epais: s.plein(u,w,s.H-1,S['corps'],3)
                    elif d>s.W: s.plein(u,w,s.H,S['corps'],3)
                    if d>s.W:
                        s.pose(u,s.H-1,w,S['corps'])
                        for y in range(s.H,s.H+5): s.pose(u,y,w,'air')
                        if fin: s.pose(u,s.H,w,S['esc']+'[facing=%s,half=bottom]'%(s.up if bout<0 else s.um))
                        elif k==0: s.pose(u,s.H,w,S['clair']); s.pose(u,s.H+1,w,S['dalle']+'[type=bottom]')
                        elif parapet=='plein': s.pose(u,s.H,w,S['corps'])
                        else: s.garde(u,s.H,w)
                    elif k>=epais: s.rabattre(u,w,s.H)
    def berges(s,loin=12):
        """Rives adoucies autour du pont : pentes en huitièmes au lieu de gradins, roche claire au ras de l'eau, terrain ramené contre les culées."""
        from scipy import ndimage as nd
        W=int(s.W+1)+loin; p,q=s.P(s.a-5-loin,-W),s.P(s.b+5+loin,W); x0,x1=max(-2048,min(p[0],q[0])),min(2047,max(p[0],q[0])); z0,z1=max(-2048,min(p[1],q[1])),min(2047,max(p[1],q[1])); S=(slice(z0+2048,z1+2049),slice(x0+2048,x1+2049)); T=s.T; h,n,e,o,m=(T[k][S] for k in('h','n','eau','occupe','mat')); H=h+1.+n/8.
        zz,xx=np.mgrid[z0:z1+1,x0:x1+1]; U,L=(xx,zz-s.k) if s.axe=='x' else (zz,xx-s.k); L=np.abs(L+(0 if s.imp else .5)); r=np.hypot(np.maximum(0,L-s.W-1),np.maximum(0,np.maximum(s.a-5-U,U-s.b-4))); f=np.clip(1-(r-3)/(loin-3.),0,1); mouille=e>=h+1
        libre=(np.isin(o,(0,3))|((o==5)&(H<s.H-3)))&~mouille; g=nd.gaussian_filter(H,1.7,mode='nearest'); N=H+(g-H)*f
        if s.eau is not None: N=np.where(H>=s.eau+1,np.maximum(N,s.eau+1.125),N)
        N=np.where(o==5,np.minimum(N,s.H-3),N); v=np.round(N*8).astype(np.int32); c=libre&(np.abs(N-H)>.06)&(r<loin); h[c]=(v[c]//8-1); n[c]=v[c]%8
        if s.eau is not None: D=nd.distance_transform_edt(~mouille); k=libre&(D<=3.2+1.1*np.sin(xx*.7+zz*.4))&(r<loin-2.5)&(H<s.eau+4.5); m[k]=4
    def arches(s,L,e,n):
        """Ouvertures égales, celle du milieu un peu plus large : [(début, longueur)]."""
        S=L-(n-1)*e; l=[S//n]*n; q=S-n*(S//n); m=n//2
        if n%2:
            if q%2: l[m]+=1; q-=1
            k=1
            while q>0 and k<=m: l[m-k]+=1; l[m+k]+=1; q-=2; k+=1
        else:
            k=0
            while q>1 and m-1-k>=0: l[m-1-k]+=1; l[m+k]+=1; q-=2; k+=1
            if q: l[0]+=q
        o=[]; u=s.a
        for x in l: o.append((u,x)); u+=x+e
        return o
    def maconnerie(s,S,n,e,rond=False,parapet='plein',ailes=2):
        """Pont en maçonnerie : voûtes, bandeau, piles et avant-becs, cordon, parapet et piliers."""
        H=s.H; s.degager(); O=s.arches(s.L,e,n); base=s.eau+1 if s.eau is not None else min(s.sol(u,0) for u in range(s.a,s.b))+2; ext=s.W+.5; F=[s.cote(ext,c) for c in(1,-1)]
        def pierre(u,y,w): return S['mousse'] if haz(u//2,y,w//2,s.g)<(.42 if y<=base+1 else .07) else S['corps']
        s.chaussee(s.a-3,s.b+3,S['corps'])
        for u0,l in O:
            R=min(l/2.,H-2-base); ys=H-2-R; f=lambda x: round(2*(ys+R*math.sqrt(max(0,1-(x/(l/2.))**2))))/2.
            Y=[(f(i+.25-l/2.),f(i+.75-l/2.)) for i in range(l)]             # dessous de la voûte, à la demi-case près
            for i in range(l):
                u=u0+i; g=i<l/2.; yo,yi=Y[i] if g else Y[i][::-1]; yi=max(yi,yo); fo=s.um if g else s.up; y0=int(math.floor(yo)); j=i+1 if g else i-1; suiv=min(H-2.,max(Y[j]) if 0<=j<l else yi); ring=max(yi,suiv)
                for w,d in s.larg(ext+.6):
                    face=d>s.W; esc,dal,ple=(S['clair_esc'],S['dalle'],S['clair']) if face else (S['esc'],S['cape'],None)
                    for y in range(y0,H-1):
                        o,q=yo-y,yi-y                                       # vide restant dans la moitié extérieure et dans la moitié intérieure de cette case
                        if o<=0 and q<=0: s.pose(u,y,w,ple if face and y<max(ring,yi+.6)-.1 else pierre(u,y,w))
                        elif o<=0: s.pose(u,y,w,esc+'[facing=%s,half=top]'%fo)
                        elif o<=.5: s.pose(u,y,w,dal+'[type=top]')
                    if face: s.pose(u,H-1,w,pierre(u,H-1,w))
                    if s.eau is None or s.sol(u,w)>s.eau: s.rabattre(u,w,max(s.eau+1 if s.eau is not None else -64,min(s.sol(u,w),H-3)))
        P=[(O[i][0]+O[i][1]) for i in range(n-1)]
        for q in P:                                                         # piles
            haut=min(H-2,int(math.floor(H-2-min(O[0][1]/2.,H-2-base)))+1)
            for i in range(e):
                for w,d in s.larg(ext+.6): lo=s.sol(q+i,w)-2; [s.pose(q+i,y,w,pierre(q+i,y,w)) for y in range(lo,H-1)]
            for c in(1,-1):
                for k in(1,2):
                    w=s.cote(ext+k,c); U=range(e) if k==1 else range(1,e-1) if e>2 else ()
                    for i in U:
                        s.col(q+i,w,s.sol(q+i,w)-2,haut,S['corps']); s.pose(q+i,haut,w,S['dalle']+'[type=bottom]')
                w=s.cote(ext+1,c); m=q+e//2; s.col(m,w,haut,H,S['clair']); s.pose(m,H,w,S['clair']); s.pose(m,H+1,w,S['dalle']+'[type=bottom]')
        for u in range(s.a-3,s.b+3):                                        # cordon et parapet
            for c in(1,-1):
                w=s.cote(ext+1,c)
                if s.V.lire(*(lambda x,z:(x,H-1,z))(*s.P(u,w))) in(None,0,1): s.pose(u,H-1,w,S['dalle']+'[type=top]')
                if s.a<=u<s.b: s.pose(u,H,s.cote(ext,c),S['corps'])
        s.culee(S,ailes,parapet); return P
    # ---------------------------------------------------------------- styles
    def pierre(s,S=PIERRE): n=1 if s.L<=15 else 2 if s.L<=22 else 3 if s.L<=36 else 5; s.maconnerie(S,n,3)
    def gres(s): s.pierre(GRES)
    def viaduc(s): s.maconnerie(PIERRE,max(3,int(round((s.L+3)/12.5))|1),3,True)
    def beton(s):
        S=BETON; H=s.H; C=S['corps']; s.degager(); n=max(1,int(round(s.L/15.))); O=s.arches(s.L,2,n); ext=s.W+.5; s.chaussee(s.a-3,s.b+3,C)
        poutres=[w for w,d in s.larg(ext+.6) if d>s.W or (w%3==0 if s.imp else w%3==1)]
        for u0,l in O:
            for i in range(l):
                p=min(i,l-1-i)
                for w in poutres:
                    s.pose(u0+i,H-3,w,C)
                    if p<2: s.pose(u0+i,H-4,w,C)
                    elif p==2: s.pose(u0+i,H-4,w,S['esc']+'[facing=%s,half=top]'%(s.um if i<l/2 else s.up))
        for i in range(n-1):                                               # piles : voile large, chevêtre, semelle au ras de l'eau
            q=O[i][0]+O[i][1]
            for k in range(-1,3):
                for w,d in s.larg(ext+.6):
                    if d<=s.W: s.pose(q+k,H-3,w,C); s.pose(q+k,H-4,w,C)
                    if k in(0,1) and d<s.ch: s.col(q+k,w,s.sol(q+k,w)-2,H-3,C)
                    if k in(0,1): s.pose(q+k,H-2,w,C); s.pose(q+k,H-3,w,C)
                    if s.eau is not None and d<s.ch+1: s.col(q+k,w,s.sol(q+k,w)-2,s.eau+1,C)
        for u in range(s.a-3,s.b+3):
            for c in(1,-1):
                s.pose(u,H-1,s.cote(ext+1,c),S['dalle']+'[type=top]')
                if s.a<=u<s.b: s.garde(u,H,s.cote(ext,c),(u==s.a,u==s.b-1))
        s.culee(S,2,'plein')
    def bois(s):
        """Passerelle ou pont de chemin en rondins et planches ; chevalets contreventés quand c'est haut."""
        H=s.H; s.degager(6); ext=s.W+.5; F=[s.cote(ext,c) for c in(1,-1)]; log=P_+'spruce_log[axis=%s]'; pl=P_+'spruce_planks'; bas=[s.sol(u,0) for u in range(s.a,s.b)]; haut=H-min(bas) if bas else 3
        for u in range(s.a-2,s.b+2):
            for w,d in s.larg(ext+.6):
                if d>s.W: s.pose(u,H-1,w,log%s.long); s.pose(u,H,w,P_+'spruce_fence[%s]'%','.join('%s=true'%k for k,ok in((s.um,u>s.a-2),(s.up,u<s.b+1)) if ok))
                else: s.pose(u,H-1,w,pl)
                if d>s.W-1.1 and s.ch>1.5 and d<s.W: s.pose(u,H-2,w,log%s.long)
        n=max(2,int(math.ceil((s.L+2)/(7. if haut<7 else 6.)))+1); U=sorted(set(int(round(x)) for x in np.linspace(s.a-1,s.b,n))); la=[w for w,_ in s.larg(ext+.6)]
        for u in U:
            for w in la: s.pose(u,H-2,w,log%s.trav)
            for w in F: s.col(u,w,s.sol(u,w)-2,H-2,log%'y')
            if s.a<=u<s.b:
                g=min(s.sol(u,w) for w in F); y=H-3-4
                while y>=g+1 and len(la)==6:                               # croix de 4 entre les deux jambes, une traverse sous chacune
                    x,z=s.P(u,min(F)+1); DI.croix(s.t,x,y,z,s.wp,4,'bois'); [s.pose(u,y-1,w,log%s.trav) for w in la if w not in F]; y-=5
        for bout in(-1,1):                                                  # seuils de rondins posés sur la terre
            for k in(1,2):
                u=s.a-k if bout<0 else s.b-1+k
                for w,d in s.larg(ext+.6): s.plein(u,w,H-2 if k==1 else H-1,P_+'spruce_log[axis=y]' if d>s.W else P_+'cobblestone',1)
            u=s.a-3 if bout<0 else s.b+2                                    # le chemin arrive au ras des planches
            for w,d in s.larg(s.ch+.01): s.plein(u,w,s.H-1,P_+'dirt',1); s.pose(u,s.H-1,w,couche(s.mat))
        if s.r.genre=='neige': s.congeres(s.a-2,s.b+2,.35)
    def ponton(s):
        """Débarcadère : planches sur pilotis, plate-forme au bout, caisses et barque."""
        H=s.H; log=P_+'spruce_log[axis=%s]'; pl=P_+'spruce_planks'; fin=s.u['sens']; bout=s.b if fin>0 else s.a; tete=range(bout-1,bout+9) if fin>0 else range(bout-9,bout+1); lp=[w for w,_ in s.larg(6.1)]
        U=[u for u in range(s.a-2,s.b) if u not in tete]
        for u in list(U)+list(tete):
            for w,d in s.larg(6.1 if u in tete else 2.1):
                x,z=s.P(u,w); s.rabattre(u,w,H-2)
                for y in range(H,H+6): s.V.pose(x,y,z,'air')
                s.pose(u,H-1,w,pl if haz(u,w,3)>.06 else P_+'stripped_spruce_log[axis=%s]'%s.trav)
                if u not in tete and d>1: s.pose(u,H-2,w,log%s.long)
                if 0<=z+2048<4096 and 0<=x+2048<4096: s.T['occupe'][z+2048,x+2048]=5
        u=s.a-3 if fin>0 else s.b+2                                         # le chemin arrive au ras des planches
        for w,d in s.larg(s.ch+.01): s.plein(u,w,H-1,P_+'dirt',1); s.pose(u,H-1,w,couche(s.mat))
        for n,u in enumerate(range(s.a,s.b-1,6)):
            for c in(1,-1):
                w=s.cote(2.5,c); s.col(u,w,s.sol(u,w)-2,H+1,log%'y')
                if n%3==1 and c==(1 if n%2 else -1): s.pose(u,H+1,w,P_+'spruce_fence'); s.pose(u,H+2,w,P_+'lantern[hanging=false]')
            for w,_ in s.larg(2.1): s.pose(u,H-2,w,log%s.trav)
        T=list(tete)
        for u in(T[0],T[len(T)//2],T[-1]):
            for w in(lp[0],lp[-1]): s.col(u,w,s.sol(u,w)-2,H+1,log%'y')
            for w in lp[1:-1]: s.pose(u,H-2,w,log%s.trav)
        loin=T[-1] if fin>0 else T[0]; pres=T[1] if fin>0 else T[-2]
        for w in lp[1:-1]:
            if abs(w)>1: s.pose(loin,H,w,P_+'spruce_fence[%s=true,%s=true]'%(s.wm,s.wp) if lp[1]<w<lp[-2] else P_+'spruce_fence')
        s.pose(loin,H,0,D_+'bitte_amarrage[facing=%s]'%(s.up if fin>0 else s.um)); m=T[4]
        for n,(u,w,e) in enumerate(((m,lp[1],L_+'t4_caisse_bois_longue'),(m+fin*2,lp[1],L_+'t2_filet_peche'),(pres,lp[-2],L_+'t3_sac_tactique'),(m,lp[-2],D_+'bouee_sauvetage'),(m-fin,lp[-2],L_+'t1_jerricans'))): s.objet(u,H,w,e,s.wp if w<0 else s.wm)
    def objet(s,u,y,w,e,face):
        """Petit objet posé sur le tablier : décor ou butin, une ou plusieurs cases."""
        import mobilier as MO
        n=e.split(':')[1]; x,z=s.P(u,w)
        if e.startswith(L_):
            if n in MO.CONT: s.V.objets.append((x,int(y),z,n,face))
            return
        t=(B.PREVUS.get(e) or {}).get('taille') or [1,1,1]; q=B.DEFS.get(e)
        if q is None: return
        for i,c in enumerate([(i,j,-k) for j in range(t[1]) for k in range(t[2]) for i in range(t[0])]):
            o=MO.cellule(c,face); p=(['facing='+face] if 'facing' in q['p'] else [])+(['case=%d'%i] if t!=[1,1,1] else []); s.V.pose(x+o[0],int(y)+o[1],z+o[2],e+('[%s]'%','.join(p) if p else ''))
    def treillis(s,mat='rouille'):
        """Pont métallique ancien : deux poutres latérales de panneaux croisés, membrure haute au milieu seulement, portiques aux deux bouts."""
        H=s.H; C=D_+'beton_banche'; ext=s.W+.5; s.degager(9); s.chaussee(s.a-3,s.b+3,C); n=max(3,int(math.ceil((s.L+1)/5.))); lg=5*n+1; u0=s.a+(s.L-lg)//2; X=D_+'poutre_pente_%s'%mat; nu=lambda k: u0+5*k
        for u in range(s.a,s.b):
            for w,d in s.larg(ext+.6):
                if d>s.W: s.pose(u,H-2,w,D_+'tole_larmee')
                elif (u-u0)%5==0: s.pose(u,H-3,w,X+'[bout=non,facing=%s,pente=plate]'%s.wp)
        for c in(1,-1):
            w=s.cote(ext,c)
            for u in range(u0,u0+lg): s.pose(u,H-1,w,D_+'tole_larmee')
            for k in range(1,n): x,z=s.P(nu(k),w); DI.poutre(s.t,x,H,z,s.up,'droite',4,mat,(False,True))
            for k in range(1,n-1): x,z=s.P(nu(k)+1,w); DI.croix(s.t,x,H,z,s.up,4,mat)
            for f,(k,face) in enumerate(((0,s.up),(n,s.um))): x,z=s.P(nu(k)+(1 if f==0 else -1),w); DI.poutre(s.t,x,H,z,face,'1x1',4,mat)
            x,z=s.P(nu(1),w); DI.poutre(s.t,x,H+4,z,s.up,'plate',5*(n-2)+1,mat)
            for u in range(s.a,s.b):
                if not nu(1)<=u<=nu(n-1) and s.V.lire(*(lambda x,z:(x,H,z))(*s.P(u,w))) in(None,0,1): s.garde(u,H,w)
        for k in {1,n-1}|({n//2} if n>=5 and n%2==0 else set()):
            w0=s.cote(s.W-.5,-1); x,z=s.P(nu(k),w0); DI.poutre(s.t,x,H+4,z,s.wp,'plate',len(s.larg(s.W)),mat)
        s.culee(BETON,2,'fer')
    # ---------------------------------------------------------------- neige, épaves, barrages
    def congeres(s,u0,u1,dose=1.):
        """Neige poussée par le vent contre les bords ; le milieu reste dégagé."""
        for u in range(u0,u1):
            for w,d in s.larg(s.W+.01):
                c=1 if w>=0 else -1; n=.5+.5*math.sin(u*.21*c+s.g)+.35*math.sin(u*.53+2*c); h=(d-(s.W-1.4-1.5*n*dose))*2.9*dose
                if w>=0: h=min(h,1. if d<s.W-1 else 2.)                    # la file libre ne garde qu'un voile de neige
                if h>.6 and s.V.lire(*(lambda x,z:(x,s.H,z))(*s.P(u,w))) in(None,0,1): s.pose(u,s.H,w,NEIGE%max(1,min(7,int(round(h)))))
    def garer(s,u,nom,face):
        """Véhicule laissé contre le bord condamné : il n'empiète jamais sur la file libre."""
        import mobilier as MO
        c=MO.CONT.get(nom)
        if c is None: return
        k=2 if s.axe=='x' else 0; l=[MO.cellule(q,face)[k] for q in c['cellules']]; w=-1-max(l)
        if w+min(l)>=min(q for q,d in s.larg(s.W)): s.prop(u,s.H,w,nom,face)
    def chicane(s,u,sens,fort=True):
        """Barrage abandonné : il ne ferme que la moitié gauche du pont. L'autre moitié (cases 0 et plus) reste libre et en ligne droite d'un bout à l'autre du pont : une voiture passe toujours."""
        H=s.H; G=[w for w,d in s.larg(s.W) if w<0]; f,g=(s.um,s.up) if sens>0 else (s.up,s.um)
        for w in G: s.pose(u,H,w,D_+'sacs_sable[facing=%s]'%f)
        for k in(1,2): s.pose(u+k*sens,H,-1,D_+'sacs_sable[facing=%s]'%s.wp)
        s.pose(u-3*sens,H,G[0],U_+'herisson'); s.pose(u-4*sens,H,G[min(2,len(G)-1)],U_+'herisson')
        if fort: s.objet(u+sens,H,G[0],D_+'projecteur',f); s.objet(u+2*sens,H,G[0],L_+'t3_caisse_police',g)
    # ---------------------------------------------------------------- grand pont de l'Arctique
    def pile(s,u0,e,D,haut,S=BETON,glace=False):
        """Pile large en béton, d'un seul bloc, avec sa semelle au ras de l'eau et son chevêtre."""
        C=S['corps']; x=s.eau if s.eau is not None else min(s.sol(u0,0),haut-4)
        for i in range(-2,e+2):
            for w,d in s.larg(D+2.1):
                if (i in(-2,e+1) and d>D+1) : continue
                if i in range(-1,e+1) and d<D+1.6: s.col(u0+i,w,s.sol(u0+i,w)-2,x+1,C)                                  # semelle
                if 0<=i<e and d<D: s.col(u0+i,w,x,haut-1,C)
                if -1<=i<=e and d<D+1: s.pose(u0+i,haut-1,w,C if 0<=i<e and d<D else S['esc']+'[facing=%s,half=top]'%(s.up if i<0 else s.um if i>=e else s.wm if w>0 else s.wp))
        if glace:
            for i in range(-6,e+6):
                for w,d in s.larg(D+6.1):
                    r=math.hypot(max(0,-i,i-e+1)/1.15,max(0,d-D)); 
                    if r<3.4+1.5*math.sin(w*.9+i*.6+s.g) and s.sol(u0+i,w)<=x and s.V.lire(*(lambda X,Z:(X,x,Z))(*s.P(u0+i,w))) in(None,0,1): s.pose(u0+i,x,w,P_+'packed_ice')
    def glace(s):
        """Pont métallique battu par la glace : travées basses aux deux bouts, grand arc en treillis au milieu, suspentes fines, une travée tordue, congères contre les bords, barge prise dans la banquise."""
        s.mat='use'                                                        # le vent balaie le tablier : du goudron usé entre les congères
        H=s.H; C=D_+'beton_banche'; ext=s.W+.5; s.degager(14,2); s.chaussee(s.a-3,s.b+3,C,FER); L=s.L; e=3; q1=s.a+(L-36-e*0)//2-1; q2=q1+36; q1,q2=q1-1,q2-1            # piles centrées sur les naissances de l'arc
        for u in range(s.a,s.b):
            for w,d in s.larg(ext+.6):
                if (u-s.a)%4==1: s.pose(u,H-3,w,D_+'poutre_pente_acier[bout=non,facing=%s,pente=plate]'%s.wp)
        for q in(q1,q2): s.pile(q,e,ext+.6,H-2,glace=True)
        arc=[('1x1',5),('1x2',8)]; plat=36-2*sum(n for _,n in arc); m1=q1+1
        for c in(1,-1):
            w=s.cote(ext+1,c); y=H-1; u=m1; ys={}
            for i in range(36): pass
            for pente,n in arc:                                            # membrure en treillis : monte, puis court à plat, puis redescend
                x,z=s.P(u,w); DI.treillis(s.t,x,y,z,s.up,pente,n,'acier'); x,z=s.P(2*m1+36-u-1,w); DI.treillis(s.t,x,y,z,s.um,pente,n,'acier')
                for i in range(n): a,h,_=DI.pas(pente,i); ys[u+a]=y+h; ys[2*m1+35-u-a]=y+h
                a,h,_=DI.pas(pente,n); u+=a; y+=h
            x,z=s.P(u,w); DI.treillis(s.t,x,y,z,s.up,'plate_bas',plat,'acier')
            for i in range(plat): ys[u+i]=y
            for u in range(m1,m1+36):                                       # suspentes, une toutes les quatre cases
                if (u-m1)%4==2 and ys[u]>H:
                    for q in range(H-1,ys[u]): s.pose(u,q,w,D_+'cable_pente[facing=%s,pente=droite,suspente=false]'%s.up)
            for u in range(s.a,s.b):
                s.garde(u,H,s.cote(ext,c),(u==s.a,u==s.b-1))
                if m1<=u<m1+36 and (u-m1)%4==2: s.pose(u,H-2,w,FER)
        for k in(9,18,27):                                                  # entretoises au-dessus de la route, bien droites
            u=m1+k-(1 if k>18 else 0); w0=s.cote(ext,-1); x,z=s.P(u,w0); DI.poutre(s.t,x,ys[u],z,s.wp,'plate_bas' if k==18 else 'plate',len(s.larg(ext+.6)),'acier')
        # travée tordue, côté départ : la moitié du tablier a cédé, on passe de l'autre côté
        c=-1; t0=s.a+6
        for u in range(t0,t0+8):
            bord=1.2*math.sin(u*1.9)+(1.0 if u in(t0,t0+7) else 0)
            for w,d in s.larg(ext+.6):
                if w*c>=.5+bord-.5 and (w>=0)==(c>0):
                    for y in(H-3,H-2,H-1,H): s.pose(u,y,w,'air')
        for k,w in enumerate([w for w,d in s.larg(ext+.6) if (w>=0)==(c>0)]):
            if k%2==0: x,z=s.P(t0+7,w); DI.poutre(s.t,*(s.P(t0+7-4+(k//2)%2,w)[0],H-6+(k//2)%2,s.P(t0+7-4+(k//2)%2,w)[1]),s.up,'1x1',4-(k//2)%2,'acier')
        s.congeres(s.a-3,s.b+3,1.); s.culee(BETON,2,'fer'); s.chicane(s.a+1,1,False); s.chicane(s.b-2,-1); s.barge(q2+14,1)
        s.garer(m1+13,'vehicules_pick_up',s.up); s.garer(s.b-15,'vehicules_pick_up',s.um)
    def barge(s,u0,c):
        """Barge à fond plat prise dans la glace, bien droite, à une trentaine de mètres du pont ; cabine à l'arrière, cale ouverte."""
        x=s.eau; w0=9; L,l=30,4; R=D_+'conteneur_paroi_rouge' if D_+'conteneur_paroi_rouge' in B.DEFS else FER; W=lambda k: s.cote(s.W+.5+w0+k,c)
        for k in range(-3,L+3):
            for i in range(-l-3,l+4):
                r=math.hypot(max(0,-k,k-L+1),max(0,abs(i)-l))
                if r>0 and r<2.2+1.2*math.sin(k*.7+i*1.1) and s.sol(u0+i,W(k))<=x: s.pose(u0+i,x,W(k),P_+'packed_ice')
        for k in range(L):
            for i in range(-l,l+1):
                pointe=abs(i)-l+max(0,3-k)
                if pointe>0: continue
                bord=abs(i)==l-max(0,3-k) or k in(0,L-1); cale=6<=k<=19 and abs(i)<=l-2
                for y in range(x-2,x+2): s.pose(u0+i,y,W(k),FER if bord or y==x-2 or (6<=k<=19 and (abs(i)==l-1 or k in(6,19)) and y<x+2) else 'air' if cale else FER)
                if not cale: s.pose(u0+i,x+1,W(k),D_+'tole_larmee')
                if bord: s.pose(u0+i,x+2,W(k),D_+'tole_larmee_mur' if False else FER)
                if cale and y>=x-1: s.pose(u0+i,x-1,W(k),couche('gravier')); (haz(k//3,i//2,5)<.7) and s.pose(u0+i,x,W(k),couche('gravier',1+int(7*haz(k//3,i//2,2))))
        for k in range(L-8,L-2):                                            # cabine
            for i in range(-l+1,l):
                mur=k in(L-8,L-3) or abs(i)==l-1
                for y in range(x+2,x+5): s.pose(u0+i,y,W(k),('glass_pane' if False else D_+'panneau_polaire_gris') if mur and not (y==x+3 and (abs(i)<l-1 or k in(L-6,L-5))) else P_+'glass' if mur else 'air')
                s.pose(u0+i,x+5,W(k),D_+'tole_grise_dalle[type=bottom]')
        f=s.wm if c>0 else s.wp
        for y in(x+2,x+3): s.pose(u0,y,W(L-8),'air')
        s.objet(u0+l-2,x+2,W(L-4),L_+'t5_armoire_armes',f); s.objet(u0-l+2,x+2,W(L-4),L_+'t4_poste_radio',f); s.objet(u0,x+2,W(L-4),D_+'barre_navire',f); s.objet(u0-l+1,x+2,W(4),D_+'touret_cable',f); s.objet(u0+1,x,W(12),L_+'t4_caisses_munitions',f)
    # ---------------------------------------------------------------- pont suspendu de la prison
    def prison(s):
        """Le pont de la prison : pont suspendu, deux pylônes de béton, câbles et suspentes, une travée à moitié tombée dans la mer (on passe de l'autre côté), deux barrages, des épaves."""
        H=s.H; C=D_+'beton_banche'; ext=s.W+.5; s.degager(6,1); L=s.L; por=98; p1=s.a+(L-por-6)//2+1; p2=p1+por+3; haut=25; Dc=ext+1; s.chaussee(s.a-6,s.b+6,C,FER); AC=D_+'poutre_pente_acier'; wc=lambda c: s.cote(Dc,c); sens=s.u['sens']
        # tablier : poutres de rive en acier, entretoises, poutre de rigidité en croix dessous
        for u in range(s.a,s.b):
            rang=(u-p1-2)%4==2
            for w,d in s.larg(ext+.6):
                if rang: s.pose(u,H-3,w,AC+'[bout=non,facing=%s,pente=plate]'%s.wp)
            for c in(1,-1):
                w=s.cote(ext,c); s.garde(u,H,w,(u==s.a,u==s.b-1))
                if abs(u-p1)<=1 or abs(u-p2)<=1: continue
                s.pose(u,H-6,w,AC+'[bout=non,facing=%s,pente=plate]'%s.up)
                if rang: s.col(u,w,H-5,H-2,AC+'[bout=non,facing=%s,pente=droite]'%s.up); s.pose(u,H-2,wc(c),FER)
        for c in(1,-1):
            w=s.cote(ext,c)
            for u in range(s.a,s.b-3):
                if (u-p1-2)%4==3 and not any(abs(u+1-p)<=3 for p in(p1,p2)): x,z=s.P(u,w); DI.croix(s.t,x,H-5,z,s.up,3,'acier')
        for p in(p1,p2): s.pylone(p,haut)
        # câbles porteurs et retenues
        for c in(1,-1):
            x,z=s.P(p1+2,wc(c)); DI.cable_pont(s.t,x,H+haut,z,por,22,s.up,4,H-1)
            nb=p1-1-s.a; raide=nb//2-(24-nb//2) if False else 0; n2=2*(nb-24); n1=nb-n2
            for bout in(-1,1):
                f=s.up if bout<0 else s.um; u0=s.a if bout<0 else s.b-1; y0=H+2
                for i in range(nb):
                    a,h,e=DI.pas('1x2',i) if i<n2 else DI.pas('1x1',i-n2); y=y0+h+(n2//2 if i>=n2 else 0); u=u0-bout*(i if True else a); s.pose(u,y,wc(c),D_+'cable_pente[facing=%s,pente=%s,suspente=%s]'%(f,e,str((u-p1-2)%4==2).lower()))
                    if (u-p1-2)%4==2:
                        for q in range(H-1,y): s.pose(u,q,wc(c),D_+'cable_pente[facing=%s,pente=droite,suspente=false]'%f)
        # massifs d'ancrage : les câbles y plongent ; ils font la porte du pont
        for bout in(-1,1):
            for k in range(6):
                u=s.a-1-k if bout<0 else s.b+k
                for w,d in s.larg(ext+4.6):
                    x,z=s.P(u,w)
                    if d<ext+.6: s.plein(u,w,H-1,C,3)
                    else: top=H+3-(k-2 if k>2 else 0); s.plein(u,w,top,C,3); s.pose(u,top,w,D_+'beton_banche_dalle[type=bottom]' if k<=2 else D_+'beton_banche_escalier[facing=%s,half=bottom]'%(s.up if bout<0 else s.um))
                    if 0<=z+2048<4096 and 0<=x+2048<4096: s.T['occupe'][z+2048,x+2048]=5
                for c in(1,-1): s.pose(u,H-1,s.cote(ext,c),C); s.pose(u,H,s.cote(ext,c),C)
        # travée tombée, côté prison
        c=-1; t1=(s.b-14 if sens>0 else s.a+14); t0=t1-12 if sens>0 else t1; t1=t0+12; cotes=[w for w,d in s.larg(ext+.6) if w*c>=0]
        for u in range(t0,t1):
            for n,w in enumerate(sorted(cotes,key=lambda q:-abs(q))):
                if abs(w)<1+(1 if haz(u,3)<.45 else 0)+(1 if u in(t0,t1-1) else 0): continue
                for y in range(H-6,H+2): s.pose(u,y,w,'air')
            for y in range(H-2,H+1): s.pose(u,y,wc(c),'air') if haz(u,9)<.8 else None
            if haz(u,5)<.35: s.pose(u,H-2,-1 if s.imp else s.cote(.5,c),P_+'iron_bars')
        for w in cotes:
            if abs(w)<2: continue
            n=9-(1 if haz(w,4)<.5 else 0); x,z=s.P(t1-1-n+1,w); DI.poutre(s.t,x,H-1-n,z,s.up,'1x1',n,'beton',(True,False),True)      # la dalle pend dans la mer
        for u in(t0-2,t1+1): [s.pose(u,H,w,D_+'barriere_file_attente[%s=%s,%s=%s]'%(s.wm,'true' if w>-int(s.W) else 'false',s.wp,'true' if w<-1 else 'false')) for w in range(-int(s.W),0)]      # le trou est signalé avant et après
        # barrages, épaves, lampadaires
        k1=s.a+4 if sens>0 else s.b-5; s.chicane(k1,sens); m=p1+2+por//2; s.chicane(m-4*sens,sens)
        s.objet(m,H,s.cote(s.W-.5,-1),L_+'t4_caisses_munitions',s.wp); s.objet(m+sens,H,s.cote(s.W-.5,-1),L_+'t4_cantine',s.wp); s.objet(k1+4*sens,H,s.cote(s.W-.5,-1),L_+'t3_caisse_preuves',s.wp)
        for u,nom,f in ((p1+16,'vehicules_voiture_de_police',s.up),(p1+34,'vehicules_bus_vert',s.um),(m+15,'vehicules_voiture_civile_5_bleue',s.up),(p2-9,'vehicules_camionnette_verte',s.um),(s.a+18,'vehicules_voiture_civile_1_rouge',s.um)): s.garer(u,nom,f)
        for i,u in enumerate(range(s.a+8,s.b-6,16)):
            c=1 if i%2 else -1
            if abs(u-p1)<4 or abs(u-p2)<4 or t0-1<=u<=t1 and c<0: continue
            w=s.cote(ext,c); f=s.wm if c>0 else s.wp; s.pose(u,H,w,U_+'lampadaire_pied[facing=%s]'%f); [s.pose(u,H+k,w,U_+'lampadaire_mat[facing=%s]'%f) for k in(1,2,3)]; s.pose(u,H+4,w,U_+'lampadaire_tete[facing=%s]'%f)
    def pylone(s,p,haut):
        """Pylône : caisson de fondation, deux jambes, deux traverses et une grande croix au-dessus de la route."""
        H=s.H; C=D_+'beton_banche'; ext=s.W+.5; x=s.eau; DA=D_+'beton_banche_dalle[type=bottom]'; J=[(w,d) for w,d in s.larg(ext+3.6) if d>ext+.6]
        for i in range(-5,6):                                               # semelle à gradins
            for w,d in s.larg(ext+7.1):
                if d>ext+5.6 and abs(i)>3: continue
                s.col(p+i,w,s.sol(p+i,w)-2,x+1,C)
                if abs(i)<=3 and d<ext+5.1: s.pose(p+i,x+1,w,C); s.pose(p+i,x+2,w,C if abs(i)<=2 and d<ext+4.6 else DA)
                elif abs(i)<=4 or d<ext+6.1: s.pose(p+i,x+1,w,DA)
        for w,d in s.larg(ext+3.6):
            for i in range(-1,2):
                if d>ext+.6: s.col(p+i,w,x+2,H+haut+1,C); s.pose(p+i,H+haut+1,w,DA)
                else:
                    for y in(H-4,H-5,H-6,H+9,H+10,H+haut-2,H+haut-1): s.pose(p+i,y,w,C)
        for i in(-2,2):
            for w,d in J: s.col(p+i,w,x+2,H-3,C); s.pose(p+i,H-3,w,D_+'beton_banche_escalier[facing=%s,half=bottom]'%(s.up if i<0 else s.um))
        n=len(s.larg(ext+.6)); w0=s.cote(ext,-1); w1=s.cote(ext,1)          # la grande croix, d'une jambe à l'autre
        X,Z=s.P(p,w0); DI.poutre(s.t,X,H+11,Z,s.wp,'1x1',n,'acier'); X,Z=s.P(p,w1); DI.poutre(s.t,X,H+11,Z,s.wm,'1x1',n,'acier')
        for c in(1,-1): s.pose(p,H+haut+2,s.cote(ext+2,c),D_+'lampe_rouge_fixe' if D_+'lampe_rouge_fixe' in B.DEFS else 'air')
def batir(V,v,T,r,u,style):
    s=Pont(V,v,T,r,u); s.berges(8 if r.genre in('sentier','chemin') else 12); getattr(s,style)(); return s
STYLES=('pierre','gres','viaduc','beton','bois','ponton','treillis','glace','prison')
def pays(T,c):
    """'desert' si le sable du désert est tout près du pont (le pont lui-même est dans le biome de la rivière)."""
    i,j=int(c[1])+2048,int(c[0])+2048; b=T['bio'][max(0,i-45):i+46:3,max(0,j-45):j+46:3]; return 'desert' if (b==8).mean()>.2 else ''
def choisir(v,r,u,biome=''):
    if u.get('style') in STYLES: return u['style']
    L=u.get('b',0)-u.get('a',0)
    if r.genre in('chemin','sentier','neige'): return 'bois'
    if biome=='desert' or r.genre=='piste': return 'gres'
    return 'pierre' if L<=26 else 'beton'
