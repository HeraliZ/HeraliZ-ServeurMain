"""Atelier des véhicules du convoi. MATIERES : photos CC0 (ambientCG, un dossier par matière) ; SORTIE : où écrire. Dans l'ordre :
    python cuire.py quatre 2048 1024 4      (Blender en module « bpy » : version de jeu et passes cuites, environ 10 min)
    python composer.py quatre - 1.5         (numpy, scipy, Pillow : l'image, réglable sans recuire)
puis <nom>.bin va dans assets/heraliz_evenements/vehicules et <nom>.png dans textures/vehicules. Aperçu : apercu.py (moderngl). Trajets : monde_lu.py, trajets.py,
ecrire_trajets.py ; places de la plateforme : postes.py.

cuire.py <vehicule> [largeur] [hauteur] [echantillons] : version de jeu et son image, relief et lumière cuits. Les deux côtés d'un véhicule partagent leur image (sauf les
faces qui portent un texte) ; chaque pièce a sa finesse ; vitres à part, peintes avec leur transparence."""
import os
import sys,struct; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parent))
import importlib
from lourds import *
from mathutils.bvhtree import BVHTree
nom=sys.argv[1]; LA,HA=int(sys.argv[2]),int(sys.argv[3]); EC=int(sys.argv[4]); D=Path(os.environ.get('SORTIE','sortie')); D.mkdir(exist_ok=True)
neuf(); P=palette(); P.update(palette_fine()); L,R,l=globals()[nom](P); corps=list(PIECES); a=len(PIECES); groupe('roue'); PR=dict(P); PR['jante']=P['jante']; roue(PR,R,l); roues=PIECES[a:]; EX=30.0
for o in roues: o.matrix_world=Matrix.Translation((0,EX,R))@o.matrix_world
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene; textes=[]
for o in corps:
    if o.name.startswith('texte'): bb=[o.matrix_world@Vector(c) for c in o.bound_box]; textes.append(sum(bb,Vector((0,0,0)))/8)
GR=['caisse','tourelle','roue','phare','feu','verre','dedans']; bm=bmesh.new(); lg=bm.faces.layers.int.new('g'); lf=bm.faces.layers.float.new('f'); mats=[]
for o in corps+roues:
    if not o['jeu']: continue
    D_=bpy.data.meshes[o['leger']] if o.get('leger') else o.data                       # forme de jeu de la pièce, plus légère
    b=bmesh.new(); b.from_mesh(D_); b.transform(o.matrix_world); b.verts.index_update(); W=[bm.verts.new(v.co) for v in b.verts]
    D_.calc_loop_triangles(); TR={}
    for lt in D_.loop_triangles: TR.setdefault(lt.polygon_index,[]).append(tuple(lt.vertices))
    for f,v_ in [(f,v_) for f in b.faces for v_ in ([[v.index for v in f.verts]] if len(f.verts)<=4 else TR[f.index])]:      # faces percées : la découpe du maillage lui-même (bmesh bouche les fenêtres)
        try: q=bm.faces.new([W[i] for i in v_])
        except ValueError: continue
        m=D_.materials[f.material_index]; n=m.name; q[lg]=5 if o['groupe']=='verre' else 3 if n=='phare2' else 4 if n=='rouge_feu' else 6 if n=='dedans' else GR.index(o['groupe']); q.smooth=f.smooth; q[lf]=o.get('finesse',1.0)
        if m not in mats: mats.append(m)
        q.material_index=mats.index(m)
    b.free()
def trou(q):
    if '-d' not in sys.argv: return
    bm.verts.index_update(); A=BVHTree.FromPolygons([v.co for v in bm.verts],[[v.index for v in f.verts] for f in bm.faces if f[lg]!=5]); p=(Vector((1.02,0,1.35))+Vector((.30-1.02,0,1.98-1.35))*.6); print(q,len(bm.faces),[bool(A.ray_cast(p+Vector((.4,y,.4)),Vector((-1,0,-1)).normalized(),.8)[0]) for y in (.4,-.4)],[bool(A.ray_cast(Vector((x,1.3*s,1.68)),Vector((0,-s,0)),.55)[0]) for s in (1,-1) for x in (.4,-.5,-1.3)],flush=True)
