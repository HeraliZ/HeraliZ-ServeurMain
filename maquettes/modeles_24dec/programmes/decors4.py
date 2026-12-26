"""Décors de la carte, suite (24/12) : rochers, toilettes, lampadaire tombé, tas de ferraille, petite caisse de largage (bloc)."""
import math

import numpy as np

from aides import alea, noir
from base import mat
from decors import _face_boite, _rotation, FACES_G
from facettes import ObjetF
from tours import bandes, disque, poser_facettes, tourne


# =============================================================================================== rochers
RN = 7


def _roc():
    """Anneaux (haut, milieu, bas) d'un rocher anguleux, demi-taille ~1 : [[(x, y, z)] * RN] * 3."""
    r = alea("rocher", 4)
    an = []
    for ray, y, dy in ((0.52, 0.92, 0.10), (1.02, 0.42, 0.12), (0.92, -0.45, 0.0)):
        l = []
        for i in range(RN):
            t = 2 * math.pi * (i + 0.12 * math.sin(3 * i)) / RN
            q = ray * (1 + r.uniform(-0.17, 0.17))
            l.append((q * math.cos(t), y + r.uniform(-dy, dy), 0.88 * q * math.sin(t)))
        an.append(l)
    return an


ROC = _roc()


def roc_faces():
    P = {}
    for k in range(2):
        A, B = ROC[k], ROC[k + 1]
        for i in range(RN):
            j = (i + 1) % RN
            P[f"r{k}_{i}"] = [A[j], B[j], B[i], A[i]]
    v = ROC[0]
    P["h_0"] = [v[0], v[6], v[5], v[1]]
    P["h_1"] = [v[1], v[5], v[4], v[2]]
    P["h_2"] = [v[2], v[4], v[3], v[3]]
    for k in ("h_0", "h_1", "h_2"):
        q = np.array(P[k])
        n = np.cross(q[1] - q[0], q[2] - q[1])
        if n[1] < 0:
            P[k] = [P[k][i] for i in (3, 2, 1, 0)] if k != "h_2" else [P[k][i] for i in (2, 1, 0, 0)]
    return P


# (x, y, z, échelle x y z, rx, ry, rz)
ROCHERS = {"petit": [(8.6, 1.0, 7.0, 4.1, 2.7, 3.4, 4, 20, -5)], "moyen": [(6.6, 2.0, 7.4, 4.9, 4.6, 4.6, 7, 35, -8), (10.9, 0.9, 11.2, 2.9, 2.7, 3.1, -6, 160, 5)],
           "grand": [(9.6, 4.4, 10.6, 8.1, 9.6, 8.6, 5, 15, -6), (2.4, 1.5, 4.6, 4.9, 5.0, 5.2, -9, 200, 10), (14.4, 0.8, 2.6, 3.4, 3.0, 3.6, 5, 95, -4)]}


def rocher():
    """Un seul rocher, moussu dessus ; posé en trois tailles, tourné et étiré."""
    o = ObjetF("rocher", (128, 128))
    E = 6.0

    def detail(A):
        m = mat(A, "roche", "roche_mousse", mousse=0.50, val=1.75)
        p = [tuple(E * np.array(v)) for a in ROC for v in a]
        f = [tuple(range(RN))[::-1], tuple(range(2 * RN, 3 * RN))]
        for k in range(2):
            f += [(k * RN + i, k * RN + (i + 1) % RN, (k + 1) * RN + (i + 1) % RN, (k + 1) * RN + i) for i in range(RN)]
        q = A.forme(p, f, m, "x", biseau=0.35)
        A.bosses(q, [(4.5, 1.0), (1.6, 0.42), (0.6, 0.18)], niveaux=5)
    o.D("roc", detail)
    for n, q in roc_faces().items():
        p = np.array(q) * E
        c = p.mean(0)                                                                          # facette presque plane : photo sur son plan moyen
        u, s, vt = np.linalg.svd(p - c)
        nn = vt[2] * np.sign(vt[2] @ (c + (0, 0.5, 0)))
        o.F(n, [tuple(v - ((v - c) @ nn) * nn) for v in p], avec=("roc",), devant=1.6, sol=False, ciel=1.1)
    o.reglage = {"accent": 0.5}
    return o


def rocher_points(t):
    P = {}
    F = roc_faces()
    R = [(np.array(r[:3]), np.array(r[3:6]), _rotation(*r[6:])) for r in ROCHERS[t]]
    for i, (o_, e, M) in enumerate(R):
        for n, q in F.items():
            p = [M @ (np.array(v) * e) + o_ for v in q]
            c = np.mean(p, 0)
            if max(v[1] for v in p) < 0.35 or any(j != i and np.linalg.norm(M2.T @ (c - o2) / e2) < 0.80 for j, (o2, e2, M2) in enumerate(R)):
                continue                                                                       # sous terre ou dans un autre rocher
            P[f"{i}{n}"] = ([tuple(v) for v in p], n, False)
    return P


# =============================================================================================== toilettes
def _ovale(rx, rz, y, cz, n=8):
    return [(8 + rx * math.cos(2 * math.pi * (i - 0.5) / n), y, cz + rz * math.sin(2 * math.pi * (i - 0.5) / n)) for i in range(n)]


CUV = [(4.45, 5.0, 10.0, 8.9), (4.1, 4.7, 7.6, 8.7), (2.7, 3.3, 0.0, 8.4)]


