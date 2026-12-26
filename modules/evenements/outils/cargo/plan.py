"""Le plan du cargo : tout ce qu'il y a à bord, pièce par pièce (navire.py : la coque et les objets). Rend aussi les repères du jeu (échelles, caisses, postes des gardes…)."""
import math

import numpy as np

import navire as N
from forme import DECALQUE, LUMIERE, VERRE
from navire import (CHAUDE, bache, filet, palette, sacs, sangle)
from navire import (AV, B, CALE, N1, N2, N3, N4, PONT, TOIT, bitte, bouee, caisse_bois, conteneur, demi, echelle, escalier, extincteur, fut, lampe, lisses, mur, plancher,
                    projecteur, tuyau, vanne)

EC1, EC2 = (12.5, -6.0, 35.2, 6.0), (-17.0, -6.0, 5.0, 6.0)          # écoutilles des deux cales (x0, z0, x1, z1)
TROU_MACHINES, TROU_BARRE, TROU_CALE = (-40.6, -5.95, -36.6, -4.55), (-50.6, -.65, -49.3, .65), (5.75, 3.2, 7.25, 6.4)
CREME, SOMBRE = (.95, .93, .86), (.55, .55, .55)
ECHELLES = []      # (x, z, y0, y1, dx, dz) : cases où l'on grimpe


def grimpe(F, x, z, y0, y1, sens, corde=False, teinte=(.80, .66, .22)):
    echelle(F, x + sens[0] * .07, z + sens[1] * .07, y0, y1, sens, corde, teinte)
    ECHELLES.append((x, z, y0, y1, *sens))


def decalque(F, x0, x1, y0, y1, cote, mat, nx=1, ny=1, d=.02, teinte=None):
    for i in range(nx):
        for j in range(ny):
            P, Q = [], []
            for u, v in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                x, y = x0 + (x1 - x0) * u / nx, y0 + (y1 - y0) * v / ny
                n = N.normale(x, y)
                P.append((x + n[0] * d, y + n[1] * d, (demi(x, y) + n[2] * d) * cote))
                Q.append((u / nx if cote > 0 else 1 - u / nx, 1 - v / ny))
            o = [0, 1, 2, 3] if cote > 0 else [1, 0, 3, 2]
            n = N.normale((x0 + x1) / 2, (y0 + y1) / 2)
            F.quad([P[k] for k in o], (n[0], n[1], n[2] * cote), [Q[k] for k in o], mat, teinte, DECALQUE)


def affiche(F, x, y, z, l, h, face, mat, genre=None, teinte=None, d=.02):
    """Image plate posée sur un mur : centre (x, y, z), largeur l, hauteur h, face regardée depuis « face »."""
    n = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+z": (0, 0, 1), "-z": (0, 0, -1), "+y": (0, 1, 0)}[face]
    u, v = F.AXES[face]
    c, u, v, n = np.array([x, y, z]) + np.array(n) * d, np.array(u), np.array(v), np.array(n)
    F.quad([c - u * l / 2 - v * h / 2, c + u * l / 2 - v * h / 2, c + u * l / 2 + v * h / 2, c - u * l / 2 + v * h / 2], n, [(0, 1), (1, 1), (1, 0), (0, 0)], mat, teinte, genre)


def tache(F, x, y, z, r, k=0):
    affiche(F, x, y, z, 2 * r, 2 * r, "+y", "flaque_%d" % (k % 3), DECALQUE, d=.012 + .002 * (k % 5))


# ====================================================================== flancs intérieurs, ponts
_LIMITES = {}


def _limite(i):
    """Demi-largeur au sec permise dans la tranche [i, i + 1] : la tôle garde sa case à elle (l'eau y reste), la paroi intérieure commence à la case d'après."""
    if i not in _LIMITES:
        m = min(demi(x, y) for x in (i + .001, i + .5, i + .999) for y in (-4.99, -4.5, -4))
        _LIMITES[i] = max(1.0, min(7.0, math.floor(m - 1e-6)))
    return _LIMITES[i]


def bord_interieur(x, y):
    """Demi-largeur libre dedans (double coque) ; sous la mer, bornée case par case, au-dessus : 50 cm de la tôle."""
    if y > 0:
        return max(1.2, min(7.0, demi(x, y) - .5))
    i = math.floor(x + 1e-6)
    a, b = min(_limite(i - 1), _limite(i)), min(_limite(i), _limite(i + 1))
    return a + (b - a) * min(1.0, max(0.0, x - i))


def flancs(F, x0, x1, y0, y1, yref, mat, zone, base, membrures=0.0, mat_m=None):
    """Parois intérieures de la double coque des deux bords, avec leurs membrures."""
    F.zone = zone
    X = [x0]
    while X[-1] < x1 - 1e-6:
        droit = bord_interieur(X[-1], yref) >= 6.999 and bord_interieur(min(x1, X[-1] + 2), yref) >= 6.999
        X.append(min(x1, X[-1] + (2 if droit else 1)))
    G = grands(X, lambda x: bord_interieur(x, yref))
    for c in (1, -1):
        for a, b in zip(G, G[1:]):
            wa, wb = bord_interieur(a, yref), bord_interieur(b, yref)
            P = [(b, y0, wb * c), (a, y0, wa * c), (a, y1, wa * c), (b, y1, wb * c)]
            F.poly(P if c > 0 else [P[1], P[0], P[3], P[2]], (-c, 0, 0), (0, 1, 0), mat, (0, base, 0))
        for a, b in zip(X, X[1:]):
            wa, wb = bord_interieur(a, yref), bord_interieur(b, yref)
            n = max(1, round((b - a) / .5)) if abs(wa - wb) > .01 else 1
            for k in range(n):
                xa, xb = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
                w = wa + (wb - wa) * (k + .5) / n
                F.solides.append((xa, y0, min(w * c, (w + 1.6) * c), xb, y1, max(w * c, (w + 1.6) * c)))


def grands(X, w, ecart=.14):
    """Le moins de points possible parmi X pour suivre le contour w(x) à « ecart » bloc près : le dessin n'a pas besoin des pas du corps solide."""
    R, i = [X[0]], 0
    while i < len(X) - 1:
        j = i + 1
        while j + 1 < len(X) and all(abs(w(x) - (w(X[i]) + (w(X[j + 1]) - w(X[i])) * (x - X[i]) / (X[j + 1] - X[i]))) < ecart for x in X[i + 1:j + 1]):
            j += 1
        R.append(X[j])
        i = j
    return R


def pont_principal(F):
    trous = [EC1, EC2, TROU_MACHINES, TROU_BARRE, TROU_CALE]
    # dessus : sous le château (intérieur) le sol est posé à part
    ch = (-41.87, -6.87, -24.13, 6.87)
    F.zone = "dehors"
    plancher(F, PONT, .4, [(-54, -7, AV, 7)], "pont", None, "dehors", None, [*trous, ch], solide=False, chants=False)
    plancher(F, PONT, .4, [ch], "lino", None, "n1", None, [TROU_MACHINES], solide=False)
    plancher(F, PONT, .4, [], None, None, "dehors", None, [TROU_BARRE, TROU_CALE], solide=False)
    for r in N.decoupe([(-54, -7, AV, 7)], trous):
        F.solides.append((r[0], PONT - .4, r[1], r[2], PONT, r[3]))
    # bords : jusqu'à la coque, en grands pans (le corps solide, lui, par bandes)
    for x0, x1 in ((-54, -27), (-27, 25), (25, 36)):
        G = grands([x0 + (x1 - x0) * k / 24 for k in range(25)], lambda x: demi(max(-53.999, min(x, 35.999)), PONT))
        for a, b in zip(G, G[1:]):
            for c in (1, -1):
                za, zb = demi(a + 1e-4, PONT), demi(b - 1e-4, PONT)
                P = [(a, PONT, c * za), (b, PONT, c * zb), (b, PONT, c * 7), (a, PONT, c * 7)]
                F.poly(P if c > 0 else P[::-1], (1, 0, 0), (0, 0, -1), "pont")
    X = [-54 + 1.5 * k for k in range(18)] + [-27, 25] + [25 + 1.1 * k for k in range(1, 11)]
    F.zone = "dehors"
    for a, b in zip(X, X[1:]):
        for c in (1, -1):
            za, zb = demi(a + 1e-4, PONT), demi(b - 1e-4, PONT)
            n = max(1, round((b - a) / .5)) if abs(za - zb) > .02 else 1
            for k in range(n):
                xa, xb = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
                w = min(demi(xa + 1e-4, PONT), demi(xb - 1e-4, PONT))
                F.solides.append((xa, PONT - .4, min(c * 7, c * w), xb, PONT, max(c * 7, c * w)))
    # dessous, vu des cales, des machines et de la barre
    for x0, x1, z, m in ((-20.5, 8, "cale2", "cale"), (10, AV, "cale1", "cale"), (-41.5, -21, "machines", "plafond"), (-53, -43, "barre", "plafond")):
        plancher(F, PONT, .4, [(x0, -7.2, x1, 7.2)], None, m, None, z, trous, solide=False, chants=False)


def pavois(F, x0, x1, y0, y1, coupures=(), dehors=True):
    """Pavois plein (tôle épaisse de 12 cm) le long de la coque : on s'y met à couvert ; coupures : passages des échelles (x au milieu, bord)."""
    F.zone = "dehors"
    pas = .5 if x1 > 25 else 2.0
    for c in (1, -1):
        K = {x0, x1, *[k * 6.0 for k in range(math.ceil(x0 / 6), math.floor(x1 / 6) + 1)]}
        if x1 > 25:
            K.update(25 + k * 2.75 for k in range(5))
        T = [(x - .75, x + .75) for x, q in coupures if q == c]
        for a, b in T:
            K = {k for k in K if not a < k < b} | {a, b}
        K = sorted(k for k in K if x0 <= k <= x1)
        for a, b in zip(K, K[1:]):
            if any(a >= p - 1e-6 and b <= q + 1e-6 for p, q in T):
                continue
            Q = [(x, demi(x, y0), demi(x, y1)) for x in (a, b)]
            ex, inn = [(Q[0][0], y0, Q[0][1] * c), (Q[1][0], y0, Q[1][1] * c), (Q[1][0], y1, Q[1][2] * c), (Q[0][0], y1, Q[0][2] * c)], None
            e = .12 * c
            inn = [(p[0], p[1], p[2] - e) for p in ex]
            if dehors:
                F.poly(ex if c > 0 else [ex[1], ex[0], ex[3], ex[2]], (c, 0, 0), (0, 1, 0), "coque", (0, 1.5, 0))
            F.poly([inn[1], inn[0], inn[3], inn[2]] if c > 0 else inn, (-c, 0, 0), (0, 1, 0), "blanc", (0, y0, 0))
            cap = [ex[3], ex[2], inn[2], inn[3]]
            F.poly([(p[0], y1 + .05, p[2] + (e * .4 if i < 2 else -e * .5)) for i, p in enumerate(cap)] if c > 0 else [(p[0], y1 + .05, p[2] + (e * .4 if i < 2 else -e * .5)) for i, p in enumerate(cap)][::-1], (1, 0, 0), (0, 0, -1), "gris")
            m = max(1, math.ceil((b - a) / pas - 1e-6))
            for k in range(m):
                xm = a + (b - a) * (k + .5) / m
                w = demi(xm, y0)
                F.solides.append((a + (b - a) * k / m, y0, min(c * (w - .14), c * w), a + (b - a) * (k + 1) / m, y1 + .05, max(c * (w - .14), c * w)))
            # jambette
            w = demi(a, y0)
            P = [(a + .1, y0, c * (w - .12)), (a + .1, y0, c * (w - .55)), (a + .1, y1, c * (w - .14))]
            F.poly(P if c > 0 else P[::-1], (0, 0, 1), (0, 1, 0), "blanc")
            F.poly(P[::-1] if c > 0 else P, (0, 0, 1), (0, 1, 0), "blanc")
        for a, b in T:                                                # montants des passages
            for x in (a, b):
                w = demi(x, y0)
                F.boite(x - .08, y0, min(c * (w - .2), c * (w + .02)), x + .08, y1 + .1, max(c * (w - .2), c * (w + .02)), "uni", teinte=(.88, .66, .15))


def ecoutilles(F):
    for n, (x0, z0, x1, z1) in enumerate((EC1, EC2)):
        z = "cale1" if n == 0 else "cale2"
        e = .28
        for Q, s in (((x0 - e, z0 - e, x1 + e, z0), "+z"), ((x0 - e, z1, x1 + e, z1 + e), "-z"), ((x0 - e, z0, x0, z1), "+x"), ((x1, z0, x1 + e, z1), "-x")):
            F.zone = "dehors"
            F.boite(Q[0], PONT, Q[1], Q[2], 7.0, Q[3], "panneau", base=PONT, sans=s + "-y")
        F.zone = z                                                    # hiloire vue de la cale
        for f, a, b in (("+z", (x0, z0), (x1, z0)), ("-z", (x1, z1), (x0, z1)), ("+x", (x0, z1), (x0, z0)), ("-x", (x1, z0), (x1, z1))):
            u, v = F.AXES[f]
            F.poly([(a[0], PONT - .4, a[1]), (b[0], PONT - .4, b[1]), (b[0], 7.0, b[1]), (a[0], 7.0, a[1])], u, v, "cale")
    # panneaux : cale avant fermée sauf le bout avant, cale arrière fermée sur la moitié arrière
    for x0, x1, n, z in ((12.3, 32.3, 7, "cale1"), (-17.2, -6.0, 4, "cale2")):
        l = (x1 - x0) / n
        for k in range(n):
            F.plein(x0 + k * l + .03, 7.0, -6.35, x0 + (k + 1) * l - .03, 7.34, 6.35)
        F.zone = "dehors"
        F.boite(x0, 7.0, -6.35, x1, 7.34, 6.35, {"-y": None, "*": "panneau"}, solide=False)
        F.zone = z
        F.poly([(x0, 7.0, -6), (x1, 7.0, -6), (x1, 7.0, 6), (x0, 7.0, 6)], (1, 0, 0), (0, 0, 1), "cale")
    # de loin, un fond sombre bouche les ouvertures : la cale n'est pas dessinée
    for z, (x0, z0, x1, z1), y in (("cale2", (-6.0, -6, 5.0, 6), 6.7), ("cale1", (32.3, -6, 35.2, 6), 6.7), ("cale2", TROU_CALE, 5.7), ("barre", TROU_BARRE, 5.7)):
        F.zone = "volets_" + z
        F.poly([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], (1, 0, 0), (0, 0, -1), "uni_d", entier=True, teinte=(.05, .06, .06))
    F.zone = "dehors"                                                 # sangles au bord des vides
    sangle(F, [(-6.12, -6.3), (-6.12, 6.3)], 7.34)
    sangle(F, [(32.18, -6.3), (32.18, -.9)], 7.34)
    sangle(F, [(32.18, .9), (32.18, 6.3)], 7.34)
    for z in (-6.14, 6.14):
        sangle(F, [(-5.6, z), (5.2, z)], 7.0, .75)