trou('brut'); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); trou('triangles'); bm.normal_update(); bmesh.ops.join_triangles(bm,faces=[f for f in bm.faces if len(f.verts)==3],angle_face_threshold=.02,angle_shape_threshold=3.1); bm.normal_update()
def creuse(f):                                                 # quadrilatère rentrant : le jeu le couperait du mauvais côté (fenêtres bouchées)
    v=[q.co for q in f.verts]; return any((v[(i+1)%4]-v[i]).cross(v[(i+2)%4]-v[(i+1)%4]).dot(f.normal)<=1e-9 for i in range(4))
def couper(f):
    v=list(f.verts); k=[(v[(i+1)%4].co-v[i].co).cross(v[(i+2)%4].co-v[(i+1)%4].co).dot(f.normal) for i in range(4)]; i=(min(range(4),key=lambda i:k[i])+1)%4; bmesh.utils.face_split(f,v[i],v[(i+2)%4])
trou('joint')
for f in [f for f in bm.faces if len(f.verts)==4 and creuse(f)]: couper(f)
bm.normal_update(); trou('coupe'); n0=len(bm.faces)
# faces jamais visibles
random.seed(3); bm.faces.ensure_lookup_table(); arbre=BVHTree.FromPolygons([v.co for v in bm.verts],[[v.index for v in f.verts] for f in bm.faces if f[lg]!=5]) if (bm.verts.index_update() or True) else None; DI=[]
for i in range(110): z=1-2*(i+.5)/110; r=math.sqrt(1-z*z); t=i*2.39996; DI.append(Vector((r*math.cos(t),r*math.sin(t),z)))
mort=[]
for f in bm.faces:
    if f[lg]==5: continue
    c=f.calc_center_median(); pts=[c]+[c.lerp(v.co,.86) for v in f.verts]; vu=0
    for _ in range(int(min(50,10+f.calc_area()*300))): u_=[random.random()**2 for v in f.verts]; s_=sum(u_); pts.append(sum((v.co*(q/s_) for v,q in zip(f.verts,u_)),Vector((0,0,0))))
    for p in pts:
        for d in DI:
            if d.dot(f.normal)<.05 or d.z<-.45 and f[lg]!=2: continue
            if arbre.ray_cast(p+f.normal*.002,d,7.0)[0] is None: vu+=1
        if vu>=3: break
    if vu<2: mort.append(f)
bmesh.ops.delete(bm,geom=mort,context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); me=bpy.data.meshes.new('jeu'); bm.to_mesh(me); bas=bpy.data.objects.new('jeu',me); sc.collection.objects.link(bas)
trou('fin')
if '-d' in sys.argv: sys.exit()
NB={'quatre':4,'camion':6,'blinde':8}[nom]
print(nom,'faces',n0,'->',len(me.polygons),{GR[g]:sum(1 for f in bm.faces if f[lg]==g) for g in range(7)},flush=True)
# ---- dépliage, puis rangement à nous : îlots droits, finesse par pièce, côtés partagés
for o in bpy.context.selected_objects: o.select_set(False)
bas.select_set(True); bpy.context.view_layer.objects.active=bas; me.uv_layers.new(name='UV'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(48),island_margin=0); bpy.ops.object.mode_set(mode='OBJECT')
uv=me.uv_layers[0].data; F=me.polygons; g_=[v.value for v in me.attributes['g'].data]; f_=[v.value for v in me.attributes['f'].data]; pere=list(range(len(F))); cle={}
def rac(a):
    while pere[a]!=a: pere[a]=pere[pere[a]]; a=pere[a]
    return a
for f in F:
    for li in f.loop_indices:
        k=(me.loops[li].vertex_index,round(uv[li].uv.x,5),round(uv[li].uv.y,5),g_[f.index]==5)
        if k in cle: pere[rac(f.index)]=rac(cle[k])
        else: cle[k]=f.index
