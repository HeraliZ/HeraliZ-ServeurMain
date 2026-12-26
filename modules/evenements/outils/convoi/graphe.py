"""Réseau de chaussées de l'île (tracé lisse que les joueurs voient) en graphe : un nœud tous les deux mètres."""
import json,math,heapq
import numpy as np
R=str(__import__('pathlib').Path(__file__).resolve().parents[4])+'/'
F=json.load(open(R+'modules/monde/src/client/resources/assets/heralisz_utils/routes/ile.json')); RES=json.load(open(R+'outils/ile/routes/reseau.json'))
def pts(b):
    p=np.array(b['p'],float).reshape(-1,3).cumsum(0)/100; q=np.array(b['q'],float).reshape(-1,3)/100 if 'q' in b else np.zeros((len(p),3)); return p,q
N=[];LA=[];Q=[];E={}
def rel(a,b,c): E.setdefault(a,[]).append((b,c)); E.setdefault(b,[]).append((a,c))
bouts=[]
for bi,b in enumerate(F['bandes']):
    if b['t']!='c': continue
    p,q=pts(b); s=np.concatenate([[0],np.cumsum(np.hypot(np.diff(p[:,0]),np.diff(p[:,2])))]); n=max(2,int(round(s[-1]/2))+1); t=np.linspace(0,s[-1],n); d=len(N)
    for k in range(n): N.append([np.interp(t[k],s,p[:,i]) for i in range(3)]); Q.append([np.interp(t[k],s,q[:,i]) for i in range(2)]); LA.append(b['l']/100)
    for k in range(n-1): rel(d+k,d+k+1,s[-1]/(n-1))
    bouts+=[(d,d,d+n),(d+n-1,d,d+n)]
N=np.array(N); LA=np.array(LA); Q=np.array(Q)
for i,a,b in bouts:   # chaque bout de bande rejoint les autres chaussées à moins de 16 m
    d=np.hypot(N[:,0]-N[i,0],N[:,2]-N[i,2])+3*np.abs(N[:,1]-N[i,1]); d[a:b]=99
    vus=set()
    for j in np.argsort(d)[:12]:
        if d[j]>16: break
        k=next(z for z,(q,u,v) in enumerate(bouts) if u<=j<v)//2
        if k in vus: continue
        vus.add(k); rel(i,int(j),float(d[j])*1.15+.5)
def proche(x,z): return int(np.argmin(np.hypot(N[:,0]-x,N[:,2]-z)))
def chemin(a,b,interdit=()):
    D={a:0};P={};T=[(0,a)]
    while T:
        d,i=heapq.heappop(T)
        if i==b: break
        if d>D[i]: continue
        for j,c in E.get(i,()):
            if j in interdit: continue
            e=d+c
            if e<D.get(j,1e9): D[j]=e;P[j]=i;heapq.heappush(T,(e,j))
    if b not in P: return None
    o=[b]
    while o[-1]!=a: o.append(P[o[-1]])
    return o[::-1],D[b]
if __name__=='__main__':
    print(len(N)); V={p['zone']:(p['x'],p['z']) for p in RES['portes']}
    L={k:proche(*v) for k,v in V.items()}; L['sentinelle_in']=proche(1010,-575); base=L['sentinelle_in']
    for k in ('aerodrome','belcourt','silo','marbois','port','valmont','clairval','vertigny','mirage','radio','gaz','tcherno','phare','prison','barrage_e','barrage_o','mine','casse','carriere'):
        c=chemin(base,L[k]); print(k,c and round(c[1]))
