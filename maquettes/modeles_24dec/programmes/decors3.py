"""Décors de la carte, suite (24/12) : lanternes, lustre, lits superposés, barricade."""
import math

import numpy as np

from aides import alea, noir
from base import mat
from facettes import ObjetF
from tours import bandes, disque, poser_facettes, tourne

R2 = math.sqrt(2)


def carre_(nom, prof, c=(8.0, 8.0)):
    """Bandes à quatre pans, faces parallèles aux axes ; prof = (demi-largeur, y)."""
    return bandes(nom, [(w * R2, y) for w, y in prof], 4, 0.5, c)


def plaque(x0, y0, x1, y1, z, sud=True):
    """Rectangle vertical face au sud (ou au nord)."""
    p = [(x0, y1, z), (x0, y0, z), (x1, y0, z), (x1, y1, z)]
    return p if sud else [p[3], p[2], p[1], p[0]]


def croise(nom, x0, y0, x1, y1, c=(8.0, 8.0)):
    """Deux plans verticaux croisés (quatre faces), largeur x0..x1 autour du centre c."""
    P = {}
    for i in range(2):
        for k, s in enumerate((True, False)):
            q = plaque(x0, y0, x1, y1, 0.0, s)
            P[f"{nom}_{i}{k}"] = [((c[0] + x, y, c[1]) if i == 0 else (c[0], y, c[1] - x)) for x, y, _ in q]
    return P


# =============================================================================================== lanterne en fer
LF = dict(pied=[(4.0, 1.5), (4.15, 0.0)], verre=[(3.62, 9.5), (3.62, 1.5)], rive=[(4.2, 10.5), (4.2, 9.5)], toit=[(2.35, 11.7), (3.7, 10.5)], coiffe=[(1.2, 12.6), (2.0, 11.7)])


def lanterne_fer_points(pose):
    """{nom: (points, image, lumineux)} : sol, mur (support), plafond."""
    dy = {"sol": 0.0, "mur": 1.5, "plafond": 2.5}[pose]
    P = {}
    for n, prof in LF.items():
        for k, q in carre_(n, prof).items():
            P[k] = ([(x, y + dy, z) for x, y, z in q], k, n == "verre")
    for k, q in croise("anneau", -1.6, 11.6, 1.6, 13.5).items():
        P[k] = ([(x, y + dy, z) for x, y, z in q], k, False)
    w = 4.15
    P["dessous"] = ([(8 - w, dy, 8 + w), (8 - w, dy, 8 - w), (8 + w, dy, 8 - w), (8 + w, dy, 8 + w)], "dessous", False)
    P["avant_toit"] = ([(x, y + 9.5, z) for x, y, z in P["dessous"][0]], "dessous", False)
    P["sur_rive"] = ([(x, y + 10.5, z) for x, y, z in P["dessous"][0]][::-1], "dessous", False)
    if pose == "sol":
        P.pop("dessous")
    if pose == "mur":
        for k, q in support_points().items():
            P[k] = (q, k, False)
    return P


def support_points():
    """Potence et platine contre le mur (sud), communes aux deux lanternes murales."""
    o = {}
    a, b = (7.4, 14.3, 7.6), (8.6, 15.4, 15.2)
    o["bras_h"] = [(a[0], b[1], a[2]), (a[0], b[1], b[2]), (b[0], b[1], b[2]), (b[0], b[1], a[2])]
    o["bras_b"] = [(a[0], a[1], b[2]), (a[0], a[1], a[2]), (b[0], a[1], a[2]), (b[0], a[1], b[2])]
    o["bras_o"] = [(a[0], b[1], a[2]), (a[0], a[1], a[2]), (a[0], a[1], b[2]), (a[0], b[1], b[2])]
    o["bras_e"] = [(b[0], b[1], b[2]), (b[0], a[1], b[2]), (b[0], a[1], a[2]), (b[0], b[1], a[2])]
    a, b = (6.0, 8.5, 15.1), (10.0, 15.9, 16.0)
    o["platine_n"] = [(b[0], b[1], a[2]), (b[0], a[1], a[2]), (a[0], a[1], a[2]), (a[0], b[1], a[2])]
    o["platine_o"] = [(a[0], b[1], a[2]), (a[0], a[1], a[2]), (a[0], a[1], b[2]), (a[0], b[1], b[2])]
    o["platine_e"] = [(b[0], b[1], b[2]), (b[0], a[1], b[2]), (b[0], a[1], a[2]), (b[0], b[1], a[2])]
    return o


def support_detail(m_de):
    def f(A):
        m = m_de(A)
        A.boite((7.45, 14.35, 7.2), (8.55, 15.35, 15.4), m, 0.22, 3, "z")
        A.boite((6.05, 8.55, 15.15), (9.95, 15.85, 16.0), m, 0.22, 3, "y")
        for y in (9.4, 15.1):
            for x in (6.7, 9.3):
                A.tete((x, y, 15.15), "north", 0.34, m, 0.16, "six")
        A.cylindre((8, 12.2, 15.2), (8, 12.2, 15.0), 0.9, m, 26, 0.06)
    return f


