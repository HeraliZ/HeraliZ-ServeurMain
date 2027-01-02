"""La maison 2 : une vraie petite maison de plain-pied, galerie de bois, combles condamnés, cheminée.

Dedans x 0 à 13, z 0 à 9, plancher à y 1 (un vide sanitaire de pierre dessous), plafond à y 4 ; la façade regarde le sud.
    nord :  chambre (x 0 à 5, z 0 à 4) | salle de bains (5 à 8) | réserve (8 à 13)
    sud  :  séjour et cuisine (x 0 à 8, z 4 à 9)                | atelier (8 à 13)"""
import math
import sys

import batiment as B
from formes3d import DECOUPE, PLEIN, Modele, rot

ICI = sys.modules[__name__]
NOM, FICHE, PREFIXE, HAUT = "maison_2", "maison_2.json", "maison_2_", 3
L, P, SOL, PLAF, E = 13, 9, 1, 4, .05
MUR, MONT = 4.35, 3.5                                                    # haut des murs, montée du toit
CADRE = "moulure"
ORIGINE = (9, 1, 4)
FENETRES = (("f1", (2, 2, 8), "south", 2), ("f2", (9, 2, 8), "south", 2), ("f3", (0, 2, 5), "west", 2), ("f4", (0, 2, 1), "west", 2),
            ("f5", (2, 2, 0), "north", 2), ("f6", (6, 2, 0), "north", 1), ("f7", (12, 2, 5), "east", 2))
PORTE = (6, 1, 8)
PORTES = (("porte", PORTE, "south", 1, 2),)
# axe, place, de, à, passages de deux blocs de haut
CLOISONS = (("z", 4, 0, 8, ((4, 5), (5, 6))), ("z", 4, 8, 13, ((8, 10),)), ("x", 5, 0, 4, ()), ("x", 8, 0, 4, ()), ("x", 8, 4, 9, ((5, 6),)))
COUPES = {("z", 4, -1): (5,)}                                            # côté nord de la cloison : la chambre finit à x 5
LAMPES = ((2.5, 3.9, 6.5), (6.5, 3.9, 6.5), (2.5, 3.9, 1.5), (6.5, 3.9, 1.5), (10.5, 3.9, 1.5), (10.5, 3.9, 6.5))
PLACES = (("c1", "coeur", (7, 1, 4), "south", (1, 1)), ("t1", "etabli", (10, 1, 4), "south", (2, 1)), ("t2", "etabli", (8, 1, 7), "east", (2, 1)),
          ("e1", "etagere", (9, 1, 0), "south", (2, 1)), ("e2", "etagere", (12, 1, 1), "west", (2, 1)),
          ("r1", "rangement", (11, 1, 0), "south", (1, 1)), ("r2", "rangement", (12, 1, 3), "west", (1, 1)), ("r3", "rangement", (8, 1, 1), "east", (1, 1)), ("r4", "rangement", (8, 1, 2), "east", (1, 1)),
          ("r5", "rangement", (4, 1, 0), "west", (1, 1)), ("r6", "rangement", (4, 1, 1), "west", (1, 1)), ("r7", "rangement", (6, 1, 4), "south", (1, 1)), ("s1", "trousse", (5, 1, 2), "east", (1, 1)))
BOITIER, ALARMES = ((5, 2, 9), "south"), (((6, 3, 9), "south"), ((-1, 3, 3), "west"), ((13, 3, 3), "east"))
PLAN, PLAN_INT = ((9, 1, 9), "south"), ((7, 2, 6), "west")
REAPPARITION = (3, 1, 2)
EPAIS = ()
GAL = (2, 11, 9, 11)                                                     # galerie : x 2 à 11, z 9 à 11


def murs_de(c):
    """Image des murs de la pièce où est cette case."""
    x, _, z = c
    return "mur_brut" if x >= 8 else "papier_peint" if z >= 4 or x < 5 else "mur_bain"


# ------------------------------------------------------------------------------------------------ dehors
def murs(m):
    yb = 1.0
    tr = lambda f: B.trous(ICI, f, E, MUR)  # noqa: E731
    m.nappe((-E, MUR, P + E), (-E, yb, P + E), (L + E, yb, P + E), (L + E, MUR, P + E), "bardage", 0, 0, nx=7, ny=2, trous=tr("south"))
    m.nappe((L + E, MUR, -E), (L + E, yb, -E), (-E, yb, -E), (-E, MUR, -E), "bardage", .7, 0, nx=7, ny=2, trous=tr("north"))
    m.nappe((-E, MUR, -E), (-E, yb, -E), (-E, yb, P + E), (-E, MUR, P + E), "bardage", 1.1, 0, nx=5, ny=2, trous=tr("west"))
    m.nappe((L + E, MUR, P + E), (L + E, yb, P + E), (L + E, yb, -E), (L + E, MUR, -E), "bardage", .3, 0, nx=5, ny=2, trous=tr("east"))
    B.pignon(m, lambda a, h: (-E, MUR + h, a), 0, P, MONT, "bardage")
    B.pignon(m, lambda a, h: (L + E, MUR + h, P - a), 0, P, MONT, "bardage")
    for x, s in ((-E - .03, -1), (L + E + .03, 1)):                      # lucarnes condamnées
        q = ((x, 6.25, 4.0), (x, 5.0, 4.0), (x, 5.0, 5.0), (x, 6.25, 5.0))
        m.nappe(*(q if s < 0 else (q[3], q[2], q[1], q[0])), "grenier")
    # cornières et bandeau du bas
    for x, s in ((-E, -1), (L + E, 1)):
        for z, k in ((-E, -1), (P + E, 1)):
            a, b = x + s * .03, z + k * .03
            for c, d in (((x - s * .13, b), (a, b)), ((a, b), (a, z - k * .13))):
                g, h = (c, d) if s * k > 0 else (d, c)
                B.montant(m, g, h, yb - .05, MUR, "moulure")
    for a, b in (((-E, P + E), (GAL[0], P + E)), ((GAL[1], P + E), (L + E, P + E)), ((L + E, -E), (-E, -E)), ((-E, -E), (-E, P + E)), ((L + E, P + E), (L + E, -E))):
        d = math.dist(a, b)
        nx, nz = (a[1] - b[1]) / d, (b[0] - a[0]) / d                    # vers dehors
        A, Bb = (a[0] + nx * .04, a[1] + nz * .04), (b[0] + nx * .04, b[1] + nz * .04)
        m.nappe((A[0], yb + .12, A[1]), (A[0], yb - .04, A[1]), (Bb[0], yb - .04, Bb[1]), (Bb[0], yb + .12, Bb[1]), "moulure", 0, 0, lu=min(d, 2 * math.ceil(d / 3)), lv=.125, nx=math.ceil(d / 3))
        m.nappe((A[0], yb, A[1]), (A[0], 0, A[1]), (Bb[0], 0, Bb[1]), (Bb[0], yb, Bb[1]), "pierre", a[0] * .3, 0, nx=math.ceil(d / 2))


