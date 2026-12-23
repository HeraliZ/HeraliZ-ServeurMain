"""faces.py <palier> [face…] : toutes les faces des pièces d'un palier, en relief, avec de vraies matières (ambientCG, CC0).
1 unité = 1 pixel de Minecraft. Sortie : work/murs_v4/sortie/<palier>/<face>.png (taille finale) et <face>_grand.png.
Paliers : twig, wood, stone, metal, armored. « --finir » reprend seulement la réduction et la couleur (quelques secondes).

Mode d'emploi (23/12, matières proposées dans maquettes/bases_v4) :
  1. une fois, un Python 3.13 à part : pip install bpy==5.3.1 numpy pillow ;
  2. python modules/bases/outils/murs_v4/telecharger.py          les photos de matières (ambientCG, libres de droits CC0) ;
  3. python modules/bases/outils/murs_v4/faces.py wood           un palier : quelques minutes ;
  4. python modules/bases/outils/murs_v4/planche.py wood         les nouvelles faces au-dessus de celles du mod ;
  5. copier sortie/<palier>/*.png (sans les « _grand ») dans assets/crac/textures/block/building/<palier>/, puis
     python outils/atlas_blocs.py --verifier."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atelier import *
import numpy as np
O=TRAVAIL/'sortie'
SEUL_FINIR='--finir' in sys.argv; A=[x for x in sys.argv[1:] if x!='--finir']; PAL=A[0]; VOULU=A[1:]
TAILLE={'wall':(48,48),'floor':(48,48),'floor_under':(48,48),'foundation_top':(48,48),'ramp':(48,48),'side':(48,48),'foundation_side':(48,16),'skirt':(48,32),'door':(16,32),'trim':(16,16),'beam':(16,16),'post':(16,16),'post_top':(8,8),'straw_end':(16,16)}
CLARTE={'twig':.36,'wood':.38,'stone':.46,'metal':.42,'armored':.36}   # clarté moyenne visée (0 à 1, sRVB)
PXU={'post_top':16}
VOILE={'wood':(.97,1.0,.84),'twig':(1.0,.98,.9)}   # le bois photographié tire sur le rose : un peu moins de bleu
TEINTE={'twig':(.6,.72),'wood':(.55,1.05),'stone':(.6,.8),'metal':(.85,.9),'armored':(.8,.9)}   # (écarts de teinte entre morceaux, teinte moyenne)
def scene(f,**k):
    l,h=TAILLE[f]; a=dict(soleil=3.2,ciel=.62,angle=(-0.5,0.62,0.55),echantillons=48); a.update(k); neuf(l,h,PXU.get(f,8),**a); return l,h
def fond(l,h,z=-3.4,c=(.010,.008,.006)): boite(-3,-3,z-1,l+3,h+3,z,simple('fond',c,1),0)
def bosse(o,echs,niveaux=4,lisse=False):
    s=o.modifiers.new('s','SUBSURF'); s.subdivision_type='SIMPLE'; s.levels=s.render_levels=niveaux
    for ns,st in echs:
        t=bpy.data.textures.new('n','CLOUDS'); t.noise_scale=ns; t.noise_depth=3; d=o.modifiers.new('d','DISPLACE'); d.texture=t; d.texture_coords='GLOBAL'; d.strength=st; d.mid_level=.5
    if lisse:
        for q in o.data.polygons: q.use_smooth=True
    return o
# ------------------------------------------------------------------ bois
def bois(v=1.0,sat=.85,cle='w'):
    T=[(1.0,.86,.68),(1.0,.84,.62),(1.0,.80,.60),(1.0,.92,.80),(1.0,.85,.66)]
    return [matiere('%s%d'%(cle,i),n,e,val=x*v,sat=sat,teinte=T[i],relief=1.8,usure=.55,usure_c=(.47,.34,.20),bruit=.2,crasse=.92,crasse_d=1.5,crasse_c=(.018,.011,.006)) for i,(n,e,x) in enumerate((('Wood060',26,1.55),('Wood062',24,1.75),('Wood076',26,1.6),('Wood059',24,1.0),('Wood049',24,1.5)))]
def clou(): return simple('clou',(.05,.035,.028),.5,.8)
def planches(l,h,sens,ms,graine,larg=(4.4,6.4),jeu=.36,coupes=.45,clous=(),bords=.0,z=0,dz=.5,ep=2.4,creux=.5):
    """Planches côte à côte : sens « y » debout, « x » couchées ; bords : jeu sombre au bord de la pièce."""
    random.seed(graine); c=clou(); L,H=(l,h) if sens=='y' else (h,l); ws=[]; s=0
    while s<L-.5: w=random.uniform(*larg); ws.append(w); s+=w
    ws=[w*L/s for w in ws]; p=0; der=None
    for i,w in enumerate(ws):
        zz=z+random.uniform(-dz,dz); t=random.uniform(-.03,.03); r=random.uniform(-.004,.004)
        cut=random.uniform(.25,.75)*H if random.random()<coupes else None
        a0,a1=(bords-.0,H-bords) if bords else (-1.5,H+1.5)
        for k,(y0,y1) in enumerate([(a0,cut),(cut+.4,a1)] if cut else [(a0,a1)]):
            m=random.choice([x for x in ms if x is not der]); der=m
            A=(p+jeu/2,y0,p+w-jeu/2,y1) if sens=='y' else (y0,p+jeu/2,y1,p+w-jeu/2)
            o=boite(A[0],A[1],z-ep,A[2],A[3],zz+k*.2,m,.4,3,r,sens,(0,t) if sens=='y' else (t,0)); bosse(o,((5,creux),))
            for q in (clous if clous else ()):
                bouts=(y0+q,y1-q) if (cut or bords) else ()
                for e in bouts:
                    if 0<e<H:
                        for u in (.3,.7):
                            x,y=(p+w*u,e) if sens=='y' else (e,p+w*u)
                            tete(x+random.uniform(-.12,.12),y+random.uniform(-.12,.12),zz+k*.2+.28,.34,c,.26)
        p+=w
def traverse(x0,y0,x1,y1,z,m,sens='x',clous=(),biseau=.35,ep=1.6,r=0):
    o=boite(x0,y0,z-ep,x1,y1,z,m,biseau,3,r,sens); bosse(o,((4,.3),)); c=clou()
    for x,y in clous: tete(x,y,z+.12,.4,c,.3)
    return o
def f_wood(f):
    if f=='wall': l,h=scene(f); fond(l,h); planches(l,h,'y',bois(),8,coupes=.4)
    elif f=='side': l,h=scene(f); fond(l,h); planches(l,h,'y',bois(.92),23,coupes=.35)
    elif f in('floor','foundation_top','ramp'):
        l,h=scene(f); fond(l,h); planches(l,h,'x',bois(.98),{'floor':5,'foundation_top':14,'ramp':27}[f],larg=(5.2,7.2),jeu=.3,coupes=.5,clous=(1.0,),bords=.14,dz=.22,creux=.35)
    elif f=='floor_under': l,h=scene(f); fond(l,h); planches(l,h,'x',bois(.72,.7),41,larg=(5.5,8),coupes=.4,bords=.14)
    elif f=='foundation_side': l,h=scene(f); fond(l,h); planches(l,h,'x',bois(.9),3,larg=(7.6,8.4),jeu=.5,coupes=.5,clous=(1.3,),bords=.14)
    elif f=='skirt': l,h=scene(f); fond(l,h); planches(l,h,'x',bois(.75,.7),9,larg=(7.6,8.4),jeu=.5,coupes=.5,bords=.14)
    elif f=='door':
        l,h=scene(f); fond(l,h); ms=bois(.9); planches(l,h,'y',ms,6,larg=(3.8,4.3),jeu=.34,coupes=0,bords=.3,dz=.25)
        for y in (4.2,24.3): traverse(.7,y,15.3,y+3.6,1.5,ms[0],'x',[(x,y+1.8) for x in (2.4,6.2,9.8,13.6)])
        o=traverse(-1.2,14.4,17.2,17.4,1.35,ms[2],'x',(),r=math.atan2(17.2,12.2)); o.location=(8,16,o.location.z)
    elif f=='trim': l,h=scene(f); fond(l,h); o=boite(.28,-2,-3,15.72,18,0,bois(.95)[0],.55,3,0,'y'); bosse(o,((4,.5),))
    elif f=='beam':
        l,h=scene(f); fond(l,h); o=boite(-2,.28,-3,18,15.72,0,bois(1.0)[2],.55,3,0,'x'); bosse(o,((4,.5),)); c=clou()
        for x in (4,12): 
            for y in (2.2,6.0,10.0,14.0): tete(x,y,.15,.42,c,.32)
    elif f=='post': l,h=scene(f); fond(l,h); o=boite(.28,-2,-3,15.72,18,0,bois(.85)[1],.55,3,0,'y'); bosse(o,((3,.7),))
    elif f=='post_top': l,h=scene(f); cernes(l,h)
    else: return False
    return True
# ------------------------------------------------------------------ pierre
def roches(v=1.0):
    G=[(1,.96,.88),(.96,.96,.94),(1,.93,.83),(.92,.94,.92),(1,.98,.92)]
    R=(('Rock050',30,2.5,.4,1.2),('Rock022',34,1.4,.5,.6),('Rock050',38,2.9,.35,1.2),('Rock050',26,1.8,.4,1.3),('Rock022',40,1.75,.5,.6))
    return [matiere('p%d'%i,n,e,val=x*v,sat=sa,teinte=G[i],relief=re,usure=0,bruit=.16,crasse=.88,crasse_d=2.6,crasse_c=(.030,.027,.022)) for i,(n,e,x,sa,re) in enumerate(R)]
def dalles(v=1.0):
    G=[(1,.97,.91),(.97,.97,.95),(1,.95,.87),(.95,.96,.94),(1,.98,.93)]
    return [matiere('d%d'%i,'Rock050',28+5*i,val=x*v,sat=.35,teinte=G[i],relief=1.1,usure=0,bruit=.12,crasse=.8,crasse_d=1.8,crasse_c=(.035,.032,.026)) for i,x in enumerate((2.4,2.1,2.7,1.9,2.3))]
def mortier(l,h,z=-1.0,v=.85): boite(-2,-2,-4.5,l+2,h+2,z,matiere('mortier','Concrete044D',12,val=v,sat=.6,teinte=(1,.94,.84),relief=1.4,crasse=.3),0)
def murs_pierre(l,h,rangs,ps,graine,larg=(11,21),bosselure=((5,1.7),(1.6,.32)),haut=(.1,1.7),doubles=.22,joint=.3,biseau=1.8):
    random.seed(graine); s=sum(rangs); y=0
    for hr in [r*h/s for r in rangs]:
        ls=[]; t=0
        while t<l-3: w=random.uniform(*larg); ls.append(w); t+=w
        ls=[w*l/t for w in ls]; dec=random.uniform(0,ls[0]); x=-dec
        for i,w in enumerate(ls+[ls[0]]):      # la première pierre revient à droite : raccord d'une pièce à l'autre
            graine2=(i%len(ls)); random.seed(graine*1000+int(y*10)*37+graine2)
            double=random.random()<doubles and hr>6; m=random.choice(ps)
            for k in range(2 if double else 1):
                hh=hr/2 if double else hr; y0=y+k*hh
                o=boite(x+joint,y0+joint,-3,x+w-joint,y0+hh-joint,random.uniform(*haut),m if k==0 else random.choice(ps),biseau,5,0,'x',(random.uniform(-.05,.05),random.uniform(-.04,.04))); bosse(o,bosselure,4,True)
            x+=w
        random.seed(graine*77+int(y*10)); y+=hr
def f_stone(f):
    if f=='wall': l,h=scene(f,soleil=3.4,ciel=.55); mortier(l,h,-2.0,.5); murs_pierre(l,h,[12.4,10.2,13.6,11.8],roches(),31)
    elif f=='side': l,h=scene(f,soleil=3.4,ciel=.55); mortier(l,h,-2.0,.5); murs_pierre(l,h,[10.6,13.2,11.4,12.8],roches(.95),58)
    elif f in('floor','foundation_top','ramp'):
        l,h=scene(f,soleil=2.8); mortier(l,h,-.55,.7); murs_pierre(l,h,{'floor':[11,13,10,13],'foundation_top':[12,10,13,12],'ramp':[7,8,7.5,8.5,7,8]}[f],dalles(1.0),{'floor':12,'foundation_top':44,'ramp':71}[f],(11,19),((6,.7),(1.4,.25)),(0,.45),.06,.16,1.0)
    elif f=='floor_under': l,h=scene(f,soleil=2.6); mortier(l,h,-.6,.5); murs_pierre(l,h,[12,11,13,12],dalles(.75),93,(11,19),((5,.8),(1.4,.3)),(0,.5),.08,.16,1.0)
    elif f=='foundation_side': l,h=scene(f,soleil=3.4,ciel=.55); mortier(l,h,-2.0,.5); murs_pierre(l,h,[8.8,7.2],roches(.98),17,(11,20),doubles=0)
    elif f=='skirt': l,h=scene(f,soleil=3.2,ciel=.55); mortier(l,h,-2.0,.4); murs_pierre(l,h,[11.4,9.8,10.8],roches(.8),29)
    elif f=='door':
        l,h=scene(f); fond(l,h); ms=bois(.8); planches(l,h,'y',ms,16,larg=(3.8,4.3),jeu=.34,coupes=0,bords=.3,dz=.25); fer=ferraille(.55)
        for y in (4.2,24.3): 
            boite(.4,y,-.2,15.6,y+2.6,1.1,fer,.25,2)
            for x in (2.2,6,10,13.8): tete(x,y+1.3,1.1,.5,fer,.4)
    elif f in('trim','beam','post'):
        l,h=scene(f,soleil=2.8); fond(l,h); ps=dalles(1.05); random.seed({'trim':1,'beam':2,'post':3}[f])
        o=boite(.1,.1,-3,15.9,15.9,0,ps[{'trim':2,'beam':0,'post':4}[f]],.55,3); bosse(o,((4,.6),(1.0,.3)),5,True)
    elif f=='post_top': l,h=scene(f,soleil=2.8); fond(l,h); o=boite(.05,.05,-3,7.95,7.95,0,dalles(1.05)[2],.4,3); bosse(o,((3,.4),(.8,.2)),5,True)
    else: return False
    return True
# ------------------------------------------------------------------ tôle
def ferraille(v=.75,sat=.7): return matiere('fer%.2f'%v,'Metal022',30,val=v,sat=sat,usure=.7,usure_c=(.5,.47,.42),crasse=.6,metal=.45,rug=.5,relief=.7)
def toles():
    return [matiere('t1','CorrugatedSteel007C',40,val=.95,sat=.55,relief=0,crasse=.55,crasse_d=2,metal=.3,rug=.55,bruit=.1),matiere('t2','Metal041B',34,val=.85,sat=.8,relief=.6,crasse=.55,crasse_d=2,metal=.3,rug=.55,bruit=.15),matiere('t3','Metal022',34,val=1.1,sat=.8,relief=.6,crasse=.55,crasse_d=2,metal=.35,rug=.5,bruit=.15),matiere('t4','Metal041C',34,val=1.0,sat=.75,relief=.6,crasse=.55,crasse_d=2,metal=.3,rug=.55,bruit=.15)]
def ondulee(x0,y0,x1,y1,z,m,pas=2.0,amp=.42,vert=True):
    import bmesh
    me=bpy.data.meshes.new('o'); bm=bmesh.new(); n=int((x1-x0 if vert else y1-y0)/pas*12); pts=[]
    for i in range(n+1):
        t=i/n; a=(x0+(x1-x0)*t) if vert else (y0+(y1-y0)*t); h=z+amp*math.sin(a*2*math.pi/pas)
        pts.append([bm.verts.new((a,y0,h)),bm.verts.new((a,y1,h))] if vert else [bm.verts.new((x0,a,h)),bm.verts.new((x1,a,h))])
    uv=bm.loops.layers.uv.new('u')
    for i in range(n):
        f=bm.faces.new((pts[i][0],pts[i+1][0],pts[i+1][1],pts[i][1]) if vert else (pts[i][0],pts[i][1],pts[i+1][1],pts[i+1][0])); f.smooth=True
        for lo in f.loops: lo[uv].uv=(lo.vert.co.x,lo.vert.co.y)
    bm.to_mesh(me); me.materials.append(m); o=bpy.data.objects.new('o',me); bpy.context.scene.collection.objects.link(o); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.22; return o
def rivets(pts,z,m,r=.42):
    if callable(m): m=m()
    for x,y in pts: tete(x,y,z,r,m,r*.95)
def larmee(l,h,mat,v,sat,graine,joints,riv):
    m=[matiere('l%d'%i,mat,38,val=v*(1+.1*i),sat=sat,relief=2.2,crasse=.7,crasse_d=1.6,metal=.3,rug=.45,bruit=.1,rouille=.6) for i in range(3)]; random.seed(graine)
    for x0,y0,x1,y1 in joints:
        boite(x0+.16,y0+.16,-2,x1-.16,y1-.16,random.uniform(-.1,.12),random.choice(m),.22,2)
        rivets([(x,y) for x in (x0+1.2,x1-1.2) for y in (y0+1.2,y1-1.2)],.12,riv,.45)
def f_metal(f):
    riv=lambda: simple('r',(.34,.32,.29),.45,.6)   # créée après la scène, qui remet tout à zéro
    if f=='wall':
        l,h=scene(f,soleil=2.4,ciel=.9); fond(l,h,-3); t=toles()
        ondulee(-1,24,17,49,-.6,t[1]); ondulee(16,24.5,33,49,-.1,t[0]); ondulee(32,23,49,49,-.6,t[2]); ondulee(-1,-1,24.5,24.2,.3,t[3],vert=False); ondulee(23.5,-1,49,24,.8,t[1],vert=False)
        rivets([(x,20) for x in (1.8,12,22.4,25.6,36,46.4)]+[(x,6) for x in (1.8,12,22.4,25.6,36,46.4)],1.3,riv); rivets([(x,28) for x in (1.5,8,15,17.5,24.5,31.5,33.5,40.5,47)]+[(x,40.6) for x in (1.5,8,15,17.5,24.5,31.5,33.5,40.5,47)],.8,riv)
    elif f=='side':
        l,h=scene(f,soleil=2.4,ciel=.9); fond(l,h,-3); t=toles(); ondulee(-1,-1,16.5,49,-.5,t[2]); ondulee(15.5,-1,33,49,0,t[1]); ondulee(32,-1,49,49,-.5,t[3]); rivets([(x,y) for y in (3,24,45) for x in (2,9,16.5,24,32.5,40,46.5)],.8,riv)
    elif f in('floor','foundation_top','ramp'):
        l,h=scene(f,soleil=2.6,ciel=.85); fond(l,h,-3); g={'floor':[(0,0,20,24),(20,0,48,24),(0,24,29,48),(29,24,48,48)],'foundation_top':[(0,0,24,24),(24,0,48,24),(0,24,24,48),(24,24,48,48)],'ramp':[(0,0,24,24),(24,0,48,24),(0,24,17,48),(17,24,48,48)]}[f]
        larmee(l,h,'DiamondPlate008D',1.9,.8,{'floor':1,'foundation_top':2,'ramp':3}[f],g,riv)
    elif f=='floor_under':
        l,h=scene(f,soleil=2.4,ciel=.8); fond(l,h,-3); t=toles(); ondulee(-1,-1,49,49,-.6,t[3],3.0,.55); 
    elif f=='foundation_side':
        l,h=scene(f,soleil=2.4,ciel=.85); fond(l,h,-3); t=toles(); random.seed(5)
        for i,(x0,x1) in enumerate(((0,17),(17,31),(31,48))): boite(x0+.16,.16,-2,x1-.16,15.84,random.uniform(-.15,.2),t[(1,2,3)[i]],.3,2); rivets([(x,y) for x in (x0+1.5,(x0+x1)/2,x1-1.5) for y in (1.6,14.4)],.2,riv,.46)
    elif f=='skirt': f_beton(f)
    elif f=='door':
        l,h=scene(f,soleil=2.4,ciel=.85); fond(l,h,-3); t=ferraille(1.0,.75); boite(.2,.2,-2,15.8,31.8,0,t,.3,2); ondulee(2.2,2.4,13.8,29.6,.35,toles()[1],1.9,.3); b=ferraille(.6,.7)
        for y in (3.0,15.2,26.4): boite(.9,y,-.2,15.1,y+2.4,1.3,b,.3,2); rivets([(x,y+1.2) for x in (2.4,8,13.6)],1.3,riv,.42)
    elif f in('trim','beam','post','post_top'):
        l,h=scene(f,soleil=2.5,ciel=.85); fond(l,h,-3); m=ferraille(1.0,.75); e=16 if f!='post_top' else 8
        boite(.08,.08,-2,e-.08,e-.08,0,m,.35,2)
        if f in('beam','post'): rivets([(x,y) for x in (4,12) for y in (4,12)] if f=='post' else [(x,y) for x in (4,12) for y in (2,6,10,14)],.05,riv,.55)
        if f=='post_top': tete(4,4,0,1.2,riv(),.7,6,False)
    else: return False
    return True
def f_beton(f,v=.9):
    l,h=scene(f,soleil=2.4,ciel=.8); fond(l,h,-3); m=[matiere('be%d'%i,'Concrete030' if i else 'Concrete042A',40+6*i,val=v*(1.5 if i else 1.15),sat=.5,teinte=(1,.97,.92),relief=1.2,crasse=.6,crasse_d=1.5,bruit=.08) for i in range(2)]; random.seed(4)
    for j in range(2):
        for x0,x1 in ((0,24),(24,48)) if j==0 else ((0,12),(12,36),(36,48)): boite(x0+.12,j*16+.12,-2,x1-.12,j*16+15.88,random.uniform(-.08,.08),random.choice(m),.35,2)
# ------------------------------------------------------------------ blindé
def blindes(v=1.0): return [matiere('b%d'%i,'Metal021',30+5*i,val=x*v,sat=.45,teinte=(.96,1.0,.90),relief=1.0,usure=1,usure_c=(.60,.60,.56),bruit=.2,crasse=.95,crasse_d=2.6,crasse_c=(.012,.011,.009),metal=.35,rug=.5,rouille=.75) for i,x in enumerate((.72,.58,.84))]
def plaques(grille,p,bo,graine,relief=True,r=1.0):
    """Plaques d'acier : tôle épaisse au chanfrein franc, cordon clair sur le pourtour, tôle rapportée au milieu, boulons à rondelle."""
    random.seed(graine); bord=matiere('bord','Metal021',20,val=1.05,sat=.3,relief=1,usure=1,usure_c=(.75,.75,.7),bruit=.1,crasse=.8,crasse_d=1.2,metal=.45,rug=.42)
    for x0,y0,x1,y1 in grille:
        z=random.uniform(-.3,.5); m=random.choice(p); boite(x0+.3,y0+.3,-3,x1-.3,y1-.3,z,m,.95,3)
        e=.62
        for a in ((x0+1.2,y0+1.2,x1-1.2,y0+1.2+e),(x0+1.2,y1-1.2-e,x1-1.2,y1-1.2),(x0+1.2,y0+1.2,x0+1.2+e,y1-1.2),(x1-1.2-e,y0+1.2,x1-1.2,y1-1.2)): boite(a[0],a[1],z-.5,a[2],a[3],z+.22,bord,.2,2)
        for x,y in ((x0+3.4,y0+3.4),(x1-3.4,y0+3.4),(x0+3.4,y1-3.4),(x1-3.4,y1-3.4)): tete(x,y,z,r*1.45,m,.22,20,False); tete(x,y,z+.2,r,bo,.75,6,False)
        if relief and x1-x0>14 and y1-y0>14:
            boite(x0+5.6,y0+5.6,-1,x1-5.6,y1-5.6,z+.95,random.choice(p),.5,3)
            for k in range(int((x1-x0-14)//4)+1):
                for y in (y0+6.6,y1-6.6): tete(x0+7+k*4,y,z+.95,.34,bo,.3)
def f_armored(f):
    def bo(): return matiere('bo','Metal021',12,val=1.25,sat=.25,usure=1,usure_c=(.8,.8,.76),crasse=.7,crasse_d=1.2,metal=.5,rug=.38)
    k=dict(soleil=3.6,ciel=.6)
    if f=='wall': l,h=scene(f,**k); fond(l,h,-1.8); plaques([(0,0,24,24),(24,0,48,24),(0,24,16,48),(16,24,48,48)],blindes(),bo(),3)
    elif f=='side': l,h=scene(f,**k); fond(l,h,-1.8); plaques([(0,0,17,16),(17,0,48,16),(0,16,30,32),(30,16,48,32),(0,32,20,48),(20,32,48,48)],blindes(),bo(),7)
    elif f in('floor','foundation_top','ramp'):
        l,h=scene(f,**k); fond(l,h,-3); g={'floor':[(0,0,24,24),(24,0,48,24),(0,24,24,48),(24,24,48,48)],'foundation_top':[(0,0,30,24),(30,0,48,24),(0,24,18,48),(18,24,48,48)],'ramp':[(0,0,24,24),(24,0,48,24),(0,24,30,48),(30,24,48,48)]}[f]
        larmee(l,h,'DiamondPlate008C',1.5,.5,{'floor':4,'foundation_top':5,'ramp':6}[f],g,bo())
    elif f=='floor_under': l,h=scene(f,**k); fond(l,h,-1.8); plaques([(0,0,24,48),(24,0,48,48)],blindes(.85),bo(),9,False)
    elif f=='foundation_side': l,h=scene(f,**k); fond(l,h,-1.8); plaques([(0,0,16,16),(16,0,32,16),(32,0,48,16)],blindes(),bo(),11,False)
    elif f=='skirt': f_beton(f,.8)
    elif f=='door':
        l,h=scene(f,**k); fond(l,h,-2); p=blindes(1.0); b=bo(); boite(.2,.2,-2,15.8,31.8,0,p[0],.7,3); boite(2.4,2.4,-1,13.6,13.4,1.1,p[2],.7,3); boite(2.4,15.2,-1,13.6,23.8,1.1,p[1],.7,3); boite(2.4,29.2,-1,13.6,30.8,.9,p[2],.4,2)
        for x in (1.2,14.8):
            for y in (1.4,8.5,16,23.5,30.4): tete(x,y,.0,.55,b,.45,6,False)
        for y in (4.6,11.2): boite(3.4,y-.5,0,12.6,y+.5,1.5,p[0],.25,2)
    elif f in('trim','beam','post','post_top'):
        l,h=scene(f,**k); fond(l,h,-3); e=16 if f!='post_top' else 8; boite(.08,.08,-2,e-.08,e-.08,0,blindes(1.05)[{'trim':0,'beam':2,'post':1,'post_top':0}[f]],.5,3); b=bo()
        if f=='post': [tete(x,y,0,.8,b,.5,6,False) for x in (4,12) for y in (4,12)]
        if f=='beam': [tete(x,y,0,.7,b,.5,6,False) for x in (4,12) for y in (2,6,10,14)]
        if f=='post_top': tete(4,4,0,1.4,b,.8,6,False)
    else: return False
    return True

# ------------------------------------------------------------------ branches (palier 1) : tout se raccorde de gauche à droite
def tube(f,r,m,x0,x1,n=64,k=10,vert=False,ech=None,bouts=False):
    """Branche le long de x (ou de y si vert) : f(t) -> (autre axe, z), r(t) -> rayon ; écorce dans le sens de la branche."""
    import bmesh
    me=bpy.data.meshes.new('t'); bm=bmesh.new(); uv=bm.loops.layers.uv.new('u'); an=[]
    for i in range(n+1):
        t=x0+(x1-x0)*i/n; a,z=f(t); q=r(t); ligne=[]
        for j in range(k):
            g=2*math.pi*j/k; da,dz=q*math.cos(g),q*math.sin(g); ligne.append(bm.verts.new((a+da,t,z+dz) if vert else (t,a+da,z+dz)))
        an.append((t,q,ligne))
    for (t0,q0,A),(t1,q1,B) in zip(an,an[1:]):
        for j in range(k):
            fa=bm.faces.new((A[j],A[(j+1)%k],B[(j+1)%k],B[j])); fa.smooth=True
            c=2*math.pi*max(q0,q1)
            for lo,(jj,tt) in zip(fa.loops,((j,t0),(j+1,t0),(j+1,t1),(j,t1))): lo[uv].uv=(jj/k*c,tt)
    if bouts:
        for A in (an[0][2],an[-1][2]):
            fa=bm.faces.new(A); fa.material_index=1
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); me.materials.append(m)
    if bouts: me.materials.append(bouts)
    o=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(o); return o
def onde(amp,P=48,h=3):
    c=[(random.uniform(-1,1)*amp/(k**1.1),random.uniform(0,6.28),k) for k in range(1,h+1)]
    return lambda t: sum(a*math.sin(2*math.pi*k*t/P+p) for a,p,k in c)
def ecorces(v=1.0):
    T=[(1,.90,.78),(1,.86,.72),(1,.94,.86),(1,.84,.68)]
    return [matiere('ec%d'%i,n,e,val=x*v,sat=.75,teinte=T[i],relief=1.5,bruit=.28,crasse=.93,crasse_d=1.5,crasse_c=(.012,.009,.006),usure=0) for i,(n,e,x) in enumerate((('Bark014',9,1.7),('Bark003',6,1.45),('Bark014',7,1.25),('Bark002',6,1.35)))]
def coupe(): return simple('coupe',(.40,.27,.14),.8)
def branches(l,h,ms,graine,y0,y1,r=(.62,1.15),z=(-1.5,-.2),tasse=1.62,vert=False,P=48,amp=.5):
    random.seed(graine); y=y0
    while y<y1:
        q=random.uniform(*r); zz=random.uniform(*z); o1,o2,o3=onde(amp,P),onde(.3,P),onde(.09,P); c=y+q*.8
        tube(lambda t,o1=o1,o2=o2,c=c,zz=zz: (c+o1(t),zz+o2(t)),lambda t,q=q,o3=o3: q*(1+o3(t)),random.choice(ms),-3,(h if vert else l)+3,vert=vert); y+=q*tasse
def liens(points,m,R=1.35,r=.26):
    """Cordes en croix autour des croisements."""
    for x,y,z in points:
        for k in (-1,1):
            for d in (-.42,0,.42):
                bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=22,minor_segments=6,location=(x+d*k*.7,y+d*.7,z),rotation=(math.pi/2,0,k*math.pi/4)); bpy.context.object.data.materials.append(m); bpy.ops.object.shade_smooth()
