"""Pose des casques de l'autre relecteur (format du jeu : armor/<nom>/head.json, 512 x 512) et de la nouvelle tête du créateur de personnages sur mes tenues, pour le rendu."""
import json
from pathlib import Path

import numpy as np

SRC = Path("TRAVAIL/armures/sortie5")
CUIT = Path("TRAVAIL/modeles/armures/cuit")
VISAGE = "TRAVAIL/modeles/armures/tete_10_{}.png"
# tenue -> casques possibles, le premier qui existe est pris ; vide : la mienne
POUR = {"sentinelle_dz": ("fantassin",), "vipere_dz": ("vipere_c", "fantassin"), "belier_dz": ("belier_c",), "ours_dz": ("acier",), "titan_dz": ("titan_c",)}
SANS = {"vipere_dz": ("cheche_b",)}                                       # mes pièces du corps que son chèche remplace


def choisi(tenue):
    for n in POUR.get(tenue, ()):
        if (SRC / f"armor/{n}/head.json").exists() and (SRC / f"textures/models/armor/{n}.png").exists():
            return n
    return None


def _maille(nom, faces, image, alpha):
    """Maille Blender : faces = [(points (4, 3) haut gauche, haut droite, bas droite, bas gauche ; uv (4, 2) en 0..1, origine en haut)]."""
    import bpy
    vs, fs, us = [], [], []
    for p, u in faces:
        n = len(vs)
        p, u = [tuple(q) for q in p], [tuple(q) for q in u]
        g = [i for i in range(4) if all(np.linalg.norm(np.array(p[i]) - p[j]) > 1e-5 for j in range(i))]
        if len(g) < 3:
            continue
        vs += [p[i] for i in g]
        fs.append(tuple(range(n, n + len(g))))
        us += [(u[i][0], 1 - u[i][1]) for i in g]
    me = bpy.data.meshes.new(nom)
    me.from_pydata(vs, [], fs)
    l = me.uv_layers.new(name="uv")
    for i, u in enumerate(us):
        l.data[i].uv = u
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    tx = m.node_tree.nodes.new("ShaderNodeTexImage")
    tx.image, tx.interpolation = bpy.data.images.load(str(image), check_existing=False), "Closest"
    m.node_tree.links.new(tx.outputs[0], b.inputs["Base Color"])
    if alpha:
        m.node_tree.links.new(tx.outputs[1], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.72
    b.inputs["Specular IOR Level"].default_value = 0.20
    me.materials.append(m)
    o = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def tete_base():
    """Tête du personnage : cube de 8, visage et profils de la nouvelle tête, reste couleur cheveux."""
    from PIL import Image
    f = CUIT / "tete_base.png"
    im = Image.new("RGB", (256, 256), (58, 38, 26))
    for a, xy in ((0, (0, 0)), (90, (128, 0)), (-90, (0, 128))):
        im.paste(Image.open(VISAGE.format(a)).convert("RGB").crop((126, 150, 877, 901)).resize((128, 128), Image.LANCZOS), xy)
    im.save(f)
    k = 3.99
    y0, y1 = 24.0, 32.0
    R = lambda x, y: [(x, y), (x + 0.5, y), (x + 0.5, y + 0.5), (x, y + 0.5)]
    F = [([(k, y1, -k), (-k, y1, -k), (-k, y0, -k), (k, y0, -k)], R(0, 0)), ([(k, y1, k), (k, y1, -k), (k, y0, -k), (k, y0, k)], R(0.5, 0)), ([(-k, y1, -k), (-k, y1, k), (-k, y0, k), (-k, y0, -k)], R(0, 0.5)),
         ([(-k, y1, k), (k, y1, k), (k, y0, k), (-k, y0, k)], R(0.5, 0.5)), ([(k, y1, k), (-k, y1, k), (-k, y1, -k), (k, y1, -k)], R(0.5, 0.5))]
    return _maille("tete_base", F, f, False)


def poser(nom):
    """{partie: objet} du casque : tête (suit la tête) et bas du chèche (suit le torse)."""
    from PIL import Image
    d = json.loads((SRC / f"armor/{nom}/head.json").read_text())
    img = SRC / f"textures/models/armor/{nom}.png"
    W, H = Image.open(img).size
    out = {}
    for partie, l in d["faces"].items():
        F = []
        for f in l:
            v = np.array(f["v"], float).reshape(4, 3)
            p = np.stack([-v[:, 0], 24 - v[:, 1], v[:, 2]], 1)
            u = np.array(f["uv"], float)
            u = np.array([(u[0], u[1]), (u[0] + u[2], u[1]), (u[0] + u[2], u[1] + u[3]), (u[0], u[1] + u[3])]) if len(u) == 4 else u.reshape(4, 2)
            F.append((p, u / (W, H)))
        out[{"head": "tete", "body": "torse"}.get(partie, partie)] = _maille(f"{nom}_{partie}", F, img, True)
    return out, sum(len(l) for l in d["faces"].values())
