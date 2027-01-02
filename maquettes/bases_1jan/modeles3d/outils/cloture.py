"""Clôture de grillage et son portail. Une pièce va d'un poteau au suivant ; repère : le poteau est au milieu de la case (0, 0, 0), la clôture part vers l'est, dehors est au nord.

Panneaux de 4 blocs (a, b, c) et de 5 (d) : mêmes hauteurs, des détails différents ; le tour les mélange."""
import math

import numpy as np

from formes3d import DECOUPE, FIL, PLEIN, Modele, rot

HAUT = 3.0
LONG = {"a": 4, "b": 4, "c": 4, "d": 5}


def poteau(m, x=0.0, haut=3.12, pied=True, bras=True, z=0.0, r=.05):
    """Tube galvanisé, chapeau, bavolet vers dehors, pied dans la terre."""
    m.tube((x, 0, z), (x, haut, z), r, 5, "galva", long=True, u=.3 * abs(x) % 1)
    m.tube((x, haut, z), (x, haut + .05, z), r + .015, 5, "galva", r2=.02, lu=.3, lv=.05)
    if bras:
        m.barre((x, haut - .06, z), (x, haut + .36, z - .34), .035, .05, "acier", "gdhb", lv=.06)
    if pied:
        m.tube((x, -.02, z), (x, .11, z), .24, 5, "terre", r2=.06, lu=1, lv=.2, tour=.4 * x)


def filet(m, x0, x1, bosse, coupe=2, trou=False):
    """Grillage tendu : attaché aux poteaux et aux deux fils, il fait un léger ventre au milieu ; vu des deux côtés."""
    m.genre = FIL
    xs = np.linspace(x0, x1, coupe + 1)
    for i in range(coupe):
        w = lambda k: math.sin(math.pi * k / coupe)  # noqa: E731
        lig = [(HAUT, 0), (1.5, 1), (.02, .7)]
        for j in range(2):
            (ya, a), (yb, b) = lig[j], lig[j + 1]
            l = xs[i + 1] - xs[i]
            abime = trou and i == coupe - 1 and j == 1
            p = [(xs[i], ya, bosse * a * w(i)), (xs[i], yb, bosse * b * w(i)), (xs[i + 1], yb, bosse * b * w(i + 1)), (xs[i + 1], ya, bosse * a * w(i + 1))]
            m.nappe(*p, "grillage_trou" if abime else "grillage", 0, 0 if abime else j * 1.5, lu=2, lv=1.5, dos=True) if l <= 2.01 else m.nappe(*p, "grillage", 0, j * 1.5, lu=l, lv=1.5, dos=True)
    m.genre = PLEIN


def panneau(t, v):
    m, L = Modele(t, 3.2), LONG[v]
    poteau(m)
    filet(m, .0, L, {"a": .07, "b": -.10, "c": .05, "d": .09}[v], 2, v == "b")
    m.barre((0, HAUT, 0), (L, HAUT, 0), .045, .045, "galva", "gdhb", u=.4, lv=.06)
    # deux rangs de barbelé entre les bavolets, un peu détendus
    m.genre, m.nue = DECOUPE, True
    c = {"a": .03, "b": .07, "c": .04, "d": .06}[v]
    for i in range(2):
        a, b = L * i / 2, L * (i + 1) / 2
        d = [(a, c * (i == 1)), (b, c * (i == 0))]
        m.nappe(*((x, y - s, z) for x, s, y, z in ((d[0][0], d[0][1], HAUT + .46, -.34), (d[0][0], d[0][1], HAUT + .20, -.13), (d[1][0], d[1][1], HAUT + .20, -.13), (d[1][0], d[1][1], HAUT + .46, -.34))),
                "barbele", 0, 0, lu=2, lv=.25, dos=True)
    # l'herbe pousse au pied
    for x0, x1, z, u in {"a": ((.3, 1.3, .07, 0), (2.7, 3.7, -.08, .3)), "b": ((.1, .9, -.07, .2), (1.2, 2.0, .09, .6)), "c": ((1.5, 2.5, .07, .4), (3.1, 3.9, -.07, 0)), "d": ((.4, 1.4, -.08, .5), (3.4, 4.4, .07, 0))}[v]:
        m.nappe((x0, .46, z), (x0, -.02, z), (x1, -.02, z), (x1, .46, z), "herbe", u, .02, lv=.48, dos=True)
    m.genre = PLEIN
    if v == "c":                                                         # écriteau, accroché au fil du milieu
        m.nappe((2.55, 1.98, -.05), (2.55, 1.50, -.05), (1.95, 1.50, -.05), (1.95, 1.98, -.05), "panneau_danger", 0, 0, .5, .4)
        m.nappe((1.95, 1.98, -.045), (1.95, 1.50, -.045), (2.55, 1.50, -.045), (2.55, 1.98, -.045), "acier", 0, 0, 1, .25)
    if v == "d":                                                         # bas renforcé de deux planches, un étai
        m.barre((2.25, .30, .07), (4.9, .36, .07), .04, .24, "planche", "gdh", lv=.25)
        m.barre((1.55, .0, .40), (1.60, 1.85, .06), .09, .05, "planche", "gdhb", haut=(1, 0, 0), lv=.1)
    m.nue = False
    return m.f


