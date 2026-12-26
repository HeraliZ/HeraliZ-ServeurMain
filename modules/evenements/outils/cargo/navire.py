"""Le cargo « BOREAL » : 108 blocs de long, 17,4 de large. Tout le navire est écrit ici, une seule fois : ce qui se voit (faces) et ce qui arrête les pas et les balles (boîtes solides).
Repère : x vers l'avant (-54 arrière, +54 étrave), y vers le haut (0 = surface de l'eau, Y 63 du monde), z vers tribord. Pont principal y = 6, cale y = -5, passerelle y = 16,5."""
import math

import numpy as np

from forme import DECALQUE, LUMIERE, VERRE, Forme

B, FOND, PONT, CALE = 8.7, -6.7, 6.0, -5.0
AV, AR = 36.0, -42.0                        # gaillard, dunette
N1, N2, N3, N4, TOIT = 6.0, 9.5, 13.0, 16.5, 20.0
CX0, CX1 = -42.0, -24.0                     # château


# ====================================================================== la coque
def lisse(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def etrave(y):
    return float(np.interp(y, [-6.7, -4, -1, 1, 6, 9, 11], [43.5, 45.5, 46.6, 47.4, 50.6, 53.0, 54.4]))


def arriere(y):
    return float(np.interp(y, [-6.7, -5, -3, -1, .5, 1.5, 11], [-41.5, -43.5, -46.5, -50.5, -53.2, -54, -54]))


def maitre(y):
    """Demi-largeur au milieu : bouchain arrondi de 2 blocs."""
    return B if y > FOND + 2 else B - 2 + math.sqrt(max(0, 4 - (FOND + 2 - y) ** 2))


XE, XR = 25.0, -27.0


def demi(x, y):
    """Demi-largeur de la coque en (x, y) ; 0 hors du navire."""
    b = maitre(y)
    if x > XE:
        t = (x - XE) / (etrave(y) - XE)
        if t >= 1:
            return 0.0
        p = float(np.interp(y, [-6.7, -2, 3, 6, 10.5], [1.55, 1.75, 2.1, 2.6, 3.1]))
        return b * (1 - t ** p)
    if x < XR:
        t = (XR - x) / (XR - arriere(y))
        if t > 1:
            return 0.0
        k = 1 - .84 * lisse(-3.5, 2.5, y)
        return b * (1 - k * t ** 2.3)
    return b


def normale(x, y):
    e = .05
    dx, dy = (demi(x + e, y) - demi(x - e, y)) / (2 * e), (demi(x, y + e) - demi(x, y - e)) / (2 * e)
    n = np.array([-dx, -dy, 1.0])
    return n / np.linalg.norm(n)


def coque(F):
    F.zone = "dehors"
    XT = [0, .05, .11, .18, .26, .35, .44, .53, .62, .71, .79, .86, .92, .965, 1.0]
    # colonnes : (type, valeur) ; au milieu tous les 4 blocs, aux bouts plus serrées
    cols = [("r", t) for t in reversed(XT)] + [("m", x) for x in np.linspace(XR, XE, 14)[1:-1]] + [("e", t) for t in XT]

    def xcol(c, y):
        return XR - c[1] * (XR - arriere(y)) if c[0] == "r" else XE + c[1] * (etrave(y) - XE) if c[0] == "e" else c[1]

    rangs = [-6.7, -6.45, -5.9, -5.2, -4.7, -3, -2, -1, 0, 1, 1.5, 3.5, 5.5, 6.0, 7.1]
    # longueur développée de chaque colonne (au ras de l'eau) : place des tôles
    s, a = 0.0, []
    for i, c in enumerate(cols):
        if i:
            p, q = cols[i - 1], c
            s += math.hypot(xcol(q, 2) - xcol(p, 2), demi(xcol(q, 2), 2) - demi(xcol(p, 2), 2))
        a.append(s)

    def bandes(R, i0, i1, cote):                                     # lit cols et a au moment de l'appel
        for j in range(len(R) - 1):
            y0, y1 = R[j], R[j + 1]
            mat, H, base = ("carene", 2, 1) if y1 <= 1.001 else ("filet", .5, 1) if y1 <= 1.501 else ("coque", 2, 1.5)
            for i in range(i0, i1):
                # tôles de 4 blocs : la bande est coupée aux joints
                sa, sb = a[i], a[i + 1]
                K = [sa] + [k * 4.0 for k in range(math.ceil(sa / 4 + 1e-6), math.ceil(sb / 4 - 1e-6))] + [sb]
                for k in range(len(K) - 1):
                    f0, f1 = (K[k] - sa) / (sb - sa), (K[k + 1] - sa) / (sb - sa)
                    P = []
                    for f, y in ((f0, y0), (f1, y0), (f1, y1), (f0, y1)):
                        x = xcol(cols[i], y) * (1 - f) + xcol(cols[i + 1], y) * f
                        z = demi(xcol(cols[i], y), y) * (1 - f) + demi(xcol(cols[i + 1], y), y) * f
                        P.append((x, y, z * cote))
                    N = []
                    for x, y, z in P:
                        n = normale(min(etrave(y) - .06, max(arriere(y) + .06, x)), max(y, FOND + .1))
                        N.append((n[0], n[1], n[2] * cote))
                    ia, ib = math.floor((K[k] + 1e-6) / 4), math.floor((y0 + y1) / 2 / H - base / H)
                    A = [(K[k] / 4 - ia, y0), (K[k + 1] / 4 - ia, y0), (K[k + 1] / 4 - ia, y1), (K[k] / 4 - ia, y1)]
                    AB = [(min(1, max(0, u)) if cote > 0 else 1 - min(1, max(0, u)), 1 - ((v - base) / H - ib)) for u, v in A]
                    o = [0, 1, 2, 3] if cote > 0 else [1, 0, 3, 2]
                    F.quad([P[q] for q in o], [N[q] for q in o], [AB[q] for q in o], F.variante(mat, ia + (50 if cote > 0 else 0), ib))

    n = len(cols) - 1
    for cote in (1, -1):
        bandes(rangs[:-1], 0, n, cote)
    # flanc du gaillard (y 6 à 10,3) : ses propres colonnes, bord franc en x = 36
    c2 = [("m", AV)] + [("e", t) for t in XT if t >= .5]
    s2, a2 = 0.0, [0.0]
    for p, q in zip(c2, c2[1:]):
        s2 += math.hypot(xcol(q, 8) - xcol(p, 8), demi(xcol(q, 8), 8) - demi(xcol(p, 8), 8))
        a2.append(s2)
    cols, a = c2, a2
    for cote in (1, -1):
        bandes([6.0, 7.5, 9.0, 9.5, 10.3], 0, len(c2) - 1, cote)
    cols = [("r", t) for t in reversed(XT)] + [("m", x) for x in np.linspace(XR, XE, 14)[1:-1]] + [("e", t) for t in XT]
    # fond plat
    for i in range(n):
        x0, x1 = xcol(cols[i], FOND), xcol(cols[i + 1], FOND)
        z0, z1 = demi(x0 + 1e-4, FOND), demi(x1 - 1e-4, FOND)
        F.poly([(x0, FOND, -z0), (x1, FOND, -z1), (x1, FOND, z1), (x0, FOND, z0)], (1, 0, 0), (0, 0, 1), "carene", pas=4)
    # tableau arrière
    Y = [1.5, 3.5, 5.5, 6.0]
    for j in range(3):
        y0, y1 = Y[j], Y[j + 1]
        z0, z1 = demi(-54, y0), demi(-54, y1)
        F.poly([(-54, y0, -z0), (-54, y0, z0), (-54, y1, z1), (-54, y1, -z1)], (0, 0, 1), (0, 1, 0), "coque", (0, 1.5, 0))
    for y0, y1, m in ((-1, .5, "carene"), (.5, 1, "carene"), (1, 1.5, "filet")):
        x0, x1 = arriere(y0), arriere(y1)
        z0, z1 = demi(x0 + 1e-6, y0), demi(x1 + 1e-6, y1)
        F.poly([(x0, y0, -z0), (x0, y0, z0), (x1, y1, z1), (x1, y1, -z1)], (0, 0, 1), (0, 1, 0), m, (0, 1, 0))
    # bulbe
    c, R = np.array([44.8, -4.35, 0]), np.array([5.4, 1.95, 1.75])
    for i in range(7):
        for k in range(10):
            q = []
            for ii, kk in ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)):
                t, f = ii / 7 * math.pi / 2, kk / 10 * 2 * math.pi
                q.append(np.array([math.sin(t), math.cos(t) * math.cos(f), math.cos(t) * math.sin(f)]))
            P = [c + v * R for v in q]
            Nn = [v / R / np.linalg.norm(v / R) for v in q]
            if np.cross(P[1] - P[0], P[2] - P[0]) @ Nn[0] < 0 or np.linalg.norm(np.cross(P[1] - P[0], P[2] - P[0])) < 1e-9 and np.cross(P[2] - P[0], P[3] - P[0]) @ Nn[0] < 0:
                P, Nn = P[::-1], Nn[::-1]
            F.quad(P, Nn, [(.1, .1), (.5, .1), (.5, .6), (.1, .6)], "carene_1")
    # gouvernail, hélice
    F.boite(-50.4, -6.2, -.22, -47.6, .3, .22, "carene", solide=False)
    F.tube((-49.4, .2, 0), (-49.4, .8, 0), .28, "noir", 8)
    F.tube((-44, -4.1, 0), (-46.8, -4.1, 0), .42, "rouille", 10, "q", r2=.25)
    for k in range(4):
        t = k * math.pi / 2 + .5
        d, e = np.array([0, math.cos(t), math.sin(t)]), np.array([0, -math.sin(t), math.cos(t)])
        c = np.array([-46.4, -4.1, 0])
        P = [c + d * .3 - e * .2 + (.18, 0, 0), c + d * 1.9 - e * .62 + (.38, 0, 0), c + d * 2.0 + e * .5 - (.35, 0, 0), c + d * .3 + e * .25 - (.2, 0, 0)]
        for q in (P, P[::-1]):
            nn = np.cross(q[1] - q[0], q[2] - q[0])
            F.quad(q, nn / np.linalg.norm(nn), [(0, 0), (.5, 0), (.5, .3), (0, .3)], "rouille", (1.25, .95, .6))


