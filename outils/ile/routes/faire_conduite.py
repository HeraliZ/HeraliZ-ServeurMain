"""Essai de conduite : cinq tronçons de route, avec la ligne que suivrait un conducteur (voie de droite, et là où la chicane d'un barrage est ouverte), relevée dans les vrais blocs de l'île.
Hauteurs h : rang de la case de sol (le bloc, ou la couche posée dessus) ; le dessus est entre h + 1/8 et h + 1.

  python routes/faire_conduite.py <dossier qui contient region/> [--sortie ci_conduite.json] [--manoeuvres ci_conduite_manoeuvres.json] [--traces tronçons.json]

--sortie : le script du vrai joueur (outils/capture/scripts/ci_conduite.json) ; --traces : les mêmes lignes, pour l'essai sur un serveur sans joueur."""
import json,math,os,re,sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
ICI=Path(__file__).resolve().parent; ILE=ICI.parent
sys.path[:0]=[str(ICI),str(ILE),str(ILE/'villes')]
for d in [Path(os.environ[k])/'outils' for k in('HERALIZ_DEPOT',) if k in os.environ]+[ILE/'outils',ILE.parent]:       # dépôt, atelier, ou outils/ile dans le dépôt
    if (d/'carte_monde.py').exists(): sys.path.append(str(d)); break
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
def ligne(monde,Q,W,cote=1.75,demi=1.2,y0=None):
    """Le chemin d'une voiture le long de l'axe Q : décalage à droite souhaité (cote), demi-largeur libre voulue (demi). Rend points (x, y du sol, z), place à gauche et à droite jusqu'au bord de la route, et les endroits étroits, à prendre au pas."""
    n=len(Q); t=nd.uniform_filter1d(np.gradient(Q,axis=0),5,axis=0,mode='nearest'); t/=np.maximum(1e-6,np.hypot(*t.T))[:,None]; N=np.stack([-t[:,1],t[:,0]],1); w=np.arange(-W,W+.01,.25)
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
            if k is not None: H[i,j]=k; F[i,j]=k<=y and bool(SOL_AUTO.search(bloc(math.floor(a+N[i,0]*q),k,math.floor(b+N[i,1]*q)))) or ':couche_' in bloc(math.floor(a+N[i,0]*q),k,math.floor(b+N[i,1]*q))
        c=H[i,len(w)//2-4:len(w)//2+5]; c=c[~np.isnan(c)]
        if len(c): y=float(np.median(c))
        F[i]&=np.abs(np.nan_to_num(H[i],nan=99)-y)<=1.2
    r=int(round(demi*4)); L=nd.binary_erosion(F,np.ones((3,2*r+1),bool),border_value=1)   # place de la voiture
    large=nd.binary_erosion(F,np.ones((3,2*r+5),bool),border_value=1)                      # avec un demi-bloc de plus de chaque côté : on y passe sans ralentir
    vire=np.degrees(np.gradient(np.unwrap(np.arctan2(t[:,1],t[:,0])))); vire=nd.gaussian_filter1d(vire,4,mode='nearest')     # degrés par bloc, positif : à droite
    cote=nd.gaussian_filter1d(np.where(nd.maximum_filter1d(vire,15)>3.5,-1.2,cote),5,mode='nearest')                          # lacet à droite : on le prend large
    cout=np.where(L,0,60.)+.05*(w-cote[:,None])**2+np.where(np.abs(w)>W-1.2,3,0); C=cout.copy(); de=np.zeros_like(C,int)
    for i in range(1,n):
        for j in range(len(w)):
            k0,k1=max(0,j-2),min(len(w),j+3); v=C[i-1,k0:k1]+np.abs(np.arange(k0,k1)-j)*.7; k=int(v.argmin()); C[i,j]+=v[k]; de[i,j]=k0+k
    j=int(C[-1].argmin()); ch=[j]
    for i in range(n-1,0,-1): j=de[i,j]; ch.append(j)
    ch=np.array(ch[::-1]); fermes=int((~L[np.arange(n),ch]).sum()); d=nd.gaussian_filter1d(w[ch],3.,mode='nearest'); X=Q+N*d[:,None]
    haut=[next((float(H[i,k]) for k in sorted(range(len(w)),key=lambda k:abs(w[k]-d[i])) if not np.isnan(H[i,k])),y) for i in range(n)]
    etroit=~large[np.arange(n),ch]&(np.abs(w[ch])<W-1.2); etroit=nd.binary_dilation(etroit,iterations=5)|(np.abs(np.gradient(d))>.12)
    return X,haut,W+d,W-d,fermes,etroit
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
NOMS={'hiace':'fourgon','atv_mrzr4':'buggy','motorcycle':'moto','dump_truck':'camion'}
TYPES=('hiace','wheeled_vehicle','motorcycle','dump_truck')            # types d'entité (le buggy est le « wheeled_vehicle » du moteur)
PASSER='rg flag __global__ -w dayz_map passthrough %s'
DEBUT=[{'attendre':60},{'fermer':True},{'attendre':20},{'console':'cycle pause'},{'cacher_hud':False},{'console':'effect give @j minecraft:resistance 3600 4 true'}]
def cap(a,b): return round(math.degrees(math.atan2(-(b[0]-a[0]),b[1]-a[1])),1)
def aller(x,y,z,lacet,tangage=20):
    """Le joueur vole jusqu'à l'endroit et attend que la carte arrive."""
    tp='execute in minecraft:overworld run tp @j %.2f %.2f %.2f %.1f %.1f'%(x,y,z,lacet,tangage)
    return [{'console':'gamemode spectator @j'},{'console':tp},{'attendre':220},{'console':'cycle heure 12:00'},{'console':'weather clear 100000'},{'console':tp},{'attendre':60}]
def poser(P,h,veh,lacet,plein=12.5,protege=False):
    """Pose une voiture neuve sur la route, quatre blocs devant le joueur (cinq dans une descente : hors de portée, rien n'était posé), qui y met un jerrican (12,5 % : dix minutes de route) ; il est ensuite en survie, comme en vrai. « plein » 0 : dit au moins si la voiture est bien là. protege : la protection de l'île, qui refuse à un joueur de poser un véhicule, est levée le temps de la pose."""
    b=[math.floor(P[4][0]),int(h[4]),math.floor(P[4][1])]
    return [{'console':'kill @e[type=ywzj_vehicle:%s]'%t} for t in TYPES]+[{'console':'gamemode creative @j'},{'attendre':40},{'console':'clear @j'},{'console':'vehicules donner @j %s'%NOMS[veh]},{'attendre':30},{'case':0},{'regard':[lacet,30]},{'attendre':10},
            ]+[{'console':PASSER%'allow'},{'attendre':6}]*protege+[{'bloc':b},{'attendre':40}]+[{'console':PASSER%'deny'}]*protege+[{'console':'clear @j'},{'console':'gamemode survival @j'},{'attendre':20}]+([{'plein':plein,'vehicule':NOMS[veh],'cote':'gauche'},{'attendre':10}])
def monter(veh,cote='gauche',**k): return [dict({'monter':NOMS[veh],'cote':cote},**k),{'attendre':20}]
def script(T,garees):
    e=list(DEBUT)
    for t,(X,h) in T:
        l=cap(X[5],X[9]); e+=aller(X[0][0],h[0]+1.1,X[0][1],l)+poser(X,h,t['vehicule'],l)
        e+=monter(t['vehicule'])+[{'conduire':t['cle'],'titre':t['nom'],'points':t['points'],'secondes':t['secondes'],'vitesse':58,'photos':[[8,0,14],[16,75,6],[26,0,12],[36,-75,6]]},{'attendre':20}]
    for nom,X,h,veh in garees:                                           # à l'arrêt dans une pente : les roues vues de près, de côté
        l=cap(X[5],X[9]); e+=aller(X[0][0],h[0]+1.1,X[0][1],l)+poser(X,h,veh,l,0)+[{'attendre':40},{'console':'gamemode spectator @j'},{'cacher_hud':True}]
        for k,(cote,recul) in enumerate(((5.2,0),(-5.2,0),(3.4,-5.5))):
            t=np.array(X[7])-X[3]; t/=np.hypot(*t); N=np.array([-t[1],t[0]]); p=np.array(X[4])+N*cote+t*recul; c=cap(p,X[4])
            e+=[{'console':'execute in minecraft:overworld run tp @j %.2f %.2f %.2f %.1f 6'%(p[0],h[4]-.1,p[1],c)},{'attendre':50},{'capture':'garee_%s_%d'%(nom,k+1)}]
        e.append({'cacher_hud':False})
    return {'_lisez_moi':['Un vrai joueur au volant sur cinq routes de l\'île (24/12) : il pose sa voiture, monte, suit la route avec les vraies touches, 45 à 55 secondes par tronçon. Une ligne « conduite » par seconde (position, vitesse, hauteur des roues au-dessus de la route que l\'on voit, secousses), un BILAN par tronçon, un tableau à la fin.',
        'RATÉ : pas d\'essence, pas au volant, bloqué plus de 3 secondes, ou sorti de la route ; la partie est alors comptée en échec. Refait par outils/ile/routes/faire_conduite.py d\'après les vrais blocs de la carte : à relancer quand une de ces routes change.'],
        'options':{'vue':7,'largeur':1280,'carte':'carte-ile'},'depart':120,'etapes':e+[{'attendre':20},{'fin':True}]}
def manoeuvres(monde):
    """Second script (ci_conduite_manoeuvres.json) : monter sur un trottoir et en redescendre, reculer, descendre du véhicule et y remonter, conduire en vue de l'intérieur."""
    v=next(q for q in json.loads((ILE/'villes/_clairval.json').read_text(encoding='utf-8'))['voies'] if q.get('nom')=='pont_neuf'); P=np.asarray(v['points'],float)[:,:2][::-1]; g=GENRES['avenue']; W=g['ch']+g['tr']
    a,b=np.array([233.,558.]),np.array([232.,536.]); Q=bout(P,P[0],P[-1]); ia,ib=[int(np.hypot(*(Q-c).T).argmin()) for c in (a,b)]; ia,ib=min(ia,ib),max(ia,ib); d0,d1=max(0,ia-34),min(len(Q),ib+30); Q=Q[d0:d1]; ia-=d0; ib-=d0
    t=nd.uniform_filter1d(np.gradient(Q,axis=0),5,axis=0,mode='nearest'); t/=np.hypot(*t.T)[:,None]; N=np.stack([-t[:,1],t[:,0]],1)
    d=np.interp(np.arange(len(Q)),[ia-4,ia+6,ib-6,ib+4],[1.75,6.,6.,1.75]); X=Q+N*d[:,None]; h=ligne(monde,Q,W,1.75)[1]
    e=DEBUT+[{'console':'rg flag __global__ -w dayz_map %s'%q} for q in('passthrough deny','interact allow','use allow','chest-access allow','pvp allow','ride allow')]   # la protection du vrai serveur (serveur/commandes/ile_24dec.txt)
    pts=[[round(float(X[i,0]),2),round(float(h[i]),2),round(float(X[i,1]),2),round(float(W+d[i]),1),round(float(W-d[i]),1)] for i in np.r_[0:len(X):3,len(X)-1]]; au=int((ia+ib)//2)-5; print('trottoir : %d blocs, sur le trottoir du bloc %d au bloc %d'%(len(X),ia+2,ib-2))
    for veh in ('hiace','motorcycle','atv_mrzr4','dump_truck'):           # comme un joueur : clic droit sur la carrosserie depuis chaque côté, et la touche pour sortir
        n=NOMS[veh]; l=cap(X[5],X[9]); e+=aller(X[0][0],h[0]+1.1,X[0][1],l)+poser(X,h,veh,l,protege=True)
        for cote in ('droite','arriere','avant'): e+=monter(veh,cote)+[{'descendre':True},{'attendre':20}]
        e+=monter(veh)+[{'position':'au volant ('+n+')'},{'capture':'monte_'+n}]
        if veh in('hiace','motorcycle'):
            e+=[{'conduire':'trottoir_'+n,'titre':'trottoir pris et quitté en roulant, puis marche arrière ('+n+')','points':pts,'secondes':40,'vitesse':30,'arriere':4,'photos_ligne':[[ia-3,75,6],[au,75,6],[au+8,-75,6],[ib+3,75,6]]},{'attendre':30}]
        e+=[{'descendre':True},{'attendre':10},{'position':'descendu ('+n+')'},{'capture':'descendu_'+n}]
        if veh!='motorcycle': e+=monter(veh,'droite',passager=True)+[{'capture':'passager_'+n},{'descendre':True},{'attendre':20}]
    D4=max(routes('D4'),key=lambda q:len(q['points']))['points']; Q=bout(D4,(-1050,-372),D4[-1][:2])[:330]; X,h,gg,dd,_,f=ligne(monde,Q,GENRES['departementale']['ch']+GENRES['departementale']['acc'],1.5); l=cap(X[5],X[9]); k=np.r_[0:len(X):3,len(X)-1]
    e+=aller(X[0][0],h[0]+1.1,X[0][1],l)+poser(X,h,'atv_mrzr4',l,protege=True)+monter('atv_mrzr4')+[{'conduire':'dedans','titre':'lacets de la D4, vue du conducteur (buggy)','dedans':True,'secondes':30,'vitesse':50,'photos':[[6,0,4],[14,0,4],[22,-40,8],[28,0,4]],
        'points':[[round(float(X[i,0]),2),round(float(h[i]),2),round(float(X[i,1]),2),round(float(gg[i]),1),round(float(dd[i]),1)]+([24] if f[max(0,i-1):i+2].any() else []) for i in k]}]
    return {'_lisez_moi':['Suite de ci_conduite.json (24/12), en survie, avec la protection du vrai serveur : un jerrican dans chacun des quatre véhicules, montée au clic droit depuis chaque côté, sortie, place de passager ; trottoir pris et quitté en roulant, marche arrière, puis les lacets de la D4 en vue de l\'intérieur. « RATÉ » sur une seule ligne « plein », « monter », « descendre » ou « conduite » : la partie échoue.'],
        'options':{'vue':7,'largeur':1280,'carte':'carte-ile'},'depart':120,'etapes':e+[{'attendre':20},{'fin':True}]}
def ecrire(d,f):
    s=json.dumps(d,ensure_ascii=False); s=s.replace('{"',' {"').replace('"etapes": [','"etapes": [\n').replace('},  {','},\n  {'); json.loads(s); Path(f).write_text(s+'\n',encoding='utf-8')
if __name__=='__main__':
    a=sys.argv[1:]; monde=Path(a[0]); T=[]; G=[]
    for cle,nom,Q,W,cote,veh,s in troncons(monde):
        X,h,g,d,f,e=ligne(monde,Q,W,cote,.6 if veh=='motorcycle' else 1.2); k=np.r_[0:len(X):3,len(X)-1]
        print('%-16s %4d blocs, %d à %d de haut, décalage %+.1f à %+.1f, %d blocs trop serrés, %d au pas'%(cle,len(X),min(h),max(h),float((g-W).min()),float((g-W).max()),f,int(e.sum())))
        T.append((dict(cle=cle,nom=nom,vehicule=veh,secondes=s,points=[[round(float(X[i,0]),2),round(float(h[i]),2),round(float(X[i,1]),2),round(float(g[i]),1),round(float(d[i]),1)]+([24] if e[max(0,i-1):i+2].any() else []) for i in k]),(X,h)))
        if cle in('D4_lacets','G2_neige'):                                # l'endroit droit le plus en pente de ce tronçon
            p=[abs(h[i+12]-h[i-6])/18-.4*float(np.abs(np.diff(X[i-6:i+13],2,axis=0)).sum()) for i in range(20,len(X)-30)]; i=int(np.argmax(p))+20-5; print('   garée en pente vers',X[i+5].round(1).tolist(),'%.0f %%'%(100*abs(h[i+17]-h[i-1])/18))
            G.append((cle,X[i:i+12].tolist(),h[i:i+12],'hiace' if cle[0]=='D' else 'dump_truck'))
    if '--traces' in a: Path(a[a.index('--traces')+1]).write_text(json.dumps([t for t,_ in T],ensure_ascii=False))
    if '--sortie' in a:
        ecrire(script(T,G),a[a.index('--sortie')+1])
    if '--manoeuvres' in a: ecrire(manoeuvres(monde),a[a.index('--manoeuvres')+1])
