"""Symboles de « Les Portes de l'Olympe » en volume (Blender) : cinq pierres taillées, calice, bague, sablier, couronne,
Zeus (tête et corps entier, deux poses), quatre orbes. Images détourées de 512 px (Zeus en pied : 512 x 1024).

    python symboles_olympe.py DOSSIER [nom...]
"""
import math
import sys

import numpy as np

import atelier3d as a3

OR = dict(rug=0.18, coul=0xFFBE3A)


def poly(n, r=1.0, dec=0.0, ex=1.0, ey=1.0):
    return [(r * ex * math.cos(math.radians(dec + 360 * i / n)), r * ey * math.sin(math.radians(dec + 360 * i / n))) for i in range(n)]


def eclats(z=-1.25, n=13, r=0.62, force=9.0, graine=2, ech=1.0, c=(0, 0)):
    """Petites lumières derrière la pierre : elles se cassent dans les facettes et la font briller."""
    q = np.random.RandomState(graine)
    m = a3.lumineux(0xFFFFFF, force)
    for i in range(n):
        a = 2 * math.pi * i / n + q.uniform(-0.2, 0.2)
        d = r * (1.0 if i % 2 else 0.55) * ech
        a3.cache_camera(a3.boule((c[0] + d * math.cos(a), c[1] + d * math.sin(a), z + q.uniform(-0.1, 0.1)), q.uniform(0.05, 0.12) * ech, m, 16, 10))
    a3.cache_camera(a3.boule((c[0], c[1] - 0.45 * ech, z - 0.25), 0.34 * ech, a3.lumineux(0xFFFFFF, 1.4), 16, 10))


def pierre(coul, contour, graine=2, lum=0.07, **k):
    a3.neuf(1.0, 384, 40, 0.75)
    m = a3.matiere(coul, 0.015, verre=0.96, ior=1.78, verni=1.0, lum=lum, brillant=0.9)
    eclats(graine=graine)
    k.setdefault("culasse", 0.72)
    a3.gemme(contour, m, **k)
    a3.studio(95, 70, bas=26)
    a3.lampe((-1.5, 2.4, 3.2), 70, (1, 1, 1), 0.6)


def bleu():
    pierre(0x2F7BFF, poly(12, 0.86, 15), table=0.52)


def vert():
    c = 0.30
    w, h = 0.70, 0.84
    pierre(0x12D45A, [(w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c), (-w + c, -h), (w - c, -h)], decale=False, table=0.58, milieu=0.80)


def jaune():
    p = []
    for k in range(3):
        a = 90 + 120 * k
        for d in (-13, 0, 13):
            p.append((1.0 * math.cos(math.radians(a + d)) * (1.0 if d == 0 else 0.93), 1.0 * math.sin(math.radians(a + d)) * (1.0 if d == 0 else 0.93) - 0.18))
        p.append((0.60 * math.cos(math.radians(a + 60)), 0.60 * math.sin(math.radians(a + 60)) - 0.18))
    pierre(0xFFB400, p, table=0.50)


def violet():
    pierre(0xA03CFF, poly(6, 0.92, 0, 1, 0.98), table=0.55, milieu=0.79)


def coeur():
    p = []
    for i in range(20):
        t = 2 * math.pi * i / 20 + 0.0001
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        p.append((-x / 18.2, y / 18.2 + 0.10))
    pierre(0xFF2038, p, table=0.56)


