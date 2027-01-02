"""Les quatre clôtures et leurs portails : bois, grillage, tôle, béton. Une pièce va d'un poteau au suivant ; repère : le poteau est au milieu de la case (0, 0, 0), la clôture
part vers l'est, dehors est au nord, dedans au sud.

Panneaux de 4 blocs (a, b, c) et de 5 (d) : a et d tout simples, b et c portent un détail ; le tour n'en met que deux par côté. Portails : 4 blocs de passage entre deux poteaux,
deux vantaux rangés vers l'intérieur une fois ouverts."""
import math

import batiment as B
from formes3d import DECOUPE, FIL, PLEIN, Modele, rot

LONG = {"a": 4, "b": 4, "c": 4, "d": 5}
# hauteur : cases pleines d'un panneau ; barbelé : une case de plus au-dessus
SORTES = {"bois": dict(pre="bois_", haut=3, fil=False, fiche="cloture_bois.json", nom="contour_bois"), "grillage": dict(pre="", haut=3, fil=True, fiche="cloture.json", nom="contour_grillage"),
          "tole": dict(pre="tole_", haut=4, fil=False, fiche="cloture_tole.json", nom="contour_tole"), "beton": dict(pre="beton_", haut=4, fil=True, fiche="cloture_beton.json", nom="contour_beton")}


def noms(s):
    """(début du nom des panneaux, angle, portail fermé, portail ouvert)"""
    p = SORTES[s]["pre"]
    return ("grillage_" if s == "grillage" else p, "grillage_angle" if s == "grillage" else p + "angle", p + "portail_ferme", p + "portail_ouvert")


def _mince(m, p, tex, u=0.0, v=0.0, lu=None, lv=None, **k):
    """Une seule épaisseur, vue des deux côtés ; p : x0, x1, y0, y1, z."""
    x0, x1, y0, y1, z = p
    return m.nappe((x0, y1, z), (x0, y0, z), (x1, y0, z), (x1, y1, z), tex, u, v, lu, lv, dos=True, **k)


def _poteau(m, x, haut, r, tex="galva", cotes=4, tete=True):
    m.tube((x, 0, 0), (x, haut, 0), r, cotes, tex, long=1.95, tour=math.pi / 4, dessus=(tex, 0, 0, .1) if tete else None)


def _barbele(m, L, rangs, creux=.05):
    """rangs : (y, z) de chaque fil ; il pend un peu au milieu."""
    m.genre, m.nue = DECOUPE, True
    for k, (y, z) in enumerate(rangs):
        for i in range(2):
            a, b = L * i / 2, L * (i + 1) / 2
            ya, yb = y - creux * (i == 1), y - creux * (i == 0)
            m.nappe((a, ya + .05, z), (a, ya - .05, z), (b, yb - .05, z), (b, yb + .05, z), "barbele", 0, 0, lu=2, lv=.125, dos=True)
    m.genre, m.nue = PLEIN, False


def _ecriteau(m, x, y, z):
    """Posé dehors (au nord), un peu devant la clôture."""
    m.nue = True
    m.nappe((x + .6, y + .48, z), (x + .6, y, z), (x, y, z), (x, y + .48, z), "panneau_danger", 0, 0, .5, .4)
    m.nappe((x, y + .48, z + .005), (x, y, z + .005), (x + .6, y, z + .005), (x + .6, y + .48, z + .005), "acier", 0, 0, 1, .25)
    m.nue = False


