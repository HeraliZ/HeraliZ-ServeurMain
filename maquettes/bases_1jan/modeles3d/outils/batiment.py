"""Ce que tous les bâtiments partagent : parois percées, encadrements, fenêtres à store, pignons, cases et places lues par le jeu.

Un bâtiment (caravane.py, maison.py, garage.py) décrit la même chose : L, P (dedans, en blocs), SOL (case du plancher), HAUT (cases de hauteur), FENETRES, PORTES, LAMPES, PLACES,
BOITIER, ALARMES, CLOISONS… ; repère : dedans x 0 à L, z 0 à P, façade au sud ; les parois sont sur les bords des cases."""
import math

import numpy as np

from formes3d import DECOUPE, PLEIN, VERRE, Modele, rot

PRIS = {"trousse": 1, "etabli": 2, "rangement": 2, "etagere": 2, "coeur": 2, "vehicule": 0}              # hauteur prise par chaque meuble ; 0 : rien ne la réserve
DIR = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (-1, 0, 0), "east": (1, 0, 0)}
ENVERS = {"north": "south", "south": "north", "west": "east", "east": "west"}


def placer(m, n0, face, x0=0.0, y0=0.0, dim=(9, 4)):
    """Passe du repère « paroi vue de dehors » (x de gauche à droite, z vers dehors) au modèle."""
    L, P = dim
    q = {"south": (0, (x0, y0, P)), "north": (180, (L - x0, y0, 0)), "east": (90, (L, y0, P - x0)), "west": (-90, (0, y0, x0))}[face]
    m.bouger(n0, rot("y", q[0]), q[1])


def cadre_dehors(m, face, a, b, c, d, prof, dim, tex="alu", s=.07, h=.03):
    """Encadrement d'une ouverture, et son épaisseur ; prof : de la paroi de dedans à la tôle."""
    n0 = len(m.f)
    z = prof + h
    # repère : x le long de la paroi, z vers dehors ; posé ensuite
    for x0, x1, y0, y1, cote in ((a - s, c + s, d, d + s, "h"), (a - s, c + s, b - s, b, "b"), (a - s, a, b, d, "v"), (c, c + s, b, d, "v")):
        if cote == "v":
            m.nappe((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), tex, 0, .0, lv=.1)
        else:
            m.nappe((x0, y1, z), (x0, y0, z), (x1, y0, z), (x1, y1, z), tex, 0, .0, lv=.1)
    for p, q in (((a - s, b - s), (a - s, d + s)), ((c + s, d + s), (c + s, b - s)), ((a - s, d + s), (c + s, d + s))):
        m.nappe((p[0], p[1], prof - .02), (p[0], p[1], z), (q[0], q[1], z), (q[0], q[1], prof - .02), tex, .3, .05, lv=.05)
    # épaisseur de la paroi
    for p, q in (((a, d), (a, b)), ((c, b), (c, d)), ((c, d), (a, d)), ((a, b), (c, b))):
        m.nappe((p[0], p[1], 0), (p[0], p[1], z), (q[0], q[1], z), (q[0], q[1], 0), tex, .5, 0, lv=.12)
    placer(m, n0, face, dim=dim)


