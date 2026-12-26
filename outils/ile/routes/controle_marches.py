"""Contrôle avant rangement : aucune marche de plus d'un quart de bloc entre deux points voisins d'une route, terrain et ponts compris, sur toute l'île ou une fenêtre.
controle_marches.py [x0 z0 x1 z1] [--reseau fichier] : relit la surface vraiment posée (terrain + blocs des ponts) sur l'axe et à 1,5 bloc de chaque côté. Écrit planches/marches.txt et finit en erreur s'il y a un défaut."""
import sys,json,time,math
from pathlib import Path
ICI=Path(__file__).resolve().parent; ILE=ICI.parent if (ICI.parent/'assembler.py').exists() else Path('atelier/ile')          # essai : une copie de ce dossier rangée ailleurs se contrôle avec ses propres fichiers
sys.path[:0]=[str(ILE),str(ICI)]
import numpy as np
from scipy import ndimage as nd
def dessus_blocs(noms):
    """Hauteur de marche de chaque bloc posé : 0 (on passe au travers), ou fraction de bloc."""
    o=np.full(len(noms),1.0)
    for i,n in enumerate(noms):
        if i<2 or not n: o[i]=0; continue
        q=n.split(':')[1]; b=q.split('[')[0]
        if b=='couche_neige' or b=='snow': o[i]=0                          # neige posée sur un pont : on marche dedans
        elif 'niveau=' in q: o[i]=int(q.split('niveau=')[1][0])/8
        elif b=='voie_pleine': o[i]=(int(q.split('hauteur=')[1].split(',')[0].strip(']'))+1)/16
        elif b.endswith(('_dalle','_slab')) and 'type=bottom' in q: o[i]=.5
        elif any(w in b for w in('garde_corps','cable','poutre','croix','treillis_pente','lampadaire','panneau','herisson','barriere','projecteur','partie','vehicules','lantern','fence','iron_bars','sacs_sable','glissiere','caisse','cantine','sac_','valise','plaque','grille_egout')): o[i]=0
    return o
def controle(T,e,v,noms,maxi=.26,genres=('nationale','departementale','avenue','rue','piste','neige','chemin')):
    """[(route, genre, x, z, avant, après, hauteur voulue, écart à l'axe)] : marches trop hautes, et endroits où la surface posée n'est pas celle de la route."""
    H=dessus_blocs(noms); D={}; S=set()
    for r in v.routes:
        if r.genre in genres:
            P=r.axe.P; N=np.stack([-r.axe.T[:,1],r.axe.T[:,0]],1)
            for d in(-1.5,0,1.5): S.update(map(tuple,np.floor(P+N*d).astype(int).tolist()))
    if len(e):
        k=H[e[:,3]]; m=(k>0)|(e[:,3]<=1)
        for (x,y,z,i),q in zip(e[m].tolist(),k[m].tolist()):
            if (x,z) in S: D.setdefault((x,z),{})[y]=q
    h,n=T['h'],T['n']
    def surface(x,z,y):
        """La surface de marche la plus proche de y dans cette colonne."""
        a,b=z+2048,x+2048
        if not(0<=a<4096 and 0<=b<4096): return y
        t=int(h[a,b]); l=[t+1+n[a,b]/8.]; c=D.get((x,z))
        if c:
            if c.get(t,1)==0 or c.get(t+1,0)>0: l=[]
            for q,f in c.items():
                if f>0 and c.get(q+1,0)==0 and not(q+1<=t): l.append(q+f)
        return min(l,key=lambda w:abs(w-y)) if l else y-99
    o=[]
    for r in v.routes:
        if r.genre not in genres: continue
        A=r.axe; P=A.P; N=np.stack([-A.T[:,1],A.T[:,0]],1); dans=(P[:,0]>v.x0+2)&(P[:,0]<v.x0+v.W-2)&(P[:,1]>v.z0+2)&(P[:,1]<v.z0+v.H-2)
        for d in(0,-1.5,1.5):
            if abs(d)>=float(r.CH.min())-.6: continue
            Q=np.floor(P+N*d).astype(int); av=None; der=-99; saute=np.zeros(A.n,bool)
            for u in r.ouvrages:                                          # ponts à moitié effondrés : seule la file libre compte (files_libres)
                if d and u.get('style') in('prison','glace'): saute[u['p0']:u['p1']+1]=True
            for i in range(0,A.n,2):                                      # un point par bloc
                if not dans[i] or saute[i]: av=None; continue
                s=surface(int(Q[i,0]),int(Q[i,1]),float(A.h[i])); tol=maxi+abs(float(A.h[min(A.n-1,i+2)]-A.h[max(0,i-2)]))
                if (av is not None and abs(s-av)>tol or abs(s-A.h[i])>.75) and i-der>6: o.append((r.nom,r.genre,int(Q[i,0]),int(Q[i,1]),None if av is None else round(av,2),round(s,2),round(float(A.h[i]),2),d)); der=i
                av=s
    return o