def corde(): return simple('corde',(.36,.28,.17),.9)
def lisses(l,h,ms,graine,xs,ys,z=1.0,r=1.0):
    random.seed(graine); c=corde()
    for x in xs:
        o1,o2=onde(.45,h),onde(.2,h); tube(lambda t,x=x,o1=o1,o2=o2: (x+o1(t),z+o2(t)),lambda t: r,random.choice(ms),-3,h+3,vert=True)
        liens([(x+o1(y),y,z-.35) for y in ys],c)
def cernes(l,h,r=3.75):
    """Bout de rondin coupé : cernes, fentes, écorce autour."""
    m=bpy.data.materials.new('cernes'); m.use_nodes=True; n=m.node_tree.nodes; L=m.node_tree.links; b=n['Principled BSDF']; co=n.new('ShaderNodeTexCoord'); w=n.new('ShaderNodeTexWave'); w.wave_type='RINGS'; w.rings_direction='Z'; w.inputs['Scale'].default_value=.62; w.inputs['Distortion'].default_value=1.6; w.inputs['Detail'].default_value=3; w.inputs['Detail Scale'].default_value=1.2
    mp=n.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(-l/2-.35,-h/2+.25,0); g=n.new('ShaderNodeNewGeometry'); L.new(g.outputs['Position'],mp.inputs[0]); L.new(mp.outputs[0],w.inputs['Vector']); cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.23,.135,.065,1); cr.color_ramp.elements[1].color=(.50,.35,.19,1); L.new(w.outputs[0],cr.inputs[0]); L.new(cr.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.85
    ec=ecorces(.8)[0]; boite(-1,-1,-3,l+1,h+1,-.6,ec,0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r+.35,depth=3,location=(l/2,h/2,-1.6)); bpy.context.object.data.materials.append(ec)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r-.15,depth=3,location=(l/2,h/2,-1.35)); o=bpy.context.object; o.data.materials.append(m); md=o.modifiers.new('b','BEVEL'); md.width=.18; md.segments=3
    f=simple('fente',(.02,.012,.006),1); random.seed(3)
    for a in (.4,2.3,4.4): x,y=l/2+.35,h/2-.25; d=random.uniform(1.2,2.4); boite(x+d/2*math.cos(a)-d/2,y+d/2*math.sin(a)-.05,.02,x+d/2*math.cos(a)+d/2,y+d/2*math.sin(a)+.05,.165,f,0,1,a)