def volets(m):
    """Une paire par fenêtre de deux blocs ; un volet pend de travers, un autre manque."""
    for n, (x, y, z), face, l in FENETRES:
        if l < 2:
            continue
        n0 = len(m.f)
        for s in (-1, 1):
            if (n, s) == ("f5", 1):
                continue
            k = len(m.f)
            a = -.56 if s < 0 else l + .08
            m.nappe((a, 1.06, .04), (a, -.06, .04), (a + .48, -.06, .04), (a + .48, 1.06, .04), "volet")
            for xx, c in ((a, 1), (a + .48, -1)):
                q = ((xx, 1.06, 0), (xx, -.06, 0), (xx, -.06, .04), (xx, 1.06, .04))
                m.nappe(*(q if c > 0 else (q[3], q[2], q[1], q[0])), "volet", .01, 0, lu=.04)
            if (n, s) == ("f2", 1):
                m.bouger(k, rot("z", -9), (0, 0, .03), (a, 1.0, 0))
        m.bouger(n0, d=(0, 0, E + .01))
        B.placer(m, n0, face, {"south": x, "north": L - x - l, "west": z, "east": P - z - l}[face], y, (L, P))


def toit(m):
    B.toit_deux_pans(m, 0, L, 0, P, MUR, MONT, "bardeaux")
    # une bâche clouée sur une fuite, des planches
    p = MONT / (P / 2)
    zm, f = P / 2, MUR + MONT + .14 + .03
    Y = lambda z: f - abs(z - zm) * p  # noqa: E731
    m.nue = True
    m.nappe((9.0, Y(5.6), 5.6), (8.9, Y(7.3), 7.3), (11.1, Y(7.4), 7.4), (11.0, Y(5.7), 5.7), "rustine", lu=1, lv=.75)
    m.nue = False
    # gouttières et descentes
    for z, s in ((P + .45 + .09, 1), (-.45 - .09, -1)):
        y = MUR - .45 * p + .02
        m.barre((-.40, y, z), (L + .40, y, z), .13, .11, "acier", "gdb", lv=.12, lu=9.9)
    for x, z, s in ((L + .02, P + .12, 1), (-.02, -.12, -1)):
        m.barre((x, MUR - .55, z), (x, .30, z), .09, .09, "acier", "gdhb", haut=(0, 0, 1), lv=.1)
        m.barre((x, MUR - .30, z + s * .40), (x, MUR - .55, z), .09, .09, "acier", "gdhb", haut=(1, 0, 0), lv=.1)
    # cheminée
    x0, x1, z0, z1 = 2.05, 2.95, 3.3, 4.2
    m.boite((x0, 5.9, z0), (x1, 8.7, z1), "pierre", "nseo", u=.3, v=.1)
    m.boite((x0 - .08, 8.7, z0 - .08), (x1 + .08, 8.86, z1 + .08), "beton", "nseohb")
    m.tube((2.5, 8.86, 3.75), (2.5, 9.25, 3.75), .17, 8, "acier", lu=1, lv=.25, dessus=("sombre", 0, 0, .25))
    # antenne
    m.tube((11.2, 7.1, 3.6), (11.2, 9.3, 3.6), .025, 4, "galva", long=True)
    m.genre, m.nue = DECOUPE, True
    m.nappe((10.7, 9.35, 3.6), (10.7, 8.85, 3.6), (11.7, 8.85, 3.6), (11.7, 9.35, 3.6), "antenne", dos=True)
    m.genre, m.nue = PLEIN, False


def galerie(m):
    x0, x1, z0, z1 = GAL
    m.nappe((x0, 1, z0), (x0, 1, z1), (x1, 1, z1), (x1, 1, z0), "porche", nx=5)
    m.nappe((x0, 1, z1), (x0, .80, z1), (x1, .80, z1), (x1, 1, z1), "planche", 0, 0, lv=.22)
    m.nappe((x0, .80, z1 - .06), (x0, 0, z1 - .06), (x1, 0, z1 - .06), (x1, .80, z1 - .06), "jupe", 0, 0, lv=.75)
    for x, s in ((x0, -1), (x1, 1)):
        q = ((x, 1, z0), (x, 0, z0), (x, 0, z1), (x, 1, z1))
        m.nappe(*(q if s < 0 else (q[3], q[2], q[1], q[0])), "jupe", 0, 0, lv=.75)
    zp, xs = 10.5, (2.5, 4.5, 8.5, 10.5)
    for x in xs:
        for c, g, d in (("s", (x - .08, zp + .08), (x + .08, zp + .08)), ("e", (x + .08, zp + .08), (x + .08, zp - .08)), ("n", (x + .08, zp - .08), (x - .08, zp - .08)), ("o", (x - .08, zp - .08), (x - .08, zp + .08))):
            B.montant(m, g, d, 1, 3.42, "moulure", 1)
    m.barre((x0 + .3, 3.42, zp), (x1 - .3, 3.42, zp), .14, .18, "moulure", "gdb", lv=.125, lu=8)
    # garde-corps
    for a, b in (((2.5, zp), (4.5, zp)), ((8.5, zp), (10.5, zp)), ((2.5, z0 + .05), (2.5, zp)), ((10.5, z0 + .05), (10.5, zp))):
        d = math.dist(a, b)
        m.barre((a[0], 1.98, a[1]), (b[0], 1.98, b[1]), .10, .07, "moulure", "gdhb", lv=.1)
        m.barre((a[0], 1.16, a[1]), (b[0], 1.16, b[1]), .06, .06, "moulure", "gdh", lv=.1)
        n = round(d / .32)
        for i in range(1, n):
            t = i / n
            x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            if (round(x * 7) + i) % 9 == 4:                              # un barreau manque
                continue
            u, w = ((.035, 0) if a[1] == b[1] else (0, .035))
            B.montant(m, (x - u, z - w), (x + u, z + w), 1.18, 1.95, "moulure", 1), B.montant(m, (x + u, z + w), (x - u, z - w), 1.18, 1.95, "moulure", 1)
    # son toit
    ya, yb, zb = 3.98, 3.52, z1 + .30
    a, b = x0 - .25, x1 + .25
    m.nappe((a, ya, z0 + E), (a, yb, zb), (b, yb, zb), (b, ya, z0 + E), "bardeaux", .4, 0, lv=2, nx=5)
    m.nappe((a, yb - .08, zb), (a, ya - .08, z0 + E), (b, ya - .08, z0 + E), (b, yb - .08, zb), "mur_brut", 0, 0, lv=2, nx=5)
    m.nappe((a, yb, zb), (a, yb - .12, zb), (b, yb - .12, zb), (b, yb, zb), "moulure", 0, 0, lu=8, lv=.125)
    for x, s in ((a, -1), (b, 1)):
        q = ((x, ya, z0 + E), (x, ya - .1, z0 + E), (x, yb - .1, zb), (x, yb, zb))
        m.nappe(*(q if s < 0 else (q[3], q[2], q[1], q[0])), "moulure", 0, 0, lu=2, lv=.125)
    # marches
    for y, za, zc in ((1.0, z1, z1 + .5), (.5, z1 + .5, z1 + 1.0)):
        m.nappe((5, y, za), (5, y, zc), (8, y, zc), (8, y, za), "porche", 0, 0, lv=.5, nx=2)
        m.nappe((5, y, zc), (5, y - .14, zc), (8, y - .14, zc), (8, y, zc), "planche", 0, 0, lv=.14, nx=2)
        m.nappe((5, y - .14, zc - .05), (5, y - .5, zc - .05), (8, y - .5, zc - .05), (8, y - .14, zc - .05), "jupe", .3, .1, lv=.36)
        for x, s in ((5, -1), (8, 1)):
            q = ((x, y, za), (x, 0, za), (x, 0, zc), (x, y, zc))
            m.nappe(*(q if s < 0 else (q[3], q[2], q[1], q[0])), "jupe", .1, 0, lv=.7 * y)
    # ce qui vit là : banc, sacs de sable, linge
    m.boite((2.75, 1.42, 9.10), (4.35, 1.50, 9.48), "planche", "sehb", u=.1)
    for x in (2.9, 4.1):
        m.boite((x, 1, 9.14), (x + .08, 1.42, 9.44), "planche", "seo", lv=None)
    m.boite((8.75, 1, 10.02), (10.35, 1.32, 10.36), "sac", "nseoh", lv=.5)
    m.boite((9.1, 1.32, 10.04), (10.1, 1.62, 10.34), "sac", "nseoh", u=.5, lv=.5)
    m.genre = DECOUPE
    m.nappe((2.56, 3.30, 9.55), (2.56, 2.55, 9.55), (2.56, 2.55, 10.30), (2.56, 3.30, 10.30), "linge", dos=True)
    m.genre = PLEIN


