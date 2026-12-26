#!/usr/bin/env python3
"""Masques à gaz et brassards (26/12) : cubes droits de Minecraft, peints point par point au grain des tenues (8 points par unité), icônes comprises.

    python modules/equipement/outils/tenues/masques.py                     tout, dans les ressources du mod
    python modules/equipement/outils/tenues/masques.py --vers DOSSIER       la même chose dans un autre dossier (essais)

Chaque face est peinte à part, et les faces cachées ne sont pas écrites. Faces dessinées : 30 pour le masque civil, 64 pour le masque militaire (222 avant le
26/12), 22 pour le brassard (57). Sous un casque, le jeu cache l'os « armorHead_libre » (cagoule ou harnais large, par-dessus les cheveux) et montre
« armorHead_casque » (le même, près de la tête) : GearRenderer.sousCasque. Mêmes noms de modèles et d'images qu'avant. Jamais de retouche à la main."""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lire  # noqa: E402
from pix import Piece, Rampe, alea  # noqa: E402

RES = lire.EQ
D = 8
CAOUTCHOUC = Rampe("#0e0f11", "#17191b", "#222427", "#303337", "#43474c", "#5b6066", base=2)
ACIER = Rampe("#25282b", "#3d4246", "#5c6368", "#838b90", "#acb3b6", "#d3d8d8", base=2)
LAITON = Rampe("#3a2a12", "#61471d", "#8d6a2c", "#b58d42", "#d8b566", "#f0d899", base=2)
CARTOUCHE = Rampe("#1d251b", "#2c3828", "#3f4f38", "#54684a", "#70855f", "#93a67d", base=2)
VERRE = Rampe("#10191c", "#1b2a2e", "#2b4147", "#45646a", "#7ea3a6", "#d5e8e6", base=2)
SANGLE = Rampe("#15171a", "#212428", "#30343a", "#434850", "#5b616a", base=2)
PAPIER = Rampe("#8f897a", "#b8b19e", "#d8d2c0", "#efeadb", base=2)


class Modele(Piece):
    """Cubes de GeckoLib : peints droits, tournés par le fichier. x = droite du personnage, y = haut (tête 24 à 32), devant = -z."""
    def __init__(self, os, pivot):
        super().__init__(D)
        self.os, self.pivot, self.cubes, self.partie = os, pivot, [], ""

    def cube(self, a, b, peintre, faces, rot=None, pivot=None):
        a, b = np.minimum(a, b), np.maximum(a, b)
        n = len(self.f)
        self.boite(a, b, lambda t, k: (setattr(t, "s", t.x + t.z), peintre(t, k))[1], faces)
        self.cubes.append((a, b, rot, pivot, faces.split(), n, self.partie))

    def miroir_cube(self, a, b, peintre, faces, rot=None, pivot=None):
        """Le même cube à droite puis à gauche ; le peintre reçoit les mêmes places, retournées."""
        a, b = np.minimum(a, b), np.maximum(a, b)
        self.cube(a, b, peintre, faces, rot, pivot)
        n, A, B = len(self.f), np.array([-b[0], a[1], a[2]]), np.array([-a[0], b[1], b[2]])
        k = {"droite": "gauche", "gauche": "droite"}
        avant = {f: self.f[self.cubes[-1][5] + i][2] for i, f in enumerate(faces.split())}
        F = [k.get(f, f) for f in faces.split()]
        self.boite(A, B, lambda t, f: t.im.__setitem__(slice(None), avant[k.get(f, f)][:, ::-1]), " ".join(F))
        self.cubes.append((A, B, None if rot is None else (rot[0], -rot[1], -rot[2]), None if pivot is None else (-pivot[0], pivot[1], pivot[2]), F, n, self.partie))

    def ecrire(self, racine, geo, image, identifiant):
        self.ranger()
        H, W = self.image.shape[:2]
        f = racine / f"textures/armor/{image}.png"
        f.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(self.image).save(f, optimize=True)
        N = {"devant": "north", "arriere": "south", "droite": "east", "gauche": "west", "haut": "up", "bas": "down"}
        r, L = lambda v: [round(float(x), 4) + 0.0 for x in v], {"": []}
        for a, b, rot, pivot, faces, n, partie in self.cubes:
            c = {"origin": r((-b[0], a[1], a[2])), "size": r(b - a)}
            if rot is not None:
                c["pivot"], c["rotation"] = r((-pivot[0], pivot[1], pivot[2])), r((-rot[0], -rot[1], rot[2]))
            c["uv"] = {}
            for i, k in enumerate(faces):
                u = self.uv[n + i]
                c["uv"][N[k]] = {"uv": r(u[0]), "uv_size": r(u[2] - u[0])}
            L.setdefault(partie, []).append(c)
        O = [{"name": self.os, "pivot": self.pivot, "cubes": L.pop("")}] + [{"name": self.os + k, "parent": self.os, "pivot": self.pivot, "cubes": v} for k, v in L.items()]
        d = {"identifier": identifiant, "texture_width": W, "texture_height": H, "visible_bounds_width": 3, "visible_bounds_height": 3.5, "visible_bounds_offset": [0, 1.25, 0]}
        g = racine / f"geo/{geo}.geo.json"
        g.parent.mkdir(parents=True, exist_ok=True)
        g.write_text(json.dumps({"format_version": "1.12.0", "minecraft:geometry": [{"description": d, "bones": O}]}, separators=(",", ":")) + "\n",
                     encoding="utf-8", newline="\n")
        return len(self.f), (W, H)