def calice():
    a3.neuf(1.0, 384, 32, 0.8)
    o = a3.or_(**OR)
    a3.tour([(0, -0.93), (0.52, -0.93), (0.55, -0.90), (0.55, -0.86), (0.47, -0.80), (0.24, -0.72), (0.12, -0.60), (0.09, -0.46), (0.17, -0.40), (0.17, -0.34), (0.09, -0.28),
             (0.13, -0.20), (0.36, -0.10), (0.54, 0.10), (0.62, 0.36), (0.645, 0.66), (0.68, 0.72), (0.68, 0.77), (0.63, 0.79), (0.59, 0.76), (0.57, 0.40), (0.0, 0.36)], o)
    a3.tour([(0, 0.62), (0.58, 0.62)], a3.matiere(0x8E0A1E, 0.05, verni=1, lum=0.2))
    for y, r in ((0.50, 0.655), (-0.02, 0.50)):
        a3.tour([(r - 0.03, y - 0.025), (r + 0.012, y - 0.012), (r + 0.012, y + 0.012), (r - 0.03, y + 0.025)], o)
    for x, c in ((-0.40, 0x2F7BFF), (0.0, 0xFF1F3A), (0.40, 0x18D860)):
        z = math.sqrt(0.60 ** 2 - x * x)
        a3.boule((x, 0.22, z * 0.99), 0.115, a3.matiere(c, 0.03, verni=1, lum=0.45, brillant=1), ech=(1, 1.12, 0.6), rot=(0, math.degrees(math.asin(x / 0.6)), 0))
        a3.tore(0.125, 0.024, o, 40, 12, loc=(x, 0.22, z * 1.0), rot=(0, math.degrees(math.asin(x / 0.6)), 0), ech=(1, 1.12, 1))
    a3.studio(80, 60, (1, 0.9, 0.7))
    a3.penche(14)


def bague():
    a3.neuf(1.0, 384, 32, 0.8)
    o = a3.or_(**OR)
    a3.tore(0.56, 0.105, o, 128, 28, 1.5, loc=(0, -0.36, 0))
    a3.tore(0.56, 0.03, o, 128, 12, 6.2, loc=(0, -0.36, 0))
    # chaton et griffes
    a3.tour([(0.0, 0.16), (0.16, 0.16), (0.24, 0.24), (0.36, 0.40), (0.33, 0.42), (0.0, 0.36)], o)
    m = a3.matiere(0x2A86FF, 0.02, verre=0.9, ior=1.65, verni=1, lum=0.3)
    p = poly(10, 0.47, 18, 1, 0.80)
    a3.gemme(p, m, table=0.55, loc=(0, 0.56, 0.10), couronne=0.2, culasse=0.35)
    eclats(-0.7, 9, 0.3, 8.0, 4, 0.55, (0, 0.55))
    for q in (35, 145, 215, 325):
        x, y = 0.45 * math.cos(math.radians(q)), 0.37 * math.sin(math.radians(q))
        a3.tube([(x * 0.6, 0.34, 0.0), (x * 1.05, 0.56 + y * 0.9, 0.05), (x * 0.92, 0.56 + y * 0.95, 0.22)], [0.045, 0.05, 0.045], o)
        a3.boule((x * 0.92, 0.56 + y * 0.95, 0.23), 0.055, o)
    a3.studio(90, 60, (1, 0.9, 0.7))


def sablier():
    a3.neuf(1.0, 384, 32, 0.8)
    o = a3.or_(**OR)
    for s in (-1, 1):
        a3.tour([(0, s * 0.74), (0.60, s * 0.74), (0.64, s * 0.77), (0.64, s * 0.82), (0.60, s * 0.85), (0.54, s * 0.87), (0.54, s * 0.92), (0.50, s * 0.94), (0, s * 0.94)], o)
    for x, z in ((-0.52, 0.12), (0.52, 0.12), (-0.40, -0.35), (0.40, -0.35)):
        a3.tour([(0.045, -0.75), (0.045, -0.30), (0.075, -0.24), (0.04, -0.16), (0.075, 0.0), (0.04, 0.16), (0.075, 0.24), (0.045, 0.30), (0.045, 0.75)], o, 24, loc=(x, 0, z))
    v = a3.matiere(0xE8F4FF, 0.0, verre=1.0, ior=1.06, verni=1, brillant=1)
    pr = [(0.40, -0.74), (0.42, -0.60), (0.38, -0.38), (0.22, -0.18), (0.055, -0.03), (0.055, 0.03), (0.22, 0.18), (0.38, 0.38), (0.42, 0.60), (0.40, 0.74)]
    a3.tour(pr, v)
    sable = a3.matiere(0xFFC96A, 0.6, bosses=0.6, bosses_f=60, lum=0.35)
    a3.tour([(0, 0.40), (0.33, 0.44), (0.345, 0.38), (0.20, 0.17), (0.035, 0.0), (0, 0.0)], sable)
    a3.tour([(0, -0.24), (0.10, -0.34), (0.30, -0.52), (0.38, -0.60), (0.385, -0.73), (0, -0.73)], sable)
    a3.tour([(0.02, 0.05), (0.02, -0.5)], sable, 12)
    a3.studio(90, 60, (1, 0.9, 0.7))
    a3.penche(9)