# ====================================================================== cales
def applique(F, L, portee):
    """Hublots de cale : lampes rondes grillagées, contre la double coque, à 2,6 au-dessus du sol."""
    for x, s in L:
        z = s * (bord_interieur(x, -4.5) - .30)
        c = np.array([x, CALE + 2.7, z])
        n = np.array([0, 0, -s])
        a, b = sorted((c[2], c[2] + n[2] * .16))
        F.boite(x - .16, c[1] - .16, a, x + .16, c[1] + .16, b, "gris_d", solide=False, sans="+z" if n[2] > 0 else "-z")
        e = c[2] + n[2] * .16
        P = [(x - .16, c[1] - .16, e), (x + .16, c[1] - .16, e), (x + .16, c[1] + .16, e), (x - .16, c[1] + .16, e)]
        F.quad(P if n[2] > 0 else [P[1], P[0], P[3], P[2]], n, [(.1, .8), (.9, .8), (.9, .2), (.1, .2)], "lampe", genre=LUMIERE)
        F.lampes.append((*(c + n * .45), portee * .62, *N.BLANCHE))


def cales(F):
    # sols
    for x0, x1, z in ((-20.5, 8.0, "cale2"), (10.0, AV - .4, "cale1")):
        F.zone = z
        X = grands([x0 + k for k in range(int(math.ceil(x1 - x0)))] + [x1], lambda x: bord_interieur(x, -4.5))
        for a, b in zip(X, X[1:]):
            wa, wb = bord_interieur(a, -4.5), bord_interieur(b, -4.5)
            F.poly([(a, CALE, wa), (b, CALE, wb), (b, CALE, -wb), (a, CALE, -wa)], (1, 0, 0), (0, 0, -1), "cale_sol")
        F.solides.append((x0 - .5, CALE - 1, -7.6, x1 + .5, CALE, 7.6))
        flancs(F, x0, x1, CALE, PONT - .4, -4.5, "cale", z, CALE, 2.0)
        F.boite(x0, CALE, -.9, x1, CALE + .02, .9, {"+y": "strie_d", "*": None}, solide=False)
    # cloison double entre les cales (passage bas à tribord), cloison des machines, cloison d'abordage
    F.solides += [(8, CALE, -7.6, 10, PONT - .4, 3.8), (8, CALE, 5.2, 10, PONT - .4, 7.6), (8, CALE + 2.5, 3.8, 10, PONT - .4, 5.2)]
    for x, z, f in ((8.0, "cale2", "-x"), (10.0, "cale1", "+x")):
        F.zone = z
        u, v = F.AXES[f]
        for a, b, ya, yb in ((-7, 3.8, CALE, PONT - .4), (5.2, 7, CALE, PONT - .4), (3.8, 5.2, CALE + 2.5, PONT - .4)):
            P = [(x, ya, a), (x, ya, b), (x, yb, b), (x, yb, a)]
            F.poly(P if f == "-x" else [P[1], P[0], P[3], P[2]], u, v, "cale", (0, CALE, 0))
        for a in (3.8, 5.2):
            F.boite(x - .12, CALE, a - .08, x + .12, CALE + 2.58, a + .08, "uni_d", solide=False, teinte=(.80, .60, .14))
        F.boite(x - .12, CALE + 2.5, 3.72, x + .12, CALE + 2.62, 5.28, "uni_d", solide=False, teinte=(.80, .60, .14))
    F.zone = "cale2"
    F.boite(8, CALE, 3.8, 10, CALE + 2.5, 5.2, {"*": None}, solide=False)
    F.poly([(8, CALE, 3.8), (10, CALE, 3.8), (10, CALE + 2.5, 3.8), (8, CALE + 2.5, 3.8)], (1, 0, 0), (0, 1, 0), "cale", (0, CALE, 0))
    F.poly([(10, CALE, 5.2), (8, CALE, 5.2), (8, CALE + 2.5, 5.2), (10, CALE + 2.5, 5.2)], (-1, 0, 0), (0, 1, 0), "cale", (0, CALE, 0))
    F.poly([(8, CALE + 2.5, 3.8), (10, CALE + 2.5, 3.8), (10, CALE + 2.5, 5.2), (8, CALE + 2.5, 5.2)], (1, 0, 0), (0, 0, 1), "cale")
    F.poly([(8, CALE, 5.2), (10, CALE, 5.2), (10, CALE, 3.8), (8, CALE, 3.8)], (1, 0, 0), (0, 0, -1), "strie_d")
    mur(F, -20.75, -7.6, -20.75, 7.6, CALE, PONT - .4, .5, "mur_machine", "cale", (3.1,), "machines", "cale2", "porte_machine", "gris_d", ouvert=-1, base=CALE)
    w = bord_interieur(AV - .4, -4.5)
    F.zone = "cale1"
    F.boite(AV - .4, CALE, -w - .8, AV + .1, PONT - .4, w + .8, {"-x": "cale", "*": None}, base=CALE)
    # escalier de la cale arrière : un capot sur le pont, deux volées le long de la cloison
    F.zone = "cale2"
    escalier(F, 6.5, .7, 0, 1, .5, PONT, 1.3, mat="strie_d", limon="gris_d", rampe="gd")
    F.boite(5.85, .43, -.6, 7.15, .5, .7, {"*": "strie_d"})
    escalier(F, 6.5, -6.1, 0, 1, CALE, .5, 1.3, mat="strie_d", limon="gris_d", rampe="gd")
    for x, z in ((5.8, -.5), (7.2, -.5), (5.8, .6), (7.2, .6)):
        F.boite(x - .07, CALE, z - .07, x + .07, .45, z + .07, "gris_d")
    lisses(F, [(5.8, -.6), (5.8, .7)], .5, mat="uni_d", teinte=(.75, .62, .22))
    F.zone = "dehors"
    for x in (5.6, 7.3):
        F.boite(x, PONT, 3.05, x + .12, 8.3, 6.6, {"-x": "blanc" if x < 6 else "blanc", "+x": "blanc", "*": "gris"}, base=PONT)
    F.boite(5.6, PONT, 2.95, 7.42, 8.3, 3.07, {"*": "blanc"}, base=PONT)
    F.boite(5.45, 8.3, 2.85, 7.57, 8.42, 6.75, {"*": "gris"})
    F.boite(4.2, PONT + .05, 6.5, 5.55, 8.25, 6.58, {"+z": "porte_blanche", "-z": "porte_blanche", "*": "gris"}, entier="+z-z", solide=False)
    lampe(F, 6.5, 8.3, 5.6, 7)
    # échelles des cales
    F.zone = "cale2"
    grimpe(F, 4.98, -3.0, CALE, 7.0, (-1, 0))
    F.zone = "cale1"
    grimpe(F, 35.18, 0.0, CALE, 7.0, (-1, 0))
    # chargement de la cale arrière
    conteneur(F, -19.6, CALE, -6.6, "bleu", zone="cale2")
    conteneur(F, -19.6, CALE + 3, -6.6, "gris", zone="cale2")
    conteneur(F, -19.6, CALE, 3.6, "brun", zone="cale2")
    conteneur(F, -12.4, CALE, 3.6, "rouge", zone="cale2", ouvert=True)
    conteneur(F, -12.4, CALE + 3, 3.6, "vert", zone="cale2")
    conteneur(F, -9.6, CALE, -6.6, "ocre", zone="cale2")
    conteneur(F, -2.6, CALE, -6.6, "gris", zone="cale2", ouvert=True)
    conteneur(F, -9.0, CALE + 3, -6.6, "rouge", zone="cale2", sens=-1)
    F.zone = "cale2"
    # couverts à hauteur d'homme, en quinconce dans l'allée
    for x, z, h in ((-10.7, -1.55, 1.2), (-9.35, -1.5, 1.2), (-4.0, 1.6, 1.0), (1.8, 4.8, 1.2)):
        caisse_bois(F, x, CALE + .17 if x < -9 else CALE, z, 1.25, h, 1.25)
    palette(F, -10.75, CALE, -1.6, 2.75, 1.35)
    caisse_bois(F, -10.0, CALE + 1.37, -1.45, 1.2, .9, 1.15)
    filet(F, -10.85, CALE + .17, -1.72, -8.0, CALE + 2.42, -.15)
    bache(F, -17.6, CALE, -1.3, 2.6, 1.35, 1.8, 3)
    sacs(F, -13.6, CALE, 1.5, 5, 1)
    sacs(F, -12.1, CALE, 1.7, 3, 2)
    bache(F, -6.6, CALE, -3.2, 2.2, 1.7, 1.6, 5)
    sacs(F, .4, CALE, -.9, 5, 4)
    bache(F, 2.6, CALE, 2.2, 1.9, 1.3, 1.6, 7)
    palette(F, -2.4, CALE, .9)
    palette(F, -2.35, CALE + .17, .92, solide=False)
    palette(F, -2.42, CALE + .34, .88, solide=False)
    F.solides.append((-2.45, CALE, .85, -1.05, CALE + .51, 2.05))
    F.tube((-14.9, CALE + .62, -2.6), (-14.9, CALE + .62, -1.75), .30, "bois_d", 10)          # touret de câble
    for z in (-2.7, -1.75):
        F.tube((-14.9, CALE + .62, z), (-14.9, CALE + .62, z + .08), .62, "bois_palette", 14, "pq")
    F.tube((-14.9, CALE + .62, -2.6), (-14.9, CALE + .62, -1.75), .46, "noir_d", 12)
    F.solides.append((-15.5, CALE, -2.72, -14.3, CALE + 1.2, -1.65))
    for k, (x, z) in enumerate(((-6.3, 5.2), (-5.6, 5.6), (-6.0, 4.5), (3.6, -5.8), (4.3, -6.0), (3.9, -5.2))):
        fut(F, x, CALE, z, ((.16, .28, .42), (.55, .16, .10), (.20, .32, .22))[k % 3], "uni_d")
    fut(F, -4.9, CALE, 4.6, (.55, .16, .10), "uni_d", True)
    palette(F, 5.4, CALE, -.6, 1.35, 1.35)
    for a, b in ((.35, .35), (1.0, .35), (.35, 1.0), (1.0, 1.0)):
        fut(F, 5.4 + a, CALE + .17, -.6 + b, (.16, .28, .42), "uni_d")
    for k, (x, z, r) in enumerate(((-5.4, 4.9, 1.1), (3.6, -5.0, .9), (-14, 0, 1.3), (0, 2.6, 1.0), (-7, .6, .9))):
        tache(F, x, CALE + .02, z, r, k)
    for x, z in ((-19, -6.4), (-19, 6.4), (7.4, -4.6), (7.4, 2.2)):
        lampe(F, x, 5.25, z, 13)
    for x in (-15, -9):
        lampe(F, x, 6.62, 0, 14)
    applique(F, [(-18.2, 1), (-18.2, -1), (-6.2, 1), (-3.4, -1), (2.8, 1), (4.8, -1)], 15)
    # cale avant : couloirs serrés entre les conteneurs, la chambre forte au fond
    conteneur(F, 11.0, CALE, -6.6, "rouge", zone="cale1", ouvert=True)
    conteneur(F, 11.0, CALE + 3, -6.6, "gris", zone="cale1")
    conteneur(F, 17.8, CALE, -6.6, "vert", zone="cale1")
    conteneur(F, 17.8, CALE + 3, -6.6, "bleu", zone="cale1")
    conteneur(F, 11.6, CALE, -1.7, "bleu", zone="cale1")
    conteneur(F, 18.4, CALE, -1.7, "ocre", zone="cale1", ouvert=True)
    conteneur(F, 14.2, CALE, 3.5, "gris", zone="cale1")
    conteneur(F, 14.2, CALE + 3, 3.5, "brun", zone="cale1")
    conteneur(F, 20.9, CALE, 3.5, "rouge", zone="cale1")
    F.zone = "cale1"
    for x, z, h in ((24.6, -5.6, 1.2), (24.8, -4.2, 1.0), (27.2, 4.0, 1.3), (12.2, 2.3, 1.1), (32.8, 1.6, 1.0)):
        caisse_bois(F, x, CALE, z, 1.25, h, 1.2)
    sacs(F, 25.0, CALE, 1.0, 5, 8)
    bache(F, 32.4, CALE, -2.6, 1.8, 1.4, 1.9, 9)
    sacs(F, 24.6, CALE, 5.4, 4, 11)
    palette(F, 22.3, CALE, 1.9)
    for k, (x, z) in enumerate(((10.7, .6), (10.7, 1.4), (12.6, -3.0), (13.3, -2.6))):
        fut(F, x, CALE, z, ((.55, .16, .10), (.16, .28, .42))[k % 2], "uni_d")
    # cage grillagée de la chambre forte (x 26,4 à 31,6)
    for x in (26.4, 31.6):
        for z in (-3.0, -1.0, 1.0, 3.0):
            F.boite(x - .06, CALE, z - .06, x + .06, CALE + 3.0, z + .06, "uni_d", teinte=(.72, .54, .14))
    for z in (-3.0, 3.0):
        for x in (28.1, 29.9):
            F.boite(x - .06, CALE, z - .06, x + .06, CALE + 3.0, z + .06, "uni_d", teinte=(.72, .54, .14))

    def grille(p, q):
        """Grillage plein du sol à 3 blocs, vu des deux côtés."""
        u = np.array([q[0] - p[0], 0, q[1] - p[1]])
        u = u / np.linalg.norm(u)
        P = [(p[0], CALE, p[1]), (q[0], CALE, q[1]), (q[0], CALE + 3, q[1]), (p[0], CALE + 3, p[1])]
        F.poly(P, u, (0, 1, 0), "caillebotis")
        F.poly(P[::-1], u, (0, 1, 0), "caillebotis")
        F.tube((p[0], CALE + 3, p[1]), (q[0], CALE + 3, q[1]), .05, "uni_d", 4, teinte=(.72, .54, .14))
        F.solides.append((min(p[0], q[0]) - .04, CALE, min(p[1], q[1]) - .04, max(p[0], q[0]) + .04, CALE + 3, max(p[1], q[1]) + .04))
    grille((26.4, -3), (31.6, -3))
    grille((26.4, 3), (31.6, 3))
    grille((31.6, -3), (31.6, 3))
    grille((26.4, -3), (26.4, -.9))
    grille((26.4, .9), (26.4, 3))
    for x, z in ((14.5, 1.6), (20.5, 1.6), (26, 0), (31, 0)):
        lampe(F, x, 6.62, z, 15)
    applique(F, [(12.6, 1), (16, -1), (24.2, 1), (24.6, -1), (30.2, 1), (30.2, -1), (33.6, 1)], 15)
    for k, (x, z, r) in enumerate(((13, 2.4, 1.0), (25, -2, 1.2), (33, .5, 1.0))):
        tache(F, x, CALE + .02, z, r, k)


