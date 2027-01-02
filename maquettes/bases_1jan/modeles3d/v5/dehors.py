"""Le terrain autour : allée, massifs, haie, table du plan ; le ciel peint ; le personnage en blocs qui donne l'échelle."""
import math
import random

import numpy as np

import meubles as M
from batir import ACIER, BOIS, MIEL, NOIR
from forme import DECOUPE

SOLEIL = (.50, .62, .66)


def sol(m, x0, z0, x1, z1, y, tex, t="#ffffff", dens=8, u=0.0, v=0.0):
    with m.avec(dens=dens):
        m.nappe((x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0), tex, u, v, t=t)


def dalles(m, x0, z0, nx, nz, c=4.0, y=.05, t="#ffffff"):
    for i in range(nx):
        for j in range(nz):
            m.boite((x0 + i * c, -.1, z0 + j * c), (x0 + (i + 1) * c, y, z0 + (j + 1) * c), "dalle_grande", t, 0, "nseoh", sur={"h": ("dalle_grande", t, 4, 4)})


def massif(m, x0, z0, x1, z1, graine, n_b=3, n_a=2, n_h=5, bord=True):
    """Massif : paillis, bordure de pierre, buissons pourpres, agaves, herbes blondes."""
    g = random.Random(graine)
    sol(m, x0, z0, x1, z1, .10, "terre")
    if bord:
        for a, b in (((x0, z1 - .14), (x1, z1)), ((x0, z0), (x1, z0 + .14)), ((x0, z0), (x0 + .14, z1)), ((x1 - .14, z0), (x1, z1))):
            m.boite((a[0], -.05, a[1]), (b[0], .17, b[1]), "peint", "#cfc8ba", .025, "nseoh")
    L, P = x1 - x0, z1 - z0
    pris = []

    def place(r):
        for _ in range(60):
            x, z = x0 + .3 + r * .5 + g.random() * (L - .6 - r), z0 + .3 + r * .4 + g.random() * (P - .6 - r * .8)
            if all(math.hypot(x - a, z - b) > (r + q) * .62 for a, b, q in pris):
                break
        pris.append((x, z, r))
        return x, z
    for _ in range(n_a):
        agave(m, *place(.9), g.uniform(.95, 1.25), g.random())
    for _ in range(n_b):
        buisson(m, *place(.8), g.uniform(.55, .75), g.choice(("#a8555a", "#8fae62", "#7c9f5c", "#b0605a")), g.random())
    for _ in range(n_h):
        herbes(m, *place(.4), g.uniform(.6, .9), g.random())


def agave(m, x, z, s, gr, t="#8ab46c"):
    g = random.Random(gr)
    with m.avec(dens=8):
        for k, (n, o, L) in enumerate(((6, 8, 1.0), (8, 30, 1.0), (8, 55, .85))):
            for i in range(n):
                with m.en((x, .08, z), y=360 * (i + .5 * (k % 2)) / n + g.uniform(-9, 9)):
                    M.feuille(m, s * L * g.uniform(.9, 1.1), .20 * s, o + g.uniform(-5, 5), 16, t, 3)


def buisson(m, x, z, s, t, gr, n=20, y=.1):
    """Boule de rameaux : des cartes penchées, plus sombres au cœur."""
    g = random.Random(gr)
    from forme import hexa
    c = np.array(hexa(t))
    with m.avec(genre=DECOUPE, dens=6):
        for i in range(n):
            a, h = g.uniform(0, 360), g.random()
            r, e = s * (.55 + .35 * g.random()) * math.sqrt(1 - .55 * h * h), g.uniform(-68, -18) * (1 - .25 * h)
            with m.en((x + math.sin(math.radians(a)) * r * .72, y + s * (.16 + .85 * h), z + math.cos(math.radians(a)) * r * .72), y=a, x=e):
                q = s * .62
                m.nappe((-q, q, 0), (-q, -q, 0), (q, -q, 0), (q, q, 0), "buisson", 0, 0, 1, 1, tuple(np.clip(c * (1.05 + .45 * h), 0, 1.4)), dos=True)


