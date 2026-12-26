"""Décors de la carte, suite (24/12) : barbelés, conduits d'air et gaines calorifugées, fenêtres en arc à grille, lampadaires de rue. Même dessin, mêmes couleurs qu'avant."""
import math

import numpy as np

from aides import alea, noir
from base import mat
from facettes import ObjetF
from tours import bandes, disque, tourne

ANG = lambda q: [q[3], q[2], q[1], q[0]]                                   # la même face vue de l'autre côté


def pave6(a, b):
    """Les six faces d'un pavé : n s o e h b, vues du dehors."""
    return {"n": [(b[0], b[1], a[2]), (b[0], a[1], a[2]), (a[0], a[1], a[2]), (a[0], b[1], a[2])], "s": [(a[0], b[1], b[2]), (a[0], a[1], b[2]), (b[0], a[1], b[2]), (b[0], b[1], b[2])],
            "o": [(a[0], b[1], a[2]), (a[0], a[1], a[2]), (a[0], a[1], b[2]), (a[0], b[1], b[2])], "e": [(b[0], b[1], b[2]), (b[0], a[1], b[2]), (b[0], a[1], a[2]), (b[0], b[1], a[2])],
            "h": [(a[0], b[1], a[2]), (a[0], b[1], b[2]), (b[0], b[1], b[2]), (b[0], b[1], a[2])], "b": [(a[0], a[1], b[2]), (a[0], a[1], a[2]), (b[0], a[1], a[2]), (b[0], a[1], b[2])]}


# =============================================================================================== barbelés (heralisz_utils)
B_Y, B_Z, B_R, B_S = 6.72, 8.0, 6.75, 7.55                                # centre et rayon de la boucle d'avant ; demi-côté de la photo