def toilettes_points():
    P = {}
    for k in range(2):
        A, B = _ovale(*CUV[k]), _ovale(*CUV[k + 1])
        for i in range(8):
            j = (i + 1) % 8
            P[f"c{k}_{i}"] = [A[j], B[j], B[i], A[i]]
    v = _ovale(*CUV[0])
    for j in range(3):
        P[f"siege_{j}"] = [v[j], v[7 - j], v[6 - j], v[j + 1]]
    for k in ("siege_0", "siege_1", "siege_2"):
        q = np.array(P[k])
        if np.cross(q[1] - q[0], q[2] - q[1])[1] < 0:
            P[k] = P[k][::-1]
    a, b = (3.0, 8.6, 0.0), (13.0, 21.0, 4.2)
    P["res_n"] = [(b[0], b[1], a[2]), (b[0], a[1], a[2]), (a[0], a[1], a[2]), (a[0], b[1], a[2])]
    P["res_s"] = [(a[0], b[1], b[2]), (a[0], a[1], b[2]), (b[0], a[1], b[2]), (b[0], b[1], b[2])]
    P["res_o"] = [(a[0], b[1], a[2]), (a[0], a[1], a[2]), (a[0], a[1], b[2]), (a[0], b[1], b[2])]
    P["res_e"] = [(b[0], b[1], b[2]), (b[0], a[1], b[2]), (b[0], a[1], a[2]), (b[0], b[1], a[2])]
    P["res_h"] = [(a[0], b[1], a[2]), (a[0], b[1], b[2]), (b[0], b[1], b[2]), (b[0], b[1], a[2])]
    x0, x1, y0, y1, z = 3.9, 12.1, 10.0, 19.4, 5.1
    P["abat_s"] = [(x0, y1, z), (x0, y0, z), (x1, y0, z), (x1, y1, z)]
    P["abat_h"] = [(x0, y1, 4.2), (x0, y1, z), (x1, y1, z), (x1, y1, 4.2)]
    P["abat_o"] = [(x0, y1, 4.2), (x0, y0, 4.2), (x0, y0, z), (x0, y1, z)]
    P["abat_e"] = [(x1, y1, z), (x1, y0, z), (x1, y0, 4.2), (x1, y1, 4.2)]
    return P


def toilettes():
    """Cuvette de porcelaine crasseuse : émail jauni, coulures brunes, fissure, abattant fendu, eau croupie."""
    o = ObjetF("toilettes_sales", (128, 128))

    def porc(A):
        return mat(A, "porcelaine", "porcelaine")

    def cuvette(A):
        n = 72
        prof = [(3.05, 3.55, 9.55, 8.9), (3.2, 3.7, 10.0, 8.9), (3.9, 4.45, 10.25, 8.9), (4.4, 4.95, 10.05, 8.9), (4.45, 5.0, 9.5, 8.9), (4.3, 4.85, 8.6, 8.8), (4.05, 4.6, 7.4, 8.7), (3.3, 3.9, 4.6, 8.5), (2.75, 3.3, 2.4, 8.4), (2.65, 3.2, 1.2, 8.4),
                (2.95, 3.5, 0.4, 8.4), (2.95, 3.5, 0.0, 8.4)]
        p = [v for a, b, y, cz in prof for v in _ovale(a, b, y, cz, n)]
        f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(prof) - 1) for i in range(n)]
        A.forme(p, f, porc(A), "y", lisse=True)
        ins = [(3.05, 3.55, 9.55, 8.9), (2.6, 3.0, 8.0, 8.8), (1.5, 1.8, 6.4, 8.6)]
        p = [v for a, b, y, cz in ins for v in _ovale(a, b, y, cz, n)]
        A.forme(p, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(2) for i in range(n)], porc(A), "y", lisse=True)
        A.forme(_ovale(2.3, 2.7, 7.4, 8.7, n), [tuple(range(n))], mat(A, "eau_c", "uni", (0.075, 0.046, 0.012), 0.15, crasse=0.3, brillant=0.8), "x")
        for s in (-1, 1):
            A.tete((8 + s * 2.9, 0.55, 8.4), "east" if s > 0 else "west", 0.3, mat(A, "vis_c", "acier", val=0.8, sat=0.6, rouille=0.6), 0.2, "six")
    def traces(A):
        """Traînées brunes : abattant, devant de la cuvette, pied."""
        r = alea("toilettes")
        m = mat(A, "crasse_t", "uni", (0.115, 0.060, 0.022), 0.45, crasse=0.4, grain=0.35, grain_t=0.4)

        def tache_(c, plan, s, k=26):
            ph = [r.uniform(0, 6.28) for _ in range(3)]
            pts = []
            for i in range(k):
                t = 2 * math.pi * i / k
                q = s * (1 + 0.28 * math.sin(2 * t + ph[0]) + 0.20 * math.sin(3 * t + ph[1]) + 0.12 * math.sin(7 * t + ph[2]))
                pts.append((c[0] + q * math.cos(t), c[1] + 1.15 * q * math.sin(t)))
            A.profil(pts, "z", plan - 0.06, 0.14, m, biseau=0.04)
        tache_((7.4, 12.9), 5.05, 1.35)
        for x, y, L in ((6.6, 12.0, 2.6), (7.5, 11.6, 1.9), (8.4, 12.1, 1.2)):                      # coulures sous la tache
            A.boite((x - 0.14, y - L, 4.98), (x + 0.14, y, 5.13), m, 0.05, 2)
        tache_((10.6, 16.2), 5.05, 0.55)
    o.D("traces", traces)
    o.D("cuv", cuvette)

    def reservoir(A):
        A.boite((3.15, 8.65, 0.1), (12.85, 19.9, 4.1), porc(A), 0.7, 6)
        A.boite((2.95, 19.75, -0.05), (13.05, 21.0, 4.3), porc(A), 0.45, 5)
        A.cylindre((8, 20.9, 2.1), (8, 21.12, 2.1), 0.85, mat(A, "chrome", "acier", val=1.5, sat=0.2, rouille=0.3, usure=1.0), 28, 0.08)
        A.boite((3.95, 10.1, 4.35), (12.05, 19.35, 5.05), mat(A, "abattant", "uni", (0.60, 0.565, 0.475), 0.35, crasse=0.75, usure=0.6, usure_c=(0.7, 0.66, 0.55), grain=0.1), 0.34, 5)
        for x in (6.0, 10.0):
            A.cylindre((x - 0.6, 10.3, 4.7), (x + 0.6, 10.3, 4.7), 0.42, mat(A, "chrome", "acier"), 18, 0.05)
    o.D("res", reservoir)
    P = toilettes_points()
    cu = {k: v for k, v in P.items() if k[0] == "c"}
    poser_facettes(o, cu, {}, avec=("cuv",), devant=0.7, sol=True, tolere=0.5)
    for k, v in P.items():
        if k in cu:
            continue
        o.F(k, v, avec=("cuv", "res") if k.startswith("siege") else ("res", "traces"), devant=0.7, sol=False, densite=0.45 if k == "res_n" else 0.8 if k in ("res_o", "res_e", "res_s") else 1.0, **({"pareil": "abat_o"} if k == "abat_e" else {}))
    o.reglage = {"accent": 0.45}
    return o


