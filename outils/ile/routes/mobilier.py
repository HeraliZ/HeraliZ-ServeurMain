"""Mobilier des routes : véhicules abandonnés, panneaux, poteaux électriques, bornes, cours des gares. Rien au hasard : chaque objet a sa raison (virage, entrée de village, carrefour)."""
import json,math,numpy as np
from pathlib import Path
from voirie import *
import cours_gares as CG
import blocs as B
CONT=json.loads((Path(__file__).resolve().parent.parent/'donnees/conteneurs.json').read_text())
D_='heraliz_decors:'; U_='heralisz_utils:'
def haz(*a):
    h=2166136261
    for v in a: h=((h^(int(v)&0xffffffff))*16777619)&0xffffffff
    h^=h>>13; h=(h*1274126177)&0xffffffff; return ((h^(h>>16))&0xffff)/65536.0
def cellule(c,face):
    x,y,z=c; return {"north":(-x,y,-z),"east":(z,y,-x),"west":(-z,y,x)}.get(face,(x,y,z))
def face_de(v): return ('east' if v[0]>0 else 'west') if abs(v[0])>=abs(v[1]) else ('south' if v[1]>0 else 'north')
class Sol:
    """Hauteur où l'on pose un objet : premier bloc libre au-dessus du sol fini (les couches minces comptent pour rien : l'objet s'y enfonce d'un cheveu)."""
    def __init__(s,T,V): s.h,s.n,s.occ,s.eau=T['h'],T['n'],T['occupe'],T['eau']; s.V=V
    def y(s,x,z): a,b=int(z)+2048,int(x)+2048; return int(s.h[a,b])+1+(1 if s.n[a,b]>=5 else 0)
    def occ_(s,x,z): return int(s.occ[int(z)+2048,int(x)+2048])
    def dans(s,x,z): return -2040<x<2040 and -2040<z<2040
def meuble(V,S,x,z,nom,face,y=None):
    """Prop d'une ou plusieurs cases (repère de blocs.PREVUS), posé seulement si toute la place est libre et de niveau."""
    t=(B.PREVUS.get(D_+nom) or {}).get('taille') or [1,1,1]; cases=[(i,j,-k) for j in range(t[1]) for k in range(t[2]) for i in range(t[0])]; l=[cellule(c,face) for c in cases]; x,z=int(math.floor(x)),int(math.floor(z)); y=S.y(x,z) if y is None else y
    for e in l:
        if V.b.get((x+e[0],y+e[1],z+e[2]),0) not in(0,1): return False
        if e[1]==0 and abs(S.y(x+e[0],z+e[2])-y)>0: return False
    for n,e in enumerate(l):
        d=B.DEFS[D_+nom]['p']; p=[]
        if 'facing' in d: p.append('facing='+face)
        if len(l)>1: p.append('case=%d'%n)
        V.pose(x+e[0],y+e[1],z+e[2],D_+nom+('[%s]'%','.join(p) if p else ''))
    return True
def vehicule(V,S,x,z,nom,face):
    c=CONT.get(nom)
    if c is None: return False
    x,z=int(math.floor(x)),int(math.floor(z)); y=S.y(x,z); l=[cellule(k,face) for k in c['cellules']]
    for d in l:
        if V.b.get((x+d[0],y+d[1],z+d[2]),0) not in(0,1) or d[1]==0 and abs(S.y(x+d[0],z+d[2])-y)>0: return False
    for d in l:
        p=(x+d[0],y+d[1],z+d[2])
        if d==(0,0,0): V.pose(*p,'heraliz_loot:%s[facing=%s]'%(nom,face))
        elif abs(d[0])<=3 and abs(d[2])<=3 and 0<=d[1]<=3: V.pose(*p,'heraliz_loot:partie[dx=%d,dy=%d,dz=%d]'%(d[0]+3,d[1],d[2]+3))
    return True
