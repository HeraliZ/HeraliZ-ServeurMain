"""Le Gardien (peu commun) : agent de sécurité de nuit. Casquette à visière vernie et liserés d'argent, chemise bleu clair, gilet marine à bandes claires, ceinturon garni."""
import numpy as np

from patrons import *
from tissus import *

CIEL = Rampe("#2c4560", "#46648a", "#6385ab", "#80a2c6", "#9fbdda", "#c3d8ea", base=3)
MARINE = Rampe("#0a0f1c", "#131b30", "#1d2944", "#2a3959", "#3f5077", "#5c7099", base=3)
NOIR = Rampe("#0d0d0f", "#18191c", "#25272b", "#373a40", "#565b63", "#8b929b", base=2)
CLAIR = Rampe("#7f888f", "#a8b1b7", "#ccd4d8", "#e9eef0", base=2)
ARGENT = Rampe("#4c5359", "#7d868d", "#aeb7bd", "#dde3e6", base=2)
JAUNE = Rampe("#8a6d12", "#c9a41f", "#efd04a", base=1)


def casquette(o):
    o.pour("head")
    px = 1.0 / o.D

    def bandeau(t, i, k):
        t.aplat(MARINE, i=-1)                                                        # bandeau uni, deux liserés d'argent
        trame(t, 0.10)
        for y in (30.25, 30.95):
            met(t, ligne_y(t, y), ARGENT, 2)
        met(t, t.v < 1, MARINE, 0)
        met(t, t.v >= t.h - 1, NOIR, 0)

    def plateau(t, i, k):
        fond(t, MARINE, 0 if k else -1)
        trame(t)
        met(t, (t.v < 1) & (k == 0), MARINE, 4)
        if k == 0:
            pli(t, MARINE, [(1.2, 32.1, 4.6, 31.5, 0.2), (5.0, 31.6, 8.6, 32.2, 0.2)])
    o.tube([rond12(4.55, 2.6, 4.30, 29.75), rond12(4.62, 2.6, 4.34, 31.1)], bandeau, "head", doux=True)
    H = [rond12(4.64, 2.6, 4.36, 31.1), rond12(5.75, 3.0, 4.95, 32.35, 0.0), rond12(5.35, 2.8, 4.65, 32.85)]
    H[1][:, 1] += np.clip(-H[1][:, 2], 0, 9) * 0.16                                  # le devant remonte
    H[2][:, 1] += np.clip(-H[2][:, 2], 0, 9) * 0.16

    def dessus(t):
        fond(t, MARINE)
        trame(t)
    o.tube(H, plateau, "head", doux=True)
    r = H[2]
    for a, b, c, d in ((0, 1, 2, 11), (11, 2, 3, 10), (10, 3, 4, 9), (9, 4, 5, 8), (8, 5, 6, 7)):
        facette(o, "head", [r[c], r[b], r[a], r[d]], dessus)

    def visiere(t):                                                                  # vernie : un éclat net en biais
        t.aplat(NOIR, i=-1)
        met(t, t.v >= t.h - 1, NOIR, 4)
        met(t, t.v < 1, NOIR, 0)
        met(t, (t.v > 2) & (t.v < 5) & (np.abs(t.x) < 2.3), NOIR, 4)
        met(t, (t.v == 3) & (np.abs(t.x) < 1.6), NOIR, 5)
    V0 = [(4.45, 29.95, -2.9), (4.0, 29.95, -4.15), (2.6, 29.95, -4.6), (-2.6, 29.95, -4.6), (-4.0, 29.95, -4.15), (-4.45, 29.95, -2.9)]
    V1 = [(4.75, 29.6, -3.6), (4.2, 29.2, -5.6), (2.3, 29.05, -6.5), (-2.3, 29.05, -6.5), (-4.2, 29.2, -5.6), (-4.75, 29.6, -3.6)]
    for a in range(5):
        facette(o, "head", [V0[a], V1[a], V1[a + 1], V0[a + 1]], visiere)

    def insigne(t):                                                                  # écu d'argent, sans texte, couché sur le devant de la casquette
        t.aplat(ARGENT)
        h = 33.0 - t.y
        l = 0.72 - np.clip(h - 0.85, 0, 2) * 0.80
        met(t, np.abs(t.x) > l - px, ARGENT, 0)
        met(t, h < px, ARGENT, 3)
        met(t, (np.abs(t.x) < 0.30) & (np.abs(h - 0.62) < 0.30), MARINE, 4)
        t.im[np.abs(t.x) > l] = 0
    z = lambda y: -4.73 - (y - 31.1) * 0.511
    facette(o, "head", [(0.75, 33.0, z(33.0)), (0.75, 31.4, z(31.4)), (-0.75, 31.4, z(31.4)), (-0.75, 33.0, z(33.0))], insigne)


