"""Symboles de « Rotten » en volume (Blender) : cinq zombies (soldat, policier, combinaison, boucher, clown), WILD, Savant Fou,
Invasion, Mutation, le zombie des gros gains (calme, qui rugit) et sa main. Images détourées de 384 px.

    python symboles_rotten.py DOSSIER [nom...]
"""
import math
import sys

import numpy as np

import atelier3d as a3


# ====================================================================== tête de zombie
def crane(p, peau, sang=0x7A0A08, bouche=0.0, nez=True, oreilles=True, cou=True, cernes=0x2A2418, rides=0.010, graine=1, saigne=True, maigre=1.0):
    """Tête décharnée ; bouche : ouverture (0 calme, 1 rugit)."""
    b = bouche
    t = p.boule((0, 0.30, -0.04), (0.43, 0.46, 0.46), peau)
    # machoire (descend quand elle s'ouvre)
    m = p.boule((0, -0.20 - 0.13 * b, 0.10), (0.285, 0.25 + 0.05 * b, 0.27), peau)
    t = p.plus(t, m, 0.13)
    t = p.plus(t, p.gelule((0.24, 0.02, 0.20), (0.31, 0.06, 0.05), 0.085, 0.075, peau, True), 0.07)          # pommettes
    t = p.plus(t, p.gelule((0.05, 0.215, 0.395), (0.29, 0.255, 0.27), 0.060, 0.055, peau, True), 0.05)        # arcade
    t = p.moins(t, p.boule((0.36, -0.13, 0.24), (0.105 * maigre, 0.15, 0.12), sym=True), 0.09)                  # joues creuses
    if oreilles:
        o = p.boule((0.455, 0.09, -0.06), (0.05, 0.13, 0.085), peau, True)
        o = p.moins(o, p.boule((0.50, 0.10, -0.03), (0.03, 0.08, 0.05), sym=True), 0.02, cernes)
        t = p.plus(t, o, 0.04)
    # orbites profondes et sombres
    t = p.moins(t, p.boule((0.165, 0.115, 0.455), (0.118, 0.095, 0.15), sym=True), 0.05, cernes)
    if nez:
        n = p.gelule((0, 0.13, 0.40), (0, -0.015, 0.505), 0.040, 0.062, peau)
        n = p.plus(n, p.boule((0.045, -0.035, 0.455), (0.04, 0.035, 0.045), peau, True), 0.03)
        t = p.plus(t, n, 0.045)
        t = p.moins(t, p.boule((0.032, -0.062, 0.500), (0.020, 0.020, 0.03), sym=True), 0.012, 0x120806)
    else:
        t = p.moins(t, p.gelule((0.035, -0.045, 0.47), (0.008, 0.05, 0.50), 0.035, 0.022, sym=True), 0.02, 0x160806)
    # bouche
    t = p.plus(t, p.boule((0, -0.215 - 0.06 * b, 0.33), (0.20, 0.105 + 0.10 * b, 0.10), peau), 0.06)
    t = p.moins(t, p.boule((0, -0.225 - 0.075 * b, 0.41), (0.175 + 0.02 * b, 0.058 + 0.145 * b, 0.17)), 0.03, 0x1A0504)
    if cou:
        t = p.plus(t, p.gelule((0, -0.42, -0.06), (0, -0.85, -0.10), 0.185, 0.21, peau), 0.10)
        t = p.plus(t, p.gelule((0.10, -0.42, 0.07), (0.05, -0.80, 0.08), 0.035, 0.035, peau, True), 0.05)
    # rides et peau abimee
    k = rides * p.bruit(17, graine) + rides * 0.7 * p.bruit(34, graine + 3)
    front = np.exp(-((p.y - 0.42) / 0.10) ** 2) * (p.z > 0.1)
    k = k + 0.010 * np.sin(p.y * 62 + 1.6 * np.sin(p.x * 5)) * front
    t = (t[0] + k.astype(np.float32), t[1])
    if p.mat:
        # taches de peau, cernes, sang autour de la bouche
        t = p.peindre(t, 0.35 - p.bruit(9, graine + 7), cernes, 0.35)
        t = p.peindre(t, p.boule((0.165, 0.10, 0.36), (0.165, 0.125, 0.2), sym=True), cernes, 0.06)
        if saigne:
            r = np.random.RandomState(graine + 20)
            z = p.boule((0, -0.225 - 0.09 * b, 0.40), (0.185 + 0.02 * b, 0.075 + 0.15 * b, 0.20))[0]
            for i in range(7):
                x = -0.15 + 0.05 * i
                l = 0.08 + 0.20 * r.rand()
                z = np.minimum(z, p.gelule((x, -0.26 - 0.18 * b, 0.33), (x + 0.02 * r.randn(), -0.28 - 0.18 * b - l, 0.27), 0.018, 0.013)[0])
            t = p.peindre(t, z, sang, 0.012)
    return t


def dents(b=0.0, coul=0xD8C68A, manque=()):
    """Deux rangées de dents, une par une."""
    m = a3.matiere(coul, 0.25, verni=0.6, bruit=0.25, bruit_f=9, crasse=0.7, crasse_c=0x3A1A08, crasse_d=0.05)
    for r in (0, 1):
        n = 7 if r == 0 else 6
        for i in range(n):
            if (r, i) in manque:
                continue
            u = (i - (n - 1) / 2) / ((n - 1) / 2)
            x = u * (0.142 if r == 0 else 0.125)
            z = 0.418 - 0.075 * u * u - (0.012 if r else 0)
            h = 0.050 - 0.010 * abs(u) + (0.022 if r == 0 and abs(abs(u) - 0.66) < 0.05 else 0)
            y = (-0.192 + 0.035 * b) if r == 0 else (-0.262 - 0.185 * b)
            a3.boule((x, y, z), 1, m, 16, 10, ech=(0.0215, h * (1 + 0.35 * b), 0.022), rot=(0, 24 * u, 3 * math.sin(i * 5)))


