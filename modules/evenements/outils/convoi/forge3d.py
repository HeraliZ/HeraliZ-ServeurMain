"""Atelier des véhicules du convoi : pièces décrites en mètres (x vers l'avant, y vers la gauche, z en haut), vraies matières (photos CC0), une version détaillée
(biseaux, boulons, soudures) et une version de jeu (les mêmes pièces sans les petits détails) dont l'image est cuite d'après la première."""
import bpy, bmesh, math, random, os, sys, time
from mathutils import Vector, Matrix
from pathlib import Path
import numpy as np
S=Path(os.environ.get('ATELIER','.'))
MAT=Path(os.environ.get('MATIERES','matieres'))
FILS=int(os.environ.get('FILS','2'))
PIECES=[]
GROUPE='caisse'
def groupe(g):
    global GROUPE; GROUPE=g
def neuf():
    bpy.ops.wm.read_factory_settings(use_empty=True); PIECES.clear(); MATIERES.clear(); groupe('caisse')
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.render.threads_mode='FIXED'; s.render.threads=FILS
    s.view_settings.view_transform='Standard'; s.view_settings.look='None'; s.cycles.use_denoising=True; s.cycles.max_bounces=4
    return s
# ------------------------------------------------------------------ matières
MATIERES={}
def srvb(h): h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
def matiere(nom,coul,photo=None,echelle=1.0,force=.55,rug=.7,metal=0.0,usure=0.0,usure_c='#8d8b80',crasse=.55,boue=0.0,poussiere=0.0,rouille=0.0,relief=.6,tache=.12,lum=None,trame=0.0,bh=(1.12,.42)):
    """Peinture ou matière : teinte nuancée par une photo (projetée par les trois axes), arêtes usées, creux sales, boue en bas, poussière dessus."""
    if nom in MATIERES: return MATIERES[nom]
    m=bpy.data.materials.new(nom); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; MATIERES[nom]=m
    if lum:
        b.inputs['Base Color'].default_value=(*srvb(coul),1); b.inputs['Emission Color'].default_value=(*srvb(coul),1); b.inputs['Emission Strength'].default_value=lum; b.inputs['Roughness'].default_value=.3; return m
    co=N.new('ShaderNodeNewGeometry'); pos=co.outputs['Position']
    def bruit(e,d=6,r=.6,p=None):
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=e; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=r; L.new(p or pos,n.inputs['Vector']); return n.outputs[0]
    def plage(v,a,b_,c=0,d=1):
        q=N.new('ShaderNodeMapRange'); L.new(v,q.inputs[0]); q.inputs[1].default_value=a; q.inputs[2].default_value=b_; q.inputs[3].default_value=c; q.inputs[4].default_value=d; q.clamp=True; return q.outputs[0]
    def mel(f,a,c,genre='MIX'):
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=genre
        if isinstance(f,(int,float)): x.inputs[0].default_value=f
        else: L.new(f,x.inputs[0])
        for i,v in ((6,a),(7,c)):
            if isinstance(v,tuple): x.inputs[i].default_value=(*v,1)
            else: L.new(v,x.inputs[i])
        return x.outputs[2]
    def fois(a,c):
        x=N.new('ShaderNodeMath'); x.operation='MULTIPLY'
        for i,v in enumerate((a,c)):
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: L.new(v,x.inputs[i])
        return x.outputs[0]
    def clarte(c,v):
        hv=N.new('ShaderNodeHueSaturation'); L.new(v,hv.inputs['Value']); L.new(c,hv.inputs['Color']); return hv.outputs[0]
    c=N.new('ShaderNodeRGB'); c.outputs[0].default_value=(*srvb(coul),1); c=c.outputs[0]
    mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/echelle,)*3; L.new(pos,mp.inputs[0])
    def photo_(suf,lin):
        f=list((MAT/photo).glob('*_'+suf+'.jpg'))
        if not f: return None
        t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(str(f[0]),check_existing=True); t.projection='BOX'; t.projection_blend=.25
        if lin: t.image.colorspace_settings.name='Non-Color'
        L.new(mp.outputs[0],t.inputs[0]); return t.outputs[0]
    if photo:   # la photo ne donne que ses nuances, ramenées autour de 1
        p=photo_('Color',False); g=N.new('ShaderNodeRGBToBW'); L.new(p,g.inputs[0]); r=N.new('ShaderNodeMath'); r.operation='DIVIDE'; L.new(g.outputs[0],r.inputs[0]); r.inputs[1].default_value=moyenne(photo)
        cl=N.new('ShaderNodeMath'); cl.operation='MINIMUM'; L.new(r.outputs[0],cl.inputs[0]); cl.inputs[1].default_value=1.7
        cb=N.new('ShaderNodeCombineColor'); [L.new(cl.outputs[0],cb.inputs[i]) for i in range(3)]; c=mel(force,c,mel(1.0,c,cb.outputs[0],'MULTIPLY'))
    if tache: c=clarte(c,plage(bruit(1.3,4),.3,.7,1-tache,1+tache))
    if trame:
        a=[]
        for d in ('X','Z'):
            w=N.new('ShaderNodeTexWave'); w.bands_direction=d; w.inputs['Scale'].default_value=26; w.inputs['Distortion'].default_value=2; w.inputs['Detail'].default_value=1; L.new(pos,w.inputs['Vector']); a.append(plage(w.outputs[1],0,1,1-trame,1+trame*.4))
        c=clarte(c,fois(a[0],a[1]))
    sx=N.new('ShaderNodeSeparateXYZ'); L.new(pos,sx.inputs[0]); nz=N.new('ShaderNodeSeparateXYZ'); L.new(co.outputs['Normal'],nz.inputs[0])
    if rouille: c=mel(fois(plage(bruit(5.5,9,.7),.58,.66),rouille),c,srvb('#6b3f25'))
    if usure:
        bv=N.new('ShaderNodeBevel'); bv.inputs['Radius'].default_value=.022; bv.samples=6; d=N.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L.new(bv.outputs[0],d.inputs[0]); L.new(co.outputs['True Normal'],d.inputs[1])
        i=N.new('ShaderNodeMath'); i.operation='SUBTRACT'; i.inputs[0].default_value=1; L.new(d.outputs['Value'],i.inputs[1]); c=mel(fois(plage(fois(i.outputs[0],plage(bruit(16,6,.7),.35,.65)),.01,.10),usure),c,srvb(usure_c))
        c=mel(fois(plage(bruit(26,8,.75),.70,.73),usure*.8),c,srvb('#4a3d2e'))      # éclats de peinture
    if crasse:
        ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.16; ao.samples=8; c=mel(plage(ao.outputs['AO'],.30,.95,crasse,0),c,srvb('#1c1812'))
    if boue:
        z=N.new('ShaderNodeMath'); z.operation='ADD'; L.new(sx.outputs[2],z.inputs[0]); L.new(plage(bruit(3.2,7,.65),.25,.75,-.34,.34),z.inputs[1]); c=mel(fois(plage(z.outputs[0],bh[0],bh[1]),boue),c,mel(plage(bruit(9,6),.35,.65),srvb('#6e5e46'),srvb('#574833')))
    if poussiere:
        c=mel(fois(plage(nz.outputs[2],.45,.95),fois(plage(bruit(2.1,6,.6),.25,.75,.45,1),poussiere)),c,srvb('#a0977d'))
        ma=N.new('ShaderNodeMapping'); ma.inputs['Scale'].default_value=(9,9,.7); L.new(pos,ma.inputs[0]); c=mel(fois(plage(bruit(1,4,.6,ma.outputs[0]),.56,.76),poussiere*.45),c,srvb('#8d8468'))   # coulures
    L.new(c,b.inputs['Base Color']); b.inputs['Roughness'].default_value=rug; b.inputs['Metallic'].default_value=metal
    if photo and relief:
        h=photo_('Displacement',True)
        if h: bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=relief*.3; bu.inputs['Distance'].default_value=.004; L.new(h,bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal'])
    return m
MOYENNES={}
def moyenne(photo):
    if photo in MOYENNES: return MOYENNES[photo]
    i=bpy.data.images.load(str(next((MAT/photo).glob('*_Color.jpg'))),check_existing=True); a=np.empty(len(i.pixels),np.float32); i.pixels.foreach_get(a); a=a.reshape(-1,4)[:,:3]
    a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); MOYENNES[photo]=float((a@np.array([.2126,.7152,.0722])).mean()); return MOYENNES[photo]