def couronne():
    a3.neuf(1.0, 384, 32, 0.8)
    o = a3.or_(**OR)
    # bandeau cintré et cinq pointes : la feuille est enroulée autour d'un cylindre
    R, n = 0.80, 181
    v, f = [], []
    pts = 5
    for i in range(n):
        u = i / (n - 1)
        a = math.radians(-172 + 344 * u)
        k = ((u * 344 - 172) / 36.0) % 1.0
        # au milieu de la face : une grande pointe
        t = abs(((u * 344 - 172) / 36.0 + 0.5) % 1.0 - 0.5) * 2
        h = 0.62 - 0.62 * t ** 0.85
        for (r, y) in ((R, -0.50), (R, 0.02), (R * 1.03, 0.02 + h * 0.5), (R * 1.10, 0.02 + h)):
            v.append((r * math.sin(a), y, r * math.cos(a) * 0.62))
    for i in range(n - 1):
        for q in range(3):
            f.append((i * 4 + q, (i + 1) * 4 + q, (i + 1) * 4 + q + 1, i * 4 + q + 1))
    ob = a3.pose(a3.maille(v, f), o, lisse=True)
    s = ob.modifiers.new("e", "SOLIDIFY")
    s.thickness = 0.05
    b = ob.modifiers.new("b", "BEVEL")
    b.width = 0.012
    b.segments = 2
    for y, r in ((-0.52, 0.055), (-0.10, 0.04)):
        a3.tube([(R * 1.01 * math.sin(math.radians(q)), y, R * 0.63 * math.cos(math.radians(q))) for q in range(-180, 181, 12)], r, o, 12, 3)
    for k in range(-2, 3):
        q = math.radians(36 * k)
        r = R * 1.10
        a3.boule((r * math.sin(q), 0.02 + 0.62 + 0.07, r * 0.62 * math.cos(q)), 0.105, a3.matiere(0xFFF6EC, 0.08, verni=1, brillant=1, lum=0.12))
    for k, c in ((-1.5, 0x2F7BFF), (-0.75, 0x18D860), (0, 0xFF1F3A), (0.75, 0x18D860), (1.5, 0x2F7BFF)):
        q = math.radians(36 * k)
        z = R * 0.63 * math.cos(q)
        e = 0.15 if k == 0 else 0.105
        a3.boule((R * 1.01 * math.sin(q), -0.31, z), e, a3.matiere(c, 0.03, verni=1, lum=0.5, brillant=1), ech=(1, 1, 0.55), rot=(0, 36 * k, 0))
        a3.tore(e * 1.08, 0.022, o, 40, 12, loc=(R * 1.01 * math.sin(q), -0.31, z), rot=(0, 36 * k, 0))
    a3.tour([(0, -0.35), (R * 0.93, -0.35)], a3.matiere(0x7A0E1E, 0.8), 64, ech=(1, 1, 0.62))
    a3.studio(90, 60, (1, 0.9, 0.7))
    a3.penche(10)


# ====================================================================== Zeus
PEAU, BLANC, TOGE = 0xD79A6C, 0xF2F4F8, 0xF3EFE4


