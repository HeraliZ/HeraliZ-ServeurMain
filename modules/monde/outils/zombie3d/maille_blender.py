"""Réduction des facettes et dépliage des images, dans Blender (python maille_blender.py entree.npz sortie.npz). Entrée : pour chaque pièce,
sommets, faces, triangles voulus et grandeur de son image ; sortie : triangles avec leurs places dans l'image commune."""
import sys
import numpy as np
import bpy
import bmesh

E = np.load(sys.argv[1], allow_pickle=True); noms = [str(n) for n in E['noms']]; marge = float(E['marge'])
bpy.ops.wm.read_factory_settings(use_empty=True)
objs = []
for n in noms:
    v, f = E[n + '_v'], E[n + '_f']; but = int(E[n + '_but']); me = bpy.data.meshes.new(n); me.from_pydata(v.tolist(), [], f.tolist()); me.validate(); o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    # petits morceaux isolés ôtés (poussières de la sculpture)
    vus, iles = set(), []
    for s in bm.verts:
        if s.index in vus: continue
        pile, ile = [s], []; vus.add(s.index)
        while pile:
            a = pile.pop(); ile.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in vus: vus.add(b.index); pile.append(b)
        iles.append(ile)
    gros = max(len(i) for i in iles); seuil = 0.02 if n.startswith('dents') else 0.05
    bmesh.ops.delete(bm, geom=[a for i in iles if len(i) < gros * seuil for a in i], context='VERTS')
    bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if len(me.polygons) > but:
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = but / len(me.polygons); m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
    o.select_set(False); objs.append(o)
for o in objs:
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(72), island_margin=0.0, area_weight=0.2, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
    me = o.data; uv = me.uv_layers.active.data; n = len(me.loops); a = np.empty(n * 2); uv.foreach_get('uv', a); a = a.reshape(-1, 2); vi = np.empty(n, int); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    t = a.reshape(-1, 3, 2); p = co[vi].reshape(-1, 3, 3); u1, u2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; su = np.abs(u1[:, 0] * u2[:, 1] - u1[:, 1] * u2[:, 0]).sum(); sp = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1).sum(); a *= np.sqrt(sp / max(su, 1e-12)) * float(E[o.name + '_ech']); uv.foreach_set('uv', a.reshape(-1))
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=marge, shape_method='CONVEX'); bpy.ops.object.mode_set(mode='OBJECT')
S = {}
for o in objs:
    me = o.data; n = len(me.loops); uv = np.empty(n * 2); me.uv_layers.active.data.foreach_get('uv', uv); vi = np.empty(n, int); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); no = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('normal', no)
    S[o.name + '_p'] = co.reshape(-1, 3)[vi].reshape(-1, 3, 3); S[o.name + '_n'] = no.reshape(-1, 3)[vi].reshape(-1, 3, 3); S[o.name + '_uv'] = uv.reshape(-1, 3, 2)
np.savez(sys.argv[2], noms=np.array(noms), **S)
