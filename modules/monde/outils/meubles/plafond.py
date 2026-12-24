"""Plafonds : dalles minérales, réglettes, et leurs versions tombées."""
from atelier_meubles import *
from matieres import *


def dalle(T, coul="#d9d7cf", g=1, s0=0.0, t0=0.0):
    """Dalle minérale blanche : petites fissures et piqûres régulières."""
    T.fond(coul); q = bruit3(P3(T.s + s0, T.t + t0, g), 2.6, g, 2); T.c *= (0.975 + 0.05 * bruit3(P3(T.s, T.t, g), 0.4, g + 1, 2))[..., None]
    f = bruit3(P3((T.s + s0) * 2.4, (T.t + t0) * 5.0, g * 1.3), 1, g + 2, 2); T.mettre(0.70 - f + 0.20 * (q - 0.5), "#a5a39a", 0.42, doux=1.0, haut=-0.02); T.mettre(0.74 - q, "#8f8d85", 0.40, doux=1.0); T.h += 0.02 * q


def profil(T): plastique(T, "#e3e2dc", 2, 0.15)


def carreau(T):
    """Une case de faux plafond : quatre dalles dans leur ossature."""
    dalle(T); w = 0.42
    for i in range(3):
        for c in (T.s, T.t): d = np.abs(c - 8 * i) - w / (1 if i == 1 else 1); T.mettre(d, "#e8e7e2", 1, haut=0.12, rond=0.06)
    e = np.minimum(np.abs((T.s + 4) % 8 - 4), np.abs((T.t + 4) % 8 - 4)); T.c *= (1 - 0.22 * np.exp(-np.maximum(e - w, 0) / 0.22) * (e > w))[..., None]


@meuble("faux_plafond", (1, 1, 1), matiere="platre", traversable=True, sol=False, noms=("Faux plafond", "Drop Ceiling", "Подвесной потолок"))
def faux_plafond(o):
    o.boite((0, 15, 0), (16, 16, 16), None, "", b=(carreau, {"D": 6, "rond": 0.0, "ao": 0.0}), h=(avec(dalle, "#a9a79f"), {"D": 2, "rond": 0.0, "ao": 0.0}))
    o.solide((0, 15, 0, 16, 16, 16))


def fils_plafond(T, L):
    vide(T)
    for x, l, c, b in L: cable(T, [(x, -0.2), (x + b * 0.4, l * 0.35), (x - b * 0.5, l * 0.7), (x + b, l)], 0.34, c)


@meuble("faux_plafond_casse", (1, 1, 1), matiere="platre", traversable=True, sol=False, noms=("Faux plafond cassé", "Broken Drop Ceiling", "Сломанный подвесной потолок"))
def faux_plafond_casse(o):
    b = lambda s0, t0: (lambda T: (dalle(T, "#cfccc2", 1, s0, t0), T.ombre_bord(0.18, 0.25)))
    dos = avec(dalle, "#a9a79f")
    o.boite((8.4, 15.1, 0.4), (15.6, 15.7, 7.6), None, "", b=(b(3, 9), {"D": 5, "rond": 0.0}), h=(dos, {"D": 1.5}))
    def casse(T):
        dalle(T, "#cfccc2", 1); y = 4.4 + 0.9 * np.interp(T.s, [p[0] for p in dents(9, 1.0, 5, 7.2)], [p[1] for p in dents(9, 1.0, 5, 7.2)]); T.a = np.minimum(T.a, T.m(T.t - y, 0.1)); T.mettre(np.abs(T.t - y + 0.12) - 0.16, "#8b7f68", 0.8)
    o.boite((0.4, 15.1, 8.4), (7.6, 15.7, 15.6), None, "", b=(casse, {"D": 5, "rond": 0.0}))
    for q in ((0, 7.6, 16, 8.4), (0, 0, 16, 0.4), (0, 15.6, 16, 16)): o.boite((q[0], 14.9, q[1]), (q[2], 15.5, q[3]), profil, "arb", D=3)
    o.boite((0, 14.95, 0.4), (0.4, 15.5, 15.6), profil, "db", D=3); o.boite((15.6, 14.95, 0.4), (16, 15.5, 15.6), profil, "gb", D=3); o.boite((7.6, 14.95, 0.4), (8.4, 15.5, 7.6), profil, "gdb", D=3)
    with o.place(8.0, 15.2, 8.4, rx=24, rz=3): o.boite((-0.4, -0.3, 0), (0.4, 0.3, 6.6), profil, "gdbah", D=3)       # profilé plié vers le bas
    with o.place(11.9, 15.0, 8.4, rx=57, rz=-5): o.boite((-3.4, -0.6, 0), (3.4, 0, 6.8), avec(dalle, "#c2beb2"), "gdra", b=(b(1, 4), {"D": 5}), h=(dos, {"D": 2.5}), D=3)    # dalle qui pend
    for a in (0, 72):
        with o.place(4.4, 0, 3.6, ry=a): o.plan([(-3.4, 16, 0), (3.4, 16, 0), (3.4, 6.2, 0), (-3.4, 6.2, 0)], lambda T, a=a: fils_plafond(T, ((1.4, 8.6, "#1b1d20", 0.9), (2.9, 6.2, "#2f63b5", -0.7), (4.3, 9.4, "#b9872a", 0.6), (5.4, 5.0, "#8e2a22", -0.5)) if a == 0 else ((2.0, 7.4, "#1b1d20", -0.8), (3.8, 9.0, "#7d8186", 0.7))), D=5, double=True, ao=0.0)
    o.solide((0, 14.9, 0, 16, 16, 16))


