"""La Vipère (rare) : éclaireur du désert. Casque à housse sable, lunettes ambrées relevées, chèche terre cuite, porte-plaques fauve, poche à eau dans le dos."""
import numpy as np

from patrons import *
from tissus import *

SABLE = Rampe("#6a5838", "#8d774f", "#ad9668", "#c6b083", "#dcc9a0", "#eee0c0", base=3)
TB, TO = Rampe("#6f5232", "#8f6c44", "#ab8659", base=1), Rampe("#5f6140", "#7b7d56", "#97996f", base=1)
TERRE = Rampe("#5a2414", "#83381f", "#ab5230", "#c97350", "#e09a78", base=2)
COYO = Rampe("#2c2012", "#46341e", "#644c2d", "#81653e", "#9f8357", "#bda37a", base=3)
SANG = Rampe("#231a10", "#3a2c1b", "#54412a", "#705a3c", "#8d7653", base=2)
NOIR = Rampe("#0f0f10", "#1b1c1e", "#2a2c2f", "#3d4044", "#595d62", base=2)
AMBRE = Rampe("#6b3406", "#a85a10", "#dd8a22", "#f5b54a", "#ffe09a", base=2)
DAIM = Rampe("#4b3a22", "#6d5633", "#8f7449", "#ad9163", "#c9af83", base=2)


def desert(t, i=0):
    fond(t, SABLE, i, grain=0.04)
    trame(t, 0.03)
    met(t, bruit3(t.x, t.y, t.z, 41, (2.0, 1.2, 2.0)) > 0.62, TB, 1)
    met(t, bruit3(t.x + 7, t.y, t.z + 3, 43, (1.8, 1.0, 1.8)) > 0.66, TO, 1)


def casque(o):
    o.pour("head")
    px = 1.0 / o.D
    B = rond12(5.24, 2.75, 4.44, 0)
    B[:, 1] = [29.9, 29.9, 29.3, 27.9, 27.1, 26.9, 26.9, 26.9, 26.9, 27.1, 27.9, 29.3]

    def housse(t, mur, k):
        desert(t)
        if k == 0:
            met(t, t.v >= t.h - 2, SANG, 1)
            met(t, t.v == t.h - 3, SABLE, 5)
            tirets(t, t.v == t.h - 5, TB, 0)
        if k == 1:                                                                   # sangle des lunettes, tout autour
            m = (t.y > 31.35) & (t.y < 31.95)
            met(t, m, NOIR, 2)
            met(t, m & (t.y > 31.95 - px), NOIR, 4)
            met(t, (t.y <= 31.35) & (t.y > 31.35 - px), TB, 0)
    coque(o, B, [rond12(5.06, 2.70, 4.32, 31.0), rond12(4.62, 2.4, 4.24, 32.25), rond12(3.72, 1.75, 3.15, 33.25), rond12(2.15, 0.95, 1.80, 33.9)], housse, desert, levre="#2b2115")

    def cadre_(t):
        t.aplat(NOIR, i=0)
        met(t, t.v < 1, NOIR, 4)
        met(t, t.v >= t.h - 1, NOIR, 0)
        s = (np.abs(t.u + 0.5 - t.w / 2) < t.w / 2 - 2.2) & (np.abs(t.v + 0.5 - t.h / 2) < t.h / 2 - 2.2)
        met(t, s, AMBRE, 2)
        met(t, s & (t.v < 5), AMBRE, 3)
        met(t, s & (t.v > t.h - 5), AMBRE, 1)
        met(t, s & ((t.u + t.v) % 17 < 3) & (t.v < t.h * 0.7), AMBRE, 4)
    za, zb = -5.28, -6.05
    pose_ = [(3.0, 32.65, za + 0.35), (3.0, 30.75, zb), (-3.0, 30.75, zb), (-3.0, 32.65, za + 0.35)]
    pose_ = [(x, y, z - 0.32) for x, y, z in pose_]
    facette(o, "head", pose_, cadre_)
    cote = [(4.45, 32.45, -4.05), (4.55, 30.85, -4.55), pose_[1], pose_[0]]
    deux(o, "head", cote, cadre_)
    noir = lambda t: t.aplat(NOIR, i=1)
    facette(o, "head", [(3.0, 32.45, -4.35), pose_[0], pose_[3], (-3.0, 32.45, -4.35)], noir)
    facette(o, "head", [pose_[1], (3.0, 30.75, -5.0), (-3.0, 30.75, -5.0), pose_[2]], lambda t: t.aplat(NOIR, i=-1))
    deux(o, "head", [(4.3, 32.3, -3.7), cote[0], cote[3], (3.0, 32.45, -4.35)], noir)
    deux(o, "head", [cote[1], (4.4, 30.85, -4.0), (3.0, 30.75, -5.0), cote[2]], lambda t: t.aplat(NOIR, i=-1))
    a = len(o.f)                                                                     # rails et écouteur
    o.pose((5.05, 29.4, -2.2), (5.42, 30.05, 1.6), lambda t, k: (t.aplat(NOIR, i=0), met(t, (k == "droite") & (t.u % 4 == 1), NOIR, 0), met(t, t.v < 1, NOIR, 3)), "droite devant arriere haut bas", "head")
    o.pose((4.6, 26.1, -1.5), (5.45, 28.7, 1.0), lambda t, k: (t.aplat(COYO, i=-1), met(t, t.v < 1, COYO, 4), met(t, (k == "droite") & (np.abs(t.z + 0.25) < 0.7) & (np.abs(t.y - 27.4) < 0.7), NOIR, 2)), "droite devant arriere haut bas", "head")
    o.double(a)


