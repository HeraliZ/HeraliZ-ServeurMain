"""Atelier des matières du cargo : chaque objet est modelé en fin dans Blender (biseaux, vis, plis, coutures ; matières photo libres CC0), puis son relief, ses ombres fines et sa
brillance sont cuits dans l'image d'un modèle léger, celui du jeu. L'éclairage large (pièce, lampes) n'est PAS dans l'image : il vient de la carte d'éclairage du navire.
Repère : celui du jeu (x, y vers le haut, z) ; Blender reçoit (x, -z, y)."""
import math
import os
import random
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

PHOTOS = Path(os.environ.get("CARGO_MATIERES", "."))
FILS = int(os.environ.get("FILS", "2"))


def B(p):
    return Vector((p[0], -p[2], p[1]))


def neuf(graine=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(graine)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.render.threads_mode, s.render.threads = "FIXED", FILS
    s.cycles.max_bounces = 3
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    n, L = w.node_tree.nodes, w.node_tree.links
    # dôme : plus clair en haut, un peu de lumière d'en bas (rebond du sol)
    co, sep = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ")
    r = n.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position, r.color_ramp.elements[0].color = .30, (.20, .19, .18, 1)
    r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = .85, (1.35, 1.33, 1.28, 1)
    m = n.new("ShaderNodeMapRange")
    m.inputs[1].default_value = -1
    L.new(co.outputs["Generated"], sep.inputs[0])
    L.new(sep.outputs[2], m.inputs[0])
    L.new(m.outputs[0], r.inputs[0])
    L.new(r.outputs[0], n["Background"].inputs[0])
    d = bpy.data.lights.new("cle", "SUN")
    d.energy, d.angle, d.color = 2.0, .35, (1, .97, .92)
    o = bpy.data.objects.new("cle", d)
    s.collection.objects.link(o)
    o.rotation_euler = (-Vector((-.45, .55, -1.0))).to_track_quat("Z", "Y").to_euler()
    return s


# ====================================================================== matières
def _image(n, nom, suf, lin, plat=False):
    f = sorted((PHOTOS / nom).glob("*_" + suf + ".jpg"))
    if not f:
        return None
    t = n.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(f[0]), check_existing=True)
    if lin:
        t.image.colorspace_settings.name = "Non-Color"
    if not plat:
        t.projection, t.projection_blend = "BOX", .25
    return t