def lisses(F, pts, y, h=1.1, mat="uni", teinte=(.88, .87, .80), solide=True, plein=False):
    """Garde-corps le long d'une ligne de points (x, z) : montants, main courante, deux lisses. Les balles passent, on ne tombe pas."""
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        n = max(1, round(L / 1.9))
        for k in range(n + 1):
            x, z = x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n
            F.tube((x, y, z), (x, y + h, z), .035, mat, 4, teinte=teinte)
        for q, r in ((h, .045), (h * .66, .025), (h * .33, .025)):
            F.tube((x0, y + q, z0), (x1, y + q, z1), r, mat, 4, teinte=teinte, pas=4)
        if solide:
            m = max(1, math.ceil(max(abs(x1 - x0), abs(z1 - z0)) / .5)) if abs(x1 - x0) > .01 and abs(z1 - z0) > .01 else 1
            for k in range(m):
                a, b = k / m, (k + 1) / m
                F.solides.append((min(x0 + (x1 - x0) * a, x0 + (x1 - x0) * b) - .05, y, min(z0 + (z1 - z0) * a, z0 + (z1 - z0) * b) - .05,
                                  max(x0 + (x1 - x0) * a, x0 + (x1 - x0) * b) + .05, y + h, max(z0 + (z1 - z0) * a, z0 + (z1 - z0) * b) + .05))


