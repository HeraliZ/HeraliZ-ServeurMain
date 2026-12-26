"""Symboles en volume de « Souffle du Loup » et de « La Niche » (Blender) : lettres, cochons, loup, casque, scies, maisons ;
os, collier, chiens, niche, patte, cadenas, chien de garde. Images détourées de 384 px (bustes : 512).

    python symboles_ferme.py DOSSIER [nom...]
"""
import math
import sys

import numpy as np

import atelier3d as a3

ROSE, GRIS = 0xF08CA0, 0x7E8798


def lumieres(contre=0xFFD08A, contre2=0x8AB8FF, cle=110, force=95, bas=22):
    a3.lampe((-2.4, 3.2, 4.8), cle, (1, 0.96, 0.88), 2.0)
    a3.lampe((3.2, 1.6, -1.6), force, tuple(a3.lin(contre)), 1.6)
    a3.lampe((-3.2, 1.0, -1.8), force * 0.8, tuple(a3.lin(contre2)), 1.6)
    a3.lampe((0.5, -3.0, 3.0), bas, (1, 0.9, 0.8), 2.0)


def yeux(x, y, z, r, iris=0x3A2010, blanc=0xF6F2E6, regard=(0, 0), lum=0.0, taille=0.56):
    b, i, n = a3.matiere(blanc, 0.05, verni=1, lum=lum), a3.matiere(iris, 0.08, verni=1, brillant=1, lum=lum), a3.matiere(0x060404, 0.04, verni=1, brillant=1)
    e = a3.lumineux(0xFFFFFF, 3.0)
    for s in (-1, 1):
        a3.boule((s * x, y, z), r, b)
        a3.boule((s * x + regard[0], y + regard[1], z + r * 0.52), r * taille, i)
        a3.boule((s * x + regard[0], y + regard[1], z + r * 0.88), r * taille * 0.52, n, ech=(1, 1, 0.6))
        a3.boule((s * x + regard[0] - r * 0.22, y + regard[1] + r * 0.26, z + r * 1.10), r * 0.13, e)


def lettre(t, coul, bord=0xFFF4DE):
    """Lettre bombée, laquée, sur un liseré crème."""
    a3.neuf(1.0, 384, 36, 0.8)
    d = a3.lettres(t, largeur=1.52 if len(t) > 1 else 1.16, hauteur=1.52, gras=22)
    a3.sculpte(lambda p: p.dessin(d - 0.050, 1.0, 0.10, 0.05, bord), (-0.98, -0.98, -0.12), (0.98, 0.98, 0.12), 190, a3.matiere(sommets=True, rug=0.25, verni=0.7, crasse=0.4, crasse_c=0x4A3018), loc=(0, 0, -0.07))
    a3.sculpte(lambda p: p.dessin(d, 1.0, 0.17, 0.085, coul), (-0.98, -0.98, -0.20), (0.98, 0.98, 0.20), 210, a3.matiere(sommets=True, rug=0.10, verni=1, brillant=1, sss=0.05))
    a3.studio(125, 70, (1, 0.9, 0.7), (0.7, 0.85, 1.0), 26)


# ====================================================================== les trois petits cochons
def cochon(chapeau):
    a3.neuf(0.86, 384, 36, 0.6, centre=(0, 0.06))

    def f(p):
        t = p.boule((0, 0.02, 0), (0.50, 0.47, 0.44), ROSE)
        t = p.plus(t, p.boule((0.25, -0.18, 0.12), (0.25, 0.22, 0.25), ROSE, True), 0.12)
        t = p.plus(t, p.boule((0, -0.30, 0.05), (0.30, 0.20, 0.28), ROSE), 0.10)
        # oreilles tombantes, qui dépassent sous le chapeau
        q = a3.Pate(p.ax, p.y, p.z, p.mat).local((0.55, 0.20, 0.06), 1, 0, 18, -32)
        o = q.boule((0, 0, 0), (0.215, 0.125, 0.050), ROSE)
        o = p.moins(o, q.boule((0.01, -0.005, 0.055), (0.150, 0.075, 0.040)), 0.02, 0xC8566E)
        t = p.plus(t, o, 0.05)
        t = p.plus(t, p.gelule((0, -0.35, -0.08), (0, -0.70, -0.10), 0.27, 0.30, ROSE), 0.08)
        # groin
        g = p.boule((0, -0.10, 0.44), (0.205, 0.150, 0.13), 0xF4A0B0)
        g = p.moins(g, p.boule((0.075, -0.095, 0.585), (0.034, 0.052, 0.05), sym=True), 0.02, 0x7A2A3A)
        t = p.plus(t, g, 0.05)
        # sourire
        r = np.sqrt((p.x / 1.0) ** 2 + (p.y + 0.12) ** 2)
        s = np.sqrt((r - 0.235) ** 2 + (p.z - 0.37) ** 2) - 0.020
        s = np.maximum(s, p.y + 0.24)
        t = p.moins(t, p._c(s.astype(np.float32), 0), 0.03, 0x9A3A4A)
        t = p.plus(t, p.gelule((0.10, 0.27, 0.41), (0.25, 0.26, 0.34), 0.026, 0.018, 0xB4566A, True), 0.02)
        return p.peindre(t, p.boule((0.33, -0.10, 0.34), (0.10, 0.08, 0.12), sym=True), 0xF8687E, 0.10)
    a3.sculpte(f, (-0.84, -0.80, -0.56), (0.84, 0.78, 0.68), 190, a3.matiere(sommets=True, rug=0.42, sss=0.22, verni=0.2, bosses=0.12, bosses_f=40, crasse=0.35, crasse_c=0x7A2A3A, crasse_d=0.12))
    yeux(0.165, 0.10, 0.385, 0.082, 0x3A2010)
    # salopette
    bleu = {"paille": 0xC98A2A, "bois": 0xB02A22, "brique": 0x2F6FC8}[chapeau]

    def h(p):
        t = p.boule((0, -1.0, -0.08), (0.74, 0.42, 0.40), bleu)
        t = p.plus(t, p.gelule((0.30, -0.62, 0.10), (0.34, -0.92, 0.24), 0.07, 0.08, 0xF2EAD8, True), 0.02)
        return t
    a3.sculpte(h, (-0.86, -1.02, -0.55), (0.86, -0.48, 0.45), 130, a3.matiere(sommets=True, rug=0.7, bosses=0.4, bosses_f=50, crasse=0.5))
    if chapeau == "paille":
        m = a3.matiere(0xF0C050, 0.6, bosses=1.0, bosses_f=70, bruit=0.2, bruit_f=30, crasse=0.5, crasse_c=0x5A3208)
        a3.tour([(0, 0.92), (0.34, 0.92), (0.37, 0.90), (0.385, 0.62), (0.70, 0.575), (0.72, 0.555), (0.70, 0.535), (0.36, 0.55), (0, 0.55)], m, rot=(12, 0, -5), loc=(0.02, -0.02, 0.05))
        a3.tour([(0.382, 0.62), (0.396, 0.62), (0.386, 0.74), (0.372, 0.74)], a3.matiere(0xC01A1A, 0.5), rot=(12, 0, -5), loc=(0.02, -0.02, 0.05))
    elif chapeau == "bois":
        def c(p):
            q = p.local((0, 0.56, 0.02), 1, 8, 0, 4)
            t = q.boule((0, 0.02, 0), (0.56, 0.22, 0.50), 0xB8241C)
            t = (np.maximum(t[0], -q.y - 0.06), t[1])
            if p.mat:
                for a, d in ((q.x, 0.21), (q.z, 0.21)):
                    t = p.peindre(t, np.abs((a / d + 0.5) % 1 - 0.5) * d - 0.030, 0x3A0C0A, 0.006)
                    t = p.peindre(t, np.abs((a / d) % 1 - 0.5) * d - 0.008, 0xF0D080, 0.004)
            v = q.boule((0, -0.055, 0.40), (0.34, 0.030, 0.26), 0x8A1812)
            t = p.plus(t, v, 0.02)
            return p.plus(t, q.boule((0, 0.24, 0), 0.05, 0x8A1812), 0.01)
        a3.sculpte(c, (-0.66, 0.30, -0.60), (0.66, 0.96, 0.74), 180, a3.matiere(sommets=True, rug=0.75, bosses=0.6, bosses_f=70, crasse=0.4))
    else:
        casque(0.56, (0, 0.40, -0.02), 1.06)
        # truelle
        a3.extrude([(0.0, 0.34), (0.14, 0.06), (0.10, -0.04), (-0.10, -0.04), (-0.14, 0.06)], -0.02, 0.02, a3.matiere(0xD8DEE4, 0.18, 1), 0.012, loc=(0.62, -0.18, 0.34), rot=(0, 0, -14))
        a3.tube([(0.60, -0.22, 0.34), (0.575, -0.34, 0.36), (0.555, -0.42, 0.36)], 0.022, a3.matiere(0xC0C6CC, 0.2, 1))
        a3.tube([(0.555, -0.42, 0.36), (0.52, -0.66, 0.36)], 0.045, a3.bois())
    lumieres()