def files_libres(e,v,noms,mini=3):
    """[(route, x, z, style, largeur)] : ponts où il ne reste pas « mini » cases libres, en ligne droite d'un bout à l'autre, sur deux blocs de haut."""
    libre=np.zeros(len(noms),bool)
    for i,n in enumerate(noms): q=(n or 'x:air').split(':')[1]; libre[i]=i<2 or 'couche_' in q and int((q.split('niveau=')+['8'])[1][0])<=2 or q.startswith(('snow[layers=1','snow[layers=2','plaque','cable_pente','voie_pleine'))
    plein={tuple(a[:3]) for a in e[~libre[e[:,3]]].tolist()} if len(e) else set(); o=[]
    for r in v.routes:
        if r.genre in('sentier','chemin'): continue
        for u in r.ouvrages:
            if not u['axe']: o.append((r.nom,*[int(c) for c in r.axe.P[u['m']]],'en biais',0)); continue
            c=r.axe.P[u['m']]
            if not(v.x0<c[0]<v.x0+v.W and v.z0<c[1]<v.z0+v.H): continue
            ch=float(r.CH[u['m']]); imp=int(round(2*ch))%2; k=int(np.floor(u['c'])); W=[w for w in range(-6,7) if abs(w+(0 if imp else .5))<ch+(1 if r.genre!='neige' else 0)]; H=int(u['h']); ok=[]
            for w in W: ok.append(not any(((t,y,k+w) if u['axe']=='x' else (k+w,y,t)) in plein for t in range(u['a']-6,u['b']+6) for y in(H,H+1)))
            m=n=0
            for q in ok: n=n+1 if q else 0; m=max(m,n)
            if m<mini: o.append((r.nom,int(c[0]),int(c[1]),u.get('style') or '',m))
    return o