def lampadaire(V,S,x,z,face,allume=False,haut=4):
    x,z=int(math.floor(x)),int(math.floor(z)); y=S.y(x,z)
    if any(V.b.get((x,y+k,z),0) not in(0,1) for k in range(haut+1)): return False
    V.pose(x,y,z,U_+'lampadaire_pied[facing=%s]'%face)
    for k in range(1,haut): V.pose(x,y+k,z,U_+'lampadaire_mat[facing=%s]'%face)
    V.pose(x,y+haut,z,U_+'lampadaire_tete%s[facing=%s]'%('_allumee' if allume else '',face)); return True
VOITURES=['vehicules_voiture_civile_1_verte','vehicules_voiture_civile_1_rouge','vehicules_voiture_civile_5_bleue','vehicules_voiture_civile_5_rouge','vehicules_camionnette_verte','vehicules_pick_up','vehicules_moto']
def objets(V,T):
    """Pose les véhicules notés dans V.objets par les ponts (hauteur donnée : tablier)."""
    for X,y,Z,nom,face in V.objets:
        c=CONT.get(nom)
        if c is None: continue
        l=[cellule(k,face) for k in c['cellules']]
        for d in l:
            p=(X+d[0],y+d[1],Z+d[2])
            if d==(0,0,0): V.pose(*p,'heraliz_loot:%s[facing=%s]'%(nom,face))
            elif abs(d[0])<=3 and abs(d[2])<=3 and 0<=d[1]<=3: V.pose(*p,'heraliz_loot:partie[dx=%d,dy=%d,dz=%d]'%(d[0]+3,d[1],d[2]+3))
def dans(v,x,z,m=0): return v.x0-m<=x<v.x0+v.W+m and v.z0-m<=z<v.z0+v.H+m
def gares(V,v,S,liste):
    """Place devant chaque gare : lampadaires, bancs, abribus, jardinières, haies, une ou deux voitures laissées là."""
    for n,g in enumerate(liste):
        b=CG.CHOIX.get(g['nom'])
        if b is None: continue
        L,P,bord,demi,mat=CG.TAILLE[b]; c,ex,d,q=CG.repere(g); vil=face_de(d); gar=face_de(-d); m=lambda x,z: CG.monde(g,b,L/2+x+.0,z)+np.array([.01,.01])
        if not dans(v,*m(0,P),60): continue
        for x in (-demi+4,-demi//3,demi//3,demi-5): lampadaire(V,S,*m(x,P+CG.devant(b)-2),gar,haz(n,x)<.5)
        for x in (-demi+9,demi-12):
            for k in(0,1): meuble(V,S,*m(x+k,P+1),'jardiniere',vil)
        meuble(V,S,*m(demi//2+2,P+CG.devant(b)-3),'abribus',vil); meuble(V,S,*m(-demi//2-3,P+CG.devant(b)-3),'panneau_gare',vil)
        for i,x in enumerate((-demi+13,-4,demi-16)):
            if haz(n,i,7)<.62: vehicule(V,S,*m(x,P+5+int(3*haz(n,i))),VOITURES[int(haz(n,i,3)*len(VOITURES))],face_de(ex) if haz(n,i,5)<.7 else vil)
        if b not in('gare_desert','gare_halte_beton','gare_halte_bois','gare_fret'):
            for s in(-1,1):                                              # haies taillées de chaque côté de la place
                for k in range(P-2,P+CG.devant(b)-6):
                    x,z=m(s*(demi+1)-(1 if s>0 else 0),k); x,z=int(math.floor(x)),int(math.floor(z)); y=S.y(x,z)
                    if S.occ_(x,z) in(0,2,3): V.pose(x,y,z,'minecraft:oak_leaves[distance=7,persistent=true,waterlogged=false]')
def poser(V,v,T,general=None):
    S=Sol(T,V)
    if general and general.get('gares'): gares(V,v,S,general['gares'])
