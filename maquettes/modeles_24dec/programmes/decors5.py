"""Décors de la carte, suite (24/12) : trois échelles, trois coussins, lavabo, radiateur, balustrade, pylône de montagnes russes. Même dessin et mêmes couleurs qu'avant."""
import math

import numpy as np

from aides import alea, noir
from base import mat
from facettes import ObjetF
from tours import tourne


# =============================================================================================== échelles fixes (dos au mur, z 16)
ECH = {"echelle_jaune": 0.0, "echelle_givree": 24.0, "echelle_bois_brut": 48.0}
ECH_Y = {"echelle_jaune": (2.0, 6.0, 10.0, 14.0), "echelle_givree": (2.1, 6.1, 10.1, 14.1), "echelle_bois_brut": (2.5, 7.3, 11.6, 14.6)}
ECH_X = {"echelle_jaune": (1.0, 2.6), "echelle_givree": (1.5, 3.3), "echelle_bois_brut": (1.6, 3.6)}        # montant gauche
ECH_R = {"echelle_jaune": 0.5, "echelle_givree": 0.7, "echelle_bois_brut": 0.62}


def en_maille(A, q):
    """Tube (courbe) changé en maille, pour pouvoir lui donner du relief."""
    import bpy
    bpy.context.view_layer.update()
    m = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    n = bpy.data.objects.new("tube", m)
    n.matrix_world = q.matrix_basis
    for c in q.users_collection:
        c.objects.link(n)
    for k, l in A.pieces.items():
        if q in l:
            l[l.index(q)] = n
    bpy.data.objects.remove(q)
    return n


def echelles():
    """Une planche pour les trois : la face (barreaux et montants découpés), le côté des montants, le dessus des barreaux."""
    o = ObjetF("echelles_fixes", (192, 128))

    def jaune(A):
        m = mat(A, "jaune_ech", "peint_rouille", (0.72, 0.430, 0.012), 0.02, crasse=0.55, taille=1.2, usure=0.75, rouille=(0.20, 0.120, 0.060), coeur=(0.110, 0.075, 0.050), coulures=0.4)
        for x in (1.8, 14.2):
            A.boite((x - 0.78, -1, 14.05), (x + 0.78, 17, 15.95), m, 0.20, 4, "y")
        for y in ECH_Y["echelle_jaune"]:
            A.cylindre((2.4, y, 14.9), (13.6, y, 14.9), 0.5, m, 26)
            for k in range(22):                                                                # stries antidérapantes
                A.cylindre((3.4 + k * 0.42, y, 14.9), (3.55 + k * 0.42, y, 14.9), 0.53, m, 20)
            for x in (1.8, 14.2):
                A.tete((x, y, 14.05), "north", 0.36, mat(A, "ecrou_j", "acier", val=0.9, sat=0.5, rouille=0.4, usure=1.0), 0.18, "six")
    o.D("echelle_jaune", jaune)

    def givree(A):
        X = ECH["echelle_givree"]
        b = mat(A, "bois_g", "bois_givre")
        g = mat(A, "glace", "glace_bleue")
        r = alea("givre")
        for x in (2.4, 13.6):
            A.boite((X + x - 0.88, -1, 14.25), (X + x + 0.88, 17, 15.95), b, 0.22, 4, "y", bosse=[(2.4, 0.16)])
            A.boite((X + x - 1.0, 4.2 + r.uniform(-0.4, 0.4), 13.98), (X + x + 1.0, 8.8 + r.uniform(-0.4, 0.4), 14.5), g, 0.30, 5, bosse=[(1.6, 0.40), (0.6, 0.14)])
        for y in ECH_Y["echelle_givree"]:
            A.boite((X + 3.0, y - 0.6, 14.25), (X + 13.0, y + 0.55, 15.4), b, 0.18, 3, "x")
            A.boite((X + 3.1, y + 0.25, 14.15), (X + 12.9, y + 0.98, 15.45), g, 0.26, 5, bosse=[(1.5, 0.34), (0.5, 0.12)])
            for _ in range(4):                                                                 # stalactites
                x, L = X + r.uniform(3.8, 12.2), r.uniform(0.6, 1.9)
                A.cylindre((x, y - 0.4, 14.7), (x, y - 0.4 - L, 14.7), 0.30, g, 12, r2=0.03)
    o.D("echelle_givree", givree)

    def brut(A):
        X = ECH["echelle_bois_brut"]
        e = mat(A, "ecorce", "ecorce_branche")
        c = mat(A, "ficelle_e", "corde", (0.400, 0.285, 0.150), 0.36)
        for s, pts in enumerate((((2.5, -1), (2.45, 3), (2.95, 7.5), (2.6, 11), (2.2, 14), (2.4, 17)), ((13.9, -1), (13.8, 3), (13.2, 7.5), (13.4, 11), (13.75, 14), (13.6, 17)))):
            q = A.tube([(X + x, y, 15.0) for x, y in pts], 0.86, e, 18, res=5)
            A.bosses(en_maille(A, q), [(1.3, 0.28), (0.45, 0.10)], niveaux=3)
        for k, y in enumerate(ECH_Y["echelle_bois_brut"]):
            q = A.tube([(X + 0.9, y - 0.1, 14.0), (X + 4.5, y + 0.12 * (-1) ** k, 14.0), (X + 8, y - 0.10, 14.0), (X + 11.6, y + 0.14 * (-1) ** k, 14.0), (X + 15.1, y, 14.0)], 0.60, e, 16, res=5)
            A.bosses(en_maille(A, q), [(1.2, 0.22), (0.4, 0.08)], niveaux=3)
            for x, a in ((2.6, 0.7), (13.5, -0.7)):                                             # ligatures croisées
                for s in (-1, 1):
                    for d in (-0.34, 0.0, 0.34):
                        t = a * s
                        u = (math.cos(t), math.sin(t))
                        p = lambda q_: (X + x + u[0] * q_ - u[1] * d, y + u[1] * q_ + u[0] * d)
                        A.tube([(*p(-1.25), 15.0), (*p(-1.0), 13.9), (*p(0), 13.28), (*p(1.0), 13.9), (*p(1.25), 15.0)], 0.16, c, 8)
    o.D("echelle_bois_brut", brut)
    for n, X in ECH.items():
        k = dict(avec=(n,), sol=False, sans=tuple(q for q in ECH if q != n))
        o.F(n, [(X + 16, 16, 13.5), (X + 16, 0, 13.5), (X, 0, 13.5), (X, 16, 13.5)], devant=1.0, ajour=True, **k)
        x1 = ECH_X[n][1]
        o.F(n + "_cote", [(X + x1, 16, 16), (X + x1, 0, 16), (X + x1, 0, 14), (X + x1, 16, 14)], devant=0.7, densite=0.8, **k)
        y = ECH_Y[n][1] + ECH_R[n]
        o.F(n + "_dessus", [(X + 3, y, 13.6), (X + 3, y, 15.4), (X + 13, y, 15.4), (X + 13, y, 13.6)], devant=0.7, densite=0.8, **k)
    o.reglage = {"accent": 0.35, "plancher": 0.30}
    return o


