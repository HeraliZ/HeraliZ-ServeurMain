#!/usr/bin/env python3
"""Les trois outils de récolte : cotes, facettes du jeu et place de chaque carte dans la texture. Lu par cuisson.py (modèle détaillé,
Blender) et par poser.py (fichiers du jeu, icônes)."""
import math

import numpy as np

import formes as F


# avis du propriétaire du 24/12 (« plus gros ») : manches du jeu plus épais que ceux du modèle photographié, comme à Rust ou à DayZ
EPAISSEUR = 1.17


class Outil:
    """nom : identifiant du mod ; faces : facettes du jeu ; cartes : {carte: (x, y, points par mètre)} dans une image L x H."""

    def __init__(self, nom, taille):
        self.nom, self.L, self.H = nom, *taille
        self.faces, self.cartes = [], {}

    def finir(self, manche, k, bras=()):
        """Du modèle photographié (f.photo) à celui du jeu (f.p), mêmes places dans la texture : manche et bagues grossis de k ; tout est
        fermé (bords des bagues rentrés dans le manche, bras rentrés de 9 mm dans la tête, bouts pincés). bras : (carte, x du départ, bout)."""
        for f in self.faces:
            f.photo, f.p = f.p, f.p.copy()
            if f.groupe == "manche":
                cx = manche.cx(f.p[:, 1])
                f.p[:, 0] = cx + (f.p[:, 0] - cx) * k
                f.p[:, 2] *= k
                if f.carte.startswith("bague"):
                    bord = np.isin(np.round(f.p[:, 1], 5), [round(y, 5) for b in LEG_BAGUES for y in b[:2]])
                    e = np.stack([f.p[:, 0] - cx, f.p[:, 2]], 1)
                    e *= (1 - 0.0032 / np.linalg.norm(e, axis=1))[:, None]
                    f.p[bord, 0], f.p[bord, 2] = (cx + e[:, 0])[bord], e[bord, 1]
            for carte, x0, bout in bras:
                if f.carte.startswith(carte + "_"):
                    depart = np.abs(f.p[:, 0]) < abs(x0) + 0.0012
                    f.p[depart, 0] -= math.copysign(0.009, x0)
                    fin = np.hypot(f.p[:, 0] - bout[0], f.p[:, 1] - bout[1]) < 0.0009
                    f.p[fin, :2] = bout
        return self

    def placer(self, cartes):
        """Donne à chaque face ses points dans l'image (pixels) ; vérifie que rien ne déborde ni ne se recouvre."""
        self.cartes = cartes
        bornes = {}
        for f in self.faces:
            lo, hi = f.c.min(0), f.c.max(0)
            b = bornes.setdefault(f.carte, [lo.copy(), hi.copy()])
            b[0], b[1] = np.minimum(b[0], lo), np.maximum(b[1], hi)
        manque = set(bornes) - set(cartes)
        if manque:
            raise SystemExit(f"{self.nom} : cartes sans place : " + ", ".join(f"{c} {np.round((bornes[c][1] - bornes[c][0]) * 1000, 1)} mm" for c in sorted(manque)))
        occupe = np.zeros((self.H, self.L), np.int16)
        self.rects = {}
        for i, (c, (lo, hi)) in enumerate(sorted(bornes.items())):
            x, y, d = cartes[c][:3]
            tourne = len(cartes[c]) > 3          # carte couchée : la longueur de la carte suit la hauteur de l'image
            l, h = (hi - lo)[::-1] * d if tourne else (hi - lo) * d
            x1, y1 = x + l, y + h
            if x < 1 or y < 1 or x1 > self.L - 1 or y1 > self.H - 1:
                raise SystemExit(f"{self.nom} : la carte {c} déborde ({x:.0f}, {y:.0f}) - ({x1:.0f}, {y1:.0f}) dans {self.L} x {self.H}")
            z = occupe[int(y - 1):int(math.ceil(y1)) + 1, int(x - 1):int(math.ceil(x1)) + 1]
            if (z > 0).any():
                raise SystemExit(f"{self.nom} : la carte {c} recouvre une autre ({sorted(set(z[z > 0].tolist()))}) à ({x}, {y})")
            z[:] = i + 1
            self.rects[c] = (x, y, x1, y1, lo, hi, d, tourne)
        for f in self.faces:
            x, y, _, _, lo, hi, d, tourne = self.rects[f.carte]
            if tourne:
                f.uv = np.stack([x + (f.c[:, 1] - lo[1]) * d, y + (hi[0] - f.c[:, 0]) * d], 1)
            else:
                f.uv = np.stack([x + (f.c[:, 0] - lo[0]) * d, y + (hi[1] - f.c[:, 1]) * d], 1)
        self.plein = (occupe > 0).mean()
        return self

    def nombre(self):
        g = {}
        for f in self.faces:
            g[f.groupe] = g.get(f.groupe, 0) + 1
        return g