# ====================================================================== machines
def machines(F):
    F.zone = "machines"
    X = [-41.5 + k for k in range(21)] + [-21.0]
    G = grands(X, lambda x: bord_interieur(x, -4.5))
    for a, b in zip(G, G[1:]):
        wa, wb = bord_interieur(a, -4.5), bord_interieur(b, -4.5)
        F.poly([(a, CALE, wa), (b, CALE, wb), (b, CALE, -wb), (a, CALE, -wa)], (1, 0, 0), (0, 0, -1), "strie_d")
    F.solides.append((-42, CALE - 1, -7.6, -20.5, CALE, 7.6))
    flancs(F, -41.5, -21, CALE, .5, -4.5, "mur_machine", "machines", CALE, 2.0, "mur_machine")
    flancs(F, -41.5, -21, .5, PONT - .4, .5, "mur_machine", "machines", .5, 2.0, "mur_machine")
    F.boite(-42, CALE, -7.6, -41.5, PONT - .4, 7.6, {"+x": "mur_machine", "*": None}, base=CALE)
    # coursive haute en caillebotis, ouverte au-dessus du moteur
    puits, descente = (-37.2, -2.7, -25.6, 2.7), (-30.0, 4.75, -26.4, 6.15)
    for k in range(21):
        a, b = X[k], X[k + 1]
        w = min(bord_interieur(a, .5), bord_interieur(b, .5))
        for r in N.decoupe([(a, -w, b, w)], (puits, descente)):
            F.solides.append((r[0], .38, r[1], r[2], .5, r[3]))
    for r in N.decoupe([(-41.5, -7, -21, 7)], (puits, descente)):
        for y, s in ((.5, 1), (.44, -1)):
            P = [(r[0], y, r[3]), (r[2], y, r[3]), (r[2], y, r[1]), (r[0], y, r[1])]
            F.poly(P if s > 0 else P[::-1], (1, 0, 0), (0, 0, -1), "caillebotis")
    J = (.85, .66, .18)
    for a, b in (((-37.2, -2.7), (-25.6, -2.7)), ((-25.6, 2.7), (-37.2, 2.7)), ((-37.2, 2.7), (-37.2, -2.7)), ((-25.6, -2.7), (-25.6, 2.7))):
        F.boite(min(a[0], b[0]) - .06, .26, min(a[1], b[1]) - .06, max(a[0], b[0]) + .06, .49, max(a[1], b[1]) + .06, "uni_d", solide=False, teinte=J)
        lisses(F, [a, b], .5, mat="uni_d", teinte=J)
    lisses(F, [(-30, 4.7), (-26.4, 4.7), (-26.4, 6.2)], .5, mat="uni_d", teinte=J)
    for x in (-36, -31.5, -27):
        for z in (-2.9, 2.9):
            F.boite(x - .08, CALE, z - .08, x + .08, .4, z + .08, "gris_d")
    escalier(F, -24.5, 5.45, -1, 0, CALE, .5, 1.25, mat="strie_d", limon="gris_d")
    escalier(F, -35.1, -5.25, -1, 0, .5, PONT, 1.25, mat="strie_d", limon="gris_d")
    # moteur principal : bâti, six culasses, collecteur, turbo, ligne d'arbre
    F.boite(-36.6, CALE, -1.75, -26.6, CALE + .5, 1.75, "gris_d")
    F.boite(-36.2, CALE + .5, -1.35, -27.0, -1.4, 1.35, "moteur")
    F.boite(-36.35, -1.4, -1.5, -26.85, -1.1, 1.5, "moteur")
    for k in range(6):
        x = -35.3 + k * 1.52
        F.boite(x - .58, -1.1, -.85, x + .58, .35, .85, "moteur")
        F.boite(x - .50, .35, -.70, x + .50, .62, .70, "moteur", teinte=(1.25, 1.25, 1.2))
        for z in (-.45, .45):
            F.tube((x, .62, z), (x, .95, z), .10, "laiton", 7, "q")
        F.tube((x, .1, .85), (x, .1, 1.5), .17, "rouille_d", 8, teinte=(1.2, 1.1, 1.05))
        F.boite(x - .55, -4.2, -1.43, x + .55, -2.3, -1.35, {"-z": "trappe", "*": "gris_d"}, solide=False, entier="-z")
        F.boite(x - .55, -4.2, 1.35, x + .55, -2.3, 1.43, {"+z": "trappe", "*": "gris_d"}, solide=False, entier="+z")
        for z in (-1.38, 1.38):                                       # pompe d'injection
            F.boite(x - .20, -2.1, min(z, z * 1.13), x + .20, -1.6, max(z, z * 1.13), "laiton", solide=False)
    F.tube((-36.2, .1, 1.62), (-26.9, .1, 1.62), .30, "rouille_d", 10, "pq", solide=True, teinte=(1.15, 1.05, 1.0))
    F.tube((-26.9, .1, 1.62), (-26.0, .6, 1.2), .30, "rouille_d", 10)
    F.tube((-26.6, .9, .1), (-25.9, .9, .1), .62, "moteur", 12, "pq", solide=True, teinte=(1.2, 1.2, 1.15))
    F.tube((-26.2, 1.4, .1), (-26.2, 5.6, .1), .34, "gris_d", 10, solide=True, teinte=(1.3, 1.25, 1.2))
    F.tube((-41.5, -3.9, 0), (-36.2, -3.9, 0), .24, "inox", 10, solide=True)
    F.tube((-36.75, -3.2, 0), (-36.2, -3.2, 0), 1.18, "gris_d", 20, "p", teinte=(.95, .72, .30))       # volant du moteur
    F.tube((-36.86, -3.2, 0), (-36.75, -3.2, 0), .45, "inox", 12, "p")
    for x in (-40, -38):
        F.boite(x - .35, CALE, -.5, x + .35, -3.55, .5, "gris_d")
    for z in (-1.9, 1.9):                                             # passerelles basses le long du moteur, tuyaux
        tuyau(F, [(-36.5, -4.72, z * 1.09), (-26.8, -4.72, z * 1.09)], .10, (.30, .50, .34))
        tuyau(F, [(-36.5, -4.40, z * 1.02), (-26.8, -4.40, z * 1.02)], .07, (.70, .22, .15))
    # groupes électrogènes, pompes, cuves
    for z in (-5.3, -2.6):
        F.boite(-24.9, CALE, z - .7, -21.6, CALE + .25, z + .7, "gris_d")
        F.boite(-24.7, CALE + .25, z - .5, -22.9, CALE + 1.5, z + .5, "moteur", teinte=(1.0, 1.1, 1.25))
        F.tube((-22.9, CALE + .85, z), (-21.8, CALE + .85, z), .45, "moteur", 12, "q", solide=True, teinte=(1.0, 1.1, 1.25))
        F.boite(-24.5, CALE + 1.5, z - .2, -23.1, CALE + 1.75, z + .2, "gris_d")
    F.tube((-39.2, CALE, 2.6), (-39.2, -2.2, 2.6), .85, "gris_d", 14, "q", solide=True, teinte=(1.25, 1.2, 1.1))
    F.tube((-39.2, CALE, -2.6), (-39.2, -2.2, -2.6), .85, "gris_d", 14, "q", solide=True, teinte=(1.25, 1.2, 1.1))
    for x, z in ((-34.5, 4.2), (-32.6, 4.3), (-34.0, -4.6)):
        F.boite(x - .5, CALE, z - .35, x + .5, CALE + .2, z + .35, "gris_d")
        F.tube((x - .4, CALE + .5, z), (x + .15, CALE + .5, z), .25, "moteur", 10, "pq", solide=True, teinte=(.9, 1.05, 1.3))
        F.tube((x + .15, CALE + .5, z), (x + .42, CALE + .5, z), .32, "laiton", 10, "pq")
        tuyau(F, [(x + .3, CALE + .8, z), (x + .3, -1.0, z), (x + .3, -1.0, z + (1.6 if z > 0 else -1.4))], .08, (.24, .42, .60))
        vanne(F, x + .3, -2.4, z + (-.25 if z > 0 else .25), (0, 0, 1 if z < 0 else -1))
    # tuyaux au plafond
    for z, r, c in ((-3.7, .16, (.72, .72, .68)), (-3.3, .10, (.70, .22, .15)), (3.6, .16, (.30, .50, .34)), (4.0, .10, (.24, .42, .60)), (3.2, .08, (.82, .62, .16))):
        tuyau(F, [(-41.3, 4.9, z), (-21.2, 4.9, z)], r, c)
    # poste de conduite sur la coursive bâbord
    for k in range(4):
        x = -33.2 + k * 1.02
        F.boite(x, .5, -6.95, x + 1.0, 2.5, -6.45, {"+z": "armoire", "*": "gris_d"}, entier="+z")
    pupitre(F, -31.2, .5, -4.6, 2.0, "+z", "pupitre_2")
    F.boite(-25.2, .5, -6.9, -22.0, 1.45, -6.1, {"+y": "bois_d", "*": "gris_d"})                   # établi
    affiche(F, -23.6, 2.2, -6.72, 1.0, 1.4, "+z", "affiche")
    F.tube((-22.6, 1.45, -6.5), (-22.6, 1.85, -6.5), .12, "uni_d", 8, "q", teinte=(.24, .42, .60))
    F.tube((-23.0, 1.45, -6.4), (-23.0, 1.70, -6.4), .09, "uni_d", 8, "q", teinte=(.70, .22, .15))
    extincteur(F, -21.3, .5, 2.9)
    extincteur(F, -26.0, CALE, 2.9)
    for x, y, z in ((-38.5, 5.2, 0), (-32, 5.2, -4.9), (-24, 5.2, -4.9), (-24, 5.2, 4.4), (-33, 5.2, 4.9), (-23.4, .2, 0)):
        lampe(F, x, y, z, 9)
    for x, z in ((-34.2, -6.3), (-28.5, 5.0), (-39.8, 0)):
        lampe(F, x, .25, z * .62, 8)
    for k, (x, z, r) in enumerate(((-32, 2.9, 1.0), (-28, -2.7, 1.2), (-23.5, 1.2, 1.1), (-37.6, -1.6, .9))):
        tache(F, x, CALE, z, r, k)


def pupitre(F, x, y, z, l, face, mat, h=.92, e=.85):
    """Pupitre incliné : socle et panneau d'instruments tourné vers « face » ; (x, z) : milieu."""
    b, c = (l / 2, e / 2) if face[1] == "z" else (e / 2, l / 2)
    F.plein(x - b, y, z - c, x + b, y + 1.1, z + c)
    F.cuit("console2" if mat == "pupitre_1" else "console", (x, y, z), face, echelle=min(1.0, l / 2.18))


# ====================================================================== mobilier
def table(F, x, y, z, l, e, h=.8, mat="bois_clair"):
    F.boite(x - l / 2, y + h - .07, z - e / 2, x + l / 2, y + h, z + e / 2, mat)
    for a in (-1, 1):
        F.boite(x + a * (l / 2 - .25) - .05, y, z - .05, x + a * (l / 2 - .25) + .05, y + h - .07, z + .05, "inox", solide=False)
        F.boite(x + a * (l / 2 - .25) - .18, y, z - .18, x + a * (l / 2 - .25) + .18, y + .03, z + .18, "inox", solide=False)


def banc(F, x, y, z, l, long_x=True, dossier=0):
    a, b = (l / 2, .22) if long_x else (.22, l / 2)
    F.boite(x - a, y + .38, z - b, x + a, y + .48, z + b, "skai")
    F.boite(x - a + .1, y, z - b + .08, x + a - .1, y + .38, z + b - .08, "gris_d", solide=False)
    if dossier:
        if long_x:
            F.boite(x - a, y + .48, z + dossier * .16 - .05, x + a, y + 1.0, z + dossier * .16 + .05, "skai")
        else:
            F.boite(x + dossier * .16 - .05, y + .48, z - b, x + dossier * .16 + .05, y + 1.0, z + b, "skai")