# =============================================================================================== lampadaire tombé
LA_Y = 2.2                                                             # hauteur de l'axe du mât couché


def couche(q):
    """Solide tourné autour de y (centre 8, 8) -> couché le long de z, axe à la hauteur LA_Y ; le sens des faces est gardé."""
    return [(x, z - 8 + LA_Y, y) for x, y, z in q][::-1]


def _dessus(P, seuil=-0.55):
    """Retire les facettes tournées vers le sol."""
    out = {}
    for k, q in P.items():
        p = np.array(q)
        n = np.cross(p[1] - p[0], p[2] - p[1])
        if n[1] / max(np.linalg.norm(n), 1e-9) > seuil:
            out[k] = q
    return out


def lampadaire_points(partie):
    if partie == "fut":
        return _dessus({k: couche(q) for k, q in bandes("mat", [(1.6, 16.0), (1.6, 0.0)], 8).items()})
    if partie == "pied":
        P = _dessus({k: couche(q) for k, q in bandes("mat2", [(1.6, 8.0), (1.6, 0.0)], 8).items()})
        P.update(_dessus({k: couche(q) for k, q in bandes("cone", [(2.6, 14.2), (1.6, 8.0)], 8).items()}))
        a, b = (3.6, 0.0, 14.2), (12.4, 8.9, 15.6)
        P["pl_n"] = [(b[0], b[1], a[2]), (b[0], a[1], a[2]), (a[0], a[1], a[2]), (a[0], b[1], a[2])]
        P["pl_s"] = [(a[0], b[1], b[2]), (a[0], a[1], b[2]), (b[0], a[1], b[2]), (b[0], b[1], b[2])]
        P["pl_o"] = [(a[0], b[1], a[2]), (a[0], a[1], a[2]), (a[0], a[1], b[2]), (a[0], b[1], b[2])]
        P["pl_e"] = [(b[0], b[1], b[2]), (b[0], a[1], b[2]), (b[0], a[1], a[2]), (b[0], b[1], a[2])]
        P["pl_h"] = [(a[0], b[1], a[2]), (a[0], b[1], b[2]), (b[0], b[1], b[2]), (b[0], b[1], a[2])]
        return P
    P = _dessus({k: couche(q) for k, q in bandes("mat3", [(1.6, 16.0), (1.25, 9.4)], 8).items()})
    R2 = math.sqrt(2)
    l = lambda q: [(x, y + 1.6, z) for x, y, z in couche(q)]
    P.update({k: l(q) for k, q in bandes("tete", [(1.9 * R2, 9.4), (3.7 * R2, 2.6)], 4).items()})
    P.update({k: l(q) for k, q in bandes("chap", [(3.95 * R2, 2.6), (1.6 * R2, 0.2)], 4).items()})
    P["bout"] = l([(8 - 1.6, 0.2, 8 + 1.6), (8 - 1.6, 0.2, 8 - 1.6), (8 + 1.6, 0.2, 8 - 1.6), (8 + 1.6, 0.2, 8 + 1.6)])
    return P