# ================================================================================================================ hache

H_YH = 0.667


def _x_hache(y):
    """Galbe du manche de la hache (le même qu'avant : 7 mm au plus)."""
    t = np.asarray(y) / 0.715
    b = lambda u: 0.0115 * np.sin(u * math.pi * 1.2) - 0.008 * u
    return b(t) - b(1.0) * t ** 3


HACHE_Y = [0.0, 0.012, 0.030, 0.055, 0.12, 0.215, 0.34, 0.50, 0.62, 0.715]
HACHE_MANCHE = F.Manche(HACHE_Y, [_x_hache(y) for y in HACHE_Y], [0.0190, 0.0205, 0.0200, 0.0172, 0.0160, 0.0160, 0.0160, 0.0168, 0.0178, 0.0168],
                        [0.0140, 0.0152, 0.0148, 0.0132, 0.0124, 0.0122, 0.0122, 0.0128, 0.0134, 0.0128], 2.15)
HACHE_RUBAN = (0.036, 0.2145, 0.0022)        # bas, haut, épaisseur

HACHE_LAME = F.Lame([
    # s, haut (x, y), bas (x, y), ventre, demi-épaisseur, arête cassée
    (0.0, (-0.0525, 0.0265), (-0.0525, -0.0265), 0.0, 0.0140, 0.0022),
    (0.35, (-0.0475, 0.0305), (-0.0475, -0.0305), 0.0, 0.0178, 0.0036),
    (1.0, (-0.0190, 0.0325), (-0.0185, -0.0330), 0.0, 0.0196, 0.0040),
    (1.5, (0.0010, 0.0328), (0.0005, -0.0412), 0.0, 0.0202, 0.0040),
    (2.0, (0.0205, 0.0322), (0.0200, -0.0340), 0.0, 0.0194, 0.0038),
    (3.0, (0.0480, 0.0296), (0.0455, -0.0345), 0.0008, 0.0136, 0.0030),
    (4.0, (0.0780, 0.0368), (0.0715, -0.0452), 0.0040, 0.0092, 0.0022),
    (5.0, (0.1085, 0.0520), (0.0985, -0.0668), 0.0115, 0.0058, 0.0012),
    (6.0, (0.1295, 0.0642), (0.1200, -0.0862), 0.0190, 0.0, 0.0)], H_YH)


def hache():
    o = Outil("hache", (512, 192))
    b0, b1, ep = HACHE_RUBAN
    ys = [0.0, 0.006, b0, b1, b1 + 0.0028, 0.355, 0.505, 0.625, 0.708, 0.715]
    su = [-0.0035, 0.0, ep, ep, 0.0, 0.0, 0.0, 0.0, 0.0, -0.0028]
    o.faces += F.tube_jeu(HACHE_MANCHE, ys, su)
    d = [0.0, 1.0]
    t6 = [0.0, 0.17, 0.38, 0.60, 0.80, 1.0]
    o.faces += F.lame_jeu(HACHE_LAME, [0.0, 0.35, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0], [d, d, d, d, d, d, [0.0, 0.5, 1.0], t6, t6])
    o.finir(HACHE_MANCHE, EPAISSEUR)
    dm, dl = 640, 772
    o.placer({"manche": (2, 1, dm), "bas": (466, 2, dl), "haut": (466, 24, dl), "lame": (2, 74, dl), "dessus": (160, 76, dl), "dessous": (160, 106, dl),
              "nuque": (318, 76, dl)})
    return o


# ================================================================================================================ pioche