def cheche(o):
    o.pour("face")
    px = 1.0 / o.D

    def etoffe(t, i=0, k=0):
        fond(t, TERRE, 0, grain=0.05)
        u, v = np.floor(t.s * t.D + 1e-6).astype(int), np.floor(t.y * t.D + 1e-6).astype(int)
        met(t, (u % 5 == 0) & (v % 5 < 3), TERRE, 1)
        met(t, (u % 5 == 2) & (v % 5 == 1), SABLE, 3)
        d = np.mod(t.y - t.s * 0.05, 1.15)
        met(t, d < px, TERRE, 0)
        met(t, (d >= px) & (d < 2 * px), TERRE, 3)
    o.tube([octo(-4.75, 4.75, -4.95, 4.85, 22.9, (1.3,) * 4), octo(-4.95, 4.95, -5.0, 5.0, 24.0, (1.1,) * 4), octo(-4.55, 4.55, -4.66, 4.55, 25.4, (0.7,) * 4), octo(-4.24, 4.24, -4.28, 4.24, 26.85, (0.35,) * 4)], etoffe, "head", bas=uni("#4a2012"))

    def pan(t):
        etoffe(t)
        l = (t.y - 19.9) * 0.45 + 0.25
        met(t, np.abs(t.x + 1.7) > l - px, TERRE, 0)
        t.im[np.abs(t.x + 1.7) > l] = 0
    facette(o, "head", [(-0.2, 23.4, -5.06), (-0.2, 19.9, -5.25), (-3.2, 19.9, -5.25), (-3.2, 23.4, -5.06)], pan)


def veste(o):
    o.pour("chest")
    px = 1.0 / o.D

    def corps(t, i, k):
        desert(t)
        pli(t, SABLE, PLIS_TORSE)
        if i == 0:
            met(t, np.abs(t.x) < px, TB, 0)
        met(t, t.y < 10.95, TB, 0)
    torse(o, corps, lambda t: desert(t, 1))
    o.tube([octo(-3.8, 3.8, -2.95, 3.0, 23.2, (0.9,) * 4), octo(-3.6, 3.6, -2.8, 2.85, 24.5, (0.9,) * 4)], lambda t, i, k: (desert(t, -1), met(t, t.v < 1, SABLE, 5)), "body")

    def manche(t, i, k):
        desert(t)
        pli(t, SABLE, PLIS_BRAS)
        if k == 0:
            fond(t, SABLE, -1)
            met(t, t.v < 1, SABLE, 5)
            met(t, t.v >= t.h - 1, SABLE, 0)
        if i == 2 and k in (1, 2):                                                   # velours d'épaule et bande terre cuite
            cadre(t, -1.15, 1.15, 19.4, 21.8, COYO, 0, "z", TB)
            met(t, (np.abs(t.z) < 0.85) & (np.abs(t.y - 20.6) < 0.42), TERRE, 2)
        if i == 4 and k == 1:
            cadre(t, 4.75, 7.35, 15.4, 18.0, SABLE, -1, "x", TB)
    manches(o, manche, lambda t: desert(t, 1))