def yeux(coul, force=5.0, r=0.066, pupille=True, y=0.115, x=0.165, z=0.375):
    e = a3.lumineux(coul, force)
    n = a3.matiere(0x050402, 0.2)
    for s in (-1, 1):
        a3.boule((s * x, y, z), r, e)
        if pupille:
            a3.boule((s * (x - 0.004), y - 0.002, z + r * 0.86), 0.019, n)


def peau_m(**k):
    return a3.matiere(sommets=True, rug=0.45, sss=0.12, verni=0.25, bosses=0.55, bosses_f=26, crasse=0.55, crasse_c=0x0A0805, crasse_d=0.10, **k)


def epaules(coul, col=None, **k):
    """Buste coupé en bas de l'image."""
    m = a3.matiere(sommets=True, rug=0.7, bosses=0.5, bosses_f=40, crasse=0.6, crasse_d=0.12)

    def f(p):
        t = p.boule((0, -1.02, -0.12), (0.80, 0.36, 0.36), coul)
        t = p.plus(t, p.gelule((0.25, -0.76, -0.12), (0.66, -0.92, -0.14), 0.13, 0.17, coul, True), 0.12)
        t = (t[0] + 0.008 * p.bruit(12, 4).astype(np.float32), t[1])
        if col:
            c = p.gelule((0.0, -0.80, 0.16), (0.22, -0.60, -0.02), 0.045, 0.06, col, True)
            t = p.plus(t, c, 0.02)
        return t
    a3.sculpte(f, (-1.05, -1.15, -0.6), (1.05, -0.45, 0.45), 150, m)


def lumieres(contre=0x9CFF3A, contre2=None, cle=105, force=110):
    c = tuple(a3.lin(contre))
    c2 = tuple(a3.lin(contre2)) if contre2 else c
    a3.lampe((-2.4, 3.2, 4.8), cle, (1, 0.95, 0.86), 2.0)
    a3.lampe((3.2, 1.6, -1.6), force, c, 1.6)
    a3.lampe((-3.2, 1.0, -1.8), force * 0.8, c2, 1.6)
    a3.lampe((0.5, -3.0, 3.0), 16, c, 2.0)


TETE = ((-0.62, -0.95, -0.62), (0.62, 0.86, 0.66), 170)


def soldat():
    a3.neuf(0.84, 384, 36, 0.55, centre=(0, 0.10))
    a3.sculpte(lambda p: crane(p, 0x8FA050, graine=2), *TETE, peau_m())
    dents()
    yeux(0xFFE23C)
    epaules(0x4E5C2C, 0x5C6B34)

    def casque(p):
        v = 0x5B6B32
        a = p.boule((0, 0.36, -0.03), (0.555, 0.50, 0.575), v)
        a = (np.maximum(a[0], -(p.y - 0.265 + 0.10 * p.z)), a[1])
        a = p.moins(a, p.boule((0, 0.30, -0.03), (0.50, 0.46, 0.52)), 0.01)
        # rebord roulé
        q = np.sqrt((p.x / 0.565) ** 2 + ((p.z + 0.03) / 0.585) ** 2)
        r = np.sqrt(((q - 1.0) * 0.57) ** 2 + (p.y - 0.265 + 0.10 * p.z) ** 2) - 0.032
        a = p.plus(a, p._c(r.astype(np.float32), 0x46532A), 0.02)
        return a
    a3.sculpte(casque, (-0.68, 0.1, -0.70), (0.68, 0.92, 0.66), 180, a3.matiere(sommets=True, rug=0.5, bosses=0.35, bosses_f=30, bruit=0.18, bruit_f=5, usure=0.35, usure_c=0xB8B890, crasse=0.4))
    s = a3.matiere(0x3A2A18, 0.6)
    for d in (-1, 1):
        a3.tube([(d * 0.50, 0.24, 0.10), (d * 0.455, 0.02, 0.16), (d * 0.36, -0.22, 0.20), (d * 0.16, -0.44, 0.24), (0, -0.475, 0.26)], 0.024, s)
        a3.boule((d * 0.52, 0.30, 0.14), 0.03, a3.matiere(0x9A9A88, 0.3, 1))
    lumieres(0xB8FF5A)


def policier():
    a3.neuf(0.84, 384, 36, 0.55, centre=(0, 0.10))
    a3.sculpte(lambda p: crane(p, 0x7D93B4, cernes=0x141C2C, graine=5), *TETE, peau_m())
    dents()
    yeux(0xFF3A22)
    epaules(0x22386E, 0x2C468A)
    b = a3.matiere(0x1E3C8C, 0.6, bosses=0.25, bosses_f=60, crasse=0.4)
    n = a3.matiere(0x0A0C12, 0.12, verni=1, brillant=1)
    o = a3.or_(0.2)
    a3.boule((0, 0.70, -0.04), 1, b, 64, 32, ech=(0.64, 0.165, 0.58), rot=(8, 0, 0))
    a3.tour([(0.45, 0.42), (0.49, 0.42), (0.505, 0.60), (0.45, 0.62)], a3.matiere(0x101A3A, 0.5), ech=(1, 1, 1.04), loc=(0, 0, -0.02))
    a3.tour([(0.485, 0.435), (0.507, 0.435), (0.509, 0.462), (0.487, 0.462)], o, ech=(1, 1, 1.04), loc=(0, 0, -0.02))

    def visiere(p):
        a = p.boule((0, 0.40, 0.30), (0.46, 0.030, 0.40), 0x0A0C12)
        a = (np.maximum(a[0], -(p.z - 0.30)), a[1])
        return a
    a3.sculpte(lambda p: visiere(a3.Pate(p.x, p.y + 0.35 * (p.z - 0.45), p.z, p.mat)), (-0.52, 0.10, 0.25), (0.52, 0.56, 0.78), 150, n)
    # insigne : étoile
    e = []
    for i in range(12):
        r = 0.125 if i % 2 == 0 else 0.062
        a = math.radians(90 + 30 * i)
        e.append((r * math.cos(a), r * math.sin(a)))
    a3.extrude(e, 0, 0.04, o, 0.010, loc=(0, 0.665, 0.545), rot=(-8, 0, 0))
    a3.boule((0, 0.665, 0.585), 0.032, a3.matiere(0x2F7BFF, 0.05, verni=1, lum=0.5))
    lumieres(0x5AA8FF, 0xFF5A4A)


