"""Ajoute des liaisons au réseau déjà tracé sans déplacer ce qui existe (les villes s'appuient sur les portes), et remet la voie ferrée à la hauteur du terrain actuel."""
import sys,json; sys.path.insert(0,'atelier/ile/routes')
from trace import *
from rail import Voie
OPTIONS=('pont','rail','tirant','troncons','ouvrages')
def relire(f='reseau.json'):
    d=json.load(open(ICI/f)); sol=Sol(); v=Voie.lire(d['rail'],d['gares']); r=Reseau(sol,v)
    for a in d['routes']:
        P=np.array(a['points']); i=len(r.aretes); r.aretes.append(dict(id=i,nom=a['nom'],classe=a['classe'],P=P,de=a['de'],vers=a['vers'],j0=None,j1=None,opt={k:a[k] for k in OPTIONS if k in a})); r.pts=np.concatenate([r.pts,P]); r.qui+=[(i,k) for k in range(len(P))]
    return r,d
def hauteurs(v,sol):
    """Profil de la voie refait sur le terrain du moment, au même endroit."""
    P=v.P; mer=sol.masque(sol.mer,P); riv=sol.masque(sol.riv,P)
    e=sol.eau.astype(np.float32)+1 if hasattr(sol,'eau') else None; ye=np.full(v.n,63.0) if e is None else np.where(sol.masque(sol.riv,P)|mer,sol.masque(e,P),63.0)
    v.poser(sol.lire(P,8),(mer|riv,np.maximum(ye,63.0)),pente=.028,tirant=4.0); return v
def directe(r,nom,classe,pts,de,vers):
    P=reechantillonner(ligne_douce(pts),2.0); i=len(r.aretes); r.aretes.append(dict(id=i,nom=nom,classe=classe,P=P,de=de,vers=vers,j0=None,j1=None)); r.pts=np.concatenate([r.pts,P]); r.qui+=[(i,k) for k in range(len(P))]
def ligne_douce(pts):
    from voirie import ligne_ville
    return ligne_ville(pts,20)
