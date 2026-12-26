"""Carte de contrôle : relief, routes, voie, bâtiments posés : carte_poses.py x0 z0 x1 z1 sortie [échelle]  (nouveau tracé en jaune s'il y a cache/reseau_essai.json)."""
import sys,json; sys.path[:0]=['atelier/ile','atelier/ile/routes']
import numpy as np, assembler as AS, zoom
from sol import Sol
from PIL import ImageFont
def carte(x0,z0,x1,z1,k=3,neuf=None,sol=None,villes=None,noms=True):
    im,d,Q=zoom.carte(sol or Sol(),x0,z0,x1,z1,k); F=ImageFont.load_default(11); V=villes or AS.lire_villes()
    for n,voies,poses,*_ in V:
        for q in voies:
            P=np.array(q.get('points') or [[0,0]],float)
            if ((P>[x0-20,z0-20])&(P<[x1+20,z1+20])).all(1).any(): d.line([Q(*a) for a in P],fill=(250,160,230),width=2)
        for q in poses:
            nom,g,x,z,qt=q[:5]; b=AS.R.TOUS.get(nom)
            if b is None: continue
            L,_,D=b['taille']; L,D=(D,L) if qt%2 else (L,D)
            if x>x1 or z>z1 or x+L<x0 or z+D<z0: continue
            d.rectangle((*Q(x,z),*Q(x+L,z+D)),outline=(255,120,20),width=2)
            if noms: d.text(Q(x+1,z+1),nom[:16],fill=(255,220,180),font=F)
    r=json.load(open(AS.ICI/'routes/reseau.json'))
    for f,c,w in ((r,(200,30,30),3),(neuf,(255,240,60),3)):
        if f is None: continue
        for i,a in enumerate(f['routes']):
            P=np.array(a['points']); m=((P>[x0-20,z0-20])&(P<[x1+20,z1+20])).all(1)
            if m.any(): d.line([Q(*p) for p in P[m]],fill=c,width=w); p=P[m][len(P[m])//2]; d.text(Q(*p),'%d %s'%(i,a['nom']),fill=(255,255,255),font=F,stroke_width=1,stroke_fill=(0,0,0))
        R=np.array(f['rail']['points'])[:,[0,2]]; m=((R>[x0,z0])&(R<[x1,z1])).all(1)
        for p in R[m]: a=Q(*p); d.rectangle((a[0]-1,a[1]-1,a[0]+1,a[1]+1),fill=(10,10,10))
    return im
if __name__=='__main__':
    a=sys.argv; AS.R.charger(); f=AS.CACHE/'reseau_essai.json'; carte(*map(int,a[1:5]),float(a[6]) if len(a)>6 else 3,json.load(open(f)) if f.exists() else None).save(a[5],quality=88)