def combinaison():
    a3.neuf(0.86, 384, 36, 0.55, centre=(0, 0.12))
    j = 0xF2B416

    def capuche(p):
        a = p.boule((0, 0.22, -0.06), (0.62, 0.68, 0.60), j)
        a = p.plus(a, p.gelule((0, -0.30, -0.10), (0, -0.62, -0.12), 0.44, 0.40, j), 0.16)
        a = p.moins(a, p.boule((0, 0.10, 0.44), (0.40, 0.47, 0.36)), 0.05, 0xA87408)
        a = (a[0] + 0.012 * (np.sin(p.y * 15 + 4 * np.abs(p.x)) * np.exp(-((p.y + 0.45) / 0.22) ** 2)).astype(np.float32) + 0.006 * p.bruit(9, 3).astype(np.float32), a[1])
        a = p.plus(a, p.boule((0, -1.02, -0.12), (0.84, 0.38, 0.38), j), 0.10)
        # couture de la capuche
        q = np.abs(p.x) - 0.012
        a = (a[0] - 0.012 * np.exp(-np.maximum(q, 0) ** 2 / 0.0003).astype(np.float32) * (p.y > 0.6), a[1])
        return a
    a3.sculpte(capuche, (-1.02, -1.15, -0.72), (1.02, 0.96, 0.62), 210, a3.matiere(sommets=True, rug=0.32, verni=0.5, bosses=0.18, bosses_f=12, crasse=0.55, crasse_c=0x5A3200, crasse_d=0.16))

    def masque(p):
        c = 0x1B1E22
        a = p.boule((0, 0.10, 0.10), (0.40, 0.46, 0.38), c)
        a = p.plus(a, p.boule((0, -0.18, 0.36), (0.20, 0.19, 0.16), c), 0.10)
        a = p.plus(a, p.gelule((0, 0.32, 0.42), (0, 0.02, 0.48), 0.05, 0.05, c), 0.06)
        a = p.moins(a, p.boule((0.185, 0.14, 0.47), (0.135, 0.135, 0.09), sym=True), 0.03)
        return a
    a3.sculpte(masque, (-0.5, -0.45, -0.3), (0.5, 0.62, 0.62), 150, a3.matiere(sommets=True, rug=0.38, verni=0.3, bosses=0.2, bosses_f=30, crasse=0.4))
    ac = a3.matiere(0x9AA0A6, 0.25, 1.0, crasse=0.4)
    for s in (-1, 1):
        a3.tore(0.135, 0.030, ac, 64, 16, loc=(s * 0.185, 0.14, 0.425), rot=(0, s * 17, 0))
        a3.boule((s * 0.185, 0.14, 0.375), 1, a3.matiere(0xFF7A10, 0.04, verni=1, lum=1.5, brillant=1), ech=(0.128, 0.128, 0.065), rot=(0, s * 17, 0))
    # cartouche filtrante
    a3.tour([(0, 0), (0.165, 0), (0.175, 0.02), (0.175, 0.13), (0.16, 0.15), (0, 0.15)], a3.matiere(0x4B5A3A, 0.4, 0.3, usure=0.4, usure_c=0xC8C8B0, crasse=0.4), 48, loc=(0, -0.20, 0.44), rot=(82, 0, 0))
    a3.tour([(0, 0.151), (0.125, 0.151), (0.13, 0.145)], a3.matiere(0x22261E, 0.6), 48, loc=(0, -0.20, 0.44), rot=(82, 0, 0))
    for i in range(7):
        a = math.radians(60 * i)
        r = 0 if i == 6 else 0.075
        a3.boule((r * math.cos(a), -0.225 + r * math.sin(a), 0.592), 0.021, a3.matiere(0x040404, 0.8))
    lumieres(0xFFC23A, 0xFFE27A, cle=100)


def lame(x, y, z, rot, mat, manche, ech=1.0):
    """Feuille de boucher plantée (repère local tourné dans le plan de l'image)."""
    a3.extrude([(-0.30, -0.10), (0.26, -0.10), (0.26, 0.17), (-0.26, 0.17), (-0.30, 0.13)], -0.018, 0.018, mat, 0.012, loc=(x, y, z), rot=(0, 0, rot), ech=ech)
    a = math.radians(rot)
    c, s = math.cos(a), math.sin(a)

    def g(u, v):
        return (x + ech * (u * c - v * s), y + ech * (u * s + v * c), z)
    a3.tube([g(0.24, 0.12), g(0.34, 0.12), g(0.56, 0.115)], [0.035 * ech, 0.045 * ech, 0.050 * ech], manche)
    a3.boule(g(0.57, 0.115), 0.052 * ech, manche)