# ------------------------------------------------------------------------------------------------ panneaux
def p_grillage(m, L, v):
    _poteau(m, 0, 3.10, .055)
    m.barre((0, 3.04, 0), (0, 3.46, -.34), .05, .05, "acier", "gd", lv=.06)
    m.genre, bosse = FIL, {"a": .07, "b": -.09, "c": .05, "d": .09}[v]
    for i in range(2):                                                   # une seule épaisseur, un léger ventre au milieu
        a, b, za, zb = L * i / 2, L * (i + 1) / 2, bosse * (i == 1), bosse * (i == 0)
        if v == "b" and i == 1:
            m.nappe((a, 3, za), (a, 1.5, za), (b, 1.5, zb), (b, 3, zb), "grillage", 0, 0, lu=2, lv=1.5, dos=True)
            m.nappe((a, 1.5, za), (a, 0, za), (b, 0, zb), (b, 1.5, zb), "grillage_trou", 0, 0, lu=2, lv=1.5, dos=True)
        else:
            m.nappe((a, 3, za), (a, 0, za), (b, 0, zb), (b, 3, zb), "grillage", 0, 0, lu=2, lv=3, dos=True)
    m.genre = PLEIN
    m.barre((0, 3.0, 0), (L, 3.0, 0), .05, .05, "galva", "gdh", lu=4, lv=.06)
    _barbele(m, L, ((3.20, -.14), (3.43, -.32)), .05)
    if v == "c":
        _ecriteau(m, 1.95, 1.50, -.06)


def p_bois(m, L, v):
    m.genre = DECOUPE
    _mince(m, (0, L, 0, 3, -.02), "palissade", 0, 0, lu=4, miroir=v in "bd")
    m.genre = PLEIN
    for y in (.55, 2.35):
        m.barre((0, y, .05), (L, y, .05), .10, .15, "planche", "dh", v=.03, lv=.15, lu=4)
    for x in (0, L / 2):
        B.poteau(m, x - .09, x + .09, .0, .18, 0, 2.9 if x else 3.15, "planche", "oseh")
    if v == "b":                                                         # une tôle rapportée, deux planches clouées en travers
        m.nue = True
        m.nappe((3.3, 1.55, -.05), (3.35, .55, -.05), (2.0, .50, -.05), (1.95, 1.50, -.05), "rustine")
        m.nue = False
    if v == "c":
        _ecriteau(m, 1.55, 1.45, -.05)


def p_tole(m, L, v):
    n = 2
    for i in range(n):                                                   # de grandes tôles posées de dos et de face, hauteurs inégales
        a, b = L * i / n, L * (i + 1) / n
        z, h = (-.06, 3.95) if (i + "abcd".index(v)) % 2 else (-.02, 3.78)
        _mince(m, (a - .08 * (i > 0), b, 0, h, z), "tole_mur", 0, 0, lu=2, lv=4)
    for f in m.f:                                                        # leurs coins se touchent : mesurer la lumière plus au milieu
        f.recul = .35
    for y in (1.0, 3.0):
        m.barre((0, y, .07), (L, y, .07), .10, .16, "acier", "dh", lu=4, lv=.2)
    B.poteau(m, -.12, .12, -.13, .15, 0, 4.15, "acier", n=2)
    m.barre((0, 2.7, .15), (0, 0, .95), .12, .12, "acier", "gdh", haut=(1, 0, 0), lu=1.9, lv=.2)
    m.nue = True
    if v == "b":
        m.nappe((3.25, 2.55, -.09), (3.35, 1.35, -.09), (1.85, 1.25, -.09), (1.75, 2.45, -.09), "contreplaque", lu=1, lv=.75)
    if v == "c":
        _ecriteau(m, 1.6, 1.55, -.10)
    m.nue = False


def p_beton(m, L, v):
    P = ((4.2, .13), (.62, .19), (.28, .48), (0, .48))                   # profil dehors : mur, glacis, pied
    a, b = 0, L
    for (y1, z1), (y0, z0) in zip(P[:-1], P[1:]):
        for s in (-1, 1):
            q = ((b, y1, -z1), (b, y0, -z0), (a, y0, -z0), (a, y1, -z1)) if s < 0 else ((a, y1, z1), (a, y0, z0), (b, y0, z0), (b, y1, z1))
            if y1 > 4:
                m.nappe(*q, "beton", 0, 0, lu=4, lv=2, ny=2, miroir=v in "bd")
            else:
                m.nappe(*q, "beton", 0, .05 if y0 else .45, lu=2, lv=.4, nx=2)
    m.nappe((a, 4.2, -.13), (a, 4.2, .13), (b, 4.2, .13), (b, 4.2, -.13), "beton", 0, .1, lu=2, lv=.2, nx=2)
    m.barre((.3, 4.15, .0), (.3, 4.72, -.30), .05, .05, "acier", "gd", lv=.06)
    _barbele(m, L, ((4.36, -.10), (4.66, -.27)), .05)
    if v == "c":
        _ecriteau(m, 1.6, 1.75, -.20)
    if v == "b":
        m.nue, m.genre = True, DECOUPE
        m.nappe((2.95, 2.35, -.175), (2.95, 1.35, -.185), (1.85, 1.35, -.185), (1.85, 2.35, -.175), "eclat", lu=.75, lv=.75)
        m.nue, m.genre = False, PLEIN