def tete_zeus(p, bouche=0.0):
    """Visage de Zeus : front large, nez droit, barbe et chevelure en grandes mèches."""
    t = p.boule((0, 0.28, -0.04), (0.41, 0.45, 0.45), PEAU)
    t = p.plus(t, p.boule((0, -0.18, 0.10), (0.29, 0.26, 0.28), PEAU), 0.13)
    t = p.plus(t, p.gelule((0.22, 0.02, 0.24), (0.30, 0.05, 0.10), 0.09, 0.08, PEAU, True), 0.07)
    t = p.plus(t, p.gelule((0.05, 0.225, 0.405), (0.28, 0.262, 0.28), 0.062, 0.05, PEAU, True), 0.05)
    t = p.moins(t, p.boule((0.158, 0.125, 0.47), (0.108, 0.070, 0.13), sym=True), 0.05, 0x6A3E28)
    n = p.gelule((0, 0.20, 0.42), (0, -0.02, 0.53), 0.040, 0.062, PEAU)
    n = p.plus(n, p.boule((0.048, -0.035, 0.475), (0.042, 0.036, 0.045), PEAU, True), 0.03)
    t = p.plus(t, n, 0.04)
    t = (t[0] + 0.008 * (np.sin(p.y * 60 + 2 * np.sin(p.x * 4)) * np.exp(-((p.y - 0.40) / 0.07) ** 2) * (p.z > 0.1)).astype(np.float32), t[1])
    # sourcils
    s = p.gelule((0.055, 0.215, 0.475), (0.30, 0.285, 0.33), 0.040, 0.026, BLANC, True)
    # barbe : une masse et des mèches qui descendent
    b = p.gelule((0, -0.24, 0.22), (0, -0.78, 0.30), 0.27, 0.07, BLANC)
    b = p.plus(b, p.gelule((0.20, -0.10, 0.16), (0.16, -0.62, 0.26), 0.16, 0.07, BLANC, True), 0.08)
    b = p.plus(b, p.gelule((0.34, 0.06, 0.02), (0.27, -0.34, 0.12), 0.09, 0.12, BLANC, True), 0.08)
    on = np.arctan2(p.x, p.z + 0.05)
    b = (b[0] + (0.020 * np.sin(on * 15 + 5 * np.sin(p.y * 7)) + 0.010 * np.sin(on * 33 + 6 * np.sin(p.y * 9 + 1))).astype(np.float32), b[1])
    # moustache
    m = p.gelule((0.02, -0.105, 0.52), (0.19, -0.185, 0.42), 0.055, 0.040, BLANC, True)
    m = p.plus(m, p.gelule((0.19, -0.185, 0.42), (0.27, -0.34, 0.34), 0.042, 0.018, BLANC, True), 0.03)
    m = (m[0] + (0.007 * np.sin(p.x * 60 + p.y * 40)).astype(np.float32), m[1])
    b = p.moins(b, p.boule((0, -0.235 - 0.05 * bouche, 0.50), (0.085 + 0.03 * bouche, 0.022 + 0.10 * bouche, 0.12)), 0.02, 0x3A0E08)
    b = p.plus(b, m, 0.015)
    # chevelure : calotte dégagée du visage, puis grandes boucles
    c = p.boule((0, 0.36, -0.08), (0.50, 0.50, 0.50), BLANC)
    c = p.moins(c, p.boule((0, 0.10, 0.50), (0.335, 0.44, 0.42)), 0.05)
    r = np.random.RandomState(5)
    for i in range(9):
        u = i / 8
        x0, y0 = 0.10 + 0.36 * u, 0.74 - 0.52 * u ** 1.4
        c = p.plus(c, p.gelule((x0, y0, 0.22 - 0.20 * u), (x0 + 0.07 + 0.05 * r.rand(), y0 - 0.20, 0.27 - 0.26 * u), 0.095, 0.050, BLANC, True), 0.035)
    for (a, q, r0, r1) in (((0.48, 0.22, 0.02), (0.56, -0.20, 0.02), 0.11, 0.09), ((0.52, -0.16, -0.04), (0.47, -0.52, 0.02), 0.10, 0.05), ((0.44, 0.10, -0.20), (0.62, -0.36, -0.16), 0.13, 0.07)):
        c = p.plus(c, p.gelule(a, q, r0, r1, BLANC, True), 0.05)
    c = (c[0] + (0.016 * np.sin(np.arctan2(p.x, p.y - 0.15) * 22 + 5 * np.sin(p.y * 6 + p.z * 5)) + 0.008 * p.bruit(24, 2)).astype(np.float32), c[1])
    t = p.plus(t, c, 0.012)
    t = p.plus(t, b, 0.015)
    return p.plus(t, s, 0.02)