# =============================================================================================== coussins
COUSSINS = ("coussin", "coussin_bleu", "coussin_rouge")


def coussin_points():
    """Dôme bas : dessus, quatre pans, quatre côtés, quatre glands (plans en diagonale vus des deux côtés)."""
    c = lambda q, y: [(8 - q, y, 8 - q), (8 + q, y, 8 - q), (8 + q, y, 8 + q), (8 - q, y, 8 + q)]
    A, B, C, D = c(4.4, 4.35), c(7.0, 3.1), c(7.3, 2.0), c(6.9, 0.0)
    P = {"dessus": [A[0], A[3], A[2], A[1]]}
    for i, n in enumerate("nesO"):
        j = (i + 1) % 4
        P[f"pan_{i}"] = [A[j], B[j], B[i], A[i]]
        P[f"haut_{i}"] = [B[j], C[j], C[i], B[i]]
        P[f"bas_{i}"] = [C[j], D[j], D[i], C[i]]
        del n
    for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        a, b = (8 + sx * 6.7, 8 + sz * 6.7), (8 + sx * 8.0, 8 + sz * 8.0)
        q = [(a[0], 3.2, a[1]), (a[0], 0.1, a[1]), (b[0], 0.1, b[1]), (b[0], 3.2, b[1])]
        P[f"gland_{i}a"], P[f"gland_{i}b"] = q, q[::-1]
    return P