def abords(m):
    """Contre les murs : tonneau, bois de chauffe sous sa tôle, réparations, lampe de l'entrée, encadrement de la porte."""
    m.tube((12.35, 0, 9.55), (12.35, .92, 9.55), .32, 10, "baril", lu=2, lv=.9, dessus=("eau", 0, 0, .625))
    z = -.62
    m.nappe((12.6, .95, z), (12.6, 0, z), (8.4, 0, z), (8.4, .95, z), "buches", 0, 0, lv=.75, lu=4)
    for x, s in ((12.6, 1), (8.4, -1)):
        q = ((x, .95, z), (x, 0, z), (x, 0, -.1), (x, .95, -.1))
        m.nappe(*(q if s < 0 else (q[3], q[2], q[1], q[0])), "buches", 0, 0, lv=.75)
    m.nappe((12.75, 1.22, -.08), (12.75, .98, -.80), (8.25, .98, -.80), (8.25, 1.22, -.08), "tole", 0, 0, lu=4, lv=.75, dos=True)
    for face, x, y, l, h, tex, a, kw in (("east", 7.2, 1.75, 1.2, .8, "contreplaque", 3, {}), ("north", 2.4, 2.4, 1.0, .75, "contreplaque", -2, {}), ("west", 5.6, 3.2, 1.3, .2, "planche", 4, {}),
                                         ("south", 12.0, 2.7, .5, .5, "impacts", 0, dict(g=1)), ("west", 8.2, 2.3, .5, .5, "impacts", 60, dict(g=1))):
        n0 = len(m.f)
        m.nue, m.genre = True, DECOUPE if kw else PLEIN
        m.nappe((-l / 2, h / 2, 0), (-l / 2, -h / 2, 0), (l / 2, -h / 2, 0), (l / 2, h / 2, 0), tex)
        m.nue, m.genre = False, PLEIN
        m.bouger(n0, rot("z", a), (x, y, E + .03))
        B.placer(m, n0, face, dim=(L, P))
    n0 = len(m.f)
    m.boite((7.30, 3.10, E), (7.50, 3.34, E + .14), "acier", "eoh", lv=.1)
    m.lumiere = True
    m.nappe((7.30, 3.34, E + .14), (7.30, 3.10, E + .14), (7.50, 3.10, E + .14), (7.50, 3.34, E + .14), "lampe", .1, .1, .3, .3)
    m.lumiere = False
    B.placer(m, n0, "south", dim=(L, P))


# ------------------------------------------------------------------------------------------------ dedans
def coques(m):
    """Murs, sols et plafonds des cinq pièces."""
    tr = lambda f: B.trous_dedans(ICI, f, PLAF)  # noqa: E731
    lim = {"north": (0, 5, 8, L), "south": (0, 8, L), "west": (0, 4, P), "east": (0, 4, P)}
    for f, bb in lim.items():
        for a, b in zip(bb[:-1], bb[1:]):
            # vue de dedans, de gauche à droite : nord vers l'est, sud vers l'ouest, ouest vers le nord, est vers le sud
            if f == "north":
                g, d, s0, c = (a, 0), (b, 0), a, (a, 1, 0)
            elif f == "south":
                g, d, s0, c = (b, P), (a, P), L - b, (a, 1, P - 1)
            elif f == "west":
                g, d, s0, c = (0, b), (0, a), P - b, (0, 1, a)
            else:
                g, d, s0, c = (L, a), (L, b), a, (L - 1, 1, a)
            t = [(p - s0, q, r - s0, s) for p, q, r, s in tr(f) if p >= s0 - 1e-6 and r <= s0 + b - a + 1e-6]
            m.nappe((g[0], PLAF, g[1]), (g[0], SOL, g[1]), (d[0], SOL, d[1]), (d[0], PLAF, d[1]), murs_de(c), 0, 0, nx=math.ceil((b - a) / 1.5), ny=2, trous=t)
    B.cloisons(m, ICI, murs_de)
    for x0, x1, z0, z1, sol in ((0, 8, 4, 9, "plancher"), (0, 5, 0, 4, "plancher"), (5, 8, 0, 4, "sol_bain"), (8, 13, 0, 4, "porche"), (8, 13, 4, 9, "porche")):
        m.nappe((x0, SOL, z0), (x0, SOL, z1), (x1, SOL, z1), (x1, SOL, z0), sol, 0, 0, lu=(x1 - x0) * (.5 if sol == "sol_bain" else 1), lv=(z1 - z0) * .5 if sol in ("porche", "sol_bain") else None,
                nx=math.ceil((x1 - x0) / 1.4), ny=math.ceil((z1 - z0) / 1.4))
        m.nappe((x0, PLAF, z1), (x0, PLAF, z0), (x1, PLAF, z0), (x1, PLAF, z1), "plafond", 0, 0, lv=(z1 - z0) * .5, nx=math.ceil((x1 - x0) / 1.4), ny=2)


def _pieds(m, x0, z0, x1, z1, y, tex="bois_trim", r=.06):
    for x in (x0, x1 - r):
        for z in (z0, z1 - r):
            m.boite((x, SOL, z), (x + r, y, z + r), tex, "onse", lv=.1)


