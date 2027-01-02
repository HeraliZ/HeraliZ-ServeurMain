"""La caravane (maison 1) : dehors, dedans, porte et fenêtres en pièces séparées, versions de loin, cases et places.

Repère du modèle : dedans x 0 à 9, z 0 à 4, plancher à y 1, plafond à y 3,5 ; la façade (porte) regarde le sud. Les parois sont sur les bords des cases."""
import math

from formes3d import DECOUPE, FIL, PLEIN, VERRE, Modele, rot

L, P, SOL, PLAF, E = 9, 4, 1.0, 3.5, .05                             # E : épaisseur de la tôle devant la paroi (le fond du boîtier est à 0,075)
# id, case (en bas à gauche vue de dehors, côté intérieur), face, largeur
FENETRES = (("f1", (6, 2, 3), "south", 2), ("f2", (5, 2, 0), "north", 2), ("f3", (0, 2, 1), "west", 2), ("f4", (8, 2, 1), "east", 2))
PORTE = (4, 1, 3)
LAMPES = ((1.5, 3.42, 2.0), (4.5, 3.42, 2.0), (7.5, 3.42, 2.0))
PLACES = (("s1", "trousse", (0, 1, 3), "north", (1, 1)), ("t1", "etabli", (1, 1, 3), "north", (2, 1)), ("r1", "rangement", (1, 1, 0), "south", (1, 1)),
          ("r2", "rangement", (2, 1, 0), "south", (1, 1)), ("e1", "etagere", (3, 1, 0), "south", (2, 1)), ("c1", "coeur", (8, 1, 0), "south", (1, 1)))
BOITIER, ALARMES = ((3, 1, 4), "south"), (((4, 3, 4), "south"), ((-1, 3, 0), "west"), ((9, 3, 0), "east"))
PLAN, PLAN_INT = ((6, 0, 5), "south"), ((3, 2, 3), "north")
REAPPARITION = (2, 1, 2)

# meubles : cases prises par chaque place (largeur, hauteur)
PRIS = {"trousse": 1, "etabli": 2, "rangement": 2, "etagere": 2, "coeur": 2}


def _trous(face):
    """Ouvertures d'une paroi : (début, bas, fin, haut) le long de la paroi vue de dehors, de gauche à droite."""
    o = []
    for _, (x, y, z), f, l in FENETRES:
        if f == face:
            a = {"south": x, "north": L - x - l, "west": z, "east": P - z - l}[f]
            o.append((a, y, a + l, y + 1))
    if face == "south":
        o.append((PORTE[0], SOL, PORTE[0] + 1, SOL + 2))
    return o


def coque(m):
    """La tôle : flancs, bouts, arrondis, toit, angles."""
    yb, yh, yt = .75, 3.35, 3.88
    H = yh - yb
    tr = lambda face, dec: [(a + dec, yh - d, c + dec, yh - b) for a, b, c, d in _trous(face)]  # noqa: E731
    # flancs (vus de dehors, de gauche à droite)
    m.nappe((-.05, yh, P + E), (-.05, yb, P + E), (L + .05, yb, P + E), (L + .05, yh, P + E), "flanc_a", 1.95, 0, nx=9, ny=3, trous=tr("south", .05), cy=(.55, 1.53))
    m.nappe((L + .05, yh, -E), (L + .05, yb, -E), (-.05, yb, -E), (-.05, yh, -E), "flanc_b", 1.95, 0, nx=9, ny=3, trous=tr("north", .05), cy=(.55, 1.53))
    m.nappe((-.30, yh, .15), (-.30, yb, .15), (-.30, yb, 3.85), (-.30, yh, 3.85), "bout", .15, 0, nx=4, ny=3, trous=tr("west", -.15), cy=(.55, 1.53))
    m.nappe((L + .30, yh, 3.85), (L + .30, yb, 3.85), (L + .30, yb, .15), (L + .30, yh, .15), "bout", .15, 0, nx=4, ny=3, trous=tr("east", -.15), cy=(.55, 1.53))
    # pans coupés des quatre angles
    for a, b, u in (((-.30, 3.85), (-.05, P + E), 1.62), ((L + .05, P + E), (L + .30, 3.85), 0), ((L + .30, .15), (L + .05, -E), 1.62), ((-.05, -E), (-.30, .15), 0)):
        m.nappe((a[0], yh, a[1]), (a[0], yb, a[1]), (b[0], yb, b[1]), (b[0], yh, b[1]), "bout", u, 0, ny=3, cy=(1.53,))
    # arrondi du toit : deux bandes qui tournent autour de la caisse, puis deux pentes douces
    T0 = [(-.30, .15), (-.05, -E), (L + .05, -E), (L + .30, .15), (L + .30, 3.85), (L + .05, P + E), (-.05, P + E), (-.30, 3.85)]
    T1 = [(-.18, .20), (.02, .01), (L - .02, .01), (L + .18, .20), (L + .18, 3.80), (L - .02, 3.99), (.02, 3.99), (-.18, 3.80)]
    T2 = [(.20, .52), (.40, .36), (L - .40, .36), (L - .20, .52), (L - .20, 3.48), (L - .40, 3.64), (.40, 3.64), (.20, 3.48)]
    ym, yf = 3.64, 4.0
    for A, ya, Bb, yb2, v in ((T1, ym, T0, yh, .25), (T2, yt, T1, ym, 0)):
        for i in range(8):
            a, b = Bb[i], Bb[(i + 1) % 8]
            c, d = A[i], A[(i + 1) % 8]
            n = {1: 6, 5: 6, 3: 4, 7: 4}.get(i, 1)
            m.nappe((d[0], ya, d[1]), (b[0], yb2, b[1]), (a[0], yb2, a[1]), (c[0], ya, c[1]), "rive", .4 * i, v, lu=None if n > 1 else .3, lv=.25, nx=n)
    m.nappe((.40, yf, 2), (.40, yt, 3.64), (L - .40, yt, 3.64), (L - .40, yf, 2), "toit", .25, .05, nx=6)
    m.nappe((L - .40, yf, 2), (L - .40, yt, .36), (.40, yt, .36), (.40, yf, 2), "toit", .25, .05, nx=6, miroir=True)
    for s in (0, 1):
        for q in ([(.40, yf, 2), (.20, yt, 2), (.20, yt, 3.48), (.40, yt, 3.64)], [(.40, yf, 2), (.40, yt, .36), (.20, yt, .52), (.20, yt, 2)]):
            q = [(L - x, y, P - z) for x, y, z in q] if s else q
            m.face(q, [((L - x if s else x) * .8 + .1, z * .4) for x, y, z in q], "toit")
    m.nappe((-.30, yb, P), (-.30, yb, 0), (L + .30, yb, 0), (L + .30, yb, P), "dessous", nx=5, ny=2)