def Oreille(p, x, y, z, rz, coul, dedans, l, h, ep=0.07, rx=-12):
    """Oreille en feuille (symétrique) : pointe en haut."""
    q = a3.Pate(p.ax, p.y, p.z, p.mat).local((x, y, z), 1, rx, 0, -rz)
    w = l * np.clip(1.0 - np.clip(q.y / h, -0.6, 1) * 0.75, 0.05, 1.4)
    d = np.sqrt((q.x / np.maximum(w, 1e-3)) ** 2 + (q.z / ep) ** 2 + (np.maximum(np.abs(q.y) - h * 0.55, 0) / (h * 0.45)) ** 2) - 1
    t = p._c((d * min(ep, l) * 0.8).astype(np.float32), coul)
    c = q.boule((0, -0.02, ep * 1.0), (l * 0.62, h * 0.72, ep * 0.9))
    return p.moins(t, c, 0.03, dedans)


def casque(r, c, e=1.0, coul=0xFFC21A, visiere=True, rx=10):
    """Casque de chantier : coque, nervures, visière, bandeau."""
    def f(p):
        q = p.local(c, e, rx)
        t = q.boule((0, 0, 0), (r, r * 0.92, r * 1.02), coul)
        t = (np.maximum(t[0], -q.y), t[1])
        t = p.moins(t, q.boule((0, -0.04, 0), (r * 0.90, r * 0.84, r * 0.92)), 0.01)
        n = np.abs(q.x) - 0.055
        b = q.boule((0, 0, 0), (r * 1.06, r * 0.99, r * 1.08), coul)
        b = (np.maximum(np.maximum(b[0], n), -q.y - 0.01).astype(np.float32), b[1])
        t = p.plus(t, b, 0.03)
        for s in (0.19,):
            b = q.boule((0, 0, 0), (r * 1.03, r * 0.965, r * 1.05), coul)
            b = (np.maximum(np.maximum(b[0], np.abs(np.abs(q.x) - s) - 0.028), -q.y - 0.01).astype(np.float32), b[1])
            t = p.plus(t, b, 0.02)
        a = np.sqrt((q.x / (r * 1.10)) ** 2 + ((q.z - 0.05) / (r * 1.20)) ** 2)
        v = np.maximum((a - 1) * r, np.abs(q.y + 0.012 + 0.05 * np.clip(q.z, 0, 1)) - 0.024)
        v = np.maximum(v, 0.80 * r - np.sqrt(q.x ** 2 + q.z ** 2))
        t = p.plus(t, p._c(v.astype(np.float32), coul), 0.03)
        return p.echelle(t, e)
    k = r * e * 1.4
    a3.sculpte(f, (c[0] - k, c[1] - 0.30 * e, c[2] - k), (c[0] + k, c[1] + k, c[2] + k), 190, a3.matiere(sommets=True, rug=0.16, verni=1, brillant=1, crasse=0.4, crasse_c=0x6A3A00, usure=0.0))


