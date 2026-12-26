"""Atelier 3D des bornes du casino : petites scènes en volume (Blender, moteur Cycles), prises de face puis réduites.

Repère d'une scène : x vers la droite, y vers le haut, z vers le spectateur ; l'image couvre -1..1 (réglable).
Deux façons de fabriquer une forme :
  - `sculpte` : une fonction de distance (SDF) écrite avec la classe `Pate` (boules, gélules, creux, raccords doux),
    transformée en maillage lisse, couleurs comprises (visages, mains, corps) ;
  - les solides nets : `tour` (profil tourné), `extrude` (contour), `gemme`, `texte3d`, `tube`, `boite`.
Aucune image d'un autre jeu : tout est décrit ici.
"""
import math
import os
import time

import bpy
import numpy as np
from mathutils import Vector

RACINE_POLICES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../noyau/src/client/resources/assets/heraliz_noyau/font")
OSWALD = os.path.join(RACINE_POLICES, "oswald_bold.ttf")
DMSANS = os.path.join(RACINE_POLICES, "dmsans_bold.ttf")


# ====================================================================== scène
def neuf(demi=1.0, taille=512, ech=48, monde=0.55, persp=True, haut=None, centre=(0, 0)):
    """Scène vide : caméra de face qui voit -demi..demi, monde en dégradé (boîte à lumière), fond transparent."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    c = s.cycles
    c.device = "CPU"
    c.samples = ech
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.03
    c.use_denoising = True
    c.max_bounces = 7
    c.transmission_bounces = 7
    c.transparent_max_bounces = 6
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 4
    s.render.threads_mode = "FIXED"
    s.render.threads = int(os.environ.get("FILS", "2"))
    s.view_settings.view_transform = "Standard"
    s.view_settings.look = "None"
    s.render.resolution_x = taille
    s.render.resolution_y = int(round(taille * (haut or demi) / demi))
    s.render.film_transparent = True
    cam = bpy.data.cameras.new("c")
    o = bpy.data.objects.new("c", cam)
    s.collection.objects.link(o)
    s.camera = o
    if persp:
        d = 9.0 * demi
        cam.type = "PERSP"
        cam.sensor_fit = "HORIZONTAL"
        cam.angle = 2 * math.atan(demi / d)
        o.location = (centre[0], centre[1], d)
    else:
        cam.type = "ORTHO"
        cam.sensor_fit = "HORIZONTAL"
        cam.ortho_scale = 2 * demi
        o.location = (centre[0], centre[1], 20)
    # monde : dégradé vertical doux (haut clair, bas sombre) avec deux bandes vives, pour de beaux reflets sur les métaux
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    bg = n["Background"]
    co = n.new("ShaderNodeTexCoord")
    sp = n.new("ShaderNodeSeparateXYZ")
    l.new(co.outputs["Generated"], sp.inputs[0])
    rp = n.new("ShaderNodeValToRGB")
    mr = n.new("ShaderNodeMapRange")
    mr.inputs[1].default_value = -1
    mr.inputs[2].default_value = 1
    l.new(sp.outputs["Y"], mr.inputs[0])
    l.new(mr.outputs[0], rp.inputs[0])
    e = rp.color_ramp.elements
    e[0].position = 0.0
    e[0].color = (0.05, 0.05, 0.07, 1)
    e[1].position = 1.0
    e[1].color = (1, 1, 1, 1)
    for pos, v in ((0.34, 0.16), (0.45, 0.34), (0.49, 1.05), (0.53, 0.42), (0.64, 0.46), (0.71, 1.7), (0.82, 1.6), (0.88, 0.6)):
        x = e.new(pos)
        x.color = (v, v, v * 1.03, 1)
    l.new(rp.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = monde
    return s


def lampe(pos, force, coul=(1, 1, 1), taille=1.5, vise=(0, 0, 0)):
    d = bpy.data.lights.new("l", "AREA")
    d.energy = force
    d.color = coul
    d.size = taille
    o = bpy.data.objects.new("l", d)
    o.location = pos
    v = Vector(vise) - Vector(pos)
    o.rotation_euler = v.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def studio(cle=60, contre=70, coul_contre=(1, 1, 1), coul_contre2=None, bas=14, coul_bas=(1, 0.9, 0.8), coul_cle=(1, 0.97, 0.92)):
    """Éclairage d'objet : lumière principale en haut à gauche, deux contre-jours colorés, un peu de lumière du bas."""
    lampe((-2.6, 3.4, 4.6), cle, coul_cle, 2.2)
    lampe((3.6, 1.2, -1.6), contre, coul_contre, 1.6)
    lampe((-3.6, 0.6, -1.8), contre * 0.8, coul_contre2 or coul_contre, 1.6)
    lampe((0.4, -3.6, 2.4), bas, coul_bas, 2.0)


