"""Aides des ruines du château : murs érodés, tours rondes, voûtes, éboulis que l'on gravit, végétation. Pierre grise et moussue seulement, jamais de grès."""
import math
import sys
from pathlib import Path

for _p in (str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import numpy as np

import blocs as B
from scipy import ndimage as nd
from volume import DROITE, GAUCHE, OPP, VEC  # noqa: F401

PB, PM, PC = "stone_bricks", "mossy_stone_bricks", "cracked_stone_bricks"
CB, CM = "cobblestone", "mossy_cobblestone"
DAL, DALC = "stone_brick_slab[type=bottom]", "cobblestone_slab[type=bottom]"
BOIS, POT = "spruce_planks", "stripped_spruce_log"


def esc(face, haut=False, mat="stone_brick"):
    return "%s_stairs[facing=%s,half=%s]" % (mat, face, "top" if haut else "bottom")


class Ruine:
    """Un Volume et ses bruits : l'érosion est lisse, la même d'une couche à l'autre, jamais au hasard bloc par bloc."""

    def __init__(s, v, graine=7):
        s.v, s.rg = v, np.random.default_rng(graine)
        s.n3, s.n1 = s.bruit(3.2), s.bruit(1.1)

    def bruit(s, sigma):
        g = nd.gaussian_filter(s.rg.normal(size=(s.v.p, s.v.l)), sigma, mode="wrap")
        return g / g.std()

    def e(s, x, z):
        x, z = min(max(int(x), 0), s.v.l - 1), min(max(int(z), 0), s.v.p - 1)
        return float(s.n3[z, x]), float(s.n1[z, x])

    # ------------------------------------------------------------------ murs
    def colonne(s, x, z, y0, y1, bloc=PB):
        if y1 >= y0:
            s.v.boite(x, y0, z, x, y1, z, bloc)

    def courtine(s, axe, a0, a1, fixe, ep, dehors, haut=8, breches=(), y0=-4, creneaux=True):
        """Mur de `ep` d'épaisseur le long de `axe` (x ou z), de a0 à a1 ; fixe : première ligne (la plus petite coordonnée) ; dehors : -1 (côté petit) ou 1.
        breches : (centre, profondeur, pente) ; on descend et on remonte par marches d'un bloc. Chemin de ronde à `haut`."""
        prof = {}
        for t in range(a0, a1 + 1):
            d = 0.0
            for c, p, q in breches:
                d = max(d, p - abs(t - c) * q)
            n3, n1 = s.e(t, fixe) if axe == "x" else s.e(fixe, t)
            if d > 0.4:
                d += 0.5 * n1
            prof[t] = max(0, int(round(d)))
        lp = [prof[t] for t in range(a0, a1 + 1)]                      # jamais plus d'un bloc de marche entre deux tranches
        for _ in range(3):
            for i in range(1, len(lp)):
                lp[i] = max(lp[i], lp[i - 1] - 1)
            for i in range(len(lp) - 2, -1, -1):
                lp[i] = max(lp[i], lp[i + 1] - 1)
        for i, t in enumerate(range(a0, a1 + 1)):
            h = haut - lp[i]
            for k in range(ep):
                x, z = (t, fixe + k) if axe == "x" else (fixe + k, t)
                ext = k == (0 if dehors < 0 else ep - 1)
                s.colonne(x, z, y0, h)
                if ext and creneaux and lp[i] == 0:
                    n3, n1 = s.e(x, z)
                    if n3 < 1.25:
                        s.v.pose(x, h + 1, z, PB)
                        if t % 4 in (0, 1, 2) and n3 + .5 * n1 < .55:
                            s.v.pose(x, h + 2, z, PB)
                            if t % 4 == 1 and n3 < 0:
                                s.v.pose(x, h + 3, z, DAL)
                elif lp[i] and h > 1 and s.e(x, z)[1] > .9:
                    s.v.pose(x, h + 1, z, DALC)
        return dict(zip(range(a0, a1 + 1), lp))

    def meurtriere(s, x, y, z, face, prof=3):
        """Fente d'un bloc de large et deux de haut, ébrasée vers l'intérieur."""
        dx, dz = VEC[OPP[face]]
        for k in range(prof):
            for h in (0, 1):
                if s.v.dedans(x + dx * k, y + h, z + dz * k) and s.v.lire(x + dx * k, y + h, z + dz * k) > 1:
                    s.v.pose(x + dx * k, y + h, z + dz * k, "air")

    # ------------------------------------------------------------------ tours rondes
    def tour(s, cx, cz, r, ep, haut, etages, y0=-4, manque=None, creneaux=True):
        """Tour ronde ; manque(x, z) -> blocs en moins en haut ; etages : hauteurs des planchers."""
        v = s.v
        R = int(r) + 1
        for x in range(cx - R, cx + R + 1):
            for z in range(cz - R, cz + R + 1):
                d = math.hypot(x - cx, z - cz)
                if d > r + .35 or not v.dedans(x, 0, z):
                    continue
                n3, n1 = s.e(x, z)
                m = max(0, manque(x, z)) if manque else 0
                h = int(round(haut - m - (max(0, n3) * 1.2 if m <= 0 else .8 * n1)))
                if d > r - ep:
                    s.colonne(x, z, y0, h)
                    if d > r - .75 and creneaux and m <= 0 and h >= haut:
                        a = int(round(math.degrees(math.atan2(z - cz, x - cx)) / 22.5))
                        v.pose(x, h + 1, z, PB)
                        if a % 2 == 0:
                            v.pose(x, h + 2, z, PB)
                else:
                    v.boite(x, 1, z, x, min(v.h - 1, haut + 3), z, "air")
                    v.boite(x, y0, z, x, -1, z, CB)
                    v.pose(x, 0, z, PB)
                    for y in etages:
                        if y and y <= h + 1:
                            v.pose(x, y, z, BOIS)

    def paliers(s, cx, cz, etages, mat="spruce"):
        """Volées de bois le long des murs, un côté puis l'autre."""
        for k, (a, b) in enumerate(zip(etages, etages[1:])):
            n = b - a
            if k % 2 == 0:
                s.v.volee(cx - 2, a + 1, cz + 3, "east", n, mat + "_stairs", sous=mat + "_planks")
            else:
                s.v.volee(cx + 2, a + 1, cz - 3, "west", n, mat + "_stairs", sous=mat + "_planks")

    # ------------------------------------------------------------------ éboulis
    def eboulis(s, cases, garder=()):
        """cases : {(x, z): hauteur réelle au-dessus de y = 0} ; pente praticable (marches d'un demi-bloc ou d'un bloc), pierres et mousse par nappes."""
        v = s.v
        a, b = s.n3, s.bruit(1.6)
        H = {k: h for k, h in cases.items() if h > .2 and k not in garder and v.dedans(k[0], 0, k[1])}
        for (x, z), h in H.items():
            e = int(round(h * 2))
            m = CM if a[z, x] > .35 else PB if b[z, x] > 1.05 else "gravel" if b[z, x] < -1.35 else CB
            for y in range(1, e // 2 + 1):
                if v.lire(x, y, z) < 2 or y < e // 2:
                    v.pose(x, y, z, m if y >= e // 2 - 1 else CB)
            if e % 2 and v.libre(x, e // 2 + 1, z):
                v.pose(x, e // 2 + 1, z, ("mossy_" if m == CM else "") + "cobblestone_slab[type=bottom]")
        return H

    def pierres(s, cases, part=.1):
        """Quelques blocs tombés, gravats et rochers posés sur un sol donné : {(x, z): y du sol}."""
        for (x, z), y in cases.items():
            u = s.rg.random()
            if u > part or not s.v.libre(x, y, z) or s.v.lire(x, y - 1, z) == 1:
                continue
            q = s.rg.random()
            s.v.pose(x, y, z, "d:gravats[taille=%s]" % ("petit" if q < .45 else "moyen") if q < .7 else "d:rocher[taille=petit]" if q < .85 else CM if q < .94 else PB)

    # ------------------------------------------------------------------ voûtes et fenêtres
    def voute_z(s, x0, x1, z0, z1, y, mat="stone_brick"):
        """Berceau le long de z : le bas des reins à y, la clé à y + 1."""
        for z in range(z0, z1 + 1):
            for x, f in ((x0, "west"), (x1, "east")):
                s.v.pose(x, y, z, esc(f, True, mat))

    def baie_gothique(s, x, y, z, face, l=1, h=3, prof=2, meneau=False):
        """Baie en arc brisé ouverte dans un mur : l de large, h de haut sous la pointe ; meneau : colonnette et reste de réseau."""
        v = s.v
        dx, dz = VEC[DROITE[face]]
        px, pz = VEC[OPP[face]]
        for k in range(prof):
            for i in range(l):
                a, c = x + dx * i + px * k, z + dz * i + pz * k
                v.boite(a, y, c, a, y + h - 1, c, "air")
                if l > 1:
                    if i in (0, l - 1):
                        v.pose(a, y + h, c, esc(GAUCHE[face] if i == 0 else DROITE[face], True))
                    else:
                        v.pose(a, y + h, c, "air")
        if meneau and l == 3:
            for q in range(h):
                v.pose(x + dx, y + q, z + dz, "stone_brick_wall")

    # ------------------------------------------------------------------ nature
    def buissons(s, points):
        from _arbres3d import arbre
        for x, y, z, f in points:
            if s.v.libre(x, y, z):
                arbre(s.v, x, y, z, "buisson", f % 5, int(s.rg.integers(4)))


def lisser(H, passes=2):
    """Pente praticable : jamais plus d'un bloc entre deux cases voisines d'un éboulis."""
    H = dict(H)
    for _ in range(passes * 12):
        bouge = False
        for (x, z), h in list(H.items()):
            m = min((H[q] for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)) if q in H), default=h)
            if h > m + 1.0:
                H[(x, z)] = m + 1.0
                bouge = True
        if not bouge:
            break
    return H


__all__ = ["Ruine", "lisser", "esc", "PB", "PM", "PC", "CB", "CM", "DAL", "DALC", "BOIS", "POT", "B"]