def laurier(ech=1.0, c=(0, 0, 0)):
    """Couronne de laurier dorée."""
    o = a3.or_(0.16)
    for s in (-1, 1):
        for i in range(8):
            u = i / 7
            a = math.radians(12 + 88 * u)
            x, y, z = 0.50 * math.sin(a), 0.50 + 0.10 * math.cos(a) - 0.10 * u, 0.47 * math.cos(a) - 0.02
            for k in (-1, 1):
                a3.boule((c[0] + ech * s * (x + 0.02 * k), c[1] + ech * (y + 0.045 * k), c[2] + ech * (z + 0.03)), ech, o, 20, 12, ech=(0.088 * ech, 0.034 * ech, 0.016 * ech),
                         rot=(0, s * math.degrees(a), s * (62 + 30 * k - 40 * u)))
        a3.tube([(c[0] + ech * s * 0.51 * math.sin(math.radians(q)), c[1] + ech * (0.50 + 0.10 * math.cos(math.radians(q)) - 0.10 * (q - 12) / 88), c[2] + ech * (0.48 * math.cos(math.radians(q)) - 0.01))
                 for q in range(8, 108, 10)], 0.014 * ech, o, 8, 3)


def yeux_zeus(ech=1.0, c=(0, 0, 0), force=7.0):
    e, n = a3.lumineux(0x7CD0FF, force), a3.matiere(0x0A1830, 0.2)
    for s in (-1, 1):
        a3.boule((c[0] + ech * s * 0.158, c[1] + ech * 0.122, c[2] + ech * 0.385), 0.062 * ech, e)
        a3.boule((c[0] + ech * s * 0.156, c[1] + ech * 0.120, c[2] + ech * 0.440), 0.017 * ech, n)


def m_zeus():
    return a3.matiere(sommets=True, rug=0.5, sss=0.08, bosses=0.25, bosses_f=30, crasse=0.60, crasse_c=0x56688E, crasse_d=0.09)


def zeus():
    """Symbole : la tête, le laurier, les épaules drapées."""
    a3.neuf(1.0, 384, 40, 0.5)

    def buste(p):
        q = p.local((0, 0.10, 0.02), 0.98)
        t = p.echelle(tete_zeus(q), 0.98)
        e = p.boule((0, -1.0, -0.16), (0.92, 0.40, 0.40), PEAU)
        e = p.plus(e, p.gelule((0.28, -0.72, -0.14), (0.72, -0.90, -0.16), 0.15, 0.19, PEAU, True), 0.12)
        d = p.gelule((-0.78, -0.62, -0.10), (0.30, -1.10, 0.18), 0.24, 0.26, TOGE)
        d = (d[0] + (0.022 * np.sin((p.x * 0.55 + p.y) * 34 + 1.5 * np.sin(p.x * 4))).astype(np.float32), d[1])
        e = p.plus(e, d, 0.02)
        return p.plus(t, e, 0.02)
    a3.sculpte(buste, (-1.05, -1.12, -0.66), (1.05, 0.98, 0.66), 230, m_zeus())
    yeux_zeus(0.98, (0, 0.10, 0.02))
    laurier(0.98, (0, 0.10, 0.02))
    a3.boule((-0.56, -0.62, 0.18), 0.10, a3.or_(0.15), ech=(1, 1, 0.5))
    a3.lampe((-2.4, 3.2, 4.8), 85, (1, 0.95, 0.86), 2.0)
    a3.lampe((3.2, 1.2, -1.6), 110, (0.35, 0.65, 1.0), 1.6)
    a3.lampe((-3.2, 1.0, -1.8), 90, (1.0, 0.75, 0.35), 1.6)
    a3.lampe((0.5, -3.0, 3.0), 14, (0.5, 0.7, 1.0), 2.0)