def cadre_dehors(m, face, a, b, c, d, prof):
    """Encadrement d'aluminium d'une ouverture, et son épaisseur ; prof : de la paroi de dedans à la tôle."""
    s, h = .07, .03
    n0 = len(m.f)
    z = prof + h
    # repère : x le long de la paroi, z vers dehors ; posé ensuite
    for x0, x1, y0, y1, cote in ((a - s, c + s, d, d + s, "h"), (a - s, c + s, b - s, b, "b"), (a - s, a, b, d, "v"), (c, c + s, b, d, "v")):
        if cote == "v":
            m.nappe((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), "alu", 0, .0, lv=.1)
        else:
            m.nappe((x0, y1, z), (x0, y0, z), (x1, y0, z), (x1, y1, z), "alu", 0, .0, lv=.1)
    for p, q in (((a - s, b - s), (a - s, d + s)), ((c + s, d + s), (c + s, b - s)), ((a - s, d + s), (c + s, d + s))):
        m.nappe((p[0], p[1], prof - .02), (p[0], p[1], z), (q[0], q[1], z), (q[0], q[1], prof - .02), "alu", .3, .05, lv=.05)
    # épaisseur de la paroi
    for p, q in (((a, d), (a, b)), ((c, b), (c, d)), ((c, d), (a, d)), ((a, b), (c, b))):
        m.nappe((p[0], p[1], 0), (p[0], p[1], z), (q[0], q[1], z), (q[0], q[1], 0), "alu", .5, 0, lv=.12)
    placer(m, n0, face)


def placer(m, n0, face, x0=0.0, y0=0.0):
    """Passe du repère « paroi vue de dehors » (x de gauche à droite, z vers dehors) au modèle."""
    q = {"south": (0, (x0, y0, P)), "north": (180, (L - x0, y0, 0)), "east": (90, (L, y0, P - x0)), "west": (-90, (0, y0, x0))}[face]
    m.bouger(n0, rot("y", q[0]), q[1])


def chassis(m):
    """Longerons, roues à plat, cales de parpaing, jupe, timon et bouteilles de gaz."""
    for z, s in ((.40, -1), (3.60, 1)):
        m.nappe(*(((0, .75, z), (0, .52, z), (9, .52, z), (9, .75, z)) if s > 0 else ((9, .75, z), (9, .52, z), (0, .52, z), (0, .75, z))), "acier", 0, 0, lv=.23, nx=3)
    m.genre = DECOUPE
    for z, f in ((4.02, 1), (-.02, -1)):
        q = ((5.10, .76, z), (5.10, -.04, z), (5.90, -.04, z), (5.90, .76, z))
        m.nappe(*(q if f > 0 else (q[3], q[2], q[1], q[0])), "roue")
    m.genre = PLEIN
    for z in (4.02, -.22):
        m.tube((5.5, .36, z - 0 if z < 0 else z - .24), (5.5, .36, z + .20 if z < 0 else z), .395, 10, "pneu", lu=2, tour=.3)
    for x, z in ((1.2, 3.62), (7.9, 3.62), (1.2, .12), (7.9, .12), (3.4, 3.62)):
        m.boite((x, 0, z), (x + .5, .5, z + .26), "parpaing", "nseo", u=.0)
        m.boite((x + .04, .5, z + .03), (x + .46, .60, z + .23), "planche", "nseo", u=.3)
    # jupe de récupération : elle laisse voir les cales et la roue
    for a, b, z, f, u in ((-.22, 1.15, 4.06, 1, 0), (1.75, 3.35, 4.07, 1, .4), (6.0, 7.8, 4.06, 1, .2), (8.5, 9.22, 4.06, 1, .9), (-.22, 2.5, -.06, -1, .1), (3.0, 5.0, -.06, -1, .6), (6.1, 9.22, -.06, -1, 0)):
        q = ((a, .78, z), (a, 0, z), (b, 0, z), (b, .78, z))
        m.nappe(*(q if f > 0 else (q[3], q[2], q[1], q[0])), "jupe", u, 0, lv=.75, nx=2, dos=False)
    for x, f in ((-.22, -1), (L + .22, 1)):
        q = ((x, .78, 4.06), (x, 0, 4.06), (x, 0, -.06), (x, .78, -.06))
        m.nappe(*(q if f > 0 else (q[3], q[2], q[1], q[0])), "jupe", .3, 0, lv=.75, nx=2)
    # timon en V, béquille, attache
    for z in (.9, 3.1):
        m.barre((-.2, .62, z), (-1.55, .55, 2), .10, .12, "acier", lv=.12)
    m.barre((-1.42, .56, 2), (-1.80, .56, 2), .13, .13, "acier", lv=.13, bouts=True)
    m.tube((-1.35, .0, 2), (-1.35, .85, 2), .035, 5, "galva", long=True)
    m.tube((-1.35, 0, 2), (-1.35, .06, 2), .12, 6, "parpaing", lu=.6, dessus=("parpaing", 0, .25, .24))
    m.boite((-.95, .66, 1.45), (-.36, .70, 2.55), "planche", "onsh")
    for z, u in ((1.72, 0), (2.26, .5)):
        g = ("gaz", u, .0, .14)
        m.tube((-.64, .70, z), (-.64, 1.30, z), .20, 10, "gaz", lu=1, u=u, v=.15, lv=.80)
        m.tube((-.64, 1.30, z), (-.64, 1.42, z), .20, 10, "gaz", r2=.07, lu=1, u=u, v=.02, lv=.10, dessus=g)
        m.tube((-.64, 1.42, z), (-.64, 1.50, z), .05, 5, "galva", long=True, dessus=("galva", 0, 0, .1))
    m.barre((-.34, 1.12, 1.50), (-.34, 1.12, 2.48), .03, .05, "caoutchouc", lv=.05)
    m.barre((-.64, 1.48, 2.20), (-.34, 1.18, 2.60), .03, .03, "caoutchouc", lv=.03)