def relire(geo, image, racine=RES, cache=("_casque",)):
    """Ce que GeckoLib dessine (cache : fins de nom des os que le jeu cache) : ([(points, normale, uv)], image), au repère de l'atelier (x retourné, rotations Z puis Y puis X autour du pivot)."""
    g = json.loads((racine / f"geo/{geo}.geo.json").read_text(encoding="utf-8"))["minecraft:geometry"][0]
    W, H, Q = g["description"]["texture_width"], g["description"]["texture_height"], []
    for o in g["bones"]:
        if o["name"].endswith(tuple(cache)):
            continue
        for c in o.get("cubes", []):
            f = c.get("inflate", 0)
            a = np.array([-(c["origin"][0] + c["size"][0]), c["origin"][1], c["origin"][2]], float) - f
            b = a + np.array(c["size"], float) + 2 * f
            P = Piece(1)
            P.boite(a, b, lambda t, k: None, "devant arriere droite gauche haut bas")
            for k, (_, q, *_r) in zip(("north", "south", "east", "west", "up", "down"), P.f):
                if isinstance(c["uv"], dict):
                    if k not in c["uv"]:
                        continue
                    (u, v), (w, h) = c["uv"][k]["uv"], c["uv"][k]["uv_size"]
                else:                                                             # dépliage ordinaire de Minecraft
                    (dx, dy, dz), (U, V) = c["size"], c["uv"]
                    u, v, w, h = {"east": (U, V + dz, dz, dy), "north": (U + dz, V + dz, dx, dy), "west": (U + dz + dx, V + dz, dz, dy), "south": (U + 2 * dz + dx, V + dz, dx, dy),
                                  "up": (U + dz, V, dx, dz), "down": (U + dz + dx, V + dz, dx, -dz)}[k]
                q, n = np.array(q), np.cross(q[2] - q[0], q[3] - q[1])
                n = n / np.linalg.norm(n)
                for rot, pv in ((c.get("rotation"), c.get("pivot")), (o.get("rotation"), o.get("pivot"))):
                    if rot:
                        R, p = lire.zyx((-rot[0], -rot[1], rot[2])), np.array([-pv[0], pv[1], pv[2]], float)
                        q, n = (q - p) @ R.T + p, n @ R.T
                Q.append((q, n, np.array([(u, v), (u, v + h), (u + w, v + h), (u + w, v)], float) / (W, H)))
    return Q, Image.open(racine / f"textures/armor/{image}.png").convert("RGBA")


# ------------------------------------------------------------------------------------------------ peinture
def met(t, m, r, i):
    t.im[m, :3] = r(np.full(t.i.shape, i))[m]


def ombre(t, m, k):
    t.im[m, :3] *= k


