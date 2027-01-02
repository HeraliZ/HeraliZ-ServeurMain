"""Le garage : bois goudronné, toit de tôle à deux pans, grande porte à sections, porte de service.

Dedans x 0 à 7, z 0 à 8, sol de béton au ras du terrain (y 0), plafond de planches à y 3,5 ; la grande porte regarde le sud. Le jeu le pose à gauche ou à droite du terrain, porte
vers l'allée (« emplacements »)."""
import math
import sys

import batiment as B
from formes3d import DECOUPE, PLEIN, Modele, rot

ICI = sys.modules[__name__]
NOM, FICHE, PREFIXE, HAUT = "garage", "garage.json", "garage_", 4
L, P, SOL, PLAF, E = 7, 8, 0, 3.5, .05
MUR, MONT = 3.75, 1.9
CADRE = "moulure"
ORIGINE = {"gauche": ((2, 1, 24), 3), "droite": ((28, 1, 18), 1)}        # place de la case (0, 0, 0), quarts de tour
FENETRES = (("f1", (0, 1, 3), "west", 2), ("f2", (6, 1, 2), "east", 2))
GRANDE = (1, 0, 7)
PORTES = (("grande_porte", GRANDE, "south", 5, 3), ("porte", (6, 0, 5), "east", 1, 2))
CLOISONS, COUPES, EPAIS = (), {}, ()
LAMPES = ((1.5, 3.4, 2.5), (5.5, 3.4, 2.5), (.5, 2.75, 6.5), (6.5, 2.75, 6.5))
PLACES = (("r1", "rangement", (0, 0, 0), "south", (1, 1)), ("r2", "rangement", (6, 0, 0), "south", (1, 1)), ("e1", "etagere", (2, 0, 0), "south", (2, 1)), ("v1", "vehicule", (2, 0, 2), "south", (3, 5)))
BOITIER, ALARMES = ((0, 1, 8), "south"), (((6, 3, 8), "south"),)
PLAN = PLAN_INT = REAPPARITION = None


def murs(m):
    yb = .15
    tr = lambda f: B.trous(ICI, f, E, MUR)  # noqa: E731
    for f, a, b in (("south", (-E, P + E), (L + E, P + E)), ("north", (L + E, -E), (-E, -E)), ("west", (-E, -E), (-E, P + E)), ("east", (L + E, P + E), (L + E, -E))):
        d = math.dist(a, b)
        t = [(p, q, r, min(s, MUR - yb)) for p, q, r, s in tr(f)]
        m.nappe((a[0], MUR, a[1]), (a[0], yb, a[1]), (b[0], yb, b[1]), (b[0], MUR, b[1]), "bois_noir", .1, 0, nx=4, ny=2, trous=t)
        # socle de béton, interrompu aux portes
        nx, nz = (a[1] - b[1]) / d * .05, (b[0] - a[0]) / d * .05
        o = sorted((p - .1, r + .1) for p, q, r, s in tr(f) if s > MUR - .2)
        bords = [0] + [v for c in o for v in c] + [d]
        for p, q in zip(bords[::2], bords[1::2]):
            A, C = ((a[0] + (b[0] - a[0]) * v / d + nx, a[1] + (b[1] - a[1]) * v / d + nz) for v in (p, q))
            n = math.ceil((q - p) / 2.9)
            m.nappe((A[0], .18, A[1]), (A[0], 0, A[1]), (C[0], 0, C[1]), (C[0], .18, C[1]), "beton", p, .4, lv=.18, nx=n)
            m.nappe((A[0] - nx, .18, A[1] - nz), (A[0], .18, A[1]), (C[0], .18, C[1]), (C[0] - nx, .18, C[1] - nz), "beton", p, .4, lv=.05, nx=n)
    for z, s in ((P + E, 1), (-E, -1)):                                  # pignons : bande claire à la base
        B.pignon(m, lambda a, h: (a if s > 0 else L - a, MUR + h, z), 0, L, MONT, "bois_noir")  # noqa: B023
        q = ((0, MUR + .09, z + s * .03), (0, MUR - .09, z + s * .03), (L, MUR - .09, z + s * .03), (L, MUR + .09, z + s * .03))
        m.nappe(*(q if s > 0 else (q[3], q[2], q[1], q[0])), "moulure", lu=6, lv=.125)
    # cornières
    for x, sx in ((-E, -1), (L + E, 1)):
        for z, sz in ((-E, -1), (P + E, 1)):
            a, b = x + sx * .03, z + sz * .03
            for c, d in (((x - sx * .13, b), (a, b)), ((a, b), (a, z - sz * .13))):
                g, h = (c, d) if sx * sz > 0 else (d, c)
                for i in range(2):
                    y0, y1 = (.18, 1.95)[i], (1.95, MUR)[i]
                    m.face([(g[0], y1, g[1]), (g[0], y0, g[1]), (h[0], y0, h[1]), (h[0], y1, h[1])], [(1.9, 0), (.05, 0), (.05, .125), (1.9, .125)], "moulure")