def rendre(chemin):
    s = bpy.context.scene
    s.render.filepath = str(chemin)
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print("RENDU", os.path.basename(str(chemin)), round(time.time() - t, 1), "s", flush=True)


# ====================================================================== matières
def lin(c):
    """Couleur 0xRRGGBB (telle qu'à l'écran) -> linéaire."""
    if isinstance(c, int):
        c = ((c >> 16 & 255) / 255, (c >> 8 & 255) / 255, (c & 255) / 255)
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def matiere(coul=0xFFFFFF, rug=0.4, metal=0.0, verni=0.0, sss=0.0, sss_c=(1, 0.3, 0.2), lum=0.0, lum_c=None, bosses=0.0, bosses_f=8.0, sommets=False,
            verre=0.0, ior=1.5, crasse=0.0, crasse_c=0x140E08, crasse_d=0.12, bruit=0.0, bruit_f=3.0, usure=0.0, usure_c=0xF0E0C0, usure_r=0.03, aniso=0.0, brillant=0.5):
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Roughness"].default_value = rug
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = brillant
    b.inputs["IOR"].default_value = ior
    if verre:
        b.inputs["Transmission Weight"].default_value = verre
    if verni:
        b.inputs["Coat Weight"].default_value = verni
        b.inputs["Coat Roughness"].default_value = 0.08
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = sss_c
        b.inputs["Subsurface Scale"].default_value = 0.12
    if aniso:
        b.inputs["Anisotropic"].default_value = aniso
    if sommets:
        at = n.new("ShaderNodeVertexColor")
        at.layer_name = "coul"
        sortie = at.outputs[0]
    else:
        rgb = n.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = (*lin(coul), 1)
        sortie = rgb.outputs[0]
    co = n.new("ShaderNodeTexCoord")
    if bruit:
        no = n.new("ShaderNodeTexNoise")
        no.inputs["Scale"].default_value = bruit_f
        no.inputs["Detail"].default_value = 5
        l.new(co.outputs["Object"], no.inputs["Vector"])
        mr = n.new("ShaderNodeMapRange")
        mr.inputs[1].default_value = 0.3
        mr.inputs[2].default_value = 0.7
        mr.inputs[3].default_value = 1 - bruit
        mr.inputs[4].default_value = 1 + bruit * 0.5
        l.new(no.outputs[0], mr.inputs[0])
        mu = n.new("ShaderNodeVectorMath")
        mu.operation = "SCALE"
        l.new(sortie, mu.inputs[0])
        l.new(mr.outputs[0], mu.inputs["Scale"])
        sortie = mu.outputs[0]
    if usure:
        bv = n.new("ShaderNodeBevel")
        bv.inputs["Radius"].default_value = usure_r
        bv.samples = 6
        g = n.new("ShaderNodeNewGeometry")
        dt = n.new("ShaderNodeVectorMath")
        dt.operation = "DOT_PRODUCT"
        l.new(bv.outputs[0], dt.inputs[0])
        l.new(g.outputs["Normal"], dt.inputs[1])
        r2 = n.new("ShaderNodeMapRange")
        r2.inputs[1].default_value = 0.99
        r2.inputs[2].default_value = 0.9
        r2.inputs[4].default_value = usure
        l.new(dt.outputs["Value"], r2.inputs[0])
        mx = n.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        l.new(r2.outputs[0], mx.inputs[0])
        l.new(sortie, mx.inputs[6])
        mx.inputs[7].default_value = (*lin(usure_c), 1)
        sortie = mx.outputs[2]
    if crasse:
        ao = n.new("ShaderNodeAmbientOcclusion")
        ao.inputs["Distance"].default_value = crasse_d
        ao.samples = 8
        r3 = n.new("ShaderNodeMapRange")
        r3.inputs[1].default_value = 0.35
        r3.inputs[2].default_value = 0.95
        r3.inputs[3].default_value = crasse
        r3.inputs[4].default_value = 0
        l.new(ao.outputs["AO"], r3.inputs[0])
        mx = n.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        l.new(r3.outputs[0], mx.inputs[0])
        l.new(sortie, mx.inputs[6])
        mx.inputs[7].default_value = (*lin(crasse_c), 1)
        sortie = mx.outputs[2]
    l.new(sortie, b.inputs["Base Color"])
    if lum:
        b.inputs["Emission Strength"].default_value = lum
        if lum_c is not None:
            b.inputs["Emission Color"].default_value = (*lin(lum_c), 1)
        else:
            l.new(sortie, b.inputs["Emission Color"])
    if bosses:
        no = n.new("ShaderNodeTexNoise")
        no.inputs["Scale"].default_value = bosses_f
        no.inputs["Detail"].default_value = 6
        no.inputs["Roughness"].default_value = 0.6
        l.new(co.outputs["Object"], no.inputs["Vector"])
        bu = n.new("ShaderNodeBump")
        bu.inputs["Strength"].default_value = bosses
        bu.inputs["Distance"].default_value = 0.03
        l.new(no.outputs[0], bu.inputs["Height"])
        l.new(bu.outputs[0], b.inputs["Normal"])
    return m