PANNEAU = {"grillage": p_grillage, "bois": p_bois, "tole": p_tole, "beton": p_beton}


def panneau(t, s, v):
    m = Modele(t, 3.2)
    PANNEAU[s](m, LONG[v], v)
    return m.f


def angle(t, s):
    """Poteau de coin et de fin."""
    m = Modele(t, 3.2)
    if s == "grillage":
        _poteau(m, 0, 3.15, .075)
        for d in ((1, 0), (0, 1)):
            m.barre((d[0] * .05, 1.9, d[1] * .05), (d[0] * 1.25, .0, d[1] * 1.25), .05, .05, "galva", "gdh", lv=.08)
    elif s == "bois":
        B.poteau(m, -.13, .13, -.13, .13, 0, 3.2, "planche", "onseh")
    elif s == "tole":
        B.poteau(m, -.16, .16, -.16, .16, 0, 4.2, "acier", "onseh", 2)
    else:
        m.boite((-.48, 0, -.48), (.48, .5, .48), "beton", "onseh", u=.4, v=.4)
        m.boite((-.24, .5, -.24), (.24, 4.35, .24), "beton", "onseh", u=.1)
    return m.f


# ------------------------------------------------------------------------------------------------ portails
def _vantail(m, s, droite):
    """Battant de 1,9 de large, gonds en x 0, vers l'est."""
    L, b = 1.90, .10
    if s == "grillage":
        h = 2.92
        for x in (.04, L):
            m.tube((x, b, 0), (x, h, 0), .04, 4, "galva", long=1.95)
        for y in (b + .02, h - .02):
            m.barre((.04, y, 0), (L, y, 0), .05, .05, "galva", "gdhb", lv=.07)
        m.barre((.07, b + .05, 0), (L - .03, h - .05, 0), .04, .04, "galva", "gdh", lv=.05)
        m.genre = FIL
        _mince(m, (.04, L, b, h, 0), "grillage", 0, 0, lu=1.86, lv=2.9)
        m.genre = PLEIN
    elif s == "bois":
        h = 2.95
        m.genre = DECOUPE
        _mince(m, (.02, L + .05, .05, h, 0), "palissade", 0 if droite else .6, 0, lu=1.9, lv=3)
        m.genre = PLEIN
        for y in (.45, 2.30):
            for z in (-.05, .05):
                m.barre((.02, y, z), (L, y, z), .07, .17, "planche", "dh" if z > 0 else "gh", v=.03, lv=.17)
        m.barre((.10, .53, .05), (L - .1, 2.22, .05), .07, .15, "planche", "dhb", lv=.15)
    elif s == "tole":
        h = 3.70
        _mince(m, (.04, L + .045, b, h, 0), "tole_mur", 0, 0, lu=1.86, lv=4)
        for x in (.06, L - .04):
            B.poteau(m, x - .05, x + .05, -.05, .05, b, h, "acier", n=2)
        for y in (b + .05, 1.9, h - .05):
            m.barre((.06, y, 0), (L - .04, y, 0), .11, .12, "acier", "gdh", lu=1.9, lv=.2)
        m.barre((.1, .2, .04), (L - .1, 1.85, .04), .08, .10, "acier", "dhb", lu=1.9, lv=.2)
    else:
        h = 3.90
        m.boite((.02, b, -.07), (L + .03, h, .07), "blindage", "ns", lu=2, lv=3.8)
        m.nappe((.02, h, -.07), (.02, h, .07), (L + .03, h, .07), (L + .03, h, -.07), "acier", lu=1.9, lv=.14)
        for x in (.02, L + .03):
            B.montant(m, *(((x, -.07), (x, .07)) if x < 1 else ((x, .07), (x, -.07))), b, h, "acier")
        for y in (.9, 2.0, 3.1):
            m.barre((.02, y, -.09), (L, y, -.09), .06, .16, "acier", "ghb", lu=1.9, lv=.2)
    for y in (.5, 2.4):                                                  # gonds
        m.barre((-.10, y, 0), (.07, y, 0), .09, .10, "acier", "gdh", lv=.1)