def sejour(m):
    y = SOL
    # cuisine contre la cloison nord : réfrigérateur, évier et réchaud, placards, hotte
    z = 4.03
    m.nappe((.06, y + 1.72, z + .78), (.06, y, z + .78), (.90, y, z + .78), (.90, y + 1.72, z + .78), "frigo", 0, 0, .875, 1.75)
    m.nappe((.90, y + 1.72, z + .78), (.90, y, z + .78), (.90, y, z), (.90, y + 1.72, z), "flanc_a", .15, .05, lu=.7, lv=1.1)
    m.nappe((.06, y + 1.72, z), (.06, y + 1.72, z + .78), (.90, y + 1.72, z + .78), (.90, y + 1.72, z), "flanc_a", .2, .1, lu=.7, lv=.7)
    m.boite((.18, y + 1.72, z + .15), (.72, y + 2.05, z + .55), "caisse", "seh", lu=1, lv=1)
    yc = y + .90
    m.nappe((.98, yc - .04, z + .62), (.98, y, z + .62), (2.98, y, z + .62), (2.98, yc - .04, z + .62), "cuisine", 0, 0, lv=.9, nx=2)
    m.nappe((2.98, yc, z + .62), (2.98, y, z + .62), (2.98, y, z), (2.98, yc, z), "cuisine", .55, .1, lu=.4, lv=.6)
    m.nappe((.98, yc, z), (.98, yc, z + .66), (3.0, yc, z + .66), (3.0, yc, z), "plan_travail", 0, 0, lu=2, lv=.68, nx=2)
    m.nappe((.98, yc, z + .66), (.98, yc - .04, z + .66), (3.0, yc - .04, z + .66), (3.0, yc, z + .66), "bois_trim", 0, 0, lv=.05)
    m.nappe((.98, y + 2.35, z + .36), (.98, y + 1.60, z + .36), (1.98, y + 1.60, z + .36), (1.98, y + 2.35, z + .36), "cuisine", 0, .0, lu=1, lv=.8)
    for x, s in ((.98, -1), (1.98, 1)):
        q = ((x, y + 2.35, z), (x, y + 1.6, z), (x, y + 1.6, z + .36), (x, y + 2.35, z + .36))
        m.nappe(*(q if s < 0 else (q[3], q[2], q[1], q[0])), "cuisine", .55, .1, lu=.3, lv=.6)
    m.nappe((.98, y + 1.6, z + .36), (.98, y + 1.6, z), (1.98, y + 1.6, z), (1.98, y + 1.6, z + .36), "sombre", 0, 0, .2, .2)
    hb, hh, k = y + 1.65, y + 1.95, .22                                   # hotte
    m.nappe((2.0 + k, hh, z + .30), (2.0, hb, z + .58), (3.0, hb, z + .58), (3.0 - k, hh, z + .30), "acier", 0, 0, lu=1, lv=.25)
    for x, xi, s in ((2.0, 2.0 + k, -1), (3.0, 3.0 - k, 1)):
        q = ((xi, hh, z), (x, hb, z), (x, hb, z + .58), (xi, hh, z + .30))
        m.nappe(*(q if s < 0 else (q[3], q[2], q[1], q[0])), "acier", 0, 0, lu=.6, lv=.25)
    m.nappe((2.0, hb, z + .58), (2.0, hb, z), (3.0, hb, z), (3.0, hb, z + .58), "sombre", 0, 0, .2, .2)
    m.boite((2.0 + k, hh, z), (3.0 - k, PLAF, z + .30), "acier", "eos", lv=None)
    m.tube((2.38, yc + .03, z + .22), (2.38, yc + .20, z + .22), .11, 7, "email", r2=.08, lu=.5, lv=.5, dessus=("email", .05, .05, .2))
    for x, zz in ((1.86, .12), (1.90, .50)):
        m.tube((x, yc, z + zz), (x, yc + .09, z + zz), .04, 6, "email", lu=.3, lv=.3, dessus=("sombre", 0, 0, .07))
    m.boite((3.12, y, z + .05), (3.62, y + .50, z + .55), "caisse", "seoh", lu=1, lv=1)
    # canapé sous la fenêtre de l'ouest
    za, zb = 6.15, 8.05
    m.nappe((.92, y + .46, zb - .2), (.92, y + .05, zb - .2), (.92, y + .05, za + .2), (.92, y + .46, za + .2), "tissu", 0, .5, lu=2, lv=.4)
    m.nappe((.20, y + .46, zb - .2), (.92, y + .46, zb - .2), (.92, y + .46, za + .2), (.20, y + .46, za + .2), "tissu", 0, 0, lu=2, lv=1)
    m.nappe((.26, y + .92, zb - .2), (.34, y + .46, zb - .2), (.34, y + .46, za + .2), (.26, y + .92, za + .2), "tissu", 0, 0, lu=2, lv=.8)
    m.nappe((.04, y + .92, zb - .2), (.26, y + .92, zb - .2), (.26, y + .92, za + .2), (.04, y + .92, za + .2), "tissu", .1, .1, lu=1.8, lv=.2)
    for z0, z1 in ((za, za + .2), (zb - .2, zb)):
        m.boite((.04, y, z0), (.92, y + .64, z1), "tissu", "enhs", lu=.9, lv=.6)
    m.nappe((.30, y + .955, 7.3), (.95, y + .475, 7.3), (.95, y + .475, 6.75), (.30, y + .955, 6.75), "couverture", .7, .2, .55, .7)
    # table sous la fenêtre de la façade, deux chaises
    m.boite((2.1, y + .74, 8.10), (3.9, y + .79, 8.86), "bois_trim", "onsehb", sur={"h": ("plancher", .1, .25, 1.8, .76)})
    _pieds(m, 2.16, 8.16, 3.84, 8.80, y + .74)
    for x, s in ((1.45, 1), (4.10, -1)):
        m.boite((x, y + .44, 8.22), (x + .46, y + .49, 8.70), "bois_trim", "onsehb", sur={"h": ("plancher", .1, .3, .46, .46)})
        _pieds(m, x, 8.22, x + .46, 8.70, y + .44, r=.05)
        xd = x if s > 0 else x + .41
        for yy in (.62, .86):
            m.boite((xd, y + yy, 8.22), (xd + .05, y + yy + .14, 8.70), "bois_trim", "onseh", lv=.12)
        for zz in (8.22, 8.65):
            m.boite((xd, y + .49, zz), (xd + .05, y + 1.0, zz + .05), "bois_trim", "onse", lv=.1)
    m.tube((2.6, y + .79, 8.45), (2.6, y + .88, 8.45), .04, 6, "email", lu=.3, lv=.3, dessus=("sombre", 0, 0, .07))
    m.genre, m.nue = DECOUPE, True
    m.nappe((2.9, y + .80, 8.2), (2.9, y + .80, 8.75), (3.6, y + .80, 8.75), (3.6, y + .80, 8.2), "papiers")
    # patères, radio, tapis, ce qui traîne
    for x, h, z, s in ((6.5, 3.55, 4.035, -1), (.035, 3.5, 5.2, 0), (3.1, 3.45, 3.965, 1)):    # papier peint déchiré
        q = ((x - .4, h, z), (x - .4, h - .8, z), (x + .4, h - .8, z), (x + .4, h, z)) if s < 0 else ((x + .4, h, z), (x + .4, h - .8, z), (x - .4, h - .8, z), (x - .4, h, z))
        m.nappe(*(q if s else ((x, h, z + .4), (x, h - .8, z + .4), (x, h - .8, z - .4), (x, h, z - .4))), "dechirure")
    m.nappe((7.955, 3.0, 8.05), (7.955, 1.9, 8.05), (7.955, 1.9, 8.80), (7.955, 3.0, 8.80), "veste")
    for x0, z0, u in ((3.9, 7.0, 0), (6.6, 5.2, 1), (1.2, 5.0, 1)):
        m.nappe((x0, y + .010, z0), (x0, y + .010, z0 + 1), (x0 + 1, y + .010, z0 + 1), (x0 + 1, y + .010, z0), "desordre", u, 0, 1, 1)
    m.genre = PLEIN
    m.nappe((1.5, y + .012, 6.15), (1.5, y + .012, 7.45), (5.1, y + .012, 7.45), (5.1, y + .012, 6.15), "tapis", 0, 0, 3, 1, nx=3)
    m.nue = False
    m.boite((.12, y, 8.28), (.72, y + .55, 8.85), "caisse", "enh", lu=1, lv=1)
    m.boite((.18, y + .55, 8.40), (.66, y + .82, 8.66), "sombre", "eoh", sur={"h": ("plan_travail", 0, .02, .1, .1)})
    m.nappe((.66, y + .82, 8.40), (.66, y + .55, 8.40), (.18, y + .55, 8.40), (.18, y + .82, 8.40), "radio")