def plancher(F, y, ep, rects, dessus, dessous, zd, zp, trous=(), solide=True, pas=2.0, chants=True):
    """Plancher (dessus y, épaisseur ep) fait de rectangles (x0, z0, x1, z1) percés de trous (mêmes 4 nombres)."""
    for r in decoupe(rects, trous):
        x0, z0, x1, z1 = r
        if solide:
            F.solides.append((x0, y - ep, z0, x1, y, z1))
        if dessus:
            F.zone = zd
            F.poly([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], (1, 0, 0), (0, 0, -1), dessus, pas=pas)
        if dessous:
            F.zone = zp
            F.poly([(x0, y - ep, z0), (x1, y - ep, z0), (x1, y - ep, z1), (x0, y - ep, z1)], (1, 0, 0), (0, 0, 1), dessous, pas=pas)
    for x0, z0, x1, z1 in trous if chants else ():                   # chants des trous
        F.zone = zd or zp
        for p, q in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
            u = np.array([q[0] - p[0], 0, q[1] - p[1]]) / max(1e-6, math.hypot(q[0] - p[0], q[1] - p[1]))
            F.poly([(p[0], y - ep, p[1]), (q[0], y - ep, q[1]), (q[0], y, q[1]), (p[0], y, p[1])][::-1], u, (0, 1, 0), "gris")


def decoupe(rects, trous):
    R = [tuple(map(float, r)) for r in rects]
    for t in trous:
        S = []
        for r in R:
            if t[0] >= r[2] or t[2] <= r[0] or t[1] >= r[3] or t[3] <= r[1]:
                S.append(r)
                continue
            x0, z0, x1, z1 = max(r[0], t[0]), max(r[1], t[1]), min(r[2], t[2]), min(r[3], t[3])
            if x0 > r[0]:
                S.append((r[0], r[1], x0, r[3]))
            if x1 < r[2]:
                S.append((x1, r[1], r[2], r[3]))
            if z0 > r[1]:
                S.append((x0, r[1], x1, z0))
            if z1 < r[3]:
                S.append((x0, z1, x1, r[3]))
        R = S
    return R