P_YH = 0.825
PIOCHE_Y = [0.0, 0.012, 0.030, 0.055, 0.14, 0.30, 0.50, 0.70, 0.80, 0.877]
PIOCHE_MANCHE = F.Manche(PIOCHE_Y, [0.0] * 10, [0.0195, 0.0210, 0.0205, 0.0175, 0.0165, 0.0168, 0.0178, 0.0196, 0.0205, 0.0196],
                         [0.0155, 0.0166, 0.0162, 0.0140, 0.0134, 0.0136, 0.0146, 0.0162, 0.0170, 0.0160], 2.15)
PIOCHE_TISSU = (0.0344, 0.2236, 0.0027)
PIOCHE_DOUILLE = F.Douille([0.780, 0.784, 0.796, 0.812, 0.838, 0.858, 0.866, 0.869], [0.0268, 0.0290, 0.0288, 0.0256, 0.0262, 0.0250, 0.0238, 0.0215],
                           [0.0248, 0.0268, 0.0264, 0.0232, 0.0238, 0.0228, 0.0218, 0.0196], 3.2)


def _milieu_pioche(cote):
    def c(k):
        return np.array([cote * 0.2805 * k, P_YH + 0.012 - 0.07 * k ** 2])
    return c


PIOCHE_POINTE = F.Bras(_milieu_pioche(-1), [0.0, 0.10, 0.34, 0.62, 0.86, 1.0], [0.0205, 0.0205, 0.0182, 0.0134, 0.0068, 0.0004],
                       [0.0178, 0.0178, 0.0160, 0.0118, 0.0062, 0.0004], [0.0055, 0.0055, 0.0050, 0.0040, 0.0022, 0.0])
PIOCHE_PLAT = F.Bras(_milieu_pioche(1), [0.0, 0.10, 0.34, 0.64, 0.90, 1.0], [0.0205, 0.0205, 0.0168, 0.0102, 0.0046, 0.0004],
                     [0.0178, 0.0178, 0.0176, 0.0188, 0.0208, 0.0214], [0.0055, 0.0055, 0.0046, 0.0030, 0.0012, 0.0])


def pioche():
    o = Outil("pioche", (512, 256))
    b0, b1, ep = PIOCHE_TISSU
    ys = [0.0, 0.006, b0, b1, b1 + 0.003, 0.42, 0.62, 0.790, 0.870, 0.877]
    su = [-0.0035, 0.0, ep, ep, 0.0, 0.0, 0.0, 0.0, 0.0, -0.0028]
    o.faces += F.tube_jeu(PIOCHE_MANCHE, ys, su)
    o.faces += F.douille_jeu(PIOCHE_DOUILLE, [0.780, 0.785, 0.799, 0.813, 0.862, 0.869])
    o.faces += F.bras_jeu(PIOCHE_POINTE, [0.075, 0.24, 0.44, 0.65, 0.86, 1.0], "pointe")
    o.faces += F.bras_jeu(PIOCHE_PLAT, [0.075, 0.24, 0.44, 0.66, 0.90, 1.0], "plat")
    o.finir(PIOCHE_MANCHE, EPAISSEUR, [("pointe", _milieu_pioche(-1)(0.075)[0], _milieu_pioche(-1)(1.0)), ("plat", _milieu_pioche(1)(0.075)[0], _milieu_pioche(1)(1.0))])
    dm, db = 578, 895
    o.placer({"manche": (2, 1, dm), "pointe_cote": (2, 74, db), "pointe_dessus": (2, 115, db), "pointe_dessous": (2, 141, db),
              "plat_cote": (250, 74, db), "plat_dessus": (250, 115, db), "plat_dessous": (250, 158, db), "douille": (2, 168, db, True),
              "douille_haut": (154, 202, db), "douille_bas": (196, 202, db), "bas": (248, 202, db), "haut": (282, 202, db)})
    return o


# ================================================================================================================ hache-pioche

L_YH = 0.74
LEG_Y = [0.0, 0.012, 0.030, 0.055, 0.14, 0.30, 0.50, 0.68, 0.79]
LEG_MANCHE = F.Manche(LEG_Y, [0.0] * 9, [0.0188, 0.0205, 0.0200, 0.0176, 0.0162, 0.0165, 0.0174, 0.0184, 0.0176],
                      [0.0160, 0.0172, 0.0168, 0.0146, 0.0132, 0.0134, 0.0142, 0.0150, 0.0142], 2.5)
