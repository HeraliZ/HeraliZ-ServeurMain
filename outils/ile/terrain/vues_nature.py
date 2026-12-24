"""14 vues de nature sans tronc devant l'objectif, sur le terrain et la végétation d'aujourd'hui (VEG=vegetation_essai : avec une copie de vegetation.py ; places prises : voies.py plan)."""
import importlib, os, sys; S=os.environ.get('S','atelier'); sys.path[:0]=[S+'/ile/terrain',S+'/ile']
import numpy as np, math, paysage as PA, voies as VO; V=importlib.import_module(os.environ.get('VEG','vegetation'))
q=np.load(S+'/ile/terrain/terrain.npz'); T={k:q[k] for k in q.files}; f_=S+'/ile/terrain/cache/occupe_plan.npz'; T['occupe']=(np.unpackbits(np.load(f_)['pris']).reshape(4096,4096) if os.path.exists(f_) else (VO.lire()>0)).astype(np.uint8)
D=V.disposer(T); F=V.formes(); A=D[D[:,4]==0]; P=A[:,:2]-2048; H=T['h']+T['n']/8.0; E=T['eau']; rg=np.random.default_rng(5)
fam={k:set(i+t for i in v for t in range(F['quarts'][i])) for k,v in F['idx'].items()}
def dense(noms,evite=()):
    B=A[np.isin(A[:,2],[i for n in noms for i in fam[n]])]; d=np.zeros((512,512)); np.add.at(d,(B[:,1]>>3,B[:,0]>>3),1)
    from scipy import ndimage as nd
    e=nd.uniform_filter(d,7)
    for x,z in evite: e[max(0,(z+2048)//8-40):(z+2048)//8+40,max(0,(x+2048)//8-40):(x+2048)//8+40]=0
    i,j=np.unravel_index(e.argmax(),e.shape); return j*8+4-2048,i*8+4-2048
def h(x,z): return float(H[min(4095,max(0,int(z)+2048)),min(4095,max(0,int(x)+2048))])
def eau(x,z): return E[min(4095,max(0,int(z)+2048)),min(4095,max(0,int(x)+2048))]>-90
def chercher(x,z,r,la=None,cible=None,eaux=0,montee=2.2):
    best=None
    for _ in range(700):
        a,b=x+rg.uniform(-r,r),z+rg.uniform(-r,r)
        if eau(a,b) or T['occupe'][int(b)+2048,int(a)+2048]: continue
        d=np.hypot(P[:,0]-a,P[:,1]-b)
        if d.min()<3.4: continue
        pr=P[d<70]
        for l in ([la] if la is not None else [math.degrees(math.atan2(-(cible[0]-a),cible[1]-b))%360] if cible else rg.uniform(0,360,6)):
            t=math.radians(l); vx,vz=-math.sin(t),math.cos(t); u=(pr[:,0]-a)*vx+(pr[:,1]-b)*vz; w=np.abs((pr[:,0]-a)*vz-(pr[:,1]-b)*vx); libre=13 if cible is None else 24
            if ((u>0)&(u<libre)&(w<3.0)).any(): continue
            k=[h(a+vx*s,b+vz*s)-h(a,b) for s in (3,6,10,16,28)]
            if max(k[:3])>montee: continue
            n=min(((u>10)&(u<50)&(w<u*0.7)).sum(),16)+eaux*sum(eau(a+vx*s,b+vz*s) for s in (6,10,15,22,30))-0.4*abs(k[3])
            if best is None or n>best[0]: best=(float(n),a,b,l)
    return best
V_=[]
def ajouter(nom,b,oeil,ta):
    if b is None: print('rien pour',nom); return
    V_.append([nom,round(float(b[1]),1),oeil,round(float(b[2]),1),int(b[3]),ta]); print(V_[-1],round(b[0],1))
ajouter('foret_sapins',chercher(*dense(['sapin']),24),'+1.7',-6); ajouter('foret_chenes',chercher(*dense(['chene','hetre']),24),'+1.7',-6); ajouter('foret_bouleaux',chercher(*dense(['bouleau']),24),'+1.7',-6); ajouter('foret_pins',chercher(*dense(['pin']),24),'+1.7',-6)
ajouter('sapins_enneiges',chercher(*dense(['sapin_neige']),24),'+1.7',-4); ajouter('arbres_morts',chercher(*dense(['mort','brule']),24),'+1.7',-4); ajouter('ruisseau_source',chercher(-13,-379,20,eaux=3),'+3',8); ajouter('desert_canyon',chercher(1357,-338,14,la=352),'+4',2)
ajouter('palmiers_oasis',chercher(1108,-164,24,eaux=3),'+1.7',-2); ajouter('falaise_chateau',chercher(-985,1235,18,la=90),'+3',-4); ajouter('sommet',chercher(-420,-560,14,la=0),'+2',8)
b=None                                                               # un tronc couché vu de côté, la forêt derrière
for x,z,f,_,_ in D[D[:,4]>=4][::3]:
    c=F['b'][F['deb'][f]:F['deb'][f+1]]; cx,cz=x-2048+c[:,0].mean()+.5,z-2048+c[:,2].mean()+.5; long_=0 if np.ptp(c[:,0])>np.ptp(c[:,2]) else 1
    for _ in range(12):
        a=rg.uniform(0,6.28); d=rg.uniform(5.5,7.5); vx,vz=math.cos(a),math.sin(a); p,q=cx+vx*d,cz+vz*d
        if abs((vx,vz)[long_])>.55 or eau(p,q) or T['occupe'][int(q)+2048,int(p)+2048] or abs(h(p,q)-h(cx,cz))>.8: continue
        e=np.hypot(P[:,0]-p,P[:,1]-q); r=P[e<45]; u=-(r[:,0]-p)*vx-(r[:,1]-q)*vz; w=np.abs((r[:,0]-p)*vz-(r[:,1]-q)*vx)
        if e.min()<2.8 or ((u>0)&(u<d+3)&(w<2.4)).any(): continue
        n=min(int(((u>d+3)&(w<u*.7)).sum()),18)
        if b is None or n>b[0]: b=(float(n),p,q,math.degrees(math.atan2(vx,-vz))%360)
ajouter('tronc_couche',b,'+1.7',9)
G={'arche':[],'iceberg':[],'aiguille':[]}
for x,z,y,f in PA.places(T):
    R=int(np.abs(f[:,[0,2]]).max()); g='arche' if y>62 else 'iceberg' if (f[:,3]==PA.B.ID('packed_ice')).any() else 'aiguille'
    if R<8 or len(G[g])>4: continue
    for k in range(10):
        a=rg.uniform(0,6.28); d=R+rg.uniform(18,40); b=chercher(x+math.cos(a)*d,z+math.sin(a)*d,8,cible=(x,z),montee=1.0)
        if b and all(h(b[1]+(x-b[1])*t,b[2]+(z-b[2])*t)<h(b[1],b[2])+1.0 for t in np.linspace(.05,.7,12)): G[g].append(b); break
for g,l in G.items(): ajouter(g,max(l,key=lambda t:t[0]) if l else None,'+1.7',-3 if g!='iceberg' else 0)
open(S+'/ile/villes/nature_vues.py','w').write('"""Vues de la nature pour les photos du vrai jeu (aucune voie, aucun bâtiment ici)."""\nID = "nature_vues"\nVOIES, POSES = [], []\nVUES = [\n'+''.join('    %s,\n'%str(v).replace("'",'"') for v in V_)+']\n')
exec(open(S+'/ile/villes/nature_vues.py').read()); print(len(VUES),'vues, fichier relu'); print('<<<'); print(open(S+'/ile/villes/nature_vues.py').read()); print('>>>')