def herbes(m, x, z, s, gr, y=.06, t="#ffffff"):
    g = random.Random(gr)
    with m.avec(genre=DECOUPE, dens=6):
        for k in range(3):
            with m.en((x, y, z), y=60 * k + g.uniform(-12, 12)):
                m.nappe((-s * .55, s, 0), (-s * .55, 0, 0), (s * .55, 0, 0), (s * .55, s, 0), "herbes", 0, 0, 1, 1, t, dos=True)


def haie(m, a, b, axe="x", h=2.3, p=1.0):
    """Haie taillée au carré sur un muret clair ; a : coin bas, longueur b le long de l'axe."""
    x, z = a
    q = (x + b, z + p) if axe == "x" else (x + p, z + b)
    with m.avec(dens=5):
        m.boite((x, .5, z), (q[0], h, q[1]), "haie", "#ffffff", .10, "nseoh")
        m.boite((x - .1, -.05, z - .1), (q[0] + .1, .5, q[1] + .1), "peint", "#d6cfc0", .03, "nseoh")


def grille(m, x0, z0, L, axe="x", y=.0, h=2.9):
    """Muret clair et grille de fer noire, piliers."""
    n = max(1, round(L / 4))
    dx, dz = (1, 0) if axe == "x" else (0, 1)
    p = lambda s, w: (x0 + dx * s + dz * w, z0 + dz * s + dx * w)  # noqa: E731
    with m.avec(dens=5):
        a, b = p(0, -.14), p(L, .14)
        m.boite((a[0], -.05, a[1]), (b[0], .95, b[1]), "peint", "#dcd5c6", .03, "nseoh")
        for i in range(n + 1):
            a, b = p(L * i / n - .28, -.28), p(L * i / n + .28, .28)
            m.boite((a[0], -.05, a[1]), (b[0], h - .3, b[1]), "peint", "#dcd5c6", .03, "nseo")
            a, b = p(L * i / n - .36, -.36), p(L * i / n + .36, .36)
            m.boite((a[0], h - .3, a[1]), (b[0], h - .14, b[1]), "peint", "#efe9dd", .03)
        for yy in (1.15, h - .55):
            a, b = p(0, -.025), p(L, .025)
            m.boite((a[0], yy, a[1]), (b[0], yy + .05, b[1]), "peint", NOIR, 0, "nseohb")
        k = int(L / .26)
        for i in range(k):
            a, b = p(L * (i + .5) / k - .018, -.018), p(L * (i + .5) / k + .018, .018)
            m.boite((a[0], .95, a[1]), (b[0], h - .25, b[1]), "peint", NOIR, 0, "nseoh")


def cypres(m, x, z, h, gr=0):
    g = random.Random(gr)
    with m.avec(dens=4), m.en((x, 0, z), y=g.uniform(0, 360)):
        r = h * .155
        P = [(.14, 0), (.14, .25), (r * .75, .45), (r, h * .22), (r * .95, h * .42), (r * .72, h * .66), (r * .40, h * .86), (0, h)]
        m.tour(P, 9, "haie", "#d8ecc8")


