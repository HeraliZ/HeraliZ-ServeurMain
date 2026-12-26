"""Atelier de textures : petites scènes en relief avec de vraies matières (CC0), prises de face par Cycles, puis réduites.
1 unité = 1 pixel de Minecraft (un mur de base = 48 x 48). Vue de face : x vers la droite, y vers le haut, z vers nous."""
import bpy, math, os, random, sys, time
from mathutils import Vector
from pathlib import Path
TRAVAIL=Path(os.environ.get('MURS_V4_TRAVAIL') or Path(__file__).resolve().parents[4]/'work/murs_v4')   # ignoré par Git
M=TRAVAIL/'matieres'

def neuf(l,h,px,echantillons=48,soleil=2.6,ciel=0.75,angle=(-0.42,0.62,0.66)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=echantillons; s.cycles.use_denoising=True
    s.cycles.max_bounces=4; s.render.threads_mode='FIXED'; s.render.threads=int(__import__('os').environ.get('FILS','4'))
    s.view_settings.view_transform='Standard'; s.view_settings.look='None'
    s.render.resolution_x=round(l*px); s.render.resolution_y=round(h*px); s.render.film_transparent=True
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=max(l,h); o=bpy.data.objects.new('c',c); o.location=(l/2,h/2,60); s.collection.objects.link(o); s.camera=o
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.86,0.9,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=ciel
    d=bpy.data.lights.new('s','SUN'); d.energy=soleil; d.angle=0.5; d.color=(1,0.96,0.9); so=bpy.data.objects.new('s',d); s.collection.objects.link(so)
    v=Vector(angle); so.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    return s

def matiere(nom,mat,echelle=1.0,teinte=(1,1,1),sat=1.0,val=1.0,rug=None,relief=1.0,metal=None,usure=0.0,usure_c=(0.62,0.6,0.55),crasse=0.6,crasse_d=1.2,crasse_c=(0.03,0.025,0.02),tourne=0.0,bruit=0.0,coul2=None,coul2_seuil=0.55,rouille=0.0):
    """Matière photo (couleur, rugosité, normales) + usure claire des arêtes + crasse des creux. echelle : unités par répétition."""
    m=bpy.data.materials.new(nom); m.use_nodes=True; n=m.node_tree.nodes; L=m.node_tree.links; b=n['Principled BSDF']
    co=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); L.new(co.outputs['UV'],mp.inputs[0]); mp.inputs['Scale'].default_value=(1/echelle,)*3; mp.inputs['Rotation'].default_value=(0,0,tourne)
    oi=n.new('ShaderNodeObjectInfo')
    ad=n.new('ShaderNodeVectorMath'); ad.operation='ADD'; cb=n.new('ShaderNodeCombineXYZ')
    r1=n.new('ShaderNodeMath'); r1.operation='MULTIPLY'; r1.inputs[1].default_value=7.31; L.new(oi.outputs['Random'],r1.inputs[0]); r2=n.new('ShaderNodeMath'); r2.operation='MULTIPLY'; r2.inputs[1].default_value=3.77; L.new(oi.outputs['Random'],r2.inputs[0])
    L.new(r1.outputs[0],cb.inputs[0]); L.new(r2.outputs[0],cb.inputs[1]); L.new(mp.outputs[0],ad.inputs[0]); L.new(cb.outputs[0],ad.inputs[1])
    d=M/mat
    def im(suf,lin):
        f=list(d.glob('*_'+suf+'.jpg'))
        if not f: return None
        t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(str(f[0]),check_existing=True)
        if lin: t.image.colorspace_settings.name='Non-Color'
        L.new(ad.outputs[0],t.inputs[0]); return t
    c=im('Color',False); hs=n.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; hs.inputs['Value'].default_value=val; L.new(c.outputs[0],hs.inputs['Color'])
    mu=n.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; L.new(hs.outputs[0],mu.inputs[6]); mu.inputs[7].default_value=(*teinte,1); coul=mu.outputs[2]
    if bruit:   # chaque pièce un peu plus claire ou plus foncée
        mr=n.new('ShaderNodeMapRange'); L.new(oi.outputs['Random'],mr.inputs[0]); mr.inputs[3].default_value=1-bruit; mr.inputs[4].default_value=1+bruit
        hv=n.new('ShaderNodeHueSaturation'); L.new(mr.outputs[0],hv.inputs['Value']); L.new(coul,hv.inputs['Color']); coul=hv.outputs[0]
    if rouille:   # taches de rouille (photo Rust009) là où un bruit large passe un seuil
        tr=n.new('ShaderNodeTexImage'); tr.image=bpy.data.images.load(str(next((M/'Rust009').glob('*_Color.jpg'))),check_existing=True); m2=n.new('ShaderNodeMapping'); m2.inputs['Scale'].default_value=(1/15,)*3; L.new(co.outputs['UV'],m2.inputs[0]); L.new(m2.outputs[0],tr.inputs[0])
        nr=n.new('ShaderNodeTexNoise'); nr.inputs['Scale'].default_value=.16; nr.inputs['Detail'].default_value=9; nr.inputs['Roughness'].default_value=.68; pg=n.new('ShaderNodeNewGeometry'); L.new(pg.outputs['Position'],nr.inputs['Vector'])
        sr=n.new('ShaderNodeMapRange'); L.new(nr.outputs[0],sr.inputs[0]); sr.inputs[1].default_value=.54; sr.inputs[2].default_value=.66; sr.inputs[4].default_value=rouille; sr.clamp=True
        xr=n.new('ShaderNodeMix'); xr.data_type='RGBA'; L.new(sr.outputs[0],xr.inputs[0]); L.new(coul,xr.inputs[6]); L.new(tr.outputs[0],xr.inputs[7]); coul=xr.outputs[2]
    g=n.new('ShaderNodeNewGeometry')
    if usure:
        bv=n.new('ShaderNodeBevel'); bv.inputs['Radius'].default_value=0.35; bv.samples=6
        dt=n.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; L.new(bv.outputs[0],dt.inputs[0]); L.new(g.outputs['True Normal'],dt.inputs[1])
        no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=0.9; no.inputs['Detail'].default_value=5; oc=n.new('ShaderNodeTexCoord'); L.new(oc.outputs['Object'],no.inputs['Vector'])
        a1=n.new('ShaderNodeMath'); a1.operation='SUBTRACT'; a1.inputs[0].default_value=1; L.new(dt.outputs['Value'],a1.inputs[1])
        a2=n.new('ShaderNodeMath'); a2.operation='MULTIPLY'; L.new(a1.outputs[0],a2.inputs[0]); L.new(no.outputs[0],a2.inputs[1])
        a3=n.new('ShaderNodeMapRange'); L.new(a2.outputs[0],a3.inputs[0]); a3.inputs[1].default_value=0.01; a3.inputs[2].default_value=0.12; a3.inputs[4].default_value=usure; a3.clamp=True
        mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(a3.outputs[0],mx.inputs[0]); L.new(coul,mx.inputs[6]); mx.inputs[7].default_value=(*usure_c,1); coul=mx.outputs[2]
    if crasse:
        ao=n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=crasse_d; ao.samples=8
        p=n.new('ShaderNodeMapRange'); L.new(ao.outputs['AO'],p.inputs[0]); p.inputs[1].default_value=0.35; p.inputs[2].default_value=0.95; p.inputs[3].default_value=crasse; p.inputs[4].default_value=0; p.clamp=True
        mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(p.outputs[0],mx.inputs[0]); L.new(coul,mx.inputs[6]); mx.inputs[7].default_value=(*crasse_c,1); coul=mx.outputs[2]
    L.new(coul,b.inputs['Base Color'])
    r=im('Roughness',True)
    if rug is not None: b.inputs['Roughness'].default_value=rug
    elif r: L.new(r.outputs[0],b.inputs['Roughness'])
    if metal is not None: b.inputs['Metallic'].default_value=metal
    nm=im('NormalGL',True)
    if nm and relief:
        x=n.new('ShaderNodeNormalMap'); x.inputs[0].default_value=relief; L.new(nm.outputs[0],x.inputs[1]); L.new(x.outputs[0],b.inputs['Normal'])
    return m