def gilet(o):
    """Porte-plaques plein, trois chargeurs apparents, radio, poche à eau et son tuyau."""
    o.pour("vest")
    px = 1.0 / o.D

    def toile(t, i, k):
        fond(t, COYO)
        trame(t, 0.05)
        if i in (0, 1, 7):
            for y in (19.3, 20.5):
                bande(t, y, y + 0.6, COYO, 1, dessous=COYO)
                met(t, (t.y >= y) & (t.y < y + 0.6) & (np.mod(t.x, 1.05) < px), COYO, 0)
        if i in (2, 6):
            for y in (14.0, 15.5, 17.0):
                bande(t, y, y + 0.9, SANG, 1, dessous=COYO)
                met(t, (t.y >= y) & (t.y < y + 0.9) & (np.mod(t.z, 1.1) < px), SANG, 0)
        met(t, (t.y < 12.3 + 2 * px) | (t.y > 22.2 - 2 * px), SANG, 2)
        tirets(t, ligne_y(t, 12.95) | ligne_y(t, 21.55), COYO, 5)
    o.tube([octo(-4.98, 4.98, -3.42, 3.42, y, (0.9,) * 4) for y in (12.3, 22.2)], toile, "body", haut=lambda t: t.aplat(COYO, i=-1), bas=lambda t: t.aplat(COYO, i=-3))
    for s in (1, -1):
        o.pose((s * 2.15, 22.2, -3.2), (s * 3.85, 24.42, 3.2), lambda t, k: (t.aplat(COYO, i=-1), met(t, (t.u < 1) | (t.u >= t.w - 1), COYO, 1), tirets(t, (t.u == 2) | (t.u == t.w - 3), COYO, 5, axe="v"), met(t, (k == "devant") & (np.abs(t.y - 22.8) < 0.25), NOIR, 2)), "devant arriere haut " + ("droite" if s > 0 else "gauche"))
    for x in (-3.02, 0.0, 3.02):
        def poche(t, k, x=x):
            fond(t, COYO, 0)
            h = t.y > 16.6                                                           # le chargeur dépasse
            met(t, h, NOIR, 2 if k != "haut" else 3)
            if k == "bas":
                t.aplat(COYO, i=-2)
            if k == "devant":
                met(t, ~h & ((t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1)), COYO, 1)
                met(t, (t.y <= 16.6) & (t.y > 16.6 - px), COYO, 5)
                met(t, h & ((t.u % 3 == 0) | (t.v < 1)), NOIR, 3)
                met(t, h & ((t.u < 2) | (t.u >= t.w - 2)), COYO, 1)
                c = (np.abs(t.x - x) < 0.25) & (t.y > 14.6)
                met(t, c, SANG, 3)
                met(t, (np.abs(t.x - x) < px) & (np.abs(t.y - 15.0) < px), FER, 3)
        o.pose((x - 1.33, 13.0, -4.65), (x + 1.33, 17.9, -3.4), poche)

    def radio(t, k):
        t.aplat(NOIR)
        met(t, t.v < 1, NOIR, 4)
        if k == "devant":
            met(t, (t.y > 20.8) & (t.y < 21.3) & (np.abs(t.x + 3.2) < 0.4), AMBRE, 2)
            met(t, (t.y < 20.4) & (t.v % 2 == 0) & (np.abs(t.x + 3.2) < 0.4), NOIR, 0)
        met(t, np.abs(t.y - 19.5) < 0.2, SANG, 3)
    o.pose((-3.85, 18.8, -4.2), (-2.55, 21.7, -3.4), radio)
    o.pose((-3.7, 21.7, -4.05), (-3.45, 25.6, -3.80), lambda t, k: t.aplat(NOIR, i=0), "devant arriere droite gauche haut")

    def eau(t, k):                                                                   # poche à eau
        fond(t, COYO, 0 if k != "haut" else 1)
        trame(t, 0.05)
        if k == "arriere":
            met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), COYO, 1)
            met(t, t.v < 1, COYO, 5)
            for y in (14.6, 17.0, 19.4):
                bande(t, y, y + 0.5, SANG, 1, dessous=COYO)
            met(t, np.abs(np.hypot(t.x, t.y - 20.6) - 0.62) < 0.14, NOIR, 3)
            met(t, np.hypot(t.x, t.y - 20.6) < 0.45, NOIR, 2)
    o.pose((-2.6, 13.6, 3.42), (2.6, 21.7, 4.75), eau, "arriere droite gauche haut bas")
    barre(o, "body", (2.35, 21.4, 4.0), (3.0, 24.7, 2.0), 0.42, 0.42, (0.2, 0.6, 1), lambda t, f: t.aplat(NOIR, i=0), bouts=False)
    barre(o, "body", (2.45, 24.45, -3.24), (1.2, 19.4, -3.62), 0.40, 0.36, (0, 0.05, -1), lambda t, f: (t.aplat(NOIR, i=0), met(t, t.k > 0.9, TERRE, 2)), bouts=False)