def toit(m):
    n0 = len(m.f)
    B.toit_deux_pans(m, 0, P, 0, L, MUR, MONT, "tole", d=.40, dx=.35, ep=.10, rive="moulure", sous="mur_brut", nx=3, faitage=True)
    m.bouger(n0, rot("y", -90), (L, 0, 0))                               # faîtage du nord au sud
    p, zm = MONT / (L / 2), L / 2
    Y = lambda x: MUR + MONT + .10 + .03 - abs(x - zm) * p  # noqa: E731
    m.nue = True
    m.nappe((5.0, Y(5.0), 5.4), (6.5, Y(6.5), 5.5), (6.4, Y(6.4), 3.9), (4.9, Y(4.9), 3.8), "tole_mur", 0, 0, lu=1.6, lv=1.6)
    m.nappe((1.6, Y(1.6), 2.0), (.5, Y(.5), 2.1), (.6, Y(.6), 3.3), (1.7, Y(1.7), 3.2), "rustine", 0, 0, lu=1, lv=.75)
    m.nue = False
    m.boite((3.25, 5.45, 2.2), (3.75, 5.95, 2.7), "acier", "nseo", lv=.25, lu=.5)
    m.boite((3.17, 5.95, 2.12), (3.83, 6.02, 2.78), "acier", "nseohb", lv=.07)


def abords(m):
    """Bec de gaz au-dessus de la porte, pneus, tas de tôles, butoirs."""
    n0 = len(m.f)
    m.boite((3.1, 3.16, E), (3.9, 3.30, E + .30), "acier", "eoh", lv=.1)
    m.nappe((3.1, 3.30, E + .30), (3.1, 3.16, E + .30), (3.9, 3.16, E + .30), (3.9, 3.30, E + .30), "acier", lv=.14)
    m.lumiere = True
    m.nappe((3.1, 3.16, E + .30), (3.1, 3.16, E), (3.9, 3.16, E), (3.9, 3.16, E + .30), "lampe", .1, .1, .3, .3)
    m.lumiere = False
    B.placer(m, n0, "south", dim=(L, P))
    for i in range(3):
        m.tube((-.50, .19 * i, 1.2 + .03 * i), (-.50, .19 * i + .18, 1.2 + .03 * i), .36, 10, "pneu", lu=2, lv=.18, dessus=("pneu", 0, 0, .25) if i == 2 else None)
    m.tube((-.50, .571, 1.26), (-.50, .572, 1.26), .19, 8, "sombre", lu=.2, lv=.1, dessus=("sombre", 0, 0, .2))
    m.nappe((6.4, 1.9, -.10), (6.4, 0, -.55), (4.5, 0, -.55), (4.5, 1.9, -.10), "tole", 0, .1, lu=1.9, lv=1.9, dos=True)
    m.nappe((4.9, 1.5, -.18), (4.9, 0, -.72), (3.3, 0, -.72), (3.3, 1.5, -.18), "tole_mur", 0, .1, lu=1.6, lv=1.5, dos=True)
    m.tube((1.1, 0, -.45), (1.1, .92, -.45), .32, 10, "baril", lu=2, lv=.9, dessus=("eau", 0, 0, .625))
    m.nue = True
    for face, x, y, l, h, tex, a in (("west", 6.3, 1.7, 1.0, .75, "contreplaque", -3), ("north", 2.0, 2.3, 1.1, .8, "rustine", 2)):
        k = len(m.f)
        m.nappe((-l / 2, h / 2, 0), (-l / 2, -h / 2, 0), (l / 2, -h / 2, 0), (l / 2, h / 2, 0), tex)
        m.bouger(k, rot("z", a), (x, y, E + .045))
        B.placer(m, k, face, dim=(L, P))
    m.nue = False
    # petite rampe de béton devant la grande porte
    m.nappe((.8, .015, P), (.8, .015, P + .9), (6.2, .015, P + .9), (6.2, .015, P), "dalle", 0, 0, lv=.9, nx=3)