def hublot(F, c, long_x, e, za, zb):
    """Hublot dans un mur (milieu c, demi-épaisseur e) : laiton des deux côtés, vraie vitre au milieu, et un fond qui la bouche de loin, quand l'intérieur ne se dessine plus."""
    x, y, z = c
    for f, zone, d in (("+z" if long_x else "+x", zb, e), ("-z" if long_x else "-x", za, -e)):
        F.zone = zone
        F.cuit("hublot", (x, y, z + d) if long_x else (x + d, y, z), f)
        if zone == "dehors":
            F.zone = "volets"
            allumee = (int(abs(x) * 7.3) * 31 + int(y * 3.1) * 17 + int(abs(z) * 5.7) * 13) % 5 < 2
            n = F.AXES[f]
            u, v, o = np.array(n[0], float) * .26, np.array(n[1], float) * .26, np.array(c, float)
            F.quad([o - u - v, o + u - v, o + u + v, o - u + v], np.cross(n[0], n[1]), [(.1, .9), (.9, .9), (.9, .1), (.1, .1)], "uni_d", (1.0, .74, .40) if allumee else (.07, .09, .11),
                   LUMIERE if allumee else None)
    F.zone = "dehors"
    P = [(x + .236 * math.cos(t), y + .236 * math.sin(t), z) if long_x else (x, y + .236 * math.sin(t), z - .236 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 13)[:-1]]
    F.poly(P, (1, 0, 0) if long_x else (0, 0, -1), (0, 1, 0), "verre", (x - .5, y - .5, z + .5), genre=VERRE, entier=True, pas=9)


def mur(F, x0, z0, x1, z1, y0, y1, ep, a, b, portes=(), za=None, zb=None, porte="porte_blanche", cadre="gris", ouvert=1, base=None, lp=1.3, hp=2.35, vues=()):
    """Mur droit de (x0, z0) à (x1, z1), le long de x ou de z, épaisseur ep centrée. a : matière du côté -z (ou -x), b : du côté +z (ou +x) ; za, zb : leurs zones.
    portes : distances du bord gauche au milieu de chaque passage ; ouvert : +1 ou -1, côté où le vantail est rabattu (0 : pas de vantail)."""
    long_x = abs(x1 - x0) > abs(z1 - z0)
    L = abs(x1 - x0) if long_x else abs(z1 - z0)
    e = ep / 2
    base = y0 if base is None else base

    def bloc(s0, s1, ya, yb, solide=True):
        if s1 - s0 < 1e-3 or yb - ya < 1e-3:
            return
        V = [c for c in sorted(vues) if solide and s0 < c < s1 and yb - ya > 2.4]
        if V:                                                         # hublots : on voit à travers, on n'y passe pas
            h, ym = .33, y0 + 1.75
            F.solides.append((x0 + s0, ya, z0 - e, x0 + s1, yb, z0 + e) if long_x else (x0 - e, ya, z0 + s0, x0 + e, yb, z0 + s1))
            s = s0
            for c in V:
                bloc(s, c - h, ya, yb, False)
                bloc(c - h, c + h, ya, ym - h, False)
                bloc(c - h, c + h, ym + h, yb, False)
                s = c + h
                hublot(F, (x0 + c, ym, z0) if long_x else (x0, ym, z0 + c), long_x, e, za, zb)
            bloc(s, s1, ya, yb, False)
            return
        if long_x:
            Q, m, z = (x0 + s0, ya, z0 - e, x0 + s1, yb, z0 + e), {"-z": a, "+z": b, "*": cadre}, {"-z": za, "+z": zb, "*": zb or za}
        else:
            Q, m, z = (x0 - e, ya, z0 + s0, x0 + e, yb, z0 + s1), {"-x": a, "+x": b, "*": cadre}, {"-x": za, "+x": zb, "*": zb or za}
        F.boite(*Q, m, zones=z, base=base, solide=solide)

    s = 0.0
    for c in sorted(portes):
        bloc(s, c - lp / 2, y0, y1)
        bloc(c - lp / 2, c + lp / 2, y0 + hp, y1)
        s = c + lp / 2
        if ouvert:                                                    # vantail rabattu contre le mur, encadrement en relief
            F.zone = (zb if ouvert > 0 else za) or F.zone
            d = e + .05
            if long_x:
                xm, zz = x0 + c + lp / 2, z0 + ouvert * d
                F.boite(xm + .03, y0 + .06, min(zz, zz + ouvert * .06), xm + lp - .05, y0 + hp - .05, max(zz, zz + ouvert * .06), {"+z": porte, "-z": porte, "*": cadre}, entier="+z-z", solide=False)
            else:
                zm, xx = z0 + c + lp / 2, x0 + ouvert * d
                F.boite(min(xx, xx + ouvert * .06), y0 + .06, zm + .03, max(xx, xx + ouvert * .06), y0 + hp - .05, zm + lp - .05, {"+x": porte, "-x": porte, "*": cadre}, entier="+x-x", solide=False)
        for q in (-1, 1):                                             # montants
            p = c + q * (lp / 2 + .03)
            F.zone = zb or za
            if long_x:
                F.boite(x0 + p - .05, y0, z0 - e - .035, x0 + p + .05, y0 + hp + .06, z0 + e + .035, cadre, solide=False)
            else:
                F.boite(x0 - e - .035, y0, z0 + p - .05, x0 + e + .035, y0 + hp + .06, z0 + p + .05, cadre, solide=False)
    bloc(s, L, y0, y1)