SUPPORT_K = {"bras_b": {"pareil": "bras_h"}, "bras_e": {"pareil": "bras_o"}, "platine_e": {"pareil": "platine_o"}}


def poser_support(o, m_de, cache, densite):
    o.D("support", support_detail(m_de))
    for k, q in support_points().items():
        o.F(k, q, avec=("support",), sans=cache, devant=0.6 if k != "platine_n" else 0.3, sol=False, densite=densite, **SUPPORT_K.get(k, {}))


def lanterne_fer():
    """Fer forgé noir, coins rivetés, toit rouillé, verre ambré éclairé par la flamme ; les barreaux sont dans l'image."""
    o = ObjetF("lanterne_fer", (128, 128))

    def fer(A):
        return mat(A, "fer_n", "peint_rouille", (0.036, 0.036, 0.042), 0.30, crasse=0.6, taille=1.7, usure=1.0, coulures=0.4)

    def corps(A):
        m = fer(A)
        A.boite((3.88, 0.02, 3.88), (12.12, 0.85, 12.12), m, 0.22, 4)
        A.boite((4.05, 0.7, 4.05), (11.95, 1.5, 11.95), m, 0.16, 3)
        for x in (4.38, 10.66):
            for z in (4.38, 10.66):
                A.boite((x, 1.3, z), (x + 0.96, 9.8, z + 0.96), m, 0.16, 4, "y")
        for y in (1.55, 5.3, 9.1):
            h = 0.5 if y != 5.3 else 0.44
            for a, b in (((4.45, y, 4.42), (11.55, y + h, 4.75)), ((4.45, y, 11.25), (11.55, y + h, 11.58)), ((4.42, y, 4.45), (4.75, y + h, 11.55)), ((11.25, y, 4.45), (11.58, y + h, 11.55))):
                A.boite(a, b, m, 0.09, 3)
        for f, plan in (("north", 4.45), ("south", 11.55), ("west", 4.45), ("east", 11.55)):
            for u in (4.75, 11.25):
                for v in (1.95, 9.3):
                    A.tete((u, v, plan) if f in ("north", "south") else (plan, v, u), f, 0.17, m, 0.08)
    o.D("lf", corps)

    def toit(A):
        t = fer(A)
        ro = mat(A, "tole_r", "peint_rouille", (0.150, 0.070, 0.034), 0.85, crasse=0.6, taille=1.6, usure=0.7)
        w = lambda q, y: [(8 - q, y, 8 - q), (8 + q, y, 8 - q), (8 + q, y, 8 + q), (8 - q, y, 8 + q)]
        A.boite((8 - 4.18, 9.52, 8 - 4.18), (8 + 4.18, 10.48, 8 + 4.18), ro, 0.20, 4)                  # bague rouillée, comme avant
        for p, q, y0, y1 in ((3.68, 2.4, 10.4, 11.7), (2.0, 1.25, 11.65, 12.6)):                    # chapeau de fer noir à deux étages
            A.forme(w(p, y0) + w(q, y1), [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)], t, "x", biseau=0.18)
        for k in range(6):
            for s in (-1, 1):
                u = 4.7 + k * 1.32
                A.tete((u, 10.0, 8 + s * 4.18), "south" if s > 0 else "north", 0.13, ro, 0.07)
                A.tete((8 + s * 4.18, 10.0, u), "east" if s > 0 else "west", 0.13, ro, 0.07)
        A.tube([(40 + 1.05 * math.cos(t_), 12.55 + 0.78 * math.sin(t_), 8) for t_ in [2 * math.pi * i / 26 for i in range(26)]], 0.17, fer(A), 10, ferme=True)
    o.D("lf_toit", toit)
    o.D("lf_verre", lambda A: A.boite((4.62, 1.4, 4.62), (11.38, 9.7, 11.38), mat(A, "ambre", "verre_flamme", 8, 4.7, 8), 0), sans_ombre=True)
    for n, prof in LF.items():
        av = {"pied": ("lf",), "verre": ("lf", "lf_verre")}.get(n, ("lf_toit",))
        poser_facettes(o, carre_(n, prof), {f"{n}0": 2 if n in ("verre", "toit") else 1}, avec=av, devant=0.7, sol=False, lumineux=n == "verre", sans=("lf_verre",) if n != "verre" else ("lf_toit",))
    q = [(x + 32, y, z) for x, y, z in croise("anneau", -1.6, 11.6, 1.6, 13.5)["anneau_00"]]
    o.F("anneau_00", q, avec=("lf_toit",), devant=0.5, sol=False, ajour=True)
    for k in ("anneau_01", "anneau_10", "anneau_11"):
        o.F(k, q, pareil="anneau_00", ajour=True)
    w = 4.15
    o.F("dessous", [(8 - w, 0, 8 + w), (8 - w, 0, 8 - w), (8 + w, 0, 8 - w), (8 + w, 0, 8 + w)], avec=("lf",), devant=0.4, sol=False, densite=0.45)
    poser_support(o, fer, ("lf", "lf_toit", "lf_verre"), 0.75)
    o.reglage = {"accent": 0.45, "plancher": 0.18}
    return o