def lumineux(coul, force):
    m = bpy.data.materials.new("e")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    e = n.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*lin(coul), 1)
    e.inputs[1].default_value = force
    l.new(e.outputs[0], n["Material Output"].inputs[0])
    return m


def bois(clair=0xB87A42, fonce=0x5E3418, rug=0.55, ech=(1.2, 9, 1.2), verni=0.15, usure=0.0):
    """Bois procédural : veines étirées."""
    m = matiere(clair, rug, verni=verni)
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    co = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = ech
    l.new(co.outputs["Object"], mp.inputs[0])
    no = n.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 2.2
    no.inputs["Detail"].default_value = 8
    no.inputs["Roughness"].default_value = 0.65
    no.inputs["Distortion"].default_value = 0.6
    l.new(mp.outputs[0], no.inputs["Vector"])
    rp = n.new("ShaderNodeValToRGB")
    e = rp.color_ramp.elements
    e[0].position = 0.34
    e[0].color = (*lin(fonce), 1)
    e[1].position = 0.64
    e[1].color = (*lin(clair), 1)
    l.new(no.outputs[0], rp.inputs[0])
    l.new(rp.outputs[0], b.inputs["Base Color"])
    bu = n.new("ShaderNodeBump")
    bu.inputs["Strength"].default_value = 0.35
    bu.inputs["Distance"].default_value = 0.02
    l.new(no.outputs[0], bu.inputs["Height"])
    l.new(bu.outputs[0], b.inputs["Normal"])
    return m


def or_(rug=0.2, coul=0xFFC23C, **k):
    return matiere(coul, rug, 1.0, **k)


# ====================================================================== solides
def pose(me, mat, loc=(0, 0, 0), rot=(0, 0, 0), ech=1.0, lisse=False, biseau=0.0, seg=3, angle=35):
    o = bpy.data.objects.new("o", me)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    o.scale = (ech, ech, ech) if isinstance(ech, (int, float)) else ech
    if mat is not None:
        me.materials.clear()
        me.materials.append(mat)
    bpy.context.scene.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = lisse
    if biseau:
        b = o.modifiers.new("b", "BEVEL")
        b.width = biseau
        b.segments = seg
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(angle)
        b.harden_normals = False
    return o


def maille(v, f):
    me = bpy.data.meshes.new("m")
    me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(int(i) for i in q) for q in f])
    me.validate()
    me.update()
    return me


def boite(x0, y0, z0, x1, y1, z1, mat, biseau=0.03, seg=3, **k):
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return pose(maille(v, f), mat, biseau=biseau, seg=seg, **k)


def tour(profil, mat, seg=64, **k):
    """Profil (rayon, y) tourné autour de l'axe vertical."""
    v, f = [], []
    n = len(profil)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for r, y in profil:
            v.append((r * math.cos(a), y, r * math.sin(a)))
    for i in range(seg):
        j = (i + 1) % seg
        for q in range(n - 1):
            f.append((i * n + q, i * n + q + 1, j * n + q + 1, j * n + q))
    k.setdefault("lisse", True)
    return pose(maille(v, f), mat, **k)