def cache_col(o):
    """Tour de cou noir remonté sur le nez."""
    o.pour("face")

    def maille(t, i, k):
        t.aplat(NOIR, i=0)
        met(t, np.floor(t.s * t.D + 1e-6).astype(int) % 4 == 0, NOIR, 1)
        pli(t, NOIR, [(0.5, 25.6, 8, 25.4, 0.5), (1.0, 24.7, 7.4, 24.6, 0.3), (8.8, 25.4, 16.6, 25.2, 0.3), (17.4, 24.9, 25, 24.9, 0.4), (25.6, 25.2, 33.4, 25.5, 0.3)])
        if k == 1:
            met(t, t.v < 2, NOIR, 3)
    o.tube([octo(-4.40, 4.40, -4.40, 4.40, 23.7, (0.7,) * 4), octo(-4.32, 4.32, -4.36, 4.32, 25.2, (0.45,) * 4), octo(-4.18, 4.18, -4.20, 4.18, 26.9, (0.25,) * 4)], maille, "head")


def chemise(o):
    o.pour("chest")
    px = 1.0 / o.D

    def corps(t, i, k):
        fond(t, CIEL)
        pli(t, CIEL, PLIS_TORSE)
        if i == 0:                                                                   # cravate marine
            c = np.abs(t.x) < np.where(t.y > 22.4, 0.42, 0.40 + (22.4 - t.y) * 0.035)
            met(t, c, MARINE, 2)
            met(t, c & (t.x > 0.05) & (t.x < 0.05 + px), MARINE, 4)
            met(t, (np.abs(t.x + 0.75) < px / 2), CIEL, 1)
        if i == 4:
            met(t, ligne_y(t, 21.4), CIEL, 1)
        met(t, t.y < 10.95, CIEL, 1)
    torse(o, corps, lambda t: fond(t, CIEL, 1))

    def col(t, i, k):
        fond(t, CIEL, 1)
        met(t, t.v >= t.h - 1, CIEL, 1)
        if i == 0:
            t.im[np.abs(t.x) < (t.y - 22.5) * 0.55] = 0
    o.tube([octo(-4.1, 4.1, -2.95, 3.0, 22.8, (0.8,) * 4), octo(-3.75, 3.75, -2.8, 2.85, 24.3, (0.8,) * 4)], col, "body")

    def manche(t, i, k):
        fond(t, CIEL)
        pli(t, CIEL, PLIS_BRAS)
        if k == 0:
            t.aplat(CIEL, i=-1)
            met(t, t.v < 1, CIEL, 4)
            met(t, t.v >= t.h - 1, CIEL, 0)
            met(t, (i == 2) & (np.abs(t.z) < px) & (np.abs(t.y - 13.2) < px), ARGENT, 3)
        if k == 3:                                                                   # patte d'épaule marine à deux galons
            met(t, np.abs(t.z) < 1.1, MARINE, 3)
            met(t, (np.abs(t.z) < 1.1) & ((np.abs(t.y - 23.1) < px) | (np.abs(t.y - 23.55) < px)), CLAIR, 2)
        if i == 2 and k in (1, 2):                                                   # écusson : écu marine bordé de clair
            h = 21.9 - t.y
            l = 0.95 - np.clip(h - 1.1, 0, 3) * 0.80
            e = (h > 0) & (np.abs(t.z) < l)
            met(t, e, CLAIR, 2)
            met(t, (h > px * 1.5) & (np.abs(t.z) < l - px * 1.6), MARINE, 3)
            met(t, (np.abs(h - 0.75) < 0.16) & (np.abs(t.z) < 0.5), CLAIR, 3)
    manches(o, manche, lambda t: fond(t, CIEL, 1))