IL={}
for f in F: IL.setdefault(rac(f.index),[]).append(f)
co=lambda f,s=1: tuple(sorted((round(me.vertices[v].co.x,3),round(s*me.vertices[v].co.y,3)+0.0,round(me.vertices[v].co.z,3)) for v in f.vertices))
def porte_texte(f):
    if f.area<.004: return False
    for t in textes:
        if abs((t-f.center).dot(f.normal))<.012 and (t-f.center).length<math.sqrt(f.area)*1.3+.12: return True
    return False
PAR={(co(f),f.material_index):f for f in F if f.center.y>0.004 and g_[f.index]!=2}; jumeau={}
for f in F:
    if f.center.y<-.004 and g_[f.index]!=2:
        q=PAR.get((co(f,-1),f.material_index))
        if q and not porte_texte(f) and not porte_texte(q) and len(q.vertices)==len(f.vertices): jumeau[f.index]=q
rect=[]                                                      # (faces, L, H en mètres, uv en mètres, finesse)
for fs in IL.values():
    fs=[f for f in fs if f.index not in jumeau]
    if not fs: continue
    li=[i for f in fs for i in f.loop_indices]; A=np.array([uv[i].uv[:] for i in li]); s3=sum(f.area for f in fs); s2=0
    for f in fs: q=[uv[i].uv for i in f.loop_indices]; s2+=abs(sum(q[i].x*q[(i+1)%len(q)].y-q[(i+1)%len(q)].x*q[i].y for i in range(len(q))))/2
    if s2<1e-12: s2=1e-12
    A*=math.sqrt(s3/s2); mi=None
    for w in np.linspace(0,math.pi/2,46)[:-1]:               # îlot redressé
        c,s=math.cos(w),math.sin(w); B=A@np.array([[c,-s],[s,c]]); e=np.ptp(B,0); 
        if mi is None or e[0]*e[1]<mi[0]-1e-9: mi=(e[0]*e[1],B)
    B=mi[1]-mi[1].min(0); e=np.ptp(B,0)
    if e[1]>e[0]: B=np.stack([B[:,1],e[0]-B[:,0]],1); e=e[::-1]
    fi=max(f_[f.index] for f in fs); nz=sum(f.normal.z*f.area for f in fs)/s3; fi*=.45 if nz<-.8 and fs[0].center.z<.9 and g_[fs[0].index]!=2 else 1; rect.append((li,e[0],e[1],B,fi))
rect.sort(key=lambda r:-r[2]*r[4])
def ranger(d):
    """Lignes d'horizon : chaque îlot au plus bas possible. d : points par mètre. Rend les places ou rien."""
    ciel=[(0,0,LA)]; out=[]
    for _,w,h,_,fi in rect:
        W_,H_=max(2,math.ceil(w*d*fi))+3,max(2,math.ceil(h*d*fi))+3; mi=None
        for i in range(len(ciel)):
            x=ciel[i][0]
            if x+W_>LA: break
            y=0; k=i; r=W_
            while r>0: y=max(y,ciel[k][1]); r-=ciel[k][2]-(0 if k>i else 0); k+=1
            if y+H_<=HA and (mi is None or (y+H_,x)<mi[:2]): mi=(y+H_,x,y,i)
        if mi is None: return None
        _,x,y,i=mi; out.append((x,y)); n=[]; fin_=x+W_
        for (cx,cy,cw) in ciel:
            if cx+cw<=x or cx>=fin_: n.append((cx,cy,cw)); continue
            if cx<x: n.append((cx,cy,x-cx))
            if cx+cw>fin_: n.append((fin_,cy,cx+cw-fin_))
        n.append((x,y+H_,W_)); n.sort(); ciel=[]
        for s in n:
            if ciel and ciel[-1][1]==s[1] and ciel[-1][0]+ciel[-1][2]==s[0]: ciel[-1]=(ciel[-1][0],s[1],ciel[-1][2]+s[2])
            else: ciel.append(s)
    return out
a_,b_=20.,600.; pl=None
while b_-a_>1.5:
    m=(a_+b_)/2; q=ranger(m)
    if q: pl,dens,a_=q,m,m
    else: b_=m
