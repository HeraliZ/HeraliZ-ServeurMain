#!/usr/bin/env python3
"""Pièces en pente (BlocsPente.java, heraliz_decors) : poutres, treillis, câbles et croix de contreventement lisses, qui se suivent de bloc en bloc.
Remplace les diagonales faites de cubes en escalier. Même atelier pour les glaçons (glacons) et la glace claire (glace_claire). Écrit les images (32 points ; treillis 64), les maillages OBJ, les modèles, les états et les textes.

    python modules/monde/outils/pieces_pente.py

Repère d'une pièce, en points (16 = 1 bloc) : elle MONTE vers l'est (x), dans le plan x-y, au milieu du bloc (z = 8). Les états la tournent
vers les quatre côtés. Les bouts tombent sur les coins des blocs : une barre à 45 degrés va du coin (0, 0) au coin (16, 16), donc deux pièces
qui se suivent en diagonale se touchent exactement."""
import json
import math
from pathlib import Path

import numpy as np

import blocs_construction as K
from blocs_construction import A, C, F, N, T, X, Y, b, ecrire, image, palette, reduire, uni
from peinture import doux, flou, mel, relief, rvb

ANGLES = {"east": 0, "south": 90, "west": 180, "north": 270}
# pente : (départ, arrivée) ; « 1x2 » monte de 1 pour 2 d'avance, « 2x1 » de 2 pour 1 ; _bas puis _haut : les deux moitiés, dans l'ordre où l'on monte
PENTES = {"1x1": ((0, 0), (16, 16)), "1x2_bas": ((0, 0), (16, 8)), "1x2_haut": ((0, 8), (16, 16)), "2x1_bas": ((0, 0), (8, 16)), "2x1_haut": ((8, 0), (16, 16)),
          "plate": ((0, 8), (16, 8)), "droite": ((8, 0), (8, 16)),
          "plate_bas": ((0, 0), (16, 0)), "droite_bord": ((0, 0), (0, 16)),   # sur le bord de la case : à la suite d'une pente, dont les bouts tombent sur les coins
          "plate_haut": ((0, 12), (16, 12))}                                 # poutre seulement : contre le plafond ou sous un tablier, elle le touche
DROITES = ("plate", "droite", "plate_bas", "droite_bord", "plate_haut")
PENTES_TREILLIS = [p for p in PENTES if p != "plate_haut"]
CROISEE = "croisee"                                                          # poutre : les deux diagonales à 45 degrés dans la même case
CABLES = {**{k: v for k, v in PENTES.items() if k not in ("plate_bas", "droite_bord", "plate_haut")}, "plate": ((0, 0), (16, 0)), **{"1x4_%d" % (i + 1): ((0, 4 * i), (16, 4 * i + 4)) for i in range(4)}}
BOUTS = ("non", "bas", "haut", "deux")
# matière : (demi-épaisseur, français, anglais, russe)
ACIER, ROUILLE, JAUNE, BETON, ROUGE, BLANC = (104, 109, 114), (112, 78, 58), (184, 139, 58), (139, 137, 131), (140, 58, 49), (230, 225, 214)
POUTRES = {"acier": (4, "acier", "steel", "Стальная"), "rouille": (4, "acier rouillé", "rusty steel", "Ржавая стальная"), "jaune": (4, "acier jaune", "yellow steel", "Жёлтая стальная"), "beton": (5, "béton", "concrete", "Бетонная"),
           "rouge": (4, "acier rouge", "red steel", "Красная стальная"), "blanc": (4, "blanche", "white", "Белая"), "bois": (4, "bois", "wood", "Деревянная")}
TREILLIS = {"acier": (ACIER, "Treillis en pente", "Sloped lattice beam", "Наклонная решётчатая балка"), "rouille": (ROUILLE, "Treillis en pente rouillé", "Rusty sloped lattice beam", "Ржавая наклонная решётчатая балка"),
            "jaune": (JAUNE, "Treillis en pente jaune", "Yellow sloped lattice beam", "Жёлтая наклонная решётчатая балка"), "rouge": (ROUGE, "Treillis en pente rouge", "Red sloped lattice beam", "Красная наклонная решётчатая балка")}
