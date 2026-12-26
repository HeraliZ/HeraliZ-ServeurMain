"""Ponts de l'île : pierre (arches), béton (poutres et piles), bois (chemins), métal (treillis, arctique et train), grand pont abîmé de la prison ; tunnels du train et leurs portails.
Tout est calculé dans le repère de la route (s : le long, d : en travers) : un pont suit sa courbe, garde-corps complet des deux côtés, culées dans le terrain."""
import math, numpy as np
from voirie import *
P_='minecraft:'; D_='heraliz_decors:'
COUCHE={'neuf':'asphalte','use':'asphalte_use','pave':'pave','medina':'pave','sable':'sable_tasse','neige':'gravier','gravier':'gravier','terre':'terre','sentier':'terre','beton':'beton'}
def haz(*a):
    h=2166136261
    for v in a: h=((h^(int(v)&0xffffffff))*16777619)&0xffffffff
    h^=h>>13; h=(h*1274126177)&0xffffffff; return ((h^(h>>16))&0xffff)/65536.0
def couche(m,f): return D_+'couche_%s[niveau=%d]'%(COUCHE.get(m,m),f)
STYLES={                                                                 # corps, poutre, parapet (muret), dessus de rive, pas des travées
 'pierre':dict(corps=P_+'stone_bricks',usure=P_+'mossy_stone_bricks',parapet=P_+'stone_brick_wall',corniche=P_+'stone_brick_slab[type=top,waterlogged=false]',rive='trottoir',pas=18),
 'beton':dict(corps=D_+'beton_banche',usure=D_+'beton_banche',parapet=D_+'beton_banche_mur',corniche=D_+'beton_banche_dalle[type=top,waterlogged=false]',rive='trottoir',pas=18),
 'gres':dict(corps=D_+'pierre_sable',usure=D_+'pierre_sable',parapet=D_+'pierre_sable_mur',corniche=D_+'pierre_sable_dalle[type=top,waterlogged=false]',rive='pave',pas=17),
 'bois':dict(corps=P_+'spruce_planks',usure=P_+'spruce_planks',parapet=P_+'spruce_fence',rive=None,pas=6),
 'metal':dict(corps=D_+'tole_grise',usure=D_+'tole_grise',parapet=D_+'treillis_acier',rive='beton',pas=24),
}
def choisir(v,r,p0,p1,biome=''):
    """Style d'un pont : selon la route, sa longueur et le pays."""
    if r.o.get('pont'): return r.o['pont']
    L=(p1-p0)*.5
    if r.genre in('chemin','sentier'): return 'bois' if L<=60 else 'metal'
    if r.genre=='neige': return 'metal'
    if biome=='desert' or r.genre=='piste': return 'gres' if L<=60 else 'beton'
    return 'pierre' if L<=58 else 'beton'
class Travee:
    """Colonnes d'un pont : k, i (case de la fenêtre), X, Z, d (écart), s (abscisse depuis le début), top (dessus de la chaussée), sol (terrain), larg (demi-largeur du tablier)."""
    def __init__(t,v,r,p0,p1,marge=1.0):
        m=(p0+p1)//2; t.ch=float(r.CH[m]); t.tr=float(max(r.TR[m],1.0)); t.larg=t.ch+t.tr+.5; t.s0=p0*.5; t.L=(p1-p0)*.5
        Z,X,d,a,i=v.bande(r,t.larg+marge+1); ok=(a>=t.s0-.5)&(a<=t.s0+t.L+.5)&(i>=p0-1)&(i<=p1+1)&(np.abs(d)<=t.larg+marge); t.k,t.i,t.d,t.s,t.ix=Z[ok],X[ok],d[ok],a[ok]-t.s0,i[ok]; t.X,t.Z=t.i+v.x0,t.k+v.z0
        t.top=np.round(np.interp(t.s+t.s0,r.axe.s,r.axe.h)*8)/8; t.yb=np.floor(t.top+1e-6).astype(int); t.f=np.round((t.top-t.yb)*8).astype(int); t.sol=np.floor(v.sol0[t.k,t.i]+1e-3).astype(int); t.w=np.abs(r.axe.T[t.ix]).sum(1); e=v.eau[t.k,t.i]; t.eau=np.where(e>v.sol0[t.k,t.i],np.floor(e).astype(int)+1,-99); t.r=r; t.p0,t.p1=p0,p1
def colonne(V,x,z,y0,y1,e):
    for y in range(int(y0),int(y1)): V.pose(x,y,z,e)