def table_plan(m, x, z, a=0):
    """Table du plan : plateau de bois épais, pieds d'acier, plan bleu déroulé, rouleaux, crayons, mètre, tasse."""
    with m.en((x, .05, z), y=a):
        L, p, h = 1.55, .78, 1.0
        for i in range(4):
            m.boite((-L, h - .09, -p + i * p / 2), (L, h, -p + (i + 1) * p / 2), "bois", "#9c6a42", .014)
        m.boite((-L + .05, h - .17, -p + .05), (L - .05, h - .09, p - .05), "bois", "#7d5335", 0, "nseob")
        for s in (-1, 1):
            for q in (-1, 1):
                m.poutre((s * (L - .15), 0, q * (p - .02)), (s * (L - .24), h - .12, q * (p - .26)), .07, .07, "peint", "#4d545a", .012, haut=(0, 0, 1))
            m.boite((s * (L - .18) - .03, .28, -p + .1), (s * (L - .18) + .03, .34, p - .1), "peint", "#4d545a", .01)
        m.boite((-L + .18, .28, -.03), (L - .18, .34, .03), "peint", "#4d545a", .01)
        n = 8                                                            # le plan, un peu ondulé
        X = [-1.15 + 1.95 * i / n for i in range(n + 1)]
        Y = [h + .006 + .05 * max(0, abs(i - n / 2) - 2.4) ** 2 * .6 + .006 * (i % 2) for i in range(n + 1)]
        for i in range(n):
            m.face([(X[i], Y[i], -.62), (X[i], Y[i], .56), (X[i + 1], Y[i + 1], .56), (X[i + 1], Y[i + 1], -.62)], [(2 * i / n, 0), (2 * i / n, 1.25), (2 * (i + 1) / n, 1.25), (2 * (i + 1) / n, 0)], "plan_bleu")
        for xx, zz, aa, l in ((1.18, -.05, 8, .95), (1.36, .05, -4, .8)):
            with m.en((xx, h + .055, zz), y=aa):
                with m.en((0, 0, -l / 2), x=90):
                    m.tour([(.055, 0), (.055, l)], 10, "peint", "#f4f6f8", (True, True))
                    m.tour([(.036, l + .002), (.0, l + .002)], 10, "peint", "#3f74b8")
        for xx, zz, aa, c in ((.35, .66, 78, "#e2a33a"), (.15, .69, 102, "#d5503c")):
            with m.en((xx, h + .014, zz), y=aa):
                m.boite((-.013, -.013, -.16), (.013, .013, .12), "peint", c)
                m.poutre((0, 0, .12), (0, 0, .16), .016, .016, "peint", "#ecd2a4")
        with m.en((.78, h, .55), y=-18):
            m.boite((-.09, 0, -.07), (.09, .11, .07), "peint", "#e0ab46", .03)
            m.boite((-.09, .0, .07), (-.06, .02, .28), "peint", "#f4e9b8", 0)
        with m.en((-1.33, h, .42)):
            m.tour([(.055, 0), (.06, .13), (.05, .13), (.046, .03)], 10, "peint", "#f2efe6")
            m.disque(.05, .10, 8, "peint", "#4b3020")


def baril(m, x, z, t="#3d5fa8"):
    with m.en((x, .05, z)):
        m.tour([(.29, 0), (.31, .03), (.31, .30), (.33, .32), (.33, .36), (.31, .38), (.31, .62), (.33, .64), (.33, .68), (.31, .70), (.31, .96), (.28, 1.0)], 12, "peint", t, (False, True))


def materiaux(m, x, z):
    """Planches et parpaings bien rangés sur deux cales, un baril."""
    with m.en((x, .02, z), y=6):
        for zz in (-.6, .6):
            m.boite((-.6, 0, zz - .07), (.6, .12, zz + .07), "bois", "#8f6a48", .01)
        for j in range(3):
            for i in range(4):
                m.boite((-.58 + i * .29, .12 + j * .11, -1.3 + .05 * ((i + j) % 2)), (-.31 + i * .29, .22 + j * .11, 1.3), "bois", MIEL, .01)
    with m.en((x + 1.7, .02, z - .5), y=-4):
        for j in range(3):
            for i in range(2):
                for k in range(3 if j < 2 else 2):
                    m.boite((-.5 + i * .5, j * .25, -.75 + k * .5), (-.02 + i * .5, .24 + j * .25, -.27 + k * .5), "peint", "#c9c7c0", .02, "nseoh")
    baril(m, x + 1.6, z + 1.35)
    baril(m, x + 2.4, z + 1.0, "#c0563f")


