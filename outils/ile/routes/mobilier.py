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
        def hors_rue(x,z,larg=1):
            """Un objet du bord de la place recule vers la gare tant qu'il tombe sur une rue ou sur sa bordure."""
            for k in range(10):
                if all(S.occ_(*m(x+i,z-k+j))!=1 for i in range(-1,larg+1) for j in(-1,0,1)): return m(x,z-k)
            return m(x,z-10)
        for x in (-demi+4,-demi//3,demi//3,demi-5): lampadaire(V,S,*hors_rue(x,P+CG.devant(b)-2),gar,haz(n,x)<.5)
        for x in (-demi+9,demi-12):
            for k in(0,1): b.startswith('neige_') or meuble(V,S,*m(x+k,P+1),'jardiniere',vil)
        meuble(V,S,*hors_rue(demi//2+2,P+CG.devant(b)-3,3),'abribus',vil); meuble(V,S,*hors_rue(-demi//2-3,P+CG.devant(b)-3),'panneau_gare',vil)
        for i,x in enumerate((-demi+13,-4,demi-16)):
            if haz(n,i,7)<.62: vehicule(V,S,*m(x,P+5+int(3*haz(n,i))),VOITURES[int(haz(n,i,3)*len(VOITURES))],face_de(ex) if haz(n,i,5)<.7 else vil)
        if b not in('gare_desert','gare_halte_beton','gare_halte_bois','gare_fret'):
            for s in(-1,1):                                              # haies taillées de chaque côté de la place
                for k in range(P-2,P+CG.devant(b)-6):
                    x,z=m(s*(demi+1)-(1 if s>0 else 0),k); x,z=int(math.floor(x)),int(math.floor(z)); y=S.y(x,z)
                    if S.occ_(x,z) not in(0,2,3): continue
                    if b.startswith('neige_'):                           # sous la neige : un muret bas, avec de la neige dessus par endroits
                        V.pose(x,y,z,'minecraft:stone_brick_wall')
                        if haz(k//3,s,31)<.55: V.pose(x,y+1,z,'heraliz_decors:couche_neige[niveau=2]' if 'heraliz_decors:couche_neige' in B.DEFS else 'minecraft:snow[layers=2]')
                    else: V.pose(x,y,z,'minecraft:oak_leaves[distance=7,persistent=true,waterlogged=false]')
DR={'south':(1,0),'north':(-1,0),'east':(0,-1),'west':(0,1)}               # la droite de celui qui regarde l'objet de face
VF={'south':(0,1),'north':(0,-1),'east':(1,0),'west':(-1,0)}
OPP={'south':'north','north':'south','east':'west','west':'east'}
class Bord:
    """Une route générale hors des villes : positions, sens, hauteurs, et ce qui interdit d'y poser quelque chose."""
    def __init__(b,v,j,r,places):
        b.v,b.r,b.j=v,r,j; a=r.axe; b.P,b.T,b.n=a.P,a.T,a.n; b.N=np.stack([-a.T[:,1],a.T[:,0]],1); b.h=a.h; b.R=rayons(a.P,.5,8.,r.ferme); b.larg=r.CH+r.AC; b.lib=(r.TR<=.4); b.pont=np.zeros(a.n,bool); b.carr=[]; b.scene=np.zeros(a.n,bool)
        for i_,j_,_ in getattr(r,'paliers',()): b.scene[max(0,i_-32):j_+33]=True                    # barrage, poste ou accident posé sur la route : pas d'autre épave autour
        for p0,p1 in r.ponts: b.pont[p0:p1+1]=True
        i=np.arange(a.n)
        for x,k,y,q,_ in v.carrefours:
            for moi,ici,autre,la in((x,k,y,q),(y,q,x,k)):
                if moi!=j: continue
                o=v.routes[autre]; b.lib&=np.abs(i-ici)*.5>float(o.CH[min(la,o.axe.n-1)]+o.AC[min(la,o.axe.n-1)])+4; b.carr.append((ici,autre,la))
        b.fer=[q for rr,q,_,m,_ in v.niveaux if rr is r and m=='niveau']
        for q in b.fer: b.lib&=np.abs(i-q)*.5>9
        b.dans=(a.P[:,0]>v.x0+4)&(a.P[:,0]<v.x0+v.W-4)&(a.P[:,1]>v.z0+4)&(a.P[:,1]<v.z0+v.H-4)
    def pt(b,k,d): return b.P[k]+b.N[k]*d
def libre(V,S,x,z,occ=(0,3),r=0):
    x,z=int(math.floor(x)),int(math.floor(z))
    for a in range(-r,r+1):
        for c in range(-r,r+1):
            if not S.dans(x+a,z+c) or S.occ_(x+a,z+c) not in occ or S.eau[z+c+2048,x+a+2048]>S.h[z+c+2048,x+a+2048]: return False
            y=S.y(x+a,z+c)
            if any(V.b.get((x+a,y+q,z+c),0) not in(0,1) for q in(0,1)): return False
    return True
def jalons(V,S,b):
    """Piste de neige : des jalons des deux côtés, tous les seize blocs, pour suivre la route quand tout est blanc. Quelques-uns ont disparu."""
    k=12
    while k<b.n-12:
        if b.dans[k] and b.lib[k] and not b.pont[max(0,k-8):k+9].any():
            for c in(1,-1):
                if haz(b.j,k,c+5)<.12: continue
                x,z=b.pt(k,c*(float(b.larg[k])+.8))
                if libre(V,S,x,z,(0,2,3)): meuble(V,S,x,z,'balise_polaire',face_de(b.T[k]))
        k+=32
def poteaux(V,S,b):
    """Ligne électrique d'un seul côté : poteau tous les 26 blocs, transformateur de temps en temps, quelques-uns couchés."""
    v,r=b.v,b.r; cote=1 if haz(b.j,3)<.5 else -1; k=int(20+40*haz(b.j,4)); num=0
    while k<b.n-10:
        ok=False
        for dk in(0,6,-6,12,-12,18):
            q=k+dk
            if not(4<q<b.n-5) or not b.dans[q] or not b.lib[q] or b.pont[max(0,q-8):q+9].any(): continue
            for e in(3.0,4.2,5.4):
                x,z=b.pt(q,cote*(float(b.larg[q])+e))
                if S.dans(x,z) and libre(V,S,x,z,r=1) and abs(S.y(x,z)-b.h[q])<=5: ok=True; break
            if ok: break
        if ok:
            x,z=int(math.floor(x)),int(math.floor(z)); y=S.y(x,z); f=face_de(b.T[q]); t=haz(b.j,q,8); num+=1
            if t<.07:                                                     # couché dans l'herbe
                dx,dz=VF[face_de(b.N[q]*cote)]; ax='x' if dx else 'z'
                for c in range(6):
                    a,e=x+dx*c,z+dz*c
                    if libre(V,S,a,e) and abs(S.y(a,e)-y)<=1: V.pose(a,S.y(a,e),e,'minecraft:stripped_spruce_log[axis=%s]'%ax)
            else:
                V.pose(x,y,z,D_+'poteau_electrique_pied[facing=%s]'%f)
                for c in range(1,7): V.pose(x,y+c,z,D_+'poteau_electrique_mat[facing=%s]'%f)
                dx,dz=DR[f]
                for c in range(3): V.pose(x+dx*(c-1),y+7,z+dz*(c-1),D_+'poteau_electrique_tete[case=%d,facing=%s]'%(c,f))
                if num%7==3: ax,az=VF[f]; V.pose(x+ax,y+6,z+az,D_+'transformateur_poteau[facing=%s]'%f)
        k+=52
def glissieres(V,S,b):
    """Glissière du côté du vide : remblais, virages en hauteur, abords des ponts. En biais, de simples bornes de béton."""
    v,r=b.v,b.r; H,W=v.H,v.W
    for cote in(1,-1):
        d=b.larg+4.5; Q=b.P+b.N*(cote*d)[:,None]; i=np.floor(Q-[v.x0,v.z0]).astype(int); ok=(i[:,0]>=0)&(i[:,0]<W)&(i[:,1]>=0)&(i[:,1]<H); sol=np.full(b.n,1e3); sol[ok]=v.sol[i[ok,1],i[ok,0]]; vide=b.h-sol
        dehors=np.zeros(b.n); T2=np.roll(b.T,-8,0); c=b.T[:,0]*T2[:,1]-b.T[:,1]*T2[:,0]; ext=(c*cote<0)&(b.R<75)                    # extérieur du virage
        g=(vide>2.9)|(ext&(vide>1.7)); pr=nd.binary_dilation(b.pont,iterations=16)&~b.pont; g=(g|pr)&b.lib&~b.pont&b.dans; g=nd.binary_closing(np.pad(g,20),iterations=12)[20:-20]&b.lib&~b.pont&b.dans; g=nd.binary_opening(g,iterations=8)
        L,n=nd.label(g)
        for q in nd.find_objects(L):
            k=np.arange(q[0].start,q[0].stop); X=b.P[k]+b.N[k]*(cote*(b.larg[k]-.35))[:,None]; T=b.T[k]; axx=np.abs(T[:,0])>=np.abs(T[:,1]); pente=np.minimum(np.abs(T[:,0]),np.abs(T[:,1]))/np.maximum(np.abs(T[:,0]),np.abs(T[:,1]))
            droit=nd.uniform_filter1d((pente<.21).astype(float),25)>.6; L2,m=nd.label(droit)
            for w in range(1,m+1):
                u=np.flatnonzero(L2==w)
                if len(u)<14: droit[u]=False; continue
                xa=bool(np.median(axx[u])); f=face_de(-b.N[k[u[len(u)//2]]]*cote)
                if (f in('north','south'))!=xa: droit[u]=False; continue
                cel={}
                for e in u:
                    x,z=int(math.floor(X[e,0])),int(math.floor(X[e,1])); cel.setdefault(x if xa else z,(x,z))
                l=[cel[c] for c in sorted(cel)]; dx,dz=DR[f]
                if (l[-1][0]-l[0][0])*dx+(l[-1][1]-l[0][1])*dz<0: l=l[::-1]   # de gauche à droite pour qui la voit depuis la route
                t=[]; j_=1 if xa else 0
                for q_ in l+[None]:                                       # tronçons bien droits, chacun fini par ses deux bouts courbés ; trop court : rien
                    lib_=q_ is not None and libre(V,S,*q_,(0,2,3))
                    if lib_ and (not t or q_[j_]==t[-1][j_] and abs(q_[1-j_]-t[-1][1-j_])==1): t.append(q_); continue
                    for c,(x,z) in enumerate(t if len(t)>=4 else ()):
                        bout=c in(0,len(t)-1); nom='glissiere_bout' if bout else 'glissiere_pliee' if haz(x,z,6)<.045 else 'glissiere'; V.pose(x,S.y(x,z),z,D_+nom+'[facing=%s]'%(OPP[f] if c==0 else f))
                    t=[q_] if lib_ else []
            for e in range(4,len(k)-3,7):
                if not droit[e]:
                    x,z=X[e]
                    if libre(V,S,x,z,(0,2,3)): x,z=int(math.floor(x)),int(math.floor(z)); V.pose(x,S.y(x,z),z,D_+'beton_banche_mur[east=none,north=none,south=none,up=true,waterlogged=false,west=none]')
def panneaux(V,S,b):
    """Virages dangereux, arrêts aux carrefours et aux passages à niveau, directions en face de la route qui arrive."""
    v,r=b.v,b.r; dernier={1:-999,-1:-999}
    def planter(k,sens,nom,ecart=1.6):
        for dk in(0,4,-4,8,-8):
            q=k+dk
            if not(2<q<b.n-3) or b.pont[q] or not b.dans[q]: continue
            for e in(ecart,ecart+1.2,ecart+2.4):
                x,z=b.pt(q,sens*(float(b.larg[q])+e))
                if libre(V,S,x,z) and abs(S.y(x,z)-b.h[q])<=2.5 and meuble(V,S,x,z,nom,face_de(-b.T[q]*sens)): return True
        return False
    serre=nd.binary_opening(b.R<(46 if r.genre=='nationale' else 34),iterations=10); L,n=nd.label(serre)
    for q in nd.find_objects(L):
        for sens,k in((1,q[0].start-52),(-1,q[0].stop+52)):
            if 10<k<b.n-10 and abs(k-dernier[sens])>360 and b.R[k]>90 and planter(k,sens,'panneau_virage'): dernier[sens]=k
    for ici,autre,la in b.carr:
        o=v.routes[autre]
        if o.genre not in('nationale','departementale') or r.genre not in('nationale','departementale'): continue
        if ici<=6 or ici>=b.n-7:                                          # cette route s'arrête sur l'autre
            sens=-1 if ici<=6 else 1; k=ici-sens*int((float(o.CH[la]+o.AC[la])+6)/.5); planter(k,sens,'panneau_stop',1.0)
            c=o.axe.P[la]; u=b.P[min(b.n-1,ici+24)]-c if ici<=6 else b.P[max(0,ici-24)]-c; u/=max(1e-9,np.hypot(*u))
            for e in(2.2,3.4,4.6):
                x,z=c-u*(float(o.CH[la]+o.AC[la])+e)
                if libre(V,S,x,z) and meuble(V,S,x,z,'panneau_direction',face_de(u)): break
    for q in b.fer:
        for sens in(1,-1): planter(q-sens*15,sens,'panneau_stop',.8)
def file_libre(b,x,z,nom,f,d,mini=3.3):
    """Une épave ne descend jamais sur la route au point de laisser moins de trois blocs : ses cases sont comparées à l'axe, dix mètres avant et après."""
    c=CONT.get(nom)
    if c is None: return False
    l=np.array([cellule(k,f) for k in c['cellules']],float)[:,[0,2]]+[math.floor(x)+.5,math.floor(z)+.5]; e,i=b.r.axe.arbre.query(l); s=1 if d>0 else -1; la=((l-b.P[i])*b.N[i]).sum(1)*s
    return float(la.min())-.5+float(b.r.CH[i].min())>=mini
def abandonnees(V,S,b):
    """Voitures laissées à cheval sur le bord de la route ou au fossé, avec parfois un bagage oublié à côté. Il reste toujours trois blocs libres pour passer en voiture."""
    v,r=b.v,b.r; k=int(80+500*haz(b.j,21))
    while k<b.n-40:
        for dk in range(0,180,6):
            q=k+dk
            if q>=b.n-20 or not b.dans[q] or not b.lib[q] or b.scene[q] or b.pont[max(0,q-12):q+13].any() or min(abs(b.T[q]))>.33: continue
            t=haz(b.j,q,22); d=(1 if haz(b.j,q,23)<.5 else -1)*(float(r.CH[q])-1.1 if t<.6 else float(b.larg[q])+2.6); x,z=b.pt(q,d); f=face_de(b.T[q]*(1 if d>0 else -1)); nom_v=VOITURES[int(haz(b.j,q,24)*len(VOITURES))]
            if file_libre(b,x,z,nom_v,f,d) and vehicule(V,S,x,z,nom_v,f):
                if haz(b.j,q,25)<.5:
                    a,c=b.pt(min(b.n-1,q+10),d+(1.8 if d>0 else -1.8)); a,c=int(math.floor(a)),int(math.floor(c)); nom=('t1_valise_ouverte','t2_sac_randonnee','t2_valises_anciennes','t2_sacoche','t3_sac_saisie','t3_sac_tactique')[int(6*haz(b.j,q,26)**1.6)]
                    if nom in CONT and len(CONT[nom]['cellules'])==1 and libre(V,S,a,c,(0,1,2,3)): V.pose(a,S.y(a,c),c,'heraliz_loot:%s[facing=%s]'%(nom,OPP[f]))
                break
        k+=int(620+500*haz(b.j,k,27))
def culees(V,v,r,S,larg):
    """Bouts d'un pont : massif de maçonnerie de chaque côté de la chaussée, avec un muret et une borne, pour que le pont sorte du sol."""
    import ponts as PO
    for (p0,p1),st in zip(r.ponts,getattr(r,'styles',[])):
        if st=='bois': continue
        corps,mur=(PO.D_+'beton_banche',PO.D_+'beton_banche_mur') if st in('beton','metal','prison','glace') else (PO.D_+'pierre_sable',PO.D_+'pierre_sable_mur') if st=='gres' else (PO.P_+'stone_bricks',PO.P_+'stone_brick_wall')
        for e,s in((p0,-1),(p1,1)):
            for k in range(1,10):
                q=e+s*k
                if not(1<q<r.axe.n-2): continue
                P,N=r.axe.P[q],np.array([-r.axe.T[q][1],r.axe.T[q][0]]); L=float(r.CH[q]+max(r.TR[q],1.0))+.5
                for cote in(1,-1):
                    for d in np.arange(L-.2,L+1.6,.45):
                        x,z=P+N*cote*d; x,z=int(math.floor(x)),int(math.floor(z))
                        if not(v.x0<=x<v.x0+v.W and v.z0<=z<v.z0+v.H) or S.occ_(x,z) in(1,5): continue
                        y=int(math.floor(float(r.axe.h[q])+.35)); g=S.y(x,z)
                        for c in range(min(g,y)-3,y): V.pose(x,c,z,corps)
                        if d>L+.9: V.pose(x,y,z,mur if k<8 else corps)
                        if d>L+.9 and k>=8: V.pose(x,y+1,z,corps.replace('stone_bricks','stone_brick_slab[type=bottom,waterlogged=false]') if 'stone_bricks' in corps else corps+'_dalle[type=bottom,waterlogged=false]')
def poser(V,v,T,general=None):
    S=Sol(T,V)
    if general and general.get('gares'): gares(V,v,S,general['gares'])
    n=len((general or {}).get('routes',()))
    for j,r in enumerate(v.routes[:n]):
        if r.genre not in('nationale','departementale','piste','neige'): continue
        b=Bord(v,j,r,None)
        if not b.dans.any(): continue
        if r.genre=='neige': jalons(V,S,b); continue
        if r.genre!='piste': glissieres(V,S,b); panneaux(V,S,b)
        if r.genre=='nationale': poteaux(V,S,b)
        abandonnees(V,S,b)