def reserves(m):
    """Un tonneau d'eau de pluie et son tuyau au coin de la façade, le bois de chauffe derrière."""
    m.tube((8.5, 0, 4.52), (8.5, .92, 4.52), .32, 12, "baril", lu=2, lv=.9, dessus=("eau", 0, 0, .625))
    m.barre((8.88, 3.42, 4.13), (8.88, 1.30, 4.13), .07, .07, "acier", "gdhb", haut=(0, 0, 1), lv=.1)
    m.barre((8.88, 1.32, 4.14), (8.62, .96, 4.44), .07, .07, "acier", "gdhb", lv=.1)
    m.nappe((3.0, .78, -.62), (3.0, 0, -.62), (.9, 0, -.62), (.9, .78, -.62), "buches", 0, 0, lv=.75)
    m.nappe((.9, .78, -.62), (.9, 0, -.62), (.9, 0, -.10), (.9, .78, -.10), "planche", 0, 0, lv=.25)
    m.nappe((3.0, .78, -.10), (3.0, 0, -.10), (3.0, 0, -.62), (3.0, .78, -.62), "planche", 0, 0, lv=.25)
    m.nappe((3.1, .98, -.08), (3.1, .80, -.74), (.8, .80, -.74), (.8, .98, -.08), "rustine", 0, 0, lu=3, lv=.75, dos=True)


def marches(m):
    for y, z0, z1 in ((.50, 4.52, 5.02), (.98, 4.10, 4.54)):
        m.boite((3.92, y - .07, z0), (5.08, y, z1), "planche", "onshb", u=.1, v=.0)
    for x in (4.0, 4.74):
        m.boite((x, 0, 4.58), (x + .26, .43, 4.94), "parpaing", "nseo")
        m.boite((x + .02, 0, 4.16), (x + .24, .91, 4.48), "parpaing", "eos")


def auvent(m):
    """Toile tendue entre la caravane et deux poteaux : elle creuse un peu entre ses attaches."""
    xs = [2.3, 3.65, 5.0, 6.35, 7.7]
    creux = [0, .07, .05, .07, 0]
    za, zm, zb = 4.11, 5.35, 6.55
    Y = lambda i, t: (3.30, 3.05 - creux[i], 2.78 - creux[i] * .6)[t]  # noqa: E731
    for i in range(4):
        for t, (z0, z1) in enumerate(((za, zm), (zm, zb))):
            m.nappe((xs[i], Y(i, t), z0), (xs[i], Y(i, t + 1), z1), (xs[i + 1], Y(i + 1, t + 1), z1), (xs[i + 1], Y(i + 1, t), z0), "auvent", xs[i] - 2.3, t * 1.0, lu=1.35, lv=1.0, dos=True)
    m.genre = DECOUPE
    for i in range(4):
        m.nappe((xs[i], Y(i, 2), zb), (xs[i], Y(i, 2) - .25, zb), (xs[i + 1], Y(i + 1, 2) - .25, zb), (xs[i + 1], Y(i + 1, 2), zb), "auvent_bord", xs[i] - 2.3, 0, lu=1.35, lv=.25, dos=True)
    m.genre = PLEIN
    m.barre((2.26, 3.31, 4.12), (7.74, 3.31, 4.12), .04, .05, "alu", "dhb", lv=.05)
    for x, s in ((2.5, -1), (7.5, 1)):
        m.tube((x, 0, 6.5), (x, 2.80, 6.5), .035, 5, "galva", long=True)
        m.nue = True
        m.barre((x, 2.76, 6.54), (x + s * .55, .02, 7.45), .014, .014, "caoutchouc", "gdh", lv=.02)
        m.nue = False


def dessus(m):
    """Sur le toit : lanterneau, tuyau de poêle, râteau d'antenne, pneu qui tient une bâche."""
    m.boite((4.3, 3.9, 1.7), (4.9, 4.12, 2.3), "lanterneau", "onsh", sur={"h": ("lanterneau", 0, 0, .5, .5)}, v=.3)
    m.tube((6.5, 3.8, .9), (6.5, 4.55, .9), .075, 7, "sombre", lu=.25)
    m.tube((6.5, 4.55, .9), (6.5, 4.62, .9), .15, 7, "acier", r2=.03, lu=.5, lv=.1, dessous=("sombre", 0, 0, .2))
    m.tube((1.6, 3.85, 3.2), (1.6, 5.15, 3.2), .022, 4, "galva", long=True)
    m.genre, m.nue = DECOUPE, True
    m.nappe((1.1, 5.30, 3.2), (1.1, 4.80, 3.2), (2.1, 4.80, 3.2), (2.1, 5.30, 3.2), "antenne", dos=True)
    m.nappe((1.1, 5.05, 3.45), (1.1, 5.05, 2.95), (2.1, 5.05, 2.95), (2.1, 5.05, 3.45), "antenne", dos=True)
    m.genre, m.nue = PLEIN, False
    n0 = len(m.f)
    m.tube((7.9, 0, 2.6), (7.9, .17, 2.6), .34, 10, "pneu", lu=2, lv=.17)
    m.genre = DECOUPE
    m.nappe((7.55, .17, 2.25), (7.55, .17, 2.95), (8.25, .17, 2.95), (8.25, .17, 2.25), "roue", lu=.8, lv=.8)
    m.genre = PLEIN
    m.bouger(n0, d=(0, 3.915, 0))