def coussin(sorte):
    o = ObjetF(sorte, (96, 96))

    def detail(A):
        t = mat(A, "tissu_" + sorte, "tissu_coussin", sorte)
        n = 90
        p, f = [], []
        for i in range(n + 1):
            for j in range(n + 1):
                u, v = -1 + 2 * i / n, -1 + 2 * j / n
                k = (1 - abs(u) ** 3.2) * (1 - abs(v) ** 3.2)
                y = 2.35 + 2.15 * max(0, k) ** 0.42
                r = math.hypot(u, v)
                y -= 0.75 * math.exp(-(r / 0.16) ** 2)                                           # capiton au milieu, plis en étoile
                y += 0.10 * math.cos(8 * math.atan2(v, u)) * math.exp(-((r - 0.22) / 0.20) ** 2)
                q = 7.3 - 0.35 * (abs(u) ** 8 * abs(v) ** 8)
                p.append((8 + u * q, y, 8 + v * q))
        for i in range(n):
            for j in range(n):
                a = i * (n + 1) + j
                f.append((a, a + 1, a + n + 2, a + n + 1))
        bas = []
        for y, q in ((2.35, 7.3), (1.6, 7.32), (0.7, 7.15), (0.05, 6.7)):
            bas.append([(8 + sx * q if ax else 8 + (-1 + 2 * k / n) * q * sg, y, 8 + (-1 + 2 * k / n) * q * sg if ax else 8 + sx * q) for sx, ax, sg in ((-1, 0, 1), (1, 1, 1), (1, 0, -1), (-1, 1, -1)) for k in range(n)])
        o0 = len(p)
        m = 4 * n
        for l in bas:
            p += l
        for k in range(3):
            f += [(o0 + k * m + i, o0 + k * m + (i + 1) % m, o0 + (k + 1) * m + (i + 1) % m, o0 + (k + 1) * m + i) for i in range(m)]
        q = A.forme(p, f, t, "x", lisse=True)
        A.bosses(q, [(3.2, 0.22), (1.1, 0.07)], niveaux=0)
        co = mat(A, "corde_c", "corde", (0.62, 0.395, 0.095), 0.42, 0.55)
        L = [(8 + a * 7.25, 2.42, 8 + b * 7.25) for a, b in [(-1 + 0.1 * k, -1) for k in range(20)] + [(1, -1 + 0.1 * k) for k in range(20)] + [(1 - 0.1 * k, 1) for k in range(20)] + [(-1, 1 - 0.1 * k) for k in range(20)]]
        A.tube(L, 0.30, co, 12, ferme=True)
        if sorte != "coussin":                                                                  # gros galon torsadé, or et couleur du coussin
            de = mat(A, "torsade_f", "uni", (0.020, 0.030, 0.120) if sorte == "coussin_bleu" else (0.150, 0.010, 0.016), 0.7, crasse=0.4)
            orr = mat(A, "torsade_o", "corde", (0.62, 0.36, 0.075), 0.30, 0.35)
            for s, ax in ((-1, 0), (1, 0), (-1, 1), (1, 1)):
                P = lambda u, y, e, s=s, ax=ax: (8 + s * (7.12 + e), y, 8 + u) if ax else (8 + u, y, 8 + s * (7.12 + e))
                A.cylindre(P(-6.9, 1.12, -0.25), P(6.9, 1.12, -0.25), 0.62, de, 20)
                for k in range(-8, 9):
                    u = k * 0.86
                    A.tube([P(u - 0.62, 0.52, -0.20), P(u - 0.34, 0.78, 0.22), P(u + 0.34, 1.46, 0.22), P(u + 0.62, 1.72, -0.20)], 0.24, orr, 10)
        A.cylindre((8, 3.75, 8), (8, 4.12, 8), 0.72, mat(A, "bouton_c", "laiton", usure=0.8, crasse=0.6, val=1.2), 26, 0.14)
    o.D("coussin", detail)

    def gland(A):
        co = mat(A, "corde_c", "corde", (0.62, 0.395, 0.095), 0.42, 0.55)
        fr = mat(A, "frange", "uni", (0.50, 0.29, 0.055), 0.8, crasse=0.8, grain=0.25, grain_t=0.2)
        X = 40.0
        A.cylindre((X, 3.2, 8), (X, 2.5, 8), 0.16, co, 10)
        A.boite((X - 0.52, 1.95, 7.5), (X + 0.52, 2.75, 8.5), co, 0.40, 5)
        A.cylindre((X, 1.98, 8), (X, 1.78, 8), 0.56, mat(A, "noeud_c", "uni", (0.300, 0.030, 0.030) if sorte != "coussin_bleu" else (0.030, 0.045, 0.200), 0.7, crasse=0.4), 20, 0.05)
        for k in range(26):
            a = 2 * math.pi * k / 26
            A.cylindre((X + 0.36 * math.cos(a), 1.9, 8 + 0.36 * math.sin(a)), (X + 0.72 * math.cos(a), 0.12, 8 + 0.72 * math.sin(a)), 0.13, fr, 8)
    o.D("gland", gland)
    P = coussin_points()
    H = [(0, 6.0, 0), (0, 6.0, 16), (16, 6.0, 16), (16, 6.0, 0)]
    o.F("plan", H, avec=("coussin",), devant=2.0, sol=False, cache=True)
    for k, q in P.items():
        if k.startswith(("dessus", "pan")):
            o.F(k, q, projete="plan")
        elif k.startswith("gland"):
            continue
        else:
            g, i = k.split("_")
            o.F(k, q, avec=("coussin",), devant=0.8, sol=False, densite=0.9, **({"pareil": g + "_0"} if int(i) else {}))
    o.F("gland", [(38.7, 3.2, 8), (38.7, 0.1, 8), (41.3, 0.1, 8), (41.3, 3.2, 8)], avec=("gland",), devant=1.2, ajour=True, sol=False, densite=0.9)
    o.reglage = {"accent": 0.4, "plancher": 0.25}
    return o