def portail(t, s, ouvert):
    m = Modele(t, 3.2)
    H = {"grillage": 3.3, "bois": 3.35, "tole": 4.25, "beton": 4.35}[s]
    for x in (0, 4):
        if s == "grillage":
            _poteau(m, x, H, .09)
        elif s == "beton":
            m.boite((x - .24, 0, -.24), (x + .24, H, .24), "beton", "onseh", u=.1, v=.3)
        else:
            B.poteau(m, x - .15, x + .15, -.15, .15, 0, H, "planche" if s == "bois" else "acier", "onseh", 2)
    r = {"grillage": .10, "bois": .15, "tole": .15, "beton": .24}[s]
    k = (2 - r) / 1.95                                                   # le vantail s'arrête au milieu du passage, quelle que soit l'épaisseur du poteau
    for c in (0, 1):
        n0 = len(m.f)
        _vantail(m, s, c)
        if c == 0 and s in ("grillage", "tole"):
            _ecriteau(m, .65, 1.80, -.09)
        if c == 0:                                                       # verrou
            m.boite((1.80, 1.22, -.13), (2.0, 1.40, .13), "acier", "nsohb", lv=.14)
        for f in m.f[n0:]:
            f.p[:, 0] *= k
            if f.tex in ("tole_mur", "palissade", "blindage"):           # ses coins touchent le cadre : mesurer la lumière plus au milieu
                f.recul = .35
        if c:
            m.bouger(n0, rot("y", 180))
        m.bouger(n0, rot("y", (-94, 97)[c] if ouvert else 0), (4 - r if c else r, 0, 0))
    return m.f


# ------------------------------------------------------------------------------------------------ de loin
def loin(t, s, L, fin=True):
    """Une seule épaisseur ; fin : le poteau en plus."""
    m = Modele(t, 9)
    m.genre = {"grillage": FIL, "bois": DECOUPE}.get(s, PLEIN)
    if s == "grillage":
        _mince(m, (0, L, 0, 3.46, 0), "grillage_loin", 0, 0, 2, 1.5)
    elif s == "bois":
        _mince(m, (0, L, 0, 3, 0), "palissade", 0, 0, 2, 3)
    elif s == "tole":
        _mince(m, (0, L, 0, 3.9, 0), "tole_mur", 0, 0, 2, 2)
    else:
        for z, k in ((-.2, 1), (.2, -1)):
            q = ((L, 4.2, z), (L, 0, z), (0, 0, z), (0, 4.2, z))
            m.nappe(*(q if k > 0 else q[::-1]), "beton", 0, 0, 2, 2)
        if fin:
            m.nappe((0, 4.2, -.2), (0, 4.2, .2), (L, 4.2, .2), (L, 4.2, -.2), "beton", 0, 0, 2, .2)
    m.genre, m.nue = PLEIN, True
    if fin and s != "beton":
        w = .05 if s == "grillage" else .12
        _mince(m, (-w, w, 0, {"grillage": 3.3, "bois": 3.1, "tole": 4.15}[s], -.07), "galva" if s == "grillage" else "sombre", 0, 0, .1, .1)
    m.nue = False
    return m.f