def terrain(m):
    """Terrain de 41 sur 41 : x de -8,5 à 32,5, z de -10 à 31."""
    with m.avec(groupe="dehors"):
        sol(m, -60, -60, 90, 90, -.03, "pelouse", dens=2.5)
        dalles(m, -.25, 13.05, 2, 5)
        dalles(m, 7.75, 17.05, 4, 1)
        dalles(m, 7.75, 21.05, 4, 2)
        dalles(m, 11.8, 15.05, 1, 1, 2.0)
        sol(m, 24.1, -6, 32, 28.9, .0, "gravier", dens=6)
        sol(m, 7.75, 14.9, 24.1, 17.05, .0, "gravier", dens=8)
        massif(m, 7.9, 15.0, 11.6, 16.9, 4, 2, 2, 5)
        massif(m, 14.0, 15.0, 23.9, 16.9, 12, 4, 3, 10)
        massif(m, 17.1, 13.25, 23.6, 14.8, 8, 3, 1, 7)
        massif(m, -3.2, 13.1, -.4, 19.5, 21, 3, 2, 7)
        haie(m, (-9, -10), 42.5)
        haie(m, (-9, -9), 40, "z")
        haie(m, (32.5, -9), 40, "z")
        grille(m, -8.5, 11.5, 8.0)
        for x, z, h in ((-5.5, 7.5, 7.5), (-6.8, 9.3, 6.0), (30.6, -3.0, 8.0), (28.3, -5.5, 6.8)):
            cypres(m, x, z, h, x)
        materiaux(m, 27.0, 10.3)
        g = random.Random(5)
        for _ in range(34):
            x, z = g.uniform(24.8, 32), g.uniform(-4, 27)
            if x > 30.8 or z > 15:
                herbes(m, x, z, g.uniform(.45, .8), g.random(), 0)
        for _ in range(12):
            buisson(m, 31.2 + g.uniform(-.4, .6), g.uniform(-4, 28), g.uniform(.5, .7), g.choice(("#8fae5c", "#a8555a", "#7d9f55")), g.random())


def terrain_caravane(m):
    """Le même soin autour de la caravane : gravier clair, pas japonais de dalles, massifs, haie, grille."""
    with m.avec(groupe="dehors"):
        sol(m, -60, -60, 90, 90, -.03, "pelouse", dens=2.5)
        sol(m, -3.2, -2.5, 21.5, 16.5, .0, "gravier", dens=7)
        dalles(m, 8.25, 10.75, 2, 3, 2.0)
        dalles(m, -3.2, 16.75, 7, 2)
        massif(m, 5.6, 9.95, 8.1, 11.3, 4, 1, 1, 5)
        massif(m, 12.3, 9.85, 15.2, 11.3, 9, 2, 1, 5)
        massif(m, 13.3, 6.2, 18.2, 7.9, 31, 3, 2, 6)
        massif(m, -.2, 6.9, 5.2, 8.5, 17, 2, 2, 6)
        haie(m, (-9, -7), 42.5)
        haie(m, (-9, -6), 24, "z")
        haie(m, (23.5, -6), 30, "z")
        for x, z, h in ((-5.0, -3.5, 7.5), (-6.4, -1.0, 6.2), (20.9, -4.0, 8.0)):
            cypres(m, x, z, h, x)
        materiaux(m, 20.2, 2.4)


