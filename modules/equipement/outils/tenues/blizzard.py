"""Le Blizzard (épique) : tireur des neiges. Capuche blanche bordée de fourrure sur le casque, lunettes à verres orange, tenue blanc cassé tachée de gris, piolet dans le dos."""
import numpy as np

from patrons import *
from tissus import *

BLANC = Rampe("#6f7880", "#949da4", "#b7bfc4", "#d5dadc", "#e8ebeb", "#f7f8f7", base=3)
GRIS = Rampe("#3f474e", "#5b656d", "#7b868e", "#9ca6ad", "#bcc4c9", base=2)
ARD = Rampe("#1c2126", "#2c333a", "#404950", "#58636b", "#77838c", base=2)
ORAN = Rampe("#7a3006", "#b04a0c", "#e56b16", "#f8923e", "#ffbd7d", base=2)
POIL = Rampe("#6a645b", "#8d867b", "#aea79b", "#cbc5ba", "#e1dcd3", "#f2efe9", base=3)
BOIS = Rampe("#3a2614", "#5f4022", "#875f35", "#ae814f", base=2)


def neige(t, i=0):
    """Blanc cassé à taches grises, cassées comme de la roche sous la neige."""
    fond(t, BLANC, i, grain=0.03)
    trame(t, 0.02)
    met(t, bruit3(t.x, t.y, t.z, 51, (1.7, 0.9, 1.7)) > 0.67, GRIS, 3)
    met(t, bruit3(t.x + 5, t.y + 2, t.z, 53, (1.4, 0.7, 1.4)) > 0.74, GRIS, 2)