def plaques(m):
    """Réparations et traces, collées sur la tôle (à un demi-point devant)."""
    def coller(face, x, y, l, h, tex, a=0, r=.014, prof=E, genre=PLEIN, u=0, v=0, lu=None, lv=None):
        n0 = len(m.f)
        m.genre, m.nue = genre, True
        m.nappe((-l / 2, h / 2, 0), (-l / 2, -h / 2, 0), (l / 2, -h / 2, 0), (l / 2, h / 2, 0), tex, u, v, lu, lv)
        m.genre, m.nue = PLEIN, False
        m.bouger(n0, rot("z", a), (x, y, prof + r))
        placer(m, n0, face)
    coller("south", 1.25, 2.62, 1.0, .75, "contreplaque", -3)
    coller("south", 2.35, 1.22, .9, .62, "rustine", 2, lu=1, lv=.75)
    coller("south", 7.55, 1.30, .62, .5, "rustine", -5, u=.2, v=.1)
    coller("south", 5.45, 2.55, .5, .5, "impacts", 20, genre=DECOUPE)
    coller("north", 1.6, 2.5, 1.0, .75, "rustine", 2)
    coller("north", 6.6, 1.35, 1.0, .7, "contreplaque", 4)
    coller("west", 3.3, 1.35, .7, .55, "rustine", 3, prof=.30, u=.1)
    coller("east", 1.0, 1.4, .8, .6, "contreplaque", -2, prof=.30, lu=1, lv=.75)
    coller("east", 3.35, 2.6, .5, .5, "impacts", 70, prof=.30, genre=DECOUPE)
    # feux, plaque de contrôle, lampe du seuil
    n0 = len(m.f)
    m.boite((5.20, 2.72, E), (5.42, 2.94, E + .12), "galva", "eoh", lv=.1)
    m.lumiere = True
    m.nappe((5.20, 2.94, E + .12), (5.20, 2.72, E + .12), (5.42, 2.72, E + .12), (5.42, 2.94, E + .12), "lampe", .1, .1, .3, .3)
    m.lumiere = False
    placer(m, n0, "south")
    m.genre, m.nue = DECOUPE, True
    for x0, x1, z, u in ((-.1, 1.2, 4.16, 0), (1.9, 3.1, 4.20, .4), (6.2, 7.7, 4.16, .1), (0, 2.6, -.18, .2), (3.0, 4.9, -.16, .5), (6.3, 9.0, -.18, 0)):
        m.nappe((x0, .42, z), (x0, 0, z), (x1, 0, z), (x1, .42, z), "herbe", u, .08, lv=.42, dos=True)
    m.nappe((-.32, .42, .2), (-.32, 0, .2), (-.32, 0, 1.4), (-.32, .42, 1.4), "herbe", .3, .08, lv=.42, dos=True)
    m.genre, m.nue = PLEIN, False