def escalier(F, x0, z0, dx, dz, y0, y1, larg, mat="strie", limon="gris", main=(.75, .62, .22), rampe="gd"):
    """Escalier droit qui part de (x0, y0, z0) dans le sens (dx, dz), marches de 0,5 ; (x0, z0) : milieu du pied."""
    n = round((y1 - y0) / .5)
    px, pz = -dz, dx
    for k in range(n):
        s, y = k * .5, y0 + (k + 1) * .5
        d = .5 if k == n - 1 else .56
        xa, xb = x0 + dx * s, x0 + dx * (s + d)
        za, zb = z0 + dz * s, z0 + dz * (s + d)
        X, Z = sorted((xa, xb)), sorted((za, zb))
        if dx:
            Z = [z0 - larg / 2, z0 + larg / 2]
        else:
            X = [x0 - larg / 2, x0 + larg / 2]
        F.boite(X[0], y - .07, Z[0], X[1], y, Z[1], {"+y": mat, "*": "gris"}, solide=False)
        F.solides.append((X[0], y - .5, Z[0], X[1], y, Z[1]))
    H, L = y1 - y0, n * .5
    for c in (-1, 1):
        o = np.array([x0 + px * c * (larg / 2 + .03), 0, z0 + pz * c * (larg / 2 + .03)])
        d = np.array([dx, 0, dz], float)
        e = np.array([px, 0, pz], float) * .03
        a, b = o + (0, y0 - .05, 0), o + d * L + (0, y1 - .05, 0)
        P = [a - (0, .2, 0), b - (0, .2, 0), b + (0, .16, 0), a + (0, .16, 0)]
        for s, q in ((1, P), (-1, P[::-1])):
            q = [p + e * s for p in q]
            nn = np.cross(q[1] - q[0], q[2] - q[0])
            if nn @ e * s < 0:
                q = q[::-1]
            F.poly(q, d, (0, 1, 0), limon)
        F.poly([P[3] - e, P[2] - e, P[2] + e, P[3] + e] if np.cross(P[2] - P[3], e)[1] > 0 else [P[3] + e, P[2] + e, P[2] - e, P[3] - e], d, (0, 1, 0), limon)
        if "gd"[c > 0] in rampe:
            for q in (.95, .5):
                F.tube(a + (0, q + .05, 0), b + (0, q + .05, 0), .03 if q < .9 else .04, "uni", 5, teinte=main)
            for t in (.04, .5, .96):
                p = a + (b - a) * t
                F.tube(p, p + (0, 1.0, 0), .03, "uni", 4, teinte=main)


def echelle(F, x, z, y0, y1, sens, corde=False, teinte=(.80, .66, .22)):
    """Échelle droite contre une paroi ; sens (dx, dz) : du mur vers celui qui grimpe."""
    dx, dz = sens
    px, pz = -dz, dx
    for c in (-1, 1):
        a = (x + px * .26 * c, y0, z + pz * .26 * c)
        F.tube(a, (a[0], y1, a[2]), .03, "corde" if corde else "uni", 5, teinte=(1, 1, 1) if corde else teinte)
    k = y0 + .2
    while k < y1:
        if corde:
            X, Z = sorted((x - px * .28 - dx * .05, x + px * .28 + dx * .05)), sorted((z - pz * .28 - dz * .05, z + pz * .28 + dz * .05))
            F.boite(X[0], k - .02, Z[0], X[1], k + .025, Z[1], "bois", solide=False)
        else:
            F.tube((x - px * .26, k, z - pz * .26), (x + px * .26, k, z + pz * .26), .022, "uni", 5, teinte=teinte)
        k += .38


