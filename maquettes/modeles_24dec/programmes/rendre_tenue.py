"""Rendu d'une tenue cuite (volumes du jeu + image cuite) : lumière franche, liseré, fond transparent.   python rendre_tenue.py <tenue> [face|dos|tout] [passes] [largeur]"""
import math
import sys

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

import tenues
from tenue import CUIT

VUES = CUIT.parent / "vues"
PIV = {"tete": (0, 24, 0), "torse": (0, 12, 0), "bras": (5, 22, 0), "jambe": (1.9, 12, 0)}


def pose(nom):
    """Angles (x, y, z) en degrés de chaque partie : campé sur ses jambes, bras un peu écartés."""
    large = {"titan": 9.0, "belier": 7.5, "vipere": 6.0, "citadin": 5.0, "ours_dz": 7.5, "titan_dz": 10.0, "belier_dz": 6.5, "vipere_dz": 6.0, "sentinelle_dz": 5.5}.get(nom, 5.0)
    jambe = {"titan": 4.5, "belier": 3.5, "vipere": 3.0, "citadin": 2.5, "ours_dz": 3.5, "titan_dz": 5.0, "belier_dz": 3.0}.get(nom, 2.5)
    return {("tete", ""): (0, 4, 0), ("torse", ""): (0, 0, 0), ("bras", "d"): (-9, 0, -large), ("bras", "g"): (7, 0, large), ("jambe", "d"): (7, 0, -jambe), ("jambe", "g"): (-7, 0, jambe)}


