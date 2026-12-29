"""Aides de l'industrie et de la zone irradiée : plans en lettres (un caractère = un bloc), ronds, sphères, tuyaux, passerelles, halls, toits.

Plan : espace = dehors ; # mur extérieur ; o fenêtre (allège, 2 de vitre) ; O baie de 3 ; P baie jusqu'au sol ; h fenêtre haute (1) ; H bandeau de 2 en haut ; D porte d'entrée ; B porte vitrée ;
G grande porte ouverte ; + cloison ; | cloison carrelée ; d porte intérieure ; e porte de service (métal) ; & porte de sanitaires ; _ passage de 3 de haut ; * ouvert jusqu'au plafond ; i cloison vitrée ;
% poteau ; . sol ; s trémie (ni plancher ni meuble) ; , sol laissé tel quel ; toute autre lettre : meuble de la légende « nom@hauteur>face + autre ; a|b : au hasard »
(l: conteneur, = bloc brut, sinon prop heraliz_decors)."""
import math
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
for _p in (str(ICI), str(ICI.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import heapq  # noqa: E402
import numpy as np  # noqa: E402
from numba import njit  # noqa: E402

import blocs as B  # noqa: E402
from blocs import avec, NOMS  # noqa: E402,F401
from registre import batiment  # noqa: E402,F401
from volume import CONT, DROITE, GAUCHE, OPP, VEC, Volume, cellule  # noqa: E402,F401
from diagonales import cable, croix, poutre, relier, treillis  # noqa: E402,F401   pièces en pente lisses
import _degats as _DG  # noqa: E402
import enceinte as ENC  # noqa: E402
from _degats import enlever, lierre, verdure  # noqa: E402,F401


def _gris(f):
    """Dégâts à gravats gris : les matières du désert (sable, brique crue), prévues pour les murs blancs du sud, ne viennent pas dans nos bâtiments."""
    def g(*a, **k):
        m = _DG.matieres_gravats
        _DG.matieres_gravats = getattr(_DG, "_gravats_desert", m)
        try:
            return f(*a, **k)
        finally:
            _DG.matieres_gravats = m
    g.__doc__ = f.__doc__
    return g


tas, trou_toit, mur_ouvert, toit_effondre, plancher_effondre, incendie = (_gris(getattr(_DG, n)) for n in ("tas", "trou_toit", "mur_ouvert", "toit_effondre", "plancher_effondre", "incendie"))

HOR = ("north", "east", "south", "west")


def ou(*noms):
    """Premier bloc de la liste qui existe (blocs demandés mais pas encore livrés : le remplaçant suit)."""
    for n in noms:
        if B.decouper(n)[0] in B.DEFS:
            return n
    return noms[-1]


TREILLIS, TREILLIS_ROUGE = "d:treillis_acier", "d:treillis_rouge"         # charpente ajourée, 6 faces
GROS_JAUNE, GROS_GRIS, DORE = "d:gros_tuyau_jaune", "d:gros_tuyau_gris", "d:panneau_dore"
MAT_ROUGE = "rouge" if "heraliz_decors:poutre_pente_rouge" in B.DEFS else "rouille"      # pièces en pente assorties au treillis rouge
MAT_BLANC = "blanc" if "heraliz_decors:poutre_pente_blanc" in B.DEFS else "beton"


def croisillon(v, x, y, z, face, n, mat="acier"):
    """Deux barres lisses croisées sur n x n cases, coin du bas en (x, y, z), étendues vers `face` (toutes les matières de poutre, contrairement à croix)."""
    dx, dz = VEC[face]
    poutre(v, x, y, z, face, "1x1", n, mat, (False, False))
    poutre(v, x + dx * (n - 1), y, z + dz * (n - 1), OPP[face], "1x1", n, mat, (False, False))


def jante(v, cx, cy, z, a, b, c, quoi=None, mat="acier"):
    """Cercle à 16 pans lisse, dans le plan est-ouest, autour du coin (cx, cy) ; rayon a + 3b + c (a : demi-longueur des pans droits, b : pans doux et raides, c : pans à 45 degrés)."""
    q = quoi or treillis
    R = a + 3 * b + c
    droit = (lambda *a_: poutre(*a_, (False, False))) if q is poutre else q
    for i in range(-a, a):                                            # pans droits au ras du bord de la case : ils continuent les pentes sans décrochage
        for y in (cy + R, cy - R):
            droit(v, cx + i, y, z, "east", "plate_bas", 1, mat)
        for x in (cx + R, cx - R):
            droit(v, x, cy + i, z, "east", "droite_bord", 1, mat)
    h, k = a + 2 * b, a + 2 * b + c
    q(v, cx + h - 1, cy + R - b, z, "west", "1x2", 2 * b, mat), q(v, cx - h, cy + R - b, z, "east", "1x2", 2 * b, mat)
    q(v, cx + k - 1, cy + R - b - c, z, "west", "1x1", c, mat), q(v, cx - k, cy + R - b - c, z, "east", "1x1", c, mat)
    q(v, cx + R - 1, cy + a, z, "west", "2x1", 2 * b, mat), q(v, cx - R, cy + a, z, "east", "2x1", 2 * b, mat)
    q(v, cx + a, cy - R, z, "east", "1x2", 2 * b, mat), q(v, cx - a - 1, cy - R, z, "west", "1x2", 2 * b, mat)
    q(v, cx + h, cy - R + b, z, "east", "1x1", c, mat), q(v, cx - h - 1, cy - R + b, z, "west", "1x1", c, mat)
    q(v, cx + k, cy - h, z, "east", "2x1", 2 * b, mat), q(v, cx - k - 1, cy - h, z, "west", "2x1", 2 * b, mat)


_C = dict(vitre="glass_pane", porte="spruce_door", porte_int="d:porte_atelier", porte_ser="acacia_door", dedans="gray_wool", cloison="gray_wool", carrele="quartz_bricks", sol="d:beton_piste",
          plafond="light_gray_concrete", garde="d:garde_corps", poteau="d:beton_banche", bas="d:beton_banche", cadre="smooth_stone", dalle="smooth_stone_slab", corniche="d:beton_banche_escalier")
PAL = {
    # bureaux et locaux d'usine : béton banché et enduit gris clair
    "usine": dict(_C, mur="light_gray_concrete", use="light_gray_wool"),
    # brique rouge-brun et béton
    "brique": dict(_C, mur="gray_terracotta", use="light_blue_terracotta", bas="d:beton_banche", cadre="smooth_stone"),
    # brique blanche
    "blanche": dict(_C, mur="white_terracotta", use="lime_concrete", bas="d:beton_banche", cadre="smooth_stone"),
    # bardage gris-vert sur soubassement de béton
    "bardage": dict(_C, mur="prismarine_bricks", use="pink_wool", bas="d:beton_banche", cadre="polished_deepslate", dalle="polished_deepslate_slab"),
    # tôle ondulée grise
    "tole": dict(_C, mur="pink_wool", use="d:conteneur_paroi_gris[facing=north]", bas="d:beton_banche", cadre="polished_deepslate", dalle="polished_deepslate_slab"),
    # béton blindé
    "blinde": dict(_C, mur="d:beton_banche", use="light_gray_concrete", bas="polished_deepslate", cadre="polished_deepslate", dalle="polished_deepslate_slab"),
    # panneaux préfabriqués clairs (années 70)
    "panneaux": dict(_C, mur="d:enduit_blanc_use", use="light_gray_concrete", bas="d:beton_banche", cadre="light_gray_concrete", dalle="smooth_stone_slab", dedans="d:enduit_blanc", cloison="d:enduit_blanc",
                     porte_int="d:porte_motel", porte="acacia_door"),
}
EXT = set("#oOPhHDBG")
DUR = EXT | set("+|dei%&")
TABLES = ("table", "bureau", "pupitre", "comptoir", "paillasse", "caisse_super", "console", "poste_securite", "etabli")
ASSIS = ("chaise", "tabouret", "siege")


# ------------------------------------------------------------------------------------------------ ronds
def rond(cx, cz, r):
    """Cases (x, z) d'un disque de rayon r (centre au milieu d'un bloc ou entre deux blocs)."""
    q = int(math.ceil(r + 1))
    lim = (r + 0.35) ** 2
    return {(x, z) for x in range(int(math.floor(cx)) - q, int(math.ceil(cx)) + q + 1) for z in range(int(math.floor(cz)) - q, int(math.ceil(cz)) + q + 1)
            if (x - cx) ** 2 + (z - cz) ** 2 <= lim}


def couronne(s, ep=1):
    """Bord d'un ensemble de cases, épaisseur ep (sans trou en ligne droite)."""
    out, m = set(), set(s)
    for _ in range(ep):
        b = {(x, z) for x, z in m if any((x + dx, z + dz) not in m for dx, dz in VEC.values())}
        out |= b
        m -= b
    return out


def cylindre(v, cx, cz, r, y0, y1, e, ep=1, vide=None):
    """Paroi ronde de y0 à y1 ; ep 0 : plein ; vide : ce qu'on met dedans (« air »)."""
    s = rond(cx, cz, r)
    c = s if ep == 0 else couronne(s, ep)
    for x, z in s:
        for y in range(y0, y1 + 1):
            if (x, z) in c:
                v.pose(x, y, z, e)
            elif vide:
                v.pose(x, y, z, vide)
    return s


def disque(v, cx, cz, r, y, e, r0=None):
    """Disque plein, ou anneau si r0 (rayon du trou)."""
    s = rond(cx, cz, r) - (rond(cx, cz, r0) if r0 is not None else set())
    for x, z in s:
        v.pose(x, y, z, e)
    return s


def calotte(v, cx, cz, r, y, fleche, plein, dalle, dessous=None):
    """Toit bombé d'une cuve : hauteur de 0 au bord à `fleche` au milieu, par demi-blocs (dalle, dalle haute ou bloc)."""
    haut = {}
    for x, z in rond(cx, cz, r):
        d = min(1.0, math.hypot(x - cx, z - cz) / (r + 0.35))
        k = int(round(2 * fleche * (1 - d * d)))
        haut[x, z] = k
        yy, demi = y + k // 2, k % 2
        v.pose(x, yy, z, plein if demi else avec(dalle, type="bottom")) if demi or k == 0 else v.pose(x, yy, z, avec(dalle, type="bottom"))
        for q in range(y, yy):
            if dessous or q >= yy - 1:
                v.pose(x, q, z, plein if q == yy - 1 and not dessous else dessous or plein)
    return haut


def sphere(v, cx, cy, cz, r, e, vide=None, ep=1):
    """Sphère creuse (coque d'un bloc)."""
    R = int(math.ceil(r + 1))
    lim = (r + 0.35) ** 2
    S = {(x, y, z) for x in range(int(cx) - R, int(cx) + R + 2) for y in range(int(cy) - R, int(cy) + R + 2) for z in range(int(cz) - R, int(cz) + R + 2)
         if (x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2 <= lim}
    for x, y, z in S:
        if any((x + a, y + b, z + c) not in S for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
            v.pose(x, y, z, e)
        elif vide:
            v.pose(x, y, z, vide)
    return S


def tour_de(s):
    """Chemin de cases qui se touchent par un côté, juste autour d'un ensemble rond : liste ordonnée (sens des aiguilles d'une montre, départ au nord)."""
    cx = sum(x for x, _ in s) / len(s)
    cz = sum(z for _, z in s) / len(s)
    bord = {(x + dx, z + dz) for x, z in s for dx in (-1, 0, 1) for dz in (-1, 0, 1)} - set(s)
    d = {c: [q for q in ((c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)) if q in bord] for c in bord}
    dep = min(bord, key=lambda c: (c[1], abs(c[0] - cx)))
    out, vu, c, prec = [dep], {dep}, dep, None
    while True:
        l = [q for q in d[c] if q not in vu]
        if not l:
            break
        if prec is None:
            l = [max(l, key=lambda q: q[0])]
        n = l[0] if len(l) == 1 else min(l, key=lambda q: abs(math.hypot(q[0] - cx, q[1] - cz) - math.hypot(c[0] - cx, c[1] - cz)))
        out.append(n)
        vu.add(n)
        prec, c = c, n
    return out


# ------------------------------------------------------------------------------------------------ garde-corps, passerelles, échelles, escaliers
def garde(v, cases, y, sauf=(), bloc="d:garde_corps"):
    """Garde-corps autour d'un ensemble de cases de plancher : il est dans la case d'à côté, collé au bord (la passerelle reste libre). y : plancher."""
    cases, sauf, m = set(cases), set(sauf), {}
    for x, z in cases:
        for f, (dx, dz) in VEC.items():
            q = (x + dx, z + dz)
            if q in cases or q in sauf or (x, z, f) in sauf or not v.dedans(q[0], y + 1, q[1]):
                continue
            n = v.nom_de(q[0], y + 1, q[1])
            if v.libre(q[0], y + 1, q[1]):
                m.setdefault(q, set()).add(OPP[f])
            elif "garde_corps" in n:
                m.setdefault(q, {k for k, w in B.decouper(n)[1].items() if w == "true"}).add(OPP[f])
    for (x, z), c in m.items():
        v.pose(x, y + 1, z, avec(bloc, **{k: k in c for k in HOR}))


def plancher(v, cases, y, e="d:tole_larmee", garde_=True, sauf=(), dessous=None):
    """Passerelle : sol et garde-corps."""
    for x, z in cases:
        v.pose(x, y, z, e)
    if garde_:
        garde(v, cases, y, sauf)
    return set(cases)


def rect(x0, z0, x1, z1):
    return {(x, z) for x in range(min(x0, x1), max(x0, x1) + 1) for z in range(min(z0, z1), max(z0, z1) + 1)}


def echelle(v, x, z, y0, y1, face, bloc="d:echelle_jaune", dos=None):
    """Échelle de y0 à y1 ; face : côté où l'on se tient. dos : matière à poser derrière s'il n'y a rien."""
    dx, dz = VEC[OPP[face]]
    for y in range(y0, y1 + 1):
        if dos and v.libre(x + dx, y, z + dz):
            v.pose(x + dx, y, z + dz, dos)
        v.pose(x, y, z, avec(bloc, facing=face))


def escalier_droit(v, x, y, z, face, n, bloc="d:tole_larmee_escalier", largeur=1, garde_=True, dessous=None, cotes=(True, True)):
    """Volée droite à l'air libre qui monte vers `face` : première marche en (x, y, z) ; rampes des deux côtés (dans les cases voisines)."""
    dx, dz = VEC[face]
    rx, rz = VEC[DROITE[face]]
    for i in range(n):
        for k in range(largeur):
            a, c = x + dx * i + rx * k, z + dz * i + rz * k
            for q in range(1, 4):
                if v.dedans(a, y + i + q, c) and v.lire(a, y + i + q, c) > 1:
                    v.pose(a, y + i + q, c, "air")
            v.pose(a, y + i, c, avec(bloc, facing=face, half="bottom"))
            if dessous:
                for q in range(y, y + i):
                    v.pose(a, q, c, dessous)
        if garde_:
            for k, f, ok in ((-1, DROITE[face], cotes[0]), (largeur, GAUCHE[face], cotes[1])):
                a, c = x + dx * i + rx * k, z + dz * i + rz * k
                if ok and v.dedans(a, y + i + 1, c) and v.libre(a, y + i + 1, c):
                    v.pose(a, y + i + 1, c, avec("d:garde_corps", **{h: h == f for h in HOR}))
                    if v.libre(a, y + i, c) and i > 0:
                        v.pose(a, y + i, c, avec("d:garde_corps", **{h: h == f for h in HOR}))


def cage(v, x, y, z, h, sens="north", large=1, bloc="d:beton_banche_escalier", palier="d:beton_piste", trou=0, entree=1, milieu=1):
    """Escalier à deux volées. (x, z) : case avant gauche en regardant vers `sens`, au départ (palier d'entrée de `entree` cases). h : d'un plancher au suivant. Volée A à droite,
    B à gauche en revenant. Emprise : (2 x large + trou) sur (entree + nA + milieu). Renvoie (nA, nB, longueur).
    Cage de 5 cases de profondeur : entree=1 pour h=5, entree=2 pour h=4 (mêmes paliers empilés) ; les 3 cases du fond sont des « s » à l'étage. Cage de 4 : h=4, entree=1."""
    f, r = VEC[sens], VEC[DROITE[sens]]
    nA = (h + 1) // 2
    nB = h - nA
    X = lambda i, k: (x + r[0] * i + f[0] * k, z + r[1] * i + f[1] * k)  # noqa: E731

    def libre(a, b, c0, c1):
        for c in range(c0, c1 + 1):
            if v.dedans(a, c, b):
                v.pose(a, c, b, "air")
    L = 2 * large + trou
    for j in range(nA):
        for i in range(large + trou, L):
            a, b = X(i, entree + j)
            libre(a, b, y + 2 + j, y + 4 + j)
            v.pose(a, y + 1 + j, b, avec(bloc, facing=sens, half="bottom"))
            for q in range(y + 1, y + 1 + j):
                v.pose(a, q, b, palier)
    for k in range(entree + nA, entree + nA + milieu):
        for i in range(L):
            a, b = X(i, k)
            libre(a, b, y + nA + 1, y + nA + 3)
            v.pose(a, y + nA, b, palier)
    for j in range(nB):
        for i in range(large):
            a, b = X(i, entree + nA - 1 - j)
            libre(a, b, y + nA + 2 + j, y + nA + 4 + j)
            v.pose(a, y + nA + 1 + j, b, avec(bloc, facing=OPP[sens], half="bottom"))
    return nA, nB, entree + nA + milieu


# ------------------------------------------------------------------------------------------------ tuyaux
def ligne(p, q):
    """Cases d'un point à l'autre, un axe après l'autre (x, puis z, puis y)."""
    (x, y, z), (a, b, c) = p, q
    out = [(x, y, z)]
    for ax, (d, f) in enumerate(((x, a), (z, c), (y, b))):
        s = 1 if f > d else -1
        for k in range(d + s, f + s, s) if f != d else ():
            P = list(out[-1])
            P[(0, 2, 1)[ax]] = k
            out.append(tuple(P))
    return out


def tuyau(v, points, e="d:conduit", forcer=False):
    """Tuyau qui passe par des points (x, y, z) ; les conduits se raccordent tout seuls. Ne casse rien de posé (sauf forcer)."""
    out = []
    for p, q in zip(points, points[1:]):
        for c in ligne(p, q):
            if out and c == out[-1]:
                continue
            out.append(c)
    for i, (x, y, z) in enumerate(out):
        if not v.dedans(x, y, z) or (not forcer and not v.libre(x, y, z)):
            continue
        if e == "u:tuyau":
            a, b = out[max(0, i - 1)], out[min(len(out) - 1, i + 1)]
            ax = "x" if a[0] != b[0] else "z" if a[2] != b[2] else "y"
            coude = sum(a[k] != b[k] for k in range(3)) > 1
            v.pose(x, y, z, "d:carlingue_grise" if coude else "u:tuyau[axis=%s]" % ax)
        else:
            v.pose(x, y, z, e)
    return out


def gros_tuyau(v, p, q, e, r=1):
    """Gros tuyau plein (section en croix pour r = 1, 3 x 3 sans les coins) le long d'un axe."""
    ax = next((k for k in range(3) if p[k] != q[k]), 0)
    s = [(a, b) for a in range(-r, r + 1) for b in range(-r, r + 1) if a * a + b * b <= r * r + 0.4]
    for t in range(min(p[ax], q[ax]), max(p[ax], q[ax]) + 1):
        for a, b in s:
            c = list(p)
            c[ax] = t
            o = [k for k in range(3) if k != ax]
            c[o[0]] += a
            c[o[1]] += b
            if v.dedans(*c):
                v.pose(*c, e)


# ------------------------------------------------------------------------------------------------ objets du plan
def _nom(e):
    if e[0] == "=":
        return "bloc", e[1:]
    if e.startswith("l:"):
        return "loot", e[2:]
    return "prop", "heraliz_decors:" + e.split(":")[-1]


def _case(e):
    """'nom@1>east' -> (genre, nom, hauteur, face ou None)"""
    e = e.strip()
    f, h = None, 0
    if ">" in e:
        e, f = e.split(">")
        f = {"n": "north", "s": "south", "e": "east", "o": "west"}.get(f, f)
    if "@" in e:
        e, h = e.split("@")
    g, n = _nom(e.strip())
    return g, n, int(h), f


def empreinte(g, n):
    if g == "loot":
        if n not in CONT:
            import difflib
            raise B.BlocInconnu("conteneur inconnu : %s ; proches : %s" % (n, ", ".join(difflib.get_close_matches(n, CONT, 6, 0.4))))
        return sorted({(c[0], c[2]) for c in CONT[n]["cellules"]})
    if g == "prop":
        t = (B.PREVUS.get(n) or {}).get("taille") or [1, 1, 1]
        return [(i, -k) for k in range(t[2]) for i in range(t[0])]
    return [(0, 0)]


class Bat:
    """Un bâtiment posé dans le volume v ; le coin haut gauche des plans est en (ox, oz). double : façade d'un bloc ajoutée autour du plan (fenêtres en retrait)."""

    def __init__(self, v, pal, ox=2, oz=2, **k):
        self.v, self.ox, self.oz, self.alea = v, ox, oz, v.alea
        self.P = dict(PAL[pal] if isinstance(pal, str) else pal)
        self.P.update(k)
        self.niv = []

    # ------------------------------------------------------------------ étages
    def etage(self, texte, y, h=4, leg=None, sol=None, dedans=None, cloison=None, plafond=None, mur=None, soub=0, bande=None, linteau=None, retrait=True, double=True, casse=0.06,
              planches=0.02, sols=(), entrees=True, vitre=None, appui=True):
        """y : plancher ; h : hauteur libre ; plafond : matière posée en y + h + 1 ; soub : hauteur du soubassement (matière « bas ») ;
        sols : [(x0, z0, x1, z1, sol, mur intérieur ou None)] en cases du plan."""
        v, P, ox, oz = self.v, self.P, self.ox, self.oz
        g = [l for l in texte.strip("\n").split("\n")]
        W = max(map(len, g))
        g = [l.ljust(W) for l in g]
        sol, dedans, cloison, mur = sol or P["sol"], dedans or P["dedans"], cloison or P["cloison"], mur or P["mur"]
        linteau, vitre = linteau or P["cadre"], vitre or P["vitre"]

        def ton(m, k):
            """Matière d'un mur intérieur à la hauteur k : « bas/haut » = peinture en deux tons (bas sur P["hbas"] blocs)."""
            return m if "/" not in m else m.split("/")[0 if k <= P.get("hbas", 1) else 1]
        D = len(g)
        car = lambda x, z: g[z][x] if 0 <= z < D and 0 <= x < W else " "  # noqa: E731
        N = dict(g=g, y=y, h=h, car=car, coque={}, coins=[], W=W, D=D, double=double)
        bord = {}
        for z in range(D):
            for x in range(W):
                if g[z][x] == " ":
                    continue
                for n, (dx, dz) in VEC.items():
                    if car(x + dx, z + dz) == " ":
                        bord.setdefault((x + dx, z + dz), []).append((n, g[z][x], (x, z)))
        if double:
            N["coque"] = bord
            N["coins"] = sorted({(x + dx, z + dz) for z in range(D) for x in range(W) if g[z][x] != " " for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1))
                                 if car(x + dx, z + dz) == " " and (x + dx, z + dz) not in bord})
        else:
            c = {}
            for q, l in bord.items():
                for n, k, (a, b) in l:
                    c.setdefault((a, b), []).append((n, k, (a, b)))
            N["coque"] = c
            N["coins"] = []
        S = {}
        for r in sols:
            for z in range(r[1], r[3] + 1):
                for x in range(r[0], r[2] + 1):
                    S[x, z] = r
        for z in range(D):
            for x in range(W):
                c = g[z][x]
                if c in " ,":
                    continue
                X, Z = ox + x, oz + z
                r = S.get((x, z))
                v.pose(X, y, Z, "air" if c == "s" else r[4] if r and r[4] else sol)
                for k in range(1, h + 1):
                    v.pose(X, y + k, Z, "air")
                if plafond:
                    v.pose(X, y + h + 1, Z, plafond)
        peau = (list(N["coque"].items()) + [(c, []) for c in N["coins"]]) if double else []
        for (x, z), l in peau:
            for k in range(0, h + 1):
                v.pose(ox + x, y + k, oz + z, P["bas"] if k <= soub and soub else (bande if k == 0 and bande else mur))
            if plafond:
                v.pose(ox + x, y + h + 1, oz + z, bande or mur)
        for z in range(D):
            for x in range(W):
                c = g[z][x]
                if c in EXT or c in "+|dei_%&":
                    m = None
                    for dx, dz in list(VEC.values()) + [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
                        r = S.get((x + dx, z + dz))
                        if r and len(r) > 5 and r[5] and car(x + dx, z + dz) not in DUR | {" "} and r[0] <= x + dx <= r[2]:
                            m = r[5]
                            break
                    for k in range(1, h + 1):
                        if c in EXT:
                            e = ton(m or dedans, k) if double else (P["bas"] if k <= soub else mur)
                        else:
                            e = P["poteau"] if c == "%" else P["carrele"] if c == "|" else (S.get((x, z)) or (0,) * 6)[5] if (x, z) in S and len(S[x, z]) > 5 and S[x, z][5] and c in "+" else cloison
                            e = ton(e, k)
                        v.pose(ox + x, y + k, oz + z, e)
        for (x, z), l in N["coque"].items():
            if double and len(l) != 1:
                continue
            n, c, (a, b) = l[0]
            if c not in "oOPhHDBG":
                continue
            Sx, I = (ox + x, oz + z), (ox + a, oz + b)
            bas_, haut = {"o": (2, 3), "O": (1, 3), "P": (1, min(4, h)), "h": (h, h), "H": (h - 1, h), "D": (1, 3), "B": (1, 3), "G": (1, min(4, h))}[c]
            haut = min(haut, h)
            for k in range(bas_, haut + 1):
                v.pose(Sx[0], y + k, Sx[1], "" if c in "oOPhH" and y + k > 0 and double else "air")        # niche de fenêtre : c'est dehors
                v.pose(I[0], y + k, I[1], "air")
            if double and haut < h:
                v.pose(Sx[0], y + haut + 1, Sx[1], linteau)
            if double and c in "ohHO" and appui and bas_ - 1 > soub:
                v.pose(Sx[0], y + bas_ - 1, Sx[1], linteau)
            ou = I if retrait else Sx
            if c in "oOPhH":
                for k in range(bas_, haut + 1):
                    if self.alea.random() > casse:
                        v.pose(ou[0], y + k, ou[1], vitre)
                if double and self.alea.random() < planches and c in "oO" and retrait:
                    v.pose(Sx[0], y + bas_, Sx[1], "d:barricade[facing=%s]" % n)
        self._portes(N, g, car, y, h, entrees)
        if leg:
            mauvais = sorted(set(leg) & (DUR | set(" .,s_*")))
            if mauvais:
                raise ValueError("lettres réservées dans la légende : %s" % " ".join(mauvais))
            self._meubler(N, g, car, y, leg)
        self.niv.append(N)
        return N

    def _portes(self, N, g, car, y, h, entrees):
        v, P, ox, oz = self.v, self.P, self.ox, self.oz
        vus = set()
        for z in range(N["D"]):
            for x in range(N["W"]):
                c = g[z][x]
                if c not in "DBdeiG_*&" or (x, z) in vus:
                    continue
                horiz = car(x - 1, z) in DUR | {c, "_"} and car(x + 1, z) in DUR | {c, "_"} or c in "DBG" and (car(x, z + 1) == " " or car(x, z - 1) == " ")
                dx, dz = (1, 0) if horiz else (0, 1)
                run = [(x, z)]
                while car(run[-1][0] + dx, run[-1][1] + dz) == c:
                    run.append((run[-1][0] + dx, run[-1][1] + dz))
                vus.update(run)
                if c in "_*":
                    for a, b in run:
                        for k in range(1, (min(3, h) if c == "_" else h) + 1):
                            v.pose(ox + a, y + k, oz + b, "air")
                    continue
                if c == "i":
                    for a, b in run:
                        for k in range(2, min(3, h) + 1):
                            v.pose(ox + a, y + k, oz + b, P["vitre"])
                    continue
                if horiz:
                    face = "south" if car(x, z + 1) == " " or (c in "de&" and car(x, z - 1) not in DUR and car(x, z - 1) != " ") else "north"
                else:
                    face = "east" if car(x + 1, z) == " " or (c in "de&" and car(x - 1, z) not in DUR and car(x - 1, z) != " ") else "west"
                n = VEC[face]
                if c == "G":
                    if entrees and y == 0:
                        a, b = run[len(run) // 2]
                        d = 2 if N["double"] else 1
                        v.entree(ox + a + d * n[0], oz + b + d * n[1], face, y + 1, principale=not v.notes.get("entrees"))
                    continue
                bloc = P["porte"] if c == "D" else "birch_door" if c == "B" else P["porte_ser"] if c == "e" else "d:porte_sanitaires" if c == "&" else P["porte_int"]
                for i, (a, b) in enumerate(run):
                    pas = (dx, dz) == VEC[DROITE[face]]
                    charn = "left"
                    if len(run) >= 2:
                        q = i if pas else len(run) - 1 - i
                        charn = "left" if q % 2 == 0 else "right"
                    for k in (1, 2):
                        v.pose(ox + a, y + k, oz + b, "air")
                    v.porte(ox + a, y + 1, oz + b, bloc, face, charn, c in "de&" and self.alea.random() < 0.3)
                    if c in "DB" and h >= 3:
                        v.pose(ox + a, y + 3, oz + b, P["vitre"])
                    if c in "DB" and y == 0 and entrees:
                        d = 2 if N["double"] else 1
                        v.entree(ox + a + d * n[0], oz + b + d * n[1], face, y + 1, principale=i == 0 and not v.notes.get("entrees"))

    # ------------------------------------------------------------------ meubles
    def _meubler(self, N, g, car, y, leg):
        v, ox, oz = self.v, self.ox, self.oz
        par = {}
        for z in range(N["D"]):
            for x in range(N["W"]):
                c = g[z][x]
                if c in leg:
                    par.setdefault(c, []).append((x, z))
                elif c not in " .,s_*" and c not in DUR:
                    v.avis.append("plan : lettre inconnue « %s » en %d,%d (y %d)" % (c, x, z, y))
        tables = {(x, z) for c, l in par.items() if any(t in leg[c] for t in TABLES) and "chaise" not in leg[c].split("+")[0] for x, z in l}
        sieges = {(x, z) for c, l in par.items() if any(t in leg[c] for t in ASSIS) and "siege" not in leg[c] for x, z in l}
        for c in sorted(par, key=lambda k: any(t in leg[k] for t in ASSIS)):
            reste = set(par[c])
            for p in par[c]:
                if p not in reste:
                    continue
                ch = leg[c].split("|") if "|" in leg[c] else [leg[c]]
                txt = ch[int(self.alea.integers(len(ch)))].strip()
                if txt in ("", "-"):
                    reste.discard(p)
                    continue
                specs = [_case(e) for e in txt.split(" + ")]
                gen, nom, hh, face = specs[0]
                emp = empreinte(gen, nom)
                assis = any(t in nom for t in ASSIS) and "renvers" not in nom
                table = any(t in nom for t in ("bureau", "pupitre", "paillasse", "console")) and "chaise" not in nom
                mieux = None
                for f in ((face,) if face else HOR[2:] + HOR[:2]):
                    for o in emp:
                        d = cellule((o[0], 0, o[1]), f)
                        a = (p[0] - d[0], p[1] - d[2])
                        cel = [(a[0] + cellule((q[0], 0, q[1]), f)[0], a[1] + cellule((q[0], 0, q[1]), f)[2]) for q in emp]
                        if not all(q in reste for q in cel):
                            continue
                        n = 0.0
                        av, ar = VEC[f], VEC[OPP[f]]
                        for q in cel:
                            r = (q[0] + ar[0], q[1] + ar[1])
                            if r not in cel:
                                n += 2.0 / len(cel) ** 0.5 if car(*r) in DUR and car(*r) not in "de&" else 0
                            r = (q[0] + av[0], q[1] + av[1])
                            if r not in cel:
                                k = car(*r)
                                n += -4 if k in DUR and k not in "de&" else 1 if k in ".,s" or k in "de_*&" else 0.1
                                if assis and r in tables:
                                    n += 6
                                if table and r in sieges:
                                    n += 5
                            for s in (VEC[DROITE[f]], VEC[GAUCHE[f]]):
                                r = (q[0] + s[0], q[1] + s[1])
                                if r not in cel and car(*r) in "de_DB":
                                    n -= 0.3
                        if mieux is None or n > mieux[0] + 1e-6:
                            mieux = (n, f, a, cel)
                if mieux is None:
                    v.avis.append("plan : « %s » (%s) ne tient pas en %s, y %d" % (c, nom, p, y))
                    reste.discard(p)
                    continue
                _, f, a, cel = mieux
                reste -= set(cel)
                for gen, nom, hh, face in specs:
                    mettre(v, ox + a[0], y + 1 + hh, oz + a[1], gen, nom, face or f)

    def tremie(self, N, sauf=(), y=None):
        """Garde-corps autour des trémies « s » (dans la case vide, côté plancher) ; sauf : cases du plan où l'escalier arrive."""
        g, car, y = N["g"], N["car"], N["y"] if y is None else y
        for z in range(N["D"]):
            for x in range(N["W"]):
                if g[z][x] != "s" or (x, z) in sauf:
                    continue
                c = {f for f, (dx, dz) in VEC.items() if car(x + dx, z + dz) not in DUR | {"s", " "}}
                q = (self.ox + x, y + 1, self.oz + z)
                if c and self.v.libre(*q):
                    self.v.pose(*q, avec("d:garde_corps", **{k: k in c for k in HOR}))

    # ------------------------------------------------------------------ façade
    def anneau(self, N):
        """Cases tout autour de la coque : [(X, Z, normale)] ; les coins ont une des deux normales."""
        pleins = set(N["coque"]) | set(N["coins"]) | {(x, z) for z in range(N["D"]) for x in range(N["W"]) if N["g"][z][x] != " "}
        r = {}
        for x, z in pleins:
            for n, (dx, dz) in VEC.items():
                q = (x + dx, z + dz)
                if q not in pleins:
                    r.setdefault(q, n)
        for x, z in pleins:
            for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                q = (x + dx, z + dz)
                if q not in pleins and q not in r:
                    r[q] = "south" if dz > 0 else "north"
        return [(self.ox + x, self.oz + z, n) for (x, z), n in r.items()]

    def coque(self, N):
        return [(self.ox + x, self.oz + z, l[0][0], l[0][1]) for (x, z), l in N["coque"].items()] + [(self.ox + x, self.oz + z, None, "a") for x, z in N["coins"]]

    def corniche(self, N, y, bloc=None, dessus=None):
        for X, Z, n in self.anneau(N):
            if self.v.dedans(X, y, Z) and self.v.libre(X, y, Z):
                self.v.pose(X, y, Z, avec(bloc or self.P["corniche"], facing=OPP[n], half="top"))
            if dessus and self.v.dedans(X, y + 1, Z) and self.v.libre(X, y + 1, Z):
                self.v.pose(X, y + 1, Z, avec(dessus, type="bottom"))

    def bandeau(self, N, y, dalle=None, type="top", faces=None):
        for X, Z, n in self.anneau(N):
            if (faces is None or n in faces) and self.v.dedans(X, y, Z) and self.v.libre(X, y, Z):
                self.v.pose(X, y, Z, avec(dalle or self.P["dalle"], type=type))

    def coins(self, N, y0, y1, bloc):
        """Angles de la façade dans une autre matière."""
        for x, z in N["coins"]:
            for y in range(y0, y1 + 1):
                self.v.pose(self.ox + x, y, self.oz + z, bloc)

    def pilastres(self, N, y0, y1, pas=5, bloc=None, dec=0, faces=None, saillie=True):
        """Poteaux en saillie d'un bloc devant la façade, tous les `pas` blocs (jamais devant une ouverture)."""
        for (x, z), l in N["coque"].items():
            for n, c, _ in l:
                if c != "#" or (faces and n not in faces):
                    continue
                t = x if n in ("north", "south") else z
                if (t - dec) % pas:
                    continue
                dx, dz = VEC[n] if saillie else (0, 0)
                for y in range(y0, y1 + 1):
                    q = (self.ox + x + dx, y, self.oz + z + dz)
                    if self.v.dedans(*q):
                        self.v.pose(*q, bloc or self.P["cadre"])

    # ------------------------------------------------------------------ toits
    def emprise(self, N, coque=True):
        s = {(self.ox + x, self.oz + z) for z in range(N["D"]) for x in range(N["W"]) if N["g"][z][x] != " "}
        if coque and N["double"]:
            s |= {(self.ox + x, self.oz + z) for x, z in list(N["coque"]) + N["coins"]}
        return s

    def terrasse(self, N, y, sol="gravel", acrotere=1, cap=None, mur=None, corniche=False, sauf=()):
        """Toit plat : gravier, acrotère coiffé d'une dalle."""
        v = self.v
        tout = self.emprise(N)
        bord = couronne(tout)
        for X, Z in tout:
            if (X, Z) in sauf:
                continue
            v.pose(X, y, Z, sol if (X, Z) not in bord else (mur or self.P["mur"]))
            if (X, Z) in bord:
                for k in range(1, acrotere + 1):
                    v.pose(X, y + k, Z, mur or self.P["mur"])
                if cap is not False:
                    v.pose(X, y + acrotere + 1, Z, avec(cap or self.P["dalle"], type="bottom"))
        if corniche:
            self.corniche(N, y)

    # ------------------------------------------------------------------ finitions
    def user(self, y0, y1, part=0.08, ancien=None, neuf=None):
        v = self.v
        v.usure(0, y0, 0, v.l - 1, y1, v.p - 1, ancien or self.P["mur"], neuf or self.P["use"], part)

    def fondations(self, N, prof=3, bloc=None):
        """Descend les murs extérieurs sous le sol."""
        v = self.v
        tout = self.emprise(N)
        bord = couronne(tout)
        for X, Z in tout:
            for k in range(1, (prof if (X, Z) in bord else 1) + 1):
                if v.dedans(X, -k, Z) and v.lire(X, -k, Z) == 0:
                    v.pose(X, -k, Z, bloc or self.P["bas"] if (X, Z) in bord else "stone")

    def lampes(self, l, y, bloc="neon_plafonnier", face="north", eteintes=0.35):
        """Réglettes sous le plafond : l = [(x, z)] en cases du plan, y : hauteur de la case de la lampe. eteintes : part de lampes mortes ou décrochées."""
        for x, z in l:
            if not self.v.libre(self.ox + x, y, self.oz + z):
                continue
            if bloc == "neon_plafonnier":
                r = self.alea.random()
                self.v.meuble(self.ox + x, y, self.oz + z, bloc if r > eteintes else "neon_plafonnier_eteint" if r > eteintes * 0.3 else "neon_decroche", face)
            elif bloc.startswith(("d:", "c:", "u:")):
                self.v.pose(self.ox + x, y, self.oz + z, avec(bloc, facing=face) if "facing" in B.DEFS[B.decouper(bloc)[0]]["p"] else bloc)
            else:
                self.v.meuble(self.ox + x, y, self.oz + z, bloc, face)


# légende commune (une lettre = toujours le même meuble) ; chaque bâtiment la complète : dict(LEGENDE, x="…")
LEGENDE = {
    # bureau
    "b": "bureau_travail", "c": "chaise_bureau", "C": "chaise_bureau_renversee", "k": "classeur_metal", "K": "l:t1_classeur_metal", "y": "photocopieur", "p": "plante_morte|plante_renversee",
    "f": "fontaine_eau", "m": "l:t2_sacoche", "M": "table_metal", "a": "chaise_metal", "E": "etagere_archives", "Y": "etagere_archives_tombee", "x": "cartons_archives|cartons_eventres",
    "z": "papiers_au_sol", "R": "comptoir_accueil>s", "W": "bureau_renverse", "w": "tableau_blanc@1",
    # sanitaires, vestiaire
    "t": "toilettes|toilettes_sales", "l": "lavabo_colonne + miroir_mural@1", "L": "lavabo_sale", "U": "douche", "v": "casiers_ecole|casiers_ecole|casiers_ecole_ouverts", "V": "l:t1_vestiaire", "n": "siege_gare",
    # cuisine, réfectoire
    "I": "cuisine_evier", "F": "refrigerateur_ouvert", "q": "cuisine_plaques", "u": "cuisine_meuble_bas|cuisine_meuble_bas|cuisine_meuble_casse", "T": "table_cuisine", "j": "chaise_bois",
    "J": "chaise_bois_renversee", "g": "l:t1_distributeur_snacks",
    # atelier
    "{": "etagere_archives_penchee", "}": "etagere_archives_tombee", "(": "classeur_tombe", ")": "classeur_ouvert",
    "r": "l:t2_servante", "S": "l:t2_etabli", "N": "l:t1_etagere_garage", "X": "l:t3_extincteurs", "Q": "armoire_electrique",
}


CADRANS = ou("d:panneau_cadrans", "lodestone")
SYNOPTIQUE = ou("d:panneau_synoptique", "lime_wool")


class Toile:
    """Grille de lettres où l'on trace les murs et colle les pièces (chacune écrite dans son coin) ; .texte() donne le plan pour Bat.etage."""

    def __init__(s, l, p, fond="."):
        s.l, s.p, s.g = l, p, [[fond] * l for _ in range(p)]

    def mettre(s, x, z, c):
        if 0 <= x < s.l and 0 <= z < s.p:
            s.g[z][x] = c

    def mur(s, x0, z0, x1, z1, c="+"):
        for z in range(min(z0, z1), max(z0, z1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                s.mettre(x, z, c)
        return s

    def cadre(s, x0=0, z0=0, x1=None, z1=None, c="#"):
        x1, z1 = s.l - 1 if x1 is None else x1, s.p - 1 if z1 is None else z1
        return s.mur(x0, z0, x1, z0, c).mur(x0, z1, x1, z1, c).mur(x0, z0, x0, z1, c).mur(x1, z0, x1, z1, c)

    def colle(s, x, z, texte):
        """Colle un morceau de plan, son coin en (x, z) ; un espace laisse ce qui est dessous."""
        for j, l in enumerate(texte.strip("\n").split("\n")):
            for i, c in enumerate(l):
                if c != " ":
                    if not (0 <= x + i < s.l and 0 <= z + j < s.p):
                        raise ValueError("pièce hors du plan en %d,%d" % (x + i, z + j))
                    if s.g[z + j][x + i] in "#+|":
                        raise ValueError("la pièce passe sur un mur en %d,%d (« %s »)" % (x + i, z + j, l))
                    s.g[z + j][x + i] = c
        return s

    def met(s, c, *cases):
        """Portes, fenêtres… : la lettre c sur des cases (x, z), même sur un mur."""
        for x, z in cases:
            s.mettre(x, z, c)
        return s

    def texte(s):
        return "\n".join("".join(l) for l in s.g)


def mettre(v, x, y, z, gen, nom, face):
    if gen == "loot":
        return v.conteneur(x, y, z, nom, face)
    if gen == "prop":
        return v.meuble(x, y, z, nom, face)
    n, pr = B.decouper(nom)
    if "facing" in B.DEFS[n]["p"] and "facing" not in pr:
        nom = B.ecrire(n, dict(pr, facing=face))
    v.pose(x, y, z, nom)
    return True


def objet(v, x, y, z, txt, face="south"):
    """Un objet écrit comme dans la légende : « l:t2_servante », « bureau_metal », « =d:garde_corps »."""
    for e in txt.split(" + "):
        g, n, h, f = _case(e)
        mettre(v, x, y + h, z, g, n, f or face)


def tente(v, x, y, z, txt, face="south", rayon=2):
    """Comme objet, mais cherche la première place libre autour (et tourne l'objet) ; ne signale rien si ça ne tient nulle part."""
    faces = [face] + [f for f in HOR if f != face]
    for d in range(rayon + 1):
        for a in range(-d, d + 1):
            for b in range(-d, d + 1):
                if max(abs(a), abs(b)) != d:
                    continue
                for f in faces:
                    n, k = len(v.avis), len(v.loot)
                    if v.dedans(x + a, y, z + b) and v.lire(x + a, y, z + b) < 2 and v.lire(x + a, y - 1, z + b) > 1:
                        av = v.a.copy() if False else None
                        objet(v, x + a, y, z + b, txt, f)
                        if len(v.avis) == n:
                            return True
                        del v.avis[n:]
    return False


# ------------------------------------------------------------------------------------------------ toits de halls
def toit_doux(v, x0, z0, x1, z1, y, dalle, plein, axe="x", debord=1, pignon=None, bord=None, trous=None, comble="air"):
    """Deux pans de pente un demi-bloc par bloc. x0..z1 : contour hors tout des murs ; y : rangée posée juste au-dessus du mur ; axe : sens du faîtage. Renvoie la hauteur du faîte.
    comble : ce qu'on met sous le toit (« air » si la pièce est ouverte jusqu'au toit, "" s'il y a un plafond : comble perdu)."""
    a0, a1, b0, b1 = (z0, z1, x0, x1) if axe == "x" else (x0, x1, z0, z1)
    top = y
    for a in range(a0 - debord, a1 + debord + 1):
        h = min(a - a0, a1 - a)
        yy, t = y + (h >> 1), "top" if h & 1 else "bottom"
        top = max(top, yy)
        for b in range(b0 - debord, b1 + debord + 1):
            X, Z = (b, a) if axe == "x" else (a, b)
            if not v.dedans(X, yy, Z) or (trous and trous(X, Z)):
                continue
            ded = a0 <= a <= a1 and b0 <= b <= b1
            if ded and b in (b0, b1) and pignon:
                for q in range(y, yy):
                    v.pose(X, q, Z, pignon)
                v.pose(X, yy, Z, plein if t == "top" else avec(dalle, type=t))
            else:
                if ded:
                    for q in range(y, yy) if comble else ():
                        if v.lire(X, q, Z) == 0:
                            v.pose(X, q, Z, comble)
                v.pose(X, yy, Z, avec(bord or dalle, type=t) if b in (b0 - debord, b1 + debord) else avec(dalle, type=t))
    return top


def sheds(v, x0, z0, x1, z1, y, n, haut, plein, dalle, vitre="glass_pane", mur=None, vers="north"):
    """Toit en dents de scie (usine) : n travées, verrière verticale de `haut` blocs tournée vers `vers` (nord ou sud), pente qui redescend derrière."""
    P = z1 - z0 + 1
    for k in range(n):
        a, b = z0 + P * k // n, z0 + P * (k + 1) // n - 1
        L = b - a + 1
        for i in range(L):
            z = a + i if vers == "north" else b - i
            demi = int(round(2 * haut * (1 - i / max(1, L - 1))))
            yy, t = y + demi // 2, demi % 2
            for x in range(x0, x1 + 1):
                cote = x in (x0, x1)
                if i == 0:
                    for q in range(y, y + haut):
                        v.pose(x, q, z, (mur or plein) if cote or (x - x0) % 6 == 0 else vitre)
                    v.pose(x, y + haut, z, plein)
                    continue
                for q in range(y, yy):
                    v.pose(x, q, z, (mur or plein) if cote else "air")
                v.pose(x, yy, z, plein if t else avec(dalle, type="bottom"))


def ferme(v, axe, c, b0, b1, y, e="d:panneau_polaire_gris_mur", poteaux=None):
    """Poutre de charpente droite entre deux murs, à la hauteur y (axe : sens de la poutre)."""
    for b in range(b0, b1 + 1):
        q = (b, y, c) if axe == "x" else (c, y, b)
        if v.dedans(*q) and v.libre(*q):
            v.pose(*q, e)


# ------------------------------------------------------------------------------------------------ petites scènes
def gravats(v, cases, y, part=0.5, gros=0.25, alea=None):
    """Gravats au sol sur des cases libres."""
    r = alea or v.alea
    for x, z in cases:
        if v.dedans(x, y, z) and v.libre(x, y, z) and v.lire(x, y - 1, z) > 1 and r.random() < part:
            v.pose(x, y, z, "d:gravats[taille=%s]" % ("grand" if r.random() < gros else "moyen" if r.random() < 0.5 else "petit"))


def bruit(v, P, L, pas):
    """Bosses douces de `pas` blocs, valeurs de -1 à 1, taille (P, L)."""
    from scipy import ndimage as nd
    g = nd.zoom(v.alea.random((P // pas + 4, L // pas + 4)) * 2 - 1, pas, order=3)
    a, b = int(v.alea.integers(pas)), int(v.alea.integers(pas))
    return np.clip(g[a:a + P, b:b + L], -1, 1)


def gravats_rudes(v, W, haut=4.5, sol=lambda x, z: 1, bloc="d:beton_banche", fin=("gravel", "cobblestone"), rudesse=.9, semis=.10):
    """Mur ou coque tombé en morceaux : relief irrégulier en demi-blocs, les gros morceaux dépassent, les débris fins restent dans les creux.
    W : {(x, z): 0 à 1}, où c'est tombé ; sol(x, z) : première case libre avant. Renvoie {(x, z): première case libre après}."""
    from scipy import ndimage as nd
    r, (P, L) = v.alea, v.a.shape[1:]
    A, G = np.zeros((P, L)), np.zeros((P, L))
    for x, z in W:
        A[z, x] = W[x, z]
    for z in range(P):
        for x in range(L):
            G[z, x] = sol(x, z)
    p = np.minimum(1, A * 3)
    grain = nd.gaussian_filter(r.standard_normal((P, L)), .55) * 1.7                                                # morceaux de deux ou trois blocs, jamais une case sur deux
    R = haut * A * (1 + .45 * bruit(v, P, L, 10)) + p * (1.0 * bruit(v, P, L, 6) + rudesse * grain)
    S = np.where(A > 0, G + np.maximum(0, R), G)
    for _ in range(40):                                                                                             # pas de piquet : jamais plus d'un bloc et demi au-dessus du voisin le plus bas
        M = np.pad(S, 1, mode="edge")
        N = np.maximum(G, np.minimum(S, np.sort(np.stack([M[:-2, 1:-1], M[2:, 1:-1], M[1:-1, :-2], M[1:-1, 2:]]), axis=0)[1] + 1.0))
        if np.abs(N - S).max() < 1e-6:
            break
        S = N
    creux = nd.uniform_filter(S, 5) - S
    b = bloc if ":" in bloc else bloc
    out = {}
    for z, x in np.argwhere(S - G >= .4):
        z, x = int(z), int(x)
        e2, bas = int(round(S[z, x] * 2)), int(G[z, x])
        fond = creux[z, x] > .22 or S[z, x] - G[z, x] < .9
        e = fin[int(r.random() < .35)] if fond else b
        y = bas
        while y < e2 // 2:
            if v.lire(x, y, z) < 2:
                v.pose(x, y, z, e)
            y += 1
        if e2 % 2 and v.dedans(x, y, z) and v.lire(x, y, z) < 2:
            v.pose(x, y, z, "cobblestone_slab[type=bottom]" if fond else b + "_dalle[type=bottom]")
            y += 1
        elif v.dedans(x, y, z) and v.lire(x, y, z) < 2:
            t = r.random()
            if fond and t < semis * 2.2:
                v.pose(x, y, z, "d:gravats[taille=%s]" % ("petit", "moyen", "petit", "grand")[int(r.integers(4))])
            elif not fond and t < semis:                                                                            # arête cassée en biseau
                v.pose(x, y, z, b + "_escalier[facing=%s,half=bottom,shape=straight]" % HOR[int(r.integers(4))])
        out[x, z] = y
    return out


def pan_penche(v, x, y, z, face, l, h, incl, mat="d:beton_banche", fers=3):
    """Grand morceau de mur planté dans les gravats et penché vers `face` : l de demi-largeur, h de haut, incl en degrés (90 : debout). Un coin cassé, fers à béton tordus sur le bord."""
    r = v.alea
    (fx, fz), ci, si = VEC[face], math.cos(math.radians(incl)), math.sin(math.radians(incl))
    ax, az = -fz, fx                                                                                                # sens de la largeur
    pente, coin = (.35 + .4 * r.random()) * (1 if r.random() < .5 else -1), r.random() * 2
    haut = {}
    for i in range(-l, l + 1):
        lim = h - max(0, pente * i + coin) - (1 if abs(i) == l else 0) - (.8 if (i * 7 + x) % 3 == 0 else 0)
        b = -3.0
        while b <= lim:
            X, Y, Z = int(round(x + i * ax + b * ci * fx)), int(round(y + b * si)), int(round(z + i * az + b * ci * fz))
            if v.dedans(X, Y, Z) and v.lire(X, Y, Z) < 2:
                v.pose(X, Y, Z, mat)
                haut[i] = (X, Y, Z)
            b += .4
    q = sorted(haut)
    for k in range(fers):
        if q:
            X, Y, Z = haut[q[int((k + .5) * len(q) / fers)]]
            cable(v, X, Y + 1, Z, face if k % 2 else OPP[face], ("2x1", "1x1", "2x1")[k % 3], int(r.integers(1, 3)))


def lampadaire(v, x, z, face="south", y=1, h=4, allume=False):
    """Lampadaire d'usine : pied, mât, tête."""
    v.pose(x, y, z, "u:lampadaire_pied[facing=%s]" % face)
    for k in range(1, h):
        v.pose(x, y + k, z, "u:lampadaire_mat[facing=%s]" % face)
    v.pose(x, y + h, z, "u:lampadaire_tete%s[facing=%s]" % ("_allumee" if allume else "", face))


def fond(v, cases, prof=3, e="d:beton_banche", dessus=None):
    """Massif de béton sous des cases (dalle posée au ras du sol)."""
    b = couronne(cases)
    for x, z in cases:
        if dessus:
            v.pose(x, 0, z, dessus)
        for k in range(1, (prof if (x, z) in b else 1) + 1):
            if v.dedans(x, -k, z) and v.lire(x, -k, z) == 0:
                v.pose(x, -k, z, e)


def machines(v, x0, y0, z0, x1, y1, z1, sous=False):
    """Dessus de machines, dalles hautes… : personne n'y monte. L'air qui les couvre devient « rien » (le contrôle les compterait comme une pièce sans accès)."""
    v.controler(False)
    A, V = v.a, v.vu
    pl = np.array([i > 1 and bool(B.DEFS[B.base(i)]["plein"]) for i in range(len(NOMS))])
    for y in range(y0 if sous else max(1, y0), y1 + 1):               # sous : volume posé dans une gorge, rien au-dessus du sol à cette hauteur
        q = y + v.cave
        s = A[q, z0:z1 + 1, x0:x1 + 1]
        d = A[q - 1, z0:z1 + 1, x0:x1 + 1]
        s[(s == 1) & pl[d] & ~V[q, z0:z1 + 1, x0:x1 + 1]] = 0


_FOU = {}


def fouillables():
    """{prop: [préfixes permis]} d'après donnees/meubles_fouillables.json."""
    if not _FOU:
        import json
        f = ICI.parent / "donnees/meubles_fouillables.json"
        for k, (m, t) in (json.loads(f.read_text()).items() if f.exists() else ()):
            if k in CONT:
                _FOU.setdefault(m, []).append(t)
    return _FOU


def butin(v, niveaux=(2, 4), total=30, part=0.5, garder=(), ecart=2.5):
    """Règle le butin d'un bâtiment fini : la moitié environ dans des meubles posés (bureaux, étagères, classeurs… qui se fouillent), le reste dans nos conteneurs.
    Retire au hasard ce qui dépasse `total` (jamais dans la salle à carte ni les noms de `garder`)."""
    F, r = fouillables(), v.alea
    v.controler(False)
    vu = v.vu
    s = v.notes.get("salle", {}).get("boite")
    dedans = lambda x, y, z: bool(s) and s[0] <= x <= s[3] and s[1] <= y <= s[4] and s[2] <= z <= s[5]  # noqa: E731
    cand = []
    for i in np.unique(v.a):
        if i < 2:
            continue
        n, pr = B.decouper(NOMS[int(i)])
        m = n.split(":")[1]
        if not n.startswith("heraliz_decors:") or m not in F or pr.get("case", "0") != "0":
            continue
        for y, z, x in np.argwhere(v.a == i):
            q = vu[max(0, y - 1):y + 2, max(0, z - 1):z + 2, max(0, x - 1):x + 2]
            if q.any() and not dedans(int(x), int(y) - v.cave, int(z)):
                cand.append((int(x), int(y) - v.cave, int(z), m, pr.get("facing", "south")))
    cand = [cand[int(k)] for k in r.permutation(len(cand))]
    # d'abord les meubles qui font le lieu : étagères, classeurs, tout ce qui est renversé ou ouvert
    cand.sort(key=lambda c: 0 if any(k in c[3] for k in ("penche", "tombe", "renvers", "eventre", "ouvert", "etagere")) else 1)
    veut = min(len(cand), int(round(total * part)))
    libres = [l for l in v.loot if not dedans(*l[:3]) and l[3] not in garder]
    fixes = len(v.loot) - len(libres)
    trop = len(v.loot) - (total - veut)
    if trop > 0:
        k = r.permutation(len(libres))[:min(trop, len(libres))]
        for j in k:
            enlever(v, *libres[int(j)][:3])
    lieux = [tuple(l[:3]) for l in v.loot]
    mis, vus = 0, {}
    for tour in (1.0, 0.5, 0.0):
        for c in list(cand):
            if mis >= veut:
                break
            x, y, z, m, f = c
            if any((x - a) ** 2 + (z - d) ** 2 + 4 * (y - b) ** 2 < (ecart * tour) ** 2 for a, b, d in lieux) or vus.get(m, 0) > veut * (.25 if tour else 1):
                continue
            pre = F[m]
            num = lambda t: int("".join(q for q in t if q.isdigit()) or 0)  # noqa: E731
            spec = [t for t in pre if not t.startswith("t")] or pre
            bons = [t for t in (spec if r.random() < .7 else pre) if niveaux[0] <= num(t) <= niveaux[1]] or [t for t in pre if niveaux[0] <= num(t) <= niveaux[1]]
            if not bons and tour:                                    # ce meuble n'existe pas au niveau du lieu : seulement en dernier recours
                continue
            t = bons[int(r.integers(len(bons)))] if bons else min(pre, key=lambda q: min(abs(num(q) - niveaux[0]), abs(num(q) - niveaux[1])))
            enlever(v, x, y, z)
            if v.conteneur(x, y, z, "%s_%s" % (t, m), f):
                lieux.append((x, y, z))
                vus[m] = vus.get(m, 0) + 1
                mis += 1
            else:
                v.avis.pop()
                v.meuble(x, y, z, m, f)
            cand.remove(c)
    return {"neufs": mis, "anciens": len(v.loot) - mis, "fixes": fixes}


# T6 -> T5 de même encombrement (la carte n'a qu'une poignée de T6 pleins à la fois : le reste passe en T5, même place, même face)
T5_DE_T6 = {"t6_baie_serveurs": "t5_baie_serveurs_ouverte", "t6_cartons_archives": "t5_cartons_archives", "t6_fut_biologique": "t5_kit_decontamination", "t6_caisson_plomb": "t5_bloc_batteries", "t6_caisse_labo": "t5_glaciere_vaccins",
            "t6_capsule_echantillons": "t5_glaciere_vaccins", "t6_valise_diplomatique": "t5_cartons_archives", "t6_mallette_ouverte": "t5_cartons_archives", "t6_caisse_scellee": "t5_cantine_onu", "t6_coffre_mural": "t5_cantine_onu",
            "t6_armoire_cles": "t5_casier_militaire_ouvert", "t6_terminal_biometrique": "t5_classeur_metal", "t6_frigo_labo": "soins5_armoire_pharmacie", "t6_station_satellite": "t5_caisse_transmissions", "t6_caisse_prototype": "t5_caisse_optiques",
            "t6_coffre_fort_grand": "t5_casier_militaire_ouvert"}


def moins_t6(v, garder=1):
    """Ne garde que `garder` conteneurs T6 dans le bâtiment (hors salle à carte) ; les autres deviennent des T5 qui tiennent exactement dans les mêmes cases."""
    s = v.notes.get("salle", {}).get("boite")
    l = [q for q in v.loot if q[3].startswith("t6_") and not (s and s[0] <= q[0] <= s[3] and s[1] <= q[1] <= s[4] and s[2] <= q[2] <= s[5])]
    fixes = [q for q in l if q[3] not in T5_DE_T6 and "t5" + q[3][2:] not in CONT]
    autres = [q for q in l if q not in fixes]
    r = np.random.default_rng(len(l) * 7 + 1)
    autres = [autres[int(k)] for k in r.permutation(len(autres))]
    for x, y, z, n in autres[max(0, garder - len(fixes)):]:
        t = T5_DE_T6.get(n) or "t5" + n[2:]
        f = B.decouper(v.nom_de(x, y, z))[1].get("facing", "south")
        if t not in CONT:
            continue
        enlever(v, x, y, z)
        if not v.conteneur(x, y, z, t, f):
            v.avis.pop()
            v.conteneur(x, y, z, n, f)


# ------------------------------------------------------------------------------------------------ lumière du vrai jeu (d'après l'équipe arctique) : on voit toujours où l'on marche
LUM = {"heraliz_decors:" + a: b for a, b in dict(neon_plafonnier=13, lampadaire_salon=13, pupitre_commande=5, console_radar=7, lanterne_fer=14, projecteur=15, lampe_urgence=11, lampe_mineur=15, lampe_suspendue=15, guirlande=11,
                                                 poele_a_bois_arctique=7, lustre_oriental=14).items()}
LUM.update({"heralizcasino:" + a: b for a, b in dict(ampoule_fil=12, neon_plafond=13, lampe_grillagee=13, applique_laiton=11, neon_mural=11).items()})
_CLAIR = ("glass", "verriere", "hublot", "treillis", "barreaux", "grillage", "iron_bars", "poutre", "cable")


def _tables_lumiere(v):
    n = int(v.a.max()) + 1
    em, op, jour = np.zeros(n, np.int16), np.zeros(n, bool), np.ones(n, bool)
    for i in np.unique(v.a):
        i = int(i)
        if i < 2:
            continue
        b = NOMS[i].split("[")[0]
        c, d = b.split(":")[1], B.DEFS[b]
        em[i] = 0 if "lit=false" in NOMS[i] else LUM.get(b, d["lum"] if b.startswith("minecraft:") else 0)
        if b == "minecraft:light":
            em[i] = int(NOMS[i].split("level=")[1].split(",")[0].rstrip("]"))
        if any(t in c for t in _CLAIR):
            jour[i] = c not in ("verriere", "hublot")
            continue
        op[i] = d["plein"] or c.endswith(("_slab", "_dalle", "_stairs", "_escalier"))
        jour[i] = not op[i]
    return em, op, jour


@njit(cache=True)
def _etendre(L, op):
    """Propage une lumière déjà posée : un cran de perte par bloc, à travers tout ce qui ne l'arrête pas."""
    M = L.copy()
    H, P, W = M.shape
    for n in range(15, 1, -1):
        for y in range(H):
            for z in range(P):
                for x in range(W):
                    if M[y, z, x] == n:
                        for d in range(6):
                            a, b, c = y + (d == 0) - (d == 1), z + (d == 2) - (d == 3), x + (d == 4) - (d == 5)
                            if 0 <= a < H and 0 <= b < P and 0 <= c < W and not op[a, b, c] and M[a, b, c] < n - 1:
                                M[a, b, c] = n - 1
    return M


def lumiere(v):
    """(lampes, jour à midi, ce qui arrête la lumière) case par case. Dehors, autour du volume, il fait jour."""
    em, op, jour = _tables_lumiere(v)
    A = np.pad(v.a, ((0, 1), (1, 1), (1, 1)))
    O = op[A]
    k = v.cave + 1 if v.notes.get("sol") != "eau" else 0
    O[:k] |= A[:k] == 0
    lampes = _etendre(em[A].astype(np.int16), O)
    J, ciel, libre = jour[A] & ~O, np.zeros(A.shape, np.int16), np.ones(A.shape[1:], bool)
    for y in range(A.shape[0] - 1, -1, -1):
        libre &= J[y]
        ciel[y][libre] = 15
        if y + 1 < A.shape[0]:
            t = ~libre & ~O[y] & ~jour[A[y]] & (ciel[y + 1] == 15)
            ciel[y][t] = 14
    c = (slice(0, -1), slice(1, -1), slice(1, -1))
    return lampes[c], _etendre(ciel, O)[c], O[c]


@njit(cache=True)
def _portee(op, poids, y, z, x, r, marque, tour, qy, qz, qx, qd, allume):
    """Poids des cases sombres à r pas ou moins de (y, z, x), par le chemin de la lumière. allume : les éteint au passage."""
    H, P, L = op.shape
    qy[0], qz[0], qx[0], qd[0], marque[y, z, x] = y, z, x, 0, tour
    a, b, g = 0, 1, 0
    while a < b:
        Y, Z, X, d = qy[a], qz[a], qx[a], qd[a]
        a += 1
        g += poids[Y, Z, X]
        if allume:
            poids[Y, Z, X] = 0
        if d == r:
            continue
        for k in range(6):
            u, w, t = Y + (k == 0) - (k == 1), Z + (k == 2) - (k == 3), X + (k == 4) - (k == 5)
            if 0 <= u < H and 0 <= w < P and 0 <= t < L and marque[u, w, t] != tour and not op[u, w, t]:
                marque[u, w, t] = tour
                qy[b], qz[b], qx[b], qd[b] = u, w, t, d + 1
                b += 1
    return g


def eclairer(v, lampe="d:neon_plafonnier", mini=7, boite=None, maxi=140, hauteur=6, haute="d:lampe_suspendue[taille=grand]", mur="d:projecteur[facing=%s,pose=mur]", sauf=(), assez=9, ecart=5):
    """Pose le moins de lampes possible pour qu'on voie où l'on marche (`mini` au niveau des yeux, à l'abri). Chaque lampe est mise là où elle éclaire le plus de cases sombres.
    lampe : sous un plafond proche (6 blocs au plus) ; mur, haute : dans une salle haute, au mur à 4 blocs du sol, ou au bout d'une chaîne au milieu ; None : jamais.
    boite, sauf : (x0, y0, z0, x1, y1, z1), limites et coins laissés sombres ; assez : on s'arrête quand une lampe de plus n'éclairerait plus que quelques cases. Renvoie le nombre de lampes."""
    v.controler(False)
    vu, (H, P, L) = v.vu, v.a.shape
    ln, ciel, O = lumiere(v)
    cube = np.array([i > 1 and B.DEFS[NOMS[i].split("[")[0]]["plein"] for i in range(int(v.a.max()) + 1)])
    C = cube[v.a]
    yeux, abri, couvert = np.zeros_like(vu), np.zeros_like(vu), np.zeros((P, L), bool)
    yeux[1:] = vu[:-1]
    for y in range(H - 1, -1, -1):
        abri[y] = couvert
        couvert = couvert | O[y]
    M = np.zeros_like(vu)
    for b, ok in [(boite or (0, -v.cave, 0, L - 1, H, P - 1), True)] + [(q, False) for q in sauf]:
        M[max(0, b[1] + v.cave):b[4] + v.cave + 1, max(0, b[2]):b[5] + 1, max(0, b[0]):b[3] + 1] = ok
    clair = np.maximum(ln, np.where(ciel >= 9, ciel, 0))
    noir = yeux & abri & M & (v.a <= 1) & (clair < mini)
    if not noir.any():
        return 0
    poids = noir.astype(np.int32) + (noir & (clair < 3))                                                            # une case toute noire compte double
    sol = np.full(v.a.shape, -99, np.int32)                                                                         # dernier plancher où l'on marche, sous chaque case d'air
    for y in range(H):
        sol[y] = np.where(vu[y], y, np.where(O[y], -99, sol[y - 1] if y else -99))
    air = (v.a == 1) & M
    pris = np.zeros((P + 8, L + 8), bool)
    cand = []
    plaf = np.zeros_like(air)
    plaf[:-1] = air[:-1] & C[1:]
    h = np.arange(H)[:, None, None] - sol
    for y, z, x in np.argwhere(plaf & (h >= 2) & (h <= hauteur) & (sol >= 0)):
        cand.append((lampe, int(y), int(z), int(x), "bas", 0))
    loin = np.zeros((P, L), np.int32)
    if haute or mur:
        dessus = np.full((P, L), H)
        for y in range(H - 1, 0, -1):
            dessus = np.where(air[y], dessus, y)
            for z, x in np.argwhere(air[y] & (h[y] == 3) & (dessus - y >= 3 + hauteur - 5)):                          # à quatre blocs du plancher, plafond loin
                z, x, d = int(z), int(x), int(dessus[z, x])
                if mur:
                    for f, dx, dz in (("south", 0, -1), ("north", 0, 1), ("east", -1, 0), ("west", 1, 0)):
                        if 0 <= z + dz < P and 0 <= x + dx < L and C[y, z + dz, x + dx] and C[y - 1, z + dz, x + dx]:
                            cand.append((mur % f, y, z, x, "mur", 0))
                            break
                if haute and d < H and O[d, z, x] and x % 2 == 0 and z % 2 == 0:
                    cand.append((haute, y, z, x, "chaine", d))
    niv = {e: LUM.get(NOMS[B.ID(e)].split("[")[0], 13) for e in {c[0] for c in cand}}
    marque, q = np.zeros(v.a.shape, np.int32), [np.zeros(9000, np.int32) for _ in range(4)]
    tour, tas, lignes = 0, [], [set(), set()]

    def note(c):
        nonlocal tour
        tour += 1
        g = _portee(O, poids, c[1], c[2], c[3], niv[c[0]] - mini, marque, tour, *q, False)
        coin = sum(1 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if not (0 <= c[2] + a < P and 0 <= c[3] + b < L) or O[c[1], c[2] + a, c[3] + b])
        aligne = .04 * ((c[3] in lignes[0]) + (c[2] in lignes[1])) if c[4] != "mur" else 0
        return g, g * ({"bas": 1 - .03 * coin, "mur": .95, "chaine": .72}[c[4]] + aligne)
    for k, c in enumerate(cand):
        g, s = note(c)
        if g >= assez:
            tas.append((-s, k))
    heapq.heapify(tas)
    n = 0
    while tas and n < maxi:
        _, k = heapq.heappop(tas)
        c = cand[k]
        e, y, z, x, sorte, d = c
        if v.a[y, z, x] != 1 or pris[z + 4, x + 4] and sorte != "bas":
            continue
        g, s = note(c)
        if g < assez:
            continue
        if tas and s < -tas[0][0] - 1e-6:
            heapq.heappush(tas, (-s, k))
            continue
        if sorte == "chaine":
            for m in range(y + 1, d):
                v.pose(x, m - v.cave, z, "chain")
        if "facing" in B.DEFS[NOMS[B.ID(e)].split("[")[0]]["p"] and "facing" not in e:                              # réglette dans le sens de la pièce
            lx = sum(1 for a in range(-6, 7) if 0 <= x + a < L and not O[y, z, x + a])
            lz = sum(1 for a in range(-6, 7) if 0 <= z + a < P and not O[y, z + a, x])
            e = (e[:-1] + "," if e.endswith("]") else e + "[") + "facing=%s]" % ("south" if lx >= lz else "east")
        v.pose(x, y - v.cave, z, e)
        tour += 1
        _portee(O, poids, y, z, x, niv[c[0]] - mini, marque, tour, *q, True)
        lignes[0].add(x), lignes[1].add(z)
        if sorte != "bas":
            pris[z + 4 - ecart + 1:z + 4 + ecart, x + 4 - ecart + 1:x + 4 + ecart] = True
        n += 1
    return n


def degager_portes(v):
    """Après des dégâts : jamais de gravats contre une porte, devant ou derrière."""
    ids = [i for i in np.unique(v.a) if i > 1 and ("porte_" in NOMS[i] or "_door[" in NOMS[i])]
    gene = {int(i) for i in np.unique(v.a) if i > 1 and any(t in NOMS[i] for t in (":gravats", ":eboulis_", ":debris_"))}
    if not gene:
        return
    for y, z, x in np.argwhere(np.isin(v.a, ids)):
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = x + dx, z + dz
            if 0 <= a < v.a.shape[2] and 0 <= b < v.a.shape[1] and int(v.a[y, b, a]) in gene:
                v.a[y, b, a] = 1


def coupe_de(v, x0, y0, z0, x1, y1, z1, f):
    """Efface (met « rien » ou de l'air) les cases où f(x, y, z) est vrai : bâtiment éventré."""
    for y in range(y0, y1 + 1):
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                r = f(x, y, z)
                if r and v.dedans(x, y, z) and v.lire(x, y, z) > 1:
                    v.pose(x, y, z, "air" if r == "air" else "")


# ------------------------------------------------------------------------------------------------ autour des bâtiments (villes/gaz.py, villes/radio.py)
class Dehors:
    """Aménagements d'un site sur le terrain fini : clôtures, lampadaires, engins, conduites, sols. Ne touche ni aux voies ni aux bâtiments."""

    def __init__(s, T, graine=1):
        s.T, s.pts, s.loot, s.pris = T, {}, [], set()
        s.r = np.random.default_rng(graine)

    def occ(s, x, z):
        return int(s.T["occupe"][z + 2048, x + 2048])

    def libre(s, x, z, sur=(0, 3, 8, 7)):
        return s.occ(x, z) in sur and s.T["eau"][z + 2048, x + 2048] <= s.T["h"][z + 2048, x + 2048] and (x, z) not in s.pris

    def haut(s, x, z):
        return int(s.T["h"][z + 2048, x + 2048]) + 1

    def bloc(s, x, y, z, e):
        s.pts[int(x), int(y), int(z)] = B.ID(e)

    def objet(s, x, z, txt, face="south", sur=(0, 3, 8, 7), pente=0, dy=0):
        """Meuble, conteneur, véhicule… écrit comme dans une légende, posé au sol si toute la place est libre et plate."""
        f = {"n": "north", "s": "south", "e": "east", "o": "west"}.get(face, face)
        v = Volume(15, 8, 15)
        globals()["objet"](v, 7, 1, 7, txt, f)
        c = [(int(a) - 7, int(b) - 1, int(d) - 7) for b, d, a in np.argwhere(v.a > 0)]
        if not c or v.avis or not all(s.libre(x + a, z + d, sur) for a, b, d in c):
            return False
        hs = [s.haut(x + a, z + d) for a, b, d in c]
        if max(hs) - min(hs) > pente:
            return False
        y = max(hs)
        for a, b, d in c:
            s.bloc(x + a, y + b + dy, z + d, int(v.a[b + 1, d + 7, a + 7]))
        s.pris |= {(x + a, z + d) for a, b, d in c}
        s.loot += [[x + a - 7, y + b - 1 + dy, z + d - 7, n] for a, b, d, n in v.loot]
        return True

    def pres(s, x, z, txt, face="south", rayon=5, **k):
        """Comme objet, à la première place libre autour du point."""
        for d in range(rayon + 1):
            for a in range(-d, d + 1):
                for b in range(-d, d + 1):
                    if max(abs(a), abs(b)) == d and s.objet(x + a, z + b, txt, face, **k):
                        return True
        return False

    @staticmethod
    def ligne(pts, pas=1.0, depart=0.0):
        """[(x, z, dx, dz)] tous les `pas` blocs le long d'une ligne brisée."""
        out, reste = [], depart
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            L = math.hypot(xb - xa, zb - za)
            if L == 0:
                continue
            t = reste
            while t < L:
                out.append((xa + (xb - xa) * t / L, za + (zb - za) * t / L, (xb - xa) / L, (zb - za) / L))
                t += pas
            reste = t - L
        return out

    @staticmethod
    def courbe(pts, n=8):
        """Courbe douce qui passe par les points (Catmull-Rom)."""
        P = [pts[0]] + list(pts) + [pts[-1]]
        out = []
        for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
            for k in range(n):
                t = k / n
                out.append(tuple(.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in (0, 1)))
        return out + [tuple(pts[-1])]

    def cloture(s, pts, bas="d:grillage", haut="d:grillage_haut", trous=(), casse=.03):
        """Clôture qui suit une ligne ; trous : [(x, z, rayon)] portails et brèches ; elle s'arrête toute seule aux voies et aux murs."""
        vu, prec = set(), None
        for x, z, _, _ in s.ligne(pts, .5):
            q = (int(round(x)), int(round(z)))
            l = [q]
            if prec and q != prec and abs(q[0] - prec[0]) + abs(q[1] - prec[1]) == 2:
                l = [q]                                               # les grillages se raccordent en diagonale
            prec = q
            for a, b in l:
                if (a, b) in vu or not s.libre(a, b) or any(math.hypot(a - u, b - w) < r for u, w, r in trous):
                    continue
                vu.add((a, b))
                enceinte = bas == "d:grillage" and haut == "d:grillage_haut"
                if s.r.random() < casse and not enceinte:                 # une enceinte n'a que ses brèches voulues (`trous`) : un trou d'un bloc au hasard y serait un oubli
                    continue
                y = s.haut(a, b)
                if enceinte:      # enceinte : trois blocs au moins, mesurés depuis le côté haut d'une pente (enceinte.py, 29/12)
                    for k, e in enumerate(ENC.colonne(s.T, a, b, y)):
                        s.bloc(a, y + k, b, e)
                else:                                                     # clôture basse voulue (parc de Radio, bois d'un belvédère)
                    s.bloc(a, y, b, bas)
                    if haut:
                        s.bloc(a, y + 1, b, haut)
                s.pris.add((a, b))
        return vu

    def palissade(s, pts, e="d:tole_grise", poteau="stripped_spruce_log[axis=y]", h=3, trous=(), casse=.05, pas=5):
        """Mur de tôle sur poteaux qui suit le terrain ; quelques tôles manquent ou sont plus basses."""
        vu, k = [], 0
        for x, z, _, _ in s.ligne(pts, .5):
            q = (int(round(x)), int(round(z)))
            if vu and q == vu[-1]:
                continue
            if vu and q[0] != vu[-1][0] and q[1] != vu[-1][1]:
                vu.append((q[0], vu[-1][1]))
            vu.append(q)
        bas = 0
        for i, (a, b) in enumerate(vu):
            if i % pas == 0:
                bas = 1 if s.r.random() < .12 else 0
                manque = s.r.random() < casse
            if not s.libre(a, b) or any(math.hypot(a - u, b - w) < r for u, w, r in trous):
                continue
            y = s.haut(a, b)
            p = i % pas == 0
            if manque and not p:
                continue
            for q in range(-1, h - (0 if p else bas)):
                s.bloc(a, y + q, b, poteau if p else e)
            if p:
                s.bloc(a, y + h, b, "spruce_slab[type=bottom]")
            s.pris.add((a, b))
        return vu

    def lampadaires(s, pts, pas=26, ecart=7.5, h=5, morts=.35, deux=False):
        """Lampadaires le long d'une voie, un côté puis l'autre ; quelques-uns cassés ou couchés."""
        for k, (x, z, dx, dz) in enumerate(s.ligne(pts, pas, pas / 2)):
            for c in ((1, -1) if deux else ((1,) if k % 2 else (-1,))):
                a, b = int(round(x - dz * c * ecart)), int(round(z + dx * c * ecart))
                f = min(VEC, key=lambda q: VEC[q][0] * dz * c - VEC[q][1] * dx * c)
                if not s.libre(a, b, (0, 2, 3, 8, 7)):
                    continue
                y = s.haut(a, b) + (1 if s.T["n"][b + 2048, a + 2048] > 5 and s.occ(a, b) == 2 else 0)
                if s.r.random() < morts:
                    s.bloc(a, y, b, "d:lampadaire_casse[facing=%s]" % f)
                else:
                    s.bloc(a, y, b, "u:lampadaire_pied[facing=%s]" % f)
                    for q in range(1, h):
                        s.bloc(a, y + q, b, "u:lampadaire_mat[facing=%s]" % f)
                    s.bloc(a, y + h, b, "u:lampadaire_tete[facing=%s]" % f)
                s.pris.add((a, b))

    def conduite(s, pts, e=None, dy=0, appui=6):
        """Conduite au ras du sol, à angles droits, qui suit le terrain ; elle plonge sous les voies et ressort après."""
        prec = None
        for i, ((xa, za), (xb, zb)) in enumerate(zip(pts, pts[1:])):
            for x, z, _, _ in s.ligne([(xa, za), (xb, za), (xb, zb)], 1.0):
                q = (int(round(x)), int(round(z)))
                if prec and q == prec[:2]:
                    continue
                if not s.libre(*q):
                    prec = None
                    continue
                y = s.haut(*q) + dy
                s.bloc(q[0], y, q[1], e or GROS_GRIS)
                if prec and prec[2] != y:
                    a, b = (prec[0], prec[1]) if prec[2] < y else q
                    for t in range(min(prec[2], y) + 1, max(prec[2], y) + 1):
                        s.bloc(a, t, b, e or GROS_GRIS)
                s.pris.add(q)
                prec = (q[0], q[1], y)

    def sol(s, cases, code, part=1.0, occupe=7):
        """Change la matière du sol (codes de terrain/matieres.py et routes/matieres_routes.py)."""
        for x, z in cases:
            if s.libre(x, z, (0, 3, 8, 7)) and s.r.random() < part:
                s.T["mat"][z + 2048, x + 2048] = code
                if occupe:
                    s.T["occupe"][z + 2048, x + 2048] = occupe

    # ---- sols
    def fenetre(s, x0, z0, x1, z1, k="mat"):
        """Vue sur un tableau du terrain (mat, h, n, eau, occupe) entre deux points du monde."""
        return s.T[k][z0 + 2048:z1 + 2049, x0 + 2048:x1 + 2049]

    def nappes(s, x0, z0, x1, z1, taille=9.0, graine=3):
        """Bruit doux (moyenne 0, écart 1) sur une fenêtre : pour dessiner des nappes, jamais des taches bloc par bloc."""
        from scipy import ndimage as nd
        b = nd.gaussian_filter(np.random.default_rng(graine).normal(size=(z1 - z0 + 1, x1 - x0 + 1)), taille)
        return b / b.std()

    def socles(s, poses, largeur=2, herbe=11, loin=13, sauf=(), sol=45, nus=(2, 3, 12)):
        """Au pied de chaque bâtiment : un tour de dalle de béton, puis de l'herbe à la place de la terre et du gravier nus (codes `nus`)."""
        from scipy import ndimage as nd
        AS = sys.modules.get("assembler") or sys.modules["__main__"]
        for p in poses:
            if p["nom"] in sauf or p["sol"]:
                continue
            v = AS.volume(p["nom"], p["graine"], p["quarts"], p["opts"])
            m = (v.a[v.cave:v.cave + 3] > 1).any(0)
            e = loin + 6
            g = np.pad(m, e)
            d = nd.distance_transform_edt(~g)
            x0, z0 = p["x"] - e, p["z"] - e
            x1, z1 = x0 + g.shape[1] - 1, z0 + g.shape[0] - 1
            mat, occ, eau, h = (s.fenetre(x0, z0, x1, z1, k) for k in ("mat", "occupe", "eau", "h"))
            sec = eau <= h
            tour = sec & (d > 0) & (d <= largeur + .45) & np.isin(occ, (0, 3, 8, 9)) & (mat < 40)
            mat[tour] = sol
            b = s.nappes(x0, z0, x1, z1, 3.0, p["x"] & 1023)
            pre = sec & (d > largeur + .45) & (d < loin + 3 * b) & np.isin(mat, nus) & np.isin(occ, (0, 3, 8, 9))
            mat[pre] = herbe

    # ---- éboulement d'un mur : tas en éventail, blocs, pans de mur, poutrelles
    def tas(s, x, z, rayon=3.0, haut=2.0, matiere="d:beton_banche", Y=None):
        """Tas de gravats de _degats posé sur le terrain : il suit la pente colonne par colonne. Y : {(x, z): dessus} tenu à jour."""
        R = int(rayon + 3)
        v = Volume(2 * R + 1, int(haut + 5), 2 * R + 1, 1, "", int(s.r.integers(1 << 30)))
        v.boite(0, 0, 0, 2 * R, 0, 2 * R, "stone")
        tas(v, R, 1, R, rayon, haut, matiere, garder=0)
        for k, l in {(int(a), int(b)): v.a[2:, b, a] for b, a in np.argwhere((v.a[2:] > 1).any(0))}.items():
            q = (x + k[0] - R, z + k[1] - R)
            if not s.libre(*q, (0, 3, 8)):
                continue
            y0 = Y.get(q) if Y and q in Y else int(s.T["h"][q[1] + 2048, q[0] + 2048])
            for n, e in enumerate(l):
                if e > 1:
                    s.bloc(q[0], y0 + 1 + n, q[1], int(e))
            s.T["n"][q[1] + 2048, q[0] + 2048] = 0
            if Y is not None:
                pl = [n for n, e in enumerate(l) if e > 1 and B.DEFS[B.base(int(e))]["plein"]]
                Y[q] = y0 + (max(pl) + 1 if pl else 0)

    def eboulement(s, cx, cz, dx, dz, portee=40, ouverture=62, haut=4.0, tas=18, pans=7, debout=5, blocs=14, poutres=8, clair="d:enduit_blanc_use", mur="d:beton_banche", loot=()):
        """Le mur est tombé en (cx, cz) vers (dx, dz) : gravier, tas de béton cassé de plus en plus petits, gros morceaux, pans de mur penchés ou restés debout, ferrailles."""
        r, L = s.r, math.hypot(dx, dz)
        ux, uz = dx / L, dz / L
        f0 = r.random() * 6.28
        g, Y = {}, {}
        for x in range(cx - portee, cx + portee + 1):
            for z in range(cz - portee, cz + portee + 1):
                a, b = x - cx, z - cz
                d = math.hypot(a, b)
                if d > portee or d < .5 or not s.libre(x, z, (0, 3, 8)):
                    continue
                ang = math.degrees(math.acos(max(-1, min(1, (a * ux + b * uz) / d))))
                t = (1 - d / portee * (1 + .14 * math.sin(ang * .11 + f0))) * (1 - (ang / ouverture) ** 3)
                if t > 0:
                    g[x, z] = t
                    if t > .26 + .16 * math.sin(x * .23 + f0) * math.cos(z * .19 - f0) + .10 * math.sin(x * .61 - z * .47):      # gravier près du mur, puis des nappes ; le sol d'avant réapparaît au loin
                        s.T["mat"][z + 2048, x + 2048] = 12
                    Y[x, z] = int(s.T["h"][z + 2048, x + 2048])
        l = sorted(g, key=lambda c: -g[c] * r.random() ** .6)

        def loin(c, pris, e):
            return all((c[0] - a) ** 2 + (c[1] - b) ** 2 >= e * e for a, b in pris)
        P = []
        for c in l:                                                  # tas : gros en haut, petits en bas
            if len(P) >= tas:
                break
            if loin(c, P, 5.5):
                P.append(c)
                t = g[c]
                s.tas(c[0], c[1], 2.0 + 3.6 * t + r.random(), 1.2 + haut * t * (.6 + .5 * r.random()), (mur, mur, "light_gray_concrete", mur, "gray_wool", clair)[len(P) % 6], Y)

        def pose(x, y, z, e):
            if (x, z) in g and y > Y[x, z]:
                s.bloc(x, y, z, e)
                if y == int(s.T["h"][z + 2048, x + 2048]) + 1:
                    s.T["n"][z + 2048, x + 2048] = 0
        Q = []

        def places(n, e):
            out = []
            for c in l:
                if len(out) >= n:
                    break
                if loin(c, Q, e) and g[c] < .8:
                    Q.append(c)
                    out.append(c)
            return out
        for x, z in places(pans, 7):                                  # plaque penchée : un bout enterré, l'autre en l'air, un tas dessous
            v = int(r.integers(4))
            (ax, az), (bx, bz) = ((1, 0), (0, 1)) if v % 2 else ((0, 1), (1, 0))
            sg, lg, la = 1 if v < 2 else -1, int(r.integers(4, 7)), int(r.integers(4, 7))
            y0 = Y[x, z]
            for i in range(lg):
                for j in range(la):
                    X, Z = x + ax * sg * i + bx * j, z + az * sg * i + bz * j
                    if i == lg - 1 and j % 3 == int(r.integers(3)) or i == lg - 2 and j == 0 and r.random() < .5:
                        continue
                    pose(X, y0 + i + 1, Z, clair if 0 < j < la - 1 else mur), pose(X, y0 + i, Z, mur)
        for x, z in places(debout, 8):                                # pan resté debout, haut déchiqueté : béton en bas, enduit clair en haut
            v, la = int(r.integers(2)), int(r.integers(4, 8))
            hs = [int(r.integers(2, 4))]
            for i in range(la - 1):
                hs.append(max(1, min(6, hs[-1] + int(r.integers(-1, 3)) - (2 if i > la - 4 else 0))))
            y0 = min(Y.get((x + (i if v else 0), z + (0 if v else i)), Y[x, z]) for i in range(la))
            for i, k in enumerate(hs):
                X, Z = x + (i if v else 0), z + (0 if v else i)
                for y in range(y0 + 1, y0 + 1 + k + 1):
                    pose(X, y, Z, mur if y <= y0 + 2 else clair)
                if r.random() < .3:
                    pose(X, y0 + k + 2, Z, "iron_bars")
        for x, z in places(blocs, 5):                                 # gros morceaux
            a, b, c = int(r.integers(2, 4)), int(r.integers(1, 4)), int(r.integers(2, 4))
            e = clair if r.random() < .3 else mur
            for i in range(a):
                for j in range(c):
                    for k in range(1, b + 1):
                        if k == b and b > 1 and i in (0, a - 1) and j in (0, c - 1):
                            continue
                        pose(x + i, Y[x, z] + k, z + j, e)
        for x, z in places(poutres, 5):                               # poutrelles de la charpente, en pente douce
            f = ("east", "south", "west", "north")[int(r.integers(4))]
            for i in range(int(r.integers(6, 11))):
                X, Z = x + VEC[f][0] * i, z + VEC[f][1] * i
                if (X, Z) not in g or Y[x, z] + i // 2 - Y[X, Z] > 4:
                    break
                pose(X, Y[x, z] + 1 + i // 2, Z, "d:treillis_pente_acier[facing=%s,pente=1x2_%s]" % (f, "haut" if i % 2 else "bas"))
        occ = {(x, z) for x, y, z in s.pts}
        for c in l:                                                  # débris semés, plus serrés près du mur
            if c not in occ and r.random() < .035 + .16 * g[c]:
                q = r.random()
                y = int(s.T["h"][c[1] + 2048, c[0] + 2048]) + 1
                if s.T["n"][c[1] + 2048, c[0] + 2048] == 0 and q < .5:
                    s.bloc(c[0], y, c[1], "d:gravats[taille=%s]" % ("grand" if q < .15 else "moyen" if q < .3 else "petit"))
                else:
                    s.bloc(c[0], y, c[1], mur if q < .75 else "cobblestone" if q < .85 else clair if q < .93 else "basalt")
        occ = {(x, z) for x, y, z in s.pts}
        for n, c in zip(loot, [c for c in l if c not in occ and .3 < g[c] < .75][::37]):
            s.pris.discard(c)
            s.objet(c[0], c[1], "l:" + n, "south", pente=1)
        s.pris |= {c for c in g if c in occ or g[c] > .5}
        return g

    def rendre(s):
        p = np.array([(x, y, z, i) for (x, y, z), i in s.pts.items()], np.int64).reshape(-1, 4)
        return p, s.loot