def couchettes(F, x, y, z, long_x=True, vie=None, mur_z=0):
    """Lits superposés (2 × 0,95), coin en (x, z)."""
    l, e = (2.0, .95) if long_x else (.95, 2.0)
    for h in (.35, 1.45):
        F.plein(x, y + h, z, x + l, y + h + .30, z + e)
    if long_x:
        F.cuit("lit", (x + 2, y, z + .95) if mur_z else (x, y, z), 180 if mur_z else 0)
    elif mur_z:
        F.cuit("lit", (x + .95, y, z), -90)
    else:
        F.cuit("lit", (x, y, z + 2), 90)


def casiers(F, x, y, z, n, face):
    """Rangée de vestiaires (0,5 × 0,5 × 2), dos en (x, z), tournés vers face."""
    for k in range(n):
        q, s = k * .5, 1 if face[0] == "+" else -1
        if face[1] == "z":
            F.plein(x + q, y, min(z, z + s * .5), x + q + .5, y + 2.0, max(z, z + s * .5))
            F.cuit("casier", (x + q + (0 if s > 0 else .5), y, z), face)
        else:
            F.plein(min(x, x + s * .5), y, z + q, max(x, x + s * .5), y + 2.0, z + q + .5)
            F.cuit("casier", (x, y, z + q + (.5 if s > 0 else 0)), face)


def feuille(F, x, y, z, angle, l=.30):
    """Feuille de papier posée à plat, tournée."""
    a = math.radians(angle)
    u, v = np.array([math.cos(a), 0, math.sin(a)]) * l / 2, np.array([math.sin(a), 0, -math.cos(a)]) * l * .7
    c = np.array([x, y, z])
    F.quad([c - u - v, c + u - v, c + u + v, c - u + v], (0, 1, 0), [(0, 1), (1, 1), (1, 0), (0, 0)], "papier")


def etagere(F, x, y, z, l, face, h=1.9):
    s = 1 if face[0] == "+" else -1
    if face[1] == "z":
        F.boite(x, y, min(z, z + s * .34), x + l, y + h, max(z, z + s * .34), {face: None, "+y": "bois_d", "-y": None, "*": "bois_v"})
        for k in range(4):
            F.boite(x + .04, y + .08 + k * .46, min(z, z + s * .3), x + l - .04, y + .08 + k * .46 + .42, max(z, z + s * .3), {face: "livres", "*": None}, entier=face, solide=False)
            F.boite(x, y + .03 + k * .46, min(z, z + s * .34), x + l, y + .08 + k * .46, max(z, z + s * .34), "bois_d", solide=False)
    else:
        F.boite(min(x, x + s * .34), y, z, max(x, x + s * .34), y + h, z + l, {face: None, "+y": "bois_d", "-y": None, "*": "bois_v"})
        for k in range(4):
            F.boite(min(x, x + s * .3), y + .08 + k * .46, z + .04, max(x, x + s * .3), y + .08 + k * .46 + .42, z + l - .04, {face: "livres", "*": None}, entier=face, solide=False)
            F.boite(min(x, x + s * .34), y + .03 + k * .46, z, max(x, x + s * .34), y + .08 + k * .46, z + l, "bois_d", solide=False)


def fauteuil(F, x, y, z, face):
    F.plein(x - .28, y, z - .28, x + .28, y + .55, z + .28)
    F.cuit("siege", (x, y, z), {"+x": "-x", "-x": "+x", "+z": "-z", "-z": "+z"}[face])


# ====================================================================== château
VOLEE1, VOLEE2 = (-34.0, -5.75, -30.5, -4.45), (-34.0, -4.35, -30.5, -3.05)
# hublots par étage : bord tribord (x), bord bâbord (x), avant (z), arrière (z)
VUES = {0: ((-38.1, -31.5, -29.0), (-40.0, -37.6, -33.4, -31.2, -26.4), (-5.2, -3.0, 3.0, 5.2), (-4.4, 4.4)),
        1: ((-39.08, -34.68, -30.28, -25.88), (-39.6, -37.2, -33.2, -26.4), (-4.6, -2.6, 0, 2.6), (-4.4,)),
        2: ((-39.6, -35.2, -30.0, -25.4), (-39.6, -37.2, -33.2, -26.4), (-4.6, -2.6, 0, 2.6), (-4.4, 4.4))}


def chateau(F):
    X0, X1 = -41.87, -24.13
    niv = [(N1, 6.87, "n1", ()), (N2, 5.87, "n2", (VOLEE1,)), (N3, 5.87, "n3", (VOLEE2,))]
    for n, (y, w, zone, _) in enumerate(niv):
        # murs extérieurs
        cote = ((8.37,) if n else (12.4,)) if n == 0 else ()
        V = VUES[n]
        mur(F, X0, w, X1, w, y, y + 3.47, .26, "mur", "blanc", {0: (16.4,), 1: (), 2: ()}[n], zone, "dehors", vues=[x - X0 for x in V[0]])
        mur(F, X0, -w, X1, -w, y, y + 3.47, .26, "blanc", "mur", {0: (), 1: (12.2,), 2: (12.2,)}[n], "dehors", zone, ouvert=-1, vues=[x - X0 for x in V[1]])
        mur(F, X1, -w, X1, w, y, y + 3.47, .26, "mur", "blanc", (w,) if n == 0 else (), zone, "dehors", vues=[z + w for z in V[2]])
        mur(F, X0, -w, X0, w, y, y + 3.47, .26, "blanc", "mur", (w,), "dehors", zone, ouvert=-1, vues=[z + w for z in V[3]])
        # cloisons du couloir et des pièces
        W = w - .13
        c = 1.05
        port = {0: (2.6, 15.6), 1: (3.0, 15.6), 2: (3.0, 15.6)}[n]
        L0 = X0 + .13
        mur(F, L0, -c, -35.7, -c, y, y + 3.1, .16, "mur", "mur", (port[0] + .6,), zone, zone, "porte_cabine", "bois_v", ouvert=0)
        mur(F, -28.6, -c, X1 - .13, -c, y, y + 3.1, .16, "mur", "mur", (2.2,), zone, zone, "porte_cabine", "bois_v", ouvert=-1)
        mur(F, -35.7, -W, -35.7, -c, y, y + 3.1, .16, "mur", "mur", (), zone, zone)
        mur(F, -28.6, -W, -28.6, -c, y, y + 3.1, .16, "mur", "mur", (), zone, zone)
        tri = {0: ((-33.2,), (4.5, 12.6)), 1: ((-37.4, -33.0, -28.6), (2.2, 6.6, 11.0, 15.4)), 2: ((-33.2,), (5.0, 12.0))}[n]
        mur(F, L0, c, X1 - .13, c, y, y + 3.1, .16, "mur", "mur", tri[1], zone, zone, "porte_cabine", "bois_v", ouvert=1)
        for x in tri[0]:
            mur(F, x, c, x, W, y, y + 3.1, .16, "mur", "mur", (2.4,) if n == 0 else (), zone, zone, "porte_cabine", "bois_v", ouvert=0)
        # lampes du couloir
        F.zone = zone
        for x in (-39, -32, -26):
            lampe(F, x, y + 3.1, .25, 8)
        for k in range(8):
            F.cuit("tuyaux", (L0 + .2 + 2 * k, y + 3.1, -c + .08), "+z")
    # planchers des étages (dessous : plafond de l'étage du bas ; dessus : lino dedans, pont dehors)
    dedans = (X0, -5.87, X1, 5.87)
    for y, trou, zb, zh, wb in ((N2, VOLEE1, "n1", "n2", 6.87), (N3, VOLEE2, "n2", "n3", 5.87), (N4, VOLEE1, "n3", "passerelle", 5.87)):
        tout = (-44.5, -7, -24.0, 7)
        for r in N.decoupe([tout], (trou,)):
            F.solides.append((r[0], y - .4, r[1], r[2], y, r[3]))
        haut = dedans if y < N4 else (-36.5, -6.2, -25.0, 6.2)
        plancher(F, y, .4, [haut], "lino" if y < N4 else "lino_marine", None, zh, None, (trou,), solide=False)
        F.zone = "dehors"
        plancher(F, y, .4, N.decoupe([tout], (haut,)), "pont", None, "dehors", None, (), solide=False)
        plancher(F, y, .4, [(X0, -wb, X1, wb)], None, "plafond", None, zb, (trou,), solide=False)
        plancher(F, y, .4, N.decoupe([tout], ((X0, -wb, X1, wb),)), None, "blanc", None, "dehors", (), solide=False)
        F.zone = "dehors"
        for Q, sans in (((-44.5, y - .4, 6.98, -24.0, y + .02, 7.06), ""), ((-44.5, y - .4, -7.06, -24.0, y + .02, -6.98), ""), ((-44.58, y - .4, -7, -44.5, y + .02, 7), ""), ((-24.0, y - .4, -7, -23.92, y + .02, 7), "")):
            F.boite(*Q, "blanc", solide=False)
    # escaliers du bord
    escalier(F, -34.0, -5.1, 1, 0, N1, N2, 1.25, mat="strie_d", limon="gris_d")
    F.zone = "n2"
    escalier(F, -30.5, -3.7, -1, 0, N2, N3, 1.25, mat="strie_d", limon="gris_d")
    lisses(F, [(-34.05, -5.7), (-34.05, -4.4)], N2, mat="uni_d", teinte=(.75, .62, .22))
    F.zone = "n3"
    escalier(F, -34.0, -5.1, 1, 0, N3, N4, 1.25, mat="strie_d", limon="gris_d")
    lisses(F, [(-34.0, -3.0), (-30.45, -3.0), (-30.45, -4.4)], N3, mat="uni_d", teinte=(.75, .62, .22))
    lisses(F, [(-33.9, -4.4), (-30.6, -4.4)], N3, mat="uni_d", teinte=(.75, .62, .22))
    # --- niveau 1 : réfectoire et cuisine (tribord), infirmerie, descente aux machines (bâbord)
    F.zone = "n1"
    y = N1
    for x in (-31.4, -28.6):
        for z in (3.0, 5.4):
            table(F, x, y, z, 1.8, .8)
            banc(F, x, y, z - .72, 1.7, dossier=-1)
            banc(F, x, y, z + .72, 1.7, dossier=1)
    F.boite(-25.0, y, 3.4, -24.3, y + 1.9, 4.5, "inox")                                    # frigo
    affiche(F, -24.26, y + 1.9, 2.0, .9, 1.26, "-x", "affiche")
    lampe(F, -30, y + 3.1, 4.2, 9)
    lampe(F, -26, y + 3.1, 4.2, 7)
    F.poly([(-41.7, y + .01, 6.7), (-33.3, y + .01, 6.7), (-33.3, y + .01, 1.15), (-41.7, y + .01, 1.15)], (1, 0, 0), (0, 0, -1), "carrelage")
    F.boite(-41.7, y, 5.95, -34.2, y + .95, 6.7, {"+y": "inox", "*": "gris_d"})                # plan de travail
    F.boite(-39.0, y + .95, 6.0, -37.6, y + .98, 6.65, "noir_d", solide=False)
    for a in (-38.7, -37.95):
        F.tube((a, y + .98, 6.15), (a, y + 1.24, 6.15), .16, "inox", 10, "q")
    F.boite(-41.7, y + 1.75, 6.25, -39.4, y + 2.5, 6.7, "inox")
    F.boite(-36.8, y + 1.75, 6.25, -34.4, y + 2.5, 6.7, "inox")
    F.boite(-41.7, y, 2.2, -40.8, y + 1.95, 4.4, "inox")
    table(F, -37.4, y, 3.6, 2.4, 1.0, .92, "inox")
    lampe(F, -37.6, y + 3.1, 3.7, 9)
    couchettes(F, -26.3, y, -6.7, vie=8)
    F.boite(-28.4, y, -6.7, -27.7, y + 1.8, -5.4, {"+x": "armoire", "*": "gris_d"}, entier="+x")
    table(F, -25.2, y, -3.0, .9, 1.8, .85, "inox")
    lampe(F, -26.4, y + 3.1, -4, 8)
    casiers(F, -41.7, y, -1.2, 4, "-z")
    lisses(F, [(-40.6, -4.5), (-36.55, -4.5), (-36.55, -6.0)], y, mat="uni_d", teinte=(.75, .62, .22))
    lampe(F, -38.6, y + 3.1, -3.6, 8)
    extincteur(F, -35.45, y, -1.25, face="-z")
    casiers(F, -30.2, y, -6.72, 3, "+z")
    # --- niveau 2 : quatre cabines d'équipage, buanderie, bureau
    F.zone = "n2"
    y = N2
    for k, (a, b) in enumerate(((-41.7, -37.5), (-37.3, -33.1), (-32.9, -28.7), (-28.5, -24.3))):
        couchettes(F, a + .02, y, 4.75, vie=k, mur_z=1)
        if a > -40:
            couchettes(F, b - .98, y, 3.7, False, vie=k + 3, mur_z=1)
        else:
            etagere(F, b - .02, y, 3.3, 1.8, "-x")
        casiers(F, a + .02, y, 1.2, 2, "+x")
        # bureau sous le hublot, sa chaise, sa lampe allumée, livres, tasse, papiers
        q, zb = a + 3.18, 5.72
        F.plein(q - 1.1, y, zb - .58, q, y + .78, zb)
        F.cuit("bureau", (q, y, zb), "-z")
        F.cuit("chaise", (q - .5 - .06 * k, y, zb - 1.02 - .05 * k), 200 + 21 * k)
        F.cuit("lampe_bureau", (q - .97, y + .78, zb - .24), "-z")
        F.lampes.append((q - .92, y + .99, zb - .27, 3.4, *CHAUDE))
        F.cuit("livres3d", (q - .30, y + .78, zb - .03), "-z")
        F.cuit("tasse", (q - .68, y + .78, zb - .36), 60 * k)
        feuille(F, q - .24, y + .784, zb - .42, 12 + 40 * k, .21)
        feuille(F, q - .86, y + .786, zb - .45, 70 - 31 * k, .21)
        affiche(F, a + 1.0, y + 2.52, 5.74, .95, .57, "-z", "photos") if k % 2 == 0 else affiche(F, a + .08, y + 1.75, 3.2, 1.15, .69, "+x", "photos")
        F.cuit("sac", (b - .55, y, 1.62 + .1 * k), 30 + 80 * k)
        F.cuit("bottes", (a + 1.42, y, 4.45), 15 + 40 * k)
        F.cuit("gilet", (b - .85, y + 1.35, 1.14), "+z")
        for m in (0, 1):
            F.cuit("tuyaux", (b - .1 - 2 * m, y + 3.1, 5.74), "-z")
        lampe(F, (a + b) / 2, y + 3.1, 3.0, 5, couleur=CHAUDE, mat="lampe")
    F.plein(-26.3, y, -5.72, -25.2, y + .78, -5.14)
    F.cuit("bureau", (-26.3, y, -5.72), "+z")
    F.cuit("lampe_bureau", (-26.05, y + .78, -5.46), "+z")
    F.lampes.append((-26.0, y + .99, -5.43, 3.4, *CHAUDE))
    F.cuit("livres3d", (-25.6, y + .78, -5.68), "+z")
    F.cuit("chaise", (-25.7, y, -4.62), 24)
    etagere(F, -28.5, y, -5.72, 1.6, "+z")
    couchettes(F, -25.3, y, -3.3, False, vie=5)
    lampe(F, -26.4, y + 3.1, -3.6, 6, couleur=CHAUDE)
    for k in range(3):
        F.boite(-41.5 + k * .95, y, -5.7, -40.65 + k * .95, y + .95, -4.95, {"+z": "inox", "*": "uni_d"})
        affiche(F, -41.07 + k * .95, y + .48, -4.95, .55, .55, "+z", "fenetre")
    table(F, -37.4, y, -5.2, 2.2, .8, .85, "bois_clair")
    lampe(F, -38.6, y + 3.1, -3.4, 7)
    # --- niveau 3 : cabine et bureau du commandant, radio, réserve
    F.zone = "n3"
    y = N3
    F.boite(-26.6, y, 4.0, -24.3, y + .45, 5.7, "bois_d")
    F.poly([(-26.5, y + .62, 5.65), (-24.4, y + .62, 5.65), (-24.4, y + .62, 4.05), (-26.5, y + .62, 4.05)], (1, 0, 0), (0, 0, -1), "couchette", entier=True)
    F.boite(-26.5, y + .45, 4.05, -24.4, y + .62, 5.65, {"+y": None, "*": "uni_d"})
    table(F, -29.6, y, 3.4, 2.2, 1.1, .8, "bois_d")
    F.cuit("chaise", (-29.5, y, 4.35), 188)
    F.cuit("lampe_bureau", (-30.4, y + .8, 3.6), 160)
    F.lampes.append((-30.35, y + 1.02, 3.55, 4.5, *CHAUDE))
    F.cuit("livres3d", (-28.9, y + .8, 3.75), 200)
    F.cuit("tasse", (-29.9, y + .8, 3.6), 30)
    for a, q in ((-29.9, 10), (-29.3, -25), (-28.9, 70)):
        feuille(F, a, y + .812, 3.35, q)
    feuille(F, -28.2, y + .012, 4.0, 140)
    F.boite(-25.7, y + .62, 4.03, -24.38, y + .69, 5.68, "drap_2", solide=False, sans="-y")                # couverture, oreiller
    F.boite(-26.42, y + .62, 4.5, -26.0, y + .74, 5.25, "drap_3", solide=False, sans="-y", teinte=(1.2, 1.18, 1.1))
    etagere(F, -32.9, y, 5.72, 2.0, "-z")
    etagere(F, -30.8, y, 5.72, 2.0, "-z")
    F.boite(-33.0, y, 1.35, -32.3, y + 1.1, 2.05, "noir_d")                                   # coffre du commandant
    F.tube((-32.3, y + .6, 1.7), (-32.22, y + .6, 1.7), .13, "laiton", 10, "q")
    affiche(F, -33.1, y + 1.9, 3.9, 2.0, 1.2, "+x", "carte_marine")
    lampe(F, -28.6, y + 3.1, 3.4, 6, couleur=CHAUDE)
    for k in range(3):
        pupitre(F, -40.4 + k * 2.05, y, 5.3, 2.0, "-z", "pupitre_%d" % k)
    fauteuil(F, -39.6, y, 4.1, "+z")
    fauteuil(F, -37.0, y, 4.1, "+z")
    for k in range(3):
        F.boite(-41.7, y, 1.3 + k * .9, -41.1, y + 2.0, 2.18 + k * .9, {"+x": "armoire", "*": "gris_d"}, entier="+x")
    lampe(F, -37.6, y + 3.1, 3.4, 8)
    couchettes(F, -26.4, y, -5.7, vie=11)
    affiche(F, -25.4, y + 2.3, -5.74, 1.15, .69, "+z", "photos")
    etagere(F, -28.45, y, -5.72, 1.6, "+z")
    lampe(F, -26.4, y + 3.1, -3.4, 6, couleur=CHAUDE)
    for x, z in ((-41.4, -5.6), (-40.2, -5.6), (-41.4, -4.3), (-38.0, -5.5)):
        caisse_bois(F, x, y, z, 1.1, .9, 1.1, "bois_d")
    lampe(F, -38.6, y + 3.1, -3.4, 7)
    for y, z in ((N1, "n1"), (N2, "n2"), (N3, "n3")):
        F.zone = z
        affiche(F, -28.7, y + 1.75, -2.2, .85, 1.2, "-x", "affiche")
        lampe(F, -32.2, y + 3.1, -2.0, 7)