def matiere(t, r, k, g=3):
    """Caoutchouc : aplat, paquets de points à peine plus clairs ou plus sombres, bord clair en haut, bord sombre en bas."""
    t.aplat(r)
    a = alea(np.floor((t.x + t.z) * D / 3 + 90).astype(int), np.floor(t.y * D / 2).astype(int), g)
    t.im[a > 0.88, :3] *= 1.035
    t.im[a < 0.12, :3] *= 0.965


def liseres(t, r, haut=1, bas=-1, cotes=0):
    if cotes:
        met(t, t.bord("gauche") | t.bord("droite"), r, r.base + cotes)
    met(t, t.bord("haut"), r, r.base + haut)
    met(t, t.bord("bas"), r, r.base + bas)


def trait(t, u, v, m, r, i, large=0.5):
    """Points de m où |u - v| tient dans un trait d'un point (u, v en unités)."""
    met(t, m & (np.abs(u - v) * D <= large), r, i)


def oeil(t, k, monture, verre=VERRE, rayon=1.0, fond=None):
    """Oculaire rond : monture de métal, joint sombre, verre avec son reflet en biais."""
    fond = fond or CAOUTCHOUC
    t.aplat(fond, i=0)
    if k != "devant":
        met(t, t.bord("haut"), fond, fond.base + 1)
        return
    cx, cy = (t.w - 1) / 2, (t.h - 1) / 2
    x, y = t.u - cx, t.v - cy
    d = np.hypot(x, y) / D
    met(t, t.v == 0, fond, fond.base + 1)
    met(t, t.v == t.h - 1, fond, fond.base - 1)
    m = d <= rayon + 0.28
    met(t, m, monture, monture.base)
    met(t, m & (y < -0.55 * rayon * D), monture, monture.base + 2)
    met(t, m & (y > 0.75 * rayon * D), monture, monture.base - 1)
    met(t, d <= rayon + 0.06, CAOUTCHOUC, 0)
    g = d <= rayon - 0.06
    met(t, g, verre, verre.base)
    met(t, g & (y > 0.35 * rayon * D), verre, verre.base + 1)
    met(t, g & (y < -0.45 * rayon * D), verre, verre.base - 1)
    e = x + y
    met(t, g & (e >= -6) & (e <= -4), verre, 4)
    met(t, g & (e == -5) & (np.abs(x - y) < 6), verre, 5)
    met(t, g & (e == -1), verre, verre.base + 1)


def disque(t, r, rayon, trous=True, i=0):
    """Fond de cartouche : anneau, gorge, grille de trous."""
    cx, cy = (t.w - 1) / 2, (t.h - 1) / 2
    x, y = t.u - cx, t.v - cy
    d = np.hypot(x, y) / D
    met(t, d <= rayon, r, r.base + i)
    met(t, (d <= rayon) & (d > rayon - 0.16), r, r.base + i + 1)
    met(t, (d <= rayon - 0.16) & (d > rayon - 0.30), r, r.base + i - 2)
    if trous:
        c = (np.floor(x).astype(int) % 2 == 0) & (np.floor(y).astype(int) % 2 == 0)
        met(t, (d <= rayon - 0.36) & c, r, 0)