LEG_CORDE = (0.0385, 0.237, 0.0028)
LEG_BAGUES = [(0.025, 0.0375, 0.0042), (0.319, 0.333, 0.0042), (0.660, 0.690, 0.0046)]
LEG_LAME = F.Lame([
    (0.0, (-0.0365, 0.0325), (-0.0365, -0.0325), 0.0, 0.0180, 0.0030),
    (0.3, (-0.0325, 0.0352), (-0.0325, -0.0352), 0.0, 0.0208, 0.0042),
    (1.0, (0.0290, 0.0352), (0.0290, -0.0352), 0.0, 0.0208, 0.0042),
    (2.0, (0.0480, 0.0300), (0.0465, -0.0330), 0.0005, 0.0132, 0.0030),
    (3.0, (0.0690, 0.0352), (0.0640, -0.0430), 0.0030, 0.0090, 0.0020),
    (4.0, (0.0910, 0.0472), (0.0835, -0.0600), 0.0085, 0.0056, 0.0011),
    (5.0, (0.1085, 0.0572), (0.1005, -0.0745), 0.0140, 0.0, 0.0)], L_YH)


def _milieu_leg(k):
    return np.array([-0.030 - 0.2055 * k, L_YH + 0.004 - 0.0755 * k ** 2])


LEG_PIC = F.Bras(_milieu_leg, [0.0, 0.12, 0.36, 0.64, 0.87, 1.0], [0.0185, 0.0180, 0.0158, 0.0112, 0.0056, 0.0004],
                 [0.0158, 0.0155, 0.0138, 0.0098, 0.0052, 0.0004], [0.0048, 0.0048, 0.0042, 0.0032, 0.0018, 0.0])


def hache_pioche():
    o = Outil("hache_pioche", (512, 256))
    b0, b1, ep = LEG_CORDE
    ys = [0.0, 0.006, b0, b1, b1 + 0.003, 0.42, 0.58, 0.710, 0.783, 0.79]
    su = [-0.0035, 0.0, ep, ep, 0.0, 0.0, 0.0, 0.0, 0.0, -0.0028]
    o.faces += F.tube_jeu(LEG_MANCHE, ys, su)
    for i, (y0, y1, e) in enumerate(LEG_BAGUES):
        # petites bagues en jonc (deux segments), grande bague à bande plate (trois)
        yb, sb = ([y0, (y0 + y1) / 2, y1], [0.0008, e, 0.0008]) if y1 - y0 < 0.02 else ([y0, y0 + 0.0035, y1 - 0.0035, y1], [0.0008, e, e, 0.0008])
        o.faces += F.tube_jeu(LEG_MANCHE, yb, sb, carte="bague%d" % i, bas=False, haut=False)
    d = [0.0, 1.0]
    t6 = [0.0, 0.17, 0.38, 0.60, 0.80, 1.0]
    o.faces += F.lame_jeu(LEG_LAME, [0.0, 0.3, 1.0, 2.0, 3.0, 4.0, 5.0], [d, d, d, d, [0.0, 0.5, 1.0], t6, t6])
    o.faces += F.bras_jeu(LEG_PIC, [0.03, 0.24, 0.45, 0.67, 0.87, 1.0], "pic")
    o.finir(LEG_MANCHE, EPAISSEUR, [("pic", _milieu_leg(0.03)[0], _milieu_leg(1.0))])
    dm, dl = 630, 860
    o.placer({"manche": (2, 1, dm), "lame": (2, 78, dl), "dessus": (140, 78, dl), "dessous": (140, 111, dl), "nuque": (276, 78, dl),
              "pic_cote": (2, 195, dl), "pic_dessus": (193, 195, dl), "pic_dessous": (193, 218, dl),
              "bague0": (312, 78, dl, True), "bague1": (312, 93, dl, True), "bague2": (312, 109, dl, True), "bas": (418, 78, dl), "haut": (418, 103, dl)})
    return o


OUTILS = {"hache": hache, "pioche": pioche, "hache_pioche": hache_pioche}
AVANT = {"hache": 210, "pioche": 282, "hache_pioche": 312}

if __name__ == "__main__":
    for n, f in OUTILS.items():
        o = f()
        print(n, o.nombre(), "total", len(o.faces), "avant", AVANT[n], "texture", o.L, "x", o.H, "pleine à", round(o.plein * 100), "%")
        for c, r in sorted(o.rects.items()):
            print("   %-15s (%5.0f %5.0f) - (%5.0f %5.0f)" % (c, *r[:4]))