@meuble("dalle_plafond_tombee", (1, 1, 1), matiere="platre", traversable=True, noms=("Dalle de plafond tombée", "Fallen Ceiling Tile", "Упавшая потолочная плита"))
def dalle_plafond_tombee(o):
    bl, br = avec(dalle, "#cfccc2", 4), avec(dalle, "#b3a98f", 6)
    def morceau(P, h=0.55):
        """Plaque à contour quelconque : dessus, tranches."""
        L = [(x, h, z) for x, z in P]; o.plan(L, bl, D=5)
        for i in range(4): (x0, z0), (x1, z1) = P[(i + 1) % 4], P[i]; o.plan([(x0, h, z0), (x1, h, z1), (x1, 0, z1), (x0, 0, z0)], br, D=4)
    with o.place(5.4, 0, 6.2, ry=17, rx=0): morceau([(-4.2, -4.4), (3.0, -4.4), (4.0, 3.2), (-4.2, 4.4)])
    with o.place(10.6, 0, 8.6, ry=-24, rz=17, sol=0.02): morceau([(-3.6, -3.4), (4.2, -4.0), (4.2, 2.6), (-2.4, 3.8)])
    with o.place(6.4, 0, 13.4, ry=52): morceau([(-1.8, -1.2), (1.4, -1.6), (1.9, 0.9), (-1.0, 1.4)], 0.5)
    def miettes(T):
        vide(T); r = np.random.default_rng(4)
        for k in range(46):
            a, d = r.uniform(0, 6.28), 6.6 * math.sqrt(r.random()); x, y, q = 7.6 + math.cos(a) * d, 7.8 + math.sin(a) * d, r.uniform(0.14, 0.5); e = T.poly([(x + q * math.cos(b + a), y + q * r.uniform(0.6, 1.1) * math.sin(b + a)) for b in (0.2, 1.7, 3.0, 4.6)]); k_ = T.m(e, 0.1); T.c = mel(T.c, hexa(["#d8d5cb", "#c4bfb0", "#aaa594"][k % 3]), k_); T.a = np.maximum(T.a, k_)
    o.plan([(0.2, 0.07, 0.2), (15.8, 0.07, 0.2), (15.8, 0.07, 15.8), (0.2, 0.07, 15.8)], miettes, D=5, ao=0.0)
    with o.place(12.4, 0, 12.4, ry=38, rx=4, sol=0): o.boite((-0.35, 0, -5.0), (0.35, 0.6, 5.0), profil, "agdh", D=3)
    o.solide((1, 0, 1, 15, 2, 15))