# =============================================================================================== lanterne orientale et lustre
LO = dict(pied=[(3.45, 2.4), (1.9, 0.0)], verre=[(3.5, 9.0), (3.5, 2.4)], dome=[(2.7, 11.3), (3.75, 9.0)], pointe=[(0.6, 13.3), (2.7, 11.3)])
VERRES = ((1.0, 0.12, 0.035), (1.0, 0.52, 0.05), (1.0, 0.24, 0.03), (1.0, 0.66, 0.13))              # rouges et ambres de la lanterne d'avant
VERRES_LU = ((0.055, 0.20, 1.0), (1.0, 0.10, 0.04), (0.055, 0.20, 1.0), (1.0, 0.10, 0.04))           # bleu et rouge du lustre d'avant


def lanterne_orientale_points(pose):
    dy = {"sol": 0.0, "mur": 1.5, "plafond": 1.6}[pose]
    P = {}
    for n, prof in LO.items():
        for k, q in bandes(n, prof, 8).items():
            P[k] = ([(x, y + dy, z) for x, y, z in q], k, n == "verre")
    for k, q in bandes("fleche", [(0.42, 14.4), (0.42, 13.2)], 4).items():
        P[k] = ([(x, y + dy, z) for x, y, z in q], k, False)
    if pose != "sol":
        for k, q in disque("dessous", 1.9, 0.0, 8, haut=False).items():
            P[k] = ([(x, y + dy, z) for x, y, z in q], k, False)
    if pose == "mur":
        for k, q in support_points().items():
            P[k] = (q, k, False)
    return P


def laiton_vieux(A):
    return mat(A, "laiton_v", "laiton", usure=0.9, crasse=0.8, val=1.25)


def _pan(a, d, c=(8.0, 8.0)):
    """Repère d'un pan vertical : u à droite vu du dehors, v en haut, w vers le dehors ; à la distance d de l'axe c."""
    from mathutils import Matrix
    n = np.array((math.cos(a), 0.0, math.sin(a)))
    h = np.array((0.0, 1.0, 0.0))
    u = np.cross(h, n)
    p = np.array((c[0], 0.0, c[1])) + n * d
    return Matrix(((u[0], h[0], n[0], p[0]), (u[1], h[1], n[1], p[1]), (u[2], h[2], n[2], p[2]), (0, 0, 0, 1)))


def panneau_ajoure(A, a0, r, y0, y1, m, coul, k, c=(8.0, 8.0)):
    """Un pan de laiton découpé (étoile et gouttes) devant un verre de couleur éclairé."""
    from mathutils import Matrix
    ap = r * math.cos(math.pi / 8)
    L = 2 * r * math.sin(math.pi / 8)
    ym, h, e_ = (y0 + y1) / 2, (y1 - y0) / 2, L / 2.7

    def pose(pts2, prof, ep, ma, trous=()):
        q = A.profil(pts2, "z", 0.0, ep, ma, trous=trous, biseau=0.03)
        q.matrix_world = _pan(a0, ap + prof + ep / 2, c) @ Matrix.Identity(4)
        return q
    e = [(q * math.cos(math.pi * i / 8 + math.pi / 2), ym + q * math.sin(math.pi * i / 8 + math.pi / 2)) for i in range(16) for q in ((1.02 if i % 2 == 0 else 0.56) * e_,)]
    trous = [e]
    rond = lambda u, v, a, b, n: [(u + a * math.cos(t), v + b * math.sin(t)) for t in [2 * math.pi * i / n for i in range(n)]]
    for s in (-1, 1):
        y = ym + s * h * 0.66
        trous.append([(0.42 * e_ * math.sin(t) * (1 - 0.35 * math.cos(t) * s), y + 0.80 * e_ * math.cos(t)) for t in [2 * math.pi * i / 20 for i in range(20)]])
        for u in (-0.92, 0.92):
            trous.append(rond(u * e_, ym + s * h * 0.40, 0.21 * e_, 0.30 * e_, 14))
            trous.append(rond(u * e_, ym + s * h * 0.84, 0.21 * e_, 0.21 * e_, 14))
    bord = [(-L / 2, y0), (L / 2, y0), (L / 2, y1), (-L / 2, y1)]
    pose(bord, -0.16, 0.16, m, trous)
    pose(bord, -0.55, 0.05, mat(A, f"verre_c{k}", "verre_colore", coul))