def dedans(m):
    """La pièce : murs, sol, plafond, cuisine, lit, petites affaires."""
    m.dedans = True
    H = PLAF - SOL
    tr = lambda face: [({"south": L, "north": L, "west": P, "east": P}[face] - c, PLAF - d, {"south": L, "north": L, "west": P, "east": P}[face] - a, PLAF - b) for a, b, c, d in _trous(face)]  # noqa: E731
    m.nappe((0, PLAF, 0), (0, SOL, 0), (L, SOL, 0), (L, PLAF, 0), "mur", 0, 0, nx=9, ny=3, trous=tr("north"))
    m.nappe((L, PLAF, P), (L, SOL, P), (0, SOL, P), (0, PLAF, P), "mur", 1, 0, nx=9, ny=3, trous=tr("south"))
    m.nappe((0, PLAF, P), (0, SOL, P), (0, SOL, 0), (0, PLAF, 0), "mur", 0, 0, nx=4, ny=3, trous=tr("west"))
    m.nappe((L, PLAF, 0), (L, SOL, 0), (L, SOL, P), (L, PLAF, P), "mur", 0, 0, nx=4, ny=3, trous=tr("east"))
    m.nappe((0, SOL, 0), (0, SOL, P), (L, SOL, P), (L, SOL, 0), "sol", 0, 0, nx=9, ny=4)
    m.nappe((0, PLAF, P), (0, PLAF, 0), (L, PLAF, 0), (L, PLAF, P), "plafond", 0, 0, nx=9, ny=4)
    # encadrements de bois, appuis, rideaux
    for _, (x, y, z), face, l in FENETRES:
        n0 = len(m.f)
        a, b, c, d, s, e = 0, 0, l, 1, .08, -.03
        for p in ((a - s, d, c + s, d + s), (a - s, b - s, c + s, b)):
            m.nappe((p[2], p[3], e), (p[2], p[1], e), (p[0], p[1], e), (p[0], p[3], e), "bois_trim", 0, 0, lv=.125)
        for x0, x1 in ((a - s, a), (c, c + s)):
            m.nappe((x0, b, e), (x0, d, e), (x1, d, e), (x1, b, e), "bois_trim", 0, 0, lv=.125)
        m.nappe((c + s, b, -.13), (c + s, b - .03, -.13), (a - s, b - .03, -.13), (a - s, b, -.13), "bois_trim", 0, 0, lv=.06)
        m.nappe((c + s, b, 0), (c + s, b, -.13), (a - s, b, -.13), (a - s, b, 0), "bois_trim", 0, 0, lv=.125)
        m.barre((a - .28, d + .14, -.13), (c + .28, d + .14, -.13), .025, .025, "bois_trim", "gdb", lv=.06)
        m.genre = DECOUPE
        for x0, x1, k in ((a - .26, a + .07, 0), (c - .07, c + .26, .17)):
            ps = [x0, (x0 + x1) / 2, x1]
            for i in range(2):
                za, zb = (-.10, -.17) if i % 2 == 0 else (-.17, -.10)
                m.nappe((ps[i + 1], d + .15, zb), (ps[i + 1], b - .10, zb), (ps[i], b - .10, za), (ps[i], d + .15, za), "rideau", k + i * .16, 0, lu=.16, lv=1.25, dos=True)
        m.genre = PLEIN
        placer(m, n0, face, {"south": x, "north": L - x - l, "west": z, "east": P - z - l}[face], y)
    # cuisine sous la fenêtre du nord
    yc = SOL + .90
    m.nappe((5, yc - .04, .62), (5, SOL, .62), (7, SOL, .62), (7, yc - .04, .62), "cuisine", 0, 0, lv=.9, nx=2)
    m.nappe((5, yc, 0), (5, yc, .66), (7, yc, .66), (7, yc, 0), "plan_travail", 0, 0, lv=.68, nx=2)
    m.nappe((5, yc, .66), (5, yc - .04, .66), (7, yc - .04, .66), (7, yc, .66), "bois_trim", 0, 0, lv=.05)
    m.nappe((5, yc - .04, 0), (5, SOL, 0), (5, SOL, .62), (5, yc - .04, .62), "cuisine", .55, .1, lu=.4, lv=.6)
    m.nappe((5, yc, 0), (5, yc - .04, 0), (5, yc - .04, .66), (5, yc, .66), "bois_trim", 0, 0, lv=.05)
    x0, x1, z1, h = 7.02, 7.86, .78, 1.72                                # réfrigérateur
    m.nappe((x0, SOL + h, z1), (x0, SOL, z1), (x1, SOL, z1), (x1, SOL + h, z1), "frigo", 0, 0, .875, 1.75)
    m.nappe((x1, SOL + h, z1), (x1, SOL, z1), (x1, SOL, 0), (x1, SOL + h, 0), "flanc_a", .15, .05, lu=.7, lv=1.1)
    m.nappe((x0, SOL + h, 0), (x0, SOL + .9, 0), (x0, SOL + .9, z1), (x0, SOL + h, z1), "flanc_a", .15, .05, lu=.7, lv=.7)
    m.nappe((x0, SOL + h, 0), (x0, SOL + h, z1), (x1, SOL + h, z1), (x1, SOL + h, 0), "flanc_a", .2, .1, lu=.7, lv=.7)
    m.boite((7.14, SOL + h, .12), (7.60, SOL + h + .26, .52), "jerrican", "nseoh", sur={"h": ("jerrican", .1, .2, .3, .2), "s": ("jerrican", 0, 0, .5, .5)})
    # bouilloire, mugs, robinet
    m.tube((6.30, yc + .03, .22), (6.30, yc + .19, .22), .10, 7, "email", r2=.07, lu=.5, lv=.5, dessus=("email", .05, .05, .2))
    m.barre((6.30 + .09, yc + .09, .22), (6.30 + .19, yc + .18, .22), .03, .03, "email", "gdhb", lv=.1)
    for x, z in ((5.94, .12), (5.90, .52)):
        m.tube((x, yc, z), (x, yc + .09, z), .038, 6, "email", lu=.3, lv=.3, dessus=("sombre", 0, 0, .07))
    m.barre((5.43, yc, .10), (5.43, yc + .22, .10), .03, .03, "galva", "gdhb", haut=(0, 0, 1), lv=.05)
    m.barre((5.43, yc + .21, .09), (5.43, yc + .21, .26), .03, .025, "galva", lv=.05)
    # lit le long du bout ouest
    yl = SOL + .50
    m.nappe((.95, yl, 2), (.95, SOL, 2), (.95, SOL, 0), (.95, yl, 0), "lit_cote", 0, 0, lv=.5, nx=2)
    m.nappe((0, yl, 2), (0, SOL, 2), (.95, SOL, 2), (.95, yl, 2), "lit_cote", 0, 0, lu=1, lv=.5)
    m.nappe((0, yl + .05, 1.99), (.97, yl + .05, 1.99), (.97, yl + .05, 0), (0, yl + .05, 0), "couverture", 0, 0, 2, 1, nx=3, miroir=True)
    m.nappe((.97, yl + .05, 1.99), (.97, yl - .14, 1.99), (.97, yl - .14, .5), (.97, yl + .05, .5), "couverture", 0, .2, 1.45, .19, nx=2)
    m.nappe((0, yl + .05, 1.99), (0, yl - .14, 1.99), (.97, yl - .14, 1.99), (.97, yl + .05, 1.99), "couverture", .7, .2, .97, .19)
    m.boite((.14, yl + .05, .06), (.84, yl + .17, .44), "oreiller", "seoh", v=.36, sur={"h": ("oreiller", 0, 0, .75, .5)})
    # étagère de bois au-dessus du lit et au-dessus de l'établi, livres et conserves
    for x0, x1, y, z0, z1, f in ((.08, .92, 2.62, 0, .22, 1), (1.05, 2.05, 3.0, 3.78, 4.0, -1)):
        m.boite((x0, y, z0), (x1, y + .04, z1), "bois_trim", "onsehb", v=.03, lv=None)
        m.genre = DECOUPE
        z = z1 - .06 if f > 0 else z0 + .06
        q = ((x0 + .02, y + .32, z), (x0 + .02, y + .04, z), (x1 - .02, y + .04, z), (x1 - .02, y + .32, z))
        m.nappe(*(q if f > 0 else (q[3], q[2], q[1], q[0])), "livres", 0, 0, x1 - x0 - .04, .28)
        m.genre = PLEIN
        m.nappe(*[(a, yy, z0 + .01 if f > 0 else z1 - .01) for a, yy in (((x0, y + .30), (x0, y + .04), (x1, y + .04), (x1, y + .30)) if f > 0 else ((x1, y + .30), (x1, y + .04), (x0, y + .04), (x0, y + .30)))], "sombre", 0, 0, .25, .25)
    # papiers au mur, veste et patères, tapis
    m.genre, m.nue = DECOUPE, True
    m.nappe((3.5, 3.28, .012), (3.5, 2.53, .012), (4.5, 2.53, .012), (4.5, 3.28, .012), "papiers")
    m.nappe((5.92, 2.95, 3.95), (5.92, 1.85, 3.95), (5.17, 1.85, 3.95), (5.17, 2.95, 3.95), "veste")
    m.genre = PLEIN
    m.nappe((3.1, SOL + .012, 1.45), (3.1, SOL + .012, 2.55), (6.4, SOL + .012, 2.55), (6.4, SOL + .012, 1.45), "tapis", 0, 0, 3, 1, nx=3)
    m.nue = False
    # petite table au bout est : radio, lanterne
    yt = SOL + .72
    m.boite((8.1, yt - .05, 3.05), (8.98, yt, 3.95), "bois_trim", "onsehb", v=0, sur={"h": ("plan_travail", 0, .02, .1, .6)})
    for x, z in ((8.16, 3.12), (8.16, 3.84), (8.86, 3.12)):
        m.boite((x, SOL, z), (x + .06, yt - .05, z + .06), "bois_trim", "onse", lv=None)
    m.boite((8.42, yt, 3.55), (8.92, yt + .27, 3.78), "sombre", "eoh", sur={"h": ("plan_travail", 0, .02, .1, .1)})
    m.nappe((8.92, yt + .27, 3.55), (8.92, yt, 3.55), (8.42, yt, 3.55), (8.42, yt + .27, 3.55), "radio")
    m.tube((8.28, yt, 3.3), (8.28, yt + .09, 3.3), .038, 6, "email", lu=.3, lv=.3, dessus=("sombre", 0, 0, .07))
    # plafonniers
    for x, y, z in LAMPES:
        m.boite((x - .25, PLAF - .07, z - .25), (x + .25, PLAF, z + .25), "bois_trim", "onse", lv=.07)
        m.lumiere = True
        m.nappe((x - .25, PLAF - .07, z + .25), (x - .25, PLAF - .07, z - .25), (x + .25, PLAF - .07, z - .25), (x + .25, PLAF - .07, z + .25), "lampe")
        m.lumiere = False
    # seuil
    m.dedans = False