def boucher():
    a3.neuf(0.84, 384, 36, 0.55, centre=(0, 0.10))
    a3.sculpte(lambda p: crane(p, 0xC2503C, cernes=0x3A0606, sang=0x6A0404, nez=False, graine=9), *TETE, peau_m())
    dents(manque=((0, 2), (1, 4)))
    yeux(0xFFF0C0, 4.0)

    def tablier(p):
        t = p.boule((0, -1.02, -0.12), (0.80, 0.36, 0.36), 0x8E1512)
        t = p.plus(t, p.gelule((0.25, -0.76, -0.12), (0.66, -0.92, -0.14), 0.13, 0.17, 0x8E1512, True), 0.12)
        t = p.peindre(t, np.abs(p.x) - 0.34 + 0.12 * (p.y + 0.9), 0xE4DCCB, 0.012)
        t = p.peindre(t, 0.42 - p.bruit(7, 12), 0x8A0A08, 0.05)
        return t
    a3.sculpte(tablier, (-1.05, -1.15, -0.6), (1.05, -0.45, 0.45), 150, a3.matiere(sommets=True, rug=0.6, bosses=0.3, bosses_f=40, crasse=0.5))
    # sang qui coule du front
    s = a3.matiere(0x8E0606, 0.08, verni=1, brillant=1)

    def coulure(p):
        g = p.boule((0.20, 0.70, 0.22), (0.15, 0.09, 0.14), 0x8E0606)
        for i, (x, y) in enumerate(((0.05, 0.30), (0.14, 0.10), (0.24, 0.34), (0.33, 0.02), (0.40, 0.28))):
            g = p.plus(g, p.gelule((0.12 + 0.05 * i, 0.68, 0.27 - 0.02 * i), (x, y, 0.455 - 0.6 * (x - 0.05) ** 2 - 0.10 * max(0, y - 0.25)), 0.040, 0.026, 0x8E0606), 0.05)
        return g
    a3.sculpte(coulure, (-0.1, -0.1, 0.0), (0.6, 0.85, 0.6), 130, s)
    lame(0.42, 0.72, 0.16, 28, a3.matiere(0xD8DEE4, 0.16, 1.0, usure=0.6, usure_c=0xFFFFFF, crasse=0.3), a3.bois(0x7A4A22, 0x3A200E), 1.05)
    lumieres(0xFF5A3A, 0xFF8A4A)


def clown():
    a3.neuf(0.86, 384, 36, 0.55, centre=(0, 0.12))

    def visage(p):
        t = crane(p, 0xF1ECE2, cernes=0xB8A89A, graine=14, saigne=False, maigre=0.8)
        if p.mat:
            # maquillage : losanges noirs sur les yeux, grand sourire rouge
            lo = np.abs(p.ax - 0.165) / 0.072 + np.abs(p.y - 0.115) / 0.215 - 1
            t = p.peindre(t, lo * 0.06, 0x101014, 0.012)
            s = p.boule((0, -0.225, 0.40), (0.235, 0.115, 0.22))[0]
            s = np.minimum(s, p.gelule((0.17, -0.20, 0.36), (0.285, -0.055, 0.28), 0.042, 0.014, sym=True)[0])
            t = p.peindre(t, s, 0xC80C14, 0.012)
            i = p.boule((0, -0.225, 0.42), (0.165, 0.050, 0.18))[0]
            t = p.peindre(t, i, 0x180404, 0.015)
        return t
    a3.sculpte(visage, *TETE, peau_m())
    dents(coul=0xE8D89A)
    yeux(0xFF3A1A, 5.0, 0.060)
    a3.boule((0, -0.005, 0.545), 0.105, a3.matiere(0xE8141C, 0.06, verni=1, brillant=1, sss=0.1))
    # touffes de cheveux
    r = np.random.RandomState(3)
    bo = []
    for s in (-1, 1):
        for i in range(26):
            a, q = r.uniform(0, 6.28), r.uniform(0, 1) ** 0.5
            bo.append((s * (0.60 + 0.20 * q * math.cos(a)), 0.30 + 0.30 * q * math.sin(a), -0.12 + 0.16 * r.randn(), 0.085 + 0.045 * r.rand()))

    def poils(p):
        t = p.boule(bo[0][:3], bo[0][3], 0xE01414)
        for b in bo[1:]:
            t = p.plus(t, p.boule(b[:3], b[3], 0xE01414 if b[3] < 0.11 else 0xF02A1C), 0.025)
        return (t[0] + 0.014 * p.bruit(30, 8).astype(np.float32), t[1])
    a3.sculpte(poils, (-0.98, -0.16, -0.62), (0.98, 0.78, 0.36), 210, a3.matiere(sommets=True, rug=0.5, bosses=0.6, bosses_f=30, crasse=0.5, crasse_c=0x3A0000))
    epaules(0x7A1E9A)
    # collerette
    v, f = [], []
    n = 160
    for i in range(n):
        a = 2 * math.pi * i / n
        w = 0.055 * math.sin(a * 16)
        for r0, y in ((0.22, -0.56), (0.60, -0.62 + w)):
            v.append((r0 * math.cos(a), y - 0.06 * (r0 > 0.4) * math.sin(a), r0 * 0.85 * math.sin(a)))
    for i in range(n):
        j = (i + 1) % n
        f.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j))
    o = a3.pose(a3.maille(v, f), a3.matiere(0xFFD23A, 0.6, crasse=0.6, crasse_c=0x6A3A00), lisse=True)
    o.modifiers.new("e", "SOLIDIFY").thickness = 0.02
    lumieres(0xFF4A5A, 0xC05AFF, cle=95)


# ====================================================================== lettres et symboles spéciaux
VASE = 0x74F01A


def vase_m():
    return a3.matiere(sommets=True, rug=0.05, verni=1, brillant=1, lum=0.28, sss=0.15, sss_c=(0.4, 1, 0.1))