def lampadaire():
    """Vieux lampadaire de fonte verte : platine arrachée, mât cannelé, lanterne aux vitres cassées."""
    o = ObjetF("lampadaire_tombe", (128, 128))

    def vert(A):
        return mat(A, "vert_l", "peint_rouille", (0.030, 0.098, 0.066), 0.42, crasse=0.7, taille=2.0, usure=1.0)

    def pose(A, f, dy=0.0):
        """Construit debout (axe y, centre 8, 8) puis couche tout."""
        from mathutils import Matrix
        avant = set(A.s.collection.objects)
        f()
        M = Matrix(((1, 0, 0, 0), (0, 0, 1, LA_Y - 8 + dy), (0, 1, 0, 0), (0, 0, 0, 1)))
        for q in set(A.s.collection.objects) - avant:
            q.matrix_world = M @ q.matrix_world
            if q.type == "MESH":
                q.data.flip_normals()

    def mat_d(A):
        m = vert(A)
        tourne(A, [(1.55, 40.0), (1.55, 11.2), (1.78, 10.9), (1.78, 10.0), (1.55, 9.7), (1.55, -20.0)], m, 48)
        for i in range(8):                                                                     # cannelures
            t = 2 * math.pi * i / 8
            A.cylindre((8 + 1.52 * math.cos(t), 9.6, 8 + 1.52 * math.sin(t)), (8 + 1.52 * math.cos(t), -20.0, 8 + 1.52 * math.sin(t)), 0.16, m, 10)
    o.D("mat", lambda A: pose(A, lambda: mat_d(A)))

    def pied(A):
        m = vert(A)
        tourne(A, [(2.6, 14.3), (2.75, 13.6), (2.3, 13.0), (2.1, 11.0), (1.75, 9.0), (1.9, 8.6), (1.9, 8.0), (1.55, 7.6), (1.55, -10)], m, 48)
        for i in range(8):
            t = 2 * math.pi * i / 8
            A.tube([(8 + r * math.cos(t), y, 8 + r * math.sin(t)) for r, y in ((2.62, 13.5), (2.15, 12.4), (1.95, 10.6), (1.72, 9.1))], 0.20, m, 10)
    o.D("pied", lambda A: pose(A, lambda: pied(A)))

    def platine(A):
        m = vert(A)
        A.boite((3.7, 0.1, 14.3), (12.3, 8.8, 15.5), m, 0.30, 4)
        for x in (4.9, 11.1):
            for y in (1.4, 7.6):
                A.tete((x, y, 14.3), "north", 0.62, mat(A, "boulon", "acier", val=0.7, sat=0.9, rouille=0.8), 0.4, "six")
                A.cylindre((x, y, 15.3), (x, y, 15.62), 0.5, mat(A, "boulon", "acier", val=0.7, sat=0.9, rouille=0.8), 16)
        A.cylindre((8, 4.4, 15.4), (8, 4.4, 15.62), 1.5, noir(A), 32)
        for i in range(3):
            A.tube([(7.4 + i * 0.6, 4.4 - i * 0.3, 15.4), (7.2 + i * 0.9, 4.0, 15.7)], 0.17, mat(A, f"fil{i}", "uni", ((0.45, 0.03, 0.02), (0.03, 0.10, 0.40), (0.5, 0.38, 0.03))[i], 0.4), 10)
    o.D("platine", platine)

    def tete(A):
        m = vert(A)
        w = lambda q, y: [(8 - q, y, 8 - q), (8 + q, y, 8 - q), (8 + q, y, 8 + q), (8 - q, y, 8 + q)]
        a, b = w(1.9, 9.4), w(3.7, 2.7)
        for i in range(4):
            A.cylindre(a[i], b[i], 0.34, m, 14)
            A.cylindre(b[i], b[(i + 1) % 4], 0.36, m, 14)
            A.cylindre(a[i], a[(i + 1) % 4], 0.36, m, 14)
            mil = lambda p, q: tuple((np.array(p) + q) / 2)
            A.cylindre(mil(a[i], a[(i + 1) % 4]), mil(b[i], b[(i + 1) % 4]), 0.20, m, 12)
        c, d = w(3.95, 2.75), w(1.6, 0.35)
        A.forme(c + d, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)], m, "x", biseau=0.2)
        A.cylindre((8, 0.5, 8), (8, 0.15, 8), 0.9, m, 24, 0.1)
        vi = mat(A, "vitre", "verre_casse")
        a, b = w(1.75, 9.3), w(3.5, 2.8)
        A.forme(a + b, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], vi, "x")
        A.forme(w(1.9, 9.42) + w(1.4, 10.2), [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], m, "x")
    o.D("tete", lambda A: pose(A, lambda: tete(A), 1.6))
    vus = {}
    for partie, g in (("fut", "mat"), ("pied", "pied"), ("tete", "mat")):
        for k, q in lampadaire_points(partie).items():
            f = k.split("_")[0]
            av = {"pl": ("platine",), "tete0": ("tete",), "chap0": ("tete",), "bout": ("tete",), "cone0": ("pied",), "mat20": ("pied",)}.get(f, (g,))
            kk = {}
            if f == "mat30":
                kk["pareil"] = k.replace("mat30", "mat0")
            if f in ("tete0", "chap0"):
                kk = {"pareil": f"{f}_{vus[f]}"} if f in vus else {}
                vus.setdefault(f, k.split("_")[1])
            o.F(k, q, avec=av, devant=0.7, sol=False, sans=tuple(x for x in ("mat", "pied", "platine", "tete") if x not in av), densite=0.8 if f != "pl" else 0.7, **kk)
    o.reglage = {"accent": 0.45, "plancher": 0.2}
    return o