def tore(R, r, mat, su=96, sv=24, ez=1.0, **k):
    """Anneau face à nous (dans le plan de l'image)."""
    v, f = [], []
    for i in range(su):
        a = 2 * math.pi * i / su
        for j in range(sv):
            b = 2 * math.pi * j / sv
            q = R + r * math.cos(b)
            v.append((q * math.cos(a), q * math.sin(a), r * ez * math.sin(b)))
    for i in range(su):
        for j in range(sv):
            f.append((i * sv + j, ((i + 1) % su) * sv + j, ((i + 1) % su) * sv + (j + 1) % sv, i * sv + (j + 1) % sv))
    k.setdefault("lisse", True)
    return pose(maille(v, f), mat, **k)


def boule(c, r, mat, su=48, sv=24, ech=(1, 1, 1), **k):
    v, f = [], []
    for j in range(sv + 1):
        t = math.pi * j / sv
        for i in range(su):
            a = 2 * math.pi * i / su
            v.append((r * math.sin(t) * math.cos(a), r * math.cos(t), r * math.sin(t) * math.sin(a)))
    for j in range(sv):
        for i in range(su):
            f.append((j * su + i, j * su + (i + 1) % su, (j + 1) * su + (i + 1) % su, (j + 1) * su + i))
    k.setdefault("lisse", True)
    return pose(maille(v, f), mat, loc=c, ech=ech, **k)


def cache_camera(o):
    """Objet qui éclaire et se reflète, mais que la caméra ne voit pas."""
    o.visible_camera = False
    return o


def penche(deg, axe="X"):
    """Tourne toute la scène (formes seulement) : on voit un peu le dessus."""
    from mathutils import Matrix
    bpy.context.view_layer.update()
    r = Matrix.Rotation(math.radians(deg), 4, axe)
    for o in bpy.context.scene.collection.objects:
        if o.type in ("MESH", "CURVE", "FONT"):
            o.matrix_world = r @ o.matrix_world


def tube(pts, r, mat, sv=16, pas=8, **k):
    """Tube lisse (spline de Catmull-Rom) ; r : rayon ou liste de rayons."""
    P = [np.array(p, float) for p in pts]
    R = [r] * len(P) if isinstance(r, (int, float)) else list(r)
    c, rr = [], []
    for i in range(len(P) - 1):
        a, b, d, e = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for q in range(pas):
            t = q / pas
            c.append(0.5 * ((2 * b) + (-a + d) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (-a + 3 * b - 3 * d + e) * t ** 3))
            rr.append(R[i] + (R[i + 1] - R[i]) * t)
    c.append(P[-1])
    rr.append(R[-1])
    v, f = [], []
    ref = np.array([0, 0, 1.0])
    for i, p in enumerate(c):
        d = c[min(i + 1, len(c) - 1)] - c[max(0, i - 1)]
        d = d / (np.linalg.norm(d) + 1e-9)
        if abs(np.dot(d, ref)) > 0.95:
            ref = np.array([0, 1.0, 0])
        n = np.cross(d, ref)
        n /= np.linalg.norm(n) + 1e-9
        b = np.cross(d, n)
        ref = np.cross(n, d)
        for j in range(sv):
            a = 2 * math.pi * j / sv
            v.append(p + (n * math.cos(a) + b * math.sin(a)) * rr[i])
    for i in range(len(c) - 1):
        for j in range(sv):
            f.append((i * sv + j, i * sv + (j + 1) % sv, (i + 1) * sv + (j + 1) % sv, (i + 1) * sv + j))
    f.append(tuple(range(sv))[::-1])
    f.append(tuple((len(c) - 1) * sv + j for j in range(sv)))
    k.setdefault("lisse", True)
    return pose(maille(v, f), mat, **k)


