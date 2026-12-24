"""Triangles de la voie ferrée telle que le mod la dessine (ballast, traverses, rails, platelage), pour les images de contrôle. R : objet rail.Voie."""
import math, numpy as np
FILE,RAIL,HAUT,BAS_SOL,PROF_SOL,BAS_PONT,PLAT,TRAV=1.0,.32,2.05,3.9,1.45,2.25,2.5,.65
def triangles(R,cx,cz,rayon):
    n=R.n; G=R.G; P=np.column_stack([R.P[:,0],R.h,R.P[:,1]]); H=RAIL-.01; P_,U,T,K=[],[],[],[]
    def point(s): s=s%n; i=int(s); f=s-i; return P[i]*(1-f)+P[(i+1)%n]*f,i
    def rep(s):
        p,i=point(s); a,_=point(s+.75); b,_=point(s-.75); t=a-b; l=math.hypot(t[0],t[2]); w=sum(G[(i+d)%n]=='T' for d in(-2,-1,0,1))/4; pp=p[1]-math.floor(p[1]-.25); return p,(t[0]/l,t[2]/l),BAS_SOL+(BAS_PONT-BAS_SOL)*w,PROF_SOL+(pp-PROF_SOL)*w
    def pt(r,lat,h,lon=0): p,t=r[0],r[1]; return (p[0]-t[1]*lat+t[0]*lon,p[1]+h,p[2]+t[0]*lat+t[1]*lon)
    def quad(q,uv,tex,c=1.0):
        a,b,_,d=map(np.array,q); k=np.cross(b-a,d-a); l=np.linalg.norm(k)
        if l<1e-9: return
        k=k/l; sh=(k[1]**2 if k[1]>=0 else k[1]**2*.5)+k[0]**2*.6+k[2]**2*.8
        for tr in((0,1,2),(0,2,3)): P_.append([q[e] for e in tr]); U.append([uv[e] for e in tr]); T.append(tex); K.append(sh*c)
    idx=np.flatnonzero((P[:,0]-cx)**2+(P[:,2]-cz)**2<rayon*rayon)
    for i in idx:
        i=int(i); g=G[i]; a,b=rep(i),rep(i+1)
        if g=='x':
            for w0,w1 in((-PLAT,-FILE-.05),(-FILE+.05,FILE-.05),(FILE+.05,PLAT)): quad([pt(a,w0,H),pt(a,w1,H),pt(b,w1,H),pt(b,w0,H)],[(0,0),(1,0),(1,1),(0,1)],3)
        else:
            L=(-HAUT,-.7,.7,HAUT)
            for k in range(3): quad([pt(a,L[k],0),pt(a,L[k+1],0),pt(b,L[k+1],0),pt(b,L[k],0)],[(k/3,0),((k+1)/3,0),((k+1)/3,1),(k/3,1)],0)
            for s in(-1,1): quad([pt(a,s*HAUT,0),pt(a,s*a[2],-a[3]),pt(b,s*b[2],-b[3]),pt(b,s*HAUT,0)],[(0,0),(1,0),(1,1),(0,1)],0,.88)
        for s in(-1,1):
            for x0,x1,h0,h1 in((-.035,.035,RAIL-.05,RAIL),(-.075,.075,.14,.165),(-.012,.012,.16,RAIL-.04)):
                c=s*FILE; quad([pt(a,c+x0,h1),pt(a,c+x1,h1),pt(b,c+x1,h1),pt(b,c+x0,h1)],[(0,0),(.3,0),(.3,1),(0,1)],2,1.15)
                for x in(x0,x1): quad([pt(a,c+x,h1),pt(a,c+x,h0),pt(b,c+x,h0),pt(b,c+x,h1)],[(.4,0),(.8,0),(.8,1),(.4,1)],2)
        for j in range(int(math.ceil(i/TRAV)),int(math.ceil((i+1)/TRAV))):
            if g=='x': continue
            q=rep(j*TRAV); hl,hw,h0,h1=1.7,.13,-.05,.14; quad([pt(q,-hl,h1,-hw),pt(q,hl,h1,-hw),pt(q,hl,h1,hw),pt(q,-hl,h1,hw)],[(0,0),(1,0),(1,.25),(0,.25)],1)
            for e in(-hw,hw): quad([pt(q,-hl,h1,e),pt(q,hl,h1,e),pt(q,hl,h0,e),pt(q,-hl,h0,e)],[(0,.3),(1,.3),(1,.5),(0,.5)],1)
    if not P_: return np.zeros((0,3,3)),np.zeros((0,3,2)),np.zeros(0,np.int64),np.zeros(0)
    return np.array(P_),np.array(U,float),np.array(T,np.int64),np.array(K)