def lanterne_orientale():
    """Laiton ajouré et verres de couleur : quatre couleurs, deux fois autour."""
    o = ObjetF("lanterne_orientale", (128, 128))

    def corps(A):
        m = laiton_vieux(A)
        tourne(A, [(3.5, 2.55), (3.62, 2.3), (3.3, 2.05), (2.9, 1.5), (2.2, 0.9), (2.1, 0.55), (2.25, 0.3), (1.95, 0.0), (0.01, 0.0)], m, 8, lisse=False)
        for i in range(8):                                                                     # colonnettes aux angles
            t = 2 * math.pi * (i - 0.5) / 8
            A.cylindre((8 + 3.5 * math.cos(t), 2.3, 8 + 3.5 * math.sin(t)), (8 + 3.5 * math.cos(t), 9.1, 8 + 3.5 * math.sin(t)), 0.17, m, 12)
        tourne(A, [(0.45, 13.6), (0.7, 13.2), (0.95, 12.7), (1.35, 12.2), (2.3, 11.6), (2.72, 11.3), (2.85, 11.05), (3.3, 10.2), (3.6, 9.5), (3.85, 9.25), (3.85, 8.95), (3.4, 8.9)], m, 8, lisse=False)
        for i in range(8):                                                                     # nervures du dôme
            t = 2 * math.pi * (i - 0.5) / 8
            A.tube([(8 + r * math.cos(t), y, 8 + r * math.sin(t)) for r, y in ((3.75, 9.2), (3.35, 10.2), (2.8, 11.25), (1.4, 12.2), (0.75, 13.2))], 0.13, m, 8)
        A.cylindre((8, 13.2, 8), (8, 14.4, 8), 0.40, m, 20, 0.08)
        A.cylindre((8, 13.55, 8), (8, 13.95, 8), 0.56, m, 20, 0.12)
    o.D("lo", corps)
    o.D("lo_pans", lambda A: [panneau_ajoure(A, 2 * math.pi * i / 8, 3.5, 2.4, 9.0, laiton_vieux(A), VERRES[i % 4], i % 4) for i in range(8)], sans_ombre=True)
    for n, prof in LO.items():
        poser_facettes(o, bandes(n, prof, 8), {f"{n}0": 4 if n == "verre" else 2}, avec=("lo", "lo_pans") if n == "verre" else ("lo",), devant=0.6, sol=False, lumineux=n == "verre", densite=1.0 if n != "pied" else 0.8)
    poser_facettes(o, bandes("fleche", [(0.42, 14.4), (0.42, 13.2)], 4), {"fleche0": 1}, avec=("lo",), devant=0.4, sol=False)
    poser_facettes(o, disque("dessous", 1.9, 0.0, 8, haut=False), {}, avec=("lo",), devant=0.3, sol=False, densite=0.6)
    poser_support(o, laiton_vieux, ("lo", "lo_pans"), 0.6)
    o.reglage = {"accent": 0.4, "plancher": 0.18}
    return o


LU = dict(cul=[(3.2, 1.9), (0.7, 0.2)], corps=[(3.4, 6.4), (3.4, 1.9)], dome=[(0.9, 9.0), (3.7, 6.4)])
LU_R = 9.6                                                             # distance des verrines à l'axe


def lustre_points():
    P = {}
    for n, prof in LU.items():
        for k, q in bandes(n, prof, 8).items():
            P[k] = (q, k, n == "corps")
    for k, q in bandes("rosace", [(2.2, 16.0), (0.8, 15.0)], 4).items():
        P[k] = (q, k, False)
    for k, q in croise("chaine", -0.8, 8.8, 0.8, 15.2).items():
        P[k] = (q, "chaine", False)
    for i in range(4):                                                 # quatre plans : deux bras chacun, vus des deux côtés
        a = 2 * math.pi * i / 8
        for s in (1, -1):
            q = plaque(-10.8, 0.4, 10.8, 5.0, 0.0, s > 0)
            P[f"bras{i}{'a' if s > 0 else 'b'}"] = ([(8 + x * math.cos(a), y, 8 + x * math.sin(a)) for x, y, _ in q], "bras", False)
    for i in range(8):
        a = 2 * math.pi * i / 8
        c = (8 + LU_R * math.cos(a), 8 + LU_R * math.sin(a))
        for k, q in bandes("v", [(1.55, 5.6), (1.05, 2.9)], 4, 0.5 + i / 2, c).items():
            P[f"verrine{i}_{k[-1]}"] = (q, f"verrine_{i % 4}", True)
    return P