# ====================================================================== conteneurs
def conteneur(F, x, y, z, couleur, l=6.0, sens=1, ouvert=False, zone="dehors", solide=True, tourne=False, e=3.0, h=3.0):
    """Conteneur posé en (x, y, z) (coin), long de l suivant x (ou z si tourné). ouvert : portes rabattues des deux bouts, on passe dedans."""
    F.zone = zone
    c, p = "cont_" + couleur, "contp_" + couleur
    if tourne:
        X0, X1, Z0, Z1 = x, x + e, z, z + l
        bouts, flancs = ("+z", "-z"), ("+x", "-x")
    else:
        X0, X1, Z0, Z1 = x, x + l, z, z + e
        bouts, flancs = ("+x", "-x"), ("+z", "-z")
    g = .03
    X0, X1, Z0, Z1, y1 = X0 + g, X1 - g, Z0 + g, Z1 - g, y + h - .03
    if not ouvert:
        F.boite(X0, y, Z0, X1, y1, Z1, {bouts[0] if sens > 0 else bouts[1]: p, "-y": "rouille", "*": c}, entier=bouts[0] + bouts[1], pas=3, solide=solide)
    else:
        t = .14
        F.boite(X0, y, Z0, X1, y + .15, Z1, {"+y": "cont_sol", "-y": "rouille", "*": c}, pas=3)
        F.boite(X0, y1 - .12, Z0, X1, y1, Z1, {"-y": "cont_dedans", "*": c}, pas=3)
        for s in (0, 1):
            if tourne:
                xa = X0 if s == 0 else X1 - t
                F.boite(xa, y + .15, Z0, xa + t, y1 - .12, Z1, {"-x" if s == 0 else "+x": c, "+x" if s == 0 else "-x": "cont_dedans", "*": "rouille"}, pas=3, base=y)
            else:
                za = Z0 if s == 0 else Z1 - t
                F.boite(X0, y + .15, za, X1, y1 - .12, za + t, {"-z" if s == 0 else "+z": c, "+z" if s == 0 else "-z": "cont_dedans", "*": "rouille"}, pas=3, base=y)
        for b in (0, 1):                                              # vantaux rabattus le long des flancs
            for s in (0, 1):
                if tourne:
                    zz = Z0 - 1.42 if b == 0 else Z1
                    xx = X0 - .10 if s == 0 else X1 + .02
                    if b == 0 and sens > 0 or b == 1 and sens < 0:
                        continue
                    F.boite(xx, y + .08, zz if b else Z0, xx + .08, y1 - .05, (zz if b else Z0) + 1.42, {"+x": c, "-x": c, "*": "gris"}, solide=False)
                else:
                    zz = Z0 - .10 if s == 0 else Z1 + .02
                    xx = X0 if b == 0 else X1 - 1.42
                    F.boite(xx, y + .08, zz, xx + 1.42, y1 - .05, zz + .08, {"+z": c, "-z": c, "*": "gris"}, solide=False)
    for xx in (X0, X1 - .16):                                          # coins moulés
        for yy in (y, y1 - .16):
            for zz in (Z0, Z1 - .16):
                F.boite(xx - .015, yy - .01, zz - .015, xx + .175, yy + .17, zz + .175, "gris", solide=False, teinte=(.75, .75, .75))


# ====================================================================== petits objets
def bitte(F, x, y, z, long_x=True):
    F.boite(x - (.55 if long_x else .22), y, z - (.22 if long_x else .55), x + (.55 if long_x else .22), y + .08, z + (.22 if long_x else .55), "noir")
    for s in (-1, 1):
        a, b = (x + s * .32, z) if long_x else (x, z + s * .32)
        F.tube((a, y + .08, b), (a, y + .62, b), .14, "noir", 8, solide=True)
        F.tube((a, y + .62, b), (a, y + .70, b), .19, "noir", 8, "q")


def bouee(F, x, y, z, axe):
    F.anneau((x, y, z), axe, .30, .075, "uni", 12, 6, teinte=lambda i: (.80, .20, .13) if i % 3 else (.95, .93, .88))


def extincteur(F, x, y, z, mat="uni_d", face=0):
    F.cuit("extincteur", (x, y, z), face)
    if F.O:
        return
    F.tube((x, y + .1, z), (x, y + .62, z), .10, mat, 8, "q", teinte=(.80, .11, .09))
    F.tube((x, y + .62, z), (x, y + .72, z), .04, mat, 6, "q", teinte=(.15, .15, .15))


BLANCHE, CHAUDE = (1.0, .97, .90), (1.0, .72, .42)                   # couleur des lampes (plafonniers, lampes de chevet)