def gilet(o):
    o.pour("vest")
    px = 1.0 / o.D

    def tissu(t, i, k):
        fond(t, MARINE)
        trame(t, 0.06)
        for y in (13.9, 18.4):                                                       # deux bandes claires qui font le tour
            m = (t.y >= y) & (t.y < y + 1.0)
            met(t, m, CLAIR, 2)
            met(t, m & (t.y >= y + 1.0 - px), CLAIR, 3)
            met(t, m & (t.y < y + px), CLAIR, 0)
            met(t, m & ((t.u + t.v) % 4 == 0), CLAIR, 1)
            met(t, (t.y < y) & (t.y >= y - px), MARINE, 0)
        if i in (2, 6):                                                              # sangles de côté
            for y in (15.8, 17.0):
                bande(t, y, y + 0.7, NOIR, 0, dessous=MARINE)
        if i == 4:
            cadre(t, -2.6, 2.6, 19.9, 21.5, MARINE, 1, "x", MARINE)
        met(t, (t.y < 12.35 + 2 * px) | (t.y > 22.1 - 2 * px), NOIR, 1)
    o.tube([octo(-4.96, 4.96, -3.36, 3.36, y, (0.9,) * 4) for y in (12.35, 22.1)], tissu, "body", haut=lambda t: t.aplat(MARINE, i=-1), bas=lambda t: t.aplat(MARINE, i=-3))
    for s in (1, -1):
        def bretelle(t, k, s=s):
            t.aplat(MARINE, i=0)
            tirets(t, np.abs(np.abs(t.x - s * 2.95) - 0.55) < px / 2, MARINE, 5, axe="v")
            if k == "devant":
                bande(t, 22.6, 23.0, NOIR, 0)
        o.pose((s * 2.15, 22.1, -3.14), (s * 3.75, 24.40, 3.14), bretelle, "devant arriere haut " + ("droite" if s > 0 else "gauche"))

    def radio(t, k):
        t.aplat(NOIR)
        met(t, t.v < 1, NOIR, 4)
        if k == "devant":
            met(t, (t.y > 20.9) & (t.y < 21.3) & (np.abs(t.x + 3.1) < 0.36), JAUNE, 1)
            met(t, (t.y < 20.6) & (t.v % 2 == 0) & (np.abs(t.x + 3.1) < 0.36), NOIR, 0)
    o.pose((-3.70, 19.55, -4.05), (-2.50, 21.7, -3.34), radio)
    o.pose((-3.60, 21.7, -3.95), (-3.35, 24.2, -3.70), lambda t, k: t.aplat(NOIR, i=0), "devant arriere droite gauche haut")

    def lampe(t, k):
        t.aplat(NOIR)
        met(t, t.y > 17.4, NOIR, 3)
        met(t, t.v < 1, JAUNE, 2)
        if k == "haut":
            t.aplat(JAUNE, i=1)
    o.pose((2.65, 15.1, -4.0), (3.45, 18.2, -3.34), lampe)
    q = (np.array([1.1, 19.55, -3.44]), np.array([3.2, 21.6, -3.44]))                # plaque de poitrine : écu d'argent

    def plaque(t):
        h, x = 21.6 - t.y, t.x - 2.15
        l = 0.85 - np.clip(h - 1.0, 0, 3) * 0.72
        t.aplat(ARGENT)
        met(t, np.abs(x) > l - px, ARGENT, 0)
        met(t, (h < px), ARGENT, 3)
        met(t, np.hypot(x, h - 0.75) < 0.36, MARINE, 3)
        met(t, np.hypot(x, h - 0.75) < 0.18, ARGENT, 3)
        t.im[(np.abs(x) > l)] = 0
    facette(o, "body", [(q[1][0], q[1][1], q[0][2]), (q[1][0], q[0][1], q[0][2]), (q[0][0], q[0][1], q[0][2]), (q[0][0], q[1][1], q[0][2])], plaque)