def matiere(nom, photo, blocs=1.0, teinte=None, sat=1.0, val=1.0, rug=None, metal=0.0, bosse=.5, usure=0.0, usure_c=(.55, .53, .49), usure_metal=1.0, crasse=0.0, crasse_c=(.05, .035, .022),
            crasse_d=.05, grain=1.0, tourne=(0, 0, 0), bruit=.0, bruit_t=1.0, rouille=0.0, vernis=0.0, fil=False):
    """Matière photo projetée en boîte : couleur (teintée, ou remplacée par « teinte » en gardant « grain » du dessin), rugosité, relief ; arêtes usées, creux sales, nuances larges."""
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    n, L = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    co, mp, oi = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeObjectInfo")
    mp.inputs["Scale"].default_value = (1 / blocs,) * 3
    mp.inputs["Rotation"].default_value = tourne
    dec = n.new("ShaderNodeVectorMath")
    dec.operation = "SCALE"
    cb = n.new("ShaderNodeCombineXYZ")
    for k, f in enumerate((3.1, 5.7, 7.3)):
        q = n.new("ShaderNodeMath")
        q.operation, q.inputs[1].default_value = "MULTIPLY", f
        L.new(oi.outputs["Random"], q.inputs[0])
        L.new(q.outputs[0], cb.inputs[k])
    ad = n.new("ShaderNodeVectorMath")
    if fil:                                                           # bois : le fil suit la longueur de chaque pièce (UV en blocs)
        uv = n.new("ShaderNodeUVMap")
        uv.uv_map = "m"
        L.new(uv.outputs[0], mp.inputs[0])
    else:
        L.new(co.outputs["Object"], mp.inputs[0])
    L.new(mp.outputs[0], ad.inputs[0])
    L.new(cb.outputs[0], ad.inputs[1])
    vec = ad.outputs[0]
    c = _image(n, photo, "Color", False, fil)
    L.new(vec, c.inputs[0])
    hs = n.new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = sat, val
    L.new(c.outputs[0], hs.inputs["Color"])
    coul = hs.outputs[0]
    if teinte is not None:                                            # couleur franche + grain de la photo autour de sa moyenne
        im = np.empty(len(c.image.pixels), np.float32)
        c.image.pixels.foreach_get(im)
        moy = float((im.reshape(-1, 4)[:, :3] ** 2.2).mean())
        bw = n.new("ShaderNodeRGBToBW")
        L.new(coul, bw.inputs[0])
        q = n.new("ShaderNodeMapRange")
        q.clamp = False
        q.inputs[1].default_value, q.inputs[2].default_value = 0, max(1e-3, moy)
        q.inputs[3].default_value, q.inputs[4].default_value = 1 - grain, 1
        L.new(bw.outputs[0], q.inputs[0])
        mu = n.new("ShaderNodeMix")
        mu.data_type, mu.blend_type = "RGBA", "MULTIPLY"
        mu.inputs[0].default_value = 1
        mu.inputs[6].default_value = (*[x ** 2.2 for x in teinte], 1)
        L.new(q.outputs[0], mu.inputs[7])
        coul = mu.outputs[2]
    if bruit:                                                         # nuances larges
        no = n.new("ShaderNodeTexNoise")
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1 / bruit_t, 4
        L.new(co.outputs["Object"], no.inputs["Vector"])
        q = n.new("ShaderNodeMapRange")
        q.inputs[1].default_value, q.inputs[2].default_value, q.inputs[3].default_value, q.inputs[4].default_value = .3, .7, 1 - bruit, 1 + bruit
        L.new(no.outputs[0], q.inputs[0])
        hv = n.new("ShaderNodeHueSaturation")
        L.new(q.outputs[0], hv.inputs["Value"])
        L.new(coul, hv.inputs["Color"])
        coul = hv.outputs[0]
    rugo = _image(n, photo, "Roughness", True, fil)
    if rug is not None:
        q = n.new("ShaderNodeMapRange")
        q.clamp = False
        q.inputs[1].default_value, q.inputs[2].default_value, q.inputs[3].default_value, q.inputs[4].default_value = 0, 1, rug - .12, rug + .12
        if rugo:
            L.new(vec, rugo.inputs[0])
            L.new(rugo.outputs[0], q.inputs[0])
        r_out = q.outputs[0]
    elif rugo:
        L.new(vec, rugo.inputs[0])
        r_out = rugo.outputs[0]
    met = metal
    g = n.new("ShaderNodeNewGeometry")
    if usure:                                                         # arêtes écaillées : métal nu, bord irrégulier
        bv = n.new("ShaderNodeBevel")
        bv.inputs["Radius"].default_value, bv.samples = .022, 4
        dt = n.new("ShaderNodeVectorMath")
        dt.operation = "DOT_PRODUCT"
        L.new(bv.outputs[0], dt.inputs[0])
        L.new(g.outputs["True Normal"], dt.inputs[1])
        no = n.new("ShaderNodeTexNoise")
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Roughness"].default_value = 16, 6, .7
        L.new(co.outputs["Object"], no.inputs["Vector"])
        a1, a2 = n.new("ShaderNodeMath"), n.new("ShaderNodeMath")
        a1.operation, a1.inputs[0].default_value = "SUBTRACT", 1
        L.new(dt.outputs["Value"], a1.inputs[1])
        a2.operation = "MULTIPLY"
        q = n.new("ShaderNodeMapRange")
        q.inputs[1].default_value, q.inputs[2].default_value = .44, .62
        L.new(no.outputs[0], q.inputs[0])
        L.new(a1.outputs[0], a2.inputs[0])
        L.new(q.outputs[0], a2.inputs[1])
        a3 = n.new("ShaderNodeMapRange")
        a3.inputs[1].default_value, a3.inputs[2].default_value, a3.inputs[4].default_value = .02, .07, usure
        L.new(a2.outputs[0], a3.inputs[0])
        mx = n.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        L.new(a3.outputs[0], mx.inputs[0])
        L.new(coul, mx.inputs[6])
        mx.inputs[7].default_value = (*[x ** 2.2 for x in usure_c], 1)
        coul = mx.outputs[2]
        if usure_metal:
            mm = n.new("ShaderNodeMapRange")
            mm.inputs[3].default_value, mm.inputs[4].default_value = metal, max(metal, usure_metal)
            L.new(a3.outputs[0], mm.inputs[0])
            met = mm.outputs[0]
    if crasse:                                                        # creux sales
        ao = n.new("ShaderNodeAmbientOcclusion")
        ao.inputs["Distance"].default_value, ao.samples = crasse_d, 4
        p = n.new("ShaderNodeMapRange")
        p.inputs[1].default_value, p.inputs[2].default_value, p.inputs[3].default_value, p.inputs[4].default_value = .35, .97, crasse, 0
        L.new(ao.outputs["AO"], p.inputs[0])
        mx = n.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        L.new(p.outputs[0], mx.inputs[0])
        L.new(coul, mx.inputs[6])
        mx.inputs[7].default_value = (*crasse_c, 1)
        coul = mx.outputs[2]
    L.new(coul, b.inputs["Base Color"])
    if rug is not None or rugo:
        L.new(r_out, b.inputs["Roughness"])
    if isinstance(met, (int, float)):
        b.inputs["Metallic"].default_value = met
    else:
        L.new(met, b.inputs["Metallic"])
    if vernis:
        b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = vernis, .12
    h = _image(n, photo, "Displacement", True, fil)
    if h and bosse:
        L.new(vec, h.inputs[0])
        bu = n.new("ShaderNodeBump")
        bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = bosse, .012 * blocs
        L.new(h.outputs[0], bu.inputs["Height"])
        L.new(bu.outputs[0], b.inputs["Normal"])
    return m