# ------------------------------------------------------------------ pièces
def objet(nom,V,F,m,biseau=0.0,seg=2,jeu=True,lisse=False,angle=35,groupe_=None):
    me=bpy.data.meshes.new(nom); me.from_pydata([tuple(v) for v in V],[],F); me.validate(); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    for x in (m if isinstance(m,(list,tuple)) else [m]): me.materials.append(x)
    o=bpy.data.objects.new(nom,me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth=lisse
    if biseau: d=o.modifiers.new('b','BEVEL'); d.width=biseau; d.segments=seg; d.limit_method='ANGLE'; d.angle_limit=math.radians(angle)
    o['jeu']=1 if jeu else 0; o['groupe']=groupe_ or GROUPE; PIECES.append(o); return o
def boite(x0,y0,z0,x1,y1,z1,m,biseau=.012,**k):
    V=[(x,y,z) for z in (z0,z1) for y in (y0,y1) for x in (x0,x1)]; F=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
    return objet('boite',V,F,m,biseau,**k)
def bs(s,x0,y0,z0,x1,y1,z1,m,biseau=.012,**k):
    """Boîte du côté s (+1 gauche, −1 droite) : y0 et y1 comptés vers l'extérieur."""
    a,b=sorted((y0*s,y1*s)); return boite(x0,a,z0,x1,b,z1,m,biseau,**k)
def profil(P,y0,y1,m,biseau=.015,y_haut=None,z_bas=None,z_haut=None,**k):
    """Profil vu de côté (x,z), étiré de y0 à y1 ; y_haut : demi-largeur en haut (les flancs rentrent entre z_bas et z_haut)."""
    n=len(P)
    def Y(y,z):
        if y_haut is None: return y
        t=max(0,min(1,(z-z_bas)/(z_haut-z_bas))); return y*(1-t)+math.copysign(y_haut,y)*t
    V=[(x,Y(y0,z),z) for x,z in P]+[(x,Y(y1,z),z) for x,z in P]; F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return objet('profil',V,F,m,biseau,**k)
def coque(sections,m,biseau=.02,**k):
    """Coque par tranches : chaque tranche = même nombre de points (x,y,z) dans l'ordre ; bouts fermés."""
    n=len(sections[0]); V=[p for s in sections for p in s]; F=[]
    for i in range(len(sections)-1): F+=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for j in range(n)]
    F+=[tuple(range(n)),tuple(range(len(V)-1,len(V)-n-1,-1))]; return objet('coque',V,F,m,biseau,**k)