def lampe(F, x, y, z, portee=9.0, long_x=True, couleur=None, mat="lampe"):
    """Plafonnier : réglette à tubes (locaux de travail), globe de laiton (cabines, passerelle)."""
    if F.O:
        F.cuit("applique" if couleur else "neon", (x, y, z), 0 if long_x or couleur else 90)
        F.lampes.append((x, y - (.28 if couleur else .22), z, portee, *(couleur or BLANCHE)))
        return
    a, b = (.42, .12) if long_x else (.12, .42)
    F.boite(x - a, y - .10, z - b, x + a, y, z + b, "uni", solide=False, teinte=(.55, .55, .52), sans="-y")
    F.boite(x - a + .03, y - .15, z - b + .03, x + a - .03, y - .10, z + b - .03, mat, solide=False, sans="+y", genre=LUMIERE, entier="-y")
    F.lampes.append((x, y - .35, z, portee, *(couleur or BLANCHE)))


def projecteur(F, x, y, z, vers, portee=13.0):
    """Projecteur de pont sur un support, tourné vers un point."""
    d = np.array(vers, float) - (x, y, z)
    d /= np.linalg.norm(d)
    c = np.array([x, y, z])
    F.tube(c - d * .16, c + d * .12, .14, "noir", 8, "p", r2=.22)
    F.tube(c + d * .12, c + d * .125, .20, "lampe", 8, "q", r2=.20, genre=LUMIERE)
    F.lampes.append((*(c + d * .5), portee, *BLANCHE))


def chevet(F, x, y, z, portee=4.5):
    """Lampe de chevet allumée : pied, abat-jour, lumière chaude."""
    F.tube((x, y, z), (x, y + .16, z), .025, "laiton", 6)
    F.tube((x, y, z), (x, y + .02, z), .07, "laiton", 8, "q")
    F.tube((x, y + .14, z), (x, y + .32, z), .12, "abat_jour", 9, "q", r2=.07, genre=LUMIERE)
    F.lampes.append((x, y + .42, z, portee, *CHAUDE))


def sangle(F, pts, y, h=1.0, solide=True):
    """Potelets et deux sangles tendues au bord d'un vide."""
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        n = max(1, round(L / 2.1))
        P = [(x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n) for k in range(n + 1)]
        for x, z in P:
            F.tube((x, y, z), (x, y + h, z), .035, "uni", 5, "q", teinte=(.80, .62, .18))
            F.boite(x - .10, y, z - .10, x + .10, y + .04, z + .10, "gris", solide=False)
        for (a, b), (c, d) in zip(P, P[1:]):
            for q in (h - .06, h * .55):
                m = ((a + c) / 2, y + q - .07, (b + d) / 2)
                F.tube((a, y + q, b), m, .025, "uni", 4, teinte=(.70, .16, .11))
                F.tube(m, (c, y + q, d), .025, "uni", 4, teinte=(.70, .16, .11))
        if solide:
            F.solides.append((min(x0, x1) - .05, y, min(z0, z1) - .05, max(x0, x1) + .05, y + h, max(z0, z1) + .05))


def fut(F, x, y, z, teinte, mat="uni", couche=False):
    if couche:
        F.tube((x - .45, y + .3, z), (x + .45, y + .3, z), .30, mat, 10, "pq", solide=True, teinte=teinte)
        return
    F.tube((x, y, z), (x, y + .9, z), .30, mat, 10, "q", solide=True, teinte=teinte)
    for q in (.3, .6):
        F.tube((x, y + q - .025, z), (x, y + q + .025, z), .315, mat, 10, teinte=teinte)


def caisse_bois(F, x, y, z, l, h, e, mat="bois"):
    F.boite(x, y, z, x + l, y + h, z + e, mat)
    for a in (x - .02, x + l - .10):
        for b in (z - .02, z + e - .10):
            F.boite(a, y, b, a + .12, y + h + .01, b + .12, mat, solide=False, teinte=(.80, .78, .75))
    for q in (y, y + h - .12):
        F.boite(x - .02, q, z - .025, x + l + .02, q + .12, z + e + .025, mat, solide=False, teinte=(.86, .84, .80), sans="+y-y")


def nappe(F, G, mat, l=1.0, dessous=False):
    """Surface souple (grille de points n × m × 3) aux normales lisses : bâche, couverture. l : blocs par carreau de matière."""
    G = np.asarray(G, float)
    n, m = G.shape[:2]
    du, dv = np.gradient(G, axis=0), np.gradient(G, axis=1)
    N3 = np.cross(du, dv)
    N3 /= np.linalg.norm(N3, axis=2, keepdims=True) + 1e-9
    if N3[..., 1].sum() < 0:
        N3 = -N3
    U = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1))])
    V = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2).mean(0))])
    U, V = U / max(l, U[-1]), V / max(l, V[-1])
    for i in range(n - 1):
        for j in range(m - 1):
            K = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            P = [G[k] for k in K]
            if np.cross(P[1] - P[0], P[3] - P[0]) @ N3[i, j] < 0:
                K = K[::-1]
            F.quad([G[k] for k in K], [N3[k] for k in K], [(U[a], V[b]) for a, b in K], mat)
            if dessous:
                K = K[::-1]
                F.quad([G[k] for k in K], [-N3[k] for k in K], [(U[a], V[b]) for a, b in K], mat)