def extrude(contours, z0, z1, mat, biseau=0.03, seg=3, **k):
    """Contour(s) plat(s) (liste de points, trous acceptés) extrudé(s) entre z0 et z1, arêtes adoucies."""
    cu = bpy.data.curves.new("c", "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    if contours and isinstance(contours[0][0], (int, float)):
        contours = [contours]
    for c in contours:
        s = cu.splines.new("POLY")
        s.points.add(len(c) - 1)
        for i, p in enumerate(c):
            s.points[i].co = (p[0], p[1], 0, 1)
        s.use_cyclic_u = True
    cu.extrude = max(1e-4, (z1 - z0) / 2 - biseau)
    cu.bevel_depth = biseau
    cu.bevel_resolution = seg
    cu.offset = -biseau
    o = bpy.data.objects.new("e", cu)
    loc = k.pop("loc", (0, 0, 0))
    o.location = (loc[0], loc[1], loc[2] + (z0 + z1) / 2)
    o.rotation_euler = [math.radians(a) for a in k.pop("rot", (0, 0, 0))]
    e = k.pop("ech", 1.0)
    o.scale = (e, e, e) if isinstance(e, (int, float)) else e
    if mat is not None:
        cu.materials.append(mat)
    bpy.context.scene.collection.objects.link(o)
    return o


def texte3d(t, police, taille, mat, prof=0.12, biseau=0.03, seg=4, loc=(0, 0, 0), espace=1.0, gras=0.0, ech=(1, 1, 1), mat_cote=None, rot=(0, 0, 0)):
    """Texte en relief, centré sur loc."""
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = t
    cu.font = bpy.data.fonts.load(police, check_existing=True)
    cu.size = taille
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.extrude = prof
    cu.bevel_depth = biseau
    cu.bevel_resolution = seg
    cu.offset = gras - biseau
    cu.space_character = espace
    cu.resolution_u = 16
    o = bpy.data.objects.new("t", cu)
    o.scale = ech
    o.rotation_euler = [math.radians(a) for a in rot]
    cu.materials.append(mat)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    # recentrage sur l'encombrement réel des lettres
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    cx, cy = (min(b.x for b in bb) + max(b.x for b in bb)) / 2, (min(b.y for b in bb) + max(b.y for b in bb)) / 2
    o.location = (loc[0] - cx, loc[1] - cy, loc[2])
    return o


def gemme(contour, mat, table=0.56, couronne=0.30, ceinture=0.05, culasse=0.6, milieu=0.8, decale=True, loc=(0, 0, 0), ech=1.0, h_milieu=0.62):
    """Pierre taillée vue de dessus : contour (points, sens direct), table plate, facettes de couronne, culasse."""
    c = np.array(contour, float)
    n = len(c)
    ce = c.mean(0)

    def anneau(k, z, dec=False):
        q = ce + (c - ce) * k
        if dec:
            q = (q + np.roll(q, -1, 0)) / 2
        return [(x, y, z) for x, y in q]
    v = anneau(1, 0) + anneau(1, ceinture) + anneau(milieu, ceinture + couronne * h_milieu, decale) + anneau(table, ceinture + couronne)
    f = []
    for i in range(n):
        j = (i + 1) % n
        f.append((i, j, n + j, n + i))
        if decale:
            f.append((n + i, n + j, 2 * n + i))
            f.append((n + j, 2 * n + j, 2 * n + i))
            f.append((2 * n + i, 3 * n + j, 3 * n + i))
            f.append((2 * n + i, 2 * n + j, 3 * n + j))
        else:
            f.append((n + i, n + j, 2 * n + j, 2 * n + i))
            f.append((2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i))
    f.append(tuple(3 * n + i for i in range(n)))
    k0 = len(v)
    v += anneau(0.45, -culasse * 0.6, decale)
    v.append((ce[0], ce[1], -culasse))
    for i in range(n):
        j = (i + 1) % n
        if decale:
            f.append((j, i, k0 + i))
            f.append((j, k0 + i, k0 + j))
        else:
            f.append((j, i, k0 + i, k0 + j))
        f.append((k0 + j, k0 + i, k0 + n))
    return pose(maille(v, f), mat, loc=loc, ech=ech, biseau=0.012, seg=2, angle=4)


# ====================================================================== sculpture par fonction de distance
class Pate:
    """Pâte à modeler : chaque forme rend (distance, couleur). `mat` : calcule aussi la couleur (sommets du maillage)."""

    def __init__(self, x, y, z, mat=False):
        self.x, self.y, self.z, self.mat = x, y, z, mat
        self.ax = np.abs(x)

    def local(self, c=(0, 0, 0), e=1.0, rx=0.0, ry=0.0, rz=0.0):
        """Repère posé en c, tourné (degrés), à l'échelle e : distances à repasser par `echelle`."""
        x, y, z = (self.x - c[0]) / e, (self.y - c[1]) / e, (self.z - c[2]) / e
        for deg, axe in ((rz, "z"), (ry, "y"), (rx, "x")):
            if not deg:
                continue
            a = math.radians(deg)
            co, si = math.cos(a), math.sin(a)
            if axe == "z":
                x, y = x * co + y * si, -x * si + y * co
            elif axe == "y":
                x, z = x * co - z * si, x * si + z * co
            else:
                y, z = y * co + z * si, -y * si + z * co
        return Pate(x, y, z, self.mat)

    @staticmethod
    def echelle(t, e):
        return t[0] * e, t[1]

    def _c(self, d, c):
        if not self.mat:
            return d, None
        c = np.array(lin(c), np.float32) if isinstance(c, (int, tuple)) else c
        return d, np.broadcast_to(c, d.shape + (3,)).astype(np.float32)

    def boule(self, c, r, coul=0xFFFFFF, sym=False):
        x = self.ax if sym else self.x
        r = (r, r, r) if isinstance(r, (int, float)) else r
        px, py, pz = (x - c[0]) / r[0], (self.y - c[1]) / r[1], (self.z - c[2]) / r[2]
        k0 = np.sqrt(px * px + py * py + pz * pz)
        k1 = np.sqrt((px / r[0]) ** 2 + (py / r[1]) ** 2 + (pz / r[2]) ** 2) + 1e-6
        return self._c((k0 * (k0 - 1) / k1).astype(np.float32), coul)

    def gelule(self, a, b, ra, rb=None, coul=0xFFFFFF, sym=False):
        rb = ra if rb is None else rb
        x = self.ax if sym else self.x
        ba = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        px, py, pz = x - a[0], self.y - a[1], self.z - a[2]
        h = np.clip((px * ba[0] + py * ba[1] + pz * ba[2]) / (ba[0] ** 2 + ba[1] ** 2 + ba[2] ** 2), 0, 1)
        d = np.sqrt((px - ba[0] * h) ** 2 + (py - ba[1] * h) ** 2 + (pz - ba[2] * h) ** 2) - (ra + (rb - ra) * h)
        return self._c(d.astype(np.float32), coul)

    def pave(self, c, h, r=0.05, coul=0xFFFFFF, sym=False, rz=0.0, rx=0.0):
        x = (self.ax if sym else self.x) - c[0]
        y, z = self.y - c[1], self.z - c[2]
        if rz:
            a = math.radians(rz)
            x, y = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
        if rx:
            a = math.radians(rx)
            y, z = y * math.cos(a) + z * math.sin(a), -y * math.sin(a) + z * math.cos(a)
        qx, qy, qz = np.abs(x) - h[0] + r, np.abs(y) - h[1] + r, np.abs(z) - h[2] + r
        d = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2) + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0) - r
        return self._c(d.astype(np.float32), coul)

    def dessin(self, d2, demi, h, r=0.03, coul=0xFFFFFF, z=0.0):
        """Dessin plat (carte de distances signées `d2`, couvrant -demi..demi) épaissi de h de chaque côté, arêtes arrondies r."""
        n = d2.shape[0]
        u = np.clip((self.x / demi * 0.5 + 0.5) * n - 0.5, 0, n - 1.001)
        v = np.clip((0.5 - self.y / demi * 0.5) * n - 0.5, 0, n - 1.001)
        i, j = v.astype(np.int32), u.astype(np.int32)
        fv, fu = v - i, u - j
        e = (d2[i, j] * (1 - fu) + d2[i, j + 1] * fu) * (1 - fv) + (d2[i + 1, j] * (1 - fu) + d2[i + 1, j + 1] * fu) * fv
        qx, qz = e + r, np.abs(self.z - z) - h + r
        d = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qz, 0) ** 2) + np.minimum(np.maximum(qx, qz), 0) - r
        return self._c(d.astype(np.float32), coul)

    def plus(self, a, b, k=0.05):
        """Réunion douce."""
        if k <= 0:
            h = (b[0] < a[0]).astype(np.float32)
            d = np.minimum(a[0], b[0])
        else:
            h = np.clip(0.5 + 0.5 * (a[0] - b[0]) / k, 0, 1)
            d = a[0] + (b[0] - a[0]) * h - k * h * (1 - h)
        c = None if a[1] is None else a[1] + (b[1] - a[1]) * h[..., None]
        return d, c

    def moins(self, a, b, k=0.04, teinte=None):
        """Creuse b dans a (teinte : couleur du fond du creux)."""
        h = np.clip(0.5 - 0.5 * (a[0] + b[0]) / k, 0, 1)
        d = a[0] + (-b[0] - a[0]) * h + k * h * (1 - h)
        c = a[1]
        if c is not None and teinte is not None:
            t = np.array(lin(teinte), np.float32)
            c = c + (t - c) * np.clip(h * 1.2, 0, 1)[..., None]
        return d, c

    def inter(self, a, b):
        return np.maximum(a[0], b[0]), a[1]

    def peindre(self, a, zone, coul, doux=0.02):
        """Colore a là où la distance `zone` est négative."""
        if a[1] is None:
            return a
        z = zone[0] if isinstance(zone, tuple) else zone
        k = np.clip(0.5 - z / (2 * doux), 0, 1)[..., None]
        t = np.array(lin(coul), np.float32)
        return a[0], a[1] + (t - a[1]) * k

    def bruit(self, f, graine=0):
        """Bruit doux (somme de sinus tournés), dans -1..1."""
        r = np.random.RandomState(graine)
        s = 0
        for i in range(6):
            v = r.normal(size=3)
            v /= np.linalg.norm(v)
            s = s + np.sin((self.x * v[0] + self.y * v[1] + self.z * v[2]) * f * (1 + 0.35 * i) + r.uniform(0, 6.28)) / (1 + 0.3 * i)
        return s / 3.2