def boite(x0,y0,z0,x1,y1,z1,m,biseau=0.25,seg=2,rot=0.0,sens='x',tilt=(0,0)):
    """Boîte aux arêtes adoucies. sens : direction du fil du bois (u de la texture)."""
    me=bpy.data.meshes.new('b'); l,h,e=(x1-x0)/2,(y1-y0)/2,(z1-z0)/2
    v=[(-l,-h,-e),(l,-h,-e),(l,h,-e),(-l,h,-e),(-l,-h,e),(l,-h,e),(l,h,e),(-l,h,e)]; f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me.from_pydata(v,[],f); uv=me.uv_layers.new(name='u')
    for p in me.polygons:
        for li in p.loop_indices:
            q=Vector(v[me.loops[li].vertex_index]); a,b=(q.x,q.y) if abs(p.normal.z)>.5 else (q.x,q.z) if abs(p.normal.y)>.5 else (q.z,q.y)
            uv.data[li].uv=(a,b) if sens=='x' else (b,-a)
    me.materials.append(m); o=bpy.data.objects.new('b',me); o.location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2); o.rotation_euler=(tilt[0],tilt[1],rot); bpy.context.scene.collection.objects.link(o)
    if biseau: md=o.modifiers.new('b','BEVEL'); md.width=biseau; md.segments=seg; md.limit_method='ANGLE'; md.harden_normals=False
    for p in me.polygons: p.use_smooth=False
    return o

def tete(x,y,z,r,m,h=0.5,cotes=12,dome=True):
    """Tête de clou, de rivet ou de boulon."""
    if dome: bpy.ops.mesh.primitive_uv_sphere_add(segments=cotes,ring_count=8,radius=r,location=(x,y,z)); o=bpy.context.object; o.scale=(1,1,h/r)
    else: bpy.ops.mesh.primitive_cylinder_add(vertices=cotes,radius=r,depth=h,location=(x,y,z+h/2)); o=bpy.context.object; o.rotation_euler=(0,0,random.random()); md=o.modifiers.new('b','BEVEL'); md.width=r*.18; md.segments=1
    if dome: bpy.ops.object.shade_smooth()
    o.data.materials.append(m); return o

def simple(nom,c,rug=0.5,metal=0.0):
    m=bpy.data.materials.new(nom); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rug; b.inputs['Metallic'].default_value=metal; return m

def rendre(chemin):
    s=bpy.context.scene; s.render.filepath=str(chemin); s.render.image_settings.file_format='PNG'; t=time.time(); bpy.ops.render.render(write_still=True); print('RENDU',Path(chemin).name,round(time.time()-t,1),'s',flush=True)