# ------------------------------------------------------------------------------------------------ réglettes
def reglette(o, etat="allume"):
    """Réglette à deux tubes, 15 x 1,3 x 4,6 ; plafond en y = 0, vers le bas."""
    t = avec(tole, "#d3d3cc", 12, 0.25, "#9a9c98", 0.08)
    def fond_(T): t(T); T.ombre_bord(0.12, 0.3); T.mettre(np.abs(T.t - T.h_ / 2) - 0.45, "#c4c4bd", 1, haut=0.06, rond=0.1)
    o.boite((-7.5, -1.3, -2.3), (7.5, 0, 2.3), t, "argd" + ("h" if etat == "decroche" else ""), b=(fond_, {"D": 4}), D=4, cle="regl")
    for z in (-1.25, 1.25):
        for x in (-7.2, 6.6): o.boite((x, -2.7, z - 0.55), (x + 0.6, -1.3, z + 0.55), avec(plastique, "#c9c7bd", 13, 0.2), "agdrb", D=4, cle="douille")
        if etat == "decroche" and z > 0: continue
        def tube(T, z=z):
            if etat == "allume":
                T.fond("#f7fbff"); T.g[:] = 1; e = np.minimum(T.s, T.w - T.s); T.c = mel(T.c, hexa("#cfd9e0"), 0.6 * lisse(0.9, 0.1, e))
            else: plastique(T, "#b9bcb8", 14, 0.4); e = np.minimum(T.s, T.w - T.s); T.c = mel(T.c, hexa("#2c2a28"), 0.85 * lisse(2.4, 0.2, e)); T.c = mel(T.c, hexa("#e4e8e8"), 0.5 * np.exp(-((T.t / T.h_ - 0.4) / 0.2) ** 2))
        for i in range(4):                                                    # quatre pans du tube : devant, dessous, derrière
            a0, a1 = math.radians(-190 + 50 * i), math.radians(-190 + 50 * (i + 1)); p = lambda a: (-2.05 + 0.52 * math.sin(a), z + 0.52 * math.cos(a)); (y0, z0), (y1, z1) = p(a0), p(a1)
            o.plan([(-6.6, y0, z0), (6.6, y0, z0), (6.6, y1, z1), (-6.6, y1, z1)][::-1] if False else [(6.6, y0, z0), (-6.6, y0, z0), (-6.6, y1, z1), (6.6, y1, z1)], tube, D=4, cle=("tube", etat), lum=etat == "allume", ao=0.0 if etat == "allume" else 0.6)


@meuble("neon_plafonnier", (1, 1, 1), matiere="metal", traversable=True, sol=False, lumiere=13, noms=("Réglette allumée", "Fluorescent Light", "Люминесцентный светильник"))
def neon_plafonnier(o):
    with o.place(8, 16, 8): reglette(o)
    o.solide((0.5, 13, 5.7, 15.5, 16, 10.3))


@meuble("neon_plafonnier_eteint", (1, 1, 1), matiere="metal", traversable=True, sol=False, noms=("Réglette éteinte", "Dead Fluorescent Light", "Погасший светильник"))
def neon_plafonnier_eteint(o):
    with o.place(8, 16, 8): reglette(o, "eteint")
    o.solide((0.5, 13, 5.7, 15.5, 16, 10.3))


@meuble("neon_decroche", (1, 1, 1), matiere="metal", traversable=True, sol=False, noms=("Réglette décrochée", "Hanging Fluorescent Light", "Сорванный светильник"))
def neon_decroche(o):
    with o.place(0.9, 15.7, 7.6, rz=-37, rx=7):
        with o.place(7.5, 0, 0): reglette(o, "decroche")
    def f(T): fils_plafond(T, ((1.0, 9.0, "#1b1d20", 0.5), (1.8, 9.2, "#b9872a", -0.4), (2.5, 6.0, "#2f63b5", 0.4)))
    for a in (0, 90):
        with o.place(12.2, 0, 7.4, ry=a): o.plan([(-1.8, 16, 0), (1.8, 16, 0), (1.8, 6.6, 0), (-1.8, 6.6, 0)], f, D=5, double=True, ao=0.0, cle=("pf",))
    for q in ((1.6, 16, 6.4), (13.4, 16, 9.0)): o.boite((q[0] - 0.3, 14.9, q[2] - 0.3), (q[0] + 0.3, 16, q[2] + 0.3), avec(acier, "#8f9498", 4), "agdrb", D=3, cle="pat")
    o.solide((0.5, 6, 5, 15.5, 16, 10.5))