CROIX = ("acier", "rouille", "jaune", "bois")
P = "heraliz_decors:block/pente/"


# ------------------------------------------------------------------------------------------------ images
def usure(c, nom, y):
    """Vieillissement discret, plus fort aux arêtes (y : distance au bord, en points de l'image)."""
    f, n, m = b(40, 40, 701, 3), b(5, 5, 702), b(11, 11, 703, 4, .6)
    c = c * (1 + (f - .5) * .12 + (n - .5) * .14)[..., None]
    if nom == "acier":
        return mel(c, rvb(122, 84, 60) * (.8 + .4 * f)[..., None], doux(.64, .76, m) * .55)
    if nom == "rouille":
        c = mel(c, rvb(84, 58, 46) * (.8 + .4 * f)[..., None], doux(.50, .66, m) * .85)
        return mel(c, rvb(146, 100, 66), doux(.62, .74, b(17, 17, 704, 3)) * .60)
    if nom == "blanc":                                                                                        # lisse : pales d'éolienne, mâts peints
        return mel(c, rvb(178, 174, 164), doux(.56, .74, m) * .35)
    if nom in ("jaune", "rouge"):
        c = mel(c, rvb(150, 108, 44) if nom == "jaune" else rvb(110, 46, 40), doux(.52, .72, n) * .35)
        return mel(c, rvb(92, 78, 66) * (.8 + .4 * f)[..., None], doux(.66, .75, m + .10 * doux(3.0, .5, y)) * .85)          # éclats de peinture
    return mel(c, rvb(112, 109, 102), doux(.55, .72, m) * .5)


def barre(nom):
    """Haut de l'image : flanc de la poutre, semelles et rivets ; bas : dessus lisse, sans détail en travers (il s'étire bien)."""
    ton = {"acier": ACIER, "rouille": ROUILLE, "jaune": JAUNE, "beton": BETON, "rouge": ROUGE, "blanc": BLANC}[nom]
    y = Y % 16
    e = np.minimum(y, 16 - y)
    flanc = Y < 16
    c = usure(uni(*ton), nom, e)
    H = np.zeros((C, C), np.float32)
    if nom == "blanc":
        c = c * np.interp(e, [0, 1.2, 3.0, 8], [.86, 1.02, 1.0, .985])[..., None]                             # aucune pièce rapportée, arêtes douces
    elif nom == "beton":
        c = c * np.interp(e, [0, .9, 2.0, 8], [.70, 1.10, 1.0, .97])[..., None]                               # arêtes chanfreinées, joints de coffrage
        j = np.abs((X + 8) % 16 - 8)
        c = c * (1 - .30 * doux(.55, .25, j) * flanc * doux(1.2, 2.0, e))[..., None]
        for x0 in (4, 12, 20, 28):
            c = mel(c, rvb(92, 90, 85), doux(.60, .35, np.hypot(X - x0, Y - 8)) * .8)
    else:
        sem = doux(3.4, 3.0, e) * flanc                                                                      # semelles : deux plats rivés
        c = c * np.where(flanc, .93 + .13 * sem, 1.0)[..., None]
        H += sem * .8
        H += doux(1.7, 1.3, np.abs(X - 16)) * flanc * doux(2.8, 3.4, e) * .7                                  # un raidisseur par bloc
        for x0 in (4, 12, 20, 28):
            for y0 in (1.55, 14.45):
                q = np.hypot((X - x0 + 16) % 32 - 16, Y - y0)
                H += doux(.95, .35, q) * .9
        c = relief(c, flou(H * F, 1.6), .85)
        c = c * np.interp(np.where(flanc, 9, e), [0, .8, 1.8, 3.0, 9], [.80, 1.22, 1.08, .98, 1.0])[..., None]      # dessus : arêtes éclairées
    return reduire(c)


