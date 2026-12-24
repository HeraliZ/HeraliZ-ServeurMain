"""Ponts du train. Le tablier est lisse et suit la courbe : c'est le mod qui le dessine sous la voie (VoieRendu, genre « pont » : longrines, caisson, garde-corps fins). Ici, seulement ce qui est en blocs :
des piles larges et régulières, toujours droites (nord-sud ou est-ouest), et un massif carré à chaque bout. Une seule matière : le béton banché."""
import math,numpy as np
from ouvrages import D_,P_,couche
C=D_+'beton_banche'; ESC=D_+'beton_banche_escalier'; DA=D_+'beton_banche_dalle[type=bottom]'
SOUS=2.35                                                                # dessous du caisson, sous le dessus du ballast (même valeur dans VoieRendu et voie_tri)
LONGRINE=1.35                                                            # dessous des longrines
def _case(T,x,z): return min(4095,max(0,int(z)+2048)),min(4095,max(0,int(x)+2048))
def _sol(T,x,z): i,j=_case(T,x,z); return int(T['h'][i,j])+1
def _axe(t):
    """(x, z) le long : la grande direction ; oblique : ni l'une ni l'autre n'est franche."""
    return ('x' if abs(t[0])>=abs(t[1]) else 'z'),min(abs(t[0]),abs(t[1]))>.52
def pile(V,T,P,t,h):
    ax,ob=_axe(t); X,Z=int(math.floor(P[0])),int(math.floor(P[1])); a,b=(2,2) if ob else (1,2); top=h-SOUS; y=int(math.floor(top+1e-6)); f=int(round((top-y)*8)); y,f=(y+1,0) if f==8 else (y,f)
    M=lambda i,j: (X+i,Z+j) if ax=='x' else (X+j,Z+i); face=(lambda s: 'south' if s>0 else 'north') if ax=='x' else (lambda s: 'east' if s>0 else 'west'); eau=[]
    if min(_sol(T,*M(i,j)) for i in(-a,0,a) for j in(-b,0,b))>y-2: return False
    for i in range(-a-1,a+2):
        for j in range(-b-1,b+2):
            x,z=M(i,j); k,l=_case(T,x,z); g=int(T['h'][k,l])+1; e=int(T['eau'][k,l]); coin=ob and abs(i)==a and abs(j)==b; dedans=abs(i)<=a and abs(j)<=b
            if dedans and not coin: [V.pose(x,q,z,C) for q in range(g-3,y)]
            elif e>=g: [V.pose(x,q,z,C) for q in range(g-2,e+1)]            # semelle au ras de l'eau
            elif not dedans: V.pose(x,g-1,z,C); V.pose(x,g,z,DA)            # et sur la terre, une dalle
            if dedans and not coin and f: V.pose(x,y,z,couche('beton',f))
    for s in(1,-1):                                                       # chevêtre : une case de plus de chaque côté
        for i in range(-a,a+1): x,z=M(i,s*(b+1)); V.pose(x,y-1,z,C); V.pose(x,y-2,z,ESC+'[facing=%s,half=top]'%face(-s)); f and V.pose(x,y,z,couche('beton',f))
    for i in range(-a,a+1):
        for j in range(-b-1,b+2): k,l=_case(T,*M(i,j)); T['occupe'][k,l]=5
    return True
def massif(V,T,v,P,t,h,sens):
    """Culée : gros bloc carré où finit le remblai ; sens : +1 si le pont part dans le sens de t."""
    ax,ob=_axe(t); r=4; u=np.array(t)*sens; M=P-u*((r*1.3-1.2) if ob else r-1.6); X,Z=int(math.floor(M[0])),int(math.floor(M[1]));      # le massif est rentré dans le remblai, sa face avant tout près du bout du pont plate=int(math.floor(h-.62)); bas=int(math.floor(h-LONGRINE-1e-6))
    for i in range(-r,r+1):
        for j in range(-r,r+1):
            x,z=X+i,Z+j; p=np.array([x+.5,z+.5])-P; s=float(p@u); lat=abs(float(p[0]*-u[1]+p[1]*u[0])); k,l=_case(T,x,z)
            if s<-1.2 and lat<=4.6 or s<-3.5: continue                     # le remblai est déjà là
            g=int(T['h'][k,l])+1; y=bas if lat<3.2 else plate
            for q in range(min(g,y)-3,y): V.pose(x,q,z,C)
            if lat>=3.2 and max(abs(i),abs(j))==r: V.pose(x,y,z,DA)
            if g>y: T['h'][k,l]=y-1; T['n'][k,l]=0
            T['occupe'][k,l]=5
def viaducs(V,v,T):
    R=v.rail
    if R is None: return 0
    n=0
    for a,L in R.troncons('T'):
        P=R.P[(a+L//2)%R.n]; m=L/2+30
        if not(v.x0-m<P[0]<v.x0+v.W+m and v.z0-m<P[1]<v.z0+v.H+m): continue
        for e in range(-1,L+1):                                            # le terrain ne touche jamais le tablier
            i=(a+e)%R.n; p,t=R.P[i],R.axe.T[i]; y=int(math.floor(R.h[i]-SOUS-.4))
            for d in np.arange(-3.,3.1,.7):
                k,l=_case(T,math.floor(p[0]-t[1]*d),math.floor(p[1]+t[0]*d))
                if T['h'][k,l]+1>y: T['h'][k,l]=y-1; T['n'][k,l]=0; T['eau'][k,l]=T['eau'][k,l] if T['eau'][k,l]>T['h'][k,l] else -99
                if T['occupe'][k,l] in(0,3): T['occupe'][k,l]=5
        for i,s in((a%R.n,1),((a+L-1)%R.n,-1)): massif(V,T,v,R.P[i],R.axe.T[i],float(R.h[i]),s)
        q=max(1,int(round((L-4)/19.)))
        for k in range(1,q):
            i0=a+2+int(round((L-4)*k/q))
            for d in(0,2,-2,4,-4,6,-6):                                     # jamais de pile sur une route
                i=(i0+d)%R.n; X,Z=R.P[i]; o=[int(T['occupe'][_case(T,X+dx,Z+dz)]) for dx in(-4,0,4) for dz in(-4,0,4)]
                if not any(w in(1,2,4) for w in o):
                    pile(V,T,R.P[i],R.axe.T[i],float(R.h[i])); break
        n+=1
    return n