def solide(V,F,m,biseau=.012,**k): return objet('solide',V,F,m,biseau,**k)
def plaque(P,ep,m,biseau=.006,**k):
    """Polygone plat P (sens direct vu de dehors), épais de ep vers l'extérieur."""
    P=[Vector(p) for p in P]; n=Vector((0,0,0))
    for i in range(len(P)): n+=P[i].cross(P[(i+1)%len(P)])
    n.normalize(); k_=len(P); V=P+[p+n*ep for p in P]; F=[tuple(range(k_-1,-1,-1)),tuple(range(k_,2*k_))]+[(i,(i+1)%k_,(i+1)%k_+k_,i+k_) for i in range(k_)]
    return objet('plaque',V,F,m,biseau,**k)
def tube(a,b,r,m,n=12,r2=None,biseau=0,**k):
    a,b=Vector(a),Vector(b); d=(b-a).normalized(); u=d.orthogonal().normalized(); v=d.cross(u); r2=r if r2 is None else r2; V=[]
    for p,q in ((a,r),(b,r2)): V+=[p+(u*math.cos(2*math.pi*i/n)+v*math.sin(2*math.pi*i/n))*q for i in range(n)]
    F=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]; o=objet('tube',V,F,m,biseau,**k)
    for p in o.data.polygons: p.use_smooth=len(p.vertices)==4
    return o