def bache(F, x, y, z, l, h, e, graine=0, mat="bache"):
    """Chargement sous une bâche : bosses sur le dessus, plis qui tombent jusqu'au sol ; solide (couvert à hauteur d'homme)."""
    r = np.random.default_rng(graine)
    n, m = 9, 8
    G = np.zeros((n, m, 3))
    for i in range(n):
        for j in range(m):
            a, b = [0, 0, .06, .3, .5, .7, .94, 1, 1][i], [0, 0, .08, .35, .65, .92, 1, 1][j]
            bas = i in (0, n - 1) or j in (0, m - 1)
            o = .10 if bas else 0
            G[i, j] = (x + a * l + (o if i == n - 1 else -o if i == 0 else 0) + r.uniform(-.05, .05) * bas, y + (.01 if bas else h * (.90 + .16 * r.random()) - (.12 if i in (1, n - 2) or j in (1, m - 2) else 0)),
                       z + b * e + (o if j == m - 1 else -o if j == 0 else 0) + r.uniform(-.05, .05) * bas)
    nappe(F, G, mat, 2.0)
    F.solides.append((x, y, z, x + l, y + h * .95, z + e))
    for a in (.25, .75):                                              # sangles
        X = x + a * l
        F.boite(X - .04, y, z - .10, X + .04, y + h + .04, z - .07, "jute", solide=False, teinte=(.55, .35, .22))
        F.boite(X - .04, y + h + .01, z - .10, X + .04, y + h + .05, z + e + .10, "jute", solide=False, teinte=(.55, .35, .22))
        F.boite(X - .04, y, z + e + .07, X + .04, y + h + .04, z + e + .10, "jute", solide=False, teinte=(.55, .35, .22))


def palette(F, x, y, z, l=1.3, e=1.1, solide=True):
    for k in range(5):
        F.boite(x + k * (l - .18) / 4, y + .13, z, x + k * (l - .18) / 4 + .18, y + .17, z + e, "bois_palette", solide=False)
    for q in (0, e / 2 - .05, e - .10):
        F.boite(x, y, z + q, x + l, y + .13, z + q + .10, "bois_palette", solide=False)
    if solide:
        F.solides.append((x, y, z, x + l, y + .17, z + e))


def sacs(F, x, y, z, rangs=4, graine=0):
    """Palette de sacs de jute empilés en quinconce."""
    r = np.random.default_rng(graine)
    palette(F, x, y, z)
    for k in range(rangs):
        for j in range(3 if k % 2 else 2):
            t = r.uniform(.86, 1.08)
            d = r.uniform(-.03, .03, 2)
            if k % 2:
                F.boite(x + .02 + j * .425 + d[0], y + .17 + k * .24, z + .03 + d[1], x + .43 + j * .425 + d[0], y + .42 + k * .24, z + 1.06 + d[1], "jute", solide=False, teinte=(t, t, t))
            else:
                F.boite(x + .02 + d[0], y + .17 + k * .24, z + .03 + j * .53 + d[1], x + 1.28 + d[0], y + .42 + k * .24, z + .54 + j * .53 + d[1], "jute", solide=False, teinte=(t, t, t))
    F.solides.append((x, y + .17, z, x + 1.3, y + .18 + rangs * .24, z + 1.1))


def filet(F, x0, y0, z0, x1, y1, z1, mat="filet_d"):
    """Filet d'arrimage tendu autour d'un chargement (cinq faces, vu de dehors)."""
    F.boite(x0, y0, z0, x1, y1, z1, mat, solide=False, sans="-y")


def tuyau(F, pts, r, teinte, mat="uni_d"):
    for p, q in zip(pts, pts[1:]):
        F.tube(p, q, r, mat, 7, teinte=teinte)
    for p in pts[1:-1]:
        F.tube(np.array(p) - (0, r * 1.1, 0), np.array(p) + (0, r * 1.1, 0), r * 1.12, mat, 7, "pq", teinte=teinte)


def vanne(F, x, y, z, axe, teinte=(.75, .13, .10)):
    F.anneau((x, y, z), axe, .16, .025, "uni_d", 10, 4, teinte=teinte)
    a = np.array(axe, float)
    F.tube(np.array([x, y, z]) - a * .2, (x, y, z), .03, "uni_d", 5, teinte=(.3, .3, .3))
