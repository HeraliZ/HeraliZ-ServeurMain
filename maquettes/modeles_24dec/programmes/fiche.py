"""Fiche d'une tenue : pièces séparées, puis portée par un personnage dans la vraie pose de tir du jeu (bras levés de TaCZ, tête tournée, un pied devant).
python fiche.py <actuelle|nouvelle> <pieces|portee|tout> [passes] [largeur pièce] [largeur portée]"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

import jeu
from jeu import PIVOTS, zyx

VUES = Path("TRAVAIL/modeles/armures/vues")
NOUV = Path("TRAVAIL/modeles/armures/jeu")
CASQUES = Path("TRAVAIL/armures/sortie5")
PIECES = ("head", "chest", "vest", "hands", "legs", "knees", "feet")
PIV = {k: np.array([-v[0], 24 - v[1], v[2]], float) for k, v in PIVOTS.items()}
# repos : bras un peu écartés, jambes un peu ouvertes
FICHE = {"right_arm": (0, 0, 9), "left_arm": (0, 0, -9), "right_leg": (0, 0, 3.5), "left_leg": (0, 0, -3.5)}
GANTS = {"right_arm": (180, 78, 4), "left_arm": (180, -78, -4)}             # doigts vers le haut, dos des mains vers nous
RAPPROCHE = {"hands": 1.9, "knees": 0.0, "feet": 0.0}                         # les deux gants côte à côte
T = 11.0                                                                       # tête tournée
TIR = {"head": (-3, -T, 0), "right_arm": (80, 17 - T, 0), "left_arm": (80, -46 - T, 0), "right_leg": (-14, 0, 1.5), "left_leg": (14, 0, -1.5)}
# arme basse : canon vers le sol, bras gauche au repos, un pied devant (toute la tenue se voit)
BASSE = {"head": (2, -14, 0), "right_arm": (31, 8, 5), "left_arm": (-9, 0, -7), "right_leg": (-8, 0, 2.5), "left_leg": (9, 0, -2.5)}


def tourne(l, part, pose):
    if part not in pose:
        return l
    R, c = zyx(pose[part]), PIV[part]
    return [((q - c) @ R.T + c, u) for q, u in l]


def source(version, tenue, piece):
    """Fichier de la pièce et racine des images."""
    if version == "actuelle":
        return jeu.EQ / f"armor/{tenue}/{piece}.json", jeu.EQ
    if piece in ("head", "face"):
        b = CASQUES / f"armor/{tenue}_b/{piece}.json"
        return (b if b.exists() else CASQUES / f"armor/{tenue}/{piece}.json"), CASQUES
    return NOUV / f"armor/{tenue}/{piece}.json", NOUV


def mailles(version, tenue, piece, pose):
    f, racine = source(version, tenue, piece)
    P, img = jeu.piece(f, racine)
    return [jeu.maille(f"{piece}_{k}", tourne(l, k, pose), img) for k, l in P.items()], sum(len(l) for l in P.values())


def boite(nom, a, b, coul, part, pose):
    (x0, y0, z0), (x1, y1, z1) = a, b
    F = [[(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], [(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)],
         [(x1, y1, z0), (x1, y1, z1), (x1, y0, z1), (x1, y0, z0)], [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]]
    U = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float)
    return jeu.maille(nom, tourne([(np.array(q, float), U) for q in F], part, pose), coul)


def personnage(pose):
    import casques_ext as ce
    peau, haut, bas = (0.36, 0.23, 0.16), (0.050, 0.052, 0.050), (0.045, 0.050, 0.060)
    o = [boite("torse", (-4, 12, -2), (4, 24, 2), haut, "body", pose)]
    for s, k in ((1, "right"), (-1, "left")):
        a, b = sorted((s * 4, s * 8))
        o.append(boite("bras_" + k, (a, 12, -2), (b, 24, 2), peau, k + "_arm", pose))
        a, b = sorted((s * -0.1, s * 3.9))
        o.append(boite("jambe_" + k, (a, 0, -2), (b, 12, 2), bas, k + "_leg", pose))
    t = ce.tete_base()
    R, c = zyx(pose.get("head", (0, 0, 0))), PIV["head"]
    for v in t.data.vertices:
        v.co = Vector(R @ (np.array(v.co) - c) + c)
    return o + [t]


def arme_en_main(pose, nom="m4a1", s=0.50):
    F, img, _ = jeu.arme(nom)
    R, c = zyx(pose["right_arm"]), PIV["right_arm"]
    g = np.array([0, 6.6, -2.2])
    H = np.array([0.9, -10.0, -0.3])
    out = []
    for q, u in F:
        d = (q - g) * s
        l = np.stack([d[:, 0], d[:, 2], -d[:, 1]], 1) + H
        out.append((l @ R.T + c, u))
    return jeu.maille("arme", out, img, rug=0.5, spec=0.35)


def scene(passes, W, H):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device, s.cycles.samples = "CPU", passes
    s.cycles.use_denoising, s.cycles.denoiser = True, "OPENIMAGEDENOISE"
    s.cycles.max_bounces = 3
    s.render.threads_mode, s.render.threads = "FIXED", 2
    s.view_settings.view_transform = "Standard"
    s.render.film_transparent = True
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.72, 0.74, 0.79, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.50
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H, 100
    s.render.image_settings.file_format, s.render.image_settings.color_mode = "PNG", "RGBA"
    return s


def lampe(nom, pos, cible, taille, force, coul):
    d = bpy.data.lights.new(nom, "AREA")
    d.size, d.energy, d.color = taille, force, coul
    o = bpy.data.objects.new(nom, d)
    o.location = pos
    o.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)


def camera(objs, W, H, haut=9.0, marge=1.10, cadre=None):
    """Caméra devant (elle regarde vers +z), cadrée sur les objets."""
    P = np.array([o.matrix_world @ v.co for o in objs for v in o.data.vertices])
    a, b = P.min(0), P.max(0)
    c = (a + b) / 2 if cadre is None else np.array(cadre[0], float)
    f = Vector((0, -math.sin(math.radians(haut)), math.cos(math.radians(haut))))
    cam = bpy.data.cameras.new("c")
    cam.sensor_fit, cam.sensor_width, cam.sensor_height, cam.lens = "VERTICAL", 36, 36, 85
    o = bpy.data.objects.new("c", cam)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    if cadre is None:
        R = np.array(f.to_track_quat("-Z", "Y").to_matrix()).T
        q = (P - c) @ R.T
        h = max(np.ptp(q[:, 1]), np.ptp(q[:, 0]) * H / W) * marge
        c = c + R.T @ np.array([(q[:, 0].max() + q[:, 0].min()) / 2, (q[:, 1].max() + q[:, 1].min()) / 2, 0])
        prof = np.abs(q[:, 2]).max()
    else:
        h, prof = cadre[1], 0
    d = h * cam.lens / 36 + prof
    o.location = Vector(c) - f * d
    o.rotation_euler = f.to_track_quat("-Z", "Y").to_euler()


def sol(y, taille=400):
    me = bpy.data.meshes.new("sol")
    me.from_pydata([(-taille, y, -taille), (taille, y, -taille), (taille, y, taille), (-taille, y, taille)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new("sol", me)
    bpy.context.scene.collection.objects.link(o)
    o.is_shadow_catcher = True


def tourner(objs, a):
    r = bpy.data.objects.new("racine", None)
    bpy.context.scene.collection.objects.link(r)
    for o in objs:
        o.parent = r
    r.rotation_euler = (0, math.radians(a), 0)
    bpy.context.view_layer.update()


def eclairer(k=1.0, y=16):
    lampe("cle", (44 * k, y + 50 * k, -60 * k), (0, y, 0), 24 * k, 92000 * k * k, (1.0, 0.965, 0.91))
    lampe("appoint", (-66 * k, y + 10 * k, -48 * k), (0, y, 0), 60 * k, 20000 * k * k, (0.95, 0.97, 1.0))
    lampe("arriere", (-20 * k, y + 44 * k, 70 * k), (0, y, 0), 50 * k, 26000 * k * k, (0.92, 0.95, 1.0))


def fiche_pieces(version, tenue, passes, W, seules=None):
    for p in seules or PIECES:
        scene(passes, W, W)
        l, n = mailles(version, tenue, p, GANTS if p == "hands" else FICHE)
        if RAPPROCHE.get(p):
            for o in l:
                s = 1 if "right" in o.name else -1
                for v in o.data.vertices:
                    v.co.x -= s * RAPPROCHE[p]
        tourner(l, -14 if p == "hands" else -32)
        Y = min((o.matrix_world @ v.co).y for o in l for v in o.data.vertices)
        P = np.array([o.matrix_world @ v.co for o in l for v in o.data.vertices])
        t = float(np.ptp(P, 0).max())
        eclairer(max(0.45, t / 32), float(P[:, 1].mean()))
        sol(Y - 0.02)
        camera(l, W, W, haut=14, marge=1.13)
        f = VUES / f"fiche_{version}_{tenue}_{p}.png"
        bpy.context.scene.render.filepath = str(f)
        bpy.ops.render.render(write_still=True)
        print("[fiche]", version, tenue, p, n, "faces", flush=True)


def fiche_portee(version, tenue, passes, W, vues=("face", "dos"), arme="m4a1", POSE=BASSE, suf=""):
    H = int(W * 1.42)
    scene(passes, W, H)
    l = personnage(POSE)
    n = 0
    for p in PIECES:
        m, k = mailles(version, tenue, p, POSE)
        l += m
        n += k
    l.append(arme_en_main(POSE, arme))
    Y = min(v.co.y for o in l for v in o.data.vertices)
    tourner(l, 0)
    r = l[0].parent
    eclairer(1.0, 16)
    sol(Y)
    camera(l, W, H, haut=6, cadre=((0, 16.6, 0), 41.5))
    for v in vues:
        r.rotation_euler = (0, math.radians({"face": -34, "dos": 146}[v]), 0)
        f = VUES / f"portee{suf}_{version}_{tenue}_{v}.png"
        bpy.context.scene.render.filepath = str(f)
        bpy.ops.render.render(write_still=True)
        print("[portee]", version, tenue, v, n, "faces", flush=True)


if __name__ == "__main__":
    ver, quoi = sys.argv[1], sys.argv[2]
    passes = int(sys.argv[3]) if len(sys.argv) > 3 else 16
    W1, W2 = int(sys.argv[4]) if len(sys.argv) > 4 else 300, int(sys.argv[5]) if len(sys.argv) > 5 else 560
    if quoi in ("pieces", "tout"):
        fiche_pieces(ver, "vipere", passes, W1, sys.argv[6].split(",") if len(sys.argv) > 6 else None)
    if quoi in ("portee", "tout"):
        fiche_portee(ver, "vipere", passes, W2)
    if quoi == "tir":
        fiche_portee(ver, "vipere", passes, W2, vues=("face",), POSE=TIR, suf="_tir")