def cadre_dedans(m, face, pos, l, dim, tex="bois_trim", rideaux=True):
    """Encadrement de bois, appui, tringle et rideaux d'une fenêtre, vus de la pièce."""
    (x, y, z), (L, P) = pos, dim
    n0 = len(m.f)
    a, b, c, d, s, e = 0, 0, l, 1, .08, -.03
    for p in ((a - s, d, c + s, d + s), (a - s, b - s, c + s, b)):
        m.nappe((p[2], p[3], e), (p[2], p[1], e), (p[0], p[1], e), (p[0], p[3], e), tex, 0, 0, lv=.125)
    for x0, x1 in ((a - s, a), (c, c + s)):
        m.nappe((x0, b, e), (x0, d, e), (x1, d, e), (x1, b, e), tex, 0, 0, lv=.125)
    m.nappe((c + s, b, -.13), (c + s, b - .03, -.13), (a - s, b - .03, -.13), (a - s, b, -.13), tex, 0, 0, lv=.06)
    m.nappe((c + s, b, 0), (c + s, b, -.13), (a - s, b, -.13), (a - s, b, 0), tex, 0, 0, lv=.125)
    if not rideaux:
        return placer(m, n0, face, {"south": x, "north": L - x - l, "west": z, "east": P - z - l}[face], y, dim)
    m.barre((a - .28, d + .14, -.13), (c + .28, d + .14, -.13), .025, .025, tex, "gdb", lv=.06)
    m.genre = DECOUPE
    for x0, x1, k in ((a - .26, a + .07, 0), (c - .07, c + .26, .17)):
        ps = [x0, (x0 + x1) / 2, x1]
        for i in range(2):
            za, zb = (-.10, -.17) if i % 2 == 0 else (-.17, -.10)
            m.nappe((ps[i + 1], d + .15, zb), (ps[i + 1], b - .10, zb), (ps[i], b - .10, za), (ps[i], d + .15, za), "rideau", k + i * .16, 0, lu=.16, lv=1.25, dos=True)
    m.genre = PLEIN
    placer(m, n0, face, {"south": x, "north": L - x - l, "west": z, "east": P - z - l}[face], y, dim)


def fenetre(t, face, pos, l, piece, dim, cadre="alu"):
    """Une des quatre pièces d'une fenêtre : store_ferme, store_ouvert, battant_ferme, battant_ouvert. Mêmes formes pour toutes, posées sur chaque paroi."""
    m = Modele(t)
    L, P = dim
    if piece.startswith("store"):
        m.dedans = True
        y = .02 if piece == "store_ferme" else .80
        m.barre((l + .08, .965, -.055), (-.08, .965, -.055), .085, .085, "store", "gdhb", v=.05, lv=.09, lu=l)
        m.nappe((l + .08, .95, -.045), (l + .08, y, -.045), (-.08, y, -.045), (-.08, .95, -.045), "store", 0, y, lu=l, lv=.93 - y)
        m.nappe((-.08, .95, -.035), (-.08, y, -.035), (l + .08, y, -.035), (l + .08, .95, -.035), "store_dos", 0, y, lu=l, lv=.93 - y)
        m.barre((l + .08, y, -.045), (-.08, y, -.045), .035, .035, "bois_trim", "gdb", lv=.05, lu=l)
        if y < .1:                                                       # glissières : pas un jour sur les côtés
            m.nappe((0, 1, 0), (0, 0, 0), (0, 0, -.036), (0, 1, -.036), "bois_trim", lv=.125)
            m.nappe((l, 1, -.036), (l, 0, -.036), (l, 0, 0), (l, 1, 0), "bois_trim", lv=.125)
            m.nappe((0, 1, 0), (0, 1, -.036), (l, 1, -.036), (l, 1, 0), "bois_trim", lu=l, lv=.05)
        m.barre((l / 2, y, -.055), (l / 2, y - .10 if y > .1 else y + .10, -.07), .012, .012, "sombre", "gdh", haut=(1, 0, 0), lv=.05)
    else:
        ouvert = piece.endswith("ouvert")
        c, z = .05, .02
        m.nue = True
        for s, zz in ((1, z + .03), (-1, z)):
            m.dedans = s < 0 and not ouvert
            for a in (((0, l, 0, .03 + c)), ((0, l, .97 - c, 1))):
                q = ((a[0], a[3], zz), (a[0], a[2], zz), (a[1], a[2], zz), (a[1], a[3], zz))
                m.nappe(*(q if s > 0 else q[::-1]), cadre, 0, .03, lv=.05)
            for x in ((0, l / 2 - c / 2, l - c) if l > 1 else (0, l - c)):
                q = ((x, .03 + c, zz), (x + c, .03 + c, zz), (x + c, .97 - c, zz), (x, .97 - c, zz))
                m.nappe(*(q if s > 0 else (q[3], q[2], q[1], q[0])), cadre, .2, .03, lv=.05)
            m.genre = VERRE
            q = ((c, .97 - c, zz), (c, .03 + c, zz), (l - c, .03 + c, zz), (l - c, .97 - c, zz))
            m.nappe(*(q if s > 0 else (q[3], q[2], q[1], q[0])), "verre", 0, 0, l, 1)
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
    placer(m, 0, face, {"south": x, "north": L - x - l, "west": z, "east": P - z - l}[face], y, dim)
    return m.f