def lustre():
    o = ObjetF("lustre_oriental", (128, 128))

    def corps(A):
        m = laiton_vieux(A)
        tourne(A, [(3.25, 2.05), (3.4, 1.85), (2.9, 1.5), (1.9, 1.15), (1.1, 0.95), (0.95, 0.65), (0.5, 0.25), (0.01, 0.2)], m, 8, lisse=False)
        tourne(A, [(0.7, 9.4), (0.95, 9.0), (1.3, 8.5), (2.5, 7.6), (3.3, 6.9), (3.75, 6.6), (3.75, 6.3), (3.3, 6.25)], m, 8, lisse=False)
        for i in range(8):
            t = 2 * math.pi * (i - 0.5) / 8
            A.cylindre((8 + 3.4 * math.cos(t), 1.8, 8 + 3.4 * math.sin(t)), (8 + 3.4 * math.cos(t), 6.5, 8 + 3.4 * math.sin(t)), 0.17, m, 12)
            A.tube([(8 + r * math.cos(t), y, 8 + r * math.sin(t)) for r, y in ((3.65, 6.6), (2.6, 7.6), (1.35, 8.55), (0.95, 9.0))], 0.13, m, 8)
        tourne(A, [(2.2, 16.0), (2.2, 15.75), (1.5, 15.4), (0.8, 15.0)], m, 40)
    o.D("lu", corps)
    o.D("lu_pans", lambda A: [panneau_ajoure(A, 2 * math.pi * i / 8, 3.4, 1.9, 6.4, laiton_vieux(A), VERRES_LU[i % 4], i % 4) for i in range(8)], sans_ombre=True)
    for n, prof in LU.items():
        poser_facettes(o, bandes(n, prof, 8), {f"{n}0": 4 if n == "corps" else 2}, avec=("lu", "lu_pans") if n == "corps" else ("lu",), devant=0.6, sol=False, lumineux=n == "corps", densite=0.85)
    poser_facettes(o, bandes("rosace", [(2.2, 16.0), (0.8, 15.0)], 4), {"rosace0": 1}, avec=("lu",), devant=0.6, sol=False, densite=0.6)

    def chaine(A):
        m = laiton_vieux(A)
        for i in range(8):
            y = 8.9 + i * 0.86
            pts = []
            for k in range(18):
                t = 2 * math.pi * k / 18
                u, v = 0.36 * math.cos(t), 0.62 * math.sin(t)
                pts.append((60 + (u if i % 2 == 0 else u * 0.25), y + v, 8 + (u * 0.9 if i % 2 else 0)))
            A.tube(pts, 0.13, m, 8, ferme=True)
    o.D("chaine", chaine)
    o.F("chaine", plaque(59.2, 8.8, 60.8, 15.2, 8.0), avec=("chaine",), devant=1.0, ajour=True, sol=False)

    def bras(A):
        """Deux bras en volute, coupelle et bobèche au bout."""
        m = laiton_vieux(A)
        X = 90.0
        for s in (-1, 1):
            A.tube([(X + s * 2.8, 3.6, 8), (X + s * 4.6, 2.0, 8), (X + s * 6.6, 1.0, 8), (X + s * 8.5, 1.25, 8), (X + s * LU_R, 2.5, 8)], 0.30, m, 14)
            A.tube([(X + s * (4.6 + 0.72 * math.cos(t) * (1 - t / 9)), 3.35 + 0.72 * math.sin(t) * (1 - t / 9), 8) for t in [0.3 * k for k in range(20)]], 0.17, m, 10)
            tourne(A, [(0.9, 3.05), (1.15, 2.95), (0.9, 2.6), (0.35, 2.3), (0.25, 1.9), (0.01, 1.8)], m, 30, (X + s * LU_R, 8.0))
    o.D("bras", bras)
    o.F("bras", plaque(90 - 10.8, 0.4, 90 + 10.8, 5.0, 8.0), avec=("bras",), devant=2.0, ajour=True, sol=False)

    def verrines(A):
        for i in range(4):
            X = 120.0 + i * 6
            w = lambda q, y: [(X - q, y, 8 - q), (X + q, y, 8 - q), (X + q, y, 8 + q), (X - q, y, 8 + q)]
            b, h = 1.05 / R2, 1.55 / R2
            A.forme(w(b, 2.9) + w(h, 5.6), [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)], mat(A, f"verrine{i}", "verre_verrine", (0.055, 0.20, 1.0), 2.9, 5.6), "x", biseau=0.06)
            m = laiton_vieux(A)
            for y, q in ((2.98, b + 0.03), (5.50, h + 0.02)):
                p = w(q, y)
                for a, c in zip(p, p[1:] + p[:1]):
                    A.cylindre(a, c, 0.10, m, 8)
    o.D("verrines", verrines)
    for i in range(4):
        q = bandes("v", [(1.55, 5.6), (1.05, 2.9)], 4, 0.5, (120.0 + i * 6, 8.0))["v0_1"]
        o.F(f"verrine_{i}", q, avec=("verrines",), devant=0.5, sol=False, lumineux=True)
    o.reglage = {"accent": 0.4, "plancher": 0.18}
    return o