def poil(t, *a):
    c = np.floor(t.s * t.D / 3).astype(int)
    l = np.floor(t.y * t.D).astype(int) + 3 * (c % 2) + (alea(c, 0, 4) * 2.9).astype(int)
    h = alea(c, l // 6, 11)
    t.aplat(POIL, i=(h > 0.6).astype(int) - (h < 0.2))
    met(t, l % 6 == 5, POIL, 1)
    met(t, (l % 6 == 1) & (h > 0.3), POIL, 5)


def capuche(o):
    o.pour("head")
    px = 1.0 / o.D
    B = rond12(5.30, 2.85, 4.62, 0)
    B[:, 1] = [30.0, 30.0, 29.7, 25.3, 24.7, 24.5, 24.4, 24.4, 24.5, 24.7, 25.3, 29.7]

    def toile(t, mur, k):
        neige(t)
        if k == 0 and mur not in ("devant", "av_d1", "av_g2"):
            pli(t, BLANC, [(t.s.min() + 0.2, 26.4, t.s.max() - 0.2, 26.0, 0.3), (t.s.min() + 0.3, 28.2, t.s.max(), 28.7, -0.3)])
            met(t, t.v >= t.h - 2, GRIS, 2)
        met(t, (mur in ("devant", "arriere")) & (np.abs(t.x) < px / 2), GRIS, 2)
        tirets(t, (mur in ("devant", "arriere")) & (np.abs(np.abs(t.x) - 0.3) < px / 2), GRIS, 3, axe="v")
    coque(o, B, [rond12(5.28, 2.8, 4.50, 31.2), rond12(4.86, 2.5, 4.30, 32.4), rond12(3.9, 1.8, 3.3, 33.5, 0.15), rond12(2.1, 0.9, 1.8, 34.25, 0.5)], toile, neige, monte=(6, 30, 55, 76))
    # bord de fourrure autour du visage : dessus, puis les deux côtés
    H = [(5.55, 29.0, -2.6), (5.0, 30.35, -4.75), (3.0, 30.75, -5.75), (-3.0, 30.75, -5.75), (-5.0, 30.35, -4.75), (-5.55, 29.0, -2.6)]
    h = [(5.35, 28.2, -3.0), (4.7, 29.35, -4.95), (2.9, 29.65, -5.65), (-2.9, 29.65, -5.65), (-4.7, 29.35, -4.95), (-5.35, 28.2, -3.0)]
    r = [(5.25, 29.9, -2.3), (4.65, 31.15, -4.2), (2.9, 31.4, -5.1), (-2.9, 31.4, -5.1), (-4.65, 31.15, -4.2), (-5.25, 29.9, -2.3)]
    for a in range(5):
        facette(o, "head", [H[a], h[a], h[a + 1], H[a + 1]], poil)
        facette(o, "head", [r[a], H[a], H[a + 1], r[a + 1]], poil)
    a = len(o.f)
    o.tube([octo(4.45, 5.55, -4.35, -2.7, 24.6, (0.3, 0.4, 0, 0)), octo(4.45, 5.65, -4.6, -2.6, 29.3, (0.3, 0.4, 0, 0))], poil, "head", bas=lambda t: t.aplat(POIL, i=-2), sans=(6, 7))
    o.double(a)
    # lunettes de neige : monture grise, verre orange qui laisse voir les yeux
    Y0, Y1, XF, ZF, XS, ZS = 26.95, 29.55, 2.95, -5.35, 4.55, -4.1

    def monture(milieu):
        def f(t):
            t.aplat(ARD, i=0)
            met(t, t.v < 1, ARD, 4)
            met(t, t.v >= t.h - 1, ARD, 0)
            s = (t.u + 0.5) / t.D
            g, d = (0.30, 0.30) if milieu else (0.22, 0.55)
            c = np.minimum(s - g, t.lu - d - s) if milieu else s - g
            v = (t.y > Y0 + 0.36) & (t.y < Y1 - 0.36) & (s > g) & (s < t.lu - d) & (c + (Y1 - 0.36 - t.y) > 0.4)
            met(t, np.roll(v, 1, 0) & ~v, ARD, 0)
            t.im[v] = 0
        return f

    def verre(t):
        t.im[..., :3] = hexa("#f07a1e")
        t.im[..., 3] = 92
        t.im[t.v < 3, 3] = 150
        r = ((t.u + t.v) % 29 < 3) & (t.v < t.h * 0.7)
        t.im[r, :3], t.im[r, 3] = hexa("#ffd9a8"), 130
    e = 0.22
    o.face([(XF, Y1, ZF), (XF, Y0, ZF), (-XF, Y0, ZF), (-XF, Y1, ZF)], monture(True), "head")
    o.face([(XF, Y1 - 0.2, ZF + e), (XF, Y0 + 0.2, ZF + e), (-XF, Y0 + 0.2, ZF + e), (-XF, Y1 - 0.2, ZF + e)], verre, "head", verre=True)
    im = o.face([(XS, Y1 - 0.1, ZS), (XS, Y0 + 0.1, ZS), (XF, Y0, ZF), (XF, Y1, ZF)], monture(False), "head").im
    o.f.append(["head", np.array([(-XF, Y1, ZF), (-XF, Y0, ZF), (-XS, Y0 + 0.1, ZS), (-XS, Y1 - 0.1, ZS)], float), im[:, ::-1].copy(), False, None])
    for s in (1, -1):
        q = [(s * (XS - 0.15), Y1 - 0.3, ZS + 0.15), (s * (XS - 0.15), Y0 + 0.3, ZS + 0.15), (s * XF, Y0 + 0.2, ZF + e), (s * XF, Y1 - 0.2, ZF + e)]
        o.face(q if s > 0 else q[::-1], verre, "head", verre=True)
    noir = lambda t: t.aplat(ARD, i=-1)
    o.face([(XF, Y1, ZF + 1.1), (XF, Y1, ZF), (-XF, Y1, ZF), (-XF, Y1, ZF + 1.1)], noir, "head")
    o.face([(XF, Y0, ZF), (XF, Y0, ZF + 1.1), (-XF, Y0, ZF + 1.1), (-XF, Y0, ZF)], noir, "head")
    o._note()


def cache_nez(o):
    """Masque de froid gris clair, remonté sous les lunettes."""
    o.pour("face")

    def maille(t, i, k):
        fond(t, GRIS, 1, grain=0.05)
        met(t, np.floor(t.s * t.D + 1e-6).astype(int) % 4 == 0, GRIS, 2)
        pli(t, GRIS, [(0.5, 25.6, 8, 25.4, 0.5), (1.0, 24.7, 7.4, 24.6, 0.3), (8.8, 25.4, 16.6, 25.2, 0.3), (17.4, 24.9, 25, 24.9, 0.4), (25.6, 25.2, 33.4, 25.5, 0.3)])
        if i == 0 and k == 1:                                                        # évent brodé d'orange
            met(t, (np.abs(t.x) < 0.9) & (np.abs(t.y - 25.9) < 0.45) & (t.v % 3 == 1), ARD, 1)
            met(t, (np.abs(np.abs(t.x) - 1.1) < 1 / t.D) & (np.abs(t.y - 25.9) < 0.45), ORAN, 2)
    o.tube([octo(-4.36, 4.36, -4.36, 4.36, 23.6, (0.7,) * 4), octo(-4.30, 4.30, -4.34, 4.30, 25.2, (0.45,) * 4), octo(-4.17, 4.17, -4.19, 4.17, 27.1, (0.25,) * 4)], maille, "head")


def parka(o):
    o.pour("chest")
    px = 1.0 / o.D

    def corps(t, i, k):
        neige(t)
        pli(t, BLANC, PLIS_TORSE)
        if i == 0:
            met(t, np.abs(t.x) < 0.42, BLANC, 2)
            met(t, np.abs(np.abs(t.x) - 0.42) < px / 2, GRIS, 2)
        met(t, t.y < 11.1, GRIS, 3)
    torse(o, corps, lambda t: neige(t, 1))
    o.tube([octo(-4.3, 4.3, -3.52, 3.75, 22.8, (1.1,) * 4), octo(-4.6, 4.6, -3.80, 4.15, 23.8, (1.2,) * 4), octo(-4.3, 4.3, -3.60, 3.95, 24.5, (1.2,) * 4)], lambda t, i, k: (neige(t, -1), pli(t, BLANC, [(8, 23.6, 20, 23.4, 0.4)])), "body", haut=lambda t: neige(t, -1), doux=True)

    def manche(t, i, k):
        neige(t)
        pli(t, BLANC, PLIS_BRAS)
        if k == 0:
            fond(t, GRIS, 0)
            met(t, t.v < 1, GRIS, 4)
            met(t, t.v >= t.h - 1, GRIS, 0)
        if i == 4 and k == 1:
            cadre(t, 4.75, 7.35, 15.4, 18.0, GRIS, 0, "x", GRIS)
    manches(o, manche, lambda t: neige(t, 1), ample=0.22)


def gilet(o):
    o.pour("vest")
    px = 1.0 / o.D

    def toile(t, i, k):
        fond(t, BLANC, -1, grain=0.03)
        trame(t, 0.05)
        if i in (0, 1, 7):
            for y in (19.2, 20.4):
                bande(t, y, y + 0.6, GRIS, 1, dessous=BLANC)
                met(t, (t.y >= y) & (t.y < y + 0.6) & (np.mod(t.x, 1.05) < px), GRIS, 0)
        if i in (2, 6):
            for y in (13.8, 15.6, 17.4):
                bande(t, y, y + 1.0, GRIS, 0, dessous=BLANC)
        met(t, (t.y < 12.25 + 2 * px) | (t.y > 22.25 - 2 * px), GRIS, 1)
        tirets(t, ligne_y(t, 12.95) | ligne_y(t, 21.6), GRIS, 1)
    o.tube([octo(-5.03, 5.03, -3.48, 3.48, y, (0.9,) * 4) for y in (12.25, 22.25)], toile, "body", haut=lambda t: t.aplat(BLANC, i=-2), bas=lambda t: t.aplat(GRIS, i=-2))
    for s in (1, -1):
        o.pose((s * 2.15, 22.25, -3.24), (s * 3.85, 24.44, 3.24), lambda t, k: (t.aplat(BLANC, i=-1), met(t, (t.u < 1) | (t.u >= t.w - 1), GRIS, 2), met(t, (k == "devant") & (np.abs(t.y - 22.9) < 0.25), ORAN, 2)), "devant arriere haut " + ("droite" if s > 0 else "gauche"))
    for x in (-3.02, 0.0, 3.02):
        def poche(t, k, x=x):
            fond(t, BLANC, 0 if k != "haut" else 1, grain=0.03)
            if k == "bas":
                t.aplat(GRIS, i=-1)
            if k == "devant":
                met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), GRIS, 2)
                met(t, t.y > 16.5, BLANC, 2)
                met(t, t.v < 1, BLANC, 5)
                met(t, (t.y > 16.5) & (t.y < 16.5 + px), GRIS, 1)
                met(t, (np.abs(t.x - x) < 0.28) & (t.y > 15.4), GRIS, 2)
                met(t, (np.abs(t.x - x) < 0.28) & (t.y > 15.4) & (t.y < 15.8), ORAN, 2)
        o.pose((x - 1.36, 12.9, -4.78), (x + 1.36, 18.0, -3.46), poche)

    def matelas_(t, i, k):                                                           # épaules matelassées, passepoil orange
        fond(t, BLANC, 0, grain=0.03)
        for y in (21.5, 22.6, 23.7):
            met(t, ligne_y(t, y), GRIS, 2)
            met(t, ligne_y(t, y - px), BLANC, 2)
            met(t, ligne_y(t, y + px), BLANC, 5)
        met(t, t.y < 20.45, GRIS, 1)
        met(t, (t.y >= 20.45) & (t.y < 20.45 + 2 * px), ORAN, 2)
    epaules(o, matelas_, large=9.02, prof=2.96, r="#5b656d", sangle=lambda t, i, k: (t.aplat(GRIS), met(t, t.v < 1, GRIS, 4), met(t, (i == 2) & (np.abs(t.z) < 0.4), FER, 1)))

    def dos(t, k):                                                                   # housse du dos et panneau de signal roulé
        neige(t)
        if k == "arriere":
            met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), GRIS, 2)
            met(t, t.v < 1, BLANC, 5)
            tirets(t, (t.u == 3) | (t.u == t.w - 4), GRIS, 2, axe="v")
    o.pose((-3.5, 14.6, 3.48), (3.5, 21.6, 4.05), dos, "arriere droite gauche haut bas")

    def rouleau(t):
        t.aplat(ORAN)
        met(t, t.u % 5 == 0, ORAN, 1)
        met(t, (np.abs(np.abs(t.x) - 1.7) < 0.28), ARD, 2)
        met(t, np.abs(np.abs(t.x) - 1.7 + 0.28) < px / 2, ARD, 4)
    cylindre(o, "body", (-3.2, 13.55, 4.25), (3.2, 13.55, 4.25), 0.78, rouleau, lambda t: (t.aplat(ORAN, i=-1), met(t, np.floor(np.hypot(t.u + 0.5 - t.w / 2, t.v + 0.5 - t.h / 2)).astype(int) % 3 == 0, ORAN, 0)), sans=(3,))

    def manche_(t, f):                                                               # piolet
        t.aplat(ORAN, i=0 if f == "dessus" else -1)
        met(t, t.k < 0.16, FER, 2)
        met(t, (t.k > 0.45) & (t.k < 0.62), ARD, 2)
        met(t, (f == "dessus") & (t.u < 1), ORAN, 3)
    barre(o, "body", (-2.3, 14.9, 4.08), (2.0, 22.4, 4.08), 0.72, 0.5, (0, 0, 1), manche_)

    def tete_(t, f):
        t.aplat(FER, i=0 if f == "dessus" else -1)
        met(t, (f == "dessus") & (t.u < 1), FER, 4)
        met(t, (f == "dessus") & (t.k > 0.72) & (t.v % 3 == 0) & (t.u >= t.w - 2), FER, 0)
    barre(o, "body", (0.1, 23.3, 4.14), (4.0, 20.95, 4.14), 0.85, 0.55, (0, 0, 1), tete_)