def montant(m, g, d, y0, y1, tex, n=2):
    """Planche ou profilé debout entre deux points (x, z), vu de face de gauche à droite : l'image court vers le haut."""
    _, h = m.t[tex]
    for i in range(n):
        a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        m.face([(g[0], b, g[1]), (g[0], a, g[1]), (d[0], a, d[1]), (d[0], b, d[1])], [(1.95, 0), (.05, 0), (.05, h), (1.95, h)], tex)


def poteau(m, x0, x1, z0, z1, y0, y1, tex, faces="onse", n=1):
    """Poteau carré ; h : son dessus."""
    for f, g, d in (("s", (x0, z1), (x1, z1)), ("n", (x1, z0), (x0, z0)), ("e", (x1, z1), (x1, z0)), ("o", (x0, z0), (x0, z1))):
        if f in faces:
            montant(m, g, d, y0, y1, tex, n)
    if "h" in faces:
        m.nappe((x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0), tex, 0, 0, lu=x1 - x0, lv=min(z1 - z0, m.t[tex][1]))


def trous(C, face, dec=0.0, haut=None):
    """Ouvertures d'une paroi, pour nappe() : le long de la paroi vue de dehors de gauche à droite ; dec : décalage du début de la nappe ; haut : sa hauteur de départ.
    Sans haut : (début, bas, fin, haut) en coordonnées de la paroi."""
    o = []
    for _, (x, y, z), f, l, h in [(n, p, f, l, 1) for n, p, f, l in C.FENETRES] + list(C.PORTES):
        if f == face:
            a = {"south": x, "north": C.L - x - l, "west": z, "east": C.P - z - l}[f]
            o.append((a, y, a + l, y + h))
    return o if haut is None else [(a + dec, haut - d, c + dec, haut - b) for a, b, c, d in o]


def trous_dedans(C, face, haut):
    """Les mêmes vues de dedans, pour une nappe qui va d'un bout à l'autre de la paroi."""
    l = C.L if face in ("south", "north") else C.P
    return [(l - c, haut - d, l - a, haut - b) for a, b, c, d in trous(C, face)]


def couper(poly, a, b, c):
    """Garde du polygone (x, y) le côté a x + b y <= c."""
    o = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        dp, dq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if dp <= 1e-9:
            o.append(p)
        if (dp < -1e-9 and dq > 1e-9) or (dp > 1e-9 and dq < -1e-9):
            t = dp / (dp - dq)
            o.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return o


def pignon(m, pt, z0, z1, mont, tex, pas=2.0, v0=0.0, echelle=1.0, u0=0.0):
    """Triangle de mur sous un toit à deux pans, coupé aux bords de l'image. pt(a, h) : point du monde, a le long de la base vue de dehors, h au-dessus d'elle."""
    larg, tl, th = z1 - z0, *m.t[tex]
    p, zm = mont / (larg / 2), (z0 + z1) / 2
    pl, ph = tl / echelle, th / echelle
    for i in range(math.floor((z0 + u0) / pl), math.ceil((z1 + u0) / pl)):
        for j in range(math.ceil((mont + v0) / ph) + 1):
            a0, a1, h0, h1 = i * pl - u0, (i + 1) * pl - u0, (j - 1) * ph + v0, j * ph + v0          # v0 : hauteur où tombe un bord d'image
            q = [(a0, h1), (a0, h0), (a1, h0), (a1, h1)]
            for c in ((0, -1, 0), (-p, 1, -p * z0), (p, 1, p * z1)):
                q = couper(q, *c) if q else q
            q = [k for n, k in enumerate(q) if math.dist(k, q[n - 1]) > 1e-6] if q else q
            if len(q) < 3:
                continue
            uv = [((a - a0) * echelle, (h1 - h) * echelle) for a, h in q]
            for k in range(1, len(q) - 1, 2):
                l = [0, k, k + 1, min(k + 2, len(q) - 1)]
                m.face([pt(*q[n]) for n in l], [uv[n] for n in l], tex)