def f_twig(f):
    k=dict(soleil=3.0,ciel=.75)
    if f=='wall':       # 6 fagots de 8 de haut, éclairés au milieu, sombres dans les creux
        l,h=scene(f,**k); fond(l,h,-3); ms=ecorces(); random.seed(12)
        for i in range(6):
            yc=4+8*i
            for j in range(9):
                a=-1.32+2.64*j/8+random.uniform(-.09,.09); q=random.uniform(.58,.98); o1,o2,o3=onde(.42),onde(.28),onde(.09)
                tube(lambda t,yc=yc,a=a,o1=o1,o2=o2: (yc+3.25*math.sin(a)+o1(t),-1.5+2.1*math.cos(a)+o2(t)),lambda t,q=q,o3=o3: q*(1+o3(t)),random.choice(ms),-3,51)
            c=corde()
            for x in (6+random.uniform(0,10),30+random.uniform(0,10)):
                for d in (-.62,0,.62): bpy.ops.mesh.primitive_torus_add(major_radius=3.55,minor_radius=.33,major_segments=40,minor_segments=6,location=(x+d,yc,-1.7),rotation=(0,math.pi/2,random.uniform(-.05,.05))); bpy.context.object.scale=(.82,1,1); bpy.context.object.data.materials.append(c); bpy.ops.object.shade_smooth()
    elif f in('floor','foundation_top','ramp','side'):
        l,h=scene(f,**k); fond(l,h,-3.4); ms=ecorces(1.0); g={'floor':31,'foundation_top':47,'ramp':63,'side':79}[f]; branches(l,h,ms,g,-.4,48.4); lisses(l,h,ms,g+1,(7.5,24,40.5),(6,18,30,42))
    elif f=='floor_under': l,h=scene(f,**k); fond(l,h,-3.4); branches(l,h,ecorces(.85),95,-.4,48.4)
    elif f=='foundation_side': l,h=scene(f,**k); fond(l,h,-3.4); ms=ecorces(); branches(l,h,ms,5,-.4,16.4); lisses(l,h,ms,6,(7.5,24,40.5),(4,12))
    elif f=='skirt': l,h=scene(f,**k); fond(l,h,-3.4); branches(l,h,ecorces(.8),8,-.4,32.4,r=(.8,1.4))
    elif f=='door':
        l,h=scene(f,**k); fond(l,h,-3.4); ms=ecorces(); co=coupe(); branches(l,h,ms,15,.6,15.2,r=(.55,.9),z=(-1.6,-.9),vert=True,P=64,amp=.35); random.seed(9); c=corde()
        for x in (1.05,14.95): tube(lambda t,x=x: (x,0),lambda t: .95,ms[0],.2,31.8,vert=True,bouts=co)
        for y in (1.05,30.95): tube(lambda t,y=y: (y,.1),lambda t: .95,ms[2],.2,15.8,bouts=co)
        for y in (5.6,25.6): o1=onde(.2,32); tube(lambda t,y=y,o1=o1: (y+o1(t),.9),lambda t: .85,ms[1],.6,15.4,bouts=co)
        tube(lambda t: (5.6+20*(t-1.8)/12.4,1.5),lambda t: .75,ms[3],1.8,14.2)
        liens([(x,y,.35) for x in (1.3,14.7) for y in (5.6,25.6)],c,1.3,.22)
    elif f in('trim','post'):
        l,h=scene(f,**k); fond(l,h,-9); m=matiere('ro','Bark001' if f=='post' else 'Bark002',15 if f=='post' else 9,val=.62 if f=='post' else 1.0,sat=.5 if f=='post' else .7,teinte=(1,.82,.64) if f=='post' else (1,.88,.76),relief=1.6,crasse=.9,crasse_d=1.8,crasse_c=(.012,.009,.006),usure=0); random.seed(3)
        o1=onde(.12,16,2); o=tube(lambda t: (8,-8.6),lambda t: 9.0*(1+o1(t)*.12),m,-2,18,n=80,k=96,vert=True); bosse(o,((2.4,.9),(.8,.35)),1,True)
    elif f=='beam':      # les petits bâtons n'en prennent que le bord du haut : écorce égale partout
        l,h=scene(f,**k); m=matiere('po','Bark002',8,val=1.0,sat=.7,teinte=(1,.88,.76),relief=1.8,crasse=.9,crasse_d=1.6,crasse_c=(.012,.009,.006),usure=0)
        o=boite(-1,-1,-3,17,17,0,m,0,1,0,'y'); bosse(o,((2.6,.8),(.8,.3)),5,True)
    elif f=='post_top': l,h=scene(f,**k); cernes(l,h)
    elif f=='straw_end':
        l,h=scene(f,**k); fond(l,h,-3); ms=ecorces(.9); co=coupe(); random.seed(17); P=[]
        for _ in range(4000):
            q=random.choice((1.5,1.25,1.0,.8,.6)); x,y=random.uniform(0,16),random.uniform(0,16)
            if all((min(abs(x-u),16-abs(x-u)))**2+(min(abs(y-v),16-abs(y-v)))**2>(q+w)**2*.93 for u,v,w in P): P.append((x,y,q))
        for x,y,q in P:
            z=random.uniform(-.9,0)
            for dx in (-16,0,16):
                for dy in (-16,0,16):
                    if -2<x+dx<18 and -2<y+dy<18:
                        for rr,zz,m in ((q,z-.12,ms[int(x*7)%4]),(q*.8,z,co)):
                            bpy.ops.mesh.primitive_cylinder_add(vertices=18,radius=rr,depth=3,location=(x+dx,y+dy,zz-1.5)); bpy.context.object.data.materials.append(m)
    else: return False
    return True
