"""Décors de la carte, suite (24/12) : fenêtres ajourées, fûts, jarres, lanternes, lustre."""
import math

import numpy as np

from aides import alea, noir
from base import mat
from facettes import ObjetF
from tours import adouci, bandes, disque, poser_facettes, tourne


# =============================================================================================== fenêtres ajourées
def fenetre(sorte):
    """claustra (pierre), moucharabieh (bois tourné), moucharabieh_blanc (bois peint, cadre bleu). Treillis de face (clair) et vu en enfilade (sombre), cadre."""
    o = ObjetF("fenetre_" + sorte, (128, 128))

    def m_t(A):
        if sorte == "claustra":
            return mat(A, "pierre", "beton", teinte=(1.0, 0.96, 0.87), val=5.6, photo="Concrete042A", echelle=15.0, sat=0.7, crasse=0.50, arete=1.18, distance=1.5)
        if sorte == "moucharabieh":
            return mat(A, "bois_t", "bois_brut", val=0.92, sat=1.0, teinte=(1.0, 0.68, 0.42), photo="Wood049", echelle=16.0, usure=0.9, crasse=0.8, variation=0.12)
        return mat(A, "blanc_t", "peint_rouille", (0.80, 0.785, 0.73), 0.14, crasse=0.45, taille=2.2, rouille=(0.30, 0.19, 0.105), coeur=(0.17, 0.10, 0.055), usure=0.3, coulures=0.3)

    def m_c(A):
        if sorte == "claustra":
            return m_t(A)
        if sorte == "moucharabieh":
            return mat(A, "bois_c", "bois_brut", val=0.72, sat=1.1, teinte=(1.0, 0.64, 0.38), photo="Wood049", echelle=12.0, usure=0.9, crasse=0.7)
        return mat(A, "bleu_c", "peint_rouille", (0.200, 0.390, 0.510), 0.26, crasse=0.65, taille=2.4, rouille=(0.30, 0.19, 0.105), coeur=(0.17, 0.10, 0.055), usure=0.3, coulures=0.3)

    def treillis(A):
        """Même dessin qu'avant : quatre étoiles à huit branches et un jour au milieu (pierre) ; quatre montants et six traverses, nœuds aux croisements (bois)."""
        m = m_t(A)
        if sorte == "claustra":
            etoile = lambda cx, cy: [(cx + r_ * math.cos(math.pi * i / 8), cy + r_ * math.sin(math.pi * i / 8)) for i in range(16) for r_ in ((2.85 if i % 4 == 0 else 3.05) if i % 2 == 0 else 1.62,)]
            trous = [etoile(cx, cy) for cx in (4.5, 11.5) for cy in (4.5, 11.5)] + [[(8 + 1.25 * math.cos(math.pi * i / 4 + math.pi / 8), 8 + 1.25 * math.sin(math.pi * i / 4 + math.pi / 8)) for i in range(8)]]
            A.profil([(-1, -1), (17, -1), (17, 17), (-1, 17)], "z", 6.6, 2.8, m, trous=trous, biseau=0.20)
            for cx in (4.5, 11.5):                                                             # filet gravé autour de chaque étoile
                for cy in (4.5, 11.5):
                    A.tube([(x_ * 1.0, y_, 6.60) for x_, y_ in [(cx + (u - cx) * 1.13, cy + (v - cy) * 1.13) for u, v in etoile(cx, cy)]], 0.09, m, 8, ferme=True)
        else:
            ys = [0.5 + 3 * k for k in range(-1, 7)]
            for x in (3.5, 6.5, 9.5, 12.5):
                prof = [(0.44, -4.0)]
                for y in ys:
                    prof += [(0.44, y - 1.18), (0.60, y - 1.02), (0.60, y - 0.86), (0.46, y - 0.72), (0.74, y - 0.42), (0.80, y), (0.74, y + 0.42), (0.46, y + 0.72), (0.60, y + 0.86), (0.60, y + 1.02), (0.44, y + 1.18)]
                tourne(A, prof[::-1], m, 26, (x, 8.0))
            for y in ys:
                for x0, x1 in ((-1, 3.5), (3.5, 6.5), (6.5, 9.5), (9.5, 12.5), (12.5, 17)):
                    A.cylindre((x0 + (0.5 if x0 > 0 else 0), y, 8), (x1 - (0.5 if x1 < 16 else 0), y, 8), 0.42, m, 18)
                    for q in ([x0 + 0.94] if x0 > 0 else []) + ([x1 - 0.94] if x1 < 16 else []):
                        A.cylindre((q - 0.09, y, 8), (q + 0.09, y, 8), 0.58, m, 18, 0.05)
    o.D("treillis", treillis)

    def cadre(A):
        m = m_c(A)
        for x in (0, 15):
            A.boite((x + 0.02, -1, 6.02), (x + 0.98, 17, 9.98), m, 0.14, 3, "y")
        for y in (24, 39):                                                                     # traverse photographiée à part, au-dessus
            A.boite((0.02, y + 0.02, 6.02), (15.98, y + 0.98, 9.98), m, 0.14, 3, "x")
    o.D("cadre", cadre)
    a = dict(sol=False)
    N = lambda z, y0=0, y1=16, x0=0, x1=16: [(x1, y1, z), (x1, y0, z), (x0, y0, z), (x0, y1, z)]
    o.F("treillis", N(6.5), avec=("treillis",), sans=("cadre",), devant=0.6, ajour=True, **a)
    o.F("ombre", N(6.5), avec=("treillis",), sans=("cadre",), devant=0.6, ajour=True, densite=0.5, gain=0.42, **a)
    o.F("montant", N(6.0, x1=1), avec=("cadre",), sans=("treillis",), devant=0.4, **a)
    o.F("chant", [(0, 16, 6), (0, 0, 6), (0, 0, 10), (0, 16, 10)], avec=("cadre",), sans=("treillis",), devant=0.4, **a)
    o.F("traverse", N(6.0, 24, 25), avec=("cadre",), sans=("treillis",), devant=0.4, **a)
    o.F("dessus", [(0, 25, 6), (0, 25, 10), (16, 25, 10), (16, 25, 6)], avec=("cadre",), sans=("treillis",), devant=0.4, **a)
    o.reglage = {"accent": 0.20, "plancher": 0.30}
    return o


