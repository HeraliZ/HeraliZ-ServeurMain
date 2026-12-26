"""Sibérie (rare) : soldat du froid. Casque d'acier blanchi à la brosse sur une chapka à oreillettes de fourrure claire, veste matelassée gris-vert, moufles, bottes de feutre."""
import numpy as np

from ours_casque import tache
from patrons import *
from tissus import *

GV = Rampe("#1f2723", "#2f3a34", "#434f47", "#59675d", "#75847a", "#97a59b", base=3)
ACIER = Rampe("#1b211e", "#2b3430", "#3d4843", "#525f58", "#6d7b73", "#8d9a93", base=3)
NEIGE = Rampe("#8f999b", "#b4bdbe", "#d3dadb", "#ecf0f0", base=2)
POIL = Rampe("#5d605f", "#7f8382", "#a3a7a5", "#c2c5c2", "#dcdedb", "#f0f1ee", base=3)
CUIR = Rampe("#24170d", "#3e2917", "#5d3f24", "#7f5a36", "#a27c50", base=2)
BORD = Rampe("#2c1013", "#471a1e", "#6b2a2e", "#8c3e40", "#ab5c59", base=2)
FEUTRE = Rampe("#2c2c2d", "#434446", "#5e5f62", "#7b7d80", "#999b9e", base=2)
NOIR = Rampe("#0f0f10", "#1b1c1e", "#2a2c2f", "#3d4044", "#595d62", base=2)
BOIS = Rampe("#3a2614", "#5f4022", "#875f35", "#ae814f", base=2)
OLIVE = Rampe("#191c10", "#2a2f1a", "#3e4528", "#545d38", "#707a4f", "#909a6e", base=3)