def porte(t, ouverte):
    """Battant d'un bloc sur deux, hublot vitré ; charnière à droite vue de dehors, s'ouvre vers dehors."""
    m = Modele(t)
    x0, x1, y0, y1, z0, z1 = 0, 1, 0, 2, .03, .09
    a = dict(lu=1, lv=2, trous=[(.25, .22, .75, .82)])
    m.nappe((x0, y1, z1), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), "porte_dehors", 0, 0, **a)
    m.dedans = not ouverte
    m.nappe((x1, y1, z0), (x1, y0, z0), (x0, y0, z0), (x0, y1, z0), "porte_dedans", 0, 0, **a)
    m.dedans = False
    for p, q in (((x0, y1), (x0, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1))):
        m.nappe((p[0], p[1], z0)[:], (p[0], p[1], z1), (q[0], q[1], z1), (q[0], q[1], z0), "alu", 0, 0, lv=.1)
    m.genre = VERRE
    h = ((.25, 1.78), (.25, 1.18), (.75, 1.18), (.75, 1.78))
    m.nappe(*((x, y, z1) for x, y in h), "verre", .3, .1, .9, .8)
    m.dedans = not ouverte
    m.nappe(*((x, y, z0) for x, y in h[::-1]), "verre", .3, .1, .9, .8)
    m.dedans, m.genre = False, PLEIN
    m.barre((.10, .90, z1 + .05), (.10, 1.06, z1 + .05), .03, .03, "galva", "gdhb", haut=(0, 0, 1), lv=.05)
    if ouverte:
        m.bouger(0, rot("y", 98), pivot=(1, 0, .09))
    placer(m, 0, "south", PORTE[0], SOL)
    return m.f


def fenetre(t, face, pos, l, piece):
    """Une des quatre pièces d'une fenêtre : store_ferme, store_ouvert, battant_ferme, battant_ouvert. Mêmes formes pour toutes, posées sur chaque paroi."""
    m = Modele(t)
    if piece.startswith("store"):
        m.dedans = True
        y = .02 if piece == "store_ferme" else .80
        m.barre((l + .08, .965, -.055), (-.08, .965, -.055), .085, .085, "store", "gdhb", v=.05, lv=.09, lu=2)
        m.nappe((l + .08, .95, -.045), (l + .08, y, -.045), (-.08, y, -.045), (-.08, .95, -.045), "store", 0, y, lu=2, lv=.93 - y)
        m.nappe((-.08, .95, -.035), (-.08, y, -.035), (l + .08, y, -.035), (l + .08, .95, -.035), "store_dos", 0, y, lu=2, lv=.93 - y)
        m.barre((l + .08, y, -.045), (-.08, y, -.045), .035, .035, "bois_trim", "gdb", lv=.05, lu=2)
        if y < .1:                                                       # glissières : pas un jour sur les côtés
            m.nappe((0, 1, 0), (0, 0, 0), (0, 0, -.036), (0, 1, -.036), "bois_trim", lv=.125)
            m.nappe((l, 1, -.036), (l, 0, -.036), (l, 0, 0), (l, 1, 0), "bois_trim", lv=.125)
        m.barre((l / 2, y, -.055), (l / 2, y - .10 if y > .1 else y + .10, -.07), .012, .012, "sombre", "gdh", haut=(1, 0, 0), lv=.05)
    else:
        ouvert = piece.endswith("ouvert")
        c, z = .05, .02
        m.nue = True
        for s, zz in ((1, z + .03), (-1, z)):
            m.dedans = s < 0 and not ouvert
            for a in (((0, l, 0, .03 + c)), ((0, l, .97 - c, 1))):
                q = ((a[0], a[3], zz), (a[0], a[2], zz), (a[1], a[2], zz), (a[1], a[3], zz))
                m.nappe(*(q if s > 0 else q[::-1]), "alu", 0, .03, lv=.05)
            for x in (0, l / 2 - c / 2, l - c):
                q = ((x, .03 + c, zz), (x + c, .03 + c, zz), (x + c, .97 - c, zz), (x, .97 - c, zz))
                m.nappe(*(q if s > 0 else (q[3], q[2], q[1], q[0])), "alu", .2, .03, lv=.05)
            m.genre = VERRE
            q = ((c, .97 - c, zz), (c, .03 + c, zz), (l - c, .03 + c, zz), (l - c, .97 - c, zz))
            m.nappe(*(q if s > 0 else (q[3], q[2], q[1], q[0])), "verre", 0, 0, 2, 1)
            m.genre = PLEIN
        m.dedans = False
        if ouvert:                                                       # relevé comme celui d'une caravane, tenu par deux compas
            m.bouger(0, rot("x", -86), pivot=(0, .97, .05))
            for x in (.03, l - .03):
                m.barre((x, .40, .05), (x, .93, .62), .02, .02, "galva", "gdhb", haut=(1, 0, 0), lv=.05)
        else:
            m.dedans = True
            m.barre((l / 2 - .07, .12, -.01), (l / 2 + .07, .12, -.01), .03, .03, "galva", "gdhb", lv=.05)
            m.dedans = False
        m.nue = False
    for f in m.f:
        if f.tex.startswith("store"):                                    # ses coins sont cachés par le rideau : mesurer plus au milieu
            f.recul = .35
    x, y, z = pos
    placer(m, 0, face, {"south": x, "north": L - x - l, "west": z, "east": P - z - l}[face], y)
    return m.f