def corps(leve):
    """Zeus en pied sur son nuage ; leve : le bras droit brandit la foudre (la main est là où partent les éclairs du jeu)."""
    a3.neuf(1.0, 512, 40, 0.5, haut=2.0)
    TE, TC = 0.40, (0, 1.24, 0.04)
    main_d = (0.44, 1.52, 0.10) if leve else (0.60, -0.02, 0.24)
    coude_d = (0.66, 1.02, 0.02) if leve else (0.60, 0.34, 0.02)

    def f(p):
        t = p.boule((0, 0.72, -0.02), (0.34, 0.30, 0.20), PEAU)
        t = p.plus(t, p.boule((0.155, 0.74, 0.12), (0.17, 0.12, 0.08), PEAU, True), 0.05)          # pectoraux
        t = p.plus(t, p.boule((0, 0.36, 0.0), (0.26, 0.34, 0.17), PEAU), 0.10)
        for y in (0.52, 0.40, 0.28):
            t = p.plus(t, p.boule((0.065, y, 0.150), (0.060, 0.052, 0.04), PEAU, True), 0.025)        # abdominaux
        t = p.plus(t, p.gelule((0, 0.92, -0.02), (0, 1.10, 0.02), 0.115, 0.105, PEAU), 0.08)
        t = p.plus(t, p.boule((0.36, 0.84, -0.02), (0.145, 0.135, 0.135), PEAU, True), 0.08)         # épaules
        # bras gauche (à l'image) : tient le sceptre ou se tend ; bras droit : foudre
        for ep, co, ma in (((-0.40, 0.80, 0.0), (-0.60, 0.40, 0.02), (-0.56, 0.05, 0.22)), ((0.40, 0.82, 0.0), coude_d, main_d)):
            t = p.plus(t, p.gelule(ep, co, 0.112, 0.090, PEAU), 0.05)
            bi = tuple(ep[k] * 0.45 + co[k] * 0.55 + (0, 0, 0.05)[k] for k in range(3))
            t = p.plus(t, p.boule(bi, 0.105, PEAU), 0.06)
            t = p.plus(t, p.gelule(co, ma, 0.092, 0.058, PEAU), 0.04)
            t = p.plus(t, p.boule(ma, (0.072, 0.080, 0.075), PEAU), 0.03)
            for k in range(4):
                t = p.plus(t, p.gelule((ma[0] - 0.055 + 0.036 * k, ma[1] + 0.03, ma[2] + 0.055), (ma[0] - 0.055 + 0.036 * k, ma[1] - 0.04, ma[2] + 0.070), 0.021, 0.019, PEAU), 0.01)
            # bracelet d'or
            v = np.array(ma) - np.array(co)
            a, b = np.array(co) + v * 0.52, np.array(co) + v * 0.72
            t = p.plus(t, p.gelule(tuple(a), tuple(b), 0.092, 0.084, 0xE8A62A), 0.004)
        # jambes
        for s in (-1, 1):
            t = p.plus(t, p.gelule((s * 0.13, -0.60, 0.02), (s * 0.15, -1.10, 0.0), 0.135, 0.095, PEAU), 0.04)
            t = p.plus(t, p.gelule((s * 0.15, -1.05, -0.02), (s * 0.16, -1.58, 0.0), 0.105, 0.062, PEAU), 0.04)
            t = p.plus(t, p.gelule((s * 0.16, -1.63, -0.02), (s * 0.18, -1.67, 0.17), 0.066, 0.050, PEAU), 0.04)
            t = p.plus(t, p.gelule((s * 0.16, -1.70, -0.05), (s * 0.18, -1.70, 0.20), 0.045, 0.045, 0x8A5A2A), 0.006)
            for y in (-1.30, -1.44, -1.56):
                t = p.plus(t, p.gelule((s * 0.155 - 0.09, y, 0.03), (s * 0.155 + 0.09, y + 0.03, 0.05), 0.020, 0.020, 0xE8A62A), 0.004)
        # toge : jupe à grands plis, et le pan qui passe sur l'épaule
        u = np.clip((0.16 - p.y) / 1.30, 0, 1)
        an = np.arctan2(p.x, p.z)
        rx, rz = 0.285 + 0.17 * u, 0.20 + 0.13 * u
        q = np.sqrt((p.x / rx) ** 2 + (p.z / rz) ** 2)
        pl = 0.030 * (0.4 + u) * np.sin(an * 11 + 1.3 * np.sin(p.y * 3)) + 0.013 * np.sin(an * 23 + 2)
        bas = -1.10 + 0.06 * np.sin(an * 5) + 0.10 * p.x
        j = (np.maximum((q - 1) * 0.26 + pl, np.maximum(p.y - 0.20, bas - p.y)) * 0.8).astype(np.float32)
        j = p._c(j, TOGE)
        j = p.peindre(j, np.abs(p.y - bas - 0.06) - 0.030, 0xE8A62A, 0.008)
        t = p.plus(t, j, 0.015)
        d = p.gelule((-0.34, 0.90, 0.07), (0.22, 0.14, 0.19), 0.150, 0.165, TOGE)
        d = (d[0] + (0.016 * np.sin((p.x * 0.80 + p.y * 0.60) * 44)).astype(np.float32), d[1])
        d2 = p.gelule((-0.36, 0.92, -0.04), (-0.30, 0.10, -0.16), 0.13, 0.17, TOGE)
        t = p.plus(p.plus(t, d2, 0.02), d, 0.015)
        t = p.plus(t, p.gelule((-0.30, 0.17, 0.10), (0.30, 0.17, 0.10), 0.055, 0.055, 0xE8A62A), 0.01)
        h = p.echelle(tete_zeus(p.local(TC, TE), 0.7 if leve else 0.0), TE)
        return p.plus(t, h, 0.03)
    a3.sculpte(f, (-0.86, -1.80, -0.46), (0.86, 1.66, 0.46), 420, m_zeus())
    yeux_zeus(TE, TC, 11.0 if leve else 7.0)
    laurier(TE, TC)
    o = a3.or_(0.16)
    a3.boule((-0.34, 0.86, 0.17), 0.065, o, ech=(1, 1, 0.5))
    # sceptre
    a3.tube([(-0.56, -1.66, 0.30), (-0.56, 1.10, 0.28)], 0.030, o, 14, 2)
    a3.boule((-0.56, 1.16, 0.28), 0.085, o)
    a3.tour([(0.0, 1.22), (0.05, 1.24), (0.075, 1.32), (0.0, 1.46)], o, 24, loc=(-0.56, 0.0, 0.28))
    if leve:
        # foudre brandie
        ec = [(-0.10, 0.36), (0.13, 0.36), (0.045, 0.10), (0.16, 0.10), (-0.10, -0.40), (-0.02, -0.06), (-0.14, -0.06)]
        a3.extrude([(x * 0.95, y) for x, y in ec], -0.035, 0.035, a3.lumineux(0xBFE6FF, 5.0), 0.010, loc=(0.46, 1.56, 0.20), rot=(0, 0, -14))
        a3.lampe((0.46, 1.6, 0.7), 9, (0.55, 0.8, 1.0), 0.3)
    a3.lampe((-2.4, 4.2, 5.4), 170, (1, 0.95, 0.86), 2.4)
    a3.lampe((3.4, 1.6, -2.0), 190, (0.35, 0.65, 1.0), 2.4)
    a3.lampe((-3.4, 1.2, -2.0), 150, (1.0, 0.75, 0.35), 2.4)
    a3.lampe((0.5, -4.2, 3.4), 40, (0.5, 0.7, 1.0), 2.4)