# =============================================================================================== fûts
FUT_R, FUT_H, FUT_N = 6.4, 16.3, 12


def fut_points():
    P = bandes("f", [(FUT_R, FUT_H), (FUT_R, 0.0)], FUT_N)
    P.update(disque("h", FUT_R, FUT_H, FUT_N))
    return P


def fut():
    """Fût jaune à déchets : deux nervures, couvercle à bondes, trèfle noir au pochoir, rouille, coulures. Debout et renversé, même image."""
    o = ObjetF("fut", (192, 128))
    R = FUT_R * 0.985

    def kaki_f(A):
        return mat(A, "kaki_f", "peint_rouille", (0.150, 0.128, 0.052), 0.32, crasse=0.7, taille=2.2, usure=0.9)

    def detail(A):
        j = mat(A, "jaune", "peint_rouille", (0.70, 0.415, 0.020), 0.36, 4.0, crasse=0.65, taille=2.6, usure=0.6)
        n = lambda y, h: [(R - 0.22, y - h), (R + 0.02, y - h * 0.4), (R + 0.02, y + h * 0.4), (R - 0.22, y + h)]
        prof = [(R - 0.05, 16.3), (R + 0.05, 16.1), (R + 0.05, 15.6), (R - 0.22, 15.35)]
        for y in (10.9, 5.5):
            prof += n(y, 0.62)[::-1]
        prof += [(R - 0.22, 1.0), (R + 0.05, 0.7), (R + 0.05, 0.15), (R - 0.1, 0.0)]
        q = tourne(A, prof, j, 120)
        A.bosses(q, [(3.0, 0.16)], niveaux=1)
        for y in (16.0, 10.9, 5.5, 0.4):                                                       # cercles kaki sombre, comme avant
            tourne(A, [(R - 0.1, y + 0.45), (R + 0.09, y + 0.34), (R + 0.09, y - 0.34), (R - 0.1, y - 0.45)], kaki_f(A), 100)
        no = mat(A, "noir_p", "peint_rouille", (0.020, 0.019, 0.017), 0.30, crasse=0.4, taille=1.6, rouille=(0.60, 0.34, 0.03), coeur=(0.33, 0.13, 0.04), usure=0.0, coulures=0.0)
        for s in (0,):                                                                         # trèfle, enroulé sur le fût
            a0 = 2 * math.pi * 1.0 / FUT_N + s * math.pi
            cy = 8.2

            def pt(u, v, d=0.03):
                r = R - 0.20 + d
                t = a0 + u / r
                return (8 + r * math.cos(t), cy + v, 8 + r * math.sin(t))

            def secteur(r0, r1, t0, t1, k=12, m=5):
                p, f = [], []
                for i in range(k + 1):
                    t = t0 + (t1 - t0) * i / k
                    for q_ in range(m + 1):
                        r = r0 + (r1 - r0) * q_ / m
                        p.append(pt(r * math.cos(t), r * math.sin(t)))
                for i in range(k):
                    for q_ in range(m):
                        a_, b_ = i * (m + 1) + q_, i * (m + 1) + q_ + 1
                        f.append((a_, b_, b_ + m + 1, a_ + m + 1))
                A.forme(p, f, no, "y", lisse=True)
            secteur(0.0, 0.42, 0, 2 * math.pi, 20, 2)
            for k in range(3):
                t = math.radians(90 + 180 + 120 * k)
                secteur(0.68, 2.25, t - math.pi / 6, t + math.pi / 6)
        fo = kaki_f(A)
        q = tourne(A, [(R - 0.05, 16.3), (R - 0.45, 16.3), (R - 0.60, 15.75), (4.0, 15.75), (3.8, 15.95), (0.01, 15.95)], fo, 96)
        for dx, dz, r in ((-3.9, 1.4, 0.95), (2.6, -3.6, 0.60)):                                   # bondes
            A.cylindre((8 + dx, 15.7, 8 + dz), (8 + dx, 16.12, 8 + dz), r, mat(A, "bonde", "acier", val=0.9, sat=0.5, rouille=0.5, usure=1.0), 24, 0.08)
            A.boite((8 + dx - r * 0.6, 16.1, 8 + dz - 0.12), (8 + dx + r * 0.6, 16.2, 8 + dz + 0.12), noir(A), 0.03, 1)
    o.D("fut", detail)
    poser_facettes(o, bandes("f", [(FUT_R, FUT_H), (FUT_R, 0.0)], FUT_N), {"f0": 6}, avec=("fut",), devant=0.9, sol=False)
    poser_facettes(o, disque("h", FUT_R, FUT_H, FUT_N), {}, avec=("fut",), devant=0.6, sol=False)

    def flaque(A):
        """Flaque verte épaisse, bulles, reflets."""
        r = alea("flaque")
        m = mat(A, "toxique", "toxique")
        pts = []
        for k in range(60):
            t = 2 * math.pi * k / 60
            q = 1 + 0.16 * math.sin(3 * t + 0.6) + 0.12 * math.sin(5 * t + 2.0) + 0.07 * math.sin(9 * t)
            pts.append((40 + 5.6 * q * math.cos(t), 8 + 4.6 * q * math.sin(t)))
        A.profil(pts, "y", 0.0, 0.42, m, biseau=0.18)
        for _ in range(16):
            t, d = r.uniform(0, 6.28), r.uniform(0.2, 4.0)
            s = r.uniform(0.14, 0.42)
            tourne(A, [(0.01, 0.42 + s * 0.8), (s * 0.7, 0.42 + s * 0.55), (s, 0.42)], m, 16, (40 + d * math.cos(t), 8 + 0.8 * d * math.sin(t)))
    o.D("flaque", flaque)
    o.F("flaque", [(33, 0.3, 2), (33, 0.3, 14), (47, 0.3, 14), (47, 0.3, 2)], avec=("flaque",), devant=1.0, ajour=True, sol=False, densite=0.62)
    o.reglage = {"accent": 0.45}
    return o