def poil(t, *a):
    """Fourrure claire : mèches larges de trois points."""
    c = np.floor(t.s * t.D / 3).astype(int)
    l = np.floor(t.y * t.D).astype(int) + 3 * (c % 2) + (alea(c, 0, 4) * 2.9).astype(int)
    h = alea(c, l // 6, 11)
    t.aplat(POIL, i=(h > 0.6).astype(int) - (h < 0.2))
    met(t, l % 6 == 5, POIL, 1)
    met(t, (l % 6 == 1) & (h > 0.3), POIL, 5)
    met(t, (np.floor(t.s * t.D).astype(int) % 3 == 0) & (l % 6 < 2), POIL, 2)


def matelas(t, r, pas=1.0, i=0):
    """Matelassage à boudins verticaux : creux cousu, ombre d'un côté, lumière de l'autre."""
    c = np.mod(t.s, pas) * t.D
    fond(t, r, i, grain=0.035)
    met(t, c < 1, r, r.base + i - 2)
    met(t, (c >= 1) & (c < 2), r, r.base + i - 1)
    met(t, (c >= pas * t.D - 3) & (c < pas * t.D - 1), r, r.base + i + 1)


def casque(o):
    o.pour("head")
    px = 1.0 / o.D

    def acier(t, i=0, k=0):
        fond(t, ACIER, grain=0.04)
        n = tache(t.x, t.y * 0.6, t.z, 13, 1.7)
        b = alea(np.floor(t.s * t.D / 5).astype(int), np.floor(t.y * t.D / 2).astype(int), 6)
        met(t, (n > 0.54) & (b > 0.22), NEIGE, 1)                                    # blanc d'hiver passé à la brosse, à moitié parti
        met(t, (n > 0.62) & (b > 0.35), NEIGE, 2)
        if k == 0:
            met(t, t.v >= t.h - 3, ACIER, 2)
            met(t, t.v == t.h - 3, ACIER, 5)
        if k == 1:
            met(t, (np.abs(t.y - 31.2) < px) & (np.mod(t.s, 5.6) < 2.2 * px), ACIER, 5)      # rivets
            met(t, (np.abs(t.y - 31.2 + 2 * px) < px * 0.6) & (np.mod(t.s, 5.6) < 2.2 * px), ACIER, 1)
    C = [rond12(5.55, 2.9, 4.72, 29.85), rond12(5.12, 2.75, 4.42, 30.7), rond12(4.86, 2.5, 4.30, 32.2), rond12(3.85, 1.8, 3.2, 33.3), rond12(2.2, 1.0, 1.85, 34.0)]
    C[0][:, 1] -= np.clip(np.abs(C[0][:, 0]) - 3, 0, 9) * 0.20                        # le bord descend sur les tempes
    o.tube(C, acier, "head", haut=lambda t: acier(t, 0, 3), doux=True)
    # la chapka dessous : fourrure au front et à la nuque, oreillettes rabattues
    o.tube([octo(-4.48, 4.48, -4.62, 4.70, 28.95, (0.7,) * 4), octo(-4.60, 4.60, -4.86, 4.90, 30.2, (0.8,) * 4)], poil, "head", bas=lambda t: t.aplat(POIL, i=-2), doux=True)
    o.tube([octo(-4.35, 4.35, 1.4, 4.95, 25.6, (0, 0, 1.0, 1.0)), octo(-4.5, 4.5, 1.4, 5.0, 29.2, (0, 0, 1.0, 1.0))], poil, "head", bas=lambda t: t.aplat(POIL, i=-2), sans=(0,), doux=True)

    def oreille(t, i, k):
        poil(t)
        if i == 2:                                                                   # doublure de toile, bord de fourrure
            m = (np.abs(t.z + 0.9) < 1.35) & (t.y > 26.0) & (t.y < 29.4)
            met(t, m, GV, 3)
            met(t, m & ((np.abs(t.z + 0.9) > 1.35 - px) | (t.y < 26.0 + px)), GV, 1)
    a = len(o.f)
    o.tube([octo(4.25, 5.15, -2.5, 0.7, 24.5, (0, 0.6, 0.6, 0)), octo(4.25, 5.45, -3.1, 1.3, 26.0, (0, 0.6, 0.6, 0)), octo(4.25, 5.35, -3.1, 1.3, 29.6, (0, 0.6, 0.6, 0))], oreille, "head", bas=lambda t: t.aplat(POIL, i=-2), sans=(6,))
    o.double(a)
    a = len(o.f)                                                                     # cordons des oreillettes
    o.pose((4.6, 23.0, -1.2), (4.85, 24.6, -0.95), lambda t, k: t.aplat(CUIR, i=1), "devant droite arriere gauche", "head")
    o.double(a)


def echarpe(o):
    """Grosse écharpe de laine bordeaux, montée sur la bouche."""
    o.pour("face")
    px = 1.0 / o.D

    def laine(t, i, k):
        t.aplat(BORD)
        u, v = np.floor(t.s * t.D + 1e-6).astype(int), np.floor(t.y * t.D + t.s * 0.9).astype(int)
        met(t, u % 4 == 0, BORD, 1)
        met(t, (u % 4 == 2) & (v % 4 < 2), BORD, 3)
        d = np.mod(t.y + t.s * 0.055, 1.35)
        met(t, d < px, BORD, 0)
        met(t, (d >= px) & (d < 2 * px), BORD, 3)
    o.tube([octo(-4.5, 4.5, -4.5, 4.5, 23.2, (1.0,) * 4), octo(-4.72, 4.72, -4.75, 4.72, 24.4, (0.9,) * 4), octo(-4.5, 4.5, -4.58, 4.5, 25.7, (0.6,) * 4), octo(-4.22, 4.22, -4.24, 4.22, 26.75, (0.3,) * 4)], laine, "head")

    def pan(t):
        laine(t, 0, 0)
        met(t, np.abs(t.x - 1.7) > 1.05 - px, BORD, 0)
        for y in (20.5, 21.0):
            met(t, np.abs(t.y - y) < 0.14, POIL, 3)
        t.im[(t.y < 19.95) & (t.u % 3 == 0)] = 0
    facette(o, "head", [(2.8, 24.2, -4.95), (2.8, 19.6, -5.05), (0.6, 19.6, -5.05), (0.6, 24.2, -4.95)], pan)


def veste(o):
    o.pour("chest")

    def corps(t, i, k):
        matelas(t, GV)
        if i == 0:
            met(t, np.abs(t.x) < 0.45, GV, 2)
            for y in (13.0, 16.0, 19.0, 22.0):                                       # brandebourgs de cuir
                met(t, (np.abs(t.x) < 0.95) & (np.abs(t.y - y) < 0.16), CUIR, 2)
                met(t, (np.abs(t.x) < 0.25) & (np.abs(t.y - y) < 0.26), CUIR, 4)
        met(t, t.y < 11.0, GV, 1)
    torse(o, corps, lambda t: matelas(t, GV, i=1))
    o.tube([octo(-4.3, 4.3, -3.0, 3.1, 22.9, (1.1,) * 4), octo(-4.4, 4.4, -3.2, 3.35, 24.0, (1.2,) * 4), octo(-4.1, 4.1, -3.1, 3.25, 24.7, (1.2,) * 4)], poil, "body", haut=poil, doux=True)

    def manche(t, i, k):
        if k == 0:
            poil(t)
            return
        matelas(t, GV)
        for y in (17.6, 19.4):
            pli(t, GV, [(0.2, y, 4.0, y - 0.4, 0.3), (4.6, y + 0.3, 8.8, y - 0.5, 0.4), (9.2, y - 0.2, 13.4, y + 0.3, 0.3)])
    manches(o, manche, lambda t: matelas(t, GV, i=1), bas=13.0, ample=0.28)


def gilet(o):
    """Gilet plein : porte-plaques de toile olive, trois chargeurs courbes, courroies de cuir, thermos, pelle dans le dos."""
    o.pour("vest")
    px = 1.0 / o.D

    def toile(t, i, k):
        fond(t, OLIVE)
        trame(t, 0.06)
        if i in (0, 1, 7):
            for y in (19.2, 20.4):
                bande(t, y, y + 0.55, OLIVE, 1, dessous=OLIVE)
                met(t, (t.y >= y) & (t.y < y + 0.55) & (np.mod(t.x, 1.1) < px), OLIVE, 0)
        if i in (2, 6):
            for y in (14.2, 16.4):
                bande(t, y, y + 0.8, CUIR, 0, dessous=OLIVE)
                met(t, (np.abs(t.z + 0.8) < 0.45) & (np.abs(t.y - y - 0.4) < 0.5), FER, 2)
                met(t, (np.abs(t.z + 0.8) < 0.22) & (np.abs(t.y - y - 0.4) < 0.25), CUIR, 1)
        met(t, (t.y < 12.3 + 2 * px) | (t.y > 22.2 - 2 * px), OLIVE, 1)
        tirets(t, ligne_y(t, 12.95) | ligne_y(t, 21.55), OLIVE, 5)
    o.tube([octo(-5.0, 5.0, -3.44, 3.44, y, (0.9,) * 4) for y in (12.3, 22.2)], toile, "body", haut=lambda t: t.aplat(OLIVE, i=-1), bas=lambda t: t.aplat(OLIVE, i=-3))
    for s in (1, -1):
        o.pose((s * 2.2, 22.2, -3.22), (s * 3.75, 24.44, 3.22), lambda t, k: (t.aplat(CUIR, i=0), met(t, (t.u < 1) | (t.u >= t.w - 1), CUIR, 1), met(t, (k == "devant") & (np.abs(t.y - 23.0) < 0.28), FER, 2)), "devant arriere haut " + ("droite" if s > 0 else "gauche"))
    for x in (-3.02, 0.0, 3.02):
        def poche(t, k, x=x):
            fond(t, OLIVE, 0 if k != "haut" else 1)
            if k == "bas":
                t.aplat(OLIVE, i=-2)
            if k == "devant":
                met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), OLIVE, 1)
                met(t, t.y > 16.6 + (t.x - x) * 0.18, OLIVE, 2)
                met(t, t.v < 1, OLIVE, 4)
                met(t, (np.abs(t.x - x) < 0.22) & (t.y > 15.5), CUIR, 3)
                met(t, (np.abs(t.x - x) < px) & (np.abs(t.y - 15.8) < px), FER, 3)
        o.pose((x - 1.36, 12.9, -4.7), (x + 1.36, 18.2, -3.42), poche)

    def thermos(t, k):
        t.aplat(FEUTRE, i=0)
        met(t, t.y > 16.3, NOIR, 3)
        met(t, np.abs(t.y - 16.3) < px, NOIR, 0)
        met(t, t.u == 1, FEUTRE, 4)
        met(t, np.abs(t.y - 14.6) < 0.3, CUIR, 2)
    o.pose((-1.4, 13.0, 3.44), (-3.0, 17.4, 4.7), thermos, "droite gauche arriere haut bas")

    def pelle(t, face):                                                              # manche de bois
        t.aplat(BOIS, i=0 if face == "dessus" else -1)
        met(t, (t.u == 1) & (face == "dessus"), BOIS, 3)
        met(t, t.k < 0.10, BOIS, 0)
    barre(o, "body", (1.0, 12.7, 3.46), (1.0, 18.0, 3.46), 0.75, 0.55, (0, 0, 1), pelle)

    def housse(t, face):                                                             # le fer, sous sa housse bordée de cuir
        fond(t, OLIVE, 0 if face == "dessus" else -1)
        if face == "dessus":
            c = np.abs(t.u + 0.5 - t.w / 2) / t.D
            met(t, (t.u < 2) | (t.u >= t.w - 2) | (t.v < 2) | (t.v >= t.h - 2), CUIR, 2)
            met(t, c < 0.25, CUIR, 2)
            met(t, (c < px) & (np.abs(t.k - 0.3) < 0.03), FER, 3)
            tirets(t, (t.u == 3) | (t.u == t.w - 4), OLIVE, 5, axe="v")
    barre(o, "body", (1.0, 17.5, 3.46), (1.0, 21.8, 3.46), 3.7, 0.62, (0, 0, 1), housse)