# ====================================================================== le loup
def loup(p, souffle=0.0, c=GRIS):
    clair = 0xC9CCD2
    t = p.boule((0, 0.18, -0.05), (0.44, 0.40, 0.42), c)
    t = p.plus(t, p.boule((0.27, -0.02, 0.08), (0.26, 0.24, 0.26), clair, True), 0.10)          # favoris
    for i in range(4):
        t = p.plus(t, p.gelule((0.36, 0.10 - 0.12 * i, 0.02), (0.60 - 0.05 * i, -0.02 - 0.16 * i, 0.0), 0.09, 0.012, clair if i % 2 else c, True), 0.05)
    t = p.plus(t, p.gelule((0, 0.05, 0.25), (0, -0.045, 0.62), 0.185, 0.115, c), 0.10)            # museau
    b = souffle
    t = p.plus(t, p.gelule((0, -0.13, 0.22), (0, -0.20 - 0.08 * b, 0.52), 0.15, 0.090, clair), 0.05)
    t = p.plus(t, p.gelule((0.06, 0.255, 0.33), (0.27, 0.35, 0.22), 0.055, 0.045, c, True), 0.05)
    t = p.moins(t, p.boule((0.165, 0.205, 0.40), (0.095, 0.060, 0.10), sym=True), 0.04, 0x23262E)
    if b:
        # joues gonflées, bouche en rond
        t = p.plus(t, p.boule((0.25, -0.12, 0.36), (0.235, 0.215, 0.22), clair, True), 0.06)
        t = p.plus(t, p.boule((0, -0.175, 0.60), (0.120, 0.115, 0.13), clair), 0.05)
        t = p.moins(t, p.boule((0, -0.175, 0.74), (0.066, 0.070, 0.16)), 0.025, 0x3A0A0E)
    else:
        t = p.moins(t, p.boule((0, -0.165, 0.52), (0.185, 0.066, 0.26)), 0.02, 0x4A0E14)
    t = p.plus(t, Oreille(p, 0.28, 0.60, -0.06, 12, c, 0x4A4048, 0.155, 0.31, 0.07), 0.05)
    t = p.plus(t, p.gelule((0, -0.35, -0.10), (0, -0.70, -0.12), 0.27, 0.32, c), 0.12)
    for i in range(6):
        a = -0.9 + 0.36 * i
        t = p.plus(t, p.gelule((0.30 * math.sin(a), -0.38, 0.10 * math.cos(a)), (0.40 * math.sin(a), -0.66, 0.24 * math.cos(a)), 0.10, 0.02, clair), 0.05)
    k = 0.0055 * np.sin(np.arctan2(p.ax, p.y - 0.1) * 30 + 5 * np.sin(p.y * 9 + 6 * p.z)) + 0.0045 * np.sin(np.arctan2(p.ax, p.y - 0.1) * 53 + 7 * np.sin(p.y * 7 - 5 * p.z)) + 0.003 * p.bruit(30, 3)
    k = k * (1 - np.exp(-((p.z - 0.60) / 0.16) ** 2))
    t = (t[0] + k.astype(np.float32), t[1])
    n = p.boule((0, 0.005, 0.725), (0.085, 0.062, 0.065), 0x101014)
    return p.plus(t, n, 0.015)


def loup_details(b=0.0):
    m = a3.matiere(0xF6EED8, 0.2, verni=0.7)
    if not b:
        for i in range(8):
            u = (i - 3.5) / 3.5
            l = 0.105 if i in (1, 6) else 0.055
            a3.tour([(0.0, -l), (0.012, -l * 0.6), (0.021, 0)], m, 10, loc=(u * 0.115, -0.118, 0.655 - 0.16 * u * u))
        for i in range(6):
            u = (i - 2.5) / 2.5
            a3.tour([(0.021, 0), (0.012, 0.035), (0.0, 0.055)], m, 10, loc=(u * 0.090, -0.185, 0.60 - 0.13 * u * u))
    j, n = a3.matiere(0xFFC81E, 0.06, verni=1, lum=1.0, brillant=1), a3.matiere(0x050505, 0.05, verni=1)
    for s in (-1, 1):
        a3.boule((s * 0.165, 0.200, 0.335), 0.068, j)
        a3.boule((s * 0.160, 0.198, 0.395), 0.026, n, ech=(0.7, 1.2, 0.5))


def poil():
    return a3.matiere(sommets=True, rug=0.62, bosses=0.7, bosses_f=34, crasse=0.55, crasse_c=0x14161E, crasse_d=0.12)


def symbole_loup():
    a3.neuf(0.80, 384, 36, 0.6, centre=(0, 0.14))
    a3.sculpte(loup, (-0.72, -0.86, -0.56), (0.72, 1.0, 0.82), 210, poil())
    loup_details()
    lumieres(0xFFC24A, 0x6A9AFF, 120, 130)


def buste_loup(souffle):
    a3.neuf(1.0, 512, 40, 0.6, centre=(0, 0.02))
    a3.sculpte(lambda p: loup(p, souffle), (-0.72, -0.95, -0.56), (0.72, 1.0, 0.88), 240, poil())
    loup_details(souffle)

    def corps(p):
        t = p.boule((0, -1.05, -0.12), (0.84, 0.46, 0.42), GRIS)
        t = p.plus(t, p.boule((0.52, -0.80, -0.10), (0.26, 0.20, 0.24), GRIS, True), 0.12)
        t = (t[0] + (0.014 * np.sin(p.x * 40 + 5 * np.sin(p.y * 9))).astype(np.float32), t[1])
        s = p.boule((0, -1.16, -0.06), (0.60, 0.40, 0.46), 0x2C5CB4)
        s = p.plus(s, p.gelule((0.24, -0.62, 0.20), (0.27, -0.95, 0.36), 0.060, 0.070, 0x2C5CB4, True), 0.03)
        return p.plus(t, s, 0.01)
    a3.sculpte(corps, (-1.05, -1.10, -0.62), (1.05, -0.42, 0.5), 180, a3.matiere(sommets=True, rug=0.7, bosses=0.5, bosses_f=44, crasse=0.55))
    o = a3.or_(0.2)
    for s in (-1, 1):
        a3.tour([(0, 0), (0.055, 0), (0.06, 0.02), (0, 0.035)], o, 24, loc=(s * 0.26, -0.80, 0.42), rot=(80, 0, 0))
    lumieres(0xFFC24A, 0x6A9AFF, 120, 150)


# ====================================================================== objets de la ferme
def symbole_casque():
    a3.neuf(0.92, 384, 36, 0.8, centre=(0, 0.02))
    casque(0.62, (0, -0.30, 0), 1.05, rx=13)
    lumieres(0xFFE0A0, 0xFFF0D0, 120, 90, 30)