def angle(t):
    """Poteau d'angle et de fin : plus gros, deux jambes de force."""
    m = Modele(t, 3.2)
    poteau(m, r=.07, bras=False)
    for d in ((1, 0), (0, 1)):
        m.barre((d[0] * .05, 1.9, d[1] * .05), (d[0] * 1.35, .0, d[1] * 1.35), .05, .05, "galva", "gdhb", lv=.08)
    return m.f


def _vantail(m, s):
    """Battant de 1,92 de large, gonds en x 0, vers l'est ; s = 1 : le gauche, 2 : le droit (même dessin, retourné)."""
    L, b, h = 1.90, .10, 2.92
    for a, c in (((.04, b, 0), (.04, h, 0)), ((L, b, 0), (L, h, 0))):
        m.tube(a, c, .038, 4, "galva", long=True)
    for y in (b + .02, 1.42, h - .02):
        m.barre((.04, y, 0), (L, y, 0), .05, .05, "galva", "gdhb", lv=.07)
    m.barre((.07, b + .05, 0), (L - .03, 1.38, 0), .035, .035, "galva", "gdhb", lv=.05)
    m.genre = FIL
    for y0, y1, v in ((1.42, h, 0), (b, 1.42, 1.5)):
        m.nappe((.04, y1, 0), (.04, y0, 0), (L, y0, 0), (L, y1, 0), "grillage", 0, v, lu=1.86, lv=1.5, dos=True)
    m.genre = PLEIN
    for y in (.5, 2.4):
        m.barre((-.06, y, 0), (.07, y, 0), .07, .09, "acier", "gdhb", lv=.1)
    if s == 1:                                                           # écriteau, cadenas et chaîne
        m.nue = True
        m.nappe((1.25, 2.28, -.05), (1.25, 1.80, -.05), (.65, 1.80, -.05), (.65, 2.28, -.05), "panneau_danger", 0, 0, .5, .4)
        m.nappe((.65, 2.28, -.045), (.65, 1.80, -.045), (1.25, 1.80, -.045), (1.25, 2.28, -.045), "acier", 0, 0, 1, .25)
        m.nue = False
        m.boite((1.78, 1.22, -.09), (1.98, 1.36, .09), "acier", "nseohb", lv=.14)
    else:
        m.barre((1.78, 1.52, .05), (1.78, 1.08, .05), .04, .04, "acier", "gdhb", haut=(1, 0, 0), lv=.06)


def portail(t, ouvert):
    """Deux vantaux entre deux poteaux à 4 blocs ; ouverts, ils se rangent vers l'intérieur (sud)."""
    m = Modele(t, 3.2)
    for x in (0, 4):
        poteau(m, x, 3.3, r=.085, bras=False)
    n0 = len(m.f)
    _vantail(m, 1)
    m.bouger(n0, rot("y", -94 if ouvert else 0), (.10, 0, 0))
    n0 = len(m.f)
    _vantail(m, 2)
    m.bouger(n0, rot("y", 180))
    m.bouger(n0, rot("y", 97 if ouvert else 0), (3.90, 0, 0))
    return m.f