# ------------------------------------------------------------------------------------------------ personnage en blocs
def peaux(images):
    """Peau du personnage d'échelle, un point par seizième de bloc, comme dans le jeu."""
    g = np.random.default_rng(3)
    VESTE, FONCE, PANT, PEAU, CHEV, SAC, CUIR = ("#8c3f3c", "#6d2f30", "#4a5568", "#d3a07a", "#4a3326", "#4f6a52", "#d8a23e")
    from forme import hexa

    def a(l, h, c, k=.05):
        o = np.ones((h, l, 4))
        o[..., :3] = np.array(hexa(c)) * (1 + k * (g.random((h, l, 1)) - .5) * 2)
        return o
    D = {}
    t = a(8, 8, PEAU)
    t[:2, :, :3] = a(8, 2, CHEV)[..., :3]
    t[2, [0, 7], :3] = hexa(CHEV)
    t[4, [1, 6], :3], t[4, [2, 5], :3] = hexa("#f2efe6"), hexa("#3d5a66")
    t[3, [1, 2, 5, 6], :3] = hexa("#5b402f")
    t[6:, 1:7, :3] = hexa("#7a5540")
    t[6, 3:5, :3] = hexa("#b3745f")
    D["tete_s"] = t
    for k in "neo":
        t = a(8, 8, CHEV)
        if k != "n":
            t[3:, 2:6, :3] = a(4, 5, PEAU)[..., :3]
            t[3:5, 3:5, :3] = hexa("#c08c68")
        else:
            t[6:, :, :3] = a(8, 2, PEAU)[..., :3]
        D["tete_" + k] = t
    D["tete_h"], D["tete_b"] = a(8, 8, CHEV), a(8, 8, PEAU)
    for k, l in (("s", 8), ("n", 8), ("e", 4), ("o", 4)):
        t = a(l, 12, VESTE)
        t[10:, :, :3] = hexa(FONCE)
        if k == "s":
            t[:10, 3:5, :3] = hexa("#e9e2d2")
            t[:10, [2, 5], :3] = hexa(FONCE)
        if k == "n":
            t[:3, 1:7, :3] = hexa(FONCE)
        D["torse_" + k] = t
        t = a(4, 12, VESTE)
        t[8, :, :3], t[9:, :, :3] = hexa(FONCE), a(4, 3, PEAU)[..., :3]
        D["bras_" + k] = t
        t = a(4, 12, PANT)
        t[9:, :, :3] = a(4, 3, "#4d392b")[..., :3]
        t[11, :, :3] = hexa("#d9d2c2")
        D["jambe_" + k] = t
        t = a(6 if k in "sn" else 3, 8, SAC)
        t[2, :, :3] = hexa(CUIR)
        t[4:7, 1:-1, :3] = hexa("#5f7d61")
        if k == "n":
            t[4, 2:4, :3] = hexa(CUIR)
        D["sac_" + k] = t
    for p, l, q, c in (("torse", 8, 4, VESTE), ("bras", 4, 4, VESTE), ("jambe", 4, 4, PANT), ("sac", 6, 3, SAC)):
        D[p + "_h"] = D[p + "_b"] = a(l, q, c)
    for n, v in D.items():
        images["j_" + n] = (np.clip(v, 0, 1).astype(np.float32), (1, 1), "net")


def joueur(m, x, y, z, a=0, pas=14, bras=(0, 0), tete=(0, 0)):
    u = .9375 / 16

    def bloc(p, l, h, q):
        m.boite((-l / 2 * u, 0, -q / 2 * u), (l / 2 * u, h * u, q / 2 * u), "peint", sur={f: (f"j_{p}_{f}", "#ffffff", 1, 1) for f in "nseohb"})

    def membre(p, xx, yy, ang, l=4, q=4):
        with m.en((xx * u, yy * u, 0), x=ang), m.en((0, -12 * u + (2 * u if p == "bras" else 0), 0)):
            bloc(p, l, 12, q)
    with m.en((x, y, z), y=a), m.avec(dens=16):
        membre("jambe", -2, 12, pas), membre("jambe", 2, 12, -pas)
        with m.en((0, 12 * u, 0)):
            bloc("torse", 8, 12, 4)
        membre("bras", -6, 22, bras[0]), membre("bras", 6, 22, bras[1])
        with m.en((0, 24 * u, 0), y=tete[0]), m.en((0, 0, 0), x=tete[1]):
            bloc("tete", 8, 8, 8)
        with m.en((0, 14 * u, -3.5 * u)):
            bloc("sac", 6, 8, 3)