def monter(nom):
    from PIL import Image
    t = tenues.faire(nom)
    t.cote = tenues.COTE
    t.ranger()
    W = t.cote
    im = np.asarray(Image.open(CUIT / f"{nom}.png").convert("RGB")).copy()
    for k, f in t.images.items():                                       # verres, visage : posés sur l'image cuite
        x, y, w, h = t.rect[k]
        a = f(w, h, im[y:y + h, x:x + w].copy()) if f.__code__.co_argcount > 2 else f(w, h)
        im[y:y + h, x:x + w] = a
        im[y - 1, x:x + w], im[y + h, x:x + w] = a[0], a[-1]
        im[y:y + h, x - 1], im[y:y + h, x + w] = a[:, 0], a[:, -1]
    f = CUIT / f"{nom}_final.png"
    Image.fromarray(im).save(f)
    img = bpy.data.images.load(str(f), check_existing=False)
    P = pose(nom)
    par = {}
    import casques_ext as ce
    casque = ce.choisi(nom)
    if casque:                                                          # casque de l'autre relecteur : mes pièces de tête ne servent pas
        t.faces = [f for f in t.faces if f[0] != "tete" and not f[3].startswith(ce.SANS.get(nom, ("~",)))]
    for partie, cote, p, u, lum in t.maillage():
        par.setdefault((partie, cote), []).append((p, u / W, lum))
    objs = []

    def matiere(lum):
        m = bpy.data.materials.new("lum" if lum else "corps")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        tx = m.node_tree.nodes.new("ShaderNodeTexImage")
        tx.image, tx.interpolation = img, "Closest"
        m.node_tree.links.new(tx.outputs[0], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.72
        b.inputs["Specular IOR Level"].default_value = 0.22
        if lum:
            m.node_tree.links.new(tx.outputs[0], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = 2.6
        return m
    M = [matiere(False), matiere(True)]
    for (partie, cote), l in par.items():
        vs, fs, us, ms = [], [], [], []
        for p, u, lum in l:
            if np.linalg.norm(p[2] - p[3]) < 1e-6:
                p, u = p[:3], u[:3]
            elif np.linalg.norm(p[0] - p[1]) < 1e-6:
                p, u = p[1:], u[1:]
            n = len(vs)
            vs += [tuple(q) for q in p]
            fs.append(tuple(range(n, n + len(p))))
            us += [(a, 1 - b) for a, b in u]
            ms.append(int(lum))
        me = bpy.data.meshes.new(partie + cote)
        me.from_pydata(vs, [], fs)
        lu = me.uv_layers.new(name="uv")
        for i, q in enumerate(us):
            lu.data[i].uv = q
        for m in M:
            me.materials.append(m)
        for i, k in enumerate(ms):
            me.polygons[i].material_index = k
        o = bpy.data.objects.new(partie + cote, me)
        bpy.context.scene.collection.objects.link(o)
        a = P[(partie, cote)]
        c = Vector(PIV[partie])
        if cote == "g":
            c.x = -c.x
        o.matrix_world = Matrix.Translation(c) @ Euler([math.radians(v) for v in a]).to_matrix().to_4x4() @ Matrix.Translation(-c)
        objs.append(o)
    if casque:
        ext, nf = ce.poser(casque)
        ext["base"] = ce.tete_base()
        for partie, o in ext.items():
            a = P[("torse", "")] if partie == "torse" else P[("tete", "")]
            c = Vector(PIV["torse" if partie == "torse" else "tete"])
            o.matrix_world = Matrix.Translation(c) @ Euler([math.radians(v) for v in a]).to_matrix().to_4x4() @ Matrix.Translation(-c)
            objs.append(o)
        print("[rendu] casque", casque, nf, "faces ; corps", len(t.maillage()), "faces", flush=True)
    return t, objs


def lampe(nom, pos, cible, taille, force, coul):
    d = bpy.data.lights.new(nom, "AREA")
    d.size, d.energy, d.color = taille, force, coul
    o = bpy.data.objects.new(nom, d)
    o.location = pos
    o.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)


def rendre(nom, vues=("face", "dos"), passes=40, W=640):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device, s.cycles.samples = "CPU", passes
    s.cycles.use_denoising, s.cycles.denoiser = True, "OPENIMAGEDENOISE"
    s.cycles.max_bounces = 3
    s.render.threads_mode, s.render.threads = "FIXED", 2
    s.view_settings.view_transform = "Standard"
    s.render.film_transparent = True
    t, objs = monter(nom)
    r = bpy.data.objects.new("racine", None)
    s.collection.objects.link(r)
    for o in objs:
        m = o.matrix_world.copy()
        o.parent = r
        o.matrix_world = m
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.70, 0.73, 0.79, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.46
    # sol invisible qui assombrit les pieds
    # la caméra regarde vers +z ; droite de l'image = -x
    lampe("cle", (44, 66, -66), (0, 17, 0), 26, 98000, (1.0, 0.965, 0.91))                          # lumière du jour, sans liseré
    lampe("appoint", (-66, 26, -48), (0, 16, 0), 60, 20000, (0.95, 0.97, 1.0))
    lampe("arriere", (-20, 60, 70), (0, 19, 0), 50, 24000, (0.92, 0.95, 1.0))
    c = bpy.data.cameras.new("c")
    c.lens, c.sensor_width = 85, 36
    cam = bpy.data.objects.new("c", c)
    s.collection.objects.link(cam)
    s.camera = cam
    H = int(W * 1.5)
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H, 100
    h = 42.0                                                            # hauteur visible au milieu
    d = h * (W / H) * c.lens / c.sensor_width if W > H else h / (c.sensor_width / c.lens)
    c.sensor_fit = "VERTICAL"
    c.sensor_height = 36
    cam.location = (0, 21.5, -d)
    cam.rotation_euler = (Vector((0, 17.6, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    for v in vues:
        r.rotation_euler = (0, math.radians({"face": -30, "dos": 150}[v]), 0)
        s.render.filepath = str(VUES / f"{nom}_{v}.png")
        bpy.ops.render.render(write_still=True)
        print("[rendu]", nom, v, flush=True)


if __name__ == "__main__":
    v = sys.argv[2] if len(sys.argv) > 2 else "tout"
    for n in sys.argv[1].split(","):
        rendre(n, ("face", "dos") if v == "tout" else (v,), int(sys.argv[3]) if len(sys.argv) > 3 else 40, int(sys.argv[4]) if len(sys.argv) > 4 else 640)
