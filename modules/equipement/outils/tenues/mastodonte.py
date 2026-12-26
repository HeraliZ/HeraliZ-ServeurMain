"""Le Mastodonte (légendaire) : démineur, le plus large de tous. Casque à grand écran bombé, défenses d'ivoire peintes sur la mentonnière, col haut, plastron et épaules énormes, vert très sombre."""
import numpy as np

from patrons import *
from tissus import *

VERT = Rampe("#11160f", "#1d2419", "#2b3526", "#3b4835", "#526049", "#718067", base=3)
VERT2 = Rampe("#0d120d", "#161e15", "#212c1f", "#2f3d2c", "#43553e", base=2)
IVOIRE = Rampe("#8a7a55", "#b8a77c", "#dccda3", "#f2e8c9", base=2)
NOIR = Rampe("#0d0e0e", "#181a19", "#262928", "#393d3b", "#555a57", base=2)
CUIR = Rampe("#24170d", "#3e2917", "#5d3f24", "#7f5a36", "#a27c50", base=2)
OCRE = Rampe("#6b4a17", "#96691f", "#bd8b33", "#d8aa55", base=2)
MAILLE = Rampe("#1c1f1b", "#2b2f29", "#3d423a", "#54594f", "#70766a", base=2)


def boudins(t, ys, r=VERT, i=0):
    """Toile épaisse matelassée : boudins couchés, cousus aux hauteurs ys."""
    px = 1.0 / t.D
    fond(t, r, i, grain=0.035)
    trame(t, 0.05)
    for y in ys:
        met(t, ligne_y(t, y), r, r.base + i - 2)
        met(t, ligne_y(t, y - px), r, r.base + i - 1)
        met(t, ligne_y(t, y + px), r, r.base + i + 1)