def lame_scie(coul, coul2, metal=1.0):
    a3.neuf(1.0, 384, 36, 0.8)
    p = []
    n = 24
    for i in range(n):
        a = 2 * math.pi * i / n
        for da, r in ((0.0, 0.70), (0.10, 0.92), (0.155, 0.90), (0.20, 0.72)):
            p.append((r * math.cos(a + da), r * math.sin(a + da)))
    trous = []
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        trous.append([(0.44 * math.cos(a) + 0.055 * math.cos(q), 0.44 * math.sin(a) + 0.055 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 20, endpoint=False)])
    a3.extrude([p] + trous, -0.045, 0.045, a3.matiere(coul, 0.20, metal, usure=0.4, usure_c=0xFFFFFF, usure_r=0.02, crasse=0.3), 0.016)
    a3.tour([(0, 0.05), (0.30, 0.05), (0.31, 0.03), (0.31, -0.03), (0, -0.03)], a3.matiere(coul2, 0.22, 1), 64, rot=(90, 0, 0), loc=(0, 0, 0.02))
    a3.tour([(0, 0.13), (0.10, 0.13), (0.12, 0.11), (0.12, 0.0), (0, 0.0)], a3.or_(0.18), 6, rot=(90, 0, 0), loc=(0, 0, 0.05), lisse=False, biseau=0.012)
    a3.boule((0, 0, 0.16), 0.045, a3.matiere(0x303438, 0.3, 1))
    a3.studio(120, 70, (0.8, 0.9, 1.0), None, 26)


def _maison(murs, toit, porte, fen, chaume=False):
    boites = a3.boite
    # corps, pignon, toit débordant, porte arrondie, fenêtre éclairée
    a3.pose(a3.maille([(-0.52, -0.72, -0.4), (0.52, -0.72, -0.4), (0.52, 0.02, -0.4), (0, 0.58, -0.4), (-0.52, 0.02, -0.4),
                       (-0.52, -0.72, 0.36), (0.52, -0.72, 0.36), (0.52, 0.02, 0.36), (0, 0.58, 0.36), (-0.52, 0.02, 0.36)],
                      [(5, 6, 7, 8, 9), (4, 3, 2, 1, 0), (0, 1, 6, 5), (1, 2, 7, 6), (4, 0, 5, 9), (2, 3, 8, 7), (3, 4, 9, 8)]), murs, biseau=0.015)
    for s in (-1, 1):
        a = math.degrees(math.atan2(0.56, 0.52))
        o = boites(-0.05, -0.055, -0.52, 0.86, 0.055, 0.56, toit, 0.03)
        o.location = (0, 0.66, 0)
        o.rotation_euler = (0, 0, math.radians(-a if s > 0 else 180 + a))
    boites(-0.07, 0.60, -0.52, 0.07, 0.735, 0.56, toit, 0.04)
    b = a3.bois(0x7A4A22, 0x3A200E) if porte is None else porte
    a3.extrude([(-0.17, -0.72), (0.17, -0.72), (0.17, -0.28), (0.12, -0.17), (0, -0.12), (-0.12, -0.17), (-0.17, -0.28)], 0.34, 0.40, b, 0.015)
    a3.boule((0.10, -0.42, 0.42), 0.025, a3.or_(0.2))
    for s in (-1, 1):
        boites(s * 0.35 - 0.10, -0.38, 0.35, s * 0.35 + 0.10, -0.14, 0.40, a3.matiere(0xF4EAD0, 0.5), 0.012)
        boites(s * 0.35 - 0.075, -0.355, 0.38, s * 0.35 + 0.075, -0.165, 0.405, a3.lumineux(0xFFC850, 2.2), 0.004)
        boites(s * 0.35 - 0.010, -0.36, 0.40, s * 0.35 + 0.010, -0.16, 0.412, a3.matiere(0xF4EAD0, 0.5), 0.002)
    boites(-0.09, 0.06, 0.35, 0.09, 0.24, 0.40, a3.lumineux(0xFFC850, 2.2), 0.02)


def maison_paille():
    a3.neuf(1.0, 384, 36, 0.7, centre=(0, 0.02))
    m = a3.bois(0xF2C044, 0x9A6A14, 0.7, (9, 0.8, 9), 0.0)
    t = a3.bois(0xE8B030, 0x7A4E0C, 0.7, (9, 0.9, 1.2), 0.0)
    _maison(m, t, None, None)
    r = np.random.RandomState(2)
    c = a3.matiere(0xF6CC58, 0.6)
    for i in range(90):
        s = r.choice((-1, 1))
        u = r.uniform(0.05, 0.86)
        x, y = s * u * 0.68, 0.70 - u * 0.735
        a3.tube([(x, y, 0.54), (x + s * 0.05, y - 0.07 - 0.05 * r.rand(), 0.60 + 0.05 * r.rand())], 0.010, c, 6, 2)
    a3.tube([(-0.55, -0.30, 0.38), (-0.2, -0.28, 0.40), (-0.18, -0.28, 0.40)], 0.02, a3.matiere(0xA8642A, 0.7), 8, 3)
    lumieres()


def maison_bois():
    a3.neuf(1.0, 384, 36, 0.7, centre=(0, 0.02))
    _maison(a3.bois(0xC07A3A, 0x5E3014, 0.55, (0.9, 7, 7)), a3.bois(0x8A4E24, 0x3E1E0C, 0.6, (1.2, 6, 1.2)), a3.bois(0x5A3216, 0x2A1408), None)
    b = a3.bois(0xD0884A, 0x6A3818, 0.5, (0.9, 6, 6))
    for i in range(7):
        y = -0.66 + 0.108 * i
        for s in (-1, 1):
            a3.tube([(s * 0.60, y, 0.40), (s * 0.20, y, 0.40)] if y < -0.10 else [(s * 0.60, y, 0.40), (s * 0.10, y, 0.40)], 0.046, b, 12, 2)
    lumieres()


def briques(coul=0xB4402C, joint=0xE0D2BE):
    import bpy
    m = a3.matiere(coul, 0.7)
    n, l = m.node_tree.nodes, m.node_tree.links
    bs = n["Principled BSDF"]
    co, mp, br = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexBrick")
    l.new(co.outputs["Object"], mp.inputs[0])
    l.new(mp.outputs[0], br.inputs["Vector"])
    br.inputs["Color1"].default_value = (*a3.lin(coul), 1)
    br.inputs["Color2"].default_value = (*a3.lin(0xCC5A3C), 1)
    br.inputs["Mortar"].default_value = (*a3.lin(joint), 1)
    br.inputs["Scale"].default_value = 3.2
    br.inputs["Mortar Size"].default_value = 0.022
    l.new(br.outputs["Color"], bs.inputs["Base Color"])
    bu = n.new("ShaderNodeBump")
    bu.inputs["Strength"].default_value = 0.6
    bu.inputs["Distance"].default_value = 0.02
    bu.invert = True
    l.new(br.outputs["Fac"], bu.inputs["Height"])
    l.new(bu.outputs[0], bs.inputs["Normal"])
    return m