# =============================================================================================== lits superposés
def lit():
    """Lits de caserne : tubes verts écaillés, sommier à ressorts, matelas rayé taché, couverture de laine, oreiller. Tête et pied, même planche."""
    o = ObjetF("lit_superpose", (256, 128))

    def tube(A):
        return mat(A, "tube", "peint_rouille", (0.042, 0.092, 0.070), 0.34, 5.0, crasse=0.65, taille=2.0)

    def ressort(A):
        return mat(A, "ressort", "acier", val=0.7, sat=0.5, rouille=0.6)

    def montants(A):
        m = tube(A)
        for x in (2.0, 14.0):
            A.cylindre((x, -0.2, 8), (x, 30.5, 8), 0.84, m, 28)
            A.cylindre((x, 30.2, 8), (x, 31.0, 8), 0.95, m, 28, 0.25)
            for y in (5.7, 21.7):
                A.cylindre((x, y - 1.0, 8), (x, y + 1.0, 8), 0.99, m, 28, 0.10)
                A.tete((x, y, 7.05), "north", 0.30, m, 0.12, "six")
    o.D("montants", montants)
    a = dict(avec=("montants",), devant=0.5, sol=False)
    o.F("montant_n", [(3, 31, 7.25), (3, 0, 7.25), (1, 0, 7.25), (1, 31, 7.25)], **a)
    o.F("montant_e", [(3, 31, 8.75), (3, 0, 8.75), (3, 0, 7.25), (3, 31, 7.25)], **a)
    o.F("montant_h", [(1, 31, 7.25), (1, 31, 8.75), (3, 31, 8.75), (3, 31, 7.25)], **a)
    X = 40.0

    def couchage(A, z0, tete):
        """Une moitié de lit de 16 de long à partir de z0."""
        m = tube(A)
        for x in (X + 1.35, X + 14.65):
            A.boite((x - 0.33, 5.05, z0 - 2), (x + 0.33, 6.45, z0 + 18), m, 0.12, 3, "z")
        zb = z0 + (1.75 if tete else 14.75)                                                    # traverse du bout, entre les montants
        A.boite((X + 1.2, 5.05, zb - 0.45), (X + 14.8, 6.45, zb + 0.45), m, 0.14, 3, "x")
        coutil = mat(A, "coutil", "coutil", (0.60, 0.575, 0.51), (0.330, 0.350, 0.360))
        A.boite((X + 1.55, 6.3, z0 + 2.4 if tete else z0 - 1.0), (X + 14.45, 9.4, z0 + 17 if tete else z0 + 13.7), coutil, 0.75, 6, "z", bosse=[(4.0, 0.35), (1.6, 0.12)])
        for i in range(12):
            A.cylindre((X + 1.4, 5.7, z0 + 0.7 + i * 1.33), (X + 14.6, 5.7, z0 + 0.7 + i * 1.33), 0.13, ressort(A), 8)
        for i in range(8):
            A.cylindre((X + 2.2 + i * 1.65, 5.6, z0 - 1), (X + 2.2 + i * 1.65, 5.6, z0 + 17), 0.13, ressort(A), 8)
        if tete:
            A.boite((X + 3.4, 9.0, z0 + 3.0), (X + 12.6, 11.1, z0 + 7.2), mat(A, "taie", "coutil", (0.66, 0.62, 0.53), (0.56, 0.52, 0.44)), 0.95, 7, "x", bosse=[(2.2, 0.45), (0.9, 0.12)])
            return
        n = 60
        P, F = [], []
        g = lambda u, v: 0.20 * math.sin(1.1 * u + 0.5 * v) + 0.14 * math.sin(2.3 * u - 1.2 * v + 1) + 0.10 * math.sin(3.9 * v + 0.7 * u)
        for i in range(n + 1):
            for j in range(n + 1):
                u, v = 14.2 * i / n, 13.0 * j / n
                x, z = X + 0.9 + u, z0 + 0.6 + 0.9 * math.sin(0.7 * u + 0.6) * (1 - j / n) + v
                c = max(0.0, abs(u - 7.1) - 6.35) / 0.75
                P.append((x, 10.25 + g(u, v) * (1 - 0.7 * min(1, c)) - 2.4 * min(1, c) ** 1.6, z))
        for i in range(n):
            for j in range(n):
                k = i * (n + 1) + j
                F.append((k, k + 1, k + n + 2, k + n + 1))
        q = A.forme(P, F, mat(A, "laine", "laine", (0.165, 0.178, 0.168)), "x", lisse=True)
        e = q.modifiers.new("ep", "SOLIDIFY")
        e.thickness = 0.35
        s = q.modifiers.new("l", "SUBSURF")
        s.levels = s.render_levels = 1
        A.boite((X + 1.0, 10.05, z0 + 0.2), (X + 15.0, 10.65, z0 + 1.7), mat(A, "bande_l", "laine", (0.40, 0.40, 0.36)), 0.2, 3, bosse=[(1.6, 0.16)])
    o.D("tete", lambda A: couchage(A, 0.0, True))
    o.D("pied", lambda A: couchage(A, 40.0, False))
    for n, z in (("tete", 0.0), ("pied", 40.0)):
        k = dict(avec=(n,), sol=False)
        o.F(f"{n}_haut", [(X + 1, 9.6, z), (X + 1, 9.6, z + 16), (X + 15, 9.6, z + 16), (X + 15, 9.6, z)], devant=2.6, **k)
        o.F(f"{n}_cote", [(X + 15, 9.6, z + 16), (X + 15, 5.0, z + 16), (X + 15, 5.0, z), (X + 15, 9.6, z)], devant=0.5, **k)
        o.F(f"{n}_bout", ([(X + 15, 9.6, z), (X + 15, 5.0, z), (X + 1, 5.0, z), (X + 1, 9.6, z)] if n == "tete" else [(X + 1, 9.6, z + 16), (X + 1, 5.0, z + 16), (X + 15, 5.0, z + 16), (X + 15, 9.6, z + 16)]),
            devant=0.4 if n == "tete" else 0.6, densite=0.7, **k)
    k = dict(avec=("tete",), sol=False)
    o.F("dessous", [(X + 1, 5.0, 16), (X + 1, 5.0, 0), (X + 15, 5.0, 0), (X + 15, 5.0, 16)], devant=0.4, densite=0.5, **k)
    o.F("oreiller_s", [(X + 3.3, 11.1, 7.2), (X + 3.3, 9.3, 7.2), (X + 12.7, 9.3, 7.2), (X + 12.7, 11.1, 7.2)], devant=0.5, **k)
    o.F("oreiller_e", [(X + 12.7, 11.1, 7.2), (X + 12.7, 9.3, 7.2), (X + 12.7, 9.3, 2.9), (X + 12.7, 11.1, 2.9)], devant=0.5, **k)
    o.F("oreiller_h", [(X + 3.3, 11.1, 2.9), (X + 3.3, 11.1, 7.2), (X + 12.7, 11.1, 7.2), (X + 12.7, 11.1, 2.9)], devant=0.5, **k)

    def barriere(A):
        """Barrière du lit du haut (vue de côté, 16 de long), dossier et échelle (vus du bout)."""
        m = tube(A)
        for y in (26.0, 28.1):
            A.cylindre((78, y, 8), (102, y, 8), 0.42, m, 20)
        for x in (82.0, 86.0, 90.0, 94.0, 98.0):
            A.cylindre((x, 24.5, 8), (x, 28.1, 8), 0.34, m, 16)
        for x0, ys in ((120, (9.4, 13.5, 17.6, 21.4)), (150, (10.4, 14.6))):
            for y in ys:
                A.cylindre((x0 + 2.4, y, 8), (x0 + 13.6, y, 8), 0.50, m, 20)
        for x in (4.4, 6.8, 9.2, 11.6):
            A.cylindre((150 + x, 10.4, 8), (150 + x, 14.6, 8), 0.36, m, 16)
    o.D("barriere", barriere)
    k = dict(avec=("barriere",), sol=False, ajour=True, devant=1.0)
    o.F("rampe", plaque(82, 24.6, 98, 28.6, 8.0), **k)
    o.F("echelle", plaque(123, 8.6, 133, 22.2, 8.0), **k)
    o.F("dossier", plaque(153, 9.7, 163, 15.2, 8.0), **k)
    o.reglage = {"accent": 0.45, "plancher": 0.30}
    return o