def unie(nom, c, rug=.5, metal=0.0, lueur=0.0):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[x ** 2.2 for x in c], 1)
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rug, metal
    if lueur:
        b.inputs["Emission Color"].default_value = (*[x ** 2.2 for x in c], 1)
        b.inputs["Emission Strength"].default_value = lueur
    return m


def image_plate(nom, im, rug=.6, lueur=0.0):
    """Matière d'une image dessinée (papier, cadran, écran…) sur les UV de l'objet. im : tableau (h, l, 3) 0..1."""
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    n, L = m.node_tree.nodes, m.node_tree.links
    h, l = im.shape[:2]
    I = bpy.data.images.new(nom, l, h)
    a = np.ones((h, l, 4), np.float32)
    a[..., :im.shape[2]] = im
    I.pixels.foreach_set(a[::-1].ravel())
    I.update()
    t = n.new("ShaderNodeTexImage")
    t.image = I
    L.new(t.outputs[0], n["Principled BSDF"].inputs["Base Color"])
    n["Principled BSDF"].inputs["Roughness"].default_value = rug
    if lueur:
        L.new(t.outputs[0], n["Principled BSDF"].inputs["Emission Color"])
        n["Principled BSDF"].inputs["Emission Strength"].default_value = lueur
    return m


# ====================================================================== formes fines
def lier(me, m, nom="o"):
    o = bpy.data.objects.new(nom, me)
    if m is not None:
        me.materials.append(m)
    bpy.context.scene.collection.objects.link(o)
    return o