def bas(o):
    px = 1.0 / o.D
    o.pour("legs")
    ceinture(o, SANG, FER, SABLE)

    def jambe(t, i, k):
        desert(t)
        pli(t, SABLE, PLIS_JAMBE)
        if i == 4:
            m = (np.abs(t.x - 2.1) < 1.2) & (t.y > 9.2) & (t.y < 11.4)
            met(t, m & ((np.abs(t.x - 2.1) > 1.2 - px) | (t.y < 9.2 + px)), TB, 0)
        ecart(t, i, SANG)
    jambes(o, jambe)
    a = len(o.f)

    def etui(t, k):                                                                  # étui de cuisse
        fond(t, SANG, 0 if k != "haut" else 1)
        if k == "droite":
            met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), SANG, 1)
            met(t, t.y > 10.2, NOIR, 2)
            met(t, (t.y > 10.2) & (t.u % 3 == 0), NOIR, 3)
            met(t, np.abs(t.y - 9.0) < 0.2, FER, 1)
    o.pose((4.36, 7.4, -1.1), (5.15, 11.0, 0.9), etui, "droite devant arriere haut bas", "right_leg")
    o.pose((-4.86, 7.6, -1.5), (-4.36, 10.5, 1.5), lambda t, k: (desert(t, 0 if k != "haut" else 1), met(t, (k == "gauche") & ((t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1) | (np.abs(t.y - 9.5) < px / 2)), TB, 0)), "gauche devant arriere haut bas", "left_leg")
    o.pour("knees")

    def coque_(t, cx, cy):
        t.aplat(NOIR, i=1)
        met(t, t.y > cy + 1.50 - px * 1.5, NOIR, 4)
        for x in (-0.55, 0.0, 0.55):
            met(t, (np.abs(t.x - cx - x) < 0.13) & (np.abs(t.y - cy) < 0.6), NOIR, 0)
    genouillere(o, coque_, NOIR, SANG, FER)
    o.pour("feet")

    def daim(t, i, k):
        fond(t, DAIM, grain=0.05)
        lacets(t, i, k, DAIM, SANG)
        if k == 0:
            met(t, t.v < 1, DAIM, 1)
        if k == 2 and i != 0:
            tirets(t, ligne_y(t, 3.4), DAIM, 4)
            met(t, t.y > 4.35, SABLE, 2)
            met(t, ligne_y(t, 4.35), DAIM, 0)
        ecart(t, i, SANG)
    bottes(o, semelle_std(SANG), daim, haut=5.0)


def tenue(D=8):
    o = Tenue(D)
    for f in (casque, cheche, veste, gilet):
        f(o)
        o._note()
    o.pour("hands")

    def dos(t):
        m = (t.y > 12.85) & (t.y < 13.45) & (np.abs(t.z) < 1.6)
        met(t, m, NOIR, 2)
        met(t, m & (t.y > 13.45 - 1 / t.D), NOIR, 4)
        met(t, m & (np.mod(t.z + 2, 1) < 1 / t.D), NOIR, 0)
    gants(o, DAIM, dos)
    o._note()
    bas(o)
    o._note()
    return o