def madrier():
    """Pièce de charpente en bois brun : fil du bois en long, quelques fentes de séchage, un nœud, arêtes usées. Haut de l'image : flanc ; bas : dessus."""
    y = Y % 16
    e = np.minimum(y, 16 - y)
    v, g, f, l = b(40, 3, 741, 3, .6), b(14, 2, 742, 3), b(40, 40, 743, 2), b(5, 3, 744, 2)                    # veines serrées, veines larges, grain, passage
    nd = np.hypot((X - 21.5 + 16) % 32 - 16, (Y - 5.2) * 1.55)                                                # nœud : les veines le contournent
    v = v + doux(4.5, 1.2, nd) * .5 * np.sin(nd * 3.4)
    c = uni(114, 83, 58) * (1 + (v - .5) * .46 + (g - .5) * .30 + (f - .5) * .10 + (l - .5) * .10)[..., None]
    c = mel(c, rvb(72, 50, 35), doux(.58, .70, v) * .60)
    c = mel(c, rvb(66, 45, 32), doux(1.7, .9, nd) * .85)
    H = np.zeros((C, C), np.float32)
    for x0, y0, long, ph in ((9, 10.6, 7.0, .3), (25, 12.3, 4.5, 1.7), (14, 23.4, 9.0, .9), (28, 27.6, 5.0, 2.4), (3, 20.2, 4.0, 4.0)):      # fentes
        u = (X - x0 + 16) % 32 - 16
        t = doux(.36, .10, np.abs(Y - y0 - .35 * np.sin(u * .55 + ph)) + .30 * np.clip(np.abs(u) / long, 0, 1) ** 2) * doux(long, long - 2.5, np.abs(u))
        H -= t * 1.2
        c = c * (1 - .42 * t)[..., None]
    c = relief(c, flou(H * F, 1.0), .5)
    c = c * np.interp(e, [0, .8, 1.9, 3.2, 8], [.74, 1.16, 1.05, 1.0, .985])[..., None]                       # arêtes usées, plus claires
    return reduire(c)


def treillis(nom):
    """Panneau de treillis qui se répète : deux membrures, un zigzag, goussets rivés aux nœuds. Découpé net."""
    ton = TREILLIS[nom][0]
    e = np.minimum(Y, 32 - Y)

    def seg(x0, y0, x1, y1):
        dx, dy = x1 - x0, y1 - y0
        k = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy), 0, 1)
        return np.hypot(X - x0 - dx * k, Y - y0 - dy * k)
    a, H = np.zeros((C, C), bool), np.zeros((C, C), np.float32)
    z1, z2 = seg(0, 29.6, 16, 2.4), seg(16, 2.4, 32, 29.6)
    g = np.minimum(np.maximum(np.abs(X - 16) - 4.2 + .55 * np.clip(Y - 4, 0, 9), Y - 8.0), np.maximum(np.minimum(X, 32 - X) - 4.2 + .55 * np.clip(28 - Y, 0, 9), 24.0 - Y))
    for q, h in ((z1 < 1.7, 1.2), (z2 < 1.7, 1.6), (g < 0, 2.2), (e < 4.6, 2.8)):
        a |= q
        H = np.where(q, h, H)
    c = usure(uni(*ton), nom, e)
    c = relief(c, flou(H * F, 2.0), .9) * np.where(e < 4.6, np.interp(e, [0, 1.0, 2.2, 3.6, 4.6], [.92, 1.16, 1.02, .90, .82]), 1.0)[..., None]
    for x0, y0 in ((13.4, 5.4), (18.6, 5.4), (2.6, 26.6), (29.4, 26.6), (8, 2.2), (24, 2.2), (8, 29.8), (24, 29.8)):
        c = mel(c, rvb(*ton) * 1.35, doux(.85, .40, np.hypot(X - x0, Y - y0)))
    n, f = 2 * N, F // 2                                                                                      # deux fois plus fin : le zigzag fait moins de dents
    op = a.astype(np.float32).reshape(n, f, n, f).mean((1, 3)) > .5
    s = a.reshape(n, f, n, f).sum((1, 3))
    rgb = np.clip(np.where(a[..., None], c, 0), 0, 1).reshape(n, f, n, f, 3).sum((1, 3)) / np.maximum(1, s)[..., None]
    rgb = np.where(op[..., None], rgb, rvb(*ton) * .7)                                                        # couleur du métal sous les trous : pas de liseré noir de loin
    return np.dstack([(np.clip(rgb, 0, 1) * 255 + .5).astype(np.uint8), (op * 255).astype(np.uint8)])