def chambre(m):
    y = SOL
    # grand lit, tête contre l'ouest
    yl, x1, z0, z1 = y + .48, 2.02, .98, 2.50
    m.nappe((0, yl, z1), (0, y, z1), (x1, y, z1), (x1, yl, z1), "lit_cote", 0, 0, lu=2, lv=.5)
    m.nappe((x1, yl, z1), (x1, y, z1), (x1, y, z0), (x1, yl, z0), "lit_cote", 0, 0, lu=1, lv=.5)
    m.nappe((x1, yl, z0), (x1, y, z0), (0, y, z0), (0, yl, z0), "lit_cote", 0, 0, lu=2, lv=.5)
    m.nappe((.0, yl + .06, z0 - .02), (.0, yl + .06, z1 + .02), (x1 + .02, yl + .06, z1 + .02), (x1 + .02, yl + .06, z0 - .02), "couverture", 0, 0, 2, 1, nx=2)
    for q in (((.55, z1 + .02), (x1 + .02, z1 + .02)), ((x1 + .02, z1 + .02), (x1 + .02, z0 - .02)), ((x1 + .02, z0 - .02), (.55, z0 - .02))):
        m.nappe((q[0][0], yl + .06, q[0][1]), (q[0][0], yl - .14, q[0][1]), (q[1][0], yl - .14, q[1][1]), (q[1][0], yl + .06, q[1][1]), "couverture", .6, .2, 1.3, .2)
    for a in (1.08, 1.80):
        m.boite((.08, yl + .06, a), (.50, yl + .20, a + .60), "oreiller", "nseoh", v=.36, sur={"h": ("oreiller", 0, 0, .75, .5)})
    m.boite((0, y, z0 - .06), (.05, y + 1.0, z1 + .06), "bois_trim", "ehns", lv=None, sur={"e": ("lit_cote", 0, .18, 1, .3)})
    # chevet et lanterne, commode sous l'angle nord
    m.boite((.05, y, 2.70), (.52, y + .55, 3.15), "lit_cote", "senh", lu=1, v=.18, lv=.3, sur={"h": ("plancher", .1, .3, .45, .45)})
    m.tube((.28, y + .55, 2.92), (.28, y + .80, 2.92), .07, 6, "acier", lu=.4, lv=.25, dessus=("acier", 0, 0, .2))
    m.boite((.10, y, .04), (1.75, y + .92, .52), "lit_cote", "seoh", lu=2, v=.19, lv=.31, ny=2, sur={"h": ("plancher", .1, .3, 1.6, .45), "s": ("lit_cote", 0, .19, 2, .31)})
    m.boite((.30, y + .92, .10), (.95, y + 1.22, .38), "caisse", "seoh", lu=1, lv=.6)
    m.genre, m.nue = DECOUPE, True
    m.nappe((1.02, 3.55, .012), (1.02, 2.80, .012), (1.90, 2.80, .012), (1.90, 3.55, .012), "papiers")
    m.nappe((3.7, 2.95, 3.955), (3.7, 1.85, 3.955), (2.95, 1.85, 3.955), (2.95, 2.95, 3.955), "veste")
    m.nappe((2.7, y + .010, 2.6), (2.7, y + .010, 3.6), (3.7, y + .010, 3.6), (3.7, y + .010, 2.6), "desordre", 0, 0, 1, 1)
    m.genre = PLEIN
    m.nappe((2.25, y + .012, 2.55), (3.45, y + .012, 2.55), (3.45, y + .012, .75), (2.25, y + .012, .75), "tapis", .6, 0, 1.8, 1)
    m.nue = False