def dedans(m):
    m.dedans = True
    tr = lambda f: B.trous_dedans(ICI, f, PLAF)  # noqa: E731
    for f, g, d, n in (("north", (0, 0), (L, 0), 5), ("south", (L, P), (0, P), 5), ("west", (0, P), (0, 0), 5), ("east", (L, 0), (L, P), 5)):
        m.nappe((g[0], PLAF, g[1]), (g[0], 0, g[1]), (d[0], 0, d[1]), (d[0], PLAF, d[1]), "mur_brut", 0, 0, lv=3, nx=n, ny=2, trous=tr(f))
    m.nappe((0, .015, 0), (0, .015, P), (L, .015, P), (L, .015, 0), "dalle", 0, 0, nx=4, ny=8)
    m.nappe((0, PLAF, P), (0, PLAF, 0), (L, PLAF, 0), (L, PLAF, P), "mur_brut", 0, 0, lv=6, nx=5, ny=5)
    for z in (1.6, 4.0):                                                 # entraits
        m.barre((0, 3.40, z), (L, 3.40, z), .16, .20, "planche", "gdb", lv=.2)
    for x in (.62, 6.38):                                                # glissières de la grande porte
        m.barre((x, 3.20, 2.6), (x, 3.20, 7.9), .05, .07, "galva", "gdb", lv=.1)
        m.barre((x, 0, 7.93), (x, 3.2, 7.93), .05, .05, "galva", "gdhb", haut=(0, 0, 1), lv=.1)
    for x, s in ((.02, 1), (6.98, -1)):                                  # appliques, hors du chemin de la grande porte
        a, b = sorted((x, x + s * .16))
        m.boite((a, 2.70, 6.25), (b, 2.90, 6.75), "acier", "nsh" + ("e" if s > 0 else "o"), lv=.2)
        m.lumiere = True
        m.nappe((a, 2.70, 6.75), (a, 2.70, 6.25), (b, 2.70, 6.25), (b, 2.70, 6.75), "lampe", .1, .1, .1, .3)
        m.lumiere = False
    for x, _, z in LAMPES[:2]:                                           # abat-jour
        m.tube((x, 3.14, z), (x, 3.28, z), .26, 8, "email", r2=.07, lu=.5, lv=.3)
        m.barre((x, 3.28, z), (x, 3.5, z), .02, .02, "sombre", "gdhb", haut=(1, 0, 0), lv=.05)
        m.lumiere = True
        m.nappe((x - .16, 3.16, z + .16), (x - .16, 3.16, z - .16), (x + .16, 3.16, z - .16), (x + .16, 3.16, z + .16), "lampe")
        m.lumiere = False
    # coin de mécanique : caisses, bidons, pneus, palan, outils au mur
    m.boite((.10, 0, 1.35), (.86, .76, 2.11), "caisse", "nseh", lu=1, lv=1)
    m.boite((.14, .76, 1.45), (.66, 1.22, 1.97), "caisse", "nseh", lu=1, lv=1)
    for z in (2.35, 2.72):
        m.boite((.14, 0, z), (.58, .46, z + .26), "jerrican", "nseh", lu=.5, lv=.5)
    for i in range(3):
        m.tube((.48, .19 * i, 6.5 - .03 * i), (.48, .19 * i + .18, 6.5 - .03 * i), .36, 10, "pneu", lu=2, lv=.18, dessus=("pneu", 0, 0, .25) if i == 2 else None)
    m.tube((.48, .571, 6.44), (.48, .572, 6.44), .19, 8, "sombre", lu=.2, lv=.1, dessus=("sombre", 0, 0, .2))
    m.tube((6.55, 0, 7.45), (6.55, .92, 7.45), .32, 10, "baril", lu=2, lv=.9, dessus=("eau", 0, 0, .625))
    for x, h in ((2.35, 2.75), (3.15, 2.70)):                            # roues accrochées au mur du fond, palan
        m.tube((x, h, .02), (x, h, .20), .36, 10, "pneu", lu=2, lv=.18, dessus=("pneu", 0, 0, .25))
        m.tube((x, h, .201), (x, h, .202), .19, 8, "sombre", lu=.2, lv=.1, dessus=("sombre", 0, 0, .2))
    m.boite((3.38, 3.02, 3.90), (3.62, 3.30, 4.12), "acier", "nseob", lv=.25)
    m.barre((3.5, 3.02, 4.01), (3.5, 2.45, 4.01), .03, .03, "galva", "gdhb", haut=(1, 0, 0), lv=.05)
    m.boite((3.44, 2.33, 3.95), (3.56, 2.46, 4.07), "email", "nseohb", lv=.1)
    m.genre, m.nue = DECOUPE, True
    m.nappe((.045, 2.6, 6.1), (.045, 1.5, 6.1), (.045, 1.5, 5.35), (.045, 2.6, 5.35), "veste")
    for x0, z0, u in ((1.3, 6.3, 1), (4.9, 1.2, 0), (1.0, 3.6, 1)):
        m.nappe((x0, .030, z0), (x0, .030, z0 + 1), (x0 + 1, .030, z0 + 1), (x0 + 1, .030, z0), "desordre", u, 0, 1, 1)
    m.genre, m.nue = PLEIN, False
    m.dedans = False