def cable():
    """Torons d'acier galvanisé : un brin tous les 4 points, en biais ; se raccorde dans les deux sens."""
    q = ((X + Y) / 4) % 1
    c = uni(116, 121, 125) * (.66 + .50 * np.sin(np.pi * q))[..., None]
    y = (Y % 8) - 4
    c = c * (1.08 - .10 * np.abs(y) / 4 * 2)[..., None]
    return reduire(mel(c, rvb(112, 84, 64), doux(.62, .76, b(9, 9, 711, 3)) * .4))


def glace():
    """Glace des glaçons : givrée et presque pleine en haut, claire et transparente vers la pointe. RVBA."""
    n, f, y = b(9, 5, 721, 3), b(40, 24, 722, 3), Y / N
    c = mel(uni(150, 190, 214), rvb(222, 238, 246), doux(.30, .02, y) * .8 + .25 * n)
    c = mel(c, rvb(236, 246, 252), doux(.70, .85, n) * .7)                                                    # reflets
    for x0 in (4, 12, 20, 28):                                                                                # une arête claire par bande de 8 points
        c = mel(c, rvb(244, 250, 254), doux(1.3, .5, np.abs(X - x0 + 1.4)) * .55)
    a = np.clip(.92 - .42 * y + .16 * (n - .5) + .10 * (f - .5), .42, .96)
    return np.dstack([(np.clip(reduire(c), 0, 1) * 255 + .5).astype(np.uint8), (a.reshape(N, F, N, F).mean((1, 3)) * 255 + .5).astype(np.uint8)])


def glace_claire(var):
    """Glace lisse, bleu clair, sans cadre : translucide, teinte égale partout, une ou deux fêlures fines et quelques bulles. Se raccorde de tous les côtés. RVBA."""
    n, f = b(11, 11, 731, 3), b(40, 40, 732, 3)
    c = uni(168, 208, 231) * (1 + (n - .5) * .07 + (f - .5) * .05)[..., None]
    r = np.random.default_rng(740 + var)
    m = np.zeros((C, C), np.float32)
    for _ in range((0, 1, 2)[var]):                                                                          # fêlure : ligne brisée, qui passe d'un bord à l'autre sans couture
        x, y, q = r.uniform(4, 28), r.uniform(4, 28), r.uniform(0, 2 * np.pi)
        for k in range(5):
            l, x0, y0 = r.uniform(2.0, 4.2), x, y
            q += r.uniform(-.7, .7)
            x, y = x + l * np.cos(q), y + l * np.sin(q)
            dx, dy = x - x0, y - y0
            u, v = (X - x0 + N / 2) % N - N / 2, (Y - y0 + N / 2) % N - N / 2
            s = np.clip((u * dx + v * dy) / (dx * dx + dy * dy), 0, 1)
            m = np.maximum(m, doux(.55, .20, np.hypot(u - dx * s, v - dy * s)) * (.75 - .10 * k))
    for _ in range(5 + 3 * var):                                                                             # bulles
        x, y, d = r.uniform(0, N), r.uniform(0, N), r.uniform(.35, .8)
        m = np.maximum(m, doux(d, d * .5, np.hypot((X - x + N / 2) % N - N / 2, (Y - y + N / 2) % N - N / 2)) * .45)
    c = mel(c, rvb(236, 246, 252), m)
    a = np.clip(.60 + .20 * m + .03 * (f - .5), .5, .85)
    return np.dstack([(np.clip(reduire(c), 0, 1) * 255 + .5).astype(np.uint8), (a.reshape(N, F, N, F).mean((1, 3)) * 255 + .5).astype(np.uint8)])