for (li,w,h,B,fi),(x,y) in zip(rect,pl):
    for i,p in zip(li,B): uv[i].uv=((x+1.5+p[0]*dens*fi)/LA,1-(y+1.5+p[1]*dens*fi)/HA)
for i,q in jumeau.items():                                     # le côté droit lit l'image du gauche
    f=F[i]; par={(round(me.vertices[me.loops[j].vertex_index].co.x,3),round(me.vertices[me.loops[j].vertex_index].co.z,3),round(abs(me.vertices[me.loops[j].vertex_index].co.y),3)):uv[j].uv.copy() for j in q.loop_indices}
    for j in f.loop_indices: v=me.vertices[me.loops[j].vertex_index].co; uv[j].uv=par[(round(v.x,3),round(v.z,3),round(abs(v.y),3))]
print('points par metre',round(dens),'ilots',len(rect),'faces jumelles',len(jumeau),flush=True)
# ---- cuisson, sans les faces jumelles ni les vitres
def sans(cond,nom_):
    b=bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); bmesh.ops.delete(b,geom=[f for f in b.faces if cond(f.index)],context='FACES'); m=bpy.data.meshes.new(nom_); b.to_mesh(m); b.free(); o=bpy.data.objects.new(nom_,m); sc.collection.objects.link(o); return o
cuit=sans(lambda i: i in jumeau or g_[i]==5,'cuit'); bas.hide_render=True
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; N=w.node_tree.nodes; K=w.node_tree.links; tc=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Generated'],sx.inputs[0]); mr=N.new('ShaderNodeMapRange'); K.new(sx.outputs[2],mr.inputs[0]); mr.inputs[1].default_value=-.15; mr.inputs[2].default_value=.9; mr.inputs[3].default_value=.42; mr.inputs[4].default_value=1.02; K.new(mr.outputs[0],N['Background'].inputs[1]); N['Background'].inputs[0].default_value=(1,1,1,1)
d_=bpy.data.lights.new('s','SUN'); d_.energy=1.15; d_.angle=.9; so=bpy.data.objects.new('s',d_); sc.collection.objects.link(so); so.rotation_euler=(-Vector((.30,0,1))).to_track_quat('-Z','Y').to_euler(); sol('#6a5a42')
# passes séparées (couleur, relief, rugosité, lumière, places) : tout se règle ensuite dans composer.py, sans recuire
cm=bpy.data.materials.new('cible'); cm.use_nodes=True; tn=cm.node_tree.nodes.new('ShaderNodeTexImage'); cm.node_tree.nodes.active=tn; cuit.data.materials.clear(); cuit.data.materials.append(cm)
for f in cuit.data.polygons: f.material_index=0
for m in bpy.data.materials:
    if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes:
        i=m.node_tree.nodes['Principled BSDF'].inputs['Metallic']
        if not i.is_linked: i.default_value=0
k=sc.render.bake; k.use_selected_to_active=True; k.cage_extrusion=.022; k.max_ray_distance=.06; k.margin=2; k.margin_type='EXTEND'; k.use_clear=True; k.normal_space='OBJECT'; k.use_pass_direct=k.use_pass_indirect=False
cuit.visible_diffuse=cuit.visible_shadow=cuit.visible_glossy=cuit.visible_camera=cuit.visible_transmission=False
DECAL={'encre','encre_n','encre_j','encre_r','coul_r','coul_c'}
def fondre(objets,nom_):
    """Toutes les pièces en une seule (sinon chaque point de l'image essaie chaque pièce : des heures)."""
    dg=bpy.context.evaluated_depsgraph_get(); mats_=[]; V_=[]; F_=[]; MI=[]; LI=[]; CH=[]
    for o in objets:
        e=o.evaluated_get(dg); m=e.to_mesh(); M=o.matrix_world; b0=len(V_); V_+=[tuple(M@v.co) for v in m.vertices]; q=m.attributes.get('chute'); CH+=[d.value for d in q.data] if q else [0.]*len(m.vertices)
        for p in m.polygons:
            F_.append([b0+i for i in p.vertices]); LI.append(p.use_smooth); w_=o.material_slots[p.material_index].material if o.material_slots else None
            if w_ not in mats_: mats_.append(w_)
            MI.append(mats_.index(w_))
        e.to_mesh_clear()
    m=bpy.data.meshes.new(nom_); m.from_pydata(V_,[],F_); [m.materials.append(x) for x in mats_]; m.polygons.foreach_set('material_index',MI); m.polygons.foreach_set('use_smooth',LI); m.attributes.new('chute','FLOAT','POINT').data.foreach_set('value',CH); m.update(); n=bpy.data.objects.new(nom_,m); sc.collection.objects.link(n); return n