def passerelle(F):
    y, x0, x1, w = N4, -36.5, -25.0, 6.2
    z = "passerelle"
    # allèges, linteaux, montants ; vitres (quelques-unes brisées)
    mur(F, x1, -w, x1, w, y, y + 1.05, .24, "lambris", "blanc", (), z, "dehors")
    mur(F, x1, -w, x1, w, y + 2.75, y + 3.5, .24, "mur", "blanc", (), z, "dehors", base=y)
    for s in (-1, 1):
        a, b, za, zb = ("blanc", "mur", "dehors", z) if s < 0 else ("mur", "blanc", z, "dehors")
        mur(F, x0, s * w, x1, s * w, y, y + 1.05, .24, a.replace("mur", "lambris"), b.replace("mur", "lambris"), (7.4,), za, zb, ouvert=0, hp=1.05)
        mur(F, x0, s * w, x1, s * w, y + 2.75, y + 3.5, .24, a, b, (), za, zb, base=y)
    mur(F, x0, -w, x0, w, y, y + 3.5, .24, "blanc", "mur", (w + 2.6,), "dehors", z, ouvert=-1, vues=(w - 1.7,))
    brise = {("f", 1), ("f", 5), ("b", 1), ("t", 4)}
    n = 8
    for k in range(n + 1):
        zz = -w + k * 2 * w / n
        F.zone = "dehors"
        F.boite(x1 - .04, y + 1.05, zz - .10, x1 + .12, y + 2.75, zz + .10, {"-x": None, "*": "blanc"})
    for k in range(n):
        F.zone = z
        F.cuit("baie", (x1 - .12, y + 1.05, -w + k * 2 * w / n), "-x")
        if ("f", k) in brise:
            continue
        a, b = -w + k * 2 * w / n + .1, -w + (k + 1) * 2 * w / n - .1
        vitre(F, (x1, y + 1.05, a), (x1, y + 2.75, b), -1)
    for s, c in ((-1, "b"), (1, "t")):
        X = [x0 + q for q in (0, .55, 2.10, 3.65, 5.20, 6.75, 8.05, 9.60, 11.15, 11.5)]
        F.zone = "dehors"
        for k, x in enumerate(X):
            F.boite(x - .10, y + 1.05, s * w - .12, x + .10, y + 2.75, s * w + .12, {("-z" if s > 0 else "+z"): "mur", "*": "blanc"}, zones={("-z" if s > 0 else "+z"): z, "*": "dehors"}, base=y)
        for k in range(9):
            if k == 5:                                                # la porte de l'aileron
                continue
            if k in (0, 8):                                           # trumeaux pleins
                F.boite(X[k] + .1, y + 1.05, s * w - .12, X[k + 1] - .1, y + 2.75, s * w + .12, {("-z" if s > 0 else "+z"): "mur", "*": "blanc"}, zones={("-z" if s > 0 else "+z"): z, "*": "dehors"}, base=y)
                continue
            F.zone = z
            F.cuit("baie", (X[k + 1], y + 1.05, w - .12) if s > 0 else (X[k], y + 1.05, -w + .12), "-z" if s > 0 else "+z")
            if (c, k) in brise:
                continue
            vitre(F, (X[k] + .1, y + 1.05, s * w), (X[k + 1] - .1, y + 2.75, s * w), -s)
        F.zone = "dehors"
        F.boite(x0 + 6.05 - 1.36, y + .05, s * (w + .17) - .035, x0 + 6.05 - .06 + .7, y + 2.3, s * (w + .17) + .035, {"+z": "porte_blanche", "-z": "porte_blanche", "*": "gris"}, entier="+z-z", solide=False)
    # toit, casquette
    plancher(F, TOIT + .3, .3, [(x0 - .3, -w - .45, x1 + .75, w + .45)], "pont", None, "dehors", z)
    F.zone = z
    F.poly([(x0, TOIT, -w), (x1 - .1, TOIT, -w), (x1 - .1, TOIT, w), (x0, TOIT, w)], (1, 0, 0), (0, 0, 1), "plafond")
    F.zone = "dehors"
    F.poly([(x1 + .12, TOIT, -w - .45), (x1 + .75, TOIT, -w - .45), (x1 + .75, TOIT, w + .45), (x1 + .12, TOIT, w + .45)], (1, 0, 0), (0, 0, 1), "blanc")
    F.boite(x0 - .32, TOIT - .02, -w - .5, x1 + .8, TOIT + .34, w + .5, {"+y": None, "-y": None, "*": "blanc"}, solide=False)
    # ailerons
    for s in (-1, 1):
        a, b = sorted((s * 7.0, s * 8.7))
        F.solides.append((-32.6, y - .4, a, -26.4, y, b))
        F.zone = "dehors"
        F.poly([(-32.6, y, b), (-26.4, y, b), (-26.4, y, a), (-32.6, y, a)], (1, 0, 0), (0, 0, -1), "pont")
        F.poly([(-32.6, y - .4, a), (-26.4, y - .4, a), (-26.4, y - .4, b), (-32.6, y - .4, b)], (1, 0, 0), (0, 0, 1), "blanc")
        c = s * 8.7
        F.boite(-32.6, y - .4, min(c, c - s * .12), -26.4, y + 1.12, max(c, c - s * .12), "blanc", base=y)
        for x in (-32.6, -26.52):
            F.boite(x, y - .4, a, x + .12, y + 1.12, b, "blanc", base=y)
        F.poly([(-31, 14.3, s * 6.0), (-31, y - .4, s * 8.4), (-31, y - .4, s * 6.0)], (0, 0, 1), (0, 1, 0), "blanc")
        F.poly([(-31, 14.3, s * 6.0), (-31, y - .4, s * 6.0), (-31, y - .4, s * 8.4)], (0, 0, 1), (0, 1, 0), "blanc")
        F.poly([(-28, 14.3, s * 6.0), (-28, y - .4, s * 8.4), (-28, y - .4, s * 6.0)], (0, 0, 1), (0, 1, 0), "blanc")
        F.poly([(-28, 14.3, s * 6.0), (-28, y - .4, s * 6.0), (-28, y - .4, s * 8.4)], (0, 0, 1), (0, 1, 0), "blanc")
        F.tube((-29.5, y, s * 7.9), (-29.5, y + 1.15, s * 7.9), .12, "blanc_0", 8, solide=True)          # répétiteur
        F.tube((-29.5, y + 1.15, s * 7.9), (-29.5, y + 1.28, s * 7.9), .24, "noir", 10, "q")
        bouee(F, -27.6, y + .62, s * 8.54, (0, 0, 1))
        projecteur(F, -26.6, TOIT + .7, s * 5.4, (6, PONT, s * 4), 16)
        F.boite(-26.7, TOIT + .3, s * 5.4 - .06, -26.5, TOIT + .6, s * 5.4 + .06, "gris", solide=False)
        # feux de route : rouge à bâbord, vert à tribord
        F.boite(-27.4, TOIT + .05, min(s * 6.7, s * 7.0), -27.0, TOIT + .30, max(s * 6.7, s * 7.0), "uni", solide=False, teinte=(.12, 1.0, .35) if s > 0 else (1.0, .10, .08), genre=LUMIERE)
    F.zone = "dehors"
    lisses(F, [(x0 - .2, -w - .35), (x1 + .6, -w - .35), (x1 + .6, w + .35), (x0 - .2, w + .35), (x0 - .2, -w - .35)][0:4], TOIT + .3)
    lisses(F, [(x0 - .2, w + .35), (x0 - .2, .9)], TOIT + .3)
    lisses(F, [(x0 - .2, -.5), (x0 - .2, -w - .35)], TOIT + .3)
    grimpe(F, x0 - .32, .2, N4, TOIT + .3, (-1, 0))
    # commandes
    F.zone = z
    for k in range(5):
        pupitre(F, -26.15, y, -4.4 + k * 2.2 - .02, 2.18, "-x", ("pupitre_1", "pupitre_0", "pupitre_2", "pupitre_1", "pupitre_0")[k])
    F.plein(-28.35, y, -.3, -27.95, y + 1.05, .3)                                              # barre, transmetteur d'ordres
    F.cuit("barre", (-28.05, y, 0), "-x")
    F.plein(-27.75, y, 1.5, -27.45, y + 1.3, 1.9)
    F.cuit("transmetteur", (-27.6, y, 1.7), 0)
    for s in (-1, 1):
        fauteuil(F, -28.6, y, s * 3.2, "+x")
    # table à cartes, îlots radar, sièges, casiers : de quoi se couvrir au milieu de la pièce
    for q in (1.25, 3.0):
        F.plein(-33.7, y, q - .85, -32.5, y + 1.05, q + .85)
        F.cuit("table_cartes", (-33.1, y, q), "+x")
    F.cuit("lampe_bureau", (-33.45, y + 1.05, 2.1), 100)
    F.lampes.append((-33.4, y + 1.27, 2.1, 3.6, *CHAUDE))
    F.cuit("tasse", (-32.8, y + 1.05, .62), 40)
    for x, z, a in ((-31.3, 4.6, 30), (-30.6, 4.1, 110), (-34.8, -2.2, 200), (-29.2, -4.3, 75), (-31.6, -.8, 12), (-34.9, 1.2, 160)):
        feuille(F, x, y + .012, z, a)
    for q in (-2.45, 2.45):                                                                  # îlots radar, dos à dos avec un pupitre
        pupitre(F, -30.6, y, q, 2.18, "-x", "pupitre_1", 1.0, .9)
        F.plein(-30.12, y, q - 1.0, -29.72, y + 1.2, q + 1.0)
        F.boite(-30.12, y, q - 1.0, -29.72, y + 1.2, q + 1.0, "gris_d", solide=False)
    casiers(F, -35.8, y, w - .13, 3, "-z")
    casiers(F, -36.38, y, 3.7, 3, "+x")
    F.boite(-27.9, y, 4.9, -27.1, y + .6, 5.6, "bois_clair", teinte=(.9, .72, .5))
    for k in range(2):
        F.boite(-36.36, y, -5.9 + k * 1.02, -35.8, y + 2.0, -4.9 + k * 1.02, {"+x": "armoire", "*": "gris_d"}, entier="+x")
    # socle du coffre de la passerelle (le sol est à mi-bloc, les coffres se posent sur un bloc entier) : case (-35, 17, -1)
    F.boite(-35.12, y, -1.12, -33.88, y + .5, .12, {"+y": "strie_d", "*": "gris_d"}, base=y)
    lisses(F, [(-34.05, -5.7), (-34.05, -4.4), (-30.7, -4.4)], y, mat="uni_d", teinte=(.75, .62, .22))
    affiche(F, -36.36, y + 1.9, 1.0, .85, 1.2, "+x", "affiche")
    for a, b in ((-34, 2.5), (-30, -2.0), (-30, 2.5), (-27, 0)):
        lampe(F, a, TOIT, b, 7, couleur=CHAUDE)
    extincteur(F, -36.28, y, -2.75, face="+x")
    for k in range(5):
        F.cuit("tuyaux", (-36.3 + 2 * k, TOIT, -w + .1), "+z")
        F.cuit("tuyaux", (-25.2 - 2 * k, TOIT, w - .1), "-z")
    F.cuit("gilet", (-36.36, y + 1.35, -1.0), "+x")
    F.cuit("sac", (-29.6, y, 5.6), 70)
    # cheminée
    F.zone = "dehors"
    F.boite(-42.8, N4, -1.75, -38.7, 22.6, 1.75, {"+y": "noir", "*": "ocre"}, base=N4)
    F.boite(-42.86, 21.0, -1.81, -38.64, 22.7, 1.81, {"+y": "noir", "-y": "noir", "*": "noir"}, solide=False)
    F.boite(-42.84, 19.0, -1.79, -38.66, 20.0, 1.79, "blanc", solide=False)
    for a, b in ((-41.9, -.7), (-41.9, .7), (-40.4, 0)):
        F.boite(a - .26, 22.7, b - .26, a + .26, 24.0, b + .26, "noir", sans="-y")
    F.boite(-38.72, N4 + .05, -.55, -38.6, N4 + 2.25, .55, {"+x": "porte_blanche", "*": "gris"}, entier="+x", solide=False)
    # mât radar
    h = TOIT + .3
    for a, b in ((-32.6, 0), (-34.4, -.9), (-34.4, .9)):
        F.tube((a, h, b), (-33.6, h + 6.6, b * .25), .09, "ocre", 7)
    F.solides.append((-34.5, h, -1.0, -32.5, h + 6.4, 1.0))
    for q in (2.2, 4.2):
        F.boite(-34.4 + q * .06, h + q, -1.4 + q * .1, -32.6 - q * .06, h + q + .08, 1.4 - q * .1, "gris", solide=False)
    F.tube((-33.6, h + 6.5, 0), (-33.6, h + 9.4, 0), .06, "ocre", 6)
    F.boite(-33.7, h + 7.4, -1.6, -33.5, h + 7.5, 1.6, "ocre", solide=False)
    F.tube((-33.3, h + 4.3, 0), (-33.3, h + 4.75, 0), .20, "blanc_0", 9, "q")
    F.boite(-33.42, h + 4.75, -1.35, -33.18, h + 5.0, 1.35, "blanc_1", solide=False)                  # antenne radar
    F.tube((-33.4, h + 2.3, .8), (-33.4, h + 2.6, .8), .16, "blanc_0", 8)
    F.tube((-33.4, h + 2.6, .8), (-33.4, h + 3.3, .8), .42, "blanc_0", 10, "pq", r2=.34)
    F.boite(-33.69, h + 9.3, -.09, -33.51, h + 9.55, .09, "uni", solide=False, genre=LUMIERE, teinte=(1, .95, .8))
    for zz in (-1.5, 1.5):
        F.tube((-33.6, h + 7.5, zz), (-33.6, h + 9.0, zz), .02, "noir", 4)


