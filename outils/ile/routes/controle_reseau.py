"""Conflits entre les routes générales et les bâtiments posés : controle_reseau.py [essai] ; ne liste que ce qui touche la chaussée ou l'accotement."""
import sys,json; sys.path[:0]=['atelier/ile','atelier/ile/routes']
import numpy as np, assembler as AS
from voirie import GENRES
from courbes import reechantillonner
from scipy.spatial import cKDTree
def conflits(f,V):
    r=json.load(open(f)); L=[(i,a['nom'],reechantillonner(a['points'],1.0),GENRES[a['classe']]['ch']+GENRES[a['classe']]['acc']+.5) for i,a in enumerate(r['routes'])]; R=np.array(r['rail']['points'])[:,[0,2]]; L.append((99,'train',R,5.)); o={}
    for n,_,poses,*_ in V:
        if n=='gares': continue
        for q in poses:
            nom,g,x,z,qt=q[:5]; b=AS.R.TOUS.get(nom); op=q[5] if len(q)>5 else {}
            if b is None or 'route' in op: continue
            l,_,d=b['taille']; l,d=(d,l) if qt%2 else (l,d)
            for i,m,P,w in L:
                e=np.hypot(np.maximum(0,np.maximum(x-P[:,0],P[:,0]-x-l)),np.maximum(0,np.maximum(z-P[:,1],P[:,1]-z-d))); k=int(e.argmin())
                if e[k]<w: o[(n,nom,int(x),int(z),m)]=(round(float(e[k]),1),w,[round(float(c)) for c in P[k]])
    return o
if __name__=='__main__':
    AS.R.charger(); V=AS.lire_villes(); a=conflits(AS.ICI/'routes/reseau.json',V); b=conflits(AS.CACHE/'reseau_essai.json',V)
    print('avant %d, maintenant %d'%(len(a),len(b)))
    for k,v in sorted(b.items()): print('  ',*k,v,'' if k not in a else '(déjà avant)')