# =============================================================================================== tas de ferraille
PIECES_F = {"tole": (3.4, 0.28, 2.6), "moteur": (1.9, 1.55, 1.5), "poutrelle": (4.3, 0.75, 0.70), "radiateur": (2.3, 1.75, 0.42), "porte": (2.8, 2.5, 0.36), "tuyau": (3.6, 0.42, 0.42)}
SERT_F = ("tole", "poutrelle", "radiateur", "tuyau")                       # le moteur (on dirait une radio) et la portière (un ordinateur) ne servent plus
FUT_F = (2.05, 5.4)                                                    # rayon, longueur du bidon rouillé
TAS_F = {                                                              # (pièce, angle autour du tas, hauteur 0..1 sur la pente, tour à plat, redressement, enfoncement, échelle)
    "petit": [("tole", 40, 0.42, 14, 6, 0.30, 1.05), ("tuyau", 300, 0.55, 40, 18, 0.1, 1.1), ("radiateur", 120, 0.36, -10, 24, 0.25, 1.05), ("poutrelle", 215, 0.62, 30, 14, 0.2, 1.0)],
    "moyen": [("tole", 285, 0.42, -16, 6, 0.35, 1.3), ("poutrelle", 235, 0.52, 58, 14, 0.2, 1.15), ("tuyau", 110, 0.60, 48, 18, 0.0, 1.2), ("radiateur", 350, 0.28, 10, 18, 0.25, 1.25), ("tole", 130, 0.45, 30, 5, 0.35, 1.2),
              ("tuyau", 30, 0.55, 60, 12, 0.1, 1.2), ("tuyau", 190, 0.26, 14, 5, 0.1, 1.25), ("poutrelle", 70, 0.88, 8, 10, 0.3, 1.0)],
    "grand": [("tole", 262, 0.34, -12, 6, 0.40, 1.5), ("tole", 200, 0.52, 20, 6, 0.40, 1.35), ("poutrelle", 300, 0.50, 64, 12, 0.2, 1.4), ("tuyau", 235, 0.72, 44, 18, 0.0, 1.35), ("radiateur", 50, 0.24, 8, 16, 0.25, 1.4),
              ("tole", 95, 0.46, -26, 6, 0.40, 1.45), ("poutrelle", 140, 0.44, 60, 10, 0.2, 1.3), ("radiateur", 325, 0.20, 18, 12, 0.3, 1.35), ("tuyau", 15, 0.62, 56, 14, 0.0, 1.3), ("tuyau", 175, 0.24, 14, 5, 0.1, 1.35),
              ("tole", 20, 0.80, 34, 8, 0.30, 1.15), ("poutrelle", 280, 0.90, 12, 12, 0.3, 1.1)],
}


def fut_couche_points():
    r, L = FUT_F
    P = {k: [(x - 8, y - L / 2, z - 8) for x, y, z in q] for k, q in bandes("b", [(r, L), (r, 0.0)], 8).items()}
    P.update({k: [(x - 8, y - L / 2, z - 8) for x, y, z in q] for k, q in disque("bh", r, L, 8).items()})
    return P