def toit_deux_pans(m, x0, x1, z0, z1, y, mont, tex, d=.45, dx=.40, ep=.14, rive="moulure", sous="mur_brut", nx=5, echelle=1.0, faitage=True):
    """Deux pans lisses, faîtage le long de x ; débord d en bas, dx aux pignons. Le dessous ne se montre qu'aux débords."""
    zm, dem = (z0 + z1) / 2, (z1 - z0) / 2
    p = mont / dem
    f, yb, a, b = y + mont + ep, y - d * p + ep, x0 - dx, x1 + dx
    lp = math.hypot(dem + d, f - yb)
    for s in (1, -1):
        zb, zw = zm + s * (dem + d), zm + s * dem
        g, h = (a, b) if s > 0 else (b, a)
        m.nappe((g, f, zm), (g, yb, zb), (h, yb, zb), (h, f, zm), tex, 0 if s > 0 else 1.0, 0, lu=(b - a) * echelle, lv=lp * echelle)
        m.nappe((g, yb, zb), (g, yb - ep, zb), (h, yb - ep, zb), (h, yb, zb), rive, 0, 0, lu=min(2 * nx, b - a), lv=.125, nx=nx)
        m.nappe((g, yb - ep, zb), (g, y, zw), (h, y, zw), (h, yb - ep, zb), sous, 0, .2, lu=2 * nx, lv=.5, nx=nx)
        for x, e in ((a, -1), (b, 1)):                                   # rives et dessous des pignons
            q = [(x, f, zm), (x, f - ep, zm), (x, yb - ep, zb), (x, yb, zb)]
            uv = [(0, 0), (0, .125), (2, .125), (2, 0)]
            n = max(1, math.ceil(lp / m.maxi))
            for i in range(n):
                t0, t1 = i / n, (i + 1) / n
                mixe = lambda A, B, t: tuple(A[k] + (B[k] - A[k]) * t for k in range(3))  # noqa: E731
                r = [mixe(q[0], q[3], t0), mixe(q[1], q[2], t0), mixe(q[1], q[2], t1), mixe(q[0], q[3], t1)]
                k = e * s < 0
                m.face(r if k else r[::-1], uv if k else uv[::-1], rive)
                xi = x - e * dx
                r = [mixe(q[1], q[2], t0), mixe(q[1], q[2], t1)]
                r = [r[0], r[1], (xi, *r[1][1:]), (xi, *r[0][1:])]
                v = [(0, .2), (2, .2), (2, .5), (0, .5)]
                m.face(r if not k else r[::-1], v if not k else v[::-1], sous)
        if faitage:
            m.nappe((g, f + .05, zm), (g, f - .17, zm + s * .24), (h, f - .17, zm + s * .24), (h, f + .05, zm), tex, .3, .03, lu=2 * nx, lv=.20, nx=nx)