def coule(t, coul, graine):
    """Lettre épaisse en métal peint, coiffée de vase toxique qui coule."""
    a3.neuf(1.0, 384, 36, 0.8)
    d2 = a3.lettres(t, largeur=1.52 if len(t) > 1 else 1.12, hauteur=1.50, gras=10)
    a3.sculpte(lambda p: p.dessin(d2, 1.0, 0.17, 0.055, coul), (-0.95, -0.95, -0.24), (0.95, 0.95, 0.24), 210,
               a3.matiere(sommets=True, rug=0.22, verni=0.9, brillant=1, bruit=0.10, bruit_f=4, usure=0.30, usure_c=0xFFF6DC, usure_r=0.03, crasse=0.35, crasse_c=0x100804))
    r = np.random.RandomState(graine)
    n = d2.shape[0]
    # colonnes où la lettre existe : la vase part du haut de la matière
    gouttes = []
    for k in range(9 if len(t) > 1 else 7):
        for _ in range(40):
            x = r.uniform(-0.75, 0.75)
            c = d2[:, int((x * 0.5 + 0.5) * n)]
            h = np.nonzero(c < -0.02)[0]
            if len(h) and all(abs(x - g[0]) > 0.12 for g in gouttes):
                y = 1 - 2 * h[0] / n
                gouttes.append((x, y, r.uniform(0.18, 0.62)))
                break

    def vase(p):
        e = p.dessin(d2, 1.0, 0.205, 0.07, VASE)
        haut = 0.40 + 0.05 * np.sin(p.x * 9 + graine) + 0.03 * np.sin(p.x * 21)
        e = (np.maximum(e[0] - 0.035, haut - p.y).astype(np.float32), e[1])
        for x, y, l in gouttes:
            if y < 0.2:
                continue
            e = p.plus(e, p.gelule((x, y - 0.06, 0.17), (x + 0.01, y - 0.10 - l, 0.20), 0.052, 0.034, VASE), 0.06)
            e = p.plus(e, p.boule((x + 0.01, y - 0.12 - l, 0.20), (0.050, 0.062, 0.045), VASE), 0.03)
        return e
    a3.sculpte(vase, (-0.98, -0.90, -0.30), (0.98, 0.98, 0.32), 210, vase_m())
    a3.studio(120, 80, tuple(a3.lin(0xB8FF5A)), None, 24)


def biohazard(taille=1024, demi=1.0, r=0.92):
    """Trèfle « danger biologique » (tracé au compas)."""
    g = (np.arange(taille) + 0.5) / taille * 2 * demi - demi
    X, Y = np.meshgrid(g, -g)
    u = r / 26.0
    X, Y = X / u, Y / u
    m = np.zeros_like(X, bool)
    q = np.hypot(X, Y)
    cr = np.zeros_like(m)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        cx, cy = math.cos(a), math.sin(a)
        m |= np.hypot(X - 11 * cx, Y - 11 * cy) < 15
        cr |= np.hypot(X - 15 * cx, Y - 15 * cy) < 10.5
    m &= ~cr
    for k in range(3):
        a = math.radians(90 + 120 * k)
        lx, ly = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)
        m &= ~((np.abs(ly) < 2.0) & (lx > 20))
        m &= ~((np.abs(ly) < 0.8) & (lx > 0) & (lx < 9))
    m &= q > 3
    m |= (q > 9.6) & (q < 13.2) & cr
    return a3.distances(m.astype(np.float32), demi)


def wild():
    a3.neuf(1.08, 384, 36, 0.8, centre=(0, 0.02))
    b = biohazard(r=0.90)
    a3.sculpte(lambda p: p.dessin(b, 1.0, 0.09, 0.03, 0x22C02E), (-1, -1, -0.12), (1, 1, 0.12), 230,
               a3.matiere(sommets=True, rug=0.18, metal=0.35, verni=1, brillant=1, lum=0.45, crasse=0.4, crasse_c=0x021002), loc=(0, 0.12, -0.12))
    d2 = a3.lettres("WILD", largeur=1.86, hauteur=0.86, gras=14)
    a3.sculpte(lambda p: p.dessin(d2, 1.0, 0.13, 0.05, 0xFFE61E), (-0.98, -0.5, -0.18), (0.98, 0.5, 0.18), 230,
               a3.matiere(sommets=True, rug=0.15, verni=1, brillant=1, lum=0.25, crasse=0.4, crasse_c=0x3A2000), loc=(0, -0.34, 0.24))
    r = np.random.RandomState(6)
    g = [(x, r.uniform(0.10, 0.34)) for x in (-0.78, -0.60, -0.36, -0.02, 0.18, 0.47, 0.66, 0.82)]

    def vase(p):
        e = p.dessin(d2, 1.0, 0.16, 0.06, VASE)
        e = (np.maximum(e[0] - 0.028, 0.20 + 0.03 * np.sin(p.x * 14) - p.y).astype(np.float32), e[1])
        for x, l in g:
            e = p.plus(e, p.gelule((x, 0.24, 0.13), (x, 0.24 - l, 0.16), 0.045, 0.028, VASE), 0.05)
            e = p.plus(e, p.boule((x, 0.23 - l, 0.16), (0.040, 0.050, 0.04), VASE), 0.03)
        return e
    a3.sculpte(vase, (-0.99, -0.45, -0.22), (0.99, 0.5, 0.25), 230, vase_m(), loc=(0, -0.34, 0.24))
    a3.studio(130, 110, tuple(a3.lin(0x9CFF3A)), None, 26)