def maison_brique():
    a3.neuf(1.0, 384, 36, 0.7, centre=(0, 0.02))
    _maison(briques(), a3.matiere(0x4A5260, 0.6, bosses=0.8, bosses_f=22, crasse=0.4), a3.bois(0x2E6A3A, 0x143A1C), None)
    a3.boite(0.30, 0.42, -0.2, 0.48, 0.86, 0.02, briques(), 0.01)
    a3.boite(0.27, 0.84, -0.23, 0.51, 0.90, 0.05, a3.matiere(0xD8CCB8, 0.6), 0.01)
    lumieres()


# ====================================================================== la niche
def os_():
    a3.neuf(1.0, 384, 36, 0.8)

    def f(p):
        q = p.local((0, 0.10, 0), 1, 0, 0, 34)
        t = q.gelule((-0.42, 0, 0), (0.42, 0, 0), 0.135, None, 0xF4EAD2)
        t = (t[0] + 0.03 * np.exp(-(q.x / 0.22) ** 2).astype(np.float32), t[1])
        for s in (-1, 1):
            for d in (-1, 1):
                t = p.plus(t, q.boule((s * 0.60, d * 0.135, 0), (0.185, 0.165, 0.165), 0xF4EAD2), 0.06)
        return (t[0] + 0.006 * p.bruit(14, 2).astype(np.float32), t[1])
    a3.sculpte(f, (-0.95, -0.72, -0.24), (0.95, 0.92, 0.24), 190, a3.matiere(sommets=True, rug=0.3, verni=0.6, bosses=0.2, bosses_f=24, crasse=0.5, crasse_c=0x8A5A2A, crasse_d=0.16, sss=0.1, sss_c=(1, 0.7, 0.4)))
    a3.penche(8)
    lumieres()


def collier():
    a3.neuf(1.0, 384, 36, 0.8, centre=(0, -0.02))
    r = a3.matiere(0xC41A1E, 0.32, verni=0.4, bosses=0.35, bosses_f=40, crasse=0.4, usure=0.2, usure_c=0xE88A7A)
    o = a3.or_(0.16)
    a3.tore(0.60, 0.10, r, 128, 20, 1.9, loc=(0, 0.14, 0), rot=(-62, 0, 0), ech=(1.12, 1.0, 1.0))
    for k in range(15):
        a = math.radians(24 * k + 6)
        x, z = 0.69 * 1.12 * math.cos(a), 0.69 * math.sin(a)
        c, s = math.cos(math.radians(-62)), math.sin(math.radians(-62))
        y0, z0 = 0.69 * math.sin(a), 0.0
        if math.sin(a) > -0.99:
            a3.boule((x, 0.14 + y0 * c, y0 * s), 0.052, o)
    # anneau et médaille
    a3.tore(0.085, 0.022, o, 40, 12, loc=(0, -0.26, 0.64))
    a3.tour([(0, 0.05), (0.27, 0.05), (0.29, 0.03), (0.29, -0.03), (0.27, -0.05), (0, -0.05)], o, 64, loc=(0, -0.60, 0.62), rot=(90, 0, 0))
    e = a3.matiere(0x8A5A10, 0.4, 1)
    a3.boule((0, -0.655, 0.675), 0.095, e, ech=(1.1, 0.85, 0.2))
    for dx, dy, q in ((-0.105, 0.015, 0.045), (-0.040, 0.085, 0.048), (0.040, 0.085, 0.048), (0.105, 0.015, 0.045)):
        a3.boule((dx, -0.585 + dy, 0.675), q, e, ech=(0.85, 1.15, 0.25))
    lumieres()