def bain(m):
    y = SOL
    # baignoire contre le nord, rideau de douche
    x0, x1, z0, z1, h, e = 5.08, 6.90, .05, .84, .58, .07
    m.nappe((x0, y + h, z1), (x0, y, z1), (x1, y, z1), (x1, y + h, z1), "ceramique", 0, 0, lu=1, lv=.5)
    m.nappe((x1, y + h, z1), (x1, y, z1), (x1, y, z0), (x1, y + h, z0), "ceramique", 0, 0, lu=.6, lv=.5)
    for a, b, c, d in ((x0, x1, z1 - e, z1), (x0, x1, z0, z0 + e), (x0, x0 + e, z0 + e, z1 - e), (x1 - e, x1, z0 + e, z1 - e)):
        m.nappe((a, y + h, c), (a, y + h, d), (b, y + h, d), (b, y + h, c), "ceramique", .3, .1, lu=.3, lv=.05)
    i0, i1, j0, j1, f = x0 + e, x1 - e, z0 + e, z1 - e, y + .16
    m.nappe((i0, f, j0), (i0, f, j1), (i1, f, j1), (i1, f, j0), "ceramique", 0, .1, lu=1, lv=.38)
    for q in (((i0, j0), (i1, j0)), ((i1, j0), (i1, j1)), ((i1, j1), (i0, j1)), ((i0, j1), (i0, j0))):
        m.nappe((q[0][0], y + h, q[0][1]), (q[0][0], f, q[0][1]), (q[1][0], f, q[1][1]), (q[1][0], y + h, q[1][1]), "ceramique", 0, .08, lu=1, lv=.42)
    m.barre((5.06, 3.62, .88), (7.94, 3.62, .88), .03, .03, "galva", "gdhb", lv=.05)
    m.genre = DECOUPE
    for k in range(3):
        a, zz = 5.10 + k * .24, (.86, .92)
        m.nappe((a, 3.60, zz[k % 2]), (a, 1.62, zz[k % 2]), (a + .24, 1.62, zz[1 - k % 2]), (a + .24, 3.60, zz[1 - k % 2]), "rideau_bain", k * .33, 0, lu=.33, lv=2, dos=True)
    m.genre = PLEIN
    m.barre((5.12, y + .70, .45), (5.30, y + .70, .45), .05, .05, "galva", "gdhb", lv=.05, bouts=True)
    # lavabo et miroir contre l'est
    X = 7.97
    m.boite((X - .42, y + .70, 1.05), (X, y + .88, 1.65), "ceramique", "onsb", lv=.18, sur={"b": ("ceramique", 0, .1, .4, .3)})
    yh = y + .88
    for a, b, c, d in ((X - .42, X - .36, 1.05, 1.65), (X - .10, X, 1.05, 1.65), (X - .36, X - .10, 1.05, 1.12), (X - .36, X - .10, 1.58, 1.65)):
        m.nappe((a, yh, c), (a, yh, d), (b, yh, d), (b, yh, c), "ceramique", .3, .1, lu=.2, lv=.05)
    m.nappe((X - .36, yh - .12, 1.12), (X - .36, yh - .12, 1.58), (X - .10, yh - .12, 1.58), (X - .10, yh - .12, 1.12), "ceramique", .1, .15, lu=.3, lv=.3)
    for q in (((X - .36, 1.12), (X - .10, 1.12)), ((X - .10, 1.12), (X - .10, 1.58)), ((X - .10, 1.58), (X - .36, 1.58)), ((X - .36, 1.58), (X - .36, 1.12))):
        m.nappe((q[0][0], yh, q[0][1]), (q[0][0], yh - .12, q[0][1]), (q[1][0], yh - .12, q[1][1]), (q[1][0], yh, q[1][1]), "ceramique", 0, .1, lu=.4, lv=.1)
    m.boite((X - .28, y, 1.24), (X - .08, y + .70, 1.46), "ceramique", "ons", lu=.2)
    m.barre((X - .06, yh, 1.35), (X - .06, yh + .14, 1.35), .04, .04, "galva", "gdhb", haut=(1, 0, 0), lv=.05)
    m.barre((X - .05, yh + .14, 1.35), (X - .22, yh + .12, 1.35), .04, .035, "galva", "gdhb", lv=.05, bouts=True)
    m.nappe((X - .03, 3.10, 1.0), (X - .03, 2.35, 1.0), (X - .03, 2.35, 1.5), (X - .03, 3.10, 1.5), "miroir")
    # cuvette et réservoir
    z = 2.45
    m.boite((X - .20, y + .40, z - .22), (X, y + .88, z + .22), "ceramique", "onsh", lu=.5, lv=.48, sur={"h": ("ceramique", .2, .1, .4, .1)})
    m.tube((X - .44, y + .02, z), (X - .44, y + .40, z), .15, 8, "ceramique", r2=.22, lu=1, lv=.45)
    m.tube((X - .44, y + .40, z), (X - .44, y + .45, z), .235, 8, "plafond", lu=1, lv=.05, dessus=("plafond", 0, .2, .4))
    m.boite((X - .22, y + .02, z - .10), (X, y + .40, z + .10), "ceramique", "ns", lu=.2)
    # caillebotis, seau, papiers
    m.nue, m.genre = True, DECOUPE
    m.nappe((6.1, y + .010, 2.7), (6.1, y + .010, 3.7), (7.1, y + .010, 3.7), (7.1, y + .010, 2.7), "desordre", 1, 0, 1, 1)
    m.genre = PLEIN
    m.nappe((5.9, y + .014, 1.05), (5.9, y + .014, 1.65), (7.1, y + .014, 1.65), (7.1, y + .014, 1.05), "porche", 0, 0, lu=1.2, lv=.6)
    m.nue = False
    m.tube((5.35, y, 1.25), (5.35, y + .32, 1.25), .13, 8, "email", r2=.17, lu=.5, lv=.5, dessus=("eau", .12, .12, .35))


def atelier(m):
    """Atelier et réserve : caisses, pneus, bidons ; les établis, étagères et rangements viennent s'y poser."""
    y = SOL
    c = lambda a, b, f, u=0: m.boite(a, b, "caisse", f, lu=1, lv=1)  # noqa: E731
    c((12.15, y, 4.12), (12.90, y + .75, 4.87), "os"), c((12.25, y + .75, 4.20), (12.80, y + 1.25, 4.72), "os")
    m.nappe((12.15, y + .75, 4.12), (12.15, y + .75, 4.87), (12.90, y + .75, 4.87), (12.90, y + .75, 4.12), "caisse")
    m.nappe((12.25, y + 1.25, 4.20), (12.25, y + 1.25, 4.72), (12.80, y + 1.25, 4.72), (12.80, y + 1.25, 4.20), "caisse")
    for i, (dx, dz) in enumerate(((0, 0), (.04, -.03), (-.03, .02))):    # pile de pneus
        m.tube((12.5 + dx, y + .19 * i, 8.45 + dz), (12.5 + dx, y + .19 * i + .18, 8.45 + dz), .36, 10, "pneu", lu=2, lv=.18, dessus=None if i < 2 else ("pneu", 0, 0, .25))
    m.tube((12.47, y + .571, 8.47), (12.47, y + .572, 8.47), .19, 8, "sombre", lu=.2, lv=.1, dessus=("sombre", 0, 0, .2))
    m.tube((12.5, y, 7.45), (12.5, y + .92, 7.45), .32, 10, "baril", lu=2, lv=.9, dessus=("eau", 0, 0, .625))
    m.boite((11.45, y, 8.35), (11.90, y + .46, 8.62), "jerrican", "nsoh", lu=.5, lv=.5)
    m.boite((11.50, y, 8.68), (11.95, y + .46, 8.95), "jerrican", "noh", lu=.5, lv=.5)
    # réserve : pile de caisses, sacs
    c((12.10, y, .08), (12.88, y + .78, .86), "sho"), c((12.18, y + .78, .12), (12.76, y + 1.36, .72), "sho")
    m.boite((8.08, y, .08), (8.92, y + .34, .62), "sac", "seh", lv=.5)
    m.boite((8.16, y + .34, .10), (8.80, y + .64, .58), "sac", "seh", u=.5, lv=.5)
    m.genre, m.nue = DECOUPE, True
    for x0, z0, u in ((9.6, 6.6, 1), (10.0, 2.3, 0), (10.9, 5.3, 1)):
        m.nappe((x0, y + .010, z0), (x0, y + .010, z0 + 1), (x0 + 1, y + .010, z0 + 1), (x0 + 1, y + .010, z0), "desordre", u, 0, 1, 1)
    m.nappe((8.04, 3.60, 5.0), (8.04, 2.85, 5.0), (8.04, 2.85, 4.1), (8.04, 3.60, 4.1), "papiers", 0, 0, 1, .75)
    m.genre, m.nue = PLEIN, False