def vitre(F, p, q, dedans=0):
    """Vitre (des deux côtés) dans le plan x ou z ; solide. dedans : sens de l'intérieur (de loin, un fond sombre la bouche)."""
    if dedans:
        F.zone = "volets_passerelle"
        d = .06 * dedans
        if abs(p[0] - q[0]) < 1e-6:
            Q = [(p[0] + d, p[1], q[2]), (p[0] + d, p[1], p[2]), (p[0] + d, q[1], p[2]), (p[0] + d, q[1], q[2])]
        else:
            Q = [(p[0], p[1], p[2] + d), (q[0], p[1], p[2] + d), (q[0], q[1], p[2] + d), (p[0], q[1], p[2] + d)]
        m = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0]))
        e = np.array((-dedans, 0, 0) if abs(p[0] - q[0]) < 1e-6 else (0, 0, -dedans), float)
        F.quad(Q if m @ e > 0 else [Q[1], Q[0], Q[3], Q[2]], e, [(0, 1), (1, 1), (1, 0), (0, 0)], "uni_d", (.09, .13, .16))
    F.zone = "dehors"
    if abs(p[0] - q[0]) < 1e-6:
        x = p[0]
        P = [(x, p[1], q[2]), (x, p[1], p[2]), (x, q[1], p[2]), (x, q[1], q[2])]
        F.solides.append((x - .04, p[1], p[2], x + .04, q[1], q[2]))
    else:
        z = p[2]
        P = [(p[0], p[1], z), (q[0], p[1], z), (q[0], q[1], z), (p[0], q[1], z)]
        F.solides.append((p[0], p[1], z - .04, q[0], q[1], z + .04))
    n = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))
    F.quad(P, n / np.linalg.norm(n), [(0, 1), (1, 1), (1, 0), (0, 0)], "verre", genre=VERRE)


def galeries(F):
    """Coursives extérieures du château, échelles arrière, canots."""
    F.zone = "dehors"
    for y in (N2, N3, N4):
        g = {N2: [(-44.45, .4), (-44.45, 5.0)], N3: [(-44.45, -5.0), (-44.45, .3)], N4: [(-44.45, -.3), (-44.45, 6.95)]}[y]
        if y == N2:
            L = [[(-45.85, 6.7), (-44.45, 6.95), (-24.05, 6.95), (-24.05, -6.95), (-44.45, -6.95), (-44.45, -1.75)], [(-44.45, -.35), (-44.45, 5.15)]]
        elif y == N3:
            L = [[(-44.45, 1.75), (-44.45, 6.95), (-24.05, 6.95), (-24.05, -6.95), (-44.45, -6.95), (-45.85, -6.7)], [(-44.45, -5.15), (-44.45, .35)]]
        else:
            L = [[(-44.45, -.35), (-44.45, 6.95), (-32.65, 6.95)], [(-32.65, -6.95), (-44.45, -6.95), (-44.45, -1.75)], [(-26.35, 6.95), (-24.05, 6.95), (-24.05, -6.95), (-26.35, -6.95)]]
        for l in L:
            lisses(F, l, y)
    # volées arrière et leurs paliers
    for y, z, d in ((N1, -5.2, 1), (N2, 5.2, -1), (N3, -5.2, 1)):
        escalier(F, -45.2, z, 0, d, y, y + 3.5, 1.25, rampe="gd")
        a, b = sorted((z + d * 3.5, z + d * 4.85))
        F.boite(-45.88, y + 3.38, a, -44.5, y + 3.5, b, {"+y": "strie", "*": "gris"})
        lisses(F, [(-45.85, a), (-45.85, b)], y + 3.5)
        lisses(F, [(-45.85, b if d > 0 else a), (-44.5, b if d > 0 else a)], y + 3.5)
        if y > N1:
            a, b = sorted((z, z - d * 1.5))
            F.boite(-45.88, y - .12, a, -44.5, y, b, {"+y": "strie", "*": "gris"})
            lisses(F, [(-45.85, a), (-45.85, b)], y)
    for z in (-6.8, 6.8, -2.4, 2.4):
        F.tube((-44.3, PONT, z), (-44.3, N4 - .4, z), .12, "blanc_1", 8, solide=True)
    # canots de sauvetage sous leurs bossoirs
    for s in (-1, 1):
        z, y = s * 8.15, 11.35
        for a, b, r0, r1 in ((-37.4, -33.4, .98, .98), (-33.4, -32.2, .98, .42), (-37.4, -38.6, .98, .52)):
            F.tube((a, y, z), (b, y, z), r0, "canot", 12, "q", r2=r1, pas=4)
        F.boite(-36.6, y + .7, z - .55, -34.4, y + 1.35, z + .55, "canot", solide=False)
        for x in (-36.2, -35.4, -34.8):
            affiche(F, x, y + 1.05, z + s * .55, .4, .35, "+z" if s > 0 else "-z", "fenetre")
        F.solides.append((-38.2, y - .9, z - .85, -32.6, y + .9, z + .85))
        for x in (-37.2, -33.6):
            F.tube((x, N2, s * 6.75), (x, 13.6, s * 7.0), .11, "ocre", 6)
            F.tube((x, 13.6, s * 7.0), (x, 13.9, z), .11, "ocre", 6)
            F.tube((x, 13.9, z), (x, y + .8, z), .03, "noir", 4)