# ------------------------------------------------------------------------------------------------ ciel peint
def ciel(nuages, graine=7):
    """Fonction direction -> couleur : bleu franc, gros nuages crème ombrés de bleu, collines lointaines ; nuages : [(azimut, hauteur de la base, demi-largeur, hauteur)] en degrés."""
    from scipy.ndimage import gaussian_filter
    from forme import hexa
    g = np.random.default_rng(graine)
    W, H = 3072, 586                                                     # même échelle dans les deux sens
    az = np.linspace(0, 2 * np.pi, W, endpoint=False)
    el = np.linspace(0, 1.2, H)[:, None]
    X, Y = np.meshgrid(np.arange(W), np.arange(H))

    def flou(o):
        v = gaussian_filter(g.standard_normal((H, W)), o, mode=("nearest", "wrap"))
        return v / v.std()
    dens = np.full((H, W), -1.0)
    for cx, cy, l, h in nuages:                                          # un nuage : des boules sur une base plate
        for k in range(46):
            u = g.uniform(-1, 1)
            r = h * g.uniform(.22, .50) * (1 - .45 * abs(u))
            x, y = (cx + u * l) / 360 * W, (cy + h * (1 - u * u) * g.uniform(0, .75)) / 68.75 * H
            d = 1 - np.hypot((X - x + W / 2) % W - W / 2, (Y - y) * np.where(Y < y, 1.7, 1)) / (r / 360 * W)
            dens = np.maximum(dens, d)
    b = .5 * flou(22) + .32 * flou(10) + .2 * flou(5) + .13 * flou(2.5) + .05 * flou(1.3)
    dens = dens + .17 * b
    m = np.clip(dens / .11, 0, 1)
    m = np.maximum(m * m * (3 - 2 * m), .16 * np.clip(flou((16, 90)) - .5, 0, 1))
    # éclairé d'en haut : densité accumulée au-dessus
    dessus = gaussian_filter(np.roll(np.clip(dens, 0, 2), (-16, 10), (0, 1)), (8, 8), mode=("nearest", "wrap"))
    ecl = np.clip(1.10 - 1.05 * dessus + .07 * b, .0, 1)
    coul = np.array([.66, .74, .86]) * (1 - ecl[..., None]) + np.array([1.0, .97, .90]) * ecl[..., None]
    haut, bas = np.array([.235, .50, .835]), np.array([.70, .855, .955])
    base = bas + (haut - bas) * np.clip(el * 1.35, 0, 1)[..., None] ** .72
    img = base * (1 - m[..., None] * .96) + coul * m[..., None] * .96
    for h, k, c in ((.085, 3, "#8fb0c4"), (.055, 9, "#7fa086"), (.032, 17, "#688a58")):  # collines rondes
        r = sum(np.sin(az * k * f + g.uniform(0, 6)) / f for f in (1, 2, 3))
        l = h * (.75 + .22 * r)
        k2 = np.clip((l[None, :] - el) / .004 + .5, 0, 1)[..., None]
        img = img * (1 - k2) + hexa(c) * k2

    def f(d):
        a = (np.arctan2(d[..., 0], -d[..., 2]) % (2 * np.pi)) / (2 * np.pi) * W
        e = np.clip(np.arcsin(np.clip(d[..., 1], -1, 1)) / 1.2, 0, .999) * (H - 1)
        i, j = a.astype(int), e.astype(int)
        p, q = (a - i)[..., None], (e - j)[..., None]
        A, B, C, D = img[j, i % W], img[j, (i + 1) % W], img[np.minimum(j + 1, H - 1), i % W], img[np.minimum(j + 1, H - 1), (i + 1) % W]
        return (A * (1 - p) + B * p) * (1 - q) + (C * (1 - p) + D * p) * q
    return f
