"""Contrôle avant rangement : aucune marche de plus d'un quart de bloc entre deux points voisins d'une route, terrain et ponts compris, sur toute l'île ou une fenêtre.
controle_marches.py [x0 z0 x1 z1] [--reseau fichier] : relit la surface vraiment posée (terrain + blocs des ponts) sur l'axe et à 1,5 bloc de chaque côté. Écrit planches/marches.txt et finit en erreur s'il y a un défaut."""
import sys,json,time; sys.path[:0]=['atelier/ile','atelier/ile/routes']
import numpy as np
def dessus_blocs(noms):
    """Hauteur de marche de chaque bloc posé : 0 (on passe au travers), ou fraction de bloc."""
    o=np.full(len(noms),1.0)
    for i,n in enumerate(noms):
        if i<2 or not n: o[i]=0; continue
        q=n.split(':')[1]; b=q.split('[')[0]
        if 'niveau=' in q: o[i]=int(q.split('niveau=')[1][0])/8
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
            Q=np.floor(P+N*d).astype(int); av=None; der=-99
            for i in range(0,A.n,2):                                      # un point par bloc
                if not dans[i]: av=None; continue
                s=surface(int(Q[i,0]),int(Q[i,1]),float(A.h[i])); tol=maxi+abs(float(A.h[min(A.n-1,i+2)]-A.h[max(0,i-2)]))
                if (av is not None and abs(s-av)>tol or abs(s-A.h[i])>.75) and i-der>6: o.append((r.nom,r.genre,int(Q[i,0]),int(Q[i,1]),None if av is None else round(av,2),round(s,2),round(float(A.h[i]),2),d)); der=i
                av=s
    return o
if __name__=='__main__':
    import assembler as AS, appliquer as AP, blocs as B
    a=sys.argv[1:]; f=AS.ICI/'routes/reseau.json'
    if '--reseau' in a: k=a.index('--reseau'); f=AS.ICI/a[k+1]; a=a[:k]+a[k+2:]
    fen=tuple(int(q) for q in a[:4]) if len(a)>=4 else None; t=time.time(); AS.R.charger(); T=AS.lire_terrain(); V=AS.lire_villes(); g={'general':json.loads(f.read_text()),'villes':[dict(q,ville=n) for n,l,*_ in V for q in l]}; T,e=AP.appliquer(T,g,fen); v=AP.appliquer.v; o=controle(T,e,v,B.NOMS)
    t_=['%d défaut(s) sur %d voies, %.0f s'%(len(o),len(v.routes),time.time()-t)]+['%-16s %-14s x %d z %d : %s -> %s (route à %s, écart %+.1f)'%q for q in o[:200]]; print('\n'.join(t_)); (AS.ICI/'routes/planches/marches.txt').write_text('\n'.join(t_)); sys.exit(1 if o else 0)