# ====================================================================== pont
def gaillard(F):
    y = 9.0
    # pont du gaillard, muraille avant du pont principal, magasin dessous
    def w(x, yy):
        return demi(x, yy) - .12
    X = [AV + 1.2 * k for k in range(15)] + [52.9]
    G = grands(X, lambda x: max(0, w(x, y)), .10)
    for a, b in zip(G, G[1:]):
        za, zb = max(0, w(a + 1e-4, y)), max(0, w(b - 1e-4, y))
        F.zone = "dehors"
        F.poly([(a, y, za), (b, y, zb), (b, y, -zb), (a, y, -za)] if zb > .01 else [(a, y, za), (b, y, 0), (a, y, -za)], (1, 0, 0), (0, 0, -1), "pont")
        if a < 48.4:
            F.zone = "gaillard"
            zc, zd = w(a, 6.02) - .2, w(b, 6.02) - .2
            F.poly([(a, y - .3, -zc), (b, y - .3, -zd), (b, y - .3, zd), (a, y - .3, zc)], (1, 0, 0), (0, 0, 1), "plafond")
            F.poly([(a, PONT + .01, zc), (b, PONT + .01, zd), (b, PONT + .01, -zd), (a, PONT + .01, -zc)], (1, 0, 0), (0, 0, -1), "strie_d")
            for s in (1, -1):
                P = [(b, PONT, s * zd), (a, PONT, s * zc), (a, y - .3, s * zc), (b, y - .3, s * zd)]
                F.poly(P if s > 0 else [P[1], P[0], P[3], P[2]], (-s, 0, 0), (0, 1, 0), "mur_machine", (0, PONT, 0))
    for a, b in zip(X, X[1:]):
        for k in range(2):
            xa, xb = a + (b - a) * k / 2, a + (b - a) * (k + 1) / 2
            m = min(w(xa + 1e-3, y), w(xb - 1e-3, y))
            if m > .1:
                F.solides.append((xa, y - .3, -m, xb, y, m))
            # pavois du gaillard
            m0 = max(.0, min(demi(xa + 1e-3, y), demi(xb - 1e-3, y)))
            for s in (-1, 1):
                F.solides.append((xa, y - .3, min(s * (m0 - .3), s * m0), xb, 10.35, max(s * (m0 - .3), s * m0)))
        if a < 48.4:
            zc, zd = w(a, 6.02) - .2, w(b, 6.02) - .2
            for s in (1, -1):
                for k in range(3):
                    xa, xb = a + (b - a) * k / 3, a + (b - a) * (k + 1) / 3
                    q = zc + (zd - zc) * (k + .5) / 3
                    F.solides.append((xa, PONT - .4, min(s * q, s * (q + .45)), xb, y, max(s * q, s * (q + .45))))
        if b < 49:
            q = min(w(a, PONT), w(b, PONT))
            F.solides.append((a, PONT - .4, -q, b, PONT, q))
    z8 = w(48.6, 6.02) - .35
    F.zone = "gaillard"
    F.boite(48.3, PONT, -z8 - .3, 48.6, y - .3, z8 + .3, {"-x": "mur_machine", "*": None}, base=PONT)
    k = demi(AV, 7.5)
    mur(F, AV, -k + .05, AV, k - .05, PONT, y - .02, .24, "blanc", "mur_machine", (k - .05,), "dehors", "gaillard", "porte_etanche", ouvert=-1)
    F.zone = "dehors"
    F.boite(AV - .14, y - .25, -k, AV, y + .05, k, "blanc", solide=False)
    lisses(F, [(AV + .05, -6.35), (AV + .05, 6.35)], y)
    # pavois du gaillard, vu de dedans
    for s in (1, -1):
        for a, b in zip(G, G[1:]):
            a, b = a, min(b, 52.8)
            za, zb = [max(.02, demi(x, 9.6) - .16) * s for x in (a, b)]
            ba, bb = [max(.0, min(abs(z), w(x, y))) * s for x, z in ((a, za), (b, zb))]      # le pied rejoint le bord du pont
            P = [(b, y, bb), (a, y, ba), (a, 10.3, za), (b, 10.3, zb)]
            F.poly(P if s > 0 else [P[1], P[0], P[3], P[2]], (-s, 0, 0), (0, 1, 0), "blanc", (0, y, 0))
            ea, eb = demi(a, 10.3) * s, demi(b, 10.3) * s
            C = [(a, 10.35, ea + s * .04), (b, 10.35, eb + s * .04), (b, 10.35, zb - s * .05), (a, 10.35, za - s * .05)]
            F.poly(C if s > 0 else C[::-1], (1, 0, 0), (0, 0, -1), "gris")
    # escaliers du pont au gaillard
    for s in (-1, 1):
        escalier(F, 32.95, s * 7.05, 1, 0, PONT, y, 1.15, rampe="gd")
    # guindeau, chaînes, ancres
    for s in (-1, 1):
        F.tube((43.3, y + .75, s * .35), (43.3, y + .75, s * 1.55), .62, "gris", 14, "pq", solide=True)
        F.tube((43.3, y + .75, s * 1.55), (43.3, y + .75, s * 1.75), .82, "ocre", 14, "pq", solide=True)
        F.boite(42.7, y, s * .95 - .7, 43.9, y + .5, s * .95 + .7, "gris")
        F.tube((43.3, y + .75, s * 1.75), (43.3, y + .75, s * 2.5), .26, "noir", 10, "q", solide=True)
        d = np.array([47.6 - 43.6, -.75, s * (2.3 - .95)])
        L = np.linalg.norm(d)
        p, e = np.array([43.6, y + 1.0, s * .95]), d / L
        for w_ in (np.array([0, .12, 0]), np.cross(e, (0, .12, 0))):
            for k in range(3):
                a_, b_ = p + d * (k / 3), p + d * ((k + 1) / 3)
                P = [a_ - w_, b_ - w_, b_ + w_, a_ + w_]
                for q, ab in ((P, [(0, 1), (1, 1), (1, 0), (0, 0)]), ([P[1], P[0], P[3], P[2]], [(1, 1), (0, 1), (0, 0), (1, 0)])):
                    nn = np.cross(q[1] - q[0], q[3] - q[0])
                    F.quad(q, nn / np.linalg.norm(nn), ab, "chaine")
        x, yy = 47.4, 6.4                                             # écubier et ancre contre la coque
        zz = demi(x, yy)
        n = N.normale(x, yy) * (1, 1, s)
        c = np.array([x, yy, zz * s])
        F.tube(c - n * .3, c + n * .12, .55, "noir", 12, "q")
        F.tube(c + n * .16 + (0, .2, 0), c + n * .30 + (0, -1.9, 0), .13, "noir", 8, "pq", r2=.16)
        for q in (-1, 1):
            e = c + n * .32 + (0, -1.9, 0)
            t = np.cross(n, (0, 1, 0))
            F.tube(e, e + t * q * .95 + (0, .75, 0), .15, "noir", 8, "pq", r2=.05)
    for s in (-1, 1):
        bitte(F, 39.2, y, s * 5.6)
        bitte(F, 47.8, y, s * 2.6)
    # mât avant et sa béquille de grue
    F.tube((38.0, y, 0), (38.0, 17.6, 0), .30, "ocre", 10, solide=True, r2=.24)
    F.tube((38.0, 17.6, 0), (38.0, 22.5, 0), .16, "ocre", 8, "q", r2=.08)
    F.boite(37.9, 19.5, -1.5, 38.1, 19.65, 1.5, "ocre", solide=False)
    F.boite(37.91, 22.5, -.09, 38.09, 22.75, .09, "uni", solide=False, genre=LUMIERE, teinte=(1, .95, .8))
    grimpe(F, 38.32, 0, y, 15.4, (1, 0))
    F.boite(36.6, 15.4, -1.0, 39.4, 15.52, 1.0, {"+y": "caillebotis", "-y": "caillebotis", "*": "gris"})
    lisses(F, [(38.7, -.95), (37.3, -.95), (36.65, -.95), (36.65, .95), (39.35, .95)], 15.52)
    for s in (-1, 1):
        projecteur(F, 37.0, 14.7, s * .8, (24, PONT, s * 3), 15)
    # magasin : rayonnages, bidons de peinture, cordages
    F.zone = "gaillard"
    for x in (37.4, 40.2):
        for h in (.5, 1.25, 2.0):
            F.boite(x, PONT + h, -6.0 + (x - 37) * .35, x + 2.0, PONT + h + .06, -5.2 + (x - 37) * .35, "bois_d")
        for a in (x, x + 1.93):
            F.boite(a, PONT, -6.0 + (x - 37) * .35, a + .07, PONT + 2.3, -5.2 + (x - 37) * .35, "gris_d", solide=False)
        for k in range(5):
            F.tube((x + .25 + k * .37, PONT + .56, -5.6 + (x - 37) * .35), (x + .25 + k * .37, PONT + .92, -5.6 + (x - 37) * .35), .15, "uni_d", 9, "q", teinte=((.62, .16, .11), (.18, .30, .46), (.80, .60, .16), (.75, .75, .70), (.25, .42, .30))[k])
    for x, z in ((38.6, 4.8), (40.2, 4.4)):
        F.tube((x, PONT, z), (x, PONT + .48, z), .56, "corde", 8, "q")
        F.solides.append((x - .6, PONT, z - .6, x + .6, PONT + .5, z + .6))
    for k, (x, z) in enumerate(((44.8, 2.4), (45.4, 1.7), (44.6, -2.6))):
        fut(F, x, PONT, z, ((.55, .16, .10), (.16, .28, .42), (.20, .32, .22))[k], "uni_d")
    for x in (39, 44):
        lampe(F, x, y - .3, 0, 9)
    F.boite(46.5, PONT, -.9, 47.6, PONT + .9, .9, "bois_d")
    caisse_bois(F, 42.4, PONT, -.7, 1.25, 1.25, 1.25, "bois_d")
    caisse_bois(F, 41.0, PONT, -.5, 1.15, .95, 1.1, "bois_d")
    filet(F, 40.9, PONT, -.8, 43.75, PONT + 1.3, .65)
    bache(F, 43.4, PONT, 2.7, 1.9, 1.2, 1.3, 23)
    sacs(F, 37.6, PONT, 1.6, 4, 24)
    F.boite(37.0, PONT, -2.3, 38.0, PONT + 1.9, -1.8, {"+z": "armoire", "*": "gris_d"}, entier="+z")


def grue(F):
    """Grue de bord : fût entre les deux cales, cabine, flèche en treillis couchée vers l'avant."""
    F.zone = "dehors"
    F.boite(7.6, PONT, -1.6, 10.8, PONT + .5, 1.6, "gris")
    F.tube((9.2, PONT + .5, 0), (9.2, 13.6, 0), 1.15, "ocre", 16, solide=True)
    F.tube((9.2, 13.6, 0), (9.2, 14.0, 0), 1.35, "noir", 16, "pq", solide=True)
    F.boite(7.4, 14.0, -1.5, 10.6, 16.9, 1.5, "ocre")
    F.boite(6.6, 14.2, -1.1, 7.4, 16.2, 1.1, "noir")                                        # contrepoids
    F.boite(9.4, 14.1, 1.5, 10.9, 16.0, 2.7, "ocre")                                        # cabine
    affiche(F, 10.9, 15.2, 2.1, 1.0, 1.1, "+x", "fenetre", d=.03)
    affiche(F, 10.15, 15.2, 2.7, 1.1, 1.1, "+z", "fenetre", d=.03)
    affiche(F, 7.4, 15.2, 0, .1, .1, "-x", "noir")
    grimpe(F, 9.2, 1.15, PONT, 13.6, (0, 1))
    # flèche : quatre membrures, treillis
    a, b = np.array([10.4, 15.0, 0]), np.array([38.3, 16.2, 0])
    d = b - a
    L = np.linalg.norm(d)
    C = lambda t, i, j: a + d * t + np.array([0, (i - .5) * (1.15 - .55 * t), (j - .5) * (1.5 - .7 * t)])
    for k in range(4):                                                # quatre pans de treillis (images découpées), vus des deux côtés
        t, u = k / 4, (k + 1) / 4
        for (i0, j0), (i1, j1) in (((0, 0), (1, 0)), ((0, 1), (1, 1)), ((0, 0), (0, 1)), ((1, 0), (1, 1))):
            P = [C(t, i0, j0), C(u, i0, j0), C(u, i1, j1), C(t, i1, j1)]
            for q, ab in ((P, [(0, 1), (1, 1), (1, 0), (0, 0)]), ([P[1], P[0], P[3], P[2]], [(1, 1), (0, 1), (0, 0), (1, 0)])):
                nn = np.cross(q[1] - q[0], q[3] - q[0])
                F.quad(q, nn / np.linalg.norm(nn), ab, "treillis")
    for k in range(9):
        p, q = a + d * (k / 9), a + d * ((k + 1) / 9)
        F.solides.append((p[0], min(p[1], q[1]) - .5, -.7, q[0], max(p[1], q[1]) + .55, .7))
    F.boite(38.2, 15.75, -.4, 38.9, 16.6, .4, "noir", solide=False)
    for z in (-.25, .25):
        F.tube((9.0, 17.8, z), (38.3, 16.6, z), .03, "noir", 4, pas=8)
    F.tube((9.0, 16.9, 0), (9.0, 17.9, 0), .22, "ocre", 8, "q")
    F.boite(33.6, 14.0, -.28, 34.3, 15.0, .28, "ocre", solide=False)                           # moufle et croc
    F.tube((33.95, 15.0, 0), (33.95, 15.8, 0), .03, "noir", 4)
    F.boite(33.80, 13.55, -.08, 34.10, 14.0, .08, "noir", solide=False)