def boite(p, q, m, biseau=.012, seg=2, rot=None, pivot=None, lisse=True):
    """Boîte de p à q (repère du jeu), arêtes adoucies ; rot : (axe, degrés) autour de pivot."""
    p, q = np.minimum(p, q), np.maximum(p, q)
    c, d = (p + q) / 2, (q - p) / 2
    me = bpy.data.meshes.new("b")
    V = [(i * d[0], -k * d[2], j * d[1]) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    me.from_pydata(V, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.validate()
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    uv, um = me.uv_layers.new(name="u"), me.uv_layers.new(name="m")
    hasard = (random.random() * 9, random.random() * 9)
    for f in me.polygons:
        ax = int(np.argmax(np.abs(f.normal)))
        A, C = [(1, 2), (0, 2), (0, 1)][ax]
        E = (2 * d[0], 2 * d[2], 2 * d[1])
        if E[C] > E[A]:
            A, C = C, A
        for li in f.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            um.data[li].uv = (v[A] + hasard[0], v[C] + hasard[1])
            a = [(v.y + d[2]) / (2 * d[2] + 1e-9), (v.x + d[0]) / (2 * d[0] + 1e-9), (v.x + d[0]) / (2 * d[0] + 1e-9)][int(np.argmax(np.abs(f.normal)))]
            t = (v.z + d[1]) / (2 * d[1] + 1e-9) if abs(f.normal.z) < .9 else (v.y + d[2]) / (2 * d[2] + 1e-9)
            uv.data[li].uv = (a, t)
    o = lier(me, m)
    o.location = B(c)
    if biseau:
        md = o.modifiers.new("b", "BEVEL")
        md.width, md.segments, md.limit_method = min(biseau, float(d.min()) * .9), seg, "ANGLE"
        if lisse:
            for f in me.polygons:
                f.use_smooth = True
            md.harden_normals = True
    if rot:
        import mathutils
        ax = {"x": (1, 0, 0), "y": (0, 0, 1), "z": (0, -1, 0)}[rot[0]]
        R = mathutils.Matrix.Rotation(math.radians(rot[1]), 4, ax)
        pv = B(pivot if pivot is not None else c)
        o.matrix_world = mathutils.Matrix.Translation(pv) @ R @ mathutils.Matrix.Translation(-pv) @ mathutils.Matrix.Translation(B(c))
    return o


def plaque(c, u, v, l, h, m):
    """Image tendue : centre c, axes u (droite) et v (haut), largeur l, hauteur h."""
    c, u, v = (np.asarray(k, float) for k in (c, u, v))
    P = [c - u * l / 2 - v * h / 2, c + u * l / 2 - v * h / 2, c + u * l / 2 + v * h / 2, c - u * l / 2 + v * h / 2]
    me = bpy.data.meshes.new("p")
    me.from_pydata([B(p) for p in P], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="u")
    for li, t in zip(me.polygons[0].loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[li].uv = t
    return lier(me, m)


def cylindre(p, q, r, m, n=28, r2=None, biseau=.004, bouts=True):
    a, b = B(p), B(q)
    d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=r if r2 is None else r2, depth=d.length, end_fill_type="NGON" if bouts else "NOTHING", location=(a + b) / 2)
    o = bpy.context.object
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    if m is not None:
        o.data.materials.append(m)
    for f in o.data.polygons:
        f.use_smooth = True
    if biseau:
        md = o.modifiers.new("b", "BEVEL")
        md.width, md.segments, md.limit_method, md.angle_limit = biseau, 2, "ANGLE", .9
        md.harden_normals = True
    return o


def tore(c, axe, R, r, m, n=40, k=12):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=n, minor_segments=k, location=B(c))
    o = bpy.context.object
    o.rotation_euler = B(axe).to_track_quat("Z", "Y").to_euler()
    o.data.materials.append(m)
    for f in o.data.polygons:
        f.use_smooth = True
    return o


def vis(c, n, r, m, fente=True):
    """Vis à tête bombée, n : direction (repère du jeu)."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=r, location=B(c))
    o = bpy.context.object
    o.scale = (1, 1, .45)
    o.rotation_euler = B(n).to_track_quat("Z", "Y").to_euler()
    o.data.materials.append(m)
    for f in o.data.polygons:
        f.use_smooth = True
    return o


def tuyau(pts, r, m, res=10, lissage=6):
    """Tuyau ou câble qui suit des points (courbe douce)."""
    cu = bpy.data.curves.new("t", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", r, 5, lissage
    s = cu.splines.new("NURBS" if len(pts) > 2 else "POLY")
    s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts):
        p.co = (*B(q), 1)
    if len(pts) > 2:
        s.use_endpoint_u, s.order_u = True, 3
    o = bpy.data.objects.new("t", cu)
    cu.materials.append(m)
    bpy.context.scene.collection.objects.link(o)
    return o


def drap(G, m, epaisseur=.0, subdiv=2, nom="drap"):
    """Surface (grille n × m × 3 dans le repère du jeu) lissée."""
    n, k = G.shape[:2]
    q = np.cross(G[1:, :-1] - G[:-1, :-1], G[:-1, 1:] - G[:-1, :-1]).sum((0, 1))
    envers = -q[1] > max(abs(q[0]), abs(q[2]))                       # posé à plat : le dessus est toujours l'endroit
    me = bpy.data.meshes.new(nom)
    me.from_pydata([B(p) for p in G.reshape(-1, 3)], [], [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1)[::-1 if envers else 1] for i in range(n - 1) for j in range(k - 1)])
    for f in me.polygons:
        f.use_smooth = True
    o = lier(me, m, nom)
    if epaisseur:
        md = o.modifiers.new("s", "SOLIDIFY")
        md.thickness, md.offset = epaisseur, 0
    if subdiv:
        md = o.modifiers.new("d", "SUBSURF")
        md.levels = md.render_levels = subdiv
    return o


def tissu(x0, z0, x1, z1, y, m, obstacles, images=60, pas=.022, raideur=6.0, monte=0.0, graine=0, froisse=.0, epingles=None):
    """Tissu qui tombe sur des obstacles (simulation) : rend l'objet et sa grille de points (repère du jeu), pour en tirer le modèle léger."""
    nx, nz = max(8, round(abs(x1 - x0) / pas)), max(8, round(abs(z1 - z0) / pas))
    r = np.random.default_rng(graine)
    X, Z = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1), indexing="ij")
    Y = np.full_like(X, y)
    if froisse:
        for k in range(7):
            a, f, p = r.uniform(0, 6.28), r.uniform(4, 13), r.uniform(0, 6.28)
            Y += froisse * np.sin((X * np.cos(a) + Z * np.sin(a)) * f + p) / (1 + k * .4)
    G = np.stack([X, Y, Z], 2)
    o = drap(G, m, subdiv=0)
    for ob in obstacles:
        ob.modifiers.new("c", "COLLISION")
        ob.collision.thickness_outer, ob.collision.cloth_friction = .008, 18
    c = o.modifiers.new("t", "CLOTH")
    st = c.settings
    st.quality, st.mass, st.tension_stiffness, st.compression_stiffness, st.shear_stiffness, st.bending_stiffness = 6, .35, 18, 18, 8, raideur * .1
    st.air_damping = 2
    c.collision_settings.use_self_collision, c.collision_settings.self_distance_min, c.collision_settings.distance_min = True, .006, .008
    if epingles is not None:
        vg = o.vertex_groups.new(name="e")
        vg.add([int(i) for i in np.where(epingles(G.reshape(-1, 3)))[0]], 1, "REPLACE")
        st.vertex_group_mass = "e"
    s = bpy.context.scene
    s.frame_start, s.frame_end = 1, images
    c.point_cache.frame_end = images
    for f in range(1, images + 1):
        s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg).to_mesh()
    P = np.empty(len(e.vertices) * 3, np.float32)
    e.vertices.foreach_get("co", P)
    P = P.reshape(nx + 1, nz + 1, 3)
    P = np.stack([P[..., 0], P[..., 2], -P[..., 1]], 2)
    P[..., 1] += monte                                                # au-dessus de ce qu'il recouvre
    o.modifiers.clear()
    o.data.vertices.foreach_set("co", np.stack([P[..., 0], -P[..., 2], P[..., 1]], 2).ravel().astype(np.float32))
    o.data.update()
    md = o.modifiers.new("s", "SOLIDIFY")
    md.thickness = .006
    md = o.modifiers.new("d", "SUBSURF")
    md.levels = md.render_levels = 1
    return o, P