def porte(t, ouverte):
    """Porte de service, à l'est : pleine, charnière à droite, s'ouvre vers dehors."""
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
    B.placer(m, 0, "east", P - 5 - 1, 0, (L, P))
    return m.f


def grande_porte(t, ouverte):
    """Quatre sections de 5 blocs ; ouverte, elle est à plat sous le plafond."""
    m = Modele(t, 2.5)
    n = 4
    for i in range(n):
        y0, y1 = 3 * i / n, 3 * (i + 1) / n
        for x0, x1, mir in ((-.04, 2.5, False), (2.5, 5.04, True)):  # un peu plus large que la baie : pas un jour sur les bords
            m.nappe((x0, y1 + .05 * (i == n - 1), 0), (x0, y0, 0), (x1, y0, 0), (x1, y1 + .05 * (i == n - 1), 0), "porte_garage", 0, 0, lu=2.5, lv=.75, miroir=mir)
    m.dedans = not ouverte
    m.nappe((5.04, 3.05, -.05), (5.04, 0, -.05), (-.04, 0, -.05), (-.04, 3.05, -.05), "tole_mur", 0, 0, lu=4, lv=3, ny=2)
    m.dedans = False
    m.barre((2.2, .55, .04), (2.8, .55, .04), .05, .05, "galva", "ghb", lv=.05)
    m.nappe((0, 0, 0), (0, 0, -.05), (5, 0, -.05), (5, 0, 0), "caoutchouc", lv=.05)
    if ouverte:
        m.dedans = True
        for f in m.f:
            f.dedans = True
        m.bouger(0, rot("x", -90), (0, 3.27, -.05))
        m.bouger(0, d=(0, 0, -3.1))
        m.dedans = False
    m.bouger(0, d=(GRANDE[0], 0, P - .02))
    return m.f


def corps(t):
    m = Modele(t, 2.5)
    for f in (murs, toit, abords):
        f(m)
    for n, (x, y, z), face, l in FENETRES:
        a = {"west": z, "east": P - z - l}[face]
        B.cadre_dehors(m, face, a, y, a + l, y + 1, E, (L, P), "moulure", .09, .05)
    B.cadre_dehors(m, "south", 1, 0, 6, 3, E, (L, P), "moulure", .14, .05)
    B.cadre_dehors(m, "east", P - 6, 0, P - 5, 2, E, (L, P), "moulure", .10, .05)
    m.f = [f for f in m.f if f.p[:, 1].max() > .004]                     # seuils de porte : dans la terre
    dedans(m)
    m.dedans = True
    for _, pos, face, l in FENETRES:
        B.cadre_dedans(m, face, pos, l, (L, P), rideaux=False)
    m.dedans = False
    return m.f


# ------------------------------------------------------------------------------------------------ de loin
def _murs_loin(m, k):
    for a, b in (((-E, P + E), (L + E, P + E)), ((L + E, -E), (-E, -E)), ((-E, -E), (-E, P + E)), ((L + E, P + E), (L + E, -E))):
        d = math.dist(a, b)
        m.nappe((a[0], MUR, a[1]), (a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], MUR, b[1]), "bois_noir", 0, 0, lu=d * k, lv=MUR * k)