def poutre_points(x0, x1, a, b, e=0.65):
    """Six faces d'une poutre du piquet, de a = (y, z) à b : image couchée sur les longs côtés."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array((-d[1], d[0])) * e
    V = lambda x, p: (x, float(p[0]), float(p[1]))
    q = {"e": [V(x1, a + n), V(x1, a - n), V(x1, b - n), V(x1, b + n)], "o": [V(x0, a - n), V(x0, a + n), V(x0, b + n), V(x0, b - n)],
         "p": [V(x0, a + n), V(x1, a + n), V(x1, b + n), V(x0, b + n)], "m": [V(x1, a - n), V(x0, a - n), V(x0, b - n), V(x1, b - n)],
         "a": [V(x0, a + n), V(x0, a - n), V(x1, a - n), V(x1, a + n)], "b": [V(x1, b + n), V(x1, b - n), V(x0, b - n), V(x0, b + n)]}
    c = np.array([(x0 + x1) / 2, *(a + b) / 2])
    for k, p in q.items():                                                # sens : toujours vers le dehors
        p_ = np.array(p)
        if np.cross(p_[1] - p_[0], p_[2] - p_[1]) @ (p_.mean(0) - c) < 0:
            q[k] = [p[1], p[0], p[3], p[2]]
    return q


def barbeles_points(piquet=False):
    P = {}
    for k, x in enumerate((2.0, 6.0, 10.0, 14.0)):
        t = math.radians(26) * (1 if k % 2 == 0 else -1)
        pt = lambda u, v: (x + u * math.sin(t), B_Y + v, B_Z + u * math.cos(t))
        for i, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):               # quatre quarts de la même photo, en miroir : fil deux fois plus net
            q = [pt(0, b * B_S), pt(0, 0), pt(a * B_S, 0), pt(a * B_S, b * B_S)]
            uv = "boucle"
            s = a * b > 0
            P[f"b{k}{i}a"] = (q if s else ANG(q), uv if s else uv + ":miroir", False)
            P[f"b{k}{i}b"] = (ANG(q) if s else q, uv + ":miroir" if s else uv, False)
    if piquet:
        for i, (x0, a, b) in enumerate(((6.72, (0.0, 15.2), (16.0, 0.8)), (8.02, (0.0, 0.8), (16.0, 15.2)))):
            for k, q in poutre_points(x0, x0 + 1.26, a, b).items():
                P[f"p{i}{k}"] = (q, "bout" if k in "ab" else "poutre_a" if (k in "ep") == (i == 0) else "poutre_b", False)
    return P


def barbeles():
    """Une boucle de fil barbelé et les deux poutres du piquet en croix."""
    o = ObjetF("barbeles", (96, 96))

    def fil(A):
        return mat(A, "fil_b", "acier", val=0.80, sat=0.5, rouille=0.50, usure=0.6, usure_c=(0.40, 0.395, 0.38), crasse=0.5)

    def boucle(A):
        m = fil(A)
        n = 72
        r = alea("barbeles")
        ec = [0.12 * math.sin(3 * t + 0.6) + 0.10 * math.sin(5 * t + 2) for t in [2 * math.pi * i / n for i in range(n)]]
        A.tube([((B_R + ec[i]) * math.cos(2 * math.pi * i / n), (B_R + ec[i]) * math.sin(2 * math.pi * i / n), 0) for i in range(n)], 0.21, m, 10, ferme=True)
        for i in range(n):                                                                       # second fil torsadé autour du premier
            t = 2 * math.pi * (i + 0.5) / n
            R = B_R + ec[i]
            A.cylindre(((R - 0.17) * math.cos(t - 0.035), (R - 0.17) * math.sin(t - 0.035), 0.17), ((R + 0.17) * math.cos(t + 0.035), (R + 0.17) * math.sin(t + 0.035), 0.17), 0.10, m, 6)
        for i in range(13):                                                                      # nœuds à quatre pointes
            t = 2 * math.pi * (i + r.uniform(-0.12, 0.12)) / 13
            c = np.array((B_R * math.cos(t), B_R * math.sin(t), 0.05))
            u, v = np.array((math.cos(t), math.sin(t), 0)), np.array((-math.sin(t), math.cos(t), 0))
            A.cylindre(c - 0.36 * v, c + 0.36 * v, 0.33, m, 12, 0.05)
            for a, L in ((0.5, 0.78), (-0.5, 0.78), (math.pi + 0.5, 0.72), (math.pi - 0.5, 0.72)):
                d = u * math.cos(a) + v * math.sin(a)
                A.cylindre(c, c + d * L, 0.14, m, 8, r2=0.05)
    o.D("boucle", boucle)

    def poutres(A):
        for k, y in enumerate((20.0, 24.0)):
            b = mat(A, f"bois_p{k}", "bois_brut", val=(0.36, 0.31)[k], sat=0.95, teinte=(1.0, 0.80, 0.60), photo="Wood049", echelle=12.0, usure=0.7, crasse=0.8)
            A.boite((-10.8, y - 0.65, -1.3), (10.8, y + 0.65, 0), b, 0.14, 3, "x", bosse=[(3.0, 0.10)])
            f = fil(A)
            A.tete((0.0, y, 0.0), "south", 0.34, f, 0.2, "six")
            for x in (-6.4, 6.1):                                                                # fil de fer enroulé
                for d in (-0.22, 0.16):
                    A.tube([(x + d, y - 0.75, -0.3), (x + d + 0.1, y - 0.5, 0.10), (x + d + 0.2, y + 0.5, 0.10), (x + d + 0.3, y + 0.75, -0.3)], 0.11, f, 8)
        A.boite((19.35, 19.35, -1), (20.65, 20.65, 0), mat(A, "bois_p0", "bois_brut", val=0.60), 0.12, 3)
    o.D("poutres", poutres)
    o.F("boucle", [(0, B_S, 0), (0, 0, 0), (B_S, 0, 0), (B_S, B_S, 0)], avec=("boucle",), devant=1.0, ajour=True, sol=False, ciel=1.2)
    for n, y in (("poutre_a", 20.0), ("poutre_b", 24.0)):
        o.F(n, [(-10.8, y + 0.65, 0), (-10.8, y - 0.65, 0), (10.8, y - 0.65, 0), (10.8, y + 0.65, 0)], avec=("poutres",), devant=0.5, sol=False, densite=0.44)
    o.F("bout", [(19.35, 20.65, 0), (19.35, 19.35, 0), (20.65, 19.35, 0), (20.65, 20.65, 0)], avec=("poutres",), devant=0.3, sol=False, densite=0.6)
    o.reglage = {"accent": 0.35, "plancher": 0.45}
    return o


# =============================================================================================== conduits d'air et gaines calorifugées
def conduits():
    """Conduit de tôle galvanisée à brides boulonnées ; gaine isolée blanche à feuillards d'acier. Cœur, bras, bride."""
    o = ObjetF("conduits", (96, 96))

    def tole(A):
        return mat(A, "galva", "peint_rouille", (0.345, 0.365, 0.360), 0.14, crasse=0.60, taille=1.1, usure=0.6, rouille=(0.300, 0.135, 0.055), coeur=(0.170, 0.075, 0.032), coulures=0.5)

    def bride(A):
        return mat(A, "bride", "peint_rouille", (0.098, 0.104, 0.108), 0.16, crasse=0.55, taille=0.9, usure=0.12, rouille=(0.260, 0.105, 0.040), coeur=(0.120, 0.052, 0.024), coulures=0.4)

    def coeur(A):
        A.boite((-3, -3, -3), (3, 3, 3), tole(A), 0.12, 3)
        for a, b in (((-2.5, -2.5), (2.5, 2.5)), ((-2.5, 2.5), (2.5, -2.5))):                       # pli en croix à peine marqué, qui raidit la tôle
            A.tube([(a[0], a[1], 2.95), (b[0], b[1], 2.95)], 0.09, tole(A), 8)
        for s in (-1, 1):                                                                        # retours de tôle agrafés sur les bords
            A.boite((s * 2.72 - 0.26, -3.0, 2.7), (s * 2.72 + 0.26, 3.0, 3.09), tole(A), 0.08, 3)
            A.boite((-3.0, s * 2.72 - 0.26, 2.7), (3.0, s * 2.72 + 0.26, 3.07), tole(A), 0.08, 3)
            for t in (-1.5, 0.0, 1.5):
                A.tete((s * 2.72, t, 3.09), "south", 0.15, bride(A), 0.09)
    o.D("coeur", coeur)

    def tube(A):
        A.boite((19, -2.5, -2.5), (25, 2.5, 2.5), tole(A), 0.14, 3)
        for x in (21.6, 22.05):
            A.boite((x - 0.13, -2.62, -2.62), (x + 0.13, 2.62, 2.62), tole(A), 0.10, 3)
        for y in (-1.6, 1.6):
            A.tete((20.7, y, 2.5), "south", 0.16, bride(A), 0.1)
            A.tete((23.3, y, 2.5), "south", 0.16, bride(A), 0.1)
            A.tete((20.7, 2.5, y), "up", 0.16, bride(A), 0.1)
    o.D("tube", tube)

    def br(A):
        A.profil([(-3.5, -3.5), (3.5, -3.5), (3.5, 3.5), (-3.5, 3.5)], "x", 24.0, 1.4, bride(A), trous=[[(2.5 * a, 2.5 * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], biseau=0.10)
        for y, z in {(a, b) for a in (-3.0, -1.0, 1.0, 3.0) for b in (-3.0, 3.0)} | {(b, a) for a in (-1.0, 1.0) for b in (-3.0, 3.0)}:
            A.tete((24.0, y, z), "west", 0.27, tole(A), 0.2, "six")
    o.D("br", br)

    def toile(A):
        return mat(A, "isolant", "isolant_blanc")

    def feuillard(A):
        return mat(A, "feuillard", "peint_rouille", (0.360, 0.375, 0.395), 0.08, crasse=0.45, taille=0.8, usure=0.7, rouille=(0.300, 0.145, 0.065), coeur=(0.180, 0.085, 0.040), coulures=0.3)

    def gcoeur(A):
        A.boite((-4, 16, -4), (4, 24, 4), toile(A), 0.42, 5, bosse=[(2.4, 0.12)])
        co = mat(A, "couture_i", "uni", (0.34, 0.345, 0.34), 0.7, crasse=0.5)
        for x in (-1.35, 1.35):                                                                  # lés cousus
            A.tube([(x + 0.05 * math.sin(3 * t), 16.1 + 0.4 * t, 4.02) for t in range(20)], 0.09, co, 6)
        A.boite((-4.3, 19.05, -4.3), (4.3, 20.95, 4.3), feuillard(A), 0.12, 3)
        A.boite((-0.95, 18.85, 4.1), (0.95, 21.15, 4.62), feuillard(A), 0.12, 3)
        for x in (-0.55, 0.55):
            A.tete((x, 20.0, 4.62), "south", 0.26, feuillard(A), 0.16, "six")
    o.D("gcoeur", gcoeur)

    def gtube(A):
        A.boite((19, 16.5, -3.5), (25, 23.5, 3.5), toile(A), 0.40, 5, bosse=[(2.4, 0.12)])
        A.boite((21.8, 16.15, -3.85), (23.0, 23.85, 3.85), feuillard(A), 0.12, 3)
        A.tete((22.4, 21.5, 3.85), "south", 0.24, feuillard(A), 0.16, "six")
        A.tete((22.4, 23.85, 1.6), "up", 0.24, feuillard(A), 0.16, "six")
        A.boite((22.1, 20.6, 3.8), (22.7, 21.2, 4.0), feuillard(A), 0.08, 3)
    o.D("gtube", gtube)
    k = dict(sol=False, devant=0.5, ciel=1.1)
    f = lambda x0, x1, y0, y1, z: [(x0, y1, z), (x0, y0, z), (x1, y0, z), (x1, y1, z)]
    o.F("c_coeur", f(-3, 3, -3, 3, 3), avec=("coeur",), sans=("tube", "br"), **k)
    o.F("c_cote", f(20, 25, -2.5, 2.5, 2.5), avec=("tube",), sans=("gtube", "gcoeur"), **k)
    o.F("c_coteh", [(25, 2.5, -2.5), (20, 2.5, -2.5), (20, 2.5, 2.5), (25, 2.5, 2.5)], avec=("tube",), sans=("gtube", "gcoeur"), **k)
    o.F("c_bride", [(24, 3.5, -3.5), (24, -3.5, -3.5), (24, -3.5, 3.5), (24, 3.5, 3.5)], avec=("br",), **k)
    o.F("c_tranche", f(24, 25, -3.5, 3.5, 3.5), avec=("br",), **k)
    o.F("c_trancheh", [(25, 3.5, -3.5), (24, 3.5, -3.5), (24, 3.5, 3.5), (25, 3.5, 3.5)], avec=("br",), sans=("gtube", "gcoeur"), **k)
    o.F("g_coeur", f(-4, 4, 16, 24, 4), avec=("gcoeur",), sans=("gtube",), **dict(k, devant=0.8))
    o.F("g_haut", [(-4, 24, -4), (-4, 24, 4), (4, 24, 4), (4, 24, -4)], avec=("gcoeur",), densite=0.85, **k)
    o.F("g_cote", f(20, 24, 16.5, 23.5, 3.5), avec=("gtube",), sans=("gcoeur",), **dict(k, devant=0.8))
    o.F("g_coteh", [(24, 23.5, -3.5), (20, 23.5, -3.5), (20, 23.5, 3.5), (24, 23.5, 3.5)], avec=("gtube",), sans=("gcoeur",), **dict(k, devant=0.8))
    o.reglage = {"accent": 0.45, "plancher": 0.25}
    return o


# =============================================================================================== fenêtres en arc à grille de fer
F_C, F_R = (8.0, 8.0), 6.0


def fenetre_arc_points(partie):
    """partie = seule, haut (arc rond), milieu, bas. Cadre de plâtre z 6..10, appui débordant, grille de fer au milieu (deux nappes)."""
    P = {}
    z0, z1 = 6.0, 10.0
    arc = partie in ("seule", "haut")
    img = "plan_haut" if arc else "plan_milieu"

    def face(n, p2):
        """Morceau du cadre, vu du nord (z 6) et du sud (z 10) ; p2 : haut gauche, bas gauche... vus du nord (x décroissant vers la droite)."""
        P[n + "_n"] = ([(x, y, z0) for x, y in p2], img, False)
        P[n + "_s"] = (ANG([(x, y, z1) for x, y in p2]), img, False)

    def dedans(n, a, b, l0, l1):
        """Dessous de l'arc et joues, de a à b (x, y) ; l0..l1 : place sur l'image « joue »."""
        P[n] = ([(*a, z0), (*a, z1), (*b, z1), (*b, z0)], f"joue@{l0:.3f},{l1:.3f}", False)
    bas = 1.5 if partie in ("seule", "bas") else 0.0

    def cote(s, a, b):
        """Joue gauche (s = 0) ou droite : sens inverse."""
        return (b, a) if s == 0 else (a, b)
    if arc:
        pt = lambda a, r=F_R: (F_C[0] + r * math.cos(a), F_C[1] + r * math.sin(a))
        n = 8
        A = [math.pi * i / n for i in range(n + 1)]
        bord = lambda a: pt(a, 8.0 / max(abs(math.cos(a)), abs(math.sin(a))))
        for i in range(n):
            a, b = A[i], A[i + 1]
            face(f"a{i}", [bord(a), pt(a), pt(b), bord(b)])
            dedans(f"d{i}", pt(a), pt(b), i / n, (i + 1) / n)
        for s, (x0, x1, x2) in enumerate(((0.0, 2.0, 3.0), (16.0, 14.0, 13.0))):
            g, d = max(x0, x1), min(x0, x1)
            face(f"j{s}", [(g, 8), (g, 6), (d, 6), (d, 8)])
            g, d = max(x0, x2), min(x0, x2)
            face(f"k{s}", [(g, 6), (g, bas), (d, bas), (d, 6)])
            dedans(f"e{s}", *cote(s, (x1, 6.0), (x1, 8.0)), 0.0, 0.25)
            dedans(f"f{s}", *cote(s, (x2, 6.0), (x1, 6.0)), 0.0, 0.12)
            dedans(f"h{s}", *cote(s, (x2, bas), (x2, 6.0)), 0.2, 0.9)
        P["dessus"] = ([(0, 16, z0), (0, 16, z1), (16, 16, z1), (16, 16, z0)], "appui_h", False)
    else:
        for s, (x0, x2) in enumerate(((0.0, 3.0), (16.0, 13.0))):
            g, d = max(x0, x2), min(x0, x2)
            face(f"k{s}", [(g, 16), (g, bas), (d, bas), (d, 16)])
            dedans(f"h{s}", *cote(s, (x2, bas), (x2, 16.0)), 0.0, 1.0)
    P["ouest"] = ([(0, 16, z0), (0, bas, z0), (0, bas, z1), (0, 16, z1)], "joue", False)
    P["est"] = ([(16, 16, z1), (16, bas, z1), (16, bas, z0), (16, 16, z0)], "joue", False)
    if bas:
        for f, q in pave6((0, 0, 4.5), (16, 1.5, 11.5)).items():
            if f != "b":
                P["s_" + f] = (q, {"n": "appui_f", "s": "appui_f", "h": "appui_h"}.get(f, "appui_c"), False)
    x0, x1, y1 = (2.0, 14.0, 14.0) if arc else (3.0, 13.0, 16.0)
    for i, z in enumerate((7.65, 8.35)):                                    # grille : deux nappes, vues des deux côtés
        q = [(x1, y1, z), (x1, bas, z), (x0, bas, z), (x0, y1, z)]
        P[f"g{i}n"] = (q, img, False)
        P[f"g{i}s"] = (ANG(q), img, False)
    return P


def fenetre_arc():
    o = ObjetF("fenetre_arc", (160, 96))
    DEC = {"haut": 0.0, "milieu": 30.0}

    def platre(A):
        return mat(A, "platre", "beton", teinte=(1.0, 0.965, 0.89), val=6.2, photo="Concrete042A", echelle=15.0, sat=0.7, crasse=0.55, arete=1.15, distance=1.6)

    def cadre(A):
        pl = platre(A)
        n = 48
        a = [math.pi * i / n for i in range(n + 1)]
        X = DEC["haut"]
        c = [(X - 1, -2), (X + 3, -2), (X + 3, 6), (X + 2, 6)] + [(X + 8 - 6 * math.cos(t), 8 + 6 * math.sin(t)) for t in a] + [(X + 14, 6), (X + 13, 6), (X + 13, -2), (X + 17, -2), (X + 17, 17), (X - 1, 17)]
        A.profil(c, "z", 6.0, 4.0, pl, biseau=0.12)
        A.tube([(X + 8 - 6.75 * math.cos(t), 8 + 6.75 * math.sin(t), 6.02) for t in a], 0.20, pl, 10)            # listel de l'archivolte
        A.tube([(X + 8 - 7.35 * math.cos(t), 8 + 7.35 * math.sin(t), 6.02) for t in a], 0.11, pl, 8)
        for s in (0, 1):                                                                         # impostes et listels des piédroits
            g = (lambda u: X + u) if s == 0 else (lambda u: X + 16 - u)
            A.boite((min(g(0.35), g(3.15)), 5.55, 5.72), (max(g(0.35), g(3.15)), 6.35, 6.4), pl, 0.18, 4)
            A.boite((min(g(2.05), g(2.45)), -2, 5.86), (max(g(2.05), g(2.45)), 5.6, 6.3), pl, 0.12, 3, "y")
        X = DEC["milieu"]
        for x0, x1 in ((-1, 3), (13, 17)):
            A.boite((X + x0, -2, 6), (X + x1, 18, 10), pl, 0.16, 4, "y")
        for u in (2.05, 13.55):
            A.boite((X + u, -2, 5.86), (X + u + 0.4, 18, 6.3), pl, 0.12, 3, "y")
        A.boite((50.0, 0.0, 4.5), (66.0, 1.5, 11.5), pl, 0.26, 5, "x", bosse=[(3.0, 0.08)])           # appui, montré à part
        A.boite((49.0, 6.0, 6.0), (67.0, 22.0, 10.0), pl, 0.05, 2, "y")                              # joue nue
    o.D("cadre", cadre)

    def grille(A):
        f = mat(A, "fer_g", "peint_rouille", (0.036, 0.033, 0.031), 0.30, crasse=0.35, taille=1.0, usure=0.7, rouille=(0.260, 0.090, 0.026), coeur=(0.120, 0.045, 0.018), coulures=0.4)
        for nom, X in DEC.items():
            z = 7.65
            haut = nom == "haut"
            for x in (5.5, 10.5):
                y = 8 + math.sqrt(36 - 2.5 ** 2) if haut else 18
                A.cylindre((X + x, -2, z), (X + x, y, z), 0.44, f, 20)
            for y in (7.5,) + (() if haut else (15.5, -0.5)):
                A.boite((X + 1.5, y - 0.42, z - 0.30), (X + 14.5, y + 0.42, z + 0.42), f, 0.12, 3)
                for x in (5.5, 10.5):
                    A.boite((X + x - 0.66, y - 0.66, z - 0.52), (X + x + 0.66, y + 0.66, z + 0.3), f, 0.16, 3)
            for y in (11.9, 4.2):
                A.tube([(X + 8 + 1.95 * math.cos(t), y + 1.95 * math.sin(t), z) for t in [2 * math.pi * i / 36 for i in range(36)]], 0.40, f, 12, ferme=True)
                for s in (-1, 1):
                    A.boite((X + 8 + s * 2.28 - 0.42, y - 0.40, z - 0.52), (X + 8 + s * 2.28 + 0.42, y + 0.40, z + 0.3), f, 0.12, 3)
            if haut:
                A.tube([(X + 8, 13.85, z), (X + 8, 14.6, z)], 0.36, f, 12)
    o.D("grille", grille)
    k = dict(sol=False, ciel=1.1)
    for n, X in DEC.items():
        o.F(f"plan_{n}", [(X + 16, 16, 6.0), (X + 16, 0, 6.0), (X, 0, 6.0), (X, 16, 6.0)], avec=("cadre", "grille"), devant=0.6, ajour=True, **k)
    o.F("appui_f", [(66, 1.5, 4.5), (66, 0, 4.5), (50, 0, 4.5), (50, 1.5, 4.5)], avec=("cadre",), devant=0.4, densite=0.8, **k)
    o.F("appui_h", [(50, 1.5, 4.5), (50, 1.5, 11.5), (66, 1.5, 11.5), (66, 1.5, 4.5)], avec=("cadre",), devant=0.4, densite=0.55, **k)
    o.F("appui_c", [(50, 1.5, 4.5), (50, 0, 4.5), (50, 0, 11.5), (50, 1.5, 11.5)], avec=("cadre",), devant=0.4, densite=0.8, **k)
    o.F("joue", [(58, 20, 6.0), (58, 12, 6.0), (54, 12, 6.0), (54, 20, 6.0)], avec=("cadre",), devant=0.3, densite=0.8, **k)
    o.reglage = {"accent": 0.4, "plancher": 0.22}
    return o


# =============================================================================================== lampadaires de rue (heralisz_utils)
L_N, L_R = 8, 1.36
TETE = dict(y0=18.0, y1=19.0, y2=21.6, x=(5.0, 11.0), z=(-16.0, -7.5), x2=(6.3, 9.7), z2=(-14.6, -8.6))


def _rect(x, y, z, dx=0.0):
    return [(x[0] + dx, y, z[0]), (x[1] + dx, y, z[0]), (x[1] + dx, y, z[1]), (x[0] + dx, y, z[1])]


def lampadaire_points(partie):
    """partie = pied, mat, tete, tete_allumee. Fût à huit pans, socle de béton, crosse et lanterne de tôle."""
    P = {}
    y1 = 21.0 if partie.startswith("tete") else 16.0
    for k, q in bandes("f", [(L_R, y1), (L_R, 4.2 if partie == "pied" else 0.0)], L_N).items():
        P[k] = (q, f"fut_{int(k.split('_')[-1]) % 4}", False)
    if partie == "pied":
        for f, q in pave6((5, 0, 5), (11, 3, 11)).items():
            if f != "b":
                P["so_" + f] = (q, "socle_h" if f == "h" else "socle_c", False)
        a, b = _rect((6.0, 10.0), 3.0, (6.0, 10.0)), _rect((6.7, 9.3), 4.4, (6.7, 9.3))                # embase en tronc de pyramide
        for i in range(4):
            j = (i + 1) % 4
            P[f"em_{i}"] = ([b[j], a[j], a[i], b[i]], "embase", False)
        P["em_h"] = ([b[0], b[3], b[2], b[1]], "embase_h", False)
    if partie.startswith("tete"):
        al = partie == "tete_allumee"
        for k, q in disque("c", L_R, y1, L_N).items():
            P[k] = (q, "chapeau", False)
        for f, q in pave6((7.1, 19.4, -8.2), (8.9, 20.9, 7.2)).items():
            if f in "eo":
                P["cr_" + f] = (q, "crosse_c" + (":miroir" if f == "o" else ""), False)
            elif f in "hb":
                P["cr_" + f] = (q, "crosse_h", False)
        for s, x in enumerate((7.7, 8.3)):                                                       # jambe de force, vue des deux côtés
            q = [(x, 15.4, 6.75), (x, 14.5, 6.75), (x, 19.5, 1.4), (x, 19.5, 2.4)]
            P[f"jf{s}"] = (q if s == 1 else ANG(q), "jambe" + ("" if s == 1 else ":miroir"), False)
        T = TETE
        a, b, d = _rect(T["x"], T["y0"], T["z"]), _rect(T["x"], T["y1"], T["z"]), _rect(T["x2"], T["y2"], T["z2"])
        for i, n in enumerate(("n", "e", "s", "o")):
            j = (i + 1) % 4
            P[f"re_{n}"] = ([b[j], a[j], a[i], b[i]], "rebord_l" if n in "eo" else "rebord_c", False)
            P[f"ca_{n}"] = ([d[j], b[j], b[i], d[i]], "capot_l" if n in "eo" else "capot_c", False)
        P["ca_h"] = ([d[0], d[3], d[2], d[1]], "capot_h", False)
        P["re_b"] = ([a[3], a[0], a[1], a[2]], "dessous_l", False)
        for f, q in pave6((5.6, 17.3, -15.4), (10.4, 18.0, -8.1)).items():
            if f != "h":
                P["ve_" + f] = (q, "verre_" + ("a" if al else "e") + ("" if f == "b" else "c"), al)
    return P


def lampadaire():
    o = ObjetF("lampadaire", (112, 96))

    def vert(A):
        return mat(A, "poteau", "peint_rouille", (0.074, 0.107, 0.080), 0.30, crasse=0.6, taille=1.5, usure=0.8, rouille=(0.265, 0.092, 0.028), coeur=(0.115, 0.045, 0.020), coulures=0.8)

    def carter(A):
        return mat(A, "carter", "peint_rouille", (0.190, 0.190, 0.176), 0.36, crasse=0.6, taille=1.3, usure=0.7, rouille=(0.285, 0.098, 0.028), coeur=(0.130, 0.048, 0.020), coulures=0.7)

    def fut(A):
        m = vert(A)
        c = [(8 + L_R * math.cos(2 * math.pi * (i - 0.5) / L_N), 8 + L_R * math.sin(2 * math.pi * (i - 0.5) / L_N)) for i in range(L_N)]
        A.profil(c, "y", -3.0, 25.0, m, biseau=0.10)
        for y in (7.0, 23.0):                                                                    # collier
            tourne(A, [(1.3, y), (1.60, y + 0.06), (1.60, y + 0.74), (1.3, y + 0.8)], carter(A), 48, (8, 8))
        for i in range(4):
            t = 2 * math.pi * i / L_N
            A.cylindre((8 + 1.5 * math.cos(t), 7.4, 8 + 1.5 * math.sin(t)), (8 + 1.76 * math.cos(t), 7.4, 8 + 1.76 * math.sin(t)), 0.20, m, 6)
    o.D("fut", fut)
    for i in range(4):
        o.F(f"fut_{i}", bandes("f", [(L_R, 16.0), (L_R, 0.0)], L_N)[f"f0_{i}"], avec=("fut",), devant=0.6, sol=False)
    X = 40.0

    def pied(A):
        b = mat(A, "beton_l", "beton", teinte=(1.0, 0.985, 0.94), val=2.5, photo="Concrete042A", echelle=12.0, sat=0.7, crasse=0.65, arete=1.2)
        A.boite((X - 3, 0, 5), (X + 3, 3, 11), b, 0.42, 4, bosse=[(1.6, 0.12)])
        m = carter(A)
        A.profil([(X - 2, 6), (X + 2, 6), (X + 2, 10), (X - 2, 10)], "y", 3.0, 0.5, m, biseau=0.12)
        A.forme([(X - 1.7, 3.4, 6.3), (X + 1.7, 3.4, 6.3), (X + 1.7, 3.4, 9.7), (X - 1.7, 3.4, 9.7), (X - 1.3, 4.4, 6.7), (X + 1.3, 4.4, 6.7), (X + 1.3, 4.4, 9.3), (X - 1.3, 4.4, 9.3)],
                [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], m, "x", biseau=0.12)
        for x in (-1.55, 1.55):
            for z in (6.45, 9.55):
                A.tete((X + x, 3.5, z), "up", 0.34, m, 0.34, "six")
    o.D("pied", pied)
    k = dict(avec=("pied",), sol=False)
    o.F("socle_c", [(X + 3, 3, 5), (X + 3, 0, 5), (X - 3, 0, 5), (X - 3, 3, 5)], devant=0.3, **k)
    o.F("socle_h", [(X - 3, 3, 5), (X - 3, 3, 11), (X + 3, 3, 11), (X + 3, 3, 5)], devant=0.3, **k)
    o.F("embase", [(X + 1.3, 4.4, 6.7), (X + 2, 3.0, 6.0), (X - 2, 3.0, 6.0), (X - 1.3, 4.4, 6.7)], devant=0.6, **k)
    o.F("embase_h", [(X - 1.3, 4.4, 6.7), (X - 1.3, 4.4, 9.3), (X + 1.3, 4.4, 9.3), (X + 1.3, 4.4, 6.7)], devant=0.2, densite=0.7, **k)
    X2 = 70.0
    T = TETE
    dx = X2 - 8

    def tete(A):
        m, g = vert(A), carter(A)
        A.boite((X2 - 0.9, 19.4, -9), (X2 + 0.9, 20.9, 7.4), m, 0.34, 5, "z")
        for z in (-7.9, 6.0):
            A.boite((X2 - 1.15, 19.2, z), (X2 + 1.15, 21.1, z + 0.75), g, 0.16, 3)
        p = _rect(T["x"], T["y0"], T["z"], dx) + _rect(T["x"], T["y1"], T["z"], dx) + _rect(T["x2"], T["y2"], T["z2"], dx)
        f = [(3, 2, 1, 0), (8, 9, 10, 11)] + [(q * 4 + i, q * 4 + (i + 1) % 4, q * 4 + 4 + (i + 1) % 4, q * 4 + 4 + i) for q in range(2) for i in range(4)]
        A.forme(p, f, g, "x", biseau=0.30)
        for z in (-14.2, -9.2):
            for x in (5.0, 11.0):
                A.tete((dx + x, 18.5, z), "west" if x < 8 else "east", 0.22, g, 0.16, "six")
        A.cylindre((X2, 21.5, -11.6), (X2, 22.1, -11.6), 0.85, g, 28, 0.12)                       # cellule
        A.boite((X2 - 1.7, 21.55, -10.3), (X2 + 1.7, 21.75, -9.2), g, 0.08, 2)
        tourne(A, [(0.01, 21.5), (0.7, 21.4), (L_R + 0.1, 21.05), (L_R + 0.1, 20.7)], g, 40, (X2, 8.0))
        A.profil([(6.85, 15.6), (6.85, 14.4), (1.3, 19.6), (2.6, 19.6)], "x", X2 - 0.3, 0.6, m, biseau=0.10)
    o.D("tete", tete)
    k = dict(avec=("tete",), sol=False)
    a, b, d = _rect(T["x"], T["y0"], T["z"], dx), _rect(T["x"], T["y1"], T["z"], dx), _rect(T["x2"], T["y2"], T["z2"], dx)
    o.F("rebord_c", [b[1], a[1], a[0], b[0]], devant=0.4, **k)
    o.F("rebord_l", [b[2], a[2], a[1], b[1]], devant=0.4, **k)
    o.F("capot_c", [d[1], b[1], b[0], d[0]], devant=0.4, **k)
    o.F("capot_l", [d[2], b[2], b[1], d[1]], devant=0.4, **k)
    o.F("capot_h", [d[0], d[3], d[2], d[1]], devant=0.8, **k)
    o.F("dessous_l", [a[3], a[0], a[1], a[2]], devant=0.3, densite=0.5, **k)
    o.F("crosse_c", [(X2 + 0.9, 20.9, 7.2), (X2 + 0.9, 19.4, 7.2), (X2 + 0.9, 19.4, -8.2), (X2 + 0.9, 20.9, -8.2)], devant=0.4, densite=0.9, **k)
    o.F("crosse_h", [(X2 - 0.9, 20.9, -8.2), (X2 - 0.9, 20.9, 7.2), (X2 + 0.9, 20.9, 7.2), (X2 + 0.9, 20.9, -8.2)], devant=0.4, densite=0.9, **k)
    o.F("chapeau", [(X2 - 1.0, 21.3, 7.0), (X2 - 1.0, 21.3, 9.0), (X2 + 1.0, 21.3, 9.0), (X2 + 1.0, 21.3, 7.0)], devant=0.4, densite=0.7, **k)
    o.F("jambe", [(X2 + 0.3, 15.4, 6.75), (X2 + 0.3, 14.5, 6.75), (X2 + 0.3, 19.5, 1.4), (X2 + 0.3, 19.5, 2.4)], devant=0.2, densite=0.8, **k)
    X3 = 100.0

    def verres(A):
        for i, mt in enumerate((mat(A, "verre_et", "uni", (0.050, 0.068, 0.084), 0.12, crasse=0.55, brillant=0.7), mat(A, "verre_al", "uni", (0.96, 0.80, 0.40), 0.5, crasse=0.0, lueur=0.55))):
            x = X3 + 12 * i
            A.boite((x - 2.4, 17.3, -3.65), (x + 2.4, 18.0, 3.65), mt, 0.22, 4)
            for q in range(1, 7):                                                                # stries du verre
                A.cylindre((x - 2.3, 17.31, -3.65 + q * 1.04), (x + 2.3, 17.31, -3.65 + q * 1.04), 0.08, mt, 8)
    o.D("verres", verres)
    for i, n in enumerate("ea"):
        x = X3 + 12 * i
        g = dict(avec=("verres",), sol=False, lumineux=n == "a", ciel=1.6 if n == "a" else 1.0, devant=0.3, densite=0.6)
        o.F(f"verre_{n}", [(x - 2.4, 17.3, 3.65), (x - 2.4, 17.3, -3.65), (x + 2.4, 17.3, -3.65), (x + 2.4, 17.3, 3.65)], **g)
        o.F(f"verre_{n}c", [(x + 2.4, 18.0, -3.65), (x + 2.4, 17.3, -3.65), (x - 2.4, 17.3, -3.65), (x - 2.4, 18.0, -3.65)], **g)
    o.reglage = {"accent": 0.4, "plancher": 0.25}
    return o
