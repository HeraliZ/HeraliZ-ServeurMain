"""Essai de conduite : cinq tronçons de route, avec la ligne que suivrait un conducteur (voie de droite, et là où la chicane d'un barrage est ouverte), relevée dans les vrais blocs de l'île.

  python routes/faire_conduite.py <dossier qui contient region/> [--sortie ci_conduite.json] [--traces tronçons.json]

--sortie : le script du vrai joueur (outils/capture/scripts/ci_conduite.json) ; --traces : les mêmes lignes, pour l'essai sur un serveur sans joueur."""
import json,math,re,sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
ICI=Path(__file__).resolve().parent; ILE=ICI.parent
sys.path[:0]=[str(ICI),str(ILE),str(ILE/'villes')]
import os
for d in (os.environ.get('HERALIZ_DEPOT'),'/home/user/HeraliZ-ServeurMain',str(ILE.parent.parent)):
    if d and (Path(d)/'outils/carte_monde.py').exists(): sys.path.append(d+'/outils'); break
import carte_monde as cm
from controles import VraisBlocs,PASSE,SOL_AUTO,ROUTE
from voirie import GENRES
BAS=re.compile(r':(?:couche_.*|.*(?:_slab|_dalle|_stairs|_escalier))$')
def routes(nom): return [q for q in json.loads((ICI/'reseau.json').read_text(encoding='utf-8'))['routes'] if q['nom']==nom]
def rue(ville,nom): return next(q for q in json.loads((ILE/'villes'/('_%s.json'%ville)).read_text(encoding='utf-8'))['voies'] if q.get('nom')==nom)
def bout(P,a,b):
    """La part de la ligne P entre ses points les plus proches de a et de b (dans ce sens)."""
    P=np.asarray(P,float)[:,:2]; d=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(P,axis=0).T))]); s=np.arange(0,d[-1],1.); Q=np.stack([np.interp(s,d,P[:,0]),np.interp(s,d,P[:,1])],1)
    i,j=[int(np.hypot(*(Q-c).T).argmin()) for c in (a,b)]
    return Q[i:j+1] if j>=i else Q[j:i+1][::-1]