def zeus_a():
    corps(False)


def zeus_b():
    corps(True)


def orbe(coul, graine):
    """Sphère de verre où court la foudre, cerclée d'or."""
    a3.neuf(1.0, 384, 40, 0.6)
    r = np.random.RandomState(graine)
    a3.boule((0, 0, 0), 0.80, a3.matiere(coul, 0.02, verre=0.55, ior=1.12, verni=1, lum=0.30, brillant=1), 64, 32)
    e = a3.lumineux(0xFFFFFF, 6.0)
    for k in range(5):
        a = 2 * math.pi * k / 5 + r.uniform(-0.3, 0.3)
        p, d = np.array([0.0, 0.0, 0.1]), 0.0
        pts = [tuple(p)]
        for i in range(5):
            d += 0.155
            a += r.uniform(-0.5, 0.5)
            pts.append((d * math.cos(a), d * math.sin(a), 0.1 + 0.5 * math.sqrt(max(0, 0.6 - d * d))))
        a3.tube(pts, [0.030, 0.026, 0.022, 0.018, 0.012, 0.006], e, 8, 3)
    a3.boule((0, 0, 0.1), 0.10, e)
    o = a3.or_(**OR)
    a3.tore(0.86, 0.065, o, 128, 24, 1.4)
    for q in range(0, 360, 45):
        a3.boule((0.86 * math.cos(math.radians(q)), 0.86 * math.sin(math.radians(q)), 0.09), 0.042, o, 20, 12)
    a3.studio(90, 60, (1, 0.9, 0.7))