def casque(o):
    o.pour("head")
    px = 1.0 / o.D
    B = rond12(5.45, 2.95, 4.66, 0)
    B[:, 1] = [30.4, 30.4, 30.1, 25.3, 25.1, 25.0, 25.0, 25.0, 25.0, 25.1, 25.3, 30.1]

    def coque_(t, mur, k):
        fond(t, VERT, grain=0.04)
        if k == 0:
            met(t, t.v >= t.h - 4, NOIR, 2)
            met(t, t.v == t.h - 4, NOIR, 4)
            if mur == "arriere":                                                     # grille de ventilation
                m = (np.abs(t.x) < 1.7) & (t.y > 27.4) & (t.y < 30.2)
                met(t, m, NOIR, 1)
                met(t, m & (np.mod(t.y, 0.5) < 2 * px), VERT, 3)
                met(t, m & ((np.abs(t.x) > 1.7 - px) | (t.y > 30.2 - px) | (t.y < 27.4 + px)), VERT, 1)
            if mur in ("droite", "gauche"):
                m = np.hypot(t.z - 0.9, t.y - 28.2)
                met(t, m < 1.15, NOIR, 2)
                met(t, (m < 1.15) & (m > 0.95), VERT, 1)
                met(t, (m < 0.8) & (np.mod(t.y, 0.5) < 2 * px), NOIR, 4)
        met(t, (k == 2) & (mur in ("devant", "arriere")) & (np.abs(t.x) < 0.45), VERT, 2)
    coque(o, B, [rond12(5.35, 2.9, 4.60, 31.2), rond12(4.90, 2.5, 4.36, 32.5), rond12(3.95, 1.8, 3.35, 33.6), rond12(2.3, 1.0, 1.95, 34.35)], coque_, lambda t: fond(t, VERT, grain=0.04), levre="#121413")
    # écran bombé : trois pans hauts, monture épaisse ; mentonnière à défenses
    Y0, Y1, V0, V1, XF, ZF, XS, ZS, e = 26.2, 30.95, 26.75, 30.05, 3.35, -6.25, 5.65, -3.3, 0.5

    def cadre_(milieu):
        def f(t):
            fond(t, VERT, -1, grain=0.03)
            s, l = (t.u + 0.5) / t.D, t.lu
            g, d = (0.34, 0.34) if milieu else (0.26, 0.85)
            c = np.minimum(s - g, l - d - s) if milieu else s - g
            dans = lambda m: (t.y > V0 - m) & (t.y < V1 + m) & (s > g - m) & (s < l - d + m) & (c + m + (V1 + m - t.y) > 0.6 + 0.4 * m) & (c + m + (t.y - V0 + m) > 0.6 + 0.4 * m)
            met(t, dans(2 * px), NOIR, 1)
            met(t, dans(2 * px) & (t.y < V0), VERT, 5)
            t.im[dans(0)] = 0
            met(t, t.v < 1, VERT, 5)
            met(t, t.v >= t.h - 1, NOIR, 0)
            for x in ((-2.95, 2.95) if milieu else ()):
                met(t, (np.abs(t.x - x) < px) & (np.abs(t.y - 30.5) < px), FER, 3)
        return f

    def verre(t):
        t.im[..., :3] = hexa("#a9c9b2")
        t.im[..., 3] = 30
        b = (t.y > V1 - 2 * px) | (t.y < V0 + px)
        t.im[b, :3], t.im[b, 3] = hexa("#1c3228"), 110
        k = t.u + t.v
        r = (k > t.h * 0.75) & (k < t.h * 0.75 + 3) & ~b
        t.im[r, :3], t.im[r, 3] = hexa("#f0faf3"), 70
    o.face([(XF, Y1, ZF), (XF, Y0, ZF), (-XF, Y0, ZF), (-XF, Y1, ZF)], cadre_(True), "head")
    o.face([(XF - 0.2, V1 + 0.05, ZF + e), (XF - 0.2, V0 - 0.05, ZF + e), (-XF + 0.2, V0 - 0.05, ZF + e), (-XF + 0.2, V1 + 0.05, ZF + e)], verre, "head", verre=True)
    im = o.face([(XS, Y1 - 0.2, ZS), (XS, Y0, ZS), (XF, Y0, ZF), (XF, Y1, ZF)], cadre_(False), "head").im
    o.f.append(["head", np.array([(-XF, Y1, ZF), (-XF, Y0, ZF), (-XS, Y0, ZS), (-XS, Y1 - 0.2, ZS)], float), im[:, ::-1].copy(), False, None])
    k = e * 0.7
    for s in (1, -1):
        q = [(s * (XS - k), V1, ZS + k), (s * (XS - k), V0, ZS + k), (s * (XF - k), V0, ZF + k), (s * (XF - k), V1, ZF + k)]
        o.face(q if s > 0 else q[::-1], verre, "head", verre=True)
    dessus = lambda t: (fond(t, VERT, 1, grain=0.03), met(t, t.v >= t.h - 1, VERT, 5))
    o.face([(2.9, Y1 + 0.35, -5.1), (XF, Y1, ZF), (-XF, Y1, ZF), (-2.9, Y1 + 0.35, -5.1)], dessus, "head")
    for s in (1, -1):
        q = [(s * 5.3, Y1 + 0.15, -2.7), (s * XS, Y1 - 0.2, ZS), (s * XF, Y1, ZF), (s * 2.9, Y1 + 0.35, -5.1)]
        o.face(q if s > 0 else q[::-1], dessus, "head")
        q = [(s * 5.4, 30.1, -2.9), (s * 5.4, 25.3, -2.9), (s * 4.0, 25.3, -2.9), (s * 4.0, 30.1, -2.9)]
        o.face(q if s > 0 else q[::-1], uni("#151716"), "head")

    def mentonniere(t):
        fond(t, VERT, -1, grain=0.03)
        met(t, t.v < 1, VERT, 5)
        met(t, t.v >= t.h - 2, NOIR, 2)
        x, h = np.abs(t.x), t.y - 24.75                                              # les défenses : larges à la base, elles remontent vers les tempes
        c = 0.30 + (x - 1.1).clip(0) ** 1.6 * 0.115
        l = np.clip(0.60 - (x - 1.1) * 0.12, 0.12, 0.60)
        m = (x > 1.1) & (x < 5.6) & (np.abs(h - c - 0.12) < l) & (h < 1.4)
        met(t, m, IVOIRE, 2)
        met(t, m & (h - c - 0.12 > l - 1.6 * px), IVOIRE, 3)
        met(t, m & (h - c - 0.12 < -l + 1.6 * px), IVOIRE, 0)
        met(t, (x > 0.85) & (x <= 1.1) & (h > 0.1) & (h < 0.95), NOIR, 1)
    J1 = [(XS, Y0, ZS), (XF, Y0, ZF), (-XF, Y0, ZF), (-XS, Y0, ZS)]
    J0 = [(XS - 0.15, 24.75, ZS + 0.1), (XF - 0.1, 24.75, ZF + 0.35), (-XF + 0.1, 24.75, ZF + 0.35), (-XS + 0.15, 24.75, ZS + 0.1)]
    for a in range(3):
        o.face([J1[a], J0[a], J0[a + 1], J1[a + 1]], mentonniere, "head")
    o._note()