def bas(o):
    px = 1.0 / o.D
    o.pour("legs")
    ceinture(o, NOIR, ARGENT, y1=12.15)

    def etui(t, k):                                                                  # holster à droite, menottier et chargeurs à gauche
        t.aplat(NOIR, i=0)
        met(t, t.v < 1, NOIR, 4)
        met(t, (t.y > 11.0) & (t.y < 11.25), NOIR, 0)
        met(t, (t.u == t.w // 2) & (np.abs(t.y - 11.6) < px), ARGENT, 3)
    o.pose((4.62, 8.9, -1.0), (5.35, 12.08, 0.9), etui, "droite devant arriere haut bas")
    for z in (-1.5, 0.35):
        o.pose((-5.25, 10.6, z), (-4.62, 12.12, z + 1.35), etui, "gauche devant arriere haut bas")

    def jambe(t, i, k):
        fond(t, MARINE)
        pli(t, MARINE, PLIS_JAMBE)
        if i == 0:                                                                   # pli repassé, poche
            met(t, np.abs(t.x - 2.1) < px / 2, MARINE, 4)
            met(t, (np.abs((t.x - 3.6) - (t.y - 10.6) * 0.45) < px / 1.6) & (t.y > 10.6), MARINE, 1)
        if i == 2:                                                                   # passepoil bleu clair
            met(t, np.abs(t.z) < 0.20, CIEL, 3)
            met(t, np.abs(t.z - 0.20) < px / 2, CIEL, 1)
        if i == 4:
            cadre(t, 0.9, 3.3, 9.2, 11.2, MARINE, 0, "x", MARINE)
        ecart(t, i, NOIR)
    jambes(o, jambe)
    o.pour("knees")

    def coque(t, cx, cy):
        t.aplat(NOIR, i=1)
        met(t, t.y > cy + 1.50 - px * 1.5, NOIR, 4)
        for d in (0.0, 0.45):
            met(t, np.abs((t.y - cy + 0.35 + d) - np.abs(t.x - cx) * 0.55) < px * 0.6, NOIR, 0)
    genouillere(o, coque, NOIR, NOIR, ARGENT)
    o.pour("feet")

    def cuir(t, i, k):                                                               # cuir ciré : reflets nets
        t.aplat(NOIR, i=0)
        lacets(t, i, k, NOIR, NOIR)
        met(t, (k == 2) & (i in (1, 3)) & (t.u == t.w // 2), NOIR, 4)
        if k == 1 and i == 0:
            met(t, (np.abs(t.x - 2.05) < 1.6) & (t.v == t.h - 2), NOIR, 5)
        if k == 0:
            met(t, t.v < 1, NOIR, 4)
        if k == 2 and i != 0:
            tirets(t, ligne_y(t, 3.3), NOIR, 3)
        met(t, (k == 2) & (t.v < 2), NOIR, 1)
        ecart(t, i, NOIR)
    bottes(o, semelle_std(NOIR), cuir, haut=4.9)


def tenue(D=8):
    o = Tenue(D)
    for f in (casquette, cache_col, chemise, gilet):
        f(o)
        o._note()
    o.pour("hands")
    gants(o, NOIR, lambda t: met(t, (t.y > 13.0) & (t.y < 13.4) & (np.abs(t.z) < 1.4), NOIR, 3))
    o._note()
    bas(o)
    o._note()
    return o