# ====================================================================== modèle léger et cuisson
class Leger:
    """Le modèle du jeu : faces droites ou grilles souples ; chaque face a sa place à elle dans l'image de l'objet."""

    def __init__(self, dens=128):
        self.dens, self.L = dens, []                                   # (points (n, m, 3), largeur, hauteur en blocs)
        self.troues = set()                                            # rangs des faces découpées : ce que l'objet fin ne couvre pas y est vide

    def grille(self, G):
        G = np.asarray(G, float)
        l = np.linalg.norm(np.diff(G, axis=1), axis=2).sum(1).max()
        h = np.linalg.norm(np.diff(G, axis=0), axis=2).sum(0).max()
        self.L.append((G, l, h))
        return self

    def face(self, p, trou=False):
        """p : 4 points dans le sens direct vu de dehors, le premier en bas à gauche."""
        p = np.asarray(p, float)
        if trou:
            self.troues.add(len(self.L))
        return self.grille(np.array([[p[3], p[2]], [p[0], p[1]]]))     # ligne 0 : le haut

    def boite(self, p, q, sans=""):
        (x0, y0, z0), (x1, y1, z1) = np.minimum(p, q), np.maximum(p, q)
        F = {"+x": [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], "-x": [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)],
             "+z": [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], "-z": [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)],
             "+y": [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], "-y": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]}
        for f, v in F.items():
            if f not in sans:
                self.face(v)
        return self

    def plan(self, axe, d, u0, v0, u1, v1, sens=1):
        """Face découpée dans le plan axe = d (« x » : u = z ; « z » : u = x), v vers le haut ; vue du côté sens (0 : des deux)."""
        for s in ((1, -1) if sens == 0 else (sens,)):
            a, b = (u0, u1) if (s > 0) == (axe == "z") else (u1, u0)
            self.face([(q, v, d) if axe == "z" else (d, v, q) for q, v in ((a, v0), (b, v0), (b, v1), (a, v1))], True)
        return self

    def tourner(self, n, R, p0):
        """Tourne les faces ajoutées depuis le rang n."""
        for i in range(n, len(self.L)):
            G, l, h = self.L[i]
            self.L[i] = ((G - p0) @ np.asarray(R).T + p0, l, h)
        return self

    def tube(self, p, q, r, n=8, r2=None, bouts=""):
        p, q = np.asarray(p, float), np.asarray(q, float)
        w = (q - p) / np.linalg.norm(q - p)
        a = np.cross(w, (0, 1, 0) if abs(w[1]) < .9 else (1, 0, 0))
        a /= np.linalg.norm(a)
        b = np.cross(w, a)
        r2 = r if r2 is None else r2
        k = 1 / math.cos(math.pi / n) ** .5
        D = [math.cos(2 * math.pi * i / n) * a + math.sin(2 * math.pi * i / n) * b for i in range(n + 1)]
        self.grille([[q + d * r2 * k for d in D], [p + d * r * k for d in D]])
        for bout, c, ray in (("p", p, r), ("q", q, r2)):                # disques : en éventail
            if bout in bouts:
                T = [[c + d * ray * k for d in D], [c + d * ray * .04 for d in D]]
                self.grille(T if bout == "p" else T[::-1])
        return self

    def ranger(self, marge=4):
        """Range les îlots ; rend la taille de l'image et la place de chacun (points)."""
        T = [(max(6, round(h * self.dens)), max(6, round(l * self.dens)), i) for i, (_, l, h) in enumerate(self.L)]
        aire = sum((h + 2 * marge) * (l + 2 * marge) for h, l, _ in T)
        W = max(max(l for _, l, _ in T) + 2 * marge, int(math.sqrt(aire) * 1.08))
        W = (W + 15) // 16 * 16
        x = y = rang = 0
        R = {}
        for h, l, i in sorted(T, reverse=True):
            if x + l + 2 * marge > W:
                x, y, rang = 0, y + rang, 0
            R[i] = (x + marge, y + marge, l, h)
            x += l + 2 * marge
            rang = max(rang, h + 2 * marge)
        self.W, self.H, self.R = W, (y + rang + 15) // 16 * 16, R
        return self

    def quads(self):
        """(P, N, UV en points)."""
        P, N, U = [], [], []
        for i, (G, l, h) in enumerate(self.L):
            x, y, w, t = self.R[i]
            n, m = G.shape[:2]
            du, dv = np.gradient(G, axis=1) if m > 1 else 0, np.gradient(G, axis=0)
            Nn = np.cross(du, -dv)
            Nn /= np.linalg.norm(Nn, axis=2, keepdims=True) + 1e-12
            a = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2).mean(0))])
            b = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1))])
            a, b = a / max(a[-1], 1e-9), b / max(b[-1], 1e-9)
            for r in range(n - 1):
                for c in range(m - 1):
                    K = [(r + 1, c), (r + 1, c + 1), (r, c + 1), (r, c)]
                    P.append([G[k] for k in K])
                    N.append([Nn[k] for k in K])
                    U.append([(x + a[k[1]] * w, y + b[k[0]] * t) for k in K])
        return np.array(P), np.array(N), np.array(U, float)