def tas_fer():
    o = ObjetF("tas_fer", (160, 128))
    r = alea("tas_fer")
    X = {n: i * 22.0 for i, n in enumerate(PIECES_F)}

    def rou(A, k):
        c = ((0.300, 0.105, 0.032), (0.165, 0.062, 0.028), (0.120, 0.105, 0.100), (0.210, 0.080, 0.032), (0.250, 0.055, 0.030), (0.420, 0.150, 0.040))[k]
        return mat(A, f"rou{k}", "peint_rouille", c, (0.10, 0.10, 0.80, 0.80, 0.70, 0.05)[k], crasse=0.7, taille=2.1, usure=0.8)

    def tole(A):
        x, (a, h, b) = X["tole"], PIECES_F["tole"]
        n, p, f = 90, [], []
        for i in range(n + 1):
            u = -a + 2 * a * i / n
            for v in (-b, b):
                p.append((x + u, 0.20 * math.sin(2 * math.pi * u / 0.85) + 0.02, v))
        f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]
        q = A.forme(p, f, mat(A, "rou_t", "peint_rouille", (0.330, 0.115, 0.034), 0.30, crasse=0.7, taille=1.6, usure=0.10, rouille=(0.200, 0.066, 0.024), coeur=(0.085, 0.036, 0.018)), "z", lisse=True)
        s = q.modifiers.new("ep", "SOLIDIFY")
        s.thickness = 0.09
    def moteur(A):
        x, (a, h, b) = X["moteur"], PIECES_F["moteur"]
        m, g = rou(A, 1), mat(A, "fonte_m", "acier", val=0.50, sat=0.6, rouille=0.45, usure=1.0, crasse=0.8)
        A.boite((x - a + 0.1, -h + 0.05, -b + 0.15), (x + a - 0.1, h - 0.75, b - 0.15), g, 0.22, 4)
        A.boite((x - a + 0.3, h - 0.85, -b + 0.35), (x + a - 0.3, h - 0.1, b - 0.35), rou(A, 4), 0.20, 4)
        for k in range(4):
            u = x - a + 0.7 + k * 0.82
            A.cylindre((u, h - 0.2, 0), (u, h + 0.0, 0), 0.24, g, 16)
            A.cylindre((u, -0.35, -b + 0.2), (u, -0.35, -b - 0.0), 0.30, noir(A), 18)
            A.cylindre((u, 0.05, b - 0.2), (u, -0.15, b - 0.0), 0.28, g, 16)
        A.cylindre((x + a - 0.2, -0.45, 0.2), (x + a + 0.0, -0.45, 0.2), 0.85, m, 30, 0.05)
        A.cylindre((x + a - 0.2, 0.55, -0.6), (x + a - 0.02, 0.55, -0.6), 0.42, g, 24, 0.05)
        A.cylindre((x - a + 0.15, -0.2, 0), (x - a - 0.0, -0.2, 0), 1.0, g, 30, 0.05)
    def poutrelle(A):
        x, (a, h, b) = X["poutrelle"], PIECES_F["poutrelle"]
        m = rou(A, 0)
        for y in (-h, h - 0.24):
            A.boite((x - a, y, -b), (x + a, y + 0.24, b), m, 0.04, 2)
        A.boite((x - a, -h, -0.13), (x + a, h, 0.13), m, 0.03, 2)
        for u in (-3.6, -2.9, 2.9, 3.6):
            A.cylindre((x + u, h - 0.02, 0.38), (x + u, h + 0.005, 0.38), 0.16, noir(A), 14)
            A.cylindre((x + u, 0, -0.14), (x + u, 0, -0.10), 0.2, noir(A), 14)
    def radiateur(A):
        x, (a, h, b) = X["radiateur"], PIECES_F["radiateur"]
        c = mat(A, "creme_r", "peint_rouille", (0.300, 0.270, 0.230), 0.75, crasse=0.7, taille=1.8)
        for k in range(7):
            u = x - a + 0.33 + k * 0.655
            A.boite((u - 0.27, -h + 0.05, -b + 0.03), (u + 0.27, h - 0.05, b - 0.03), c, 0.22, 5, "y")
        for y in (-h + 0.4, h - 0.4):
            A.cylindre((x - a, y, 0), (x + a, y, 0), 0.24, c, 18)
    def porte(A):
        x, (a, h, b) = X["porte"], PIECES_F["porte"]
        m = rou(A, 2)
        A.boite((x - a + 0.04, -h + 0.04, -b + 0.05), (x + a - 0.04, 0.35, b - 0.05), m, 0.24, 5)
        for p0, p1 in (((x - a + 0.05, 0.2, -b + 0.12), (x - a + 0.42, h - 0.05, b - 0.12)), ((x + a - 0.5, 0.2, -b + 0.12), (x + a - 0.1, h - 0.05, b - 0.12)), ((x - a + 0.1, h - 0.40, -b + 0.12), (x + a - 0.1, h - 0.04, b - 0.12))):
            A.boite(p0, p1, m, 0.12, 3)
        A.boite((x - a + 0.35, 0.25, -0.05), (x + a - 0.4, h - 0.3, 0.05), noir(A), 0)
        A.boite((x + a - 1.35, -0.55, b - 0.08), (x + a - 0.45, -0.25, b + 0.0), mat(A, "chrome_p", "acier", val=1.3, rouille=0.4, usure=1.0), 0.08, 3)
        A.boite((x - a + 0.3, -1.35, b - 0.08), (x + a - 0.3, -1.15, b - 0.0), m, 0.05, 2)
    def tuyau(A):
        x, (a, h, b) = X["tuyau"], PIECES_F["tuyau"]
        m = rou(A, 1)
        A.cylindre((x - a, 0, 0), (x + a, 0, 0), 0.37, m, 28)
        for u in (-a + 0.35, 0.2, a - 0.35):
            A.cylindre((x + u - 0.3, 0, 0), (x + u + 0.3, 0, 0), 0.42, m, 28, 0.06)
        for s in (-1, 1):
            A.cylindre((x + s * (a - 0.02), 0, 0), (x + s * (a + 0.003), 0, 0), 0.27, noir(A), 24)
    for n, f in (("tole", tole), ("moteur", moteur), ("poutrelle", poutrelle), ("radiateur", radiateur), ("porte", porte), ("tuyau", tuyau)):
        if n not in SERT_F:
            continue
        o.D("f_" + n, f)
        c = np.array((X[n], 0, 0))
        for g in FACES_G:
            if n in ("tole", "radiateur", "porte") and g in ("n", "s", "o", "e") and n == "tole":
                continue
            k = dict(avec=("f_" + n,), devant=0.35, sol=False, ciel=1.15, ajour=n in ("radiateur", "porte") and g in ("n", "s"))
            rep = {("tole", "bas"): "haut", ("tuyau", "bas"): "haut", ("tuyau", "n"): "s", ("tuyau", "e"): "o", ("poutrelle", "bas"): "haut", ("poutrelle", "n"): "s", ("poutrelle", "e"): "o", ("radiateur", "n"): "s", ("radiateur", "e"): "o", ("radiateur", "bas"): "haut",
                   ("porte", "bas"): "haut", ("porte", "e"): "o", ("moteur", "bas"): "haut"}.get((n, g))
            if rep:
                k["pareil"] = f"{n}_{rep}"
            o.F(f"{n}_{g}", [tuple(np.array(p) + c) for p in _face_boite(PIECES_F[n], g)], **k)
    XF = 6 * 22.0

    def fut_r(A):
        R, L = FUT_F
        q = tourne(A, [(R * 0.98, L / 2), (R * 0.98, L / 2 - 0.25), (R * 0.93, L / 2 - 0.35), (R * 0.93, 0.95), (R * 0.98, 0.75), (R * 0.93, 0.55), (R * 0.93, -0.55), (R * 0.98, -0.75), (R * 0.93, -0.95), (R * 0.93, -L / 2 + 0.3), (R * 0.98, -L / 2)], rou(A, 3), 60, (XF, 0.0))
        A.bosses(q, [(1.6, 0.30)], niveaux=1)
        tourne(A, [(R * 0.92, L / 2 - 0.12), (0.01, L / 2 - 0.12)], rou(A, 3), 50, (XF, 0.0))
        A.cylindre((XF + 0.9, L / 2 - 0.2, 0.5), (XF + 0.9, L / 2 - 0.02, 0.5), 0.30, noir(A), 18)
    def amas(A):
        """Flanc du tas : ferraille serrée, vue de face (planche commune des quatre côtés)."""
        X0 = 9 * 22.0
        for i in range(250):
            u, v = r.uniform(-0.8, 16.8), r.uniform(-0.6, 11.2)
            s = r.uniform(0.75, 2.5) * (1.0 if i < 170 else 0.55)
            k = r.random()
            m = rou(A, 5 if k < 0.34 else 0 if k < 0.66 else 1 if k < 0.80 else r.choice((2, 3, 4)))
            z = r.uniform(-1.6, -0.2)
            t = (r.uniform(-0.6, 0.6), r.uniform(-0.7, 0.7), r.uniform(-1.6, 1.6))
            g = r.random()
            if g < 0.42:
                A.boite((X0 + u - s, v - s * 0.42, z - 0.22), (X0 + u + s, v + s * 0.42, z + 0.22), m, 0.07, 2, tourne=t)
            elif g < 0.66:
                A.boite((X0 + u - s * 0.6, v - s * 0.5, z - s * 0.4), (X0 + u + s * 0.6, v + s * 0.5, z + s * 0.4), m, 0.12, 3, tourne=t)
            elif g < 0.90:
                c, d = math.cos(t[2]), math.sin(t[2])
                A.cylindre((X0 + u - 1.5 * s * c, v - 1.5 * s * d, z + 0.1), (X0 + u + 1.5 * s * c, v + 1.5 * s * d, z + 0.3), r.uniform(0.12, 0.36), m, 14)
            else:
                A.cylindre((X0 + u, v, z - 0.1), (X0 + u + 0.1, v, z + 0.35), s * 0.62, m, 24, 0.06)
                A.cylindre((X0 + u, v, z), (X0 + u + 0.1, v, z + 0.40), s * 0.25, noir(A), 18)
        A.boite((X0 - 1, -1, -3.0), (X0 + 17, 12, -1.5), mat(A, "fond_a", "uni", (0.060, 0.026, 0.014), 0.9), 0)
    o.D("f_amas", amas)
    X0 = 9 * 22.0
    o.F("amas", [(X0, 10.5, 0.2), (X0, 0, 0.2), (X0 + 16, 0, 0.2), (X0 + 16, 10.5, 0.2)], avec=("f_amas",), devant=1.6, sol=False)

    def sol(A):
        x0 = 7 * 22.0
        for _ in range(230):
            s = r.uniform(0.15, 0.62)
            u, v = 8 + (r.random() ** 0.7) * 7.6 * math.cos(q_ := r.uniform(0, 6.283)), 8 + (r.random() ** 0.7) * 7.6 * math.sin(q_)
            u, v = min(max(u, s + 0.1), 15.9 - s), min(max(v, s + 0.1), 15.9 - s)
            k = r.random()
            m = rou(A, 0 if k < 0.55 else 1 if k < 0.85 else r.choice((2, 3, 4)))
            if r.random() < 0.6:
                A.boite((x0 + u - s, 0.0, v - s * 0.6), (x0 + u + s, 0.14, v + s * 0.6), m, 0.03, 1, tourne=(r.uniform(-0.25, 0.25), r.uniform(0, 3.1), r.uniform(-0.25, 0.25)))
            else:
                a = r.uniform(0, 3.1)
                A.cylindre((x0 + u - 1.3 * s * math.cos(a), 0.14, v - 1.3 * s * math.sin(a)), (x0 + u + 1.3 * s * math.cos(a), 0.18, v + 1.3 * s * math.sin(a)), 0.12, m, 10)
        n = 60
        p, f = [], []
        for i in range(n + 1):
            for j in range(n + 1):
                u, v = 16 * i / n, 16 * j / n
                q = math.hypot(u - 8, v - 8)
                p.append((x0 + u, 0.10 - 0.16 * (q / 7.0) ** 4 + 0.09 * math.sin(1.7 * u + v) * math.cos(1.3 * v), v))
        for i in range(n):
            for j in range(n):
                k = (i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j)
                if min(p[z][1] for z in k) > 0:
                    f.append(k)
        A.forme(p, f, mat(A, "poudre", "gravois", (0.36, 0.170, 0.070), (0.16, 0.075, 0.036), (0.42, 0.150, 0.045)), "x", lisse=True)
    o.D("f_sol", sol)
    x0 = 7 * 22.0
    o.F("sol", [(x0, 0.5, 0), (x0, 0.5, 16), (x0 + 16, 0.5, 16), (x0 + 16, 0.5, 0)], avec=("f_sol",), devant=2.0, ajour=True, densite=0.62)
    o.reglage = {"accent": 0.5, "plancher": 0.3}
    return o