D_=[o for o in corps if o['groupe']!='verre' and o.data.materials and o.data.materials[0] and o.data.materials[0].name in DECAL]; R_=[o for o in corps+roues if o['groupe']!='verre' and o not in D_]; dec=[fondre(D_,'pochoirs')]; reste=[fondre(R_,'pieces')]
for o in corps+roues: bpy.data.objects.remove(o)
print('detail',len(reste[0].data.polygons),'faces',flush=True); PAS={}
def passe(cle_,type_,objets,n,filtre=None,rebonds=0,craie=False):
    im=bpy.data.images.new(cle_,LA,HA,alpha=True,float_buffer=True); im.colorspace_settings.name='Non-Color'; tn.image=im; sc.cycles.samples=n; sc.cycles.max_bounces=rebonds
    for o in dec: o.hide_render=o not in objets
    for o in reste: o.hide_render=o not in objets
    bpy.context.view_layer.material_override=CRAIE if craie else None
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in objets: o.select_set(True)
    cuit.select_set(True); bpy.context.view_layer.objects.active=cuit; t=time.time(); kw={'pass_filter':filtre} if filtre else {}; bpy.ops.object.bake(type=type_,**kw); x=np.empty(LA*HA*4,np.float32); im.pixels.foreach_get(x); PAS[cle_]=x.reshape(HA,LA,4)[::-1].astype(np.float16); bpy.data.images.remove(im); print(cle_,round(time.time()-t),'s',flush=True)
CRAIE=bpy.data.materials.new('craie'); CRAIE.use_nodes=True; CRAIE.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.5,.5,.5,1); CRAIE.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
passe('place','POSITION',reste,1,craie=True); passe('lumiere','DIFFUSE',reste,EC*3,{'DIRECT','INDIRECT'},3,True); passe('normale0','NORMAL',reste,2,craie=True)
# arêtes et creux, sans les matières : fines (R), larges (G), creux (B)
AR=bpy.data.materials.new('aretes'); AR.use_nodes=True; na=Noeuds.__new__(Noeuds); na.m=AR; na.N=AR.node_tree.nodes; na.L=AR.node_tree.links; ge=na.N.new('ShaderNodeNewGeometry'); na.pos,na.vraie=ge.outputs['Position'],ge.outputs['True Normal']; co_=na.N.new('ShaderNodeCombineColor')
for i_,r_ in enumerate((.010,.034)): na.L.new(na.arete(r_),co_.inputs[i_])
na.L.new(na.creux(.12,.25,.95),co_.inputs[2]); em_=na.N.new('ShaderNodeEmission'); na.L.new(co_.outputs[0],em_.inputs[0]); na.L.new(em_.outputs[0],na.N['Material Output'].inputs['Surface'])
_c=CRAIE; CRAIE=AR; passe('aretes','EMIT',reste,16,craie=True); CRAIE=_c
# quelle matière à chaque point
noms_=[m.name for m in reste[0].data.materials]; garde={}
for i_,m in enumerate(reste[0].data.materials):
    n=m.node_tree; o_=n.nodes['Material Output']; garde[m.name]=o_.inputs['Surface'].links[0].from_socket; e_=n.nodes.new('ShaderNodeEmission'); e_.inputs[0].default_value=(i_/64.,0,0,1); n.links.new(e_.outputs[0],o_.inputs['Surface'])
