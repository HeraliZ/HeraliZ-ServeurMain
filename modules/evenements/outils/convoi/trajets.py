"""Trajets du convoi : chemins sur le réseau de chaussées, file de droite, écartés des épaves (programmation dynamique sur le décalage en travers)."""
import json,sys; import numpy as np
from graphe import *; from obstacles import passe,nom,CH,Y0
from scipy.ndimage import gaussian_filter1d as G
PETIT=np.array([bool(re_) for re_ in [(n.split(':')[-1] in ('jonchee','plaque_egout','grille_egout','voie_pleine','table_renversee','sacs_sable','rail_voie','plaque_acier') or n.split(':')[-1].startswith(('t1_sac','t1_tas','t1_carton','t1_palette','t1_pneu','t1_pousse','t1_poub'))) or 'couche_' in n for n in nom]])
def bloque(x,z,y):
    """Bloc qui gêne un véhicule à cette place (y : dessus de la chaussée)."""
    xi=np.floor(x).astype(int); zi=np.floor(z).astype(int); y0=np.floor(y+.45).astype(int)-Y0; out=np.zeros(x.shape,bool); k=(xi>>4)*100000+(zi>>4)
    for u in np.unique(k):
        m=k==u; c=CH.get('%d_%d'%(xi[m][0]>>4,zi[m][0]>>4))
        if c is None: out[m]=True; continue
        for d in range(4):
            b=c[np.clip(y0[m]+d,0,95),zi[m]&15,xi[m]&15]; out[m]|=~(passe[b]|(PETIT[b] if d==0 else False))
    return out