# =============================================================================================== jarres
JARRE = [(3.45, 16.0), (2.55, 14.1), (5.3, 10.4), (6.0, 7.3), (3.6, 0.0)]
JARRES = {"petit": (3.0, 7.0), "moyen": (4.0, 11.0), "grand": (6.0, 16.0)}
PETITE = [(2.15, 8.0), (1.55, 6.75), (3.0, 5.2), (3.2, 3.4), (1.9, 0.0)]
JN = 10


def jarre_points(t=None):
    """Peau d'une jarre (taille t) ou de la petite jarre à anses (t = None)."""
    if t is None:
        P = bandes("p", PETITE, JN)
        P.update(disque("ph", PETITE[0][0], PETITE[0][1] - 0.05, JN))
        z = 8.0
        for s, n in ((-1, "o"), (1, "e")):
            x0, x1 = 8 + s * 1.5, 8 + s * 3.7
            a, b = min(x0, x1), max(x0, x1)
            P[f"anse_{n}"] = [(b, 7.7, z), (b, 3.7, z), (a, 3.7, z), (a, 7.7, z)]
            P[f"anse_{n}2"] = [(a, 7.7, z), (a, 3.7, z), (b, 3.7, z), (b, 7.7, z)]
        return P
    r, h = JARRES[t]
    f = lambda p: [(a * r / 6.0, b * h / 16.0) for a, b in p]
    P = bandes("j", f(JARRE), JN)
    P.update(disque("jh", JARRE[0][0] * r / 6.0, (16.0 - 0.1) * h / 16.0, JN))
    return P