def mort(p, os=0xEDE3CC, noir=0x1A0A06):
    """Crâne."""
    t = p.boule((0, 0.26, -0.05), (0.50, 0.48, 0.52), os)
    t = p.plus(t, p.gelule((0.20, -0.02, 0.24), (0.40, 0.02, 0.02), 0.085, 0.07, os, True), 0.07)
    t = p.plus(t, p.boule((0, -0.12, 0.16), (0.27, 0.22, 0.27), os), 0.12)
    t = p.plus(t, p.gelule((0.05, 0.19, 0.42), (0.30, 0.22, 0.30), 0.06, 0.05, os, True), 0.05)
    t = p.moins(t, p.boule((0.185, 0.06, 0.44), (0.135, 0.125, 0.20), sym=True), 0.04, noir)
    t = p.moins(t, p.gelule((0.034, -0.145, 0.45), (0.006, -0.03, 0.46), 0.042, 0.022, sym=True), 0.02, noir)
    m = p.boule((0, -0.42, 0.10), (0.25, 0.115, 0.24), os)
    m = p.plus(m, p.gelule((0.29, -0.12, -0.06), (0.21, -0.40, 0.08), 0.06, 0.065, os, True), 0.05)
    t = p.plus(t, m, 0.02)
    t = p.moins(t, p.boule((0, -0.305, 0.36), (0.20, 0.045, 0.16)), 0.02, noir)
    return (t[0] + 0.004 * p.bruit(20, 3).astype(np.float32), t[1])


def dents_mort(c=(0, 0, 0), e=1.0):
    m = a3.matiere(0xEDE0B8, 0.3, verni=0.4, crasse=0.6, crasse_c=0x3A1A08, crasse_d=0.05)
    for r in (0, 1):
        for i in range(8):
            u = (i - 3.5) / 3.5
            a3.boule((c[0] + e * u * 0.165, c[1] + e * (-0.275 if r == 0 else -0.340), c[2] + e * (0.405 - 0.085 * u * u - 0.02 * r)), 1, m, 14, 8, ech=(0.0215 * e, 0.044 * e, 0.024 * e), rot=(0, 26 * u, 0))


def os_m(**k):
    return a3.matiere(sommets=True, rug=0.42, verni=0.25, bosses=0.4, bosses_f=22, crasse=0.65, crasse_c=0x1C0C04, crasse_d=0.12, **k)


def savant():
    a3.neuf(1.0, 384, 44, 0.8, centre=(0, -0.10))
    v = a3.matiere(0xD8FFE0, 0.0, verre=1.0, ior=1.10, verni=1, brillant=1)
    a3.tour([(0.0, -0.80), (0.66, -0.80), (0.74, -0.74), (0.73, -0.62), (0.26, 0.24), (0.215, 0.36), (0.215, 0.66), (0.27, 0.70), (0.27, 0.75), (0.20, 0.75), (0.185, 0.66)], v)
    l = a3.matiere(0x5CF01E, 0.04, verre=0.35, ior=1.2, verni=1, lum=0.75)
    a3.tour([(0.0, -0.76), (0.64, -0.76), (0.695, -0.72), (0.68, -0.60), (0.425, -0.12), (0.0, -0.12)], l)
    a3.sculpte(lambda p: p.echelle(mort(p.local((0, -0.40, 0.42), 0.46)), 0.46), (-0.27, -0.70, 0.12), (0.27, -0.04, 0.70), 120, os_m(lum=0.15))
    dents_mort((0, -0.40, 0.42), 0.46)
    n = a3.matiere(0x061204, 0.6)
    r = np.random.RandomState(4)
    b = a3.matiere(0xD8FF9A, 0.0, verni=1, lum=0.8, brillant=1)
    for i in range(16):
        y = r.uniform(-0.70, 0.55)
        w = 0.55 * (1 - (y + 0.76) / 1.05) if y < 0.0 else 0.12
        a3.boule((r.uniform(-1, 1) * max(0.05, w), y, 0.30 + 0.25 * r.rand() if y < 0 else 0.10), r.uniform(0.018, 0.045), b, 14, 8)
    a3.tour([(0.0, 0.62), (0.185, 0.62), (0.20, 0.80), (0.215, 0.92), (0.0, 0.92)], a3.bois(0xC08A50, 0x7A4A22), 32)
    a3.studio(110, 110, tuple(a3.lin(0x9CFF3A)), None, 30)


def invasion():
    a3.neuf(0.90, 384, 36, 0.5, centre=(0, -0.10))
    a3.sculpte(mort, (-0.62, -0.62, -0.64), (0.62, 0.84, 0.62), 180, os_m())
    dents_mort()
    e = a3.lumineux(0xFF2414, 7.0)
    for s in (-1, 1):
        a3.boule((s * 0.185, 0.055, 0.33), 0.062, e)
    s = a3.matiere(0x9A0606, 0.06, verni=1, brillant=1, lum=0.08)

    def sang(p):
        g = p.boule((0.0, 0.66, 0.02), (0.40, 0.13, 0.36), 0x9A0606)
        for x, y in ((-0.34, 0.36), (-0.22, 0.50), (-0.08, 0.34), (0.05, 0.52), (0.17, 0.30), (0.30, 0.44), (0.40, 0.26)):
            zt = 0.49 * math.sqrt(max(0.05, 1 - (x / 0.52) ** 2 - ((y - 0.26) / 0.50) ** 2))
            g = p.plus(g, p.gelule((x * 0.80, 0.66, 0.26), (x, y, zt - 0.03), 0.050, 0.034, 0x9A0606), 0.05)
        return g
    a3.sculpte(sang, (-0.58, 0.15, -0.45), (0.58, 0.98, 0.62), 170, s)
    lumieres(0xFF2A1A, None, 100, 170)