def moufles(o):
    o.pour("hands")
    px, a = 1.0 / o.D, len(o.f)

    def cote(t, i, k):
        fond(t, CUIR, 0, grain=0.05)
        if k == 1:
            poil(t)
            return
        met(t, (i in (0, 4)) & (np.abs(t.x - 5.3) < px / 2), CUIR, 0)                # l'index à part, pour tirer
        met(t, (i in (0, 4)) & (np.abs(t.x - 5.3 + px) < px / 2), CUIR, 3)
        tirets(t, ligne_y(t, 12.95), CUIR, 4)
        met(t, t.v >= t.h - 1, CUIR, 1)

    def bout(t):
        fond(t, CUIR, 0, grain=0.05)
        met(t, np.abs(t.x - 5.3) < px / 2, CUIR, 0)
        tirets(t, np.abs(t.z) < px / 2, CUIR, 4)
    o.tube([octo(3.80, 8.22, -2.22, 2.22, 11.78, (0, 0.35, 0.35, 0)), octo(3.78, 8.44, -2.44, 2.44, 13.15, (0, 0.35, 0.35, 0)), octo(3.70, 8.90, -2.88, 2.88, 14.1, (0, 0.5, 0.5, 0))], cote, "right_arm", bas=bout, haut=poil)
    o.double(a)