def combinaison(o):
    o.pour("chest")
    px = 1.0 / o.D

    def corps(t, i, k):
        boudins(t, (12.6, 14.6, 16.6, 18.6, 20.6, 22.6))
        met(t, t.y < 10.95, VERT, 0)
    torse(o, corps, lambda t: fond(t, VERT))

    def manche(t, i, k):
        boudins(t, (14.9, 16.3, 17.7, 19.1, 20.5, 21.9, 23.3))
        if k == 0:
            t.aplat(NOIR, i=0)
            met(t, t.v < 1, NOIR, 4)
        if i == 2 and k == 1:                                                        # liseré d'ivoire à l'avant-bras
            met(t, np.abs(t.y - 15.6) < 0.14, IVOIRE, 1)
    manches(o, manche, lambda t: fond(t, VERT), ample=0.34)


def plastron(o):
    o.pour("vest")
    px = 1.0 / o.D

    def toile(t, i, k):
        boudins(t, (13.8, 15.4, 17.0, 18.6, 20.2, 21.6), VERT, -1)
        if i in (2, 6):
            for y in (14.2, 17.4):
                bande(t, y, y + 1.1, NOIR, 0, dessous=VERT)
                met(t, (np.abs(t.z) < 0.5) & (np.abs(t.y - y - 0.55) < 0.62), FER, 2)
                met(t, (np.abs(t.z) < 0.25) & (np.abs(t.y - y - 0.55) < 0.3), NOIR, 0)
        met(t, (t.y < 11.9 + 2 * px) | (t.y > 22.6 - 2 * px), NOIR, 2)
    o.tube([octo(-5.35, 5.35, -3.75, 3.75, y, (1.0,) * 4) for y in (11.9, 22.6)], toile, "body", haut=lambda t: t.aplat(VERT, i=-2), bas=lambda t: t.aplat(VERT, i=-3))

    def plaque(t, k):                                                                # plaque de poitrine en deux étages
        fond(t, VERT, 0 if k != "haut" else 1, grain=0.03)
        if k == "devant":
            met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), VERT, 1)
            met(t, t.v < 1, VERT, 5)
            met(t, (t.u == 1) | (t.v == 1), VERT, 4)
            for x in (-3.4, 3.4):
                for y in (18.9, 21.8):
                    met(t, (np.abs(t.x - x) < px) & (np.abs(t.y - y) < px), FER, 3)
                    met(t, (np.abs(t.x - x) < px) & (t.y < y - px) & (t.y > y - 2 * px), VERT, 0)
            d, l = np.full(t.i.shape, 9.0), np.zeros(t.i.shape)                       # deux grandes défenses, reconnues de loin
            for n in np.linspace(0, 1, 40):
                r = np.hypot(np.abs(t.x) - (0.75 + 2.35 * n), t.y - (18.95 + 2.75 * n ** 1.9))
                e = 0.58 - 0.50 * n
                p = r - e < d - l
                d, l = np.where(p, r, d), np.where(p, e, l)
            met(t, d < l + 1.6 * px, NOIR, 1)
            met(t, d < l, IVOIRE, 2)
            met(t, (d < l) & np.roll(d >= l, 1, 0), IVOIRE, 3)
            met(t, (d < l) & np.roll(d >= l, -1, 0), IVOIRE, 0)
        if k == "bas":
            t.aplat(VERT, i=-2)
    o.pose((-4.05, 18.35, -4.75), (4.05, 22.35, -3.7), plaque)
    for x in (-3.25, -1.08, 1.08, 3.25):                                             # quatre grosses poches
        def poche(t, k, x=x):
            fond(t, VERT2, 0 if k != "haut" else 1)
            if k == "devant":
                met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), VERT2, 1)
                met(t, t.y > 16.3, VERT2, 3)
                met(t, t.v < 1, VERT2, 4)
                met(t, (t.y > 16.3) & (t.y < 16.3 + px), VERT2, 0)
                met(t, (np.abs(t.x - x) < 0.25) & (t.y > 15.3), CUIR, 3)
                met(t, (np.abs(t.x - x) < px) & (np.abs(t.y - 15.65) < px), FER, 3)
        o.pose((x - 1.0, 13.0, -5.05), (x + 1.0, 17.75, -3.7), poche)

    def bavette(t, k):
        boudins(t, (8.9, 10.1, 11.3), VERT, 0)
        met(t, (t.u < 2) | (t.u >= t.w - 2) | (t.v >= t.h - 2), NOIR, 2)
    o.pose((-2.75, 7.8, -3.85), (2.75, 12.3, -2.95), bavette)

    def gorge(t, i, k):                                                              # grand col, plus haut derrière
        fond(t, VERT, 0 if k else -1, grain=0.03)
        trame(t, 0.05)
        met(t, t.v >= t.h - 1, NOIR, 1)
        if k == 1:
            met(t, t.v < 2, NOIR, 3)
            tirets(t, t.v == 5, VERT, 5)
    C = [octo(-5.0, 5.0, -3.9, 4.0, 22.6, (1.1,) * 4), octo(-6.0, 6.0, -5.0, 5.3, 24.1, (1.6,) * 4), octo(-6.35, 6.35, -5.55, 5.9, 25.6, (1.8,) * 4)]
    C = [np.array(c, float) for c in C]
    C[2][:, 1] += np.interp(C[2][:, 2], [-5.5, 0, 5.9], [-1.0, 0, 0.9])               # devant plus bas que derrière : le menton passe
    I = np.array(octo(-5.75, 5.75, -4.95, 5.3, 0, (1.6,) * 4), float)
    I[:, 1] = C[2][:, 1]
    o.tube(C, gorge, "body")
    for i in range(8):
        j = (i + 1) % 8
        facette(o, "body", [I[j], C[2][j], C[2][i], I[i]], lambda t: t.aplat(NOIR, i=1))
        facette(o, "body", [C[1][i] * (0.9, 1, 0.9), C[1][j] * (0.9, 1, 0.9), I[j], I[i]][::-1], uni("#141a13"))

    def enorme(t, i, k):
        boudins(t, (20.9, 22.3, 23.7), VERT, 0)
        met(t, t.y < 19.6, NOIR, 2)
        met(t, (t.y >= 19.6) & (t.y < 19.6 + 2 * px), IVOIRE, 1)
        met(t, (k == 2) & (t.v < 1), VERT, 5)
    epaules(o, enorme, large=9.55, prof=3.35, y0=18.9, y1=25.45, r="#121412", sangle=None)

    def dos(t, k):                                                                   # plaque dorsale articulée, bloc de ventilation
        fond(t, VERT, 0 if k != "haut" else 1, grain=0.03)
        if k == "arriere":
            for y in (15.2, 17.2, 19.2):
                met(t, ligne_y(t, y), VERT, 0)
                met(t, ligne_y(t, y - px), VERT, 5)
            met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), VERT, 1)
            met(t, t.v < 1, VERT, 5)
    o.pose((-2.9, 13.2, 3.75), (2.9, 21.4, 4.7), dos, "arriere droite gauche haut bas")

    def bloc(t, k):
        t.aplat(NOIR, i=0 if k != "haut" else 2)
        if k == "arriere":
            met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v < 1), NOIR, 4)
            met(t, (t.u > 3) & (t.u < t.w - 4) & (t.v > 3) & (t.v < t.h - 6) & (t.v % 3 == 0), NOIR, 0)
            met(t, (t.v >= t.h - 4) & (t.v < t.h - 2) & (t.u > 3) & (t.u < 7), OCRE, 3)
    o.pose((-1.75, 18.0, 4.7), (1.75, 21.1, 5.65), bloc, "arriere droite gauche haut bas")
    barre(o, "body", (1.2, 21.0, 5.1), (1.9, 24.6, 5.3), 0.55, 0.5, (0, 0, 1), lambda t, f: (t.aplat(NOIR, i=0), met(t, t.v % 3 == 0, NOIR, 3)), bouts=False)


