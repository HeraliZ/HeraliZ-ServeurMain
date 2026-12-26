"""Où se pose chaque gare : bâtiment, coin nord-ouest, quarts de tour ; et les cours à aplanir autour (quai, jardin, place devant)."""
import math, numpy as np
# nom de la gare -> bâtiment ; bâtiment -> (longueur, profondeur, ligne du bord du quai, demi-largeur du bâtiment, matière de la place)
CHOIX={'Bellerive':'gare_grande','Valmont':'gare_bourg_court','Aérodrome':'gare_bourg','Clairval-le-Lac':'gare_lac','Belcourt':'neige_gare_montagne','Marbois':'gare_halte_bois','Radio':'gare_halte_beton','Mirage':'gare_desert','Port-Margot':'gare_fret','Gaz':'gare_fret'}
GRAINE={'Aérodrome':1,'Gaz':1}
TAILLE={'gare_grande':(176,44,10,42,'pave'),'gare_bourg':(176,26,0,26,'pave'),'gare_bourg_court':(112,26,0,26,'pave'),'gare_lac':(176,26,0,36,'pave'),'gare_montagne':(176,28,0,24,'pave'),'neige_gare_montagne':(176,28,0,24,'pave'),'gare_halte_bois':(176,20,0,18,'terre'),'gare_halte_beton':(176,24,0,24,'beton'),'gare_desert':(176,30,0,30,'pave'),'gare_fret':(176,34,10,38,'beton')}
DEVANT=13                                                                # place au-delà du volume, vers la ville
COURT={'gare_lac':3}                                                     # au bord du lac : une simple terrasse
def devant(b): return COURT.get(b,DEVANT)
def repere(g):
    """(milieu du bord du quai, axe des x du volume, axe des z du volume, quarts de tour)."""
    a=math.radians(g['cap']); t=np.array([round(math.cos(a)),round(math.sin(a))]); d=np.array([-t[1],t[0]])*g['cote']; c=np.array([g['x'],g['z']])+d*2.25; ex=np.array([d[1],-d[0]]); q={(0,1):0,(-1,0):1,(0,-1):2,(1,0):3}[tuple(int(v) for v in d)]; return c,ex,d,q
def monde(g,b,x,z): c,ex,d,_=repere(g); L,P,bord=TAILLE[b][:3]; return c+ex*(x-L/2)+d*(z-bord)
def pose(g):
    """[nom, graine, x, z, quarts, options] pour l'assembleur."""
    b=CHOIX[g['nom']]; L,P=TAILLE[b][:2]; A=np.array([monde(g,b,0,0),monde(g,b,L,P)]).min(0); return [b,GRAINE.get(g['nom'],0),int(round(A[0])),int(round(A[1])),repere(g)[3],{'y':int(g['yquai'])-1,'route':True}]
def cours(gares):
    """[(contour, matière, hauteur)] : jardin en herbe tout le long, puis la place devant le bâtiment."""
    o=[]
    for g in gares:
        b=CHOIX.get(g['nom']); 
        if b is None: continue
        L,P,bord,demi,mat=TAILLE[b]; y=float(g['yquai'])-1; r=lambda x0,z0,x1,z1: [tuple(monde(g,b,x,z)) for x,z in((x0,z0),(x1,z0),(x1,z1),(x0,z1))]
        def ronde(x0,z0,x1,z1,c):                                        # coins arrondis, côté ville
            a=np.linspace(0,np.pi/2,7); l=[(x0,z0),(x1,z0)]+[(x1-c+c*math.cos(t),z1-c+c*math.sin(t)) for t in a]+[(x0+c-c*math.sin(t),z1-c+c*math.cos(t)) for t in a]; return [tuple(monde(g,b,x,z)) for x,z in l]
        o.append((ronde(0,bord+.0,L,bord+13,12),'herbe',y)); o.append((ronde(L/2-demi-6,bord+4,L/2+demi+6,P+devant(b)+(3 if devant(b)>6 else 1),min(14,P-4)),'herbe',y)); o.append((ronde(L/2-demi,P-4,L/2+demi,P+devant(b),7),mat,y))
    return o
def dedans(P,X):
    """Quels points de X sont dans le contour P ?"""
    c=np.zeros(len(X),bool); n=len(P)
    for i in range(n):
        (x1,z1),(x2,z2)=P[i],P[(i+1)%n]
        if z1!=z2: c^=((z1>X[:,1])!=(z2>X[:,1]))&(X[:,0]<(x2-x1)*(X[:,1]-z1)/(z2-z1)+x1)
    return c
def finir(X,gares):
    """Une rue qui va plus loin que la place, dans le jardin ou le bâtiment de la gare, s'arrête au bord de la place (ou du jardin)."""
    for g in gares:
        l=cours([g])
        if not l or np.hypot(*(X-(g['x'],g['z'])).T).min()>130: continue
        jardin=np.any([dedans(P,X) for P,mat,_ in l if mat=='herbe'],0); place=np.any([dedans(P,X) for P,mat,_ in l if mat!='herbe'],0)
        for _ in (0,1):                                                  # un bout, puis l'autre
            if len(X)>40 and jardin[0] and not place[0]:
                k=np.flatnonzero(place); n=int(k[0]) if len(k) else int(np.flatnonzero(~jardin)[0]) if (~jardin).any() else 0
                if len(k): n+=int(np.flatnonzero(~place[n:])[0]) if (~place[n:]).any() else 0
                if 0<n<len(X)-40: X,jardin,place=X[n:],jardin[n:],place[n:]
            X,jardin,place=X[::-1],jardin[::-1],place[::-1]
    return X
def entree(g):
    """Milieu du bord de la place, côté ville : là où la rue doit arriver, et le sens vers la gare."""
    b=CHOIX[g['nom']]; L,P=TAILLE[b][:2]; p=monde(g,b,L/2,P+devant(b)); return p,-repere(g)[2]