def civil(gomme):
    """Masque intégral de la défense civile : cagoule de caoutchouc moulé, deux oculaires ronds, cartouche verte vissée au menton. 30 faces."""
    o, b = Modele("armorHead", [0, 24, 0]), gomme.base

    def cagoule(t, k):
        matiere(t, gomme, k)
        if k == "haut":
            trait(t, t.x, 0, t.x > -9, gomme, b + 1, 1.0)                          # ligne de moule
            met(t, t.bord("haut") | t.bord("bas"), gomme, b + 1)
            return
        met(t, t.bord("haut"), gomme, b + 1)
        ombre(t, t.y < 24.6, 0.90)
        met(t, (t.y < 23.75), gomme, b + 1)                                           # ourlet roulé du cou
        met(t, (t.y >= 23.75) & (t.y < 23.88), gomme, b - 2)
        if k == "devant":
            x = np.abs(t.x)
            trait(t, t.x, 0, t.y > 29.9, gomme, b + 1, 1.0)
            trait(t, t.x, 0, (t.y > 29.75) & (t.y < 29.9), gomme, b - 1, 1.0)
            met(t, (np.hypot(x - 1.95, t.y - 28.2) < 1.72) & (np.hypot(x - 1.95, t.y - 28.2) > 1.52), gomme, b - 1)      # creux autour des yeux
            ombre(t, (x < 1.7) & (t.y < 27.0) & (t.y > 23.9), 0.88)
            for c in (0.3,):                                                     # pli de la joue
                trait(t, t.y, 26.4 - c - 0.55 * np.maximum(x - 2.1, 0) ** 1.3, (x > 2.0) & (x < 4.1), gomme, b - 1)
                trait(t, t.y, 26.4 + 1 / D - c - 0.55 * np.maximum(x - 2.1, 0) ** 1.3, (x > 2.0) & (x < 4.1), gomme, b + 1)
        elif k == "arriere":
            trait(t, t.x, 0, t.y > 24, gomme, b - 1, 0.6)
            for y in (25.2, 26.0, 27.0):
                trait(t, t.y, y + 0.05 * t.x ** 2, np.abs(t.x) < 3.2, gomme, b - 1)
                trait(t, t.y, y - 1 / D + 0.05 * t.x ** 2, np.abs(t.x) < 3.2, gomme, b + 1)
        else:
            d = np.hypot(t.z - 0.2, (t.y - 27.9) * 0.82)                                                                      # bossage de l'oreille
            met(t, (d < 1.35) & (d > 1.15), gomme, b - 1)
            met(t, (d <= 1.15), gomme, b)
            met(t, (d <= 1.15) & (d > 0.98) & (t.y > 27.9), gomme, b + 1)
            for c in (0.0, 0.8):                                                                                              # plis du cou
                trait(t, t.y, 25.6 - c + 0.28 * (t.z + 1), (t.z > -3.6) & (t.z < 2.6 - c), gomme, b - 1)
                trait(t, t.y, 25.6 + 1 / D - c + 0.28 * (t.z + 1), (t.z > -3.6) & (t.z < 2.6 - c), gomme, b + 1)
    for o.partie, e, h in (("_libre", 4.55, 32.55), ("_casque", 4.08, 32.08)):
        o.cube((-e, 23.4, -e), (e, h, e), cagoule, "devant arriere droite gauche haut")
    o.partie = ""
    o.miroir_cube((0.55, 26.85, -4.95), (3.35, 29.55, -4.1), lambda t, k: oeil(t, k, LAITON if gomme is NOIRE else ACIER, rayon=0.98, fond=gomme), "devant droite gauche haut bas")

    def nez(t, k):
        matiere(t, gomme, k)
        liseres(t, gomme, 1, -1)
        if k in ("droite", "gauche"):
            trait(t, t.z, -5.35, t.y > 0, gomme, b - 1)
    o.cube((-1.3, 23.5, -5.95), (1.3, 26.5, -4.1), nez, "devant droite gauche haut bas")

    def cartouche(t, k):
        t.aplat(CARTOUCHE)
        if k == "devant":
            met(t, t.v == 0, CARTOUCHE, 3)
            disque(t, CARTOUCHE, 1.30)
            return
        c = {"droite": t.y, "gauche": t.y}.get(k, t.x)
        if k in ("droite", "gauche"):
            met(t, t.v < t.h // 4, CARTOUCHE, 3)
            ombre(t, t.v >= t.h - t.h // 4, 0.8)
        z = np.floor((t.z + 8.6) * D + 1e-6).astype(int)
        met(t, z == 4, CARTOUCHE, 1)                                                 # gorges de la tôle
        met(t, z == 5, CARTOUCHE, 4 if k != "bas" else 2)
        met(t, z == 0, ACIER, 3)
        if k == "haut":                                                              # étiquette de papier
            m = (np.abs(c) < 0.75) & (z >= 7) & (z <= 12)
            met(t, m, PAPIER, 2)
            met(t, m & (z % 2 == 0) & (np.abs(c) < 0.5), PAPIER, 0)
    p = dict(rot=(-24, 0, 0), pivot=(0, 24.2, -5.6))
    o.cube((-1.55, 22.55, -8.4), (1.55, 24.85, -5.3), cartouche, "devant droite gauche haut bas", **p)
    o.cube((-1.15, 22.15, -8.36), (1.15, 25.25, -5.3), cartouche, "devant droite gauche haut bas", **p)
    return o


def militaire(coque, dessus=None, verre=VERRE, tampon=None, icone=False):
    """Masque de combat : coque souple, deux grands oculaires, deux cartouches basses, soupape au centre, harnais à cinq sangles. 64 faces.
    Les verres sont ouverts : on voit le regard du joueur, avec un reflet de quelques points pleins (icone : verre peint, et sans le harnais)."""
    o, b = Modele("armorHead", [0, 24, 0]), coque.base
    dessus = dessus or CAOUTCHOUC

    def face(t, k):
        matiere(t, coque, k)
        x = np.abs(t.x)
        if k == "devant":
            liseres(t, coque, 1, -1)
            met(t, (t.y > 29.72) & (t.y < 29.85), coque, b - 1)                                                             # lèvre du front
            trait(t, t.x, 0, (t.y > 26.3) & (t.y < 29.6), coque, b + 1, 1.0)                                               # arête du nez
            c = 0.45
            trait(t, t.y, 26.3 - c - 0.45 * (x - 1.8), (x > 1.8) & (x < 4.1), coque, b - 1)
            trait(t, t.y, 26.3 + 1 / D - c - 0.45 * (x - 1.8), (x > 1.8) & (x < 4.1), coque, b + 1)
            if not icone:                                                                                                      # ouverture derrière les verres
                t.im[(x > 0.62) & (x < 3.85) & (np.abs(t.y - 27.95) < 1.32), 3] = 0
        elif k in ("droite", "gauche"):
            liseres(t, coque, 1, -1)
            z = np.floor((t.z + 4.6) * D + 1e-6).astype(int)
            met(t, z == z.max(), CAOUTCHOUC, 3)                                                                                # bord du joint
            met(t, z == z.max() - 1, CAOUTCHOUC, 1)
            for y in (29.0, 25.05):                                                                                            # boucles des sangles
                m = (np.abs(t.y - y) < 0.66) & (z >= z.max() - 11) & (z <= z.max() - 3)
                met(t, m, ACIER, 2)
                met(t, m & (np.abs(t.y - y) < 0.36) & (z >= z.max() - 9) & (z <= z.max() - 5), SANGLE, 1)
                met(t, m & (t.y > y + 0.5), ACIER, 4)
        else:
            met(t, t.bord("bas" if k == "haut" else "haut"), coque, b + 1)
    o.cube((-4.56, 23.3, -4.6), (4.56, 30.15, -2.4), face, "devant droite gauche haut bas")

    def lunette(t, k):
        r = CAOUTCHOUC
        t.aplat(r, i=0)
        met(t, t.bord("haut"), r, 4)
        if k != "devant":
            return
        met(t, t.bord("gauche") | t.bord("bas") | t.bord("droite"), r, 1)
        u, v, w, h = t.u, t.v, t.w, t.h
        g = (u >= 3) & (u < w - 3) & (v >= 3) & (v < h - 3)
        coin = ((np.minimum(u - 3, w - 4 - u) + np.minimum(v - 3, h - 4 - v)) < 3)
        met(t, g & coin, r, 1)
        g &= ~coin
        met(t, g, verre, verre.base)
        met(t, g & (v < 7), verre, verre.base - 1)
        met(t, g & (v > h - 8), verre, verre.base + 1)
        e = u + v
        met(t, g & (e >= 13) & (e <= 16), verre, 4)
        met(t, g & (e == 14) & (v > 4) & (v < h - 6), verre, 5)
        met(t, g & (e == 20), verre, verre.base + 1)
        if not icone:
            t.im[g & ~((e >= 9) & (e <= 10) & (v < 11)) & ~((e == 13) & (v < 12)), 3] = 0
    o.miroir_cube((0.32, 26.4, -4.98), (4.05, 29.5, -4.45), lunette, "devant droite gauche haut bas", rot=(0, -7, 0), pivot=(0.4, 28.0, -4.6))

    def groin(t, k):
        matiere(t, dessus, k)
        liseres(t, dessus, 2, -1)
        if k in ("droite", "gauche"):
            for z in (-5.4, -5.0):
                trait(t, t.z, z, t.y > 0, dessus, dessus.base - 1)
    o.cube((-1.55, 22.75, -5.7), (1.55, 25.95, -4.6), groin, "devant droite gauche haut bas")

    def soupape(t, k):
        t.aplat(ACIER, i=-1)
        if k == "devant":
            met(t, t.v == 0, ACIER, 3)
            disque(t, ACIER, 0.80, trous=False, i=0)
            v = t.v - (t.h - 1) // 2
            met(t, (np.hypot(t.u - (t.w - 1) / 2, t.v - (t.h - 1) / 2) / D < 0.48) & (v % 2 == 0), ACIER, 0)              # ouïes
        else:
            met(t, t.bord("haut"), ACIER, 3)
    o.cube((-0.85, 23.35, -6.15), (0.85, 25.05, -5.7), soupape, "devant droite gauche haut bas")

    def filtre(t, k):
        r = CARTOUCHE if dessus is CAOUTCHOUC else dessus
        t.aplat(r)
        if k == "devant":
            met(t, t.v == 0, r, r.base + 1)
            disque(t, r, 1.22)
            if tampon:
                d = np.hypot(t.u - (t.w - 1) / 2, t.v - (t.h - 1) / 2) / D
                met(t, (d <= 1.22) & (d > 1.06), tampon, tampon.base)
            return
        z = np.floor((t.z + 6.65) * D + 1e-6).astype(int)
        if k in ("droite", "gauche"):
            met(t, t.v < 4, r, r.base + 1)
            ombre(t, t.v >= t.h - 5, 0.8)
        met(t, z == 3, r, r.base - 1)
        met(t, z == 4, r, r.base + 2 if k != "bas" else r.base)
        met(t, z == 0, tampon or r, (tampon or r).base + 1)
    p = dict(rot=(-16, -42, 0), pivot=(3.1, 24.5, -4.65))
    o.miroir_cube((1.75, 23.55, -6.5), (4.45, 25.45, -4.65), filtre, "devant droite gauche haut bas", **p)
    o.miroir_cube((2.15, 23.15, -6.47), (4.05, 25.85, -4.65), filtre, "devant droite gauche haut bas", **p)

    if icone:
        return o

    def sangle(t, k):
        t.aplat(SANGLE)
        if k in ("haut", "bas"):
            met(t, np.ones_like(t.u, bool), SANGLE, 3 if k == "haut" else 1)
            return
        t.im[(t.u + t.v) % 2 == 0, :3] *= 0.93                                        # tissage
        met(t, t.bord("haut"), SANGLE, 3)
        met(t, t.bord("bas"), SANGLE, 1)
        met(t, (t.v == t.h // 2) & (t.u % 4 < 2), SANGLE, 4)
    def harnais(e, y):
        o.cube((-e, y, -2.4), (e, y + 1.0, e), sangle, "arriere droite gauche haut bas")
        o.cube((-e + 0.02, 24.6, -2.4), (e - 0.02, 25.5, e - 0.02), sangle, "arriere droite gauche haut bas")

    def sommet(t, k):
        t.aplat(SANGLE)
        t.im[(t.u + t.v) % 2 == 0, :3] *= 0.93
        met(t, t.bord("gauche") | t.bord("droite") if k in ("haut", "arriere") else np.ones_like(t.u, bool), SANGLE, 3)
        if k in ("haut", "arriere"):
            met(t, (np.abs(t.u - (t.w - 1) / 2) < 1) & (t.v % 4 < 2), SANGLE, 4)

    def nuque(t, k):
        t.aplat(CAOUTCHOUC, i=1)
        liseres(t, CAOUTCHOUC, 2, 0)
        if k == "arriere":
            met(t, t.bord("gauche") | t.bord("droite"), CAOUTCHOUC, 1)
            for x, y in ((3, 3), (t.w - 4, 3), (3, t.h - 4), (t.w - 4, t.h - 4)):
                met(t, (np.abs(t.u - x) < 1.1) & (np.abs(t.v - y) < 1.1), ACIER, 3)
            met(t, (np.abs(t.u - (t.w - 1) / 2) < t.w / 2 - 6) & (np.abs(t.v - (t.h - 1) / 2) < 2.2), CAOUTCHOUC, 1)       # évidement
    o.partie = "_libre"
    harnais(4.6, 28.45)
    o.cube((-0.6, 29.2, -2.5), (0.6, 32.6, 4.6), sommet, "arriere droite gauche haut")
    o.cube((-1.55, 27.7, 4.55), (1.55, 30.3, 4.9), nuque, "arriere droite gauche haut bas")
    o.partie = "_casque"
    harnais(4.12, 28.45)
    o.partie = ""
    return o


def brassard(r, icone=False):
    """Bande de toile nouée au bras droit : plis, ourlets cousus, nœud et deux bouts qui pendent. 22 faces (icone : sans dessus ni dessous, la bande est creuse)."""
    o, b = Modele("armorRightArm", [-5, 22, 0]), r.base

    def toile(t, k):
        t.aplat(r)
        if k in ("haut", "bas"):
            met(t, np.ones_like(t.u, bool), r, b + 1 if k == "haut" else b - 1)
            return
        t.im[(t.u + t.v) % 2 == 0, :3] *= 0.965                                       # trame
        if k != "gauche":                                                             # plis courts, tirés vers le nœud
            q = {"droite": np.abs(t.z), "devant": t.z * 0 + np.abs(t.x - 8.4), "arriere": np.abs(t.x - 8.4)}[k]
            for y0, p, m in ((19.95, 0.10, (0.5, 2.0)), (19.25, -0.08, (0.6, 1.7))) if k == "droite" else ((19.95, 0.06, (0, 2.6)), (19.15, -0.05, (0, 1.6))):
                trait(t, t.y, y0 + p * q, (q > m[0]) & (q < m[1]), r, b - 1)
                trait(t, t.y, y0 + 1 / D + p * q, (q > m[0]) & (q < m[1]), r, b + 1)
        met(t, t.bord("haut"), r, b + 1)
        met(t, (t.v == 2) & (t.u % 3 < 2), r, b - 1)                                   # couture des ourlets
        met(t, (t.v == t.h - 3) & (t.u % 3 < 2), r, b - 1)
        met(t, t.bord("bas"), r, b - 1)
    o.cube((3.58, 18.25, -2.42), (8.42, 20.95, 2.42), toile, "devant arriere droite gauche" + ("" if icone else " haut bas"))

    def noeud(t, k):
        t.aplat(r)
        met(t, t.bord("haut"), r, b + 1)
        met(t, t.bord("bas"), r, b - 1)
        if k == "droite":
            met(t, t.bord("gauche") | t.bord("droite"), r, b - 1)
            trait(t, t.y, 19.6 + 0.5 * t.z, t.u > 0, r, b - 1)
            trait(t, t.y, 19.6 + 1 / D + 0.5 * t.z, t.u > 0, r, b + 1)
    o.cube((8.42, 18.95, -0.62), (8.98, 20.25, 0.62), noeud, "devant arriere droite haut bas")

    def bout(t, k):
        t.aplat(r)
        if k != "droite":
            met(t, np.ones_like(t.u, bool), r, b - 1)
            return
        met(t, t.bord("gauche") | t.bord("droite"), r, b - 1)
        c = (t.w - 1) / 2
        met(t, np.abs(t.u - c + 1) < 0.6, r, b + 1)
        ombre(t, t.v < 2, 0.85)
        t.im[(t.v >= t.h - 1 - np.abs(t.u - c) * 0.6) & (t.v >= t.h - 3) & (t.u % 2 == 0), 3] = 0                    # bout effrangé
    for s, l in ((1, 2.5), (-1, 2.0)):
        o.cube((8.44, 19.3 - l, 0.1 * s if s > 0 else -0.95), (8.66, 19.3, 0.95 if s > 0 else -0.1), bout, "droite devant arriere gauche", rot=(26 * s, 0, 7), pivot=(8.55, 19.4, 0))
    o.cube((8.42, 19.1, -1.0), (8.72, 20.0, 1.0), noeud, "devant arriere droite")
    return o


NOIRE = Rampe("#121415", "#1f2224", "#2e3235", "#42474b", "#5a6066", base=2)
BLANCHE = Rampe("#85837a", "#aaa79b", "#d3d0c4", "#e4e1d6", "#f3f1e8", base=2)
COQUES = {"black": (Rampe("#121415", "#1f2325", "#303539", "#444a4f", "#5c6369", base=2), None, VERRE, None),
          "white": (Rampe("#84857f", "#abaca5", "#d6d7d0", "#e6e7e0", "#f4f5ef", base=2), CAOUTCHOUC, VERRE, None),
          "green": (Rampe("#222a1a", "#333f26", "#495835", "#5f7146", "#7c8d5e", base=2), CAOUTCHOUC, VERRE, None),
          "red": (Rampe("#3a0f0d", "#5a1814", "#80241d", "#9c372c", "#ba5544", base=2), CAOUTCHOUC, VERRE, None),
          "purple": (Rampe("#221733", "#35244e", "#4b356c", "#634986", "#8267a4", base=2), CAOUTCHOUC, VERRE, None),
          "gold": (Rampe("#4e3710", "#7a581b", "#a87d2b", "#c89c44", "#e2bf6e", base=2), CAOUTCHOUC, Rampe("#2a1c0a", "#4a3312", "#7a5820", "#ab8238", "#dcb869", "#fbedbd", base=2), LAITON)}
BANDES = {"black": Rampe("#101113", "#1b1d20", "#292c30", "#3c4046", "#53585f", base=2), "blue": Rampe("#142d5b", "#1e4385", "#2a5eb4", "#467bd2", "#75a1e7", base=2),
          "gray": Rampe("#494c50", "#666a6e", "#898c90", "#a7abae", "#c9cacc", base=2), "orange": Rampe("#7a3a08", "#ae570f", "#e37719", "#fc9d3b", "#ffc46e", base=2),
          "pink": Rampe("#843860", "#b45786", "#e27db0", "#f9afd4", "#ffe7f5", base=2), "white": Rampe("#989b9e", "#c0c3c6", "#e9ebed", "#fcfdff", "#ffffff", base=2),
          "yellow": Rampe("#7d6615", "#b49523", "#eac638", "#ffe467", "#ffffaf", base=2)}
IDENT = {"civil": "geometry.gas_mask", "militaire": "geometry.gas_mask_military", "brassard": "geometry.armband"}


def icone(o, nom, racine, lacet, tangage):
    """Icône de l'inventaire, rendue par les outils des tenues à partir d'une version faite pour être vue seule."""
    import icones
    essai = racine / "essai_icone"
    o.ecrire(essai, "i", "i", "i")
    f = racine / f"textures/item/{nom}.png"
    f.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(icones.cadrer([relire("i", "i", essai)], lacet, tangage)).save(f, optimize=True)
    shutil.rmtree(essai)


def main():
    a = sys.argv[1:]
    racine = Path(a[1]).resolve() if a[:1] == ["--vers"] else RES
    for c, g in (("black", NOIRE), ("white", BLANCHE)):
        n = civil(g).ecrire(racine, f"gasmask_{c}", f"gasmask_{c}", IDENT["civil"])
        icone(civil(g), f"gas_mask_{c}", racine, 32, 8)
        print("[masques] civil", c, n, flush=True)
    for c, g in COQUES.items():
        n = militaire(*g).ecrire(racine, f"special_gas_mask_military_{c}", f"special_gas_mask_military_{c}", IDENT["militaire"])
        icone(militaire(*g, icone=True), f"gas_mask_military_{c}", racine, 24, 6)
        print("[masques] militaire", c, n, flush=True)
    for c, g in BANDES.items():
        n = brassard(g).ecrire(racine, "armband", f"armband_{c}", IDENT["brassard"])
        icone(brassard(g, True), f"armband_{c}", racine, 48, 16)
        print("[masques] brassard", c, n, flush=True)


if __name__ == "__main__":
    main()