def plats(v):
    """[(route, bâtiment, x, z, hauteur voulue, écart maxi)] : routes qui ne sont pas plates sous le barrage ou l'accident posé dessus."""
    o=[]
    for r in v.routes:
        for a,b,c in r.paliers:
            e=float(np.abs(r.axe.h[a:b+1]-c['y']).max())
            if e>.13: o.append((r.nom,c['nom'],*[int(q) for q in r.axe.P[(a+b)//2]],c['y'],e))
    return o
def passage(e,v,noms,mini=3.,genres=('nationale','departementale','avenue','rue','piste','neige')):
    """[(route, x, z, largeur libre, ce qui gêne)] : endroits d'une route où il ne reste pas « mini » blocs libres en ligne droite sur dix mètres (épaves, barrages, tout ce qui est posé sur la chaussée)."""
    gene=np.zeros(len(noms),bool)
    for i,n in enumerate(noms):
        q=(n or 'x:air').split(':')[1]; b=q.split('[')[0]
        gene[i]=not(i<2 or not n or b in('couche_neige','snow','couche_sable','plaque_egout','grille_egout','tache_sang','voie_pleine','light','water') or b.startswith(('tache_','papiers','feuilles_mortes','detritus','debris_plat','herbe','fern','grass','dead_bush','cable')) or 'niveau=' in q or b.endswith('_carpet'))
    o=[]
    if not len(e): return o
    X=e[gene[e[:,3]]]
    for r in v.routes:
        if r.genre not in genres: continue
        A=r.axe; b0=A.P.min(0)-8; b1=A.P.max(0)+8; q=X[(X[:,0]>b0[0])&(X[:,0]<b1[0])&(X[:,2]>b0[1])&(X[:,2]<b1[1])]
        if not len(q): continue
        d,i=A.arbre.query(q[:,[0,2]]+.5); ch=r.CH[np.minimum(i,A.n-1)]; m=(d<ch+.5)&(i<A.n)&(i>0)&(i<A.n-1); q,i=q[m],i[m]
        m=(q[:,1]>=np.floor(A.h[i]+.13))&(q[:,1]<A.h[i]+1.9); q,i=q[m],i[m]
        if not len(q): continue
        N=np.stack([-A.T[i,1],A.T[i,0]],1); la=((q[:,[0,2]]+.5-A.P[i])*N).sum(1); C=float(r.CH.max()); nb=int(math.ceil(2*C/.5)); O=np.zeros((A.n,nb),bool)
        for j,l in zip(i,la): O[j,max(0,int((l-.45+C)/.5)):min(nb,int(math.ceil((l+.45+C)/.5)))]=True
        O=nd.binary_dilation(O,np.ones((21,1),bool)); der=-99
        for j in np.flatnonzero(O.any(1)):
            c=float(r.CH[j]); w=np.arange(nb)*.5-C+.25; ok=~O[j]&(np.abs(w)<c); m=n_=0
            for t in ok: n_=n_+1 if t else 0; m=max(m,n_)
            if m*.5<min(mini,2*c-1.) and j-der>30: k=int(np.argmin(np.abs(i-j))); o.append((r.nom,int(q[k,0]),int(q[k,2]),m*.5,(noms[q[k,3]] or '').split(':')[1][:40])); der=j
    return o
if __name__=='__main__':
    import assembler as AS, blocs as B
    for m in [m for m,q in sys.modules.items() if '/routes/' in (getattr(q,'__file__','') or '') and Path(q.__file__).resolve().parent!=ICI]: del sys.modules[m]
    sys.path=[str(ICI)]+[p for p in sys.path if not p.endswith('/routes')]; import appliquer as AP
    a=sys.argv[1:]; f=ICI/'reseau.json'
    if '--reseau' in a: k=a.index('--reseau'); f=AS.ICI/a[k+1]; a=a[:k]+a[k+2:]
    plan='--plan' in a; a=[q for q in a if q!='--plan']; fen=tuple(int(q) for q in a[:4]) if len(a)>=4 else None; t=time.time(); AS.R.charger(); T=AS.lire_terrain(); V=AS.lire_villes(); g={'general':json.loads(f.read_text()),'villes':[dict(q,ville=n) for n,l,*_ in V for q in l]}; 
    if plan:                                                              # l'île vraiment assemblée (bâtiments et aménagements compris) : cache/plan.pkl
        import pickle; P=pickle.load(open(AS.CACHE/'plan.pkl','rb')); v=AP.chantier(T,g,(0,0,40,40)); v.x0=v.z0=-2048; v.W=v.H=4096; T=P['T']; e=np.asarray(P['extra'],np.int64).reshape(-1,4); t_=np.array([B.ID(q) if i>1 and q else min(i,1) for i,q in enumerate(P['noms'])]); e=e.copy(); e[:,3]=t_[e[:,3]]
    else: T,e=AP.appliquer(T,g,fen); v=AP.appliquer.v
    f_=e
    if plan and len(e):                                                    # île assemblée : pour les marches, seulement ce qui fait vraiment le sol (ponts, voie, sols en blocs pleins posés par une ville), pas les objets
        q_=np.array([bool(n) and any(w in n for w in('paves','dalle','pierre_sable','sandstone','stone_bricks','planks','beton','asphalte','couche_','cobblestone','voie_pleine')) and 'mur' not in n and 'dalle_' not in n for n in B.NOMS]); k=T['occupe'][np.clip(e[:,2]+2048,0,4095),np.clip(e[:,0]+2048,0,4095)]; f_=e[np.isin(k,(4,5))|q_[e[:,3]]]
    o=controle(T,f_,v,B.NOMS); p=files_libres(e,v,B.NOMS); w=passage(e,v,B.NOMS); pl=plats(v)
    t_=['%d défaut(s) sur %d voies, %.0f s'%(len(o),len(v.routes),time.time()-t)]+['%-16s %-14s x %d z %d : %s -> %s (route à %s, écart %+.1f)'%q for q in (o if not plan else sorted({(a[0],a[2]//24,a[3]//24):a for a in reversed(o)}.values()))[:260]]+['%d pont(s) sans file libre de 3 blocs en ligne'%len(p)]+['  %s x %d z %d %s : %d bloc(s)'%q for q in p]+['%d endroit(s) où la chaussée est bouchée (moins de 3 blocs libres)'%len(w)]+['  %s x %d z %d : %.1f bloc(s), %s'%q for q in w[:80]]+['%d blocs de mur de soutènement'%getattr(v,'murs',0)]+['%d route(s) pas plates sous ce qui est posé dessus, sur %d'%(len(pl),sum(len(r.paliers) for r in v.routes))]+['  %s sous %s (%d, %d) : voulu %.0f, écart %.2f'%q for q in pl]; print('\n'.join(t_)); (ICI/'planches/marches.txt').write_text('\n'.join(t_)); sys.exit(1 if o or p or w or pl else 0)