def bas(o):
    px = 1.0 / o.D
    o.pour("legs")
    ceinture(o, NOIR, FER)

    def jambe(t, i, k):
        boudins(t, (5.6, 7.0, 8.4, 9.8, 11.2))
        ecart(t, i, NOIR)
    jambes(o, jambe)
    a = len(o.f)

    def cuisse(t, k):                                                                # plaques de cuisse, devant et côté
        fond(t, VERT, 0 if k != "haut" else 1, grain=0.03)
        if k in ("devant", "droite"):
            met(t, (t.u < 1) | (t.u >= t.w - 1) | (t.v >= t.h - 1), VERT, 1)
            met(t, t.v < 1, VERT, 5)
            met(t, np.abs(t.y - 10.2) < px, VERT, 1)
    o.pose((0.55, 8.75, -3.05), (3.95, 11.7, -2.42), cuisse, "devant droite gauche haut bas", "right_leg")
    o.pose((4.40, 7.9, -1.75), (5.15, 11.5, 1.75), cuisse, "droite devant arriere haut bas", "right_leg")
    o.double(a)
    o.pour("knees")

    def coque_(t, cx, cy):
        t.aplat(VERT, i=0)
        met(t, t.y > cy + 1.50 - px * 1.5, VERT, 5)
        for d in (0.0, 0.5):                                                         # deux chevrons d'ivoire
            met(t, (np.abs((t.y - cy + 0.4 - d) - np.abs(t.x - cx) * 0.6) < px * 0.9) & (np.abs(t.x - cx) < 0.9), IVOIRE, 1)
    genouillere(o, coque_, VERT, NOIR, FER)
    o.pour("feet")

    def cuir(t, i, k):
        t.aplat(NOIR, i=0)
        lacets(t, i, k, NOIR, CUIR, haut=2.8)
        if k == 0:
            met(t, t.v < 1, NOIR, 4)
        ecart(t, i, NOIR)
    bottes(o, semelle_std(NOIR), cuir, haut=5.0, bout=-3.4)

    def tibia(t):
        fond(t, VERT, 0, grain=0.03)
        met(t, t.v < 1, VERT, 5)
        met(t, (t.v >= t.h - 1) | (t.u < 1) | (t.u >= t.w - 1), VERT, 1)
        met(t, np.abs(t.v - t.h // 2) < 1, VERT, 1)
    genou_a(o, -2.42, -3.1, 2.75, 5.2, 0.45, 4.0, tibia, VERT)


def tenue(D=8):
    o = Tenue(D)
    casque(o)
    cagoule(o, MAILLE)
    for f in (combinaison, plastron):
        f(o)
        o._note()
    o.pour("hands")

    def dos(t):
        m = (t.y > 12.55) & (t.y < 13.5) & (np.abs(t.z) < 1.7)
        met(t, m, VERT, 3)
        met(t, m & (t.y > 13.5 - 1 / t.D), VERT, 5)
        met(t, m & (np.mod(t.z + 2, 1) < 1 / t.D), VERT, 1)
    gants(o, NOIR, dos)
    o._note()
    bas(o)
    o._note()
    return o