def lit_points(partie):
    """{nom: (points, image, lumineux)} d'une moitié : partie = tete (montants en z 1..2,5) ou pied (z 14..15,5)."""
    P = {}
    z0, z1 = (1.0, 2.5) if partie == "tete" else (14.0, 15.5)
    for i, x in enumerate((1.0, 13.0)):
        P[f"m{i}_n"] = ([(x + 2, 31, z0), (x + 2, 0, z0), (x, 0, z0), (x, 31, z0)], "montant_n", False)
        P[f"m{i}_s"] = ([(x, 31, z1), (x, 0, z1), (x + 2, 0, z1), (x + 2, 31, z1)], "montant_n", False)
        P[f"m{i}_e"] = ([(x + 2, 31, z1), (x + 2, 0, z1), (x + 2, 0, z0), (x + 2, 31, z0)], "montant_e", False)
        P[f"m{i}_o"] = ([(x, 31, z0), (x, 0, z0), (x, 0, z1), (x, 31, z1)], "montant_e", False)
        P[f"m{i}_h"] = ([(x, 31, z0), (x, 31, z1), (x + 2, 31, z1), (x + 2, 31, z0)], "montant_h", False)
    for j, dy in enumerate((0.0, 16.0)):
        y0, y1 = 5.0 + dy, 9.6 + dy
        g, h = 1.12, 14.88                                              # un rien en retrait des montants : pas de faces confondues
        P[f"l{j}_h"] = ([(g, y1, 0), (g, y1, 16), (h, y1, 16), (h, y1, 0)], f"{partie}_haut", False)
        P[f"l{j}_b"] = ([(g, y0, 16), (g, y0, 0), (h, y0, 0), (h, y0, 16)], "dessous", False)
        P[f"l{j}_e"] = ([(h, y1, 16), (h, y0, 16), (h, y0, 0), (h, y1, 0)], f"{partie}_cote", False)
        P[f"l{j}_o"] = ([(g, y1, 16), (g, y0, 16), (g, y0, 0), (g, y1, 0)][::-1], f"{partie}_cote:miroir", False)
        if partie == "tete":
            P[f"l{j}_n"] = ([(h, y1, 0), (h, y0, 0), (g, y0, 0), (g, y1, 0)], "tete_bout", False)
            a, b = (3.3, 9.3 + dy, 2.9), (12.7, 11.1 + dy, 7.2)
            P[f"o{j}_s"] = ([(a[0], b[1], b[2]), (a[0], a[1], b[2]), (b[0], a[1], b[2]), (b[0], b[1], b[2])], "oreiller_s", False)
            P[f"o{j}_e"] = ([(b[0], b[1], b[2]), (b[0], a[1], b[2]), (b[0], a[1], a[2]), (b[0], b[1], a[2])], "oreiller_e", False)
            P[f"o{j}_o"] = ([(a[0], b[1], a[2]), (a[0], a[1], a[2]), (a[0], a[1], b[2]), (a[0], b[1], b[2])], "oreiller_e", False)
            P[f"o{j}_h"] = ([(a[0], b[1], a[2]), (a[0], b[1], b[2]), (b[0], b[1], b[2]), (b[0], b[1], a[2])], "oreiller_h", False)
        else:
            P[f"l{j}_s"] = ([(g, y1, 16), (g, y0, 16), (h, y0, 16), (h, y1, 16)], "pied_bout", False)
    for i, x in enumerate((1.5, 14.5)):                                  # rampes du haut, vues des deux côtés
        P[f"r{i}_e"] = ([(x, 28.6, 16), (x, 24.6, 16), (x, 24.6, 0), (x, 28.6, 0)], "rampe", False)
        P[f"r{i}_o"] = ([(x, 28.6, 0), (x, 24.6, 0), (x, 24.6, 16), (x, 28.6, 16)], "rampe", False)
    z = (z0 + z1) / 2
    n, y0, y1, dy = ("dossier", 9.7, 15.2, (0.0, 16.0)) if partie == "tete" else ("echelle", 8.6, 22.2, (0.0,))
    for i, d in enumerate(dy):
        P[f"d{i}_s"] = (plaque(3, y0 + d, 13, y1 + d, z), n, False)
        P[f"d{i}_n"] = (plaque(3, y0 + d, 13, y1 + d, z, False), n, False)
    return P