def jarres():
    """Grande jarre de terre cuite et petite jarre peinte à deux anses : une seule planche, trois tailles pour la grande."""
    o = ObjetF("jarres", (192, 128))

    def terre(A, k=0):
        return mat(A, f"terre{k}", "terre_cuite", ((0.50, 0.170, 0.062), (0.56, 0.215, 0.090))[k])

    def grande(A):
        m = terre(A)
        q = tourne(A, [(2.7, 15.2), (2.75, 15.9), (3.1, 16.0)] + adouci(JARRE), m, 110)
        A.bosses(q, [(3.0, 0.10)], niveaux=0)
        for y, r in ((10.55, 5.20), (10.0, 5.48), (5.2, 5.45), (4.7, 5.25)):                          # filets tournés
            tourne(A, [(r - 0.1, y + 0.16), (r + 0.12, y), (r - 0.1, y - 0.16)], m, 90)
        for k in range(22):                                                                   # frise incisée entre les filets
            t = 2 * math.pi * k / 22
            for s in (-1, 1):
                a = (8 + 6.0 * math.cos(t + s * 0.13), 6.4, 8 + 6.0 * math.sin(t + s * 0.13))
                b = (8 + 6.0 * math.cos(t), 8.5, 8 + 6.0 * math.sin(t))
                A.cylindre(a, b, 0.10, mat(A, "engobe_g", "terre_cuite", (0.52, 0.275, 0.130)), 8)
        tourne(A, [(2.7, 15.3), (0.01, 15.25)], noir(A), 40)
    o.D("grande", grande)
    c = (8.0, 8.0)

    def petite(A):
        m = terre(A, 1)
        X = 40.0
        dec = lambda p: [(a, b) for a, b in p]
        tourne(A, [(1.55, 7.5), (1.7, 7.95), (1.95, 8.0)] + adouci(dec(PETITE)), m, 100, (X, 8.0))
        s = mat(A, "engobe_n", "terre_cuite", (0.055, 0.030, 0.020))
        b = mat(A, "engobe", "terre_cuite", (0.60, 0.50, 0.36))
        prof = [(r + 0.025, y) for r, y in adouci(PETITE, 12) if 2.5 <= y <= 4.7]
        tourne(A, prof, s, 100, (X, 8.0))
        for k in range(15):                                                                    # traits clairs debout, comme avant
            t = 2 * math.pi * (k + 0.5) / 15
            A.cylindre((X + 3.17 * math.cos(t), 2.95, 8 + 3.17 * math.sin(t)), (X + 3.10 * math.cos(t), 4.35, 8 + 3.10 * math.sin(t)), 0.20, b, 12)
        for y, r in ((4.75, 3.09), (2.45, 2.92)):
            tourne(A, [(r - 0.1, y + 0.13), (r + 0.1, y), (r - 0.1, y - 0.13)], b, 90, (X, 8.0))
        tourne(A, [(1.6, 7.6), (0.01, 7.55)], noir(A), 40, (X, 8.0))
        for q in (-1, 1):
            A.tube([(X + q * 1.6, 7.2, 8), (X + q * 2.6, 7.35, 8), (X + q * 3.35, 6.5, 8), (X + q * 3.3, 5.2, 8), (X + q * 2.7, 4.3, 8)], 0.36, m, 14)
    o.D("petite", petite)
    poser_facettes(o, jarre_points("grand"), {f"j{k}": 5 for k in range(4)}, avec=("grande",), devant=1.0, sol=False)
    P = {n: [(x + 32.0, y, z) for x, y, z in p] for n, p in jarre_points(None).items()}
    anses = {n: P.pop(n) for n in list(P) if n.startswith("anse")}
    poser_facettes(o, P, {f"p{k}": 5 for k in range(4)}, avec=("petite",), devant=0.75, sol=False, densite=1.35)
    for n, p in anses.items():
        o.F(n, p, avec=("petite",), devant=0.6, ajour=True, sol=False, **({"pareil": "anse_o2"} if n in ("anse_e",) else {"pareil": "anse_o"} if n == "anse_e2" else {}))
    o.reglage = {"accent": 0.4}
    return o
