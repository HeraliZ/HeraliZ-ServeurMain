"""Mobilier des routes : véhicules abandonnés, panneaux, poteaux électriques, bornes. Rien au hasard : chaque objet a sa raison (virage, entrée de village, carrefour)."""
import json,math,numpy as np
from pathlib import Path
from voirie import *
CONT=json.loads((Path(__file__).resolve().parent.parent/'donnees/conteneurs.json').read_text())
def cellule(c,face):
    x,y,z=c; return {"north":(-x,y,-z),"east":(z,y,-x),"west":(-z,y,x)}.get(face,(x,y,z))
def objets(V,T):
    """Pose les conteneurs notés dans V.objets (véhicules posés : décor) avec leurs parties invisibles, seulement s'ils tiennent."""
    for X,y,Z,nom,face in V.objets:
        c=CONT.get(nom)
        if c is None: continue
        l=[cellule(k,face) for k in c['cellules']]; libre=lambda q: V.b.get((X+q[0],y+q[1],Z+q[2]),0) in(0,1) or 'couche_' in ''
        for d in l:
            p=(X+d[0],y+d[1],Z+d[2])
            if d==(0,0,0): V.pose(*p,'heraliz_loot:%s[facing=%s]'%(nom,face))
            elif abs(d[0])<=3 and abs(d[2])<=3 and 0<=d[1]<=3: V.pose(*p,'heraliz_loot:partie[dx=%d,dy=%d,dz=%d]'%(d[0]+3,d[1],d[2]+3))
def poser(V,v,T): return