def chien(race, demi=0.84, taille=384, gueule=0.0, corps=None):
    """Tête de chien. race : (poil, clair, longueur du museau, oreilles, largeur, taches)."""
    R = dict(teckel=(0x8E4E22, 0xC98A4A, 0.62, "longues", 0.84, None), beagle=(0x9A5A2A, 0xF4EEE2, 0.52, "tombantes", 0.94, "beagle"), boxer=(0xB8804A, 0xF0E4D0, 0.30, "pliees", 1.08, "boxer"),
             berger=(0x1C1A1C, 0xC07A34, 0.60, "droites", 0.92, "berger"), garde=(0x17171B, 0xB4682C, 0.66, "droites", 0.88, "garde"))[race]
    poil_c, clair, mu, oreilles, large, motif = R
    b = gueule
    zn = 0.24 + mu * 0.72

    def f(p):
        t = p.boule((0, 0.20, -0.04), (0.42 * large, 0.38, 0.40), poil_c)
        t = p.plus(t, p.boule((0.20 * large, -0.02, 0.10), (0.22, 0.22, 0.24), poil_c, True), 0.12)
        t = p.plus(t, p.gelule((0, 0.03, 0.22), (0, -0.05, zn), 0.195 * large, 0.125 * large, poil_c), 0.10)
        t = p.plus(t, p.boule((0.075 * large, -0.125, zn - 0.05), (0.105 * large, 0.095, 0.13), poil_c, True), 0.05)     # babines
        m = p.gelule((0, -0.18 - 0.05 * b, 0.18), (0, -0.215 - 0.22 * b, zn - 0.10), 0.13 * large, 0.080 * large, poil_c)
        t = p.plus(t, m, 0.04)
        if b:
            t = p.moins(t, p.gelule((0, -0.19 - 0.08 * b, 0.36), (0, -0.20 - 0.10 * b, zn + 0.04), 0.075, 0.095), 0.03, 0x5A1018)
        else:
            t = p.moins(t, p.gelule((-0.12 * large, -0.200, zn - 0.02), (0.12 * large, -0.200, zn - 0.02), 0.012), 0.03, 0x201010)
            t = p.moins(t, p.gelule((0, -0.09, zn + 0.065), (0, -0.20, zn + 0.045), 0.010), 0.02, 0x201010)
        t = p.plus(t, p.gelule((0.07, 0.285, 0.31), (0.22 * large, 0.30, 0.25), 0.050, 0.035, poil_c, True), 0.05)
        t = p.moins(t, p.boule((0.155 * large, 0.175, 0.40), (0.075, 0.060, 0.08), sym=True), 0.04, 0x140E0C)
        t = p.plus(t, p.gelule((0, -0.30, -0.10), (0, -0.85, -0.12), 0.27 * large, 0.36 * large, poil_c), 0.12)
        if oreilles == "droites":
            t = p.plus(t, Oreille(p, 0.27 * large, 0.60, -0.10, 9, poil_c, 0x6A4A44, 0.135, 0.31, 0.06), 0.05)
        elif oreilles == "pliees":
            o = p.gelule((0.33, 0.44, -0.06), (0.50, 0.40, 0.02), 0.10, 0.08, poil_c, True)
            o = p.plus(o, p.gelule((0.48, 0.42, 0.04), (0.47, 0.24, 0.14), 0.075, 0.035, poil_c, True), 0.04)
            t = p.plus(t, o, 0.04)
        else:
            l = 0.62 if oreilles == "longues" else 0.44
            e = np.clip((0.36 - p.y) / l, 0, 1)
            q = a3.Pate(p.ax, p.y, p.z, p.mat)
            o = q.gelule((0.40 * large, 0.34, -0.06), (0.52 * large, 0.34 - l, 0.02), 0.085, 0.135, poil_c)
            o = p.inter(o, q.boule((0.49 * large, 0.10, -0.02), (0.20, 0.60, 0.115), poil_c))
            t = p.plus(t, o, 0.035)
        k = 0.0045 * np.sin(np.arctan2(p.ax, p.y + 0.05) * 34 + 5 * np.sin(p.y * 9 + 6 * p.z)) + 0.004 * np.sin(p.y * 46 + 5 * np.sin(p.ax * 11 + 4 * p.z)) + 0.003 * p.bruit(34, 5)
        t = (t[0] + (k * (1 - np.exp(-((p.z - zn) / 0.14) ** 2))).astype(np.float32), t[1])
        if p.mat:
            if motif == "beagle":
                t = p.peindre(t, np.minimum(p.ax - 0.055 - 0.10 * np.clip(0.2 - p.y, 0, 1), 0.30 - p.z + 0.35 * np.clip(p.y - 0.05, 0, 1)), clair, 0.02)
                t = p.peindre(t, p.y + 0.46, clair, 0.05)
            elif motif == "boxer":
                t = p.peindre(t, p.boule((0, -0.12, zn - 0.02), (0.24, 0.17, 0.24)), 0x241814, 0.03)
                t = p.peindre(t, np.maximum(p.ax - 0.05, 0.10 - p.y), clair, 0.02)
                t = p.peindre(t, np.maximum(p.ax - 0.17, p.y + 0.44), clair, 0.04)
            elif motif in ("berger", "garde"):
                t = p.peindre(t, p.boule((0.15, -0.14, zn - 0.10), (0.115, 0.125, 0.26), sym=True), clair, 0.03)
                t = p.peindre(t, p.boule((0.155 * large, 0.305, 0.30), (0.055, 0.035, 0.10), sym=True), clair, 0.015)
                t = p.peindre(t, p.boule((0.26, -0.10, 0.20), (0.13, 0.12, 0.20), sym=True), clair, 0.05)
                t = p.peindre(t, np.maximum(p.ax - 0.20, p.y + 0.42), clair, 0.05)
            else:
                t = p.peindre(t, p.boule((0, -0.12, zn - 0.05), (0.17, 0.12, 0.26)), clair, 0.05)
                t = p.peindre(t, p.boule((0.155 * large, 0.29, 0.30), (0.05, 0.03, 0.10), sym=True), clair, 0.02)
        return p.plus(t, p.boule((0, 0.015, zn + 0.085), (0.088, 0.066, 0.060), 0x0C0A0C), 0.012)
    a3.neuf(demi, taille, 36, 0.6, centre=(0, 0.10 if taille < 500 else 0.0))
    a3.sculpte(f, (-0.76, -0.92, -0.56), (0.76, 1.0, 0.98), 220, poil())
    yeux(0.155 * large, 0.180, 0.345, 0.066, 0x7A4214 if race != "garde" else 0xE8A01E, blanc=0xF0E8DA, taille=0.72, lum=0.25 if race == "garde" else 0.0)
    a3.boule((-0.03, 0.045, zn + 0.142), 0.016, a3.lumineux(0xFFFFFF, 2.5), ech=(1.6, 0.7, 0.5))
    if b:
        d = a3.matiere(0xF6EED8, 0.2, verni=0.7)
        for i in range(6):
            u = (i - 2.5) / 2.5
            l = 0.085 if i in (0, 5) else 0.035
            a3.tour([(0.0, -l), (0.013, -l * 0.5), (0.022, 0)], d, 10, loc=(u * 0.085, -0.165, zn + 0.035 - 0.08 * u * u))
            a3.tour([(0.021, 0), (0.012, l * 0.5), (0.0, l * 0.9)], d, 10, loc=(u * 0.072, -0.385, zn - 0.055 - 0.07 * u * u))
        a3.boule((0, -0.33, zn - 0.10), 1, a3.matiere(0xE0506A, 0.15, verni=1), ech=(0.062, 0.028, 0.17), rot=(14, 0, 0))
    if race == "garde":
        c = a3.matiere(0x7A1014, 0.35, verni=0.4)
        a3.tore(0.33, 0.065, c, 96, 16, 1.6, loc=(0, -0.50, -0.06), rot=(-78, 0, 0), ech=(1, 1.1, 1))
        ac = a3.matiere(0xE0E4E8, 0.14, 1)
        for k in range(9):
            a = math.radians(180 + 22.5 * k)
            x, z = 0.385 * math.cos(a), -0.40 * math.sin(a)
            a3.tour([(0.0, 0.15), (0.040, 0.0)], ac, 16, loc=(x, -0.50 - 0.05 * abs(math.sin(a)), z - 0.04), rot=(90 * abs(math.sin(a)), 0, -90 * math.cos(a) * 0.9))
        a3.sculpte(lambda p: p.peindre((lambda t: (t[0] + 0.008 * p.bruit(26, 4).astype(np.float32), t[1]))(p.plus(p.boule((0, -1.05, -0.14), (0.76, 0.46, 0.42), poil_c), p.boule((0.48, -0.80, -0.10), (0.26, 0.24, 0.26), poil_c, True), 0.12)),
                                         p.boule((0.15, -0.88, 0.24), (0.13, 0.14, 0.2), sym=True), clair, 0.05), (-1.0, -1.12, -0.62), (1.0, -0.46, 0.45), 170, poil())
    lumieres(0xFFC88A, 0x8AC0FF, 125, 150 if race in ("berger", "garde") else 100)