def loin(t, L, fin=True):
    """Le même de loin : un seul voile de gros fils, un poteau en croix."""
    m = Modele(t, 9)
    m.genre = FIL
    m.nappe((0, 3.46, 0), (0, 0, 0), (L, 0, 0), (L, 3.46, 0), "grillage_loin", 0, 0, 2, 1.5, dos=True)
    m.genre = PLEIN
    m.nue = True
    m.nappe((-.05, 3.3, .0), (-.05, 0, 0), (.05, 0, 0), (.05, 3.3, 0), "galva", 0, 0, 1.9, .1, dos=True)
    if fin:
        m.nappe((0, 3.3, -.05), (0, 0, -.05), (0, 0, .05), (0, 3.3, .05), "galva", 0, 0, 1.9, .1, dos=True)
    m.nue = False
    return m.f


def horizon(t, L):
    return loin(t, L, False)


def pieces(t, eclairer, decouper):
    """{nom: [près, loin, horizon]} ; lumière cuite au milieu d'un tour (les voisins comptent peu) ; cases : voir cases()."""
    p = {"grillage_" + v: [panneau(t, v), loin(t, l), horizon(t, l)] for v, l in LONG.items()}
    p["grillage_angle"] = [angle(t), [], []]
    p["portail_ferme"] = [portail(t, 0), loin(t, 4), horizon(t, 4)]
    p["portail_ouvert"] = [portail(t, 1), [], []]
    for v in p.values():
        for l in v:
            for f in l:
                f.p += (.5, 0, .5)                                       # le poteau au milieu de sa case
            eclairer(l, l)
        for l, marge in zip(v, (1.25, 4, 4)):
            decouper(l, set(), set(), marge)
    return p


def cases(nom):
    """{case: forme} d'une pièce."""
    o = {}
    if nom in ("grillage_angle",):
        return {(0, y, 0): "poteau" for y in range(3)}
    if nom == "portail_ouvert":
        for y in range(3):
            o[(0, y, 0)] = o[(4, y, 0)] = "poteau"
            for z in (1, 2):
                o[(0, y, z)], o[(4, y, z)] = "grille_z", "grille_z"
        return o
    L = 4 if nom == "portail_ferme" else LONG[nom[-1]]
    for x in range(L + (nom == "portail_ferme")):
        for y in range(4 if nom != "portail_ferme" else 3):
            o[(x, y, 0)] = "grille_x" if y < 3 else "barbele_x"
    return o


def tour(ouvert=False):
    """Le tour du terrain de 31 x 31 : [(pièce, x, z, quarts de tour)] ; ligne de clôture sur x 0 et 30, z 0 et 29, portail au milieu du sud."""
    def suite(x, z, q, l):
        out = []
        for v in l:
            out.append(("grillage_" + v, x, z, q))
            dx, dz = ((1, 0), (0, 1), (-1, 0), (0, -1))[q]
            x, z = x + dx * LONG[v], z + dz * LONG[v]
        return out, (x, z)
    o = []
    for x, z, q, l, fin in ((0, 0, 0, "abdcabd", (30, 0)), (30, 0, 1, "cadbacb", (30, 29)), (30, 29, 2, "bda", (17, 29)), (13, 29, 2, "cda", (0, 29)), (0, 29, 3, "bcadbca", (0, 0))):
        s, f = suite(x, z, q, l)
        assert f == fin, (f, fin)
        o += s
    o += [("grillage_angle", 0, 0, 0), ("grillage_angle", 30, 0, 1), ("grillage_angle", 30, 29, 2), ("grillage_angle", 0, 29, 3)]
    return o + [("portail_ouvert" if ouvert else "portail_ferme", 17, 29, 2)]