TAS_H = {"petit": (6.3, 6.9), "moyen": (10.2, 8.2), "grand": (14.0, 8.4)}                         # hauteur, rayon au sol : l'encombrement d'avant (même cachette, même collision)


def _tas_rayon(t, h):
    """Rayon du tas à la hauteur h (0..1) : pente plus raide en bas."""
    return TAS_H[t][1] * (1.0 - 0.06 * h - 0.34 * h ** 3.2)


def tas_fer_points(t):
    """Butte irrégulière de ferraille serrée (sept pans, deux étages) et vraies pièces plantées dedans."""
    r = alea("tas_fer_" + t)
    H, R = TAS_H[t]
    P = {"sol": ([(0.2, 0.28, 0.2), (0.2, 0.28, 15.8), (15.8, 0.28, 15.8), (15.8, 0.28, 0.2)], "sol", False)}
    n = 7
    an = [2 * math.pi * (i + r.uniform(-0.16, 0.16)) / n for i in range(n)]

    def couronne(h, jeu):
        return [(8 + (_tas_rayon(t, h) * r.uniform(1 - jeu, 1 + jeu)) * math.cos(a), H * h * r.uniform(1 - 0.12, 1 + 0.12) if h else 0.2, 8 + (_tas_rayon(t, h) * r.uniform(1 - jeu, 1 + jeu)) * math.sin(a)) for a in an]
    C = [couronne(0.0, 0.03), couronne(0.55, 0.06), couronne(0.93, 0.10)]
    for k in range(2):
        for i in range(n):
            j = (i + 1) % n
            lo, hi = C[k], C[k + 1]
            q = [hi[j], lo[j], lo[i], hi[i]]
            w = np.linalg.norm(np.array(lo[j]) - lo[i]) / 16
            h = np.linalg.norm(np.array(hi[i]) - lo[i]) / 10.5
            a, c = r.uniform(0, 1 - min(1, w)), r.uniform(0, 1 - min(1, h))
            u = (a, a + w) if r.random() < 0.5 else (a + w, a)
            P[f"b{k}_{i}"] = (q, f"amas:{u[0]:.3f},{u[1]:.3f},{c:.3f},{min(1, c + h):.3f}", False)
    c = C[2]
    som = tuple(np.mean(c, 0) + (0, 0.35, 0))
    for i in range(0, n, 2):                                                    # sommet, en éventail de quadrilatères
        q = [som, c[(i + 2) % n] if i + 2 <= n else c[0], c[(i + 1) % n], c[i]]
        if i == n - 1:
            q = [som, c[0], c[0], c[i]]
        P[f"bs_{i}"] = (q, f"amas:0.2,0.5,{0.1 * i:.2f},{0.1 * i + 0.25:.2f}", False)
    for i, (nom, phi, h, tour, leve, enf, e) in enumerate(TAS_F[t]):
        a = math.radians(phi)
        dh = 0.04
        pente = math.atan2((_tas_rayon(t, h - dh) - _tas_rayon(t, h + dh)), 2 * dh * H)              # normale inclinée vers le haut
        nn = np.array((math.cos(a) * math.cos(pente), math.sin(pente), math.sin(a) * math.cos(pente)))
        tg = np.array((-math.sin(a), 0.0, math.cos(a)))                         # le long du tas
        mt_ = np.cross(tg, nn)
        mt_ = mt_ if mt_[1] > 0 else -mt_                                      # vers le sommet
        s, k = math.radians(tour), math.radians(leve)
        ax = tg * math.cos(s) + mt_ * math.sin(s)                              # grand axe de la pièce, couché sur la pente
        ax = ax * math.cos(k) + nn * math.sin(k) if nom in ("poutrelle", "tuyau") else ax
        up = nn if nom != "radiateur" else mt_ * math.cos(k) + nn * math.sin(k)          # le radiateur est plaqué contre la pente
        up = up - (up @ ax) * ax
        up /= np.linalg.norm(up)
        M = np.stack([ax, up, np.cross(ax, up)], 1) * e
        c0 = np.array((8 + _tas_rayon(t, h) * math.cos(a), H * h, 8 + _tas_rayon(t, h) * math.sin(a))) + nn * (PIECES_F[nom][2 if nom == "radiateur" else 1] * e - enf - (0.5 if nom in ("poutrelle", "tuyau") else 0.0))
        F = {f"{nom}_{g}": _face_boite(PIECES_F[nom], g) for g in FACES_G if not (nom == "tole" and g not in ("haut", "bas"))}
        for k_, q in F.items():
            p = np.array(q) @ M.T + c0
            if p[:, 1].min() < 0.05:
                p[:, 1] = np.maximum(p[:, 1], 0.05) if nom != "tole" else p[:, 1]
            f = np.cross(p[1] - p[0], p[2] - p[1])
            f = f / max(np.linalg.norm(f), 1e-9)
            if (f @ nn < -0.55 and nom != "tole") or p[:, 1].max() < 0.35:
                continue                                                       # face enfouie
            P[f"p{i}_{k_}"] = ([tuple(v) for v in p], k_, False)
    return P