# =============================================================================================== lavabo
def lavabo_points():
    P = {}
    a = (2.0, 15.0, 0.6)
    b = (14.0, 15.0, 11.0)
    c0, c1 = (3.4, 11.0, 0.6), (12.6, 11.0, 9.2)                                                 # dessous, plus étroit
    P["av"] = [(a[0], 15, b[2]), (c0[0], 11, c1[2]), (c1[0], 11, c1[2]), (b[0], 15, b[2])]
    P["go"] = [(a[0], 15, a[2]), (c0[0], 11, c0[2]), (c0[0], 11, c1[2]), (a[0], 15, b[2])]
    P["dr"] = [(b[0], 15, b[2]), (c1[0], 11, c1[2]), (c1[0], 11, c0[2]), (b[0], 15, a[2])]
    P["des"] = [(c0[0], 11, c1[2]), (c0[0], 11, c0[2]), (c1[0], 11, c0[2]), (c1[0], 11, c1[2])]
    I, J = [(3.6, 15, 3.4), (12.4, 15, 3.4), (12.4, 15, 9.7), (3.6, 15, 9.7)], [(5.4, 12.2, 4.6), (10.6, 12.2, 4.6), (10.6, 12.2, 8.2), (5.4, 12.2, 8.2)]
    E = [(2, 15, 0.6), (14, 15, 0.6), (14, 15, 11), (2, 15, 11)]
    for i in range(4):
        j = (i + 1) % 4
        P[f"rive_{i}"] = [E[i], I[i], I[j], E[j]]
        P[f"bac_{i}"] = [I[i], J[i], J[j], I[j]]
    P["fond"] = [J[0], J[3], J[2], J[1]]
    p, q = (6.0, 0.0, 2.5), (10.0, 11.2, 6.5)
    P["pied_s"] = [(p[0], q[1], q[2]), (p[0], p[1], q[2]), (q[0], p[1], q[2]), (q[0], q[1], q[2])]
    P["pied_o"] = [(p[0], q[1], p[2]), (p[0], p[1], p[2]), (p[0], p[1], q[2]), (p[0], q[1], q[2])]
    P["pied_e"] = [(q[0], q[1], q[2]), (q[0], p[1], q[2]), (q[0], p[1], p[2]), (q[0], q[1], p[2])]
    P["dos_s"] = [(1.5, 19, 0.7), (1.5, 15, 0.7), (14.5, 15, 0.7), (14.5, 19, 0.7)]
    P["dos_h"] = [(1.5, 19, 0.0), (1.5, 19, 0.7), (14.5, 19, 0.7), (14.5, 19, 0.0)]
    P["dos_o"] = [(1.5, 19, 0.0), (1.5, 15, 0.0), (1.5, 15, 0.7), (1.5, 19, 0.7)]
    P["dos_e"] = [(14.5, 19, 0.7), (14.5, 15, 0.7), (14.5, 15, 0.0), (14.5, 19, 0.0)]
    P["rob_o"] = [(8, 18.8, 0.9), (8, 14.9, 0.9), (8, 14.9, 6.0), (8, 18.8, 6.0)]
    P["rob_e"] = P["rob_o"][::-1]
    P["rob_s"] = [(4.2, 16.6, 2.0), (4.2, 14.9, 2.0), (11.8, 14.9, 2.0), (11.8, 16.6, 2.0)]
    P["rob_n"] = P["rob_s"][::-1]
    return P