def mutation():
    a3.neuf(1.0, 384, 40, 0.7, centre=(0, -0.10))
    v, r_, w = a3.matiere(0x9A3CFF, 0.12, verni=1, lum=0.35), a3.matiere(0x7CFF2A, 0.12, verni=1, lum=0.45), a3.matiere(0xE8DCFF, 0.2, verni=1, lum=0.1)
    h = []
    for i in range(41):
        y = -0.58 + 1.16 * i / 40
        a = y * 5.6
        h.append((0.23 * math.cos(a), y, 0.23 * math.sin(a)))
    a3.tube(h, 0.058, v, 14, 3, rot=(0, 0, -18))
    a3.tube([(-x, y, -z) for x, y, z in h], 0.058, r_, 14, 3, rot=(0, 0, -18))
    for i in range(1, 40, 3):
        x, y, z = h[i]
        a3.tube([(x, y, z), (0, y, 0)], 0.028, v, 8, 2, rot=(0, 0, -18))
        a3.tube([(0, y, 0), (-x, y, -z)], 0.028, r_, 8, 2, rot=(0, 0, -18))
        a3.boule((0, 0, 0), 0.001, w)
    f = a3.matiere(0xC48CFF, 0.15, metal=0.4, verni=1, lum=0.35)
    for s in (0, 180):
        pts = []
        for q in range(0, 126, 6):
            a = math.radians(q + 20 + s)
            pts.append((math.cos(a), math.sin(a)))
        ex = [(0.86 * x, 0.86 * y) for x, y in pts] + [(0.70 * x, 0.70 * y) for x, y in reversed(pts)]
        a3.extrude(ex, -0.05, 0.05, f, 0.02)
        a = math.radians(20 + s)
        c, d = math.cos(a), math.sin(a)
        t = [(0.98, 0.0), (0.58, 0.0), (0.78, -0.27)]
        a3.extrude([(x * c - y * d, x * d + y * c) for x, y in t], -0.06, 0.06, f, 0.02)
    a3.studio(110, 110, tuple(a3.lin(0xC48CFF)), None, 30)


# ====================================================================== zombie des gros gains
def zombie(b):
    a3.neuf(0.98, 512, 40, 0.5, centre=(0, -0.06))
    a3.sculpte(lambda p: crane(p, 0x86A24E, bouche=b, graine=2, sang=0x8A0A08), (-0.62, -0.95, -0.62), (0.62, 0.86, 0.66), 210, peau_m())
    dents(b, manque=((0, 1), (1, 3)))
    yeux(0xB6FF2A, 9.0 if b else 6.0)
    if b:
        a3.sculpte(lambda p: p.plus(p.boule((0, -0.44, 0.30), (0.10, 0.05, 0.16), 0xB03040), p.boule((0, -0.47, 0.42), (0.085, 0.045, 0.06), 0xB03040), 0.05), (-0.2, -0.6, 0.05), (0.2, -0.3, 0.55), 70,
                   a3.matiere(sommets=True, rug=0.12, verni=1))
    c = 0x5A3A22

    def veste(p):
        t = p.boule((0, -1.02, -0.12), (0.84, 0.38, 0.38), c)
        t = p.plus(t, p.gelule((0.25, -0.74, -0.12), (0.70, -0.92, -0.14), 0.15, 0.19, c, True), 0.12)
        t = p.plus(t, p.gelule((0.03, -1.02, 0.28), (0.27, -0.56, -0.02), 0.055, 0.085, 0x7A5432, True), 0.02)
        ch = p.boule((0, -0.92, 0.10), (0.17, 0.32, 0.17), 0xB8B09A)
        t = p.plus(t, ch, 0.01)
        t = (t[0] + 0.010 * p.bruit(12, 4).astype(np.float32), t[1])
        return p.peindre(t, 0.40 - p.bruit(6, 31), 0x5A0A08, 0.06)
    a3.sculpte(veste, (-1.05, -1.20, -0.6), (1.05, -0.42, 0.45), 190, a3.matiere(sommets=True, rug=0.75, bosses=0.5, bosses_f=40, crasse=0.6, crasse_d=0.12))
    # cheveux rares, collés en mèches qui partent du sommet
    r = np.random.RandomState(12)
    m = []
    for i in range(46):
        a = r.uniform(-math.pi, math.pi)
        if abs(a) < 0.9 and r.rand() < 0.75:
            continue
        e0, e1 = r.uniform(0.10, 0.34), r.uniform(0.62, 1.02)
        pts = []
        for e in (e0, (e0 + e1) / 2, e1):
            q = e * math.pi / 2
            pts.append((0.455 * math.sin(q) * math.sin(a), 0.30 + 0.485 * math.cos(q), -0.04 + 0.485 * math.sin(q) * math.cos(a)))
        m.append(pts)

    def cheveux(p):
        t = p.gelule(m[0][0], m[0][1], 0.035, 0.03, 0x33251A)
        for q in m:
            t = p.plus(t, p.gelule(q[0], q[1], 0.040, 0.034, 0x33251A), 0.02)
            t = p.plus(t, p.gelule(q[1], q[2], 0.034, 0.010, 0x33251A), 0.02)
        return (t[0] + 0.008 * p.bruit(40, 8).astype(np.float32), t[1])
    a3.sculpte(cheveux, (-0.62, 0.20, -0.66), (0.62, 0.92, 0.60), 190, a3.matiere(sommets=True, rug=0.55, bosses=0.5, bosses_f=30, crasse=0.5))
    lumieres(0x9CFF3A, None, 95, 190)