def pont(F):
    F.zone = "dehors"
    # conteneurs sur les panneaux : couloirs de 1,4 entre les rangs
    q = 7.35
    for x, z, h, c, k in ((12.7, -5.9, 0, "rouge", 0), (12.7, -5.9, 1, "bleu", 0), (12.7, -1.5, 0, "gris", 0), (12.7, 2.9, 0, "vert", 0), (12.7, 2.9, 1, "ocre", 0),
                          (19.3, -5.9, 0, "bleu", 0), (19.3, -5.9, 1, "brun", 0), (19.3, -1.5, 0, "ocre", 1), (19.3, -1.5, 1, "rouge", 0), (19.3, 2.9, 0, "gris", 0),
                          (25.9, -5.9, 0, "vert", 0), (25.9, -1.5, 0, "bleu", 0), (25.9, 2.9, 0, "rouge", 0), (25.9, 2.9, 1, "gris", 0),
                          (-16.6, -5.9, 0, "brun", 0), (-16.6, -5.9, 1, "vert", 0), (-16.6, -1.5, 0, "bleu", 1), (-16.6, 2.9, 0, "ocre", 0)):
        conteneur(F, x, q + 3 * h, z, c, ouvert=bool(k), sens=1 if (x + z) % 2 < 1 else -1)
    # treuils, manches à air, bittes, caisses, futs
    F.zone = "dehors"
    for x, z in ((-19.6, -3.0), (-19.6, 3.0)):
        F.boite(x - .8, PONT, z - .9, x + .8, PONT + .35, z + .9, "gris")
        F.tube((x, PONT + .8, z - .75), (x, PONT + .8, z + .75), .42, "corde", 12, solide=True)
        for s in (-1, 1):
            F.tube((x, PONT + .8, z + s * .75), (x, PONT + .8, z + s * .86), .62, "ocre", 12, "pq", solide=True)
        F.boite(x + .75, PONT + .35, z - .4, x + 1.4, PONT + 1.1, z + .4, "gris")
    for x, z in ((-22.2, -5.2), (-22.2, 5.2), (11.4, -4.6), (11.4, 4.6)):
        F.boite(x - .22, PONT, z - .22, x + .22, PONT + 1.6, z + .22, "blanc_0", sans="-y+y")   # manche à air : un fût, une bouche carrée
        F.boite(x - .32, PONT + 1.6, z - .34, x + .55, PONT + 2.3, z + .34, {"+x": None, "*": "blanc_1"}, solide=False)
        F.boite(x + .50, PONT + 1.64, z - .30, x + .52, PONT + 2.26, z + .30, "noir", solide=False, faces=["+x"])
    for x, s in ((-12, 1), (-12, -1), (14, 1), (14, -1), (-52.4, 1), (-52.4, -1), (-47, 1), (-47, -1)):
        bitte(F, x, PONT, s * (demi(x, PONT) - .75))
    for x in (-51.0, -48.0):                                          # treuils d'amarrage de la dunette
        F.boite(x - .5, PONT, 2.6, x + .5, PONT + .3, 5.0, "gris")
        F.tube((x, PONT + .75, 2.9), (x, PONT + .75, 4.6), .45, "corde", 12, "pq", solide=True)
        F.tube((x, PONT + .75, 2.7), (x, PONT + .75, 2.85), .65, "ocre", 12, "pq")
        F.tube((x, PONT + .75, 4.65), (x, PONT + .75, 4.8), .65, "ocre", 12, "pq")
    for x, z in ((-51.5, -4.4), (-48.6, -4.6)):
        F.tube((x, PONT, z), (x, PONT + .55, z), .66, "corde", 8, "q")
        F.solides.append((x - .7, PONT, z - .7, x + .7, PONT + .6, z + .7))
    caisse_bois(F, -47.0, PONT, -2.2, 1.4, 1.1, 1.2)
    caisse_bois(F, 7.0, PONT, -6.4, 1.2, 1.0, 1.2)
    caisse_bois(F, 9.9, PONT, 6.0, 1.2, 1.2, 1.2)
    for k, (x, z) in enumerate(((-22.6, 7.4), (-21.9, 7.7), (-22.3, 6.8), (30.6, -7.6), (10.9, -7.5))):
        fut(F, x, PONT, z, ((.55, .16, .10), (.16, .28, .42), (.72, .52, .14))[k % 3])
    # capot de la descente à la barre
    x0, z0, x1, z1 = TROU_BARRE
    F.boite(x0 - .12, PONT, z0 - .12, x1 + .12, PONT + .5, z0, "gris")
    F.boite(x0 - .12, PONT, z1, x1 + .12, PONT + .5, z1 + .12, "gris")
    F.boite(x0 - .12, PONT, z0, x0, PONT + .5, z1, "gris")
    F.boite(x1, PONT, z0, x1 + .12, PONT + .5, z1, "gris")
    F.boite(x0 - .2, PONT + .5, z0 - .1, x0 - .1, PONT + 1.8, z1 + .1, {"*": "gris"}, solide=False)
    # garde-corps arrière, pavois des cales
    P = [(x, demi(x + 1e-4, PONT) - .08) for x in (-53.9, -51, -48, -45, -42, -39, -36, -33, -30, -27, -22)]
    for s in (1, -1):
        lisses(F, [(x, s * z) for x, z in P], PONT)
    zt = demi(-53.9, PONT) - .08
    lisses(F, [(-53.92, -zt), (-53.92, -.75)], PONT)
    lisses(F, [(-53.92, .75), (-53.92, zt)], PONT)
    passages = [(-3.0, 1), (-3.0, -1), (27.0, 1), (22.0, -1)]
    pavois(F, -22, AV, PONT, 7.1, passages)
    for x, s in passages:
        F.zone = "dehors"
        w = demi(x, 0)
        grimpe(F, x, s * max(w, demi(x, 3)), -3.4, PONT + .1, (0, s), True)
    grimpe(F, -54.0, 0, -.6, PONT, (-1, 0), teinte=(.75, .74, .70))
    for x, s in ((-24.6, 1), (-24.6, -1), (3, 1), (3, -1)):
        z = (6.99 if x < -20 else 0) * s
    for s in (-1, 1):
        bouee(F, -23.93, N1 + 1.7, s * 1.6, (1, 0, 0))
        bouee(F, -23.9, N2 + .65, s * 6.0, (1, 0, 0))
        extincteur(F, -23.8, N1, s * 6.3, "uni")
        projecteur(F, -23.7, N3 + 2.6, s * 6.2, (-6, PONT, s * 5), 14)
        F.boite(-24.0, N3 + 2.5, s * 6.2 - .06, -23.7, N3 + 2.7, s * 6.2 + .06, "gris", solide=False)
        lampe(F, -43.4, N2 - .4, s * 3.8, 7)
        lampe(F, -43.4, N3 - .4, s * 3.8, 7)
    lampe(F, -43.4, N4 - .4, 0, 7)
    # raccords incendie, tuyaux de pont
    for s in (-1, 1):
        for a, b in ((-20, 5.4), (7.6, 31.0)):
            F.tube((a, PONT + .22, s * 6.62), (b, PONT + .22, s * 6.62), .09, "uni", 6, teinte=(.62, .14, .10), pas=4)
    # nom, marques, coulures de rouille sous les dalots
    for s in (1, -1):
        decalque(F, 37.4, 47.4, 7.42, 8.67, s, "nom", 9, 2)
        decalque(F, 39.4, 40.1, -3.6, 1.6, s, "tirants", 1, 5)
        decalque(F, -45.2, -44.5, -2.6, 2.6, s, "tirants", 1, 5)
    F.quad([(-54.02, 3.4, -4.2), (-54.02, 3.4, 4.2), (-54.02, 4.45, 4.2), (-54.02, 4.45, -4.2)], (-1, 0, 0), [(0, 1), (1, 1), (1, 0), (0, 0)], "nom", genre=DECALQUE)
    r = np.random.default_rng(3)
    for s in (1, -1):
        x = -50.0
        while x < 46:
            h = r.uniform(1.8, 3.4)
            haut = 5.9 if x < AV - 1 else r.choice([5.9, 8.6])
            if not (35.5 < x < 49 and haut > 6):
                decalque(F, x, x + 1.4, haut - h, haut, s, "coulure_%d" % r.integers(0, 6), 1, 3)
            x += r.uniform(3.2, 6.4)
        decalque(F, 46.7, 48.1, 2.4, 5.9, s, "coulure_3", 2, 3)
    # local de barre (sous la dunette)
    F.zone = "barre"
    y = 1.0
    X = [-53 + k for k in range(11)]
    for a, b in zip(X, X[1:]):
        wa, wb = [min(7.0, demi(x, 1.2) - .9) for x in (a, b)]
        F.solides.append((a, 0, -min(wa, wb), b, y, min(wa, wb)))
        for s in (1, -1):
            for k in range(2):
                q = wa + (wb - wa) * (k + .5) / 2
                F.solides.append((a + k * .5, 0, min(s * q, s * (q + .7)), a + k * .5 + .5, PONT - .4, max(s * q, s * (q + .7))))
    q = lambda x: min(7.0, demi(x, 1.2) - .9)
    G = grands(X, q)
    for a, b in zip(G, G[1:]):
        F.poly([(a, y, q(a)), (b, y, q(b)), (b, y, -q(b)), (a, y, -q(a))], (1, 0, 0), (0, 0, -1), "strie_d")
        for s in (1, -1):
            P = [(b, y, s * q(b)), (a, y, s * q(a)), (a, PONT - .4, s * q(a)), (b, PONT - .4, s * q(b))]
            F.poly(P if s > 0 else [P[1], P[0], P[3], P[2]], (-s, 0, 0), (0, 1, 0), "mur_machine", (0, y, 0))
    F.boite(-53.6, y, -7, -53, PONT - .4, 7, {"+x": "mur_machine", "*": None}, base=y)
    F.boite(-43, y, -7.2, -42.6, PONT - .4, 7.2, {"-x": "mur_machine", "*": None}, base=y)
    grimpe(F, -49.32, 0, y, PONT + .5, (-1, 0))
    F.tube((-47.0, y, 0), (-47.0, y + 1.0, 0), .55, "moteur", 14, "q", solide=True)                      # mèche du gouvernail et vérins
    F.boite(-47.2, y + .55, -2.2, -46.8, y + .85, 2.2, "gris_d")
    for s in (-1, 1):
        F.tube((-46.2, y + .7, s * 2.0), (-44.2, y + .7, s * 2.0), .24, "moteur", 10, "pq", solide=True)
        F.tube((-47.0, y + .7, s * 2.0), (-46.2, y + .7, s * 2.0), .11, "inox", 8)
        F.boite(-44.4, y, s * 4.4 - .5, -43.2, y + 1.3, s * 4.4 + .5, "moteur", teinte=(1, 1.1, 1.25))
    for x in (-51.5, -45.5):
        lampe(F, x, PONT - .42, 0, 9)
    tache(F, -48.5, y, 2.4, 1.0, 1)
    F.boite(-52.9, y, -3.2, -52.1, y + .95, 1.4, {"+y": "bois_d", "*": "gris_d"})             # établi, caisses, bâche
    F.tube((-52.5, y + .95, -2.6), (-52.5, y + 1.3, -2.6), .11, "uni_d", 8, "q", teinte=(.24, .42, .60))
    affiche(F, -52.98, y + 2.0, -.8, .9, 1.26, "+x", "affiche")
    caisse_bois(F, -46.2, y, -.2, 1.2, 1.1, 1.2, "bois_d")
    bache(F, -52.2, y, 3.2, 1.8, 1.3, 1.6, 21)
    sacs(F, -46.6, y, -5.2, 4, 22)
    extincteur(F, -43.3, y, 1.4)


def lointain(F):
    """Le navire vu de loin (zone « loin ») : la même silhouette et les mêmes couleurs en volumes simples, une image par face. Rien de solide."""
    n0 = len(F.solides)
    N.coque(F, True)
    F.zone = "loin"
    b = lambda *a, **k: F.boite(*a, solide=False, entier="+x-x+y-y+z-z", **k)
    for x0, x1 in ((-54, -42), (-24, -17), (-6, 12), (32, 36)):       # ponts
        w = min(demi(x0 + .01, PONT), demi(x1 - .01, PONT))
        F.poly([(x0, PONT, w), (x1, PONT, w), (x1, PONT, -w), (x0, PONT, -w)], (1, 0, 0), (0, 0, -1), "pont_0", entier=True)
    F.poly([(36, 9, 8.2), (44, 9, 6.2), (52.5, 9, .6), (52.5, 9, -.6)], (1, 0, 0), (0, 0, -1), "pont_1", entier=True)
    F.poly([(36, 9, 8.2), (52.5, 9, -.6), (44, 9, -6.2), (36, 9, -8.2)], (1, 0, 0), (0, 0, -1), "pont_1", entier=True)
    b(35.7, PONT + 1, -7.8, 36, 9, 7.8, "blanc_1", sans="-y+x+z-z")
    b(12.3, PONT, -6.4, 32.3, 7.34, 6.4, "panneau", sans="-y")
    b(-17.2, PONT, -6.4, -6.0, 7.34, 6.4, "panneau", sans="-y")
    b(-6.0, PONT, -6.3, 5.3, 7.0, 6.3, "noir", sans="-y")
    for x, z, h, c in CONTENEURS_PONT:
        for f, m in (("+z", "cont_"), ("-z", "cont_"), ("+x", "contp_"), ("-x", "contp_"), ("+y", "cont_")):
            F.boite(x + .03, 7.35 + 3 * h, z + .03, x + 5.97, 10.32 + 3 * h, z + 2.97, m + c, solide=False, faces=[f], entier=f)
    # château : quatre volumes, leurs dalles, les hublots et les baies en pavés sombres ou allumés
    b(-42, PONT, -7, -24, 9.4, 7, "blanc_0", sans="-y")
    b(-42, 9.5, -6, -24, 16.4, 6, "blanc_2", sans="-y")
    b(-36.5, 16.5, -6.3, -24.9, 20.3, 6.3, "blanc_1", sans="-y")
    for y in (9.5, 13.0, 16.5):
        b(-44.5, y - .4, -7, -24, y, 7, {"+y": "pont_2", "*": "blanc_3"}, sans="")
    b(-42.8, 16.5, -1.75, -38.7, 22.6, 1.75, {"+y": "noir", "*": "ocre"}, sans="-y")
    b(-42.9, 20.9, -1.85, -38.6, 22.7, 1.85, "noir", sans="-y")
    for n, y in enumerate((N1, N2, N3)):
        for f, L in zip(("+z", "-z", "+x", "-x"), VUES[n]):
            for q in L:
                w = 7.02 if n == 0 else 6.02
                c = {"+z": (q, y + 1.75, w), "-z": (q, y + 1.75, -w), "+x": (-23.98, y + 1.75, q), "-x": (-42.02, y + 1.75, q)}[f]
                allumee = int(abs(q) * 10) % 5 < 2
                affiche(F, *c, .62, .62, f, "uni_d", teinte=(1.0, .74, .40) if allumee else (.07, .09, .11), genre=LUMIERE if allumee else None)
    for f, c, l in (("+x", (-24.88, 18.4, 0), 12.0), ("+z", (-30.8, 18.4, 6.32), 10.6), ("-z", (-30.8, 18.4, -6.32), 10.6)):
        affiche(F, *c, l, 1.5, f, "uni_d", teinte=(.09, .13, .16))
    for s in (-1, 1):
        b(-38.4, 10.5, s * 8.15 - .9, -32.4, 12.3, s * 8.15 + .9, "canot", sans="")
        b(-32.6, 16.1, min(s * 7, s * 8.7), -26.4, 17.6, max(s * 7, s * 8.7), "blanc_0")
    # mâts, grue
    F.tube((-33.6, 20.3, 0), (-33.6, 29.7, 0), .16, "ocre", 4)
    F.tube((38, 9, 0), (38, 22.5, 0), .28, "ocre", 4)
    F.tube((9.2, PONT, 0), (9.2, 14.0, 0), 1.15, "ocre", 6)
    b(6.6, 14.0, -1.5, 10.8, 16.9, 1.5, "ocre", sans="-y")
    b(10.4, 14.4, -.6, 38.4, 15.6, .6, "treillis")
    for s in (1, -1):
        decalque(F, 37.4, 47.4, 7.42, 8.67, s, "nom", 4, 1, .05)
    F.solides = F.solides[:n0]


CONTENEURS_PONT = [(x, z, h, c) for x, z, h, c, _ in ((12.7, -5.9, 0, "rouge", 0), (12.7, -5.9, 1, "bleu", 0), (12.7, -1.5, 0, "gris", 0), (12.7, 2.9, 0, "vert", 0), (12.7, 2.9, 1, "ocre", 0),
                   (19.3, -5.9, 0, "bleu", 0), (19.3, -5.9, 1, "brun", 0), (19.3, -1.5, 0, "ocre", 1), (19.3, -1.5, 1, "rouge", 0), (19.3, 2.9, 0, "gris", 0),
                   (25.9, -5.9, 0, "vert", 0), (25.9, -1.5, 0, "bleu", 0), (25.9, 2.9, 0, "rouge", 0), (25.9, 2.9, 1, "gris", 0),
                   (-16.6, -5.9, 0, "brun", 0), (-16.6, -5.9, 1, "vert", 0), (-16.6, -1.5, 0, "bleu", 1), (-16.6, 2.9, 0, "ocre", 0))]


def construire(F):
    ECHELLES.clear()
    N.coque(F)
    pont_principal(F)
    ecoutilles(F)
    cales(F)
    machines(F)
    chateau(F)
    passerelle(F)
    galeries(F)
    gaillard(F)
    grue(F)
    pont(F)
    if F.O:
        lointain(F)
    return F