def lavabo():
    o = ObjetF("lavabo_sale", (128, 128))

    def porc(A):
        return mat(A, "porcelaine", "porcelaine")

    def vasque(A):
        n = 72

        def anneau_(x0, x1, z0, z1, y, e=0.32):
            cx, cz, rx, rz = (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2
            return [(cx + rx * math.copysign(abs(math.cos(t)) ** e, math.cos(t)), y, cz + rz * math.copysign(abs(math.sin(t)) ** e, math.sin(t))) for t in [2 * math.pi * i / n for i in range(n)]]
        L = [anneau_(5.6, 10.4, 4.8, 8.0, 12.25, 0.6), anneau_(4.6, 11.4, 4.0, 8.9, 13.0, 0.5), anneau_(3.8, 12.2, 3.5, 9.55, 14.3, 0.42), anneau_(3.5, 12.5, 3.3, 9.8, 14.95, 0.40), anneau_(3.1, 12.9, 2.9, 10.2, 15.12, 0.36), anneau_(2.2, 13.8, 0.7, 10.8, 15.08, 0.24),
             anneau_(2.0, 14.0, 0.6, 11.0, 14.8, 0.24), anneau_(2.1, 13.9, 0.6, 10.9, 14.0, 0.24), anneau_(3.0, 13.0, 0.6, 9.8, 12.0, 0.3), anneau_(3.5, 12.5, 0.6, 9.2, 11.0, 0.34)]
        p = [v for l in L for v in l]
        f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(L) - 1) for i in range(n)] + [tuple(range(n)), tuple(range((len(L) - 1) * n, len(L) * n))]
        A.forme(p, f, porc(A), "y", lisse=True)
        A.cylindre((8, 12.2, 6.4), (8, 12.32, 6.4), 0.75, mat(A, "chrome_l", "acier", val=0.9, sat=0.5, rouille=0.45, usure=0.9), 28, 0.04)
        A.cylindre((8, 12.2, 6.4), (8, 12.36, 6.4), 0.48, noir(A), 24)
        tourne(A, [(1.95, 11.3), (1.75, 9.0), (1.65, 5.0), (1.8, 2.0), (2.05, 0.6), (2.05, 0.0)], porc(A), 60, (8.0, 4.5))
        A.boite((1.6, 14.9, 0.02), (14.4, 18.95, 0.68), porc(A), 0.22, 4)
    o.D("vasque", vasque)

    def robinet(A):
        c = mat(A, "chrome_l", "acier", val=0.9, sat=0.5, rouille=0.45, usure=0.9)
        A.cylindre((8, 14.9, 1.75), (8, 17.4, 1.75), 0.55, c, 26, 0.06)
        A.tube([(8, 17.0, 1.75), (8, 18.0, 2.3), (8, 18.1, 3.6), (8, 17.7, 5.0), (8, 16.9, 5.4)], 0.42, c, 16)
        A.cylindre((8, 16.9, 5.4), (8, 16.5, 5.4), 0.50, c, 20, 0.05)
        A.cylindre((8, 14.95, 1.75), (8, 15.2, 1.75), 0.85, c, 26, 0.06)
        for x in (5.2, 10.8):
            A.cylindre((x, 14.95, 2.0), (x, 15.75, 2.0), 0.38, c, 20)
            for a in (0.4, 0.4 + math.pi / 2):
                A.cylindre((x - 0.85 * math.cos(a), 16.0, 2.0 - 0.85 * math.sin(a)), (x + 0.85 * math.cos(a), 16.0, 2.0 + 0.85 * math.sin(a)), 0.24, c, 14, 0.06)
            A.cylindre((x, 15.7, 2.0), (x, 16.25, 2.0), 0.34, c, 18, 0.06)
    o.D("robinet", robinet)
    for k, q in lavabo_points().items():
        rob = k.startswith("rob")
        kk = {}
        if k in ("dr", "pied_e", "dos_e"):
            kk["pareil"] = {"dr": "go", "pied_e": "pied_o", "dos_e": "dos_o"}[k]
        if k in ("rob_e", "rob_n"):
            kk["pareil"] = {"rob_e": "rob_o", "rob_n": "rob_s"}[k]
        o.F(k, q, avec=("robinet",) if rob else ("vasque",), devant=1.2, sol=not rob, ajour=rob, tolere=0.3, densite=0.6 if k == "des" else 1.0, sans=("vasque",) if rob else ("robinet",) if k in ("dos_s",) else (), **kk)
    o.reglage = {"accent": 0.4, "plancher": 0.15}
    return o