def main_zombie():
    """Main plaquée sur la vitre, paume vers nous."""
    a3.neuf(1.0, 384, 36, 0.5)
    pe = 0x93A85C

    def f(p):
        t = p.boule((0.02, -0.26, 0.0), (0.33, 0.33, 0.10), pe)
        t = p.plus(t, p.boule((-0.20, -0.36, 0.05), (0.14, 0.20, 0.09), pe), 0.06)
        t = p.plus(t, p.boule((0.22, -0.34, 0.05), (0.11, 0.19, 0.08), pe), 0.06)
        t = p.plus(t, p.gelule((0.02, -0.52, -0.02), (0.05, -1.10, -0.06), 0.19, 0.17, pe), 0.08)
        doigts = (((-0.24, -0.04), (-0.33, 0.34), (-0.37, 0.62)), ((-0.07, 0.02), (-0.10, 0.48), (-0.11, 0.80)), ((0.11, 0.00), (0.14, 0.44), (0.17, 0.74)), ((0.27, -0.08), (0.36, 0.24), (0.42, 0.48)),
                  ((-0.26, -0.40), (-0.55, -0.16), (-0.68, 0.10)))
        for a, b, c in doigts:
            t = p.plus(t, p.gelule((a[0], a[1], 0), (b[0], b[1], 0.03), 0.078, 0.064, pe), 0.05)
            t = p.plus(t, p.gelule((b[0], b[1], 0.03), (c[0], c[1], 0.02), 0.066, 0.052, pe), 0.02)
            t = p.plus(t, p.boule((c[0], c[1] - 0.02, 0.045), (0.060, 0.075, 0.045), 0xB4C07A), 0.03)
            t = p.moins(t, p.gelule((b[0] - 0.07, b[1], 0.115), (b[0] + 0.07, b[1], 0.115), 0.016), 0.02)
        for x0, y0, x1, y1 in ((-0.24, -0.16, 0.26, -0.10), (-0.22, -0.28, 0.24, -0.30), (-0.10, -0.08, -0.12, -0.50)):
            t = p.moins(t, p.gelule((x0, y0, 0.125), (x1, y1, 0.125), 0.016), 0.03, 0x4A5226)
        t = (t[0] + 0.007 * p.bruit(16, 6).astype(np.float32), t[1])
        if p.mat:
            t = p.peindre(t, 0.36 - p.bruit(8, 9), 0x56602E, 0.30)
            t = p.peindre(t, 0.44 - p.bruit(6, 21), 0x8A0A08, 0.04)
        return t
    a3.sculpte(f, (-0.80, -1.12, -0.24), (0.60, 0.92, 0.22), 230, peau_m())
    on = a3.matiere(0x3A3A22, 0.3)
    lumieres(0x9CFF3A, None, 95, 120)


def titre():
    """« ROTTEN » : grosses lettres de métal orange, vase verte qui dégouline. Image 1024 x 320."""
    a3.neuf(1.0, 1024, 40, 0.8, haut=320 / 1024)
    d2 = a3.lettres("ROTTEN", largeur=1.36, hauteur=0.42, gras=16, taille=2048)
    a3.sculpte(lambda p: p.dessin(d2, 1.0, 0.075, 0.024, 0xFF8A10), (-0.75, -0.26, -0.10), (0.75, 0.26, 0.10), 420,
               a3.matiere(sommets=True, rug=0.2, verni=0.9, brillant=1, lum=0.10, usure=0.3, usure_c=0xFFF0C0, usure_r=0.012, crasse=0.4, crasse_c=0x2A0800, crasse_d=0.05))
    r = np.random.RandomState(9)
    n = d2.shape[0]
    g = []
    for k in range(300):
        x = r.uniform(-0.70, 0.70)
        c = d2[:, int((x * 0.5 + 0.5) * n)]
        h = np.nonzero(c < -0.008)[0]
        if len(h) and 1 - 2 * h[0] / n > 0.12 and all(abs(x - q[0]) > 0.075 for q in g):
            g.append((x, 1 - 2 * h[0] / n, r.uniform(0.02, 0.15)))
        if len(g) > 13:
            break

    def vase(p):
        e = p.dessin(d2, 1.0, 0.092, 0.03, VASE)
        e = (np.maximum(e[0] - 0.013, 0.128 + 0.012 * np.sin(p.x * 31) + 0.008 * np.sin(p.x * 67) - p.y).astype(np.float32), e[1])
        for x, y, l in g:
            e = p.plus(e, p.gelule((x, y - 0.02, 0.078), (x, y - 0.05 - l, 0.090), 0.0175, 0.011, VASE), 0.02)
            e = p.plus(e, p.boule((x, y - 0.055 - l, 0.090), (0.0165, 0.021, 0.015), VASE), 0.01)
        return e
    a3.sculpte(vase, (-0.77, -0.28, -0.12), (0.77, 0.28, 0.13), 460, vase_m())
    a3.lampe((-2.6, 3.4, 4.6), 130, (1, 0.97, 0.92), 2.2)
    a3.lampe((3.6, 1.2, -1.6), 90, tuple(a3.lin(0xB8FF5A)), 1.6)
    a3.lampe((-3.6, 0.6, -1.8), 90, tuple(a3.lin(0xB8FF5A)), 1.6)
    a3.lampe((0.4, -3.6, 2.4), 30, tuple(a3.lin(0xFF7A2A)), 2.0)


NOMS = dict(titre=titre, dix=lambda: coule("10", 0xFF7A14, 3), j=lambda: coule("J", 0xFFC814, 5), q=lambda: coule("Q", 0x1E7CFF, 8), k=lambda: coule("K", 0x9A3CFF, 11), a=lambda: coule("A", 0xF0202A, 2),
            wild=wild, savant=savant, invasion=invasion, mutation=mutation, zombie_a=lambda: zombie(0.0), zombie_b=lambda: zombie(1.0), main=main_zombie, soldat=soldat, policier=policier, combinaison=combinaison, boucher=boucher, clown=clown)


def main():
    sortie = sys.argv[1]
    for n in sys.argv[2:] or NOMS:
        NOMS[n]()
        a3.rendre("%s/%s.png" % (sortie, n))


if __name__ == "__main__":
    main()