# ------------------------------------------------------------------------------------------------ maillages
class Maillage:
    def __init__(self):
        self.f = []

    def face(self, pts, uv):
        """Quatre points vus de dehors, de haut gauche en tournant vers la droite ; uv : (u0, v0, u1, v1) de l'image, 0 à 1."""
        u0, v0, u1, v1 = uv
        self.f.append((np.array(pts, float), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]))

    def barre(self, p0, p1, h, w, zc=8.0, flanc=(0, .004, 1, .496), dessus=(0, .504, 1, .996), e0=0.0, e1=0.0, bouts=(False, False), coupe="droite", double=False):
        """Barre de p0 à p1 dans le plan x-y : demi-hauteur h, demi-largeur w. coupe « aplomb » : bouts coupés à la verticale (ou à l'horizontale si elle est raide)."""
        p0, p1 = np.array(p0, float), np.array(p1, float)
        d = (p1 - p0) / np.linalg.norm(p1 - p0)
        n = np.array([-d[1], d[0]])
        if coupe == "aplomb":
            o = np.array([0, h / d[0]]) if d[0] >= d[1] - 1e-9 else np.array([-h / d[1], 0])
        else:
            o = n * h
        p0, p1 = p0 - d * e0, p1 + d * e1
        a0, b0, a1, b1 = p0 + o, p0 - o, p1 + o, p1 - o
        z = lambda q, s: (q[0], q[1], zc + s * w)  # noqa: E731
        lots = [([z(a0, 1), z(a1, 1), z(b1, 1), z(b0, 1)], flanc), ([z(a1, -1), z(a0, -1), z(b0, -1), z(b1, -1)], (flanc[2], flanc[1], flanc[0], flanc[3])),
                ([z(a0, -1), z(a1, -1), z(a1, 1), z(a0, 1)], dessus), ([z(b0, 1), z(b1, 1), z(b1, -1), z(b0, -1)], dessus)]
        for pts, uv in lots:
            self.face(pts, uv)
            if double:
                self.face([pts[1], pts[0], pts[3], pts[2]], (uv[2], uv[1], uv[0], uv[3]))
        carre = (0, flanc[1], .5, flanc[3])
        if bouts[0]:
            self.face([z(a0, -1), z(a0, 1), z(b0, 1), z(b0, -1)], carre)
        if bouts[1]:
            self.face([z(a1, 1), z(a1, -1), z(b1, -1), z(b1, 1)], carre)

    def glacon(self, x, z, r, l, tour, bande, milieu=None):
        """Pointe de glace pendue en (x, z) : quatre pans, du haut du bloc à la pointe ; milieu : (hauteur, part du rayon) d'une cassure de pente."""
        A_ = [math.radians(tour + 90 * k) for k in range(4)]
        ann = lambda y, q: [(x + q * math.cos(a), y, z + q * math.sin(a)) for a in A_]  # noqa: E731
        H = [ann(16, r)] + ([ann(16 - l * milieu[0], r * milieu[1])] if milieu else []) + [ann(16 - l, 0.0)]
        v = [0] + ([milieu[0]] if milieu else []) + [1]
        for i in range(len(H) - 1):
            for k in range(4):
                j = (k + 1) % 4
                u = (bande * 8 + .4) / 32, (bande * 8 + 7.6) / 32
                self.face([H[i][j], H[i][k], H[i + 1][k], H[i + 1][j]], (u[0], v[i], u[1], v[i + 1]))

    def ecrire(self, nom, dx=0.0, dy=0.0):
        vs, vt, vn, L = {}, {}, {}, []
        rang = lambda d, x: d.setdefault(x, len(d) + 1)  # noqa: E731
        for p, uv in self.f:
            n = np.cross(p[2] - p[0], p[1] - p[3])                                                                # vers le dehors : c'est elle qui dit au jeu quelle face est éclairée d'en haut
            n = n / np.linalg.norm(n)
            i = [0, 3, 1] if np.allclose(p[2], p[3]) else [0, 3, 2, 1]                                            # pointe : un triangle
            k = rang(vn, "%.4f %.4f %.4f" % tuple(n + 0.0))
            L.append("f " + " ".join("%d/%d/%d" % (rang(vs, "%.5f %.5f %.5f" % ((p[j][0] + dx) / 16 + 0.0, (p[j][1] + dy) / 16 + 0.0, p[j][2] / 16 + 0.0)), rang(vt, "%.5f %.5f" % uv[j]), k) for j in i))
        t = ["# %s, écrit par modules/monde/outils/pieces_pente.py" % nom, "mtllib pente.mtl", "o " + nom] + ["v " + v for v in vs] + ["vt " + v for v in vt] + ["vn " + v for v in vn] + ["usemtl t"] + L
        f = A / ("models/block/pente/%s.obj" % nom)
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("\n".join(t) + "\n", encoding="utf-8", newline="\n")
        return len(L)