def cuire(leger, sortie, nom, dist=.06, echantillons=20, lueur=False):
    """Cuit les objets fins de la scène sur le modèle léger : couleur avec relief (sans l'éclairage large), relief (normales) et rugosité. Écrit <nom>.npz."""
    s = bpy.context.scene
    hauts = [o for o in s.collection.objects if o.type in ("MESH", "CURVE")]
    # tout le modèle fin en un seul maillage (cuisson bien plus rapide) ; nuance propre à chaque pièce gardée dans un attribut
    bpy.ops.object.select_all(action="DESELECT")
    for q in hauts:
        q.select_set(True)
    bpy.context.view_layer.objects.active = hauts[0]
    bpy.ops.object.convert(target="MESH")
    hauts = [o for o in s.collection.objects if o.type == "MESH"]
    if len(hauts) > 1:
        bpy.ops.object.join()
    hauts = [bpy.context.view_layer.objects.active]
    leger.ranger()
    P, N, U = leger.quads()
    me = bpy.data.meshes.new("leger")
    me.from_pydata([B(p) for q in P for p in q], [], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(P))])
    uv = me.uv_layers.new(name="u")
    uv.data.foreach_set("uv", np.stack([U[..., 0] / leger.W, 1 - U[..., 1] / leger.H], 2).ravel().astype(np.float32))
    for f in me.polygons:
        f.use_smooth = True
    me.normals_split_custom_set_from_vertices([B(n).normalized() for q in N for n in q])
    m = bpy.data.materials.new("cible")
    m.use_nodes = True
    n = m.node_tree.nodes
    n["Principled BSDF"].inputs["Base Color"].default_value = (.8, .8, .8, 1)
    n["Principled BSDF"].inputs["Roughness"].default_value = 1
    t = n.new("ShaderNodeTexImage")
    n.active = t
    o = lier(me, m, "leger")
    bk = s.render.bake
    bk.margin = 0                                                      # ce que l'objet fin ne couvre pas reste vide : comblé (ou percé) au rangement
    s.cycles.use_denoising = False

    def une(sorte, ech, depuis, **k):
        t0 = time.time()
        I = bpy.data.images.new("c", leger.W, leger.H, float_buffer=True, is_data=True)
        t.image = I
        n.active = t
        s.cycles.samples = ech
        for q in s.collection.objects:
            q.select_set(depuis and q in hauts)
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bk.use_selected_to_active, bk.cage_extrusion, bk.max_ray_distance = depuis, dist, dist * 2.2
        bpy.ops.object.bake(type=sorte, use_selected_to_active=depuis, cage_extrusion=dist, max_ray_distance=dist * 2.2, margin=0, **k)
        a = np.empty(leger.W * leger.H * 4, np.float32)
        I.pixels.foreach_get(a)
        print("  ", sorte, ech, round(time.time() - t0, 1), "s", flush=True)
        return a.reshape(leger.H, leger.W, 4)[::-1]

    o.hide_render = True
    o.hide_render = False
    haut = une("COMBINED", echantillons, True)[..., :3]
    # éclairage large seul : le modèle léger tout blanc sous la même lumière, objets fins cachés
    for q in hauts:
        q.hide_render = True
    large = une("COMBINED", max(24, echantillons // 2), False)[..., :3] / .8
    for q in hauts:
        q.hide_render = False
    nor = une("NORMAL", 4, True)[..., :3]
    rug = une("ROUGHNESS", 4, True)[..., :1]
    met = une("GLOSSY", 2, True, pass_filter={"COLOR"})[..., :3]
    e = np.maximum(large.mean(2, keepdims=True), .33)
    coul = np.clip(haut / e, 0, 1.15)
    lu = une("EMIT", 2, True)[..., :3] if lueur else np.zeros_like(haut)
    np.savez_compressed(Path(sortie) / (nom + ".npz"), P=P.astype(np.float32), N=N.astype(np.float32), U=U.astype(np.float32), taille=(leger.W, leger.H), couleur=coul.astype(np.float16),
                        normale=nor.astype(np.float16), rugosite=rug.astype(np.float16), metal=np.clip((met.max(2, keepdims=True) - .10) / .25, 0, 1).astype(np.float16), lueur=lu.astype(np.float16),
                        vu=rug[..., 0] > .005, troues=np.array([leger.R[i] for i in sorted(leger.troues)], np.int32).reshape(-1, 4))
    print("cuit :", nom, leger.W, "x", leger.H, len(P), "faces", flush=True)
