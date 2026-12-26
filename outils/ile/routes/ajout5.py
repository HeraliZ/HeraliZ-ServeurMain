"""Valmont : gare décalée à l'est de la rivière (quai court), la voie sort de Bellerive en deux courbes et franchit la rivière sur un pont, à l'ouest de la gare."""
from completer import *
from rail import *
r,d=relire(); v=r.v; X,Z=-660.0,1026.25; DE=56; R=(604-429)/2; A=np.array([-429.0,1205.75]); B=np.array([X+DE,Z])
i0=int(np.argmin(np.hypot(*(v.P-A).T))); i1=int(np.argmin(np.hypot(*(v.P-[-880.0,1010.25]).T)))
a=np.linspace(np.pi/2,np.pi,60); c1=np.array([A[0],A[1]-R]); p1=np.stack([c1[0]+R*np.cos(a),c1[1]+R*np.sin(a)],1); c2=np.array([B[0],B[1]+R]); a=np.linspace(0,-np.pi/2,60); p2=np.stack([c2[0]+R*np.cos(a),c2[1]+R*np.sin(a)],1)
u=np.linspace(0,1,60)[1:-1,None]; q=np.array([X-DE-4,Z]); e=v.P[i1]; s_=u*u*(3-2*u); c3=np.concatenate([q[0]+(e[0]-q[0])*u,q[1]+(e[1]-q[1])*s_],1)
C=reechantillonner(np.concatenate([[A+[30,0],A],p1,p2,[[X,Z],q],c3,[e]]),1.0); w=nd.gaussian_filter1d(C,6,axis=0,mode='nearest'); f=np.clip(np.minimum(np.arange(len(C)),np.arange(len(C))[::-1])/12,0,1)[:,None]; C=C*(1-f)+w*f
m=(np.abs(C[:,0]-X)<=DE+2)&(np.abs(C[:,1]-Z)<4); C[m,1]=Z
P=np.concatenate([v.P[:i0-30],C[1:-1],v.P[i1:]]) if i0<i1 else None; assert P is not None
P=reechantillonner(np.concatenate([P,P[:1]]),1.0)[:-1]; v.P=P; v.n=len(P); v.axe=Axe(P,1.0,True); v.R=rayons(P,1.0,10.0,True); v.G=np.full(v.n,'p')
for g in v.gares:
    if g.nom=='Valmont': g.x,g.z,g.yquai,g.demi=X,Z,83,DE
    g.i=int(np.argmin(np.hypot(*(P-[g.x,g.z]).T)))
sol=r.sol; mer=sol.masque(sol.mer,P); riv=sol.masque(sol.riv,P); e=sol.eau.astype(np.float32)+1; ye=np.where(mer|riv,sol.masque(e,P),63.0); v.poser(sol.lire(P,8),(mer|riv,np.maximum(ye,63.0)),pente=.042,tirant=4.0)
print('longueur',v.n,'rayon mini',round(float(v.R.min())),'pente',round(float(np.abs(np.diff(v.h)).max()),3)); 
for g in v.gares: print(g.nom,(g.x,g.z),'quai',g.yquai,'voie+1.44',round(float(v.h[g.i]+1.44),2),'sol',round(float(v.solv[g.i]),1),'bouts',[round(float(v.h[(g.i+k)%v.n]+1.44),2) for k in(-g.demi+2,g.demi-2)])
print('ponts',[(L,tuple(int(q) for q in v.P[(a+L//2)%v.n])) for a,L in v.troncons('T')]); print('tunnels',[(L,tuple(int(q) for q in v.P[(a+L//2)%v.n])) for a,L in v.troncons('P')])
r.finir(); r.controle(); ecrire(r,ICI/'reseau.json'); image(r,ICI/'planches/reseau.jpg')