def modele(nom, obj, texture, trous=False):
    ecrire("models/block/pente/%s.json" % nom, {"loader": "forge:obj", "model": "heraliz_decors:models/block/pente/%s.obj" % obj, "flip_v": False, "automatic_culling": False, "shade_quads": True, "emissive_ambient": True,
                                                "ambientocclusion": False, "render_type": "minecraft:cutout_mipped" if trous else "minecraft:solid", "textures": {"t": T + texture, "particle": T + texture}})


def etats(nom, cles):
    """cles : [(« propriétés sans l'orientation », modèle)]"""
    v = {}
    for k, m in cles:
        for face, y in ANGLES.items():
            v[",".join(sorted(filter(None, k.split(",") + ["facing=" + face])))] = {"model": P + m, **({"y": y} if y else {})}
    ecrire("blockstates/%s.json" % nom, {"variants": v})


def objet(nom, m, s=.62, t=0.0):
    vue = {"rotation": [12, 25, 0], "translation": [0, t, 0], "scale": [s] * 3}
    ecrire("models/item/%s.json" % nom, {"parent": P + m, "display": {"gui": vue, "ground": {"translation": [0, 2, 0], "scale": [.3] * 3}, "fixed": {"scale": [.6] * 3},
                                                                      **{k: {"rotation": [60, 30, 0], "translation": [0, 2, 0], "scale": [.35] * 3} for k in ("thirdperson_righthand", "firstperson_righthand", "firstperson_lefthand", "thirdperson_lefthand")}}})