def bas(o):
    px = 1.0 / o.D
    o.pour("legs")
    ceinture(o, CUIR, FER)

    def jambe(t, i, k):
        matelas(t, GV, i=-1)
        pli(t, GV, [(0.4, 9.2, 3.8, 8.7, 0.3), (4.6, 7.0, 8.4, 6.4, 0.35), (9.4, 7.4, 12.8, 6.8, 0.35)])
        ecart(t, i, NOIR)
    jambes(o, jambe)

    def poche(t, k):
        fond(t, GV, -1 if k != "haut" else 0)
        if k == "droite":
            met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1) | (np.abs(t.y - 9.5) < px / 2), GV, 0)
            met(t, (np.abs(t.z) < px) & (np.abs(t.y - 9.85) < px), CUIR, 4)
    poche_jambe(o, poche, ep=0.45)
    o.pour("knees")

    def cuir(t, cx, cy):
        t.aplat(CUIR, i=0)
        met(t, t.y > cy + 1.50 - px * 1.5, CUIR, 4)
        met(t, np.mod(t.x - cx + 0.02, 0.62) < px, CUIR, 1)
        tirets(t, (np.abs(t.y - cy - 1.1) < px / 2) | (np.abs(t.y - cy + 1.1) < px / 2), CUIR, 4)
    genouillere(o, cuir, CUIR, CUIR, FER)
    o.pour("feet")

    def feutre(t, i, k):                                                             # bottes de feutre, claques de caoutchouc
        t.aplat(FEUTRE)
        n = alea(t.u // 2, t.v // 2, 23)
        t.im[n > 0.80, :3] *= 1.07
        t.im[n < 0.18, :3] *= 0.93
        g = 1.85 + (0.35 if i in (3, 4, 5) else 0)
        met(t, t.y < g, NOIR, 2)
        met(t, np.abs(t.y - g) < px, NOIR, 4)
        met(t, (k == 2) & (np.abs(t.y - 5.5) < 0.18), BORD, 2)
        if i == 2:
            tirets(t, np.abs(t.z - 0.6) < px / 2, FEUTRE, 4, axe="v")
        ecart(t, i, NOIR)
    bottes(o, semelle_std(NOIR), feutre, haut=6.2, dessus=uni("#2a2b2d"), tige=0.17)


def tenue(D=8):
    o = Tenue(D)
    for f in (casque, echarpe, veste, gilet, moufles, bas):
        f(o)
        o._note()
    return o