def cintre(P,r,m,n=8,**k):
    """Tube plié qui passe par les points P."""
    P=[Vector(p) for p in P]; V=[]; F=[]; u=None
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); u=(u-d*u.dot(d)).normalized() if u else d.orthogonal().normalized(); v=d.cross(u); V+=[p+(u*math.cos(2*math.pi*j/n)+v*math.sin(2*math.pi*j/n))*r for j in range(n)]
    for i in range(len(P)-1): F+=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for j in range(n)]
    F+=[tuple(range(n-1,-1,-1)),tuple(range(len(V)-n,len(V)))]; o=objet('cintre',V,F,m,0,**k)
    for p in o.data.polygons: p.use_smooth=len(p.vertices)==4
    return o
def tour(P,m,centre=(0,0,0),axe='y',n=24,lisse=True,mats=None,ferme=False,**k):
    """Pièce de révolution : profil (distance à l'axe, position le long de l'axe)."""
    V=[]; F=[]; mi=[]; q=len(P); c=Vector(centre)
    for i in range(n):
        a=2*math.pi*(i+.5)/n
        for r,t in P: V.append(c+(Vector((r*math.cos(a),t,r*math.sin(a))) if axe=='y' else Vector((r*math.cos(a),r*math.sin(a),t)) if axe=='z' else Vector((t,r*math.cos(a),r*math.sin(a)))))
    for i in range(n):
        for j in range(q-1): F.append((i*q+j,((i+1)%n)*q+j,((i+1)%n)*q+j+1,i*q+j+1)); mi.append(mats[j] if mats else 0)
    o=objet('tour',V,F,m,0,**k)
    for p,x in zip(o.data.polygons,mi): p.material_index=x; p.use_smooth=lisse
    return o
def boulons(L,r,m,n=(0,0,1),h=None,cotes=6):
    n=Vector(n).normalized(); h=h or r*.7
    for p in L: tube(p,Vector(p)+n*h,r,m,cotes,jeu=False)
# ------------------------------------------------------------------ image d'essai
def eclairage(soleil=3.4,ciel=.9,angle=(.55,-.75,.85)):
    s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.62,.74,.92,1); b.inputs[1].default_value=ciel
    d=bpy.data.lights.new('s','SUN'); d.energy=soleil; d.angle=.02; d.color=(1,.95,.87); o=bpy.data.objects.new('s',d); s.collection.objects.link(o); v=Vector(angle); o.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
def camera(oeil,vers,focale=50):
    s=bpy.context.scene; c=bpy.data.cameras.new('c'); c.lens=focale; o=bpy.data.objects.new('c',c); s.collection.objects.link(o); o.location=oeil; o.rotation_euler=(Vector(vers)-Vector(oeil)).to_track_quat('-Z','Y').to_euler(); s.camera=o; return o
def sol(c='#6b6a63'):
    m=matiere('sol_',c,'Concrete044D',3,.6,crasse=0,tache=.1); me=bpy.data.meshes.new('sol'); me.from_pydata([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[],[(0,1,2,3)]); me.materials.append(m); o=bpy.data.objects.new('sol',me); bpy.context.scene.collection.objects.link(o); return o
def rendre(chemin,l=1200,h=800,ech=24):
    s=bpy.context.scene; s.render.resolution_x=l; s.render.resolution_y=h; s.cycles.samples=ech; s.render.filepath=str(chemin); s.render.image_settings.file_format='PNG'; t=time.time(); bpy.ops.render.render(write_still=True); print('RENDU',Path(chemin).name,round(time.time()-t,1),'s',flush=True)