def _percees(m, pr):
    for _, (x, y, z), face, l in FENETRES:
        n0 = len(m.f)
        m.nappe((-.07, 1.07, pr), (-.07, -.07, pr), (l + .07, -.07, pr), (l + .07, 1.07, pr), "fenetre_loin", 0, 0, 2, 1)
        B.placer(m, n0, face, {"west": z, "east": P - z - l}[face], y, (L, P))
    n0 = len(m.f)
    m.nappe((2, 2, pr), (2, 0, pr), (3, 0, pr), (3, 2, pr), "porte_maison")
    B.placer(m, n0, "east", dim=(L, P))


def loin(t):
    m = Modele(t, 6.9)
    _murs_loin(m, .5)
    for z, s in ((P + E, 1), (-E, -1)):
        B.pignon(m, lambda a, h: (a if s > 0 else L - a, MUR + h, z), 0, L, MONT, "bois_noir", echelle=.5)  # noqa: B023
    n0 = len(m.f)
    B.toit_deux_pans(m, 0, P, 0, L, MUR, MONT, "tole", d=.40, dx=.35, ep=.10, nx=2, echelle=.5, faitage=False)
    m.bouger(n0, rot("y", -90), (L, 0, 0))
    _percees(m, E + .03)
    for i in range(2):
        for x0, x1, mir in ((1, 3.5, False), (3.5, 6, True)):
            m.nappe((x0, 1.5 * i + 1.5, P + .09), (x0, 1.5 * i, P + .09), (x1, 1.5 * i, P + .09), (x1, 1.5 * i + 1.5, P + .09), "porte_garage", 0, 0, lu=2.5, lv=.75, miroir=mir)
    m.boite((3.25, 5.3, 2.2), (3.75, 6.0, 2.7), "acier", "nseoh", lv=.25, lu=.5)
    m.tube((1.1, 0, -.45), (1.1, .92, -.45), .32, 6, "baril", lu=2, lv=.9, dessus=("eau", 0, 0, .625))
    m.nappe((6.4, 1.9, -.10), (6.4, 0, -.55), (4.5, 0, -.55), (4.5, 1.9, -.10), "tole", 0, .1, lu=1.9, lv=1.9)
    m.tube((-.50, 0, 1.2), (-.50, .56, 1.2), .36, 6, "pneu", lu=2, lv=.25, dessus=("sombre", 0, 0, .25))
    return m.f


def horizon(t):
    m = Modele(t, 9)
    _murs_loin(m, .25)
    f, yb = MUR + MONT + .10, MUR - .12
    for z, s in ((P + E, 1), (-E, -1)):
        q = [(L / 2, MUR + MONT, z), (0, MUR, z), (L, MUR, z), (L / 2, MUR + MONT, z)]
        m.face(q if s > 0 else [q[0], q[2], q[1], q[3]], [(1, 0), (0, 1), (2, 1), (1, 0)], "bois_noir")
    m.nappe((L / 2, f, -.35), (-.4, yb, -.35), (-.4, yb, P + .35), (L / 2, f, P + .35), "tole", 0, 0, lu=2, lv=2)
    m.nappe((L / 2, f, P + .35), (L + .4, yb, P + .35), (L + .4, yb, -.35), (L / 2, f, -.35), "tole", 0, 0, lu=2, lv=2)
    _percees(m, E + .06)
    m.nappe((1, 3, P + .12), (1, 0, P + .12), (6, 0, P + .12), (6, 3, P + .12), "porte_garage", 0, 0, lu=2.5, lv=.75)
    return m.f


# ------------------------------------------------------------------------------------------------ cases
def cases(g):
    for x in range(L):
        h = MUR + MONT - abs(x + .5 - L / 2) * MONT / (L / 2)
        for z in range(P):
            g.ajoute((x, 4, z), "plein" if h > 4.7 else "demi" if h > 4.2 else "vide")
            if h > 5.2:
                g.ajoute((x, 5, z), "demi")
    for c, f in {(-1, 0, 1): "demi", (4, 0, -1): "demi", (5, 0, -1): "demi", (3, 0, -1): "demi", (1, 0, -1): "plein", (0, 0, 1): "plein", (0, 0, 2): "demi", (0, 0, 6): "demi", (6, 0, 7): "plein"}.items():
        g.ajoute(c, f)