def main():
    textes, faces = {}, {}
    (A / "models/block/pente").mkdir(parents=True, exist_ok=True)
    (A / "models/block/pente/pente.mtl").write_text("newmtl t\nmap_Kd #t\nKa 0 0 0\n", encoding="utf-8", newline="\n")
    im = palette({"poutre_" + n: barre(n) for n in POUTRES if n != "bois"}, 48)
    im["poutre_bois"] = palette({"b": madrier()}, 28)["b"]
    for k, a in im.items():
        image(k, a)
    image("cable_acier_pont", palette({"c": cable()}, 16)["c"])
    for n in TREILLIS:
        image("treillis_pente_" + n, treillis(n))
    # poutres
    for ep in sorted({v[0] for v in POUTRES.values()}):
        for p, (a, z) in PENTES.items():
            # bout fermé : prolongé dans la case voisine jusqu'à la poutre qui s'y trouve (son flanc est à un demi-bloc moins ep), ou caché dans le mur
            droit = p in DROITES
            e = 8 - ep if droit else min(8 - ep + (8 - ep) * .415 + .4, 11.3 - ep) if p == "1x1" else 2 * ep
            for bt in BOUTS:
                m = Maillage()
                bs = bt in ("bas", "deux"), bt in ("haut", "deux")
                m.barre(a, z, ep, ep if droit else ep - .1, e0=e * bs[0], e1=e * bs[1], bouts=bs)                  # en pente : un cheveu plus mince, son flanc ne se confond pas avec celui de la poutre rejointe
                if p in ("plate", "droite"):                                                                         # et un tenon un peu plus mince jusqu'à l'axe de la poutre rejointe : elle peut être en pente
                    for oui, q, r in ((bs[0], a, -1), (bs[1], z, 1)):
                        if oui:
                            d = (r, 0) if p == "plate" else (0, r)
                            t = (q[0] + 7.9 * d[0], q[1] + 7.9 * d[1]), (q[0] + e * d[0], q[1] + e * d[1])
                            m.barre(*(t if r < 0 else t[::-1]), ep - .15, ep - .15, bouts=(r < 0, r > 0))
                faces["poutre"] = max(faces.get("poutre", 0), m.ecrire("poutre%d_%s_%s" % (2 * ep, p, bt)))
        for bt in BOUTS:                                                                                         # croisement : l'une un peu plus mince que l'autre, pour que leurs flancs ne se confondent pas
            m = Maillage()
            m.barre((0, 0), (16, 16), ep, ep)
            m.barre((0, 16), (16, 0), ep - .3, ep - .3)
            faces["croisement"] = m.ecrire("poutre%d_%s_%s" % (2 * ep, CROISEE, bt))
    for n, (ep, fr, en, ru) in POUTRES.items():
        cles = []
        for p in [*PENTES, CROISEE]:
            for bt in BOUTS:
                modele("poutre_%s_%s_%s" % (n, p, bt), "poutre%d_%s_%s" % (2 * ep, p, bt), "poutre_" + n)
                cles.append(("bout=%s,pente=%s" % (bt, p), "poutre_%s_%s_%s" % (n, p, bt)))
        etats("poutre_pente_" + n, cles)
        objet("poutre_pente_" + n, "poutre_%s_1x1_deux" % n)
        textes["poutre_pente_" + n] = ("Poutre en pente : " + fr, "Sloped beam: " + en, ru + " наклонная балка")
    # treillis
    for p, (a, z) in [(p, PENTES[p]) for p in PENTES_TREILLIS]:
        m = Maillage()
        m.barre(a, z, 7, 7, flanc=(0, .002, 1, .998), dessus=(0, .002, 1, .998), double=True)
        faces["treillis"] = m.ecrire("treillis_" + p)
    for n, (_, fr, en, ru) in TREILLIS.items():
        for p in PENTES_TREILLIS:
            modele("treillis_%s_%s" % (n, p), "treillis_" + p, "treillis_pente_" + n, True)
        etats("treillis_pente_" + n, [("pente=" + p, "treillis_%s_%s" % (n, p)) for p in PENTES_TREILLIS])
        objet("treillis_pente_" + n, "treillis_%s_1x1" % n, .5)
        textes["treillis_pente_" + n] = (fr, en, ru)
    # câbles : bouts coupés d'aplomb, deux pentes différentes se touchent sans jour
    fl, de, fi = (0, .004, 1, .184), (0, .254, 1, .434), (0, .504, 1, .60)
    cles = []
    for p, (a, z) in CABLES.items():
        for s in ("false", "true"):
            m = Maillage()
            if p == "droite":
                m.barre(a, z, .75, .75, flanc=fi, dessus=fi)
            else:
                m.barre(a, z, 1.5, 1.5, flanc=fl, dessus=de, coupe="aplomb")
                y = a[1] + (z[1] - a[1]) * (8 - a[0]) / (z[0] - a[0]) if p[:2] != "2x" else None
                if s == "true" and y:                                                                              # suspente : du bas du bloc au câble
                    m.barre((8, 0), (8, y), .75, .75, flanc=(0, .504, y / 16, .60), dessus=(0, .504, y / 16, .60))
            if s == "false" or len(m.f) > 4:
                faces["câble"] = max(faces.get("câble", 0), m.ecrire("cable_%s%s" % (p, "_suspente" if s == "true" else "")))
                modele("cable_%s%s" % (p, "_suspente" if s == "true" else ""), "cable_%s%s" % (p, "_suspente" if s == "true" else ""), "cable_acier_pont")
                q = "_suspente" if s == "true" else ""
            else:
                q = ""
            cles.append(("pente=%s,suspente=%s" % (p, s), "cable_%s%s" % (p, q)))
    etats("cable_pente", cles)
    objet("cable_pente", "cable_1x1", .8)
    textes["cable_pente"] = ("Câble de pont en pente", "Sloped bridge cable", "Наклонный трос моста")
    # croix : deux barres qui se croisent l'une devant l'autre, un seul modèle porté par la partie 0
    for t, (cx, cy) in ((3, (1, 1)), (4, (1, 1))):
        m, L = Maillage(), 16 * t
        lis = (0, .504, 1, .996)
        m.barre((0, 0), (L, L), 3, 1.5, 9.5, lis, lis, 6, 6, (True, True))                                       # bouts prolongés jusque dans le cadre (poutres à un quart de bloc du bord, ou blocs pleins)
        m.barre((0, L), (L, 0), 3, 1.5, 6.5, lis, lis, 6, 6, (True, True))
        faces["croix"] = m.ecrire("croix%d" % t, -16 * cx, -16 * cy)
        for n in CROIX:
            modele("croix_%s_%d" % (n, t), "croix%d" % t, "poutre_" + n)
            modele("croix_%s_vide" % n, "vide", "poutre_" + n)
            nom = "poutre_croix_%s_%d" % (n, t)
            etats(nom, [("partie=%d" % i, "croix_%s_%d" % (n, t) if i == 0 else "croix_%s_vide" % n) for i in range(8)])
            objet(nom, "croix_%s_%d" % (n, t), .26, -2.0 if t == 4 else 0.0)
            _, fr, en, ru = POUTRES[n]
            textes[nom] = ("Croix de contreventement %d x %d : %s" % (t, t, fr), "%d x %d cross brace: %s" % (t, t, en), "Крестовая связь %d x %d: %s" % (t, t, {"acier": "сталь", "rouille": "ржавая сталь", "jaune": "жёлтая сталь", "bois": "дерево"}[n]))
    ecrire("models/block/pente/vide.json", {"textures": {"particle": T + "poutre_acier"}, "elements": []})
    for n in CROIX:
        ecrire("models/block/pente/croix_%s_vide.json" % n, {"textures": {"particle": T + "poutre_" + n}, "elements": []})
    # glaçons : deux touffes, quatre sens, tirés par la position ; de loin (_loin) : rien
    image("glacons", glace())
    for i, L in enumerate((((4.6, 5.2, 1.15, 9.6, 10, 0, (.42, .60)), (8.6, 9.4, 1.45, 13.4, 35, 1, (.38, .62)), (12.0, 5.8, .95, 6.4, 20, 2), (6.2, 12.0, .85, 5.0, 60, 3)),
                           ((5.4, 8.8, 1.35, 11.6, 25, 1, (.40, .60)), (10.8, 10.6, 1.05, 7.8, 50, 0), (10.0, 4.6, 1.20, 9.0, 5, 2, (.42, .58)), (3.6, 3.8, .75, 4.2, 40, 3)))):
        m = Maillage()
        for g in L:
            m.glacon(*g)
        faces["glaçons"] = m.ecrire("glacons_%d" % (i + 1))
        modele("glacons_%d" % (i + 1), "glacons_%d" % (i + 1), "glacons")
        f = A / ("models/block/pente/glacons_%d.json" % (i + 1))
        f.write_text(f.read_text(encoding="utf-8").replace("minecraft:solid", "minecraft:translucent"), encoding="utf-8", newline="\n")
        ecrire("models/block/pente/glacons_%d_loin.json" % (i + 1), {"textures": {"particle": T + "glacons"}, "elements": []})
    ecrire("blockstates/glacons.json", {"variants": {"": [{"model": P + "glacons_%d" % (i + 1), **({"y": y} if y else {})} for i in (0, 1) for y in (0, 90, 180, 270)]}})
    objet("glacons", "glacons_1", 1.1, -1.0)
    textes["glacons"] = ("Glaçons", "Icicles", "Сосульки")
    # glace claire : cube translucide, sans cadre
    for i in range(3):
        n = K.nv("glace_claire", i)
        image(n, glace_claire(i))
        ecrire("models/block/construction/%s.json" % n, {"parent": "minecraft:block/cube_all", "textures": {"all": T + n}, "render_type": "minecraft:translucent"})
    ecrire("blockstates/glace_claire.json", {"variants": {"": [{"model": T + K.nv("glace_claire", i), "weight": p, **({"y": y} if y else {})} for i, p in enumerate((3, 2, 1)) for y in (0, 90, 180, 270)]}})
    ecrire("models/item/glace_claire.json", {"parent": T + "glace_claire"})
    textes["glace_claire"] = ("Glace claire", "Clear ice", "Прозрачный лёд")
    K.TEXTES.clear()
    K.TEXTES.update(textes)
    K.OUTILS.clear()
    K.OUTILS["pickaxe"] = [n for n in textes if "bois" not in n]
    K.OUTILS["axe"] = [n for n in textes if "bois" in n]
    K.textes()
    K.etiquettes()
    print("[pente] %d blocs, faces par pièce : %s" % (len(textes), faces))


if __name__ == "__main__":
    main()