def niche(mult):
    """Maison de chien au toit rouge ; pastille xN."""
    a3.neuf(1.0, 384, 36, 0.7, centre=(0, 0.0))
    m, t = a3.bois(0x3F7FC8, 0x1C4680, 0.5, (7, 0.8, 7)), a3.matiere(0xC42420, 0.4, verni=0.4, bosses=0.5, bosses_f=16, crasse=0.4)
    a3.pose(a3.maille([(-0.56, -0.78, -0.4), (0.56, -0.78, -0.4), (0.56, -0.02, -0.4), (0, 0.50, -0.4), (-0.56, -0.02, -0.4),
                       (-0.56, -0.78, 0.36), (0.56, -0.78, 0.36), (0.56, -0.02, 0.36), (0, 0.50, 0.36), (-0.56, -0.02, 0.36)],
                      [(5, 6, 7, 8, 9), (4, 3, 2, 1, 0), (0, 1, 6, 5), (1, 2, 7, 6), (4, 0, 5, 9), (2, 3, 8, 7), (3, 4, 9, 8)]), m, biseau=0.015)
    for s in (-1, 1):
        a = math.degrees(math.atan2(0.52, 0.56))
        o = a3.boite(-0.05, -0.05, -0.50, 0.92, 0.05, 0.54, t, 0.025)
        o.location = (0, 0.57, 0)
        o.rotation_euler = (0, 0, math.radians(-a if s > 0 else 180 + a))
    ar = [(-0.25, -0.78), (0.25, -0.78), (0.25, -0.34)] + [(0.25 * math.cos(math.radians(q)), -0.34 + 0.25 * math.sin(math.radians(q))) for q in range(15, 180, 15)] + [(-0.25, -0.34)]
    a3.extrude([(x * 1.2, y * 1.0 + (0.05 if y > -0.7 else 0)) for x, y in ar], 0.35, 0.40, a3.matiere(0xF2EAD8, 0.4, verni=0.3), 0.012)
    a3.extrude(ar, 0.37, 0.415, a3.matiere(0x0A0C12, 0.9), 0.004)
    e = a3.lumineux(0xFFC81E, 3.0)
    for s in (-1, 1):
        a3.boule((s * 0.075, -0.40, 0.42), 0.032, e, ech=(1.2, 0.8, 0.4))
    c = 0x1E5CE0 if mult == 2 else 0xE02A1E
    a3.tour([(0, 0.05), (0.32, 0.05), (0.35, 0.03), (0.35, -0.03), (0, -0.03)], a3.or_(0.16), 64, loc=(0.52, 0.46, 0.62), rot=(90, 0, 0))
    a3.tour([(0, 0.08), (0.27, 0.08), (0.30, 0.05), (0, 0.05)], a3.matiere(c, 0.1, verni=1, lum=0.25), 64, loc=(0.52, 0.46, 0.62), rot=(90, 0, 0))
    a3.texte3d("x%d" % mult, a3.OSWALD, 0.36, a3.matiere(0xFFFFFF, 0.2, verni=1, lum=0.35), 0.02, 0.012, loc=(0.52, 0.46, 0.73))
    lumieres()


def patte_forme(p, coul, dz=0.0):
    t = p.boule((0, -0.24, dz), (0.40, 0.33, 0.17), coul)
    t = p.plus(t, p.boule((0.19, -0.36, dz), (0.20, 0.19, 0.15), coul, True), 0.08)
    for x, y, a, b in ((0.52, 0.10, 0.145, 0.195), (0.20, 0.40, 0.155, 0.215)):
        t = p.plus(t, p.boule((x, y, dz), (a, b, 0.13), coul, True), 0.0)
    return t


def patte_or():
    a3.neuf(0.92, 384, 40, 0.8)
    a3.sculpte(lambda p: patte_forme(p, 0xFFFFFF), (-0.75, -0.65, -0.22), (0.75, 0.68, 0.22), 190, a3.or_(0.15, 0xFFB428, crasse=0.3, crasse_c=0x6A3000))
    lumieres(0xFFF0C0, 0xFFE0A0, 130, 110, 30)


def cadenas():
    a3.neuf(1.0, 384, 40, 0.8)
    a3.tube([(-0.36, 0.0, 0), (-0.36, 0.36, 0), (-0.25, 0.66, 0), (0, 0.78, 0), (0.25, 0.66, 0), (0.36, 0.36, 0), (0.36, 0.0, 0)], 0.095, a3.matiere(0xD0D6DC, 0.12, 1), 20)
    a3.boite(-0.60, -0.86, -0.20, 0.60, 0.16, 0.20, a3.or_(0.20, 0xFFB62E, crasse=0.3), 0.10, 5)
    a3.boite(-0.50, -0.76, 0.17, 0.50, 0.06, 0.235, a3.or_(0.28, 0xF0A018), 0.05, 4)
    n = a3.matiere(0x0A0806, 0.7)
    a3.tour([(0, 0.02), (0.125, 0.02), (0.125, 0), (0, 0)], n, 40, loc=(0, -0.26, 0.225), rot=(90, 0, 0))
    a3.extrude([(-0.055, -0.28), (0.055, -0.28), (0.09, -0.60), (-0.09, -0.60)], 0.225, 0.245, n, 0.006)
    a3.tore(0.165, 0.030, a3.or_(0.15), 48, 12, loc=(0, -0.26, 0.235))
    for x in (-0.47, 0.47):
        for y in (-0.72, 0.03):
            a3.boule((x, y, 0.20), 0.038, a3.or_(0.15))
    lumieres(0xFFF0C0, 0xFFE0A0, 130, 100, 30)