# =============================================================================================== caisse de largage, version bloc
SB = 15.0 / 49.4


def caisse_bloc_points():
    """Treize faces : palette, corps, couvercle ; tout le détail (nervures, sangles, loquets) est dans l'image."""
    H = (24.6, 24.05, 24.5)
    P = {}
    for n, w, y0, y1 in (("palette", H[0], 0.0, 4.0), ("corps", H[1], 4.0, 33.0), ("couvercle", H[2], 33.0, 37.6)):
        P[n + "_n"] = [(w, y1, -w), (w, y0, -w), (-w, y0, -w), (-w, y1, -w)]
        P[n + "_s"] = [(-w, y1, w), (-w, y0, w), (w, y0, w), (w, y1, w)]
        P[n + "_o"] = [(-w, y1, -w), (-w, y0, -w), (-w, y0, w), (-w, y1, w)]
        P[n + "_e"] = [(w, y1, w), (w, y0, w), (w, y0, -w), (w, y1, -w)]
    w = H[2]
    P["dessus"] = [(-w, 37.6, -w), (-w, 37.6, w), (w, 37.6, w), (w, 37.6, -w)]
    return P


def caisse_bloc():
    from largage import supply_crate
    g = supply_crate()
    o = ObjetF("supply_crate_bloc", (256, 128))
    o.groupes = {k: v for k, v in g.groupes.items() if not k.endswith("_i") and not k.startswith(("malle", "mun_", "bois_l", "grise", "trousse_l", "jerrican_l", "radio", "antenne_l", "sous_d", "fond_d"))}
    tous = tuple(o.groupes)
    for n, q in caisse_bloc_points().items():
        o.F(n, q, avec=tous, devant=2.6, sol=False, ajour=n.startswith("palette"), densite=0.8 if n.startswith("palette") else 1.0, **({"pareil": n[:-1] + "o"} if n in ("palette_e", "couvercle_e") else {"pareil": n[:-1] + "n"} if n in ("palette_s", "couvercle_s") else {}))
    o.reglage = {"accent": 0.55}
    return o