def pont(V,v,r,p0,p1,style,abime=0.0):
    """Pont ordinaire (pierre, béton, grès, bois, métal léger). abime : part de garde-corps manquants."""
    t=Travee(v,r,p0,p1,1.5); S=STYLES[style]; corps,mur=S['corps'],S['parapet']; L=t.L; n=max(1,int(round(L/S['pas']))); port=L/n; mat=MATIERES_ROUTE[int(r.MA[(p0+p1)//2])]
    if style=='bois': mat=None
    for k,i,X,Z,d,s,yb,f,sol,eau,ix,w in zip(t.k,t.i,t.X,t.Z,t.d,t.s,t.yb,t.f,t.sol,t.eau,t.ix,t.w):
        X,Z=int(X),int(Z); dd=abs(d); ht=float(r.HT[ix]); rive=t.larg-w
        if dd>t.larg:                                                         # corniche qui dépasse sous le garde-corps
            if S.get('corniche') and dd<=t.larg+w and 1<s<L-1 and yb-1>sol: V.pose(X,yb-1,Z,S['corniche'])
            continue
        for y in range(yb,yb+8): V.pose(X,y,Z,'air')
        c=corps if style!='pierre' or haz(X//2,yb//2,Z//2)>.16 else S['usure']
        # tablier et dessus
        if style=='bois':
            V.pose(X,yb-1,Z,P_+'spruce_planks' if haz(int(s),7)>.12 else P_+'stripped_spruce_wood[axis=y]')
            if f>=3: V.pose(X,yb,Z,P_+'spruce_slab[type=bottom,waterlogged=false]')
            if dd>rive and int(s)%1==0: V.pose(X,yb+(1 if f>=5 else 0),Z,mur)
            if dd>rive-.2 or dd<.8: V.pose(X,yb-2,Z,P_+'stripped_spruce_log[axis=y]' if False else P_+'spruce_log[axis=%s]'%('x' if abs(r.axe.T[ix][0])>.7 else 'z'))
            m=min(s%port,port-s%port)
            if dd>rive and (m<=.55 or s<1 or s>L-1): colonne(V,X,Z,min(sol,yb-2)-2,yb-1,P_+'spruce_log[axis=y]')
            continue
        q=yb*8+f                                                            # dessus en huitièmes
        if dd>rive:                                                          # rive : corniche et garde-corps, d'un bout à l'autre, des deux côtés
            V.pose(X,yb-1,Z,c)
            if f: V.pose(X,yb,Z,c if style=='pierre' else couche('beton' if style!='gres' else 'pave',f))
            y=yb+(1 if f else 0)
            if haz(int(s)//3,int(d>0),p0,5)>=abime: V.pose(X,y,Z,mur)
        else:
            cote=dd>t.ch
            g=q+(int(round(ht*8)) if cote and ht>0 else (1 if cote else (1 if dd<t.ch*.52 and r.BO[ix]>0 else 0))); y,h=divmod(g,8); m_=(S['rive'] if cote else mat)
            V.pose(X,y-1,Z,couche(m_,8) if h==0 else c)
            if h: V.pose(X,y,Z,couche(m_,h))
            if h==0: V.pose(X,y-2,Z,c)
        m=min(s%port,port-s%port); bout=s<2.0 or s>L-2.0
        if style in('pierre','gres'):
            u=abs(((s%port)/port)*2-1); pied=max(sol,eau); fleche=max(0,min(port*.46,yb-2-pied)); arc=yb-2-fleche*(1-math.sqrt(max(0,1-(u*1.06)**2))); bas=int(round(arc)); pile=m<1.15
            colonne(V,X,Z,sol-1 if pile or bout else max(sol,bas),yb-1,c)
        else:
            V.pose(X,yb-2,Z,c)
            if dd<=t.ch+.2 and int(dd+.5)%3==0: V.pose(X,yb-3,Z,c)
            if bout: colonne(V,X,Z,min(sol,yb-2)-1,yb-1,c)
            elif m<=1.0 and dd<=t.ch-.6: colonne(V,X,Z,sol-2,yb-2,c)
            elif m<=1.6 and dd<=t.ch+.4: V.pose(X,yb-3,Z,c)
    return t
def carcasse(V,X,y,Z,nom,face): V.objets.append((int(X),int(y),int(Z),nom,face))
def cap_de(t): return 'east' if abs(t[0])>=abs(t[1]) and t[0]>0 else 'west' if abs(t[0])>=abs(t[1]) else 'south' if t[1]>0 else 'north'
def pont_treillis(V,v,r,p0,p1,theme='prison'):
    """Grand pont métallique : treillis des deux côtés, entretoises au-dessus, piles en béton. theme prison (long, abîmé, franchissable) ou glace (travées tordues, congères, barge échouée)."""
    t=Travee(v,r,p0,p1,0.0); L=t.L; n=max(1,int(round(L/26.))); port=L/n; glace=theme=='glace'; mat='use' if not glace else 'beton'; fer=D_+'tole_grise'; tr=D_+'treillis_acier'; morte=n//2 if n>=3 else -1        # travée abîmée : au milieu
    H=5
    for k,i,X,Z,d,s,yb,f,sol,eau,ix,w in zip(t.k,t.i,t.X,t.Z,t.d,t.s,t.yb,t.f,t.sol,t.eau,t.ix,t.w):
        X,Z=int(X),int(Z); dd=abs(d); rive=t.larg-w; tv=min(n-1,int(s/port)); u=(s-tv*port)/port; bout=s<2.0 or s>L-2.0; m=min(s%port,port-s%port); av=tv==morte
        for y in range(yb,yb+8): V.pose(X,y,Z,'air')
        # affaissement de la travée morte : elle pend vers le large, on passe du côté resté droit
        aff=0
        if av and not bout: aff=int(round(1.6*math.sin(math.pi*u)*max(0,(d if glace else -d)+1.5)/t.larg))
        yb-=aff; trou=av and .30<u<.62 and (d if glace else -d)>.6+.9*math.sin(s*1.7) and dd<rive
        if dd>rive:
            V.pose(X,yb-1,Z,fer); V.pose(X,yb-2,Z,fer)
            absent=av and (d if glace else -d)>0 and .22<u<.70 and haz(int(s),1,p0)<.75
            h=H if .5<s<L-.5 else 1
            if not absent:
                for y in range(yb,yb+h): V.pose(X,y,Z,tr)
                V.pose(X,yb+h,Z,fer)
            elif haz(int(s),9,p0)<.5: V.pose(X,yb,Z,tr)
        elif not trou:
            q=yb*8+f+(1 if dd>t.ch else 0); y,h=divmod(q,8); m_='beton' if dd>t.ch else mat
            if glace and haz(X//4,Z//4,3)<.45: V.pose(X,y-1,Z,couche(m_,8) if h==0 else D_+'beton_banche'); V.pose(X,y,Z,P_+'snow[layers=%d]'%max(1,min(8,h+1+int(2*haz(X//3,Z//3,8)))))
            else:
                V.pose(X,y-1,Z,couche(m_,8) if h==0 else D_+'beton_banche')
                if h: V.pose(X,y,Z,couche(m_,h))
            V.pose(X,yb-2,Z,D_+'beton_banche' if int(dd+.5)%3 or bout else fer)
        elif dd<rive and haz(X,Z,4)<.22: V.pose(X,yb-2,Z,P_+'iron_bars')      # ferraille qui dépasse du trou
        if not bout and dd<=rive+.5 and m<=.5*w+.01 and not av: V.pose(X,yb+H,Z,fer)    # entretoise en haut
        if s<w+.2 or s>L-w-.2:                                                   # portique d'entrée
            if dd>rive: colonne(V,X,Z,yb,yb+H+2,fer)
            else: V.pose(X,yb+H,Z,fer); V.pose(X,yb+H+1,Z,fer)
        if bout: colonne(V,X,Z,min(sol,yb-2)-1,yb-1,D_+'beton_banche')
        elif m<=1.5 and dd<=t.ch: colonne(V,X,Z,sol-3,yb-2,D_+'beton_banche')
        elif m<=2.4 and dd<=t.ch+.8: V.pose(X,yb-3,Z,D_+'beton_banche')
        if glace and eau>0 and dd<=rive and m<=2.6: V.pose(X,eau-1,Z,P_+'packed_ice') if m>1.5 or dd>t.ch else None
    # épaves et barrages sur le tablier
    def lieu(s,d):
        q=min(r.axe.n-1,p0+int(s*2)); T=r.axe.T[q]; p=r.axe.P[q]+np.array([-T[1],T[0]])*d; return p,float(r.axe.h[q]),T
    for s,d,nom in ([(L*.22,1.8,'vehicules_voiture_de_police'),(L*.36,-1.9,'vehicules_voiture_civile_5_bleue'),(L*.78,1.7,'vehicules_bus_vert')] if not glace else [(L*.30,1.6,'vehicules_pick_up'),(L*.72,-1.6,'vehicules_camionnette_verte')]):
        p,h,T=lieu(s,d); carcasse(V,p[0],math.floor(h+.2),p[1],nom,cap_de(T))
    if glace: barge(V,v,r,p0,p1)
    chicane(V,t,L)
    return t
def chicane(V,t,L):
    """Contrôle abandonné aux deux bouts d'un grand pont : sacs de sable, hérissons et barrage en quinconce ; il reste toujours un passage."""
    for bout in(0,1):
        for s0,cote,nom in((5.0,1,'sacs'),(10.5,-1,'herisson'),(16.0,1,'barrage')):
            S=s0 if bout==0 else L-s0; w=t.w; m=(np.abs(t.s-S)<=.55*w)&(t.d*cote>.4)&(np.abs(t.d)<t.ch-.1)
            for n,(X,Z,yb,f,d) in enumerate(sorted(zip(t.X[m],t.Z[m],t.yb[m],t.f[m],t.d[m]),key=lambda q:abs(q[4]))):
                y=int(yb)
                if f>0: V.pose(X,y,Z,couche('beton',8)); y+=1
                if nom=='sacs': V.pose(X,y,Z,D_+'sacs_sable[facing=%s]'%('north' if bout==0 else 'south'))
                elif nom=='herisson' and n%2==0: V.pose(X,y,Z,'heralisz_utils:herisson[facing=north]' if 'facing' in B_HER() else 'heralisz_utils:herisson')
                elif nom=='barrage' and n%2==0: V.pose(X,y,Z,D_+'sacs_sable[facing=%s]'%('south' if bout==0 else 'north'))
def B_HER():
    import blocs as B
    return B.DEFS['heralisz_utils:herisson']['p']
def barge(V,v,r,p0,p1):
    """Barge échouée sous le pont, prise de travers contre une pile, dans la glace."""
    q=p0+int((p1-p0)*.62); c=r.axe.P[q]+np.array([-r.axe.T[q][1],r.axe.T[q][0]])*9; a=math.atan2(r.axe.T[q][1],r.axe.T[q][0])+math.radians(62); u=np.array([math.cos(a),math.sin(a)]); w=np.array([-u[1],u[0]]); mer=62
    for x in range(int(c[0])-22,int(c[0])+23):
        for z in range(int(c[1])-22,int(c[1])+23):
            p=np.array([x+.5,z+.5])-c; l,e=p@u,abs(p@w); de=5.0 if abs(l)<13 else 5.0-(abs(l)-13)*.9
            if abs(l)>17.5 or e>de: 
                if abs(l)<=20 and e<=de+3 and de>-1 and haz(x//2,z//2,6)<.62: V.pose(x,mer,z,P_+'packed_ice'); 
                continue
            g=int(round(l*.09)); bord=e>de-1.0 or abs(l)>16.5
            for y in range(mer-3+g,mer+1+g): V.pose(x,y,z,D_+'tole_toit_rouille' if y==mer-3+g and False else (D_+'tole_grise' if bord or y==mer-3+g else 'air'))
            if bord: V.pose(x,mer+1+g,z,D_+'tole_grise')
            elif -9<l<8: V.pose(x,mer-2+g,z,couche('gravier',8)); V.pose(x,mer-1+g,z,couche('gravier',1+int(6*haz(x//3,z//3,2)))) if e<3 else None
            else: V.pose(x,mer+g,z,D_+'tole_larmee')
# ------------------------------------------------------------------------------------------------ voie ferrée
def colonnes_rail(v,demi):
    """Cases de la fenêtre à moins de demi de la voie : k, i, écart, indice, hauteur de la voie."""
    k,i=np.nonzero(np.abs(v.rlat)<=demi); return k,i,v.rlat[k,i],v.ri[k,i],v.rhy[k,i]
def ponts_rail(V,v):
    """Viaducs en pierre ; longues traversées de l'eau : pont métallique à treillis rivetés."""
    R=v.rail; tr=R.troncons('T'); 
    if not tr or not np.isfinite(v.rlat).any(): return
    k,i,lat,ri,hy=colonnes_rail(v,4.6); dans=R.G[ri]=='T'; k,i,lat,ri,hy=k[dans],i[dans],lat[dans],ri[dans],hy[dans]
    for a,L in tr:
        s=(ri-a)%R.n; m=s<L
        if not m.any(): continue
        ii=(a+np.arange(L))%R.n; x=np.clip(np.floor(R.P[ii]).astype(int)-[v.gx,v.gz],0,v.G.shape[0]-1); eau=(v.GE[x[:,1],x[:,0]]>v.G[x[:,1],x[:,0]]).sum(); metal=L>=58 or eau>=30; n=max(1,int(round(L/(28. if metal else 14.)))); port=L/n
        for K,I,d,s_,h,w in zip(k[m],i[m],lat[m],s[m],hy[m],np.abs(R.axe.T[ri[m]]).sum(1)):
            X,Z=int(I)+v.x0,int(K)+v.z0; dd=abs(d); yt=int(math.floor(h-.25)); sol=int(math.floor(v.sol0[K,I]+1e-3)); e=v.eau[K,I]; pied=max(sol,int(e)+1 if e>v.sol0[K,I] else sol); p=min(s_%port,port-s_%port); bout=s_<2 or s_>L-3
            for y in range(yt,yt+8): V.pose(X,y,Z,'air')
            if metal:
                c=D_+'beton_banche'
                if dd<=4.4-w: V.pose(X,yt-1,Z,D_+'tole_grise' if int(s_)%4==0 or dd>2.6 else D_+'tole_larmee'); V.pose(X,yt-2,Z,D_+'treillis_acier' if int(dd+.5)%3 else D_+'tole_grise')
                elif dd<=4.4:
                    for y in range(yt-2,yt+5): V.pose(X,y,Z,D_+'treillis_acier')
                    V.pose(X,yt-3,Z,D_+'tole_grise'); V.pose(X,yt+5,Z,D_+'tole_grise')
                    if p<=.5*w+.01: colonne(V,X,Z,yt-2,yt+5,D_+'tole_grise')
                if p<=.5*w+.01 and not bout: V.pose(X,yt+5,Z,D_+'tole_grise')
                if bout: colonne(V,X,Z,min(sol,yt-3)-1,yt-2,c)
                elif p<=1.6: colonne(V,X,Z,sol-3,yt-3,c)
            else:
                c=P_+'stone_bricks' if haz(X//2,yt//2,Z//2)>.15 else P_+'mossy_stone_bricks'; u=abs(((s_%port)/port)*2-1); fl=max(0,min(port*.47,yt-2-pied)); bas=int(round(yt-2-fl*(1-math.sqrt(max(0,1-(u*1.08)**2)))))
                if dd<=4.0:
                    colonne(V,X,Z,sol-2 if p<1.3 or bout else max(sol,bas),yt,c)
                    if dd>4.0-w: V.pose(X,yt,Z,P_+'stone_brick_wall')
                elif p<1.3: colonne(V,X,Z,sol-2,yt-2,P_+'stone_bricks')     # contreforts des piles
def tunnels(V,v):
    """Voûte en pierre, portails, éclairage de service. Creuse la montagne sans toucher à sa surface."""
    R=v.rail; tr=R.troncons('P')
    if not tr or not np.isfinite(v.rlat).any(): return
    k,i,lat,ri,hy=colonnes_rail(v,8.6)
    for a,L in tr:
        s=(ri-a+3)%R.n-3; m=(s>=-1)&(s<L+1)
        for K,I,d,s_,h in zip(k[m],i[m],lat[m],s[m],hy[m]):
            X,Z=int(I)+v.x0,int(K)+v.z0; dd=abs(d); y0=int(math.floor(h-.30)); portail=s_<1 or s_>=L-1
            if dd>(8.5 if portail else 4.75): continue
            sol=v.sol0[K,I]; route=v.zone[K,I]>0; fini=int(math.floor((v.top if route else v.sol)[K,I]+1e-3))            # dessus du terrain fini : une route qui passe au-dessus garde sa hauteur
            for t in range(-1,12 if portail else 10):                     # voûte un bloc plus haute que le toit du train aux coins
                y=y0+t
                if t>=8 and y>=fini and (route or not portail): break
                w=3.65 if t<=4 else 3.65*math.sqrt(max(0,1-((t-4)/3.9)**2)); 
                if t==-1:
                    if dd<=4.75: V.pose(X,y,Z,D_+'couche_gravier[niveau=8]' if dd<=3.7 else P_+'stone_bricks')
                elif dd<=w and t<8: V.pose(X,y,Z,'air')
                elif portail:
                    if t<=10-max(0,int((dd-5.2)*1.2)) or y<sol: V.pose(X,y,Z,P_+('smooth_stone' if abs(dd-w)<=1.05 and t<9 else 'stone_bricks'))
                elif dd<=4.75 and t<=9: V.pose(X,y,Z,P_+'stone_bricks' if haz(X//2,y//2,Z//2)>.2 else P_+'cracked_stone_bricks')
            if not portail and 3.65<dd<=4.75 and int(s_)%18==9: V.pose(X,y0+3,Z,P_+'redstone_lamp[lit=false]' if haz(int(s_),3)>.45 else P_+'sea_lantern')