def corps(t):
    m = Modele(t)
    for f in (coque, chassis, reserves, marches, auvent, dessus, plaques):
        f(m)
    for face in ("south", "north", "west", "east"):
        for a, b, c, d in _trous(face):
            cadre_dehors(m, face, a, b, c, d, .30 if face in ("west", "east") else E)
    dedans(m)
    return m.f


def loin(t):
    """De 32 blocs à l'horizon : la même caravane sans dedans, fenêtres et porte peintes."""
    m = Modele(t, 5)
    yb, yh, yt = .75, 3.35, 3.88
    b = .25
    m.nappe((-b, yh, P + E), (-b, yb, P + E), (L + b, yb, P + E), (L + b, yh, P + E), "flanc_a", 1.75, 0, nx=2)
    m.nappe((L + b, yh, -E), (L + b, yb, -E), (-b, yb, -E), (-b, yh, -E), "flanc_b", 1.75, 0, nx=2)
    m.nappe((-b, yh, -E), (-b, yb, -E), (-b, yb, P + E), (-b, yh, P + E), "bout", 0, 0, lu=4)
    m.nappe((L + b, yh, P + E), (L + b, yb, P + E), (L + b, yb, -E), (L + b, yh, -E), "bout", 0, 0, lu=4)
    x0, x1, z0, z1, yf = .25, L - .25, .36, P - .36, 4.0
    m.nappe((x0, yt, z1), (-b, yh, P + E), (L + b, yh, P + E), (x1, yt, z1), "rive", 0, 0, lv=.5, nx=3)
    m.nappe((x1, yt, z0), (L + b, yh, -E), (-b, yh, -E), (x0, yt, z0), "rive", 0, 0, lv=.5, nx=3)
    m.nappe((x0, yt, z0), (-b, yh, -E), (-b, yh, P + E), (x0, yt, z1), "rive", 0, 0, lu=4, lv=.5, nx=2)
    m.nappe((x1, yt, z1), (L + b, yh, P + E), (L + b, yh, -E), (x1, yt, z0), "rive", 0, 0, lu=4, lv=.5, nx=2)
    m.nappe((x0, yf, 2), (x0, yt, z1), (x1, yt, z1), (x1, yf, 2), "toit", 0, .05, nx=3)
    m.nappe((x1, yf, 2), (x1, yt, z0), (x0, yt, z0), (x0, yf, 2), "toit", 0, .05, nx=3)
    for a, c in ((x0, 1), (x1, -1)):
        q = [(a, yf, 2), (a, yt, z0), (a, yt, z1), (a, yf, 2)]
        q = q if c > 0 else [q[0], q[2], q[1], q[3]]
        m.face(q, [(.5, 0), (0, .5), (1, .5), (.5, 0)], "toit")
    m.tube((8.5, 0, 4.52), (8.5, .92, 4.52), .32, 6, "baril", lu=2, lv=.9, dessus=("eau", 0, 0, .625))
    m.nappe((3.0, .78, -.62), (3.0, 0, -.62), (.9, 0, -.62), (.9, .78, -.62), "buches", 0, 0, lv=.75)
    for _, (x, y, z), face, l in FENETRES:
        n0 = len(m.f)
        pr = (.25 if face in ("west", "east") else E) + .03
        m.nappe((-.07, 1.07, pr), (-.07, -.07, pr), (l + .07, -.07, pr), (l + .07, 1.07, pr), "fenetre_loin", 0, 0, 2, 1)
        placer(m, n0, face, {"south": x, "north": L - x - l, "west": z, "east": P - z - l}[face], y)
    m.nappe((4.0, 3, 4.14), (4.0, 1, 4.14), (5.0, 1, 4.14), (5.0, 3, 4.14), "porte_dehors", 0, 0)
    m.boite((-.2, 0, -.06), (L + .2, .75, P + .06), "jupe", "nseo", lv=.75)
    m.boite((3.92, .4, 4.1), (5.08, .5, 5.0), "planche", "eosh", u=.1)
    for a, b, v in (((2.3, 3.30, 4.11), (2.3, 2.76, 6.55), 0),):
        m.nappe(a, b, (7.7, b[1], b[2]), (7.7, a[1], a[2]), "auvent", 0, 0, lv=2, dos=True)
    m.genre = DECOUPE
    m.nappe((2.3, 2.76, 6.55), (2.3, 2.51, 6.55), (7.7, 2.51, 6.55), (7.7, 2.76, 6.55), "auvent_bord", 0, 0, dos=True)
    m.nappe((1.1, 5.30, 3.2), (1.1, 4.80, 3.2), (2.1, 4.80, 3.2), (2.1, 5.30, 3.2), "antenne", dos=True)
    for z in (4.16, -.16):
        q = ((5.10, .76, z), (5.10, -.04, z), (5.90, -.04, z), (5.90, .76, z))
        m.nappe(*(q if z > 0 else (q[3], q[2], q[1], q[0])), "roue")
    m.genre = PLEIN
    for x in (2.5, 7.5):
        m.tube((x, 0, 6.5), (x, 2.76, 6.5), .04, 3, "galva", long=True)
    m.tube((-.64, .70, 1.72), (-.64, 1.42, 1.72), .19, 5, "gaz", lu=1, v=.1, lv=.85, dessus=("gaz", 0, 0, .14))
    m.tube((-.64, .70, 2.26), (-.64, 1.42, 2.26), .19, 5, "gaz", lu=1, u=.5, v=.1, lv=.85, dessus=("gaz", 0, 0, .14))
    for z in (.9, 3.1):
        m.barre((-.2, .62, z), (-1.7, .55, 2), .10, .12, "acier", "gdh", lv=.12)
    m.tube((6.5, 3.8, .9), (6.5, 4.6, .9), .09, 4, "sombre", lu=.25, dessus=("sombre", 0, 0, .2))
    m.tube((1.6, 3.85, 3.2), (1.6, 5.15, 3.2), .025, 3, "galva", long=True)
    m.boite((4.3, 3.9, 1.7), (4.9, 4.12, 2.3), "lanterneau", "onsh", sur={"h": ("lanterneau", 0, 0, .5, .5)}, v=.3)
    m.nappe((.75, 2.99, 4.115), (.75, 2.24, 4.115), (1.75, 2.24, 4.115), (1.75, 2.99, 4.115), "contreplaque")
    m.nappe((1.9, 1.53, 4.115), (1.9, .91, 4.115), (2.8, .91, 4.115), (2.8, 1.53, 4.115), "rustine", lu=1, lv=.75)
    return m.f