def lampes(m):
    for i, (x, _, z) in enumerate(LAMPES):
        if x < 8:                                                        # plafonniers
            m.boite((x - .25, PLAF - .08, z - .25), (x + .25, PLAF, z + .25), "bois_trim", "onse", lv=.08)
            yy, r = PLAF - .08, .25
        else:                                                            # abat-jour de tôle
            m.tube((x, PLAF - .30, z), (x, PLAF - .14, z), .24, 8, "email", r2=.06, lu=.5, lv=.3)
            m.barre((x, PLAF - .14, z), (x, PLAF, z), .02, .02, "sombre", "gdhb", haut=(1, 0, 0), lv=.05)
            yy, r = PLAF - .28, .15
        m.lumiere = True
        m.nappe((x - r, yy, z + r), (x - r, yy, z - r), (x + r, yy, z - r), (x + r, yy, z + r), "lampe")
        m.lumiere = False


def porte(t, ouverte):
    """Battant plein, renforcé ; charnière à droite vue de dehors, s'ouvre vers dehors."""
    m = Modele(t)
    z0, z1 = .01, .08
    m.nappe((0, 2, z1), (0, 0, z1), (1, 0, z1), (1, 2, z1), "porte_maison")
    m.dedans = not ouverte
    m.nappe((1, 2, z0), (1, 0, z0), (0, 0, z0), (0, 2, z0), "porte_maison")
    m.dedans = False
    for p, q in (((0, 2), (0, 0)), ((1, 0), (1, 2)), ((1, 2), (0, 2))):
        m.nappe((q[0], q[1], z0), (q[0], q[1], z1), (p[0], p[1], z1), (p[0], p[1], z0), "bois_trim", 0, 0, lv=.1)
    m.barre((.11, .88, z1 + .05), (.11, 1.10, z1 + .05), .035, .035, "galva", "gdhb", haut=(0, 0, 1), lv=.05)
    if ouverte:
        m.bouger(0, rot("y", 96), pivot=(1, 0, .09))
    B.placer(m, 0, "south", PORTE[0], SOL, (L, P))
    return m.f


def corps(t):
    m = Modele(t, 2.5)
    for f in (murs, volets, toit, galerie, abords):
        f(m)
    for n, (x, y, z), face, l in FENETRES:
        a = {"south": x, "north": L - x - l, "west": z, "east": P - z - l}[face]
        B.cadre_dehors(m, face, a, y, a + l, y + 1, E, (L, P), "moulure", .09, .04)
    B.cadre_dehors(m, "south", PORTE[0], SOL, PORTE[0] + 1, SOL + 2, E, (L, P), "moulure", .10, .04)
    m.dedans = True
    for f in (coques, sejour, chambre, bain, atelier, lampes):
        f(m)
    for _, pos, face, l in FENETRES:
        B.cadre_dedans(m, face, pos, l, (L, P), rideaux=pos[0] < 8)
    m.dedans = False
    return m.f


# ------------------------------------------------------------------------------------------------ de loin
def _boite_murs(m, k, yb=0.0):
    """Quatre murs et deux pignons ; k : points d'image par bloc, réduits."""
    for a, b in (((-E, P + E), (L + E, P + E)), ((L + E, -E), (-E, -E)), ((-E, -E), (-E, P + E)), ((L + E, P + E), (L + E, -E))):
        d = math.dist(a, b)
        m.nappe((a[0], MUR, a[1]), (a[0], yb, a[1]), (b[0], yb, b[1]), (b[0], MUR, b[1]), "bardage", 0, 0, lu=d * k, lv=(MUR - yb) * k, nx=math.ceil(d / m.maxi))
    B.pignon(m, lambda a, h: (-E, MUR + h, a), 0, P, MONT, "bardage", echelle=k)
    B.pignon(m, lambda a, h: (L + E, MUR + h, P - a), 0, P, MONT, "bardage", echelle=k)


def _ouvertures(m, pr):
    for _, (x, y, z), face, l in FENETRES:
        n0 = len(m.f)
        m.nappe((-.07, 1.07, pr), (-.07, -.07, pr), (l + .07, -.07, pr), (l + .07, 1.07, pr), "fenetre_loin", 0, 0, 2, 1)
        B.placer(m, n0, face, {"south": x, "north": L - x - l, "west": z, "east": P - z - l}[face], y, (L, P))
    m.nappe((6, 3, P + pr), (6, 1, P + pr), (7, 1, P + pr), (7, 3, P + pr), "porte_maison")