FAIRE={'twig':f_twig,'wood':f_wood,'stone':f_stone,'metal':f_metal,'armored':f_armored}
def finir(f):
    from PIL import Image,ImageFilter
    d=O/PAL; g=d/(f+'_grand.png'); l,h=TAILLE[f]; t=(l*4,h*4)
    im=Image.open(g).convert('RGB').resize(t,Image.LANCZOS).filter(ImageFilter.UnsharpMask(.8,70,0)); a=np.asarray(im).astype(float)/255
    lum=(a@[.299,.587,.114]).mean(); c=CLARTE[PAL]*(.86 if f in('floor_under','skirt') else 1); 
    a=(a*np.array(VOILE.get(PAL,(1,1,1)))).clip(0,1); l=(a@[.299,.587,.114])[...,None]; ch=a-l; m=ch.mean((0,1))
    if f not in('door','post_top','straw_end','skirt'):   # toutes les faces d'un palier tirent vers la teinte de son mur
        w=O/PAL/'wall_grand.png'
        if w.exists():
            q=np.asarray(Image.open(w).convert('RGB').resize((96,96),Image.BOX)).astype(float)/255*np.array(VOILE.get(PAL,(1,1,1))); r=(q-(q@[.299,.587,.114])[...,None]).mean((0,1)); cible=m*.35+r*.65
        else: cible=m
    else: cible=m
    a=(l+cible*TEINTE[PAL][1]+(ch-m)*TEINTE[PAL][0]).clip(0,1)
    for _ in range(3): gam=math.log(c)/math.log(max(.02,(a@[.299,.587,.114]).mean())); a=a**gam
    Image.fromarray((a.clip(0,1)*255).round().astype('uint8')).save(d/(f+'.png')); print(PAL,f,'clarté',round(lum,3),'->',round((a@[.299,.587,.114]).mean(),3),flush=True)
(O/PAL).mkdir(parents=True,exist_ok=True)
for f in (VOULU or [x for x in TAILLE if x!='straw_end' or PAL=='twig']):
    if SEUL_FINIR:
        if (O/PAL/(f+'_grand.png')).exists(): finir(f)
    elif FAIRE[PAL](f): rendre(O/PAL/(f+'_grand.png')); finir(f)