def ligne(monde,Q,W,cote=1.75,demi=1.35,y0=None):
    """Le chemin d'une voiture le long de l'axe Q : décalage à droite souhaité (cote), demi-largeur libre voulue (demi). Rend points (x, y du sol, z) et place libre à gauche et à droite."""
    n=len(Q); t=nd.uniform_filter1d(np.gradient(Q,axis=0),5,axis=0,mode='nearest'); t/=np.maximum(1e-6,np.hypot(*t.T))[:,None]; N=np.stack([-t[:,1],t[:,0]],1); w=np.arange(-W,W+.01,.5)
    bloc=VraisBlocs(cm,monde).charger({(int(a)+i,int(b)+j) for a,b in np.floor(Q)//16 for i in(-1,0,1) for j in(-1,0,1)},40,240)
    if not bloc.c: raise SystemExit('ces régions ne sont pas dans %s'%monde)
    H=np.full((n,len(w)),np.nan); F=np.zeros((n,len(w)),bool); y=y0
    def sol(x,z,y):
        """Dessus de la case de sol la plus proche de y dans cette colonne, avec de quoi passer au-dessus."""
        mieux=None
        for k in sorted(range(int(y)-5,int(y)+6),key=lambda k:abs(k-y)):
            a=bloc(x,k,z)
            if PASSE.search(a) and not BAS.search(a): continue
            u,v=bloc(x,k+1,z),bloc(x,k+2,z)
            if (PASSE.search(u) or BAS.search(u) and ':couche_' in u) and PASSE.search(v): mieux=k+(1 if ':couche_' in u else 0); break
        return mieux
    for i,(a,b) in enumerate(Q):
        if y is None: y=next((k for k in range(239,45,-1) if ROUTE.search(bloc(math.floor(a),k,math.floor(b)))),70)
        for j,q in enumerate(w):
            k=sol(math.floor(a+N[i,0]*q),math.floor(b+N[i,1]*q),y)
            if k is not None: H[i,j]=k; F[i,j]=True
        c=H[i,len(w)//2-2:len(w)//2+3]; c=c[~np.isnan(c)]
        if len(c): y=float(np.median(c))
        F[i]&=np.abs(np.nan_to_num(H[i],nan=99)-y)<=1.2
    r=int(round(demi*2)); L=nd.binary_erosion(F,np.ones((3,2*r+1),bool),border_value=0)   # place de la voiture
    cout=np.where(L,0,60.)+.05*(w-cote)**2+np.where(np.abs(w)>W-1.2,3,0); C=cout.copy(); de=np.zeros_like(C,int)
    for i in range(1,n):
        for j in range(len(w)):
            k0,k1=max(0,j-1),min(len(w),j+2); v=C[i-1,k0:k1]+np.abs(np.arange(k0,k1)-j)*1.5; k=int(v.argmin()); C[i,j]+=v[k]; de[i,j]=k0+k
    j=int(C[-1].argmin()); ch=[j]
    for i in range(n-1,0,-1): j=de[i,j]; ch.append(j)
    ch=np.array(ch[::-1]); fermes=int((~L[np.arange(n),ch]).sum()); d=nd.gaussian_filter1d(w[ch],3.,mode='nearest'); X=Q+N*d[:,None]
    haut=[next((float(H[i,k]) for k in sorted(range(len(w)),key=lambda k:abs(w[k]-d[i])) if not np.isnan(H[i,k])),y) for i in range(n)]
    return X,haut,W+d,W-d,fermes
def troncons(monde):
    N1=routes('N1')[0]['points']; D4=max(routes('D4'),key=lambda q:len(q['points']))['points']; D7=routes('D7')[0]['points']; G2=[q['points'] for q in routes('G2')]
    vh,vb=rue('valmont','rue_haute')['points'],rue('valmont','rue_basse')['points']
    g=np.concatenate([bout(G2[1],G2[1][0][:2],G2[1][-1][:2]),bout(G2[2],G2[2][0][:2],G2[2][-1][:2])[1:]])
    a,b=np.asarray(vh,float)[:,:2],np.asarray(vb,float)[:,:2]
    def l(q): k=GENRES[q]; return k['ch']+k['acc']
    return [('N1_plaine','N1 en plaine, barrage compris',bout(N1,N1[0][:2],(-3,630)),l('nationale'),1.75,'hiace',50),
            ('D4_lacets','D4, montée et lacets',bout(D4,(-1010,-640),D4[-1][:2]),l('departementale'),1.5,'atv_mrzr4',55),
            ('D7_pont_prison','D7, pont de la prison et ses barrages',bout(D7,D7[0][:2],D7[-1][:2]),l('departementale'),1.5,'hiace',55),
            ('Valmont','rues en pente de Valmont, montée puis descente',np.concatenate([bout(vh,a[0]+(0,-6),a[-1]),bout(vb[::-1],b[-1],b[0])[2:]]),2.,0.,'motorcycle',45),
            ('G2_neige','piste de neige puis pont de glace',g,l('neige'),1.25,'atv_mrzr4',50)]
if __name__=='__main__':
    monde=Path(sys.argv[1]); T=[]
    for cle,nom,Q,W,cote,veh,s in troncons(monde):
        X,h,g,d,f=ligne(monde,Q,W,cote,.6 if veh=='motorcycle' else 1.35); k=np.r_[0:len(X):3,len(X)-1]
        print('%-16s %4d blocs, %d à %d de haut, décalage %+.1f à %+.1f, %d blocs serrés'%(cle,len(X),min(h),max(h),float((g-W).min()),float((g-W).max()),f))
        T.append(dict(cle=cle,nom=nom,vehicule=veh,secondes=s,points=[[round(float(X[i,0]),2),round(float(h[i]),2),round(float(X[i,1]),2),round(float(g[i]),1),round(float(d[i]),1)] for i in k]))
    a=sys.argv[1:]
    if '--traces' in a: Path(a[a.index('--traces')+1]).write_text(json.dumps(T,ensure_ascii=False))