def cadre(genre):
    """Cadre carré posé autour d'un symbole : paille liée, planches chevillées ou briques."""
    a3.neuf(1.0, 384, 36, 0.8)
    e, i = 0.95, 0.60
    m = (e + i) / 2
    if genre == "paille":
        r = np.random.RandomState(4)
        mats = [a3.matiere(c, 0.55) for c in (0xF6CC58, 0xE2AE34, 0xFFDC80, 0xC98E22)]
        for cote in range(4):
            for k in range(46):
                u0 = r.uniform(-e, e - 0.5)
                l, d, z = r.uniform(0.5, 1.0), r.uniform(-0.15, 0.15), 0.13 * math.sqrt(max(0, 1 - (r.uniform(-1, 1)) ** 2))
                pts = [(u0, m + d, z), (min(e, u0 + l / 2), m + d + r.uniform(-0.02, 0.02), z + 0.01), (min(e, u0 + l), m + d + r.uniform(-0.03, 0.03), z)]
                a = math.radians(90 * cote)
                a3.tube([(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), q) for x, y, q in pts], 0.021, mats[k % 4], 7, 3)
        c = a3.matiere(0xA8281E, 0.6)
        for cote in range(4):
            a = math.radians(90 * cote)
            for u in (-0.42, 0.42):
                pts = [(u + 0.02 * math.sin(q), m + 0.185 * math.cos(q), 0.15 * math.sin(q)) for q in np.linspace(0, math.pi, 9)]
                a3.tube([(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), q) for x, y, q in pts], 0.030, c, 8, 3)
    elif genre == "bois":
        b = a3.bois(0xB9743A, 0x5A2E14, 0.45, (0.9, 7, 7))
        v = a3.bois(0xA9662F, 0x4E2812, 0.45, (7, 0.9, 7))
        for s in (-1, 1):
            a3.boite(s * m - 0.165, -0.74, -0.08, s * m + 0.165, 0.74, 0.10, v, 0.03)
            a3.boite(-e, s * m - 0.17, -0.02, e, s * m + 0.17, 0.17, b, 0.035)
            for t in (-1, 1):
                a3.tour([(0, 0), (0.055, 0), (0.05, 0.03), (0, 0.04)], a3.matiere(0xE8C060, 0.2, 1), 20, loc=(t * m, s * m, 0.165), rot=(90, 0, 0))
    else:
        b, j = [a3.matiere(c, 0.62, bosses=0.4, bosses_f=26) for c in (0xB4442E, 0xC8563A, 0xA03A28)], a3.matiere(0xD8CCB8, 0.8)
        for s in (-1, 1):
            a3.boite(s * m - 0.165, -e + 0.01, -0.08, s * m + 0.165, e - 0.01, 0.07, j, 0.01)
            a3.boite(-e + 0.01, s * m - 0.165, -0.08, e - 0.01, s * m + 0.165, 0.07, j, 0.01)
        k = 0
        h = 1.90 / 15
        for n in range(15):
            y0 = -e + n * h
            x, dec = -e, (n % 2) * 0.12
            while x < e - 0.01:
                l = 0.24 if x > -e else 0.24 - dec
                x1 = min(e, x + l)
                for (xa, xb) in ((x, x1),):
                    if abs((y0 + h / 2)) < i:
                        # rien dans l'ouverture : la brique s'arrête au bord
                        if xa > -i and xb < i:
                            xa = xb = 0
                        elif xa < -i < xb:
                            xb = -i
                        elif xa < i < xb:
                            xa = i
                    if xb - xa > 0.03:
                        a3.boite(xa + 0.008, y0 + 0.009, -0.05, xb - 0.008, y0 + h - 0.009, 0.115, b[k % 3], 0.014, 2)
                        k += 1
                x = x1
    lumieres()


def titre(t, coul, bord, haut=0.36, larg=1.50, lum=0.10):
    """Titre en grosses lettres bombées, image 1024 x 320."""
    a3.neuf(1.0, 1024, 40, 0.8, haut=320 / 1024)
    d = a3.lettres(t, largeur=larg, hauteur=haut, gras=14, taille=2048)
    a3.sculpte(lambda p: p.dessin(d - 0.017, 1.0, 0.035, 0.018, bord), (-0.92, -0.26, -0.05), (0.92, 0.26, 0.05), 480, a3.matiere(sommets=True, rug=0.25, verni=0.7, crasse=0.3), loc=(0, 0, -0.03))
    a3.sculpte(lambda p: p.dessin(d, 1.0, 0.070, 0.030, coul), (-0.92, -0.26, -0.09), (0.92, 0.26, 0.09), 520, a3.matiere(sommets=True, rug=0.12, verni=1, brillant=1, lum=lum))
    a3.studio(130, 80, (1, 0.9, 0.7), (0.7, 0.85, 1.0), 26)


NOMS = dict(cadre_paille=lambda: cadre("paille"), cadre_bois=lambda: cadre("bois"), cadre_brique=lambda: cadre("brique"), titre_loup=lambda: titre("SOUFFLE DU LOUP", 0xFF9A1E, 0xFFF0C8, 0.30, 1.62),
            titre_niche=lambda: titre("LA NICHE", 0xFFFFFF, 0x2A5AB0, 0.34, 1.10), l10=lambda: lettre("10", 0x2F86F0), lj=lambda: lettre("J", 0x2FB83A), lq=lambda: lettre("Q", 0xE0469A), lk=lambda: lettre("K", 0xF08A14), la=lambda: lettre("A", 0xE0242A),
            cochon_paille=lambda: cochon("paille"), cochon_bois=lambda: cochon("bois"), cochon_brique=lambda: cochon("brique"), loup=symbole_loup, loup_a=lambda: buste_loup(0.0), loup_b=lambda: buste_loup(1.0),
            casque=symbole_casque, scie=lambda: lame_scie(0x5AA8F0, 0xC8DCF0), scie_or=lambda: lame_scie(0xFFB62A, 0xFFE08A), maison_paille=maison_paille, maison_bois=maison_bois, maison_brique=maison_brique,
            os=os_, collier=collier, teckel=lambda: chien("teckel"), beagle=lambda: chien("beagle"), boxer=lambda: chien("boxer"), berger=lambda: chien("berger"),
            garde_a=lambda: chien("garde", 1.0, 512), garde_b=lambda: chien("garde", 1.0, 512, 1.0), niche2=lambda: niche(2), niche3=lambda: niche(3), patte=patte_or, cadenas=cadenas)


def main():
    sortie = sys.argv[1]
    for n in sys.argv[2:] or NOMS:
        try:
            NOMS[n]()
            a3.rendre("%s/%s.png" % (sortie, n))
        except Exception as e:  # noqa: BLE001 (on continue avec les suivants)
            import traceback
            traceback.print_exc()
            print("RATE", n, e, flush=True)


if __name__ == "__main__":
    main()