# =============================================================================================== radiateur
def radiateur():
    """Radiateur de fonte blanche à onze éléments, tuyaux sombres, robinet ; une face découpée, le reste en volume."""
    o = ObjetF("radiateur_mural", (96, 96))

    def detail(A):
        b = mat(A, "blanc_r", "peint_rouille", (0.66, 0.665, 0.66), 0.20, 5.0, crasse=0.7, taille=1.6, usure=0.6, coulures=0.7)
        s = mat(A, "sombre_r", "acier", val=0.50, sat=0.3, rouille=0.3, usure=0.9)
        for y in (2.55, 13.45):
            A.cylindre((1.0, y, 14.6), (15.0, y, 14.6), 0.48, s, 24)
        for k in range(11):
            x = 1.9 + 1.2 * k
            for z in (13.1, 14.9):
                A.boite((x - 0.48, 3.0, z - 0.52), (x + 0.48, 13.0, z + 0.52), b, 0.40, 6, "y")
            for y in (3.35, 12.65):
                A.boite((x - 0.52, y - 0.55, 12.62), (x + 0.52, y + 0.55, 15.4), b, 0.45, 6)
        A.cylindre((0.0, 2.55, 14.9), (1.2, 2.55, 14.9), 0.32, s, 18)
        A.cylindre((14.6, 12.6, 14.9), (16.0, 12.6, 14.9), 0.32, s, 18)
        A.cylindre((15.4, 12.6, 14.9), (15.4, 12.6, 13.9), 0.36, s, 18)
        A.cylindre((15.4, 12.6, 14.1), (15.4, 12.6, 13.62), 0.78, mat(A, "volant", "uni", (0.20, 0.018, 0.014), 0.4, crasse=0.5, usure=0.7, usure_c=(0.5, 0.2, 0.15)), 24, 0.10)
    o.D("rad", detail)
    k = dict(avec=("rad",), sol=False, ciel=1.15)
    o.F("face", [(16, 14, 12.6), (16, 2, 12.6), (0, 2, 12.6), (0, 14, 12.6)], devant=0.4, ajour=True, **k)
    o.F("haut", [(1.3, 13.2, 12.6), (1.3, 13.2, 15.5), (14.6, 13.2, 15.5), (14.6, 13.2, 12.6)], devant=0.9, densite=0.8, **k)
    o.F("cote", [(1.4, 13.2, 12.6), (1.4, 2.8, 12.6), (1.4, 2.8, 15.5), (1.4, 13.2, 15.5)], devant=0.3, densite=0.8, **k)
    o.reglage = {"accent": 0.4, "plancher": 0.25}
    return o