def tracer(ids):
    P=N[ids].copy(); L=LA[ids].copy()
    # retours en arrière aux raccords (la chaussée voisine est rejointe un peu trop loin) : retirés
    g=np.ones(len(P),bool); ch=True
    while ch:
        ch=False; I=np.where(g)[0]; v=np.diff(P[I][:,[0,2]],axis=0); l=np.linalg.norm(v,axis=1); c_=(v[1:]*v[:-1]).sum(1)/np.maximum(l[1:]*l[:-1],1e-6)
        k=np.where((c_<.2)|(l[1:]<.3))[0]
        if len(k): g[I[k[0]+1]]=False; ch=True
    P,L=P[g],L[g]
    # double les points confondus aux raccords, puis un point par mètre
    d=np.concatenate([[0],np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,2])))]); ok=np.concatenate([[True],np.diff(d)>.3]); P,L,d=P[ok],L[ok],d[ok]; n=int(d[-1])+1; s=np.linspace(0,d[-1],n)
    C=np.stack([np.interp(s,d,P[:,i]) for i in range(3)],1); L=np.interp(s,d,L); C[:,1]=G(C[:,1],2.0,mode='nearest'); B0=C[:,[0,2]].copy()
    fin=np.stack([G(B0[:,0],2.0,mode='nearest'),G(B0[:,1],2.0,mode='nearest')],1); large=np.stack([G(B0[:,0],6.5,mode='nearest'),G(B0[:,1],6.5,mode='nearest')],1)
    t0=np.gradient(fin,axis=0); a0=np.unwrap(np.arctan2(t0[:,1],t0[:,0])); vire=np.abs(G(np.gradient(a0),1.5)); w0=np.clip((np.maximum.reduce([np.roll(vire,k) for k in range(-9,10)])-.05)/.06,0,1); w0=G(w0,4)[:,None]      # virage serré (carrefour) : arrondi large
    C[:,[0,2]]=fin*(1-w0)+large*w0
    T=np.gradient(C[:,[0,2]],axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; D=np.stack([-T[:,1],T[:,0]],1)          # droite du sens de marche : (-tz, tx)
    O=np.arange(-3.5,3.51,.25); m=len(O); bl=np.zeros((n,m),bool)
    for j,o in enumerate(O):
        for e in (-1.34,-.9,-.45,0,.45,.9,1.34):
            q=C[:,[0,2]]+D*(o+e); bl[:,j]|=bloque(q[:,0],q[:,1],C[:,1])
    B=bl.copy()
    for k in range(1,4): B[k:]|=bl[:-k]; B[:-k]|=bl[k:]                         # longueur du véhicule
    lim=L/2-1.40; voulu=np.minimum(np.where(L>8,2.1,1.55),lim)
    c=np.abs(O[None]-voulu[:,None])*1.0+np.where(np.abs(O[None])>lim[:,None]+.3,400,0)+B*300.
    cout=c[0].copy(); pred=np.zeros((n,m),int)
    for i in range(1,n):
        k=np.stack([np.full(m,np.inf) if a<0 else 0*cout for a in [0]]); best=np.full(m,np.inf); bi=np.zeros(m,int)
        for dj in (-1,0,1):
            j=np.arange(m)+dj; g=(j>=0)&(j<m); v=np.where(g,cout[np.clip(j,0,m-1)],np.inf)+abs(dj)*1.6; r=v<best; best[r]=v[r]; bi[r]=j[r]
        cout=best+c[i]; pred[i]=bi
    j=int(np.argmin(cout)); J=[j]
    for i in range(n-1,0,-1): j=pred[i][j]; J.append(j)
    o=G(O[np.array(J[::-1])],4.0,mode='nearest'); q=C[:,[0,2]]+D*o[:,None]; J=np.array(J[::-1]); mal=bl[np.arange(n),J]
    X=np.stack([q[:,0],C[:,1],q[:,1]],1); X[:,0]=G(X[:,0],1.5,mode='nearest'); X[:,2]=G(X[:,2],1.5,mode='nearest')
    d=np.concatenate([[0],np.cumsum(np.hypot(np.diff(X[:,0]),np.diff(X[:,2])))]); t=np.gradient(X[:,[0,2]],axis=0); a=np.unwrap(np.arctan2(t[:,1],t[:,0])); kap=np.abs(G(np.gradient(a,d),2)); return X,d,mal,kap,C,L,o,J
V={p['zone']:[] for p in RES['portes']}
for p in RES['portes']: V[p['zone']].append((p['x'],p['z'],p['route']))
PTS={'sentinelle':(903,-561),'aerodrome_e':(377,-858),'aerodrome_o':(-258,-963),'belcourt':(-611,-963),'silo':(-1290,-745),'marbois':(-1378,0),'port':(-1165,581),'port_s':(-1170,789),'valmont':(-906,836),'phare':(-1364,1524),'tcherno_n':(-252,1176),'tcherno_o':(-631,1573),'gaz':(436,1156),'gaz_e':(723,1363),'radio':(975,1415),'mirage':(1051,316),'carriere':(631,614),'barrage_e':(515,-89),'barrage_o':(380,-81),'mine':(-1052,82),'vertigny':(575,429),'casse':(295,892),'clairval':(-45,544)}
if __name__=='__main__':
    L={k:proche(*v) for k,v in PTS.items()}; print({k:(round(float(N[i][0])),round(float(N[i][2]))) for k,i in L.items()})
    for a,b in [l.split('-') for l in sys.argv[1:]]:
        c=chemin(L[a],L[b])
        if not c: print(a,b,'AUCUN'); continue
        X,d,mal,kap,C,La,o,J=tracer(c[0]); w=np.where(mal)[0]; g=np.split(w,np.where(np.diff(w)>3)[0]+1) if len(w) else []
        print(a,b,round(d[-1]),'m, gene',int(mal.sum()),'rayon min',round(1/max(kap.max(),1e-6),1),'pente',round(float(np.abs(np.gradient(X[:,1],d)).max()),2),flush=True)
        for q in g:
            i=q[len(q)//2]; T=X[min(i+1,len(X)-1)]-X[i-1]; T/=np.hypot(T[0],T[2]); s=set()
            for e in (-1.34,-.9,-.45,0,.45,.9,1.34):
                x,z=X[i,0]-T[2]*e,X[i,2]+T[0]*e; y0=int(np.floor(X[i,1]+.45))-Y0; cc=CH['%d_%d'%(int(np.floor(x))>>4,int(np.floor(z))>>4)][:,int(np.floor(z))&15,int(np.floor(x))&15]
                for h in range(4):
                    if not passe[cc[y0+h]] and not (h==0 and PETIT[cc[y0+h]]): s.add((h,str(nom[cc[y0+h]]).split(':')[1]))
            print('   ',int(i),len(q),[int(v) for v in X[i]],'decalage',round(float(o[i]),1),sorted(s)[:6])
        k=np.where(kap>1/7.)[0]; print('    virages serres :',[(int(q[0]),len(q),round(float(1/kap[q].max()),1),[int(v) for v in X[q[0],[0,2]]]) for q in (np.split(k,np.where(np.diff(k)>3)[0]+1) if len(k) else [])])