def horizon(t):
    m = Modele(t, 12)
    yb, yh, yt = 0, 3.35, 3.9
    m.nappe((-.2, yh, P + E), (-.2, yb, P + E), (L + .2, yb, P + E), (L + .2, yh, P + E), "flanc_a", 0, 0, lv=2.6)
    m.nappe((L + .2, yh, -E), (L + .2, yb, -E), (-.2, yb, -E), (-.2, yh, -E), "flanc_b", 0, 0, lv=2.6)
    m.nappe((-.2, yh, -E), (-.2, yb, -E), (-.2, yb, P + E), (-.2, yh, P + E), "bout", 0, 0, lu=4, lv=2.6)
    m.nappe((L + .2, yh, P + E), (L + .2, yb, P + E), (L + .2, yb, -E), (L + .2, yh, -E), "bout", 0, 0, lu=4, lv=2.6)
    m.nappe((.2, yt, 2), (-.2, yh, P + E), (L + .2, yh, P + E), (L - .2, yt, 2), "toit", 0, 0, lv=2, nx=4)
    m.nappe((L - .2, yt, 2), (L + .2, yh, -E), (-.2, yh, -E), (.2, yt, 2), "toit", 0, 0, lv=2, nx=4)
    for x, s in ((-.2, 1), (L + .2, -1)):
        q = [(x + .4 * s, yt, 2), (x, yh, -E), (x, yh, P + E), (x + .4 * s, yt, 2)]
        m.face(q if s > 0 else [q[0], q[2], q[1], q[3]], [(.5, 0), (0, .5), (1, .5), (.5, 0)], "toit")
    for _, (x, y, z), face, l in FENETRES:
        n0 = len(m.f)
        pr = (.2 if face in ("west", "east") else E) + .05
        m.nappe((0, 1, pr), (0, 0, pr), (l, 0, pr), (l, 1, pr), "fenetre_loin", 0, 0, 2, 1)
        placer(m, n0, face, {"south": x, "north": L - x - l, "west": z, "east": P - z - l}[face], y)
    m.nappe((4.0, 3, 4.15), (4.0, 1, 4.15), (5.0, 1, 4.15), (5.0, 3, 4.15), "porte_dehors", 0, 0)
    m.nappe((2.3, 3.30, 4.11), (2.3, 2.6, 6.55), (7.7, 2.6, 6.55), (7.7, 3.30, 4.11), "auvent", 0, 0, lv=2, dos=True)
    return m.f


# ------------------------------------------------------------------------------------------------ cases : collisions et lumière
def pieces():
    """Cases d'air de la pièce."""
    return {(x, y, z) for x in range(L) for y in (1, 2, 3) for z in range(P)}


def reservees():
    """Cases qui portent déjà un autre bloc du jeu : elles ne dessinent rien, leurs voisines le font pour elles."""
    r = {BOITIER[0], PLAN_INT[0], *(a[0] for a in ALARMES)}
    r |= {(PLAN[0][0] + i, 0, PLAN[0][2]) for i in range(1)}
    for _, t, (x, y, z), _, (l, h) in PLACES:
        r |= {(x + i, y + j, z) for i in range(l) for j in range(PRIS[t])}
    return r


def bords():
    """Chaque morceau de paroi : (case de dedans, côté, case de dehors, côté vu de dehors, sorte) ; sorte : mur, porte, ou le nom d'une fenêtre."""
    o = []
    vit = {}
    for n, (x, y, z), f, l in FENETRES:
        for i in range(l):
            vit[((x + i, y, z) if f in ("south", "north") else (x, y, z + i), f)] = n
    for y in (1, 2, 3):
        for f, l in (("north", [(x, y, 0) for x in range(L)]), ("south", [(x, y, P - 1) for x in range(L)]), ("west", [(0, y, z) for z in range(P)]), ("east", [(L - 1, y, z) for z in range(P)])):
            d = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (-1, 0, 0), "east": (1, 0, 0)}[f]
            for c in l:
                s = vit.get((c, f)) or ("porte" if f == "south" and c[0] == PORTE[0] and y < 3 else "mur")
                o.append((c, f, tuple(a + b for a, b in zip(c, d)), {"north": "south", "south": "north", "west": "east", "east": "west"}[f], s))
    return o