# =============================================================================================== balustrade de bois
def balustrade():
    o = ObjetF("balustrade_bois", (96, 96))

    def bois(A, k=0):
        return mat(A, f"clair{k}", "bois_brut", val=(2.15, 1.95)[k], sat=0.85, teinte=(1.0, 0.88, 0.66), photo="Wood098", echelle=14.0, usure=0.8, crasse=0.65)
    BAL = [(0.95, 13.2), (0.95, 12.6), (0.55, 12.2), (0.60, 11.8), (0.45, 11.2), (0.62, 9.2), (0.98, 7.6), (1.05, 6.8), (0.90, 6.2), (0.50, 5.8), (0.80, 5.4), (0.50, 5.0), (0.70, 4.0), (0.95, 3.4), (0.60, 2.9), (0.95, 2.6), (0.95, 2.2)]

    def cote(A):
        A.boite((6.65, 13.05, -3), (9.35, 14.95, 19), bois(A), 0.42, 6, "z")
        A.boite((7.05, 1.05, -3), (8.95, 2.45, 19), bois(A, 1), 0.20, 4, "z")
        for z in (1.6, 4.4, 7.2, -1.2):
            tourne(A, BAL, bois(A, 1), 44, (8.0, z))
    o.D("cote", cote)
    X = 40.0

    def poteau(A):
        A.boite((X - 2.45, 13.05, 5.55), (X + 2.45, 15.1, 10.45), bois(A), 0.42, 6)
        A.boite((X - 1.45, 15.0, 6.55), (X + 1.45, 15.95, 9.45), bois(A, 1), 0.45, 6)
        A.boite((X - 1.95, 0.02, 6.05), (X + 1.95, 1.5, 9.95), bois(A), 0.18, 4)
        A.boite((X - 1.42, 1.2, 6.58), (X + 1.42, 13.2, 9.42), bois(A, 1), 0.12, 3, "y")
        for y0, y1, e in ((1.5, 2.0, 0.42), (3.95, 4.5, 0.36), (4.5, 5.5, 0.62), (5.5, 6.05, 0.36), (9.9, 10.25, 0.30), (10.25, 10.75, 0.52), (10.75, 11.1, 0.30), (12.5, 13.1, 0.42)):
            A.boite((X - 1.42 - e, y0, 6.58 - e), (X + 1.42 + e, y1, 9.42 + e), bois(A), min(0.24, (y1 - y0) / 2.2), 4)
        for y0, y1 in ((6.5, 9.45), (2.45, 3.5)):                                                # cadre mouluré autour d'un panneau en creux
            for a, b in (((X - 1.10, y0), (X - 0.86, y1)), ((X + 0.86, y0), (X + 1.10, y1)), ((X - 1.10, y0), (X + 1.10, y0 + 0.24)), ((X - 1.10, y1 - 0.24), (X + 1.10, y1))):
                A.boite((a[0], a[1], 6.44), (b[0], b[1], 6.7), bois(A), 0.08, 3)
    o.D("poteau", poteau)
    k = dict(avec=("cote",), sol=False)
    o.F("balustres", [(8.9, 13.1, 6), (8.9, 2.4, 6), (8.9, 2.4, 0), (8.9, 13.1, 0)], devant=0.2, ajour=True, sans=("poteau",), **k)
    o.F("main_c", [(9.4, 15, 6), (9.4, 13, 6), (9.4, 13, 0), (9.4, 15, 0)], devant=0.3, **k)
    o.F("main_h", [(6.6, 15, 0), (6.6, 15, 6), (9.4, 15, 6), (9.4, 15, 0)], devant=0.3, **k)
    o.F("lisse_c", [(9.0, 2.5, 6), (9.0, 1.0, 6), (9.0, 1.0, 0), (9.0, 2.5, 0)], devant=0.3, **k)
    o.F("lisse_h", [(7.0, 2.5, 0), (7.0, 2.5, 6), (9.0, 2.5, 6), (9.0, 2.5, 0)], devant=0.2, gain=1.15, **k)
    k = dict(avec=("poteau",), sol=False)
    o.F("pot_f", [(X + 1.75, 13, 6.25), (X + 1.75, 1.5, 6.25), (X - 1.75, 1.5, 6.25), (X - 1.75, 13, 6.25)], devant=0.5, tolere=0.2, **k)
    o.F("pomme_c", [(X + 1.45, 16, 6.55), (X + 1.45, 15.1, 6.55), (X - 1.45, 15.1, 6.55), (X - 1.45, 16, 6.55)], devant=0.2, **k)
    o.F("pomme_h", [(X - 1.45, 16, 6.55), (X - 1.45, 16, 9.45), (X + 1.45, 16, 9.45), (X + 1.45, 16, 6.55)], devant=0.2, densite=0.8, **k)
    o.F("pot_b", [(X + 2.0, 1.5, 6.0), (X + 2.0, 0, 6.0), (X - 2.0, 0, 6.0), (X - 2.0, 1.5, 6.0)], devant=0.2, **k)
    o.F("pot_bh", [(X - 2.0, 1.5, 6.0), (X - 2.0, 1.5, 10.0), (X + 2.0, 1.5, 10.0), (X + 2.0, 1.5, 6.0)], devant=0.1, densite=0.6, **k)
    o.F("chap_c", [(X + 2.5, 15.1, 5.5), (X + 2.5, 13.0, 5.5), (X - 2.5, 13.0, 5.5), (X - 2.5, 15.1, 5.5)], devant=0.3, **k)
    o.F("chap_h", [(X - 2.5, 15.1, 5.5), (X - 2.5, 15.1, 10.5), (X + 2.5, 15.1, 10.5), (X + 2.5, 15.1, 5.5)], devant=1.2, **k)
    o.reglage = {"accent": 0.4, "plancher": 0.50}
    return o


# =============================================================================================== pylône de montagnes russes
PY0, PY1 = 3.0, 13.0                                                      # même encombrement qu'avant