def loin(t):
    m = Modele(t, 6.9)
    _boite_murs(m, .5, 1)
    for a, b in (((-E, P + E), (L + E, P + E)), ((L + E, -E), (-E, -E)), ((-E, -E), (-E, P + E)), ((L + E, P + E), (L + E, -E))):
        d = math.dist(a, b)
        m.nappe((a[0], 1, a[1]), (a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], 1, b[1]), "pierre", 0, 0, lu=d * .45)
    _ouvertures(m, E + .03)
    for n, (x, y, z), face, l in FENETRES:
        if l > 1:
            n0 = len(m.f)
            for a in (-.56, l + .08):
                m.nappe((a, 1.06, .1), (a, -.06, .1), (a + .48, -.06, .1), (a + .48, 1.06, .1), "volet")
            B.placer(m, n0, face, {"south": x, "north": L - x - l, "west": z, "east": P - z - l}[face], y, (L, P))
    for x, s in ((-E - .04, -1), (L + E + .04, 1)):
        q = ((x, 6.25, 4.0), (x, 5.0, 4.0), (x, 5.0, 5.0), (x, 6.25, 5.0))
        m.nappe(*(q if s < 0 else (q[3], q[2], q[1], q[0])), "grenier")
    B.toit_deux_pans(m, 0, L, 0, P, MUR, MONT, "bardeaux", nx=3, echelle=.5, faitage=False)
    x0, x1, z0, z1 = GAL
    m.boite((x0, 0, z0), (x1, 1, z1), "jupe", "seo", lu=4, lv=.75, sur=None)
    m.nappe((x0, 1, z0), (x0, 1, z1), (x1, 1, z1), (x1, 1, z0), "porche", lu=4, lv=1)
    a, b = x0 - .25, x1 + .25
    m.nappe((a, 3.98, z0), (a, 3.52, z1 + .3), (b, 3.52, z1 + .3), (b, 3.98, z0), "bardeaux", 0, 0, lu=4, lv=1)
    m.nappe((a, 3.44, z1 + .3), (a, 3.9, z0), (b, 3.9, z0), (b, 3.44, z1 + .3), "mur_brut", 0, 0, lu=4, lv=1)
    m.nappe((a, 3.54, z1 + .3), (a, 3.40, z1 + .3), (b, 3.40, z1 + .3), (b, 3.54, z1 + .3), "moulure", 0, 0, lu=4)
    for x in (2.5, 4.5, 8.5, 10.5):
        for s in (1, -1):
            B.montant(m, (x - .09 * s, 10.5), (x + .09 * s, 10.5), 1, 3.45, "moulure", 1), B.montant(m, (x, 10.5 + .09 * s), (x, 10.5 - .09 * s), 1, 3.45, "moulure", 1)
    for c, d in ((2.5, 4.5), (8.5, 10.5)):
        for y0, y1 in ((1.92, 2.04), (1.14, 1.22)):
            m.nappe((c, y1, 10.5), (c, y0, 10.5), (d, y0, 10.5), (d, y1, 10.5), "moulure", dos=True)
        for i in range(1, 6):
            x = c + (d - c) * i / 6
            B.montant(m, (x - .04, 10.5), (x + .04, 10.5), 1.18, 1.95, "moulure", 1)
    for y, zc in ((1.0, z1 + .5), (.5, z1 + 1.0)):
        m.boite((5, 0, z1), (8, y, zc), "porche", "hseo", lu=2, lv=.5)
    m.boite((2.05, 5.9, 3.3), (2.95, 8.8, 4.2), "pierre", "nseoh", lu=1, lv=1)
    m.tube((2.5, 8.8, 3.75), (2.5, 9.25, 3.75), .17, 5, "acier", lu=1, lv=.25, dessus=("sombre", 0, 0, .25))
    m.tube((11.2, 7.1, 3.6), (11.2, 9.3, 3.6), .03, 3, "galva", long=True)
    m.tube((12.35, 0, 9.55), (12.35, .92, 9.55), .32, 6, "baril", lu=2, lv=.9, dessus=("eau", 0, 0, .625))
    m.nappe((12.6, .95, -.62), (12.6, 0, -.62), (8.4, 0, -.62), (8.4, .95, -.62), "buches", 0, 0, lu=3, lv=.75)
    m.nappe((12.75, 1.22, -.08), (12.75, .98, -.80), (8.25, .98, -.80), (8.25, 1.22, -.08), "tole", 0, 0, lu=2, lv=.75)
    m.genre = DECOUPE
    m.nappe((10.7, 9.35, 3.6), (10.7, 8.85, 3.6), (11.7, 8.85, 3.6), (11.7, 9.35, 3.6), "antenne", dos=True)
    m.genre = PLEIN
    return m.f


def horizon(t):
    m = Modele(t, 14.5)
    for a, b in (((-E, P + E), (L + E, P + E)), ((L + E, -E), (-E, -E)), ((-E, -E), (-E, P + E)), ((L + E, P + E), (L + E, -E))):
        m.nappe((a[0], MUR, a[1]), (a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], MUR, b[1]), "bardage", 0, 0, lu=2, lv=2)
    for x, s in ((-E, 1), (L + E, -1)):
        q = [(x, MUR + MONT, P / 2), (x, MUR, 0), (x, MUR, P), (x, MUR + MONT, P / 2)]
        m.face(q if s > 0 else [q[0], q[2], q[1], q[3]], [(1, 0), (0, 2), (2, 2), (1, 0)], "bardage")
    f, yb, d = MUR + MONT + .14, MUR - .2, .45
    m.nappe((-.4, f, P / 2), (-.4, yb, P + d), (L + .4, yb, P + d), (L + .4, f, P / 2), "bardeaux", 0, 0, lu=4, lv=2)
    m.nappe((L + .4, f, P / 2), (L + .4, yb, -d), (-.4, yb, -d), (-.4, f, P / 2), "bardeaux", 0, 0, lu=4, lv=2)
    _ouvertures(m, E + .06)
    x0, x1, z0, z1 = GAL
    m.nappe((x0, 3.98, z0), (x0, 3.45, z1 + .3), (x1, 3.45, z1 + .3), (x1, 3.98, z0), "bardeaux", 0, 0, lu=2, lv=1, dos=True)
    m.boite((x0, 0, z0), (x1, 1, z1), "jupe", "seoh", lu=2, lv=.75)
    m.boite((2.05, 5.9, 3.3), (2.95, 8.8, 4.2), "pierre", "nseo", lu=1, lv=1)
    return m.f


# ------------------------------------------------------------------------------------------------ cases : ce qui s'ajoute aux parois, au sol et au plafond
def cases(g):
    for x in range(GAL[0], GAL[1]):                                      # galerie, poteaux, garde-corps, marches
        for z in range(GAL[2], GAL[3]):
            g.ajoute((x, 0, z), "plein")
            g.ombre.add((x, 0, z))
            g.mur((x, 0, z), "up")
    for x in (2, 4, 8, 10):
        for y in (1, 2, 3):
            g.ajoute((x, y, 10), "poteau")
    for x in (2, 3, 4, 8, 9, 10):
        g.ajoute((x, 1, 10), "grille_x")
    for x in (2, 10):
        g.ajoute((x, 1, 9), "grille_z")
    for x in (5, 6, 7):
        g.ajoute((x, 0, 11), "marche_s")
    # le toit : on marche dessus, on ne passe pas au travers
    for z in range(-1, P + 1):
        h = MUR + MONT - abs(z + .5 - P / 2) * MONT / (P / 2)
        for x in range(-1, L + 1):
            bout = x in (-1, L)
            for y in range(4, math.ceil(h)):
                if y < h - 2.2 or (bout and y > h):
                    continue
                if bout or z in (-1, P):                                 # débords : la planche seule
                    continue
                g.ajoute((x, y, z), "plein" if h - y > .75 else "demi" if h - y > .2 else "vide")
    for y in range(6, 9):
        g.ajoute((2, y, 3), "plein")
    # dehors : tonneau, bois ; dedans : ce qui ne bouge pas
    g.ajoute((12, 0, 9), "plein")
    for x in range(8, 13):
        g.ajoute((x, 0, -1), "plein")
    for c, f in {(0, 1, 4): "plein", (0, 2, 4): "plein", (1, 1, 4): "plein", (2, 1, 4): "plein", (3, 1, 4): "demi", (0, 1, 6): "demi", (0, 1, 7): "demi", (0, 1, 8): "demi", (2, 1, 8): "plein", (3, 1, 8): "plein",
                 (1, 1, 8): "demi", (4, 1, 8): "demi", (0, 1, 0): "plein", (1, 1, 0): "plein", (0, 1, 1): "demi", (1, 1, 1): "demi", (0, 1, 2): "demi", (1, 1, 2): "demi", (0, 1, 3): "demi",
                 (5, 1, 0): "demi", (6, 1, 0): "demi", (7, 1, 1): "plein", (7, 1, 2): "demi", (12, 1, 4): "plein", (12, 1, 8): "demi", (12, 1, 7): "plein", (11, 1, 8): "demi",
                 (12, 1, 0): "plein", (8, 1, 0): "demi"}.items():
        g.ajoute(c, f)