def pieces(t, eclairer, decouper):
    """{nom: [près, loin, horizon]} ; lumière cuite au milieu d'un tour (les voisins comptent peu) ; cases : voir cases()."""
    p = {}
    for s in SORTES:
        pan, coin, ferme, ouvert = noms(s)
        for v, l in LONG.items():
            p[pan + v] = [panneau(t, s, v), loin(t, s, l), loin(t, s, l, False)]
        p[coin] = [angle(t, s), [], []]
        p[ferme] = [portail(t, s, 0), loin(t, s, 4), loin(t, s, 4, False)]
        p[ouvert] = [portail(t, s, 1), [], []]
    for v in p.values():
        for l in v:
            for f in l:
                f.p += (.5, 0, .5)                                       # le poteau au milieu de sa case
            eclairer(l, l)
        for l, marge in zip(v, (1.25, 4, 4)):
            decouper(l, set(), set(), marge)
    return p


def cases(s, nom):
    """{case: forme} d'une pièce."""
    pan, coin, ferme, ouvert = noms(s)
    H, o = SORTES[s]["haut"], {}
    if nom == coin:
        return {(0, y, 0): "poteau" for y in range(H)}
    if nom == ouvert:
        for y in range(H):
            o[(0, y, 0)] = o[(4, y, 0)] = "poteau"
            for z in (1, 2):
                o[(0, y, z)], o[(4, y, z)] = "grille_z", "grille_z"
        return o
    L = 5 if nom == ferme else LONG[nom[-1]]
    for x in range(L):
        for y in range(H + (SORTES[s]["fil"] and nom != ferme)):
            o[(x, y, 0)] = "barbele_x" if y == H else "socle_x" if s == "beton" and y == 0 and nom != ferme else "grille_x"
    return o


def tour(ouvert=False, s="grillage"):
    """Le tour du terrain de 31 x 31 : [(pièce, x, z, quarts de tour)] ; ligne de clôture sur x 0 et 30, z 0 et 29, portail au milieu du sud. Deux détails par côté."""
    pan, coin, f, ou = noms(s)

    def suite(x, z, q, l):
        out = []
        for v in l:
            out.append((pan + v, x, z, q))
            dx, dz = ((1, 0), (0, 1), (-1, 0), (0, -1))[q]
            x, z = x + dx * LONG[v], z + dz * LONG[v]
        return out, (x, z)
    o = []
    for x, z, q, l, fin in ((0, 0, 0, "adbadca", (30, 0)), (30, 0, 1, "abaadac", (30, 29)), (30, 29, 2, "cda", (17, 29)), (13, 29, 2, "adb", (0, 29)), (0, 29, 3, "acadaba", (0, 0))):
        r, e = suite(x, z, q, l)
        assert e == fin, (e, fin)
        o += r
    o += [(coin, 0, 0, 0), (coin, 30, 0, 1), (coin, 30, 29, 2), (coin, 0, 29, 3)]
    return o + [(ou if ouvert else f, 17, 29, 2)]


def fiches(p):
    """{sorte: ce que lira le jeu}"""
    import cases3d as K
    out = {}
    for s, d in SORTES.items():
        pan, coin, f, o = noms(s)
        l = [pan + v for v in LONG] + [coin, f, o]
        c = {n: cases(s, n) for n in l}
        formes = sorted({q for v in c.values() for q in v.values()} | {"grille_z"} | ({"barbele_z"} if d["fil"] else set()) | ({"socle_z"} if s == "beton" else set()))
        out[s] = {"nom": d["nom"], "modele": "crac:bases3d.bin", "repere": "coin nord-ouest du terrain de 31 x 31 ; une pièce tourne autour du milieu de sa première case, dehors au nord quand quarts = 0",
                  "poses": [list(q) for q in tour(s=s)], "portail": {"pos": [17, 0, 29], "quarts": 2, "taille": [5, d["haut"]], "pieces": [f, o]},
                  "collisions": {"formes": {q: K.boites(q) for q in formes}, "pieces": {n: {"%d,%d,%d" % q: w for q, w in v.items()} for n, v in c.items()}}}
    return out