def titre():
    """« LES PORTES DE L'OLYMPE » en lettres d'or. Image 1024 x 320."""
    a3.neuf(1.0, 1024, 40, 0.75, haut=320 / 1024)
    f = "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf"
    o = a3.or_(0.16, 0xFFBE3A, crasse=0.5, crasse_c=0x3A1A00, crasse_d=0.04)
    d = a3.lettres("L'OLYMPE", f, largeur=1.46, hauteur=0.30, taille=2048, gras=9)
    a3.sculpte(lambda p: p.dessin(d, 1.0, 0.045, 0.018, 0xFFFFFF), (-0.78, -0.20, -0.06), (0.78, 0.20, 0.06), 480, o, loc=(0, -0.060, 0))
    d = a3.lettres("LES PORTES DE", f, largeur=0.94, hauteur=0.105, taille=2048, gras=8)
    a3.sculpte(lambda p: p.dessin(d, 1.0, 0.028, 0.010, 0xFFFFFF), (-0.50, -0.07, -0.04), (0.50, 0.07, 0.04), 420, o, loc=(0, 0.158, 0))
    a3.studio(90, 80, (1, 0.9, 0.7), (0.5, 0.75, 1.0), 26)


NOMS = dict(titre=titre, zeus=zeus, zeus_a=zeus_a, zeus_b=zeus_b, orbe_vert=lambda: orbe(0x12D45A, 1), orbe_bleu=lambda: orbe(0x2F7BFF, 5), orbe_violet=lambda: orbe(0xA03CFF, 9),
            orbe_rouge=lambda: orbe(0xFF2A30, 12), bleu=bleu, vert=vert, jaune=jaune, violet=violet, coeur=coeur, calice=calice, bague=bague, sablier=sablier, couronne=couronne)


def main():
    sortie = sys.argv[1]
    for n in sys.argv[2:] or NOMS:
        NOMS[n]()
        a3.rendre("%s/%s.png" % (sortie, n))


if __name__ == "__main__":
    main()