def bas(o):
    px = 1.0 / o.D
    o.pour("legs")
    ceinture(o, GRIS, FER)

    def jambe(t, i, k):
        neige(t)
        pli(t, BLANC, PLIS_JAMBE)
        if i == 2:
            met(t, np.abs(t.z) < px, GRIS, 2)
        ecart(t, i, ARD)
    jambes(o, jambe)

    def poche(t, k):
        neige(t, 0 if k != "haut" else 1)
        if k == "droite":
            met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1) | (np.abs(t.y - 9.5) < px / 2), GRIS, 2)
            met(t, (np.abs(t.y - 10.05) < 0.16) & (np.abs(t.z) < 1.1), ORAN, 2)           # liseré couché : jamais rien qui dessine une croix
    poche_jambe(o, poche)
    o.pour("knees")

    def coque_(t, cx, cy):
        t.aplat(GRIS, i=1)
        met(t, t.y > cy + 1.50 - px * 1.5, GRIS, 4)
        met(t, np.hypot(t.x - cx, t.y - cy) < 0.62, GRIS, 1)
        met(t, np.hypot(t.x - cx, t.y - cy) < 0.42, ORAN, 2)
    genouillere(o, coque_, GRIS, ARD, FER)
    o.pour("feet")

    def botte(t, i, k):
        fond(t, GRIS, 0, grain=0.04)
        lacets(t, i, k, GRIS, ORAN, haut=3.0)
        if k == 0:
            met(t, t.v < 1, GRIS, 4)
            met(t, t.v >= t.h - 2, ARD, 2)
        ecart(t, i, ARD)

    def guetre(t, i, k):                                                             # guêtre blanche serrée d'un lien
        neige(t)
        met(t, (t.y > 5.05) & (t.y < 5.35), GRIS, 1)
        ecart(t, i, ARD)
    bottes(o, semelle_std(ARD), botte, haut=4.9, col=guetre)


def tenue(D=8):
    o = Tenue(D)
    for f in (capuche, cache_nez, parka, gilet):
        f(o)
        o._note()
    o.pour("hands")

    def dos(t):
        m = (t.y > 12.85) & (t.y < 13.45) & (np.abs(t.z) < 1.6)
        met(t, m, BLANC, 3)
        met(t, m & (np.mod(t.z + 2, 1) < 1 / t.D), GRIS, 1)
    gants(o, GRIS, dos)
    o._note()
    bas(o)
    o._note()
    return o