def pylone_points():
    """{nom: (points, image, False)} : quatre montants carrés, traverses, croix de Saint-André et goussets, en vraies barres (bords nets)."""
    P = {}

    def V(f, u, y, e):
        """Côté f (n, e, s, o), u le long de la face, e vers l'intérieur."""
        return {0: (u, y, PY0 + e), 1: (PY1 - e, y, u), 2: (16 - u, y, PY1 - e), 3: (PY0 + e, y, 16 - u)}[f]
    for f in range(4):
        for i, (u0, u1) in enumerate(((PY0, PY0 + 1.5), (PY1 - 1.5, PY1))):                        # montants : image couchée, dressée ici
            q = [V(f, u1, 0, 0), V(f, u0, 0, 0), V(f, u0, 16, 0), V(f, u1, 16, 0)]
            P[f"m{f}{i}"] = (q, f"montant_{'ab'[(f + i) % 2]}", False)
            q = [V(f, u1, 0, 1.5), V(f, u0, 0, 1.5), V(f, u0, 16, 1.5), V(f, u1, 16, 1.5)][::-1]
            P[f"n{f}{i}"] = (q, f"montant_{'ba'[(f + i) % 2]}", False)
        for k, y in enumerate((0.5, 8.5)):                                                      # traverses
            q = [V(f, 11.6, y + 0.5, 0.35), V(f, 11.6, y - 0.5, 0.35), V(f, 4.4, y - 0.5, 0.35), V(f, 4.4, y + 0.5, 0.35)]
            P[f"t{f}{k}"] = (q, "traverse", False)
            P[f"u{f}{k}"] = ([q[3], q[2], q[1], q[0]], "traverse", False)
            for s in (-1, 1):                                                                   # croix, à 45 degrés
                e, r, L = 0.75 if s > 0 else 1.0, 0.42 * math.sqrt(0.5), 5.35 * math.sqrt(0.5)
                c = (8.0, y + 4.0)
                R = lambda i, j: (c[0] + s * i * L - s * j * r, c[1] + i * L + j * r)
                q = [V(f, *R(1, 1), e), V(f, *R(1, -1), e), V(f, *R(-1, -1), e), V(f, *R(-1, 1), e)]
                if s < 0:                                                                       # même sens de lecture pour les deux barres
                    q = [q[3], q[2], q[1], q[0]]
                P[f"d{f}{k}{s}"] = (q, "barre_a" if s > 0 else "barre_b", False)
                P[f"e{f}{k}{s}"] = ([q[3], q[2], q[1], q[0]], "barre_b" if s > 0 else "barre_a", False)
            g = 1.05
            P[f"g{f}{k}"] = ([V(f, 8 + g, y + 4 + g, 0.55), V(f, 8 + g, y + 4 - g, 0.55), V(f, 8 - g, y + 4 - g, 0.55), V(f, 8 - g, y + 4 + g, 0.55)], "gousset", False)
    return P


def pylone():
    """Barres d'acier rouge brique du pylône, photographiées à plat : montants, traverse, barres de croix, gousset riveté."""
    o = ObjetF("pylone_montagnes_russes", (128, 48))
    Y = {"montant_a": 0.0, "montant_b": 6.0, "barre_a": 12.0, "barre_b": 18.0, "traverse": 24.0, "gousset": 30.0}
    L = {"montant_a": (16.0, 1.5), "montant_b": (16.0, 1.5), "barre_a": (10.7, 0.84), "barre_b": (10.7, 0.84), "traverse": (7.2, 1.0), "gousset": (2.1, 2.1)}

    def detail(A):
        m = mat(A, "rouge_py", "peint_rouille", (0.185, 0.026, 0.011), 0.30, crasse=0.75, taille=1.5, usure=0.85, rouille=(0.230, 0.078, 0.022), coeur=(0.075, 0.032, 0.016))
        for n, y in Y.items():
            w, h = L[n]
            if n == "gousset":
                A.boite((-1.05, y - 1.05, -0.3), (1.05, y + 1.05, 0.0), m, 0.12, 3)
                for a in (-0.62, 0.62):
                    for b in (-0.62, 0.62):
                        A.tete((a, y + b, 0.0), "south", 0.24, m, 0.16)
                A.tete((0, y, 0.0), "south", 0.34, m, 0.2, "six")
                continue
            A.boite((-w / 2 - 1, y - h / 2, -0.5), (w / 2 + 1, y + h / 2, 0.0), m, 0.14 if h > 1.2 else 0.10, 3, "x")
            if n.startswith("montant"):
                for x in (-7.5, 0.5):                                                           # plaques d'assemblage au droit des traverses
                    A.boite((x - 0.95, y - 0.66, -0.2), (x + 0.95, y + 0.66, 0.12), m, 0.07, 2)
                    for a in (-0.55, 0.55):
                        for b in (-0.34, 0.34):
                            A.tete((x + a, y + b, 0.12), "south", 0.17, m, 0.12)
                    A.cordon((x + 1.05, y - 0.6, 0.02), (x + 1.05, y + 0.6, 0.02), 0.10, m)
            else:
                for x in (-w / 2 + 0.5, w / 2 - 0.5):
                    A.tete((x, y, 0.0), "south", 0.22, m, 0.14)
                    A.tete((x - math.copysign(0.85, x), y, 0.0), "south", 0.22, m, 0.14)
    o.D("pyl", detail)
    for n, y in Y.items():
        w, h = L[n]
        o.F(n, [(-w / 2, y + h / 2, 0), (-w / 2, y - h / 2, 0), (w / 2, y - h / 2, 0), (w / 2, y + h / 2, 0)], avec=("pyl",), devant=0.6, sol=False)
    o.reglage = {"accent": 0.4, "plancher": 0.30}
    return o