def distances(masque, demi=1.0):
    """Image noire et blanche (tableau 0..1) -> distance signée au bord, dans l'unité de la scène (négative dedans)."""
    from scipy import ndimage
    m = masque > 0.5
    u = 2 * demi / masque.shape[0]
    return ((ndimage.distance_transform_edt(~m) - ndimage.distance_transform_edt(m)) * u).astype(np.float32)


def lettres(t, police=OSWALD, demi=1.0, largeur=1.7, hauteur=1.6, taille=1024, gras=0, ex=1.0):
    """Texte dessiné en grand, centré, puis carte de distances (pour `Pate.dessin`)."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(police, 700)
    b = f.getbbox(t)
    w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new("L", (w + 80, h + 80), 0)
    ImageDraw.Draw(im).text((40 - b[0], 40 - b[1]), t, font=f, fill=255, stroke_width=gras)
    k = min(largeur / (w * ex + 2 * gras), hauteur / (h + 2 * gras)) / (2 * demi) * taille
    im = im.resize((max(1, round(im.width * k * ex)), max(1, round(im.height * k))), Image.LANCZOS)
    g = Image.new("L", (taille, taille), 0)
    g.paste(im, ((taille - im.width) // 2, (taille - im.height) // 2))
    return distances(np.asarray(g) / 255.0, demi)


def sculpte(fn, lo, hi, n, mat, lisse=True, **k):
    """Maillage lisse de la fonction fn(Pate) -> (distance, couleur), dans la boîte lo..hi, n mailles sur le plus grand côté."""
    from skimage import measure
    lo, hi = np.array(lo, float), np.array(hi, float)
    pas = (hi - lo).max() / n
    dim = np.ceil((hi - lo) / pas).astype(int) + 1
    ax = [np.arange(d, dtype=np.float32) * pas + l for d, l in zip(dim, lo)]
    X, Y, Z = np.meshgrid(*ax, indexing="ij", sparse=False)
    d, _ = fn(Pate(X, Y, Z))
    # fermeture aux bords de la boîte
    d = d.copy()
    d[0], d[-1], d[:, 0], d[:, -1], d[:, :, 0], d[:, :, -1] = (np.maximum(q, pas) for q in (d[0], d[-1], d[:, 0], d[:, -1], d[:, :, 0], d[:, :, -1]))
    v, f, _, _ = measure.marching_cubes(d, 0.0, spacing=(pas,) * 3)
    v = v + lo
    me = bpy.data.meshes.new("s")
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.astype(np.float32).ravel())
    me.loops.add(len(f) * 3)
    me.loops.foreach_set("vertex_index", f[:, ::-1].astype(np.int32).ravel())
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(0, len(f) * 3, 3, dtype=np.int32))
    me.update(calc_edges=True)
    _, c = fn(Pate(v[:, 0].astype(np.float32), v[:, 1].astype(np.float32), v[:, 2].astype(np.float32), True))
    at = me.color_attributes.new("coul", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", np.concatenate([np.clip(c, 0, 4), np.ones((len(v), 1), np.float32)], 1).astype(np.float32).ravel())
    return pose(me, mat, lisse=lisse, **k)