# =============================================================================================== barricade
PLANCHES_B = [(8.0, 2.7, 8.0, 1.80, 0.75, -2.2, "a"), (8.0, 7.8, 7.95, 1.95, 0.80, 1.6, "b"), (8.0, 12.7, 8.05, 1.75, 0.75, -1.1, "c"), (8.0, 7.4, 6.85, 1.55, 0.38, 43.0, "d")]    # centre, demi-hauteur, demi-épaisseur, tour z


def barricade_points():
    P = {}
    for x, y, z, h, e, a, n in PLANCHES_B:
        t = math.radians(a)
        c, s = math.cos(t), math.sin(t)
        L = 8.0 if n != "d" else 9.0
        R_ = lambda u, v, w: (x + u * c - v * s, y + u * s + v * c, z + w)
        F = {"n": [R_(L, h, -e), R_(L, -h, -e), R_(-L, -h, -e), R_(-L, h, -e)], "s": [R_(-L, h, e), R_(-L, -h, e), R_(L, -h, e), R_(L, h, e)],
             "h": [R_(-L, h, -e), R_(-L, h, e), R_(L, h, e), R_(L, h, -e)], "b": [R_(-L, -h, e), R_(-L, -h, -e), R_(L, -h, -e), R_(L, -h, e)],
             "o": [R_(-L, h, -e), R_(-L, -h, -e), R_(-L, -h, e), R_(-L, h, e)], "e": [R_(L, h, e), R_(L, -h, e), R_(L, -h, -e), R_(L, h, -e)]}
        for f, q in F.items():
            if n == "d" and f == "s":
                continue
            P[f"{n}_{f}"] = q
    return P


def barricade():
    """Quatre planches clouées à la hâte : bois gris-brun, peinture bleue passée sur l'une, nœuds, fentes, clous rouillés."""
    o = ObjetF("barricade", (192, 128))

    def detail(A):
        r = alea("barricade")
        for i, (x, y, z, h, e, a, n) in enumerate(PLANCHES_B):
            L = 8.0 if n != "d" else 9.0
            m = {"a": lambda: mat(A, "pl_a", "bois_brut", val=0.98, sat=0.62, teinte=(1.0, 0.90, 0.70), photo="Wood049", echelle=15.0, usure=0.9), "b": lambda: mat(A, "pl_b", "bois_brut", val=0.84, sat=0.60, teinte=(1.0, 0.89, 0.69), photo="Wood049", echelle=14.0, usure=0.9),
                 "c": lambda: mat(A, "pl_c", "bois_brut", val=0.74, sat=0.64, teinte=(1.0, 0.88, 0.67), photo="Wood049", echelle=15.0, usure=0.9),
                 "d": lambda: mat(A, "pl_d", "bois_brut", val=1.14, sat=0.66, teinte=(1.0, 0.88, 0.67), photo="Wood049", echelle=16.0, usure=0.9)}[n]()
            q = A.boite((-L + 0.02, -h + 0.03, -e + 0.02), (L - 0.02, h - 0.03, e - 0.02), m, 0.16, 4, "x", bosse=[(4.0, 0.10), (0.8, 0.03)])
            t = math.radians(a)
            q.location = (x, y, z)
            q.rotation_euler = (0, 0, t)
            c, s = math.cos(t), math.sin(t)
            for u in ((-6.6, 6.5) if n != "d" else (-7.6, 7.5, -0.4)):
                for v in (-0.45, 0.5):
                    uu, vv = u + r.uniform(-0.3, 0.3), v * h
                    p = (x + uu * c - vv * s, y + uu * s + vv * c)
                    clou = mat(A, "clou", "acier", val=0.7, sat=0.9, rouille=0.8, usure=0.8)
                    A.tete((*p, z - e), "north", 0.24, clou, 0.09)
                    A.tete((*p, z + e), "south", 0.20, clou, 0.07)
    o.D("bar", detail)
    for n, q in barricade_points().items():
        k = {"n": 1.0, "s": 0.8, "h": 0.6, "b": 0.6, "o": 0.7, "e": 0.7}[n[-1]]
        o.F(n, q, avec=("bar",), devant=0.12 if n[-1] in "ns" else 0.4, sol=False, densite=k, **({"pareil": n[:-1] + "h"} if n[-1] == "b" else {"pareil": n[:-1] + "o"} if n[-1] == "e" else {}))
    o.reglage = {"accent": 0.5}
    return o