passe('ident','EMIT',reste,1)
for m in reste[0].data.materials: m.node_tree.links.new(garde[m.name],m.node_tree.nodes['Material Output'].inputs['Surface'])
PAS['matieres']=np.array(noms_)
passe('couleur','DIFFUSE',reste,EC,{'COLOR'}); passe('normale','NORMAL',reste,max(2,EC//2)); passe('rugosite','ROUGHNESS',reste,1); passe('emission','EMIT',reste,1)
passe('d_place','POSITION',dec,1,craie=True)
for m in list(dec[0].data.materials):                          # pochoirs et coulures : leur part, puis leur couleur
    if m.get('fait'): continue
    m['fait']=1; n=m.node_tree; mx=[q for q in n.nodes if q.type=='MIX_SHADER'][0]; e=n.nodes.new('ShaderNodeEmission'); lien=mx.inputs[0].links[0].from_socket; 
    if m.name.startswith('coul'): n.links.new(lien,e.inputs['Color'])
    else: iv=n.nodes.new('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; n.links.new(lien,iv.inputs[1]); n.links.new(iv.outputs[0],e.inputs['Color'])
    n.links.new(e.outputs[0],n.nodes['Material Output'].inputs['Surface'])
passe('d_part','EMIT',dec,max(2,EC//2))
for m in bpy.data.materials:
    if m.get('fait'): n=m.node_tree; n.links.new(n.nodes['Principled BSDF'].outputs[0],n.nodes['Material Output'].inputs['Surface'])
passe('d_couleur','DIFFUSE',dec,1,{'COLOR'})
# ---- vitres : teinte légère, reflets en biais, poussière dans les coins, balayage des essuie-glaces
V=[]; rng=np.random.default_rng(4)
for f in F:
    if g_[f.index]==5 and f.index not in jumeau: V.append(np.array([(uv[i].uv.x*LA,(1-uv[i].uv.y)*HA) for i in f.loop_indices])); 
np.savez_compressed(D/(nom+'.npz'),dens=dens,verres=np.array(V),roue=np.array([(uv[i].uv.x*LA,(1-uv[i].uv.y)*HA) for f in F if g_[f.index]==2 for i in f.loop_indices]),**PAS)
# ---- fichier du jeu
bm2=bmesh.new(); bm2.from_mesh(me); lg=bm2.faces.layers.int['g']; u2=bm2.loops.layers.uv[0]; piv={'quatre':(-.42,0,2.08),'camion':(0,0,0),'blinde':(.25,0,2.02)}[nom]; KE={'quatre':1.10}.get(nom,1.); S_=[]
def ecrire_faces(gn,choix):
    V=[]
    for f in choix:
        lo=list(f.loops); lo=lo+[lo[-1]] if len(lo)==3 else lo
        for q in lo:
            p=q.vert.co; n=f.normal
            if f.smooth: n=Vector((0,0,0)); [n.__iadd__(h.normal*h.calc_area()) for h in q.vert.link_faces if h.smooth and h.normal.dot(f.normal)>.5]; n.normalize()
            x_,y_,z_=p.x,p.y,p.z
            if gn.endswith('roue'): y_-=EX; z_-=R
            V.append((x_*KE,z_*KE,-y_*KE,q[u2].uv.x,1-q[u2].uv.y,n.x,n.z,-n.y))
    if V: S_.append((gn,V))
for gi,gn in enumerate(GR): ecrire_faces(gn,[f for f in bm2.faces if f[lg]==gi])
# de loin (au-delà de 48 blocs) : les faces qui comptent, mêmes images ; 500 au plus avec les roues
bm2.faces.ensure_lookup_table()
def roue_loin():
    """Roue de loin : un disque (l'image du flanc et de la jante, d'un seul tenant) et la bande de roulement. 17 faces."""
    A=lambda p:math.atan2(p.z-R,p.x); rr=lambda p:math.hypot(p.x,p.z-R); F_=[f for f in bm2.faces if f[lg]==2]; pts={}; ce=None; h_=max(v.co.y for f in F_ for v in f.verts)-EX; jante={}
    for f in F_:
        if f.normal.y<.5: continue
        for q in f.loops:
            p=q.vert.co
            if p.y-EX>h_*.985 and rr(p)>.8*R: pts[round(A(p),2)]=(p.x,p.z-R,q[u2].uv.copy())
            if rr(p)<.01: ce=1
        if any(rr(v.co)<.01 for v in f.verts):                                  # moyeu : une seule pièce de l'image, agrandie jusqu'au bord de la jante
            for q in f.loops:
                p=q.vert.co
                if rr(p)>.05: e_=.61*R/rr(p); jante[round(A(p),2)]=(p.x*e_,(p.z-R)*e_,q[u2].uv.copy())
    V=[]; print('roue de loin : flanc',len(pts),'points, jante',len(jante),flush=True)
    for Q_,y_ in ((pts,h_),(jante,h_*1.02)):
        L_=[Q_[k_] for k_ in sorted(Q_)]; n_=len(L_); i=1
        while i<n_-1:
            for k_ in (0,i,i+1,min(i+2,n_-1)): x_,z_,w_=L_[k_]; V.append((x_*KE,z_*KE,-y_*KE,w_.x,1-w_.y,0,0,-1))
            i+=2
    L_=list(pts.values()); n_=len(L_)
    ray=sum(math.hypot(q[0],q[1]) for q in L_)/n_
    for f in F_:
        if abs(f.normal.y)>.2 or rr(f.calc_center_median())<.9*R: continue
        lo=list(f.loops); lo=lo+[lo[-1]] if len(lo)==3 else lo
        for q in lo: a_=A(q.vert.co); V.append((ray*math.cos(a_)*KE,ray*math.sin(a_)*KE,-math.copysign(h_,q.vert.co.y-EX)*KE,q[u2].uv.x,1-q[u2].uv.y,f.normal.x,f.normal.z,-f.normal.y))
    return V
VR=roue_loin(); lr=[0]*(len(VR)//4)
ob=BVHTree.FromPolygons([v.co for v in bm2.verts],[[v.index for v in f.verts] for f in bm2.faces if f[lg]!=5]) if (bm2.verts.index_update() or True) else None; note=[]
HO=[Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))) for e in (.05,.45) for a in [2*math.pi*i/14 for i in range(14)]]
for f in bm2.faces:
    if f[lg] in (2,5,6): continue
    c_=f.calc_center_median(); P_=[c_]+[c_.lerp(v.co,.7) for v in f.verts]; k_=sum(d.dot(f.normal) for p in P_ for d in HO if d.dot(f.normal)>.05 and ob.ray_cast(p+f.normal*.035,d,9.)[0] is None)/len(P_); note.append((f.calc_area()*k_*(6 if f[lg] in (3,4) else 1),f))
note.sort(key=lambda q:-q[0]); garde_=[f for s_,f in note[:490-NB*len(lr)] if s_>1e-4]
ecrire_faces('loin',[f for f in garde_ if f[lg]!=1]); ecrire_faces('loin_tourelle',[f for f in garde_ if f[lg]==1]); S_.append(('loin_roue',VR)); print('de loin',len(garde_)+NB*len(lr),'faces, roues comprises ; de pres',sum(1 for f in bm2.faces if f[lg]!=2)+NB*sum(1 for f in bm2.faces if f[lg]==2),flush=True)
with open(D/(nom+'.bin'),'wb') as G_:
    G_.write(b'HZV1'); G_.write(struct.pack('<i',len(S_)))
    for gn,V in S_:
        b=gn.encode(); G_.write(struct.pack('<H',len(b))+b); p=piv if gn.endswith('tourelle') else (0,0,0); G_.write(struct.pack('<3f',p[0]*KE,p[2]*KE,-p[1]*KE)); G_.write(struct.pack('<i',len(V)))
        for v in V: G_.write(struct.pack('<5f',*v[:5])+struct.pack('<4b',*[max(-127,min(127,round(q*127))) for q in v[5:]],0))
print('FICHIER',(D/(nom+'.bin')).stat().st_size,'octets',{g:len(v)//4 for g,v in S_},flush=True)