def cloisons(m, C, tex):
    """Les deux faces de chaque cloison et ses passages. tex(case) : l'image des murs de la pièce où est cette case."""
    e = .03
    for axe, k, a, b, ouv in C.CLOISONS:
        h = C.PLAF - C.SOL
        for s in (1, -1):
            bornes = sorted({a, b} | {q for q in C.COUPES.get((axe, k, s), ()) if a < q < b})       # une autre cloison arrive là : la pièce change
            for p, q in zip(bornes[:-1], bornes[1:]):
                c = (k if s > 0 else k - 1, C.SOL, p) if axe == "x" else (p, C.SOL, k if s > 0 else k - 1)
                X = k + s * e
                # vue de la pièce : de gauche à droite
                if axe == "x":
                    g, d = ((X, q), (X, p)) if s > 0 else ((X, p), (X, q))
                else:
                    g, d = ((q, X), (p, X)) if s < 0 else ((p, X), (q, X))
                l = q - p
                inv = (axe == "x") == (s > 0)
                t = [((q - o1) if inv else (o0 - p), h - 2, (q - o0) if inv else (o1 - p), h) for o0, o1 in ouv if o0 >= p and o1 <= q]
                m.nappe((g[0], C.PLAF, g[1]), (g[0], C.SOL, g[1]), (d[0], C.SOL, d[1]), (d[0], C.PLAF, d[1]), tex(c), nx=math.ceil(l / 2), ny=2, trous=t)
        for o0, o1 in ouv:                                               # chambranle : deux faces et l'épaisseur
            n0, l = len(m.f), o1 - o0
            for s in (1, -1):
                zz, w = s * (e + .03), .10
                for q in (((-w, 2 + w), (-w, 0), (0, 0), (0, 2 + w)), ((l, 2 + w), (l, 0), (l + w, 0), (l + w, 2 + w)), ((0, 2 + w), (0, 2), (l, 2), (l, 2 + w))):
                    q = q if s > 0 else (q[3], q[2], q[1], q[0])
                    p3 = [(x, y, zz) for x, y in q]
                    vert = abs(q[0][1] - q[1][1]) > 1
                    m.nappe(*((p3[1], p3[2], p3[3], p3[0]) if vert else p3), "bois_trim", 0, 0, lv=.125)
            z = e + .03
            for p, q in (((0, 2), (0, 0)), ((l, 0), (l, 2)), ((l, 2), (0, 2))):
                m.nappe((p[0], p[1], -z), (p[0], p[1], z), (q[0], q[1], z), (q[0], q[1], -z), "bois_trim", .3, 0, lv=.12)
            if axe == "x":
                m.bouger(n0, rot("y", -90), (k, C.SOL, o0))
            else:
                m.bouger(n0, d=(o0, C.SOL, k))


# ------------------------------------------------------------------------------------------------ cases
def pieces(C):
    """Cases d'air de dedans."""
    return {(x, y, z) for x in range(C.L) for y in range(C.SOL, C.SOL + C.HAUT) for z in range(C.P)}


def prises(t, pos, face, l, p=1):
    """Cases d'une place ; pos : la plus petite."""
    x, y, z = pos
    a, b = (l, p) if face in ("south", "north") else (p, l)
    return [(x + i, y + j, z + k) for i in range(a) for j in range(PRIS[t]) for k in range(b)]


def reservees(C):
    """Cases qui portent déjà un autre bloc du jeu : elles ne dessinent rien, leurs voisines le font pour elles."""
    r = {q[0] for q in (C.BOITIER, C.PLAN_INT, C.PLAN, *C.ALARMES) if q}
    for _, t, p, f, (l, h) in C.PLACES:
        r |= set(prises(t, p, f, l, h))
    return r


def bords(C):
    """Chaque morceau de paroi : (case de dedans, côté, case voisine, côté vu d'elle, sorte) ; sorte : mur, cloison, ou le nom d'une porte ou d'une fenêtre."""
    o, vit = [], {}
    for n, (x, y, z), f, l, h in [(n, p, f, l, 1) for n, p, f, l in C.FENETRES] + list(C.PORTES):
        for i in range(l):
            for j in range(h):
                vit[((x + i, y + j, z) if f in ("south", "north") else (x, y + j, z + i), f)] = n
    for y in range(C.SOL, C.SOL + C.HAUT):
        for f, l in (("north", [(x, y, 0) for x in range(C.L)]), ("south", [(x, y, C.P - 1) for x in range(C.L)]), ("west", [(0, y, z) for z in range(C.P)]), ("east", [(C.L - 1, y, z) for z in range(C.P)])):
            for c in l:
                o.append((c, f, tuple(a + b for a, b in zip(c, DIR[f])), ENVERS[f], vit.get((c, f)) or "mur"))
        for axe, k, a, b, ouv in C.CLOISONS:
            for i in range(a, b):
                if y < C.SOL + 2 and any(p <= i < q for p, q in ouv):
                    continue
                c, d = ((k - 1, y, i), (k, y, i)) if axe == "x" else ((i, y, k - 1), (i, y, k))
                f = "east" if axe == "x" else "south"
                o.append((c, f, d, ENVERS[f], "cloison"))
    return o
