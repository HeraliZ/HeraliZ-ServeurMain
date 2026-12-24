"""Jardins, aires de jeu, plage et bivouac."""
from outils_rue2 import *

BLANC = "#d9d6cb"
ga = avec(acier, "#8e9596", 301, "t", 0.2)


@meuble("corde_linge", (2, 2, 1), matiere="tissu", noms=("Corde à linge", "Clothesline", "Бельевая верёвка"), traversable=True)
def corde_linge(o):
    bo = avec(bois, "#8d7350", "#66502f", 302, "t", 0, 0.6, 0.5)
    for x in (0.6, 30.0):
        o.boite((x, 0, 7.2), (x + 1.4, 30.6, 8.6), bo, "agdhr", D=3, cle="poteau"); o.boite((x - 0.2 if x > 9 else x, 27.6, 3.4), (x + 1.2 if x > 9 else x + 1.4, 28.8, 12.4), bo, "agdhrb", D=3, cle="traverse")
    co = avec(corde_tex, "#b3aa93", 303, 0.5); F = {}
    for i, z in enumerate((4.6, 11.0)):
        P = courbe((1.4, 28.9, z), (30.6, 28.9, z), 0.9 + 0.4 * i, 5); fil(o, P, 0.14, co, 3, 3, cle=("corde", i)); F[z] = lambda x, k=0.9 + 0.4 * i: 28.9 - 4 * k * ((x - 1.4) / 29.2) * (1 - (x - 1.4) / 29.2)
    def linge(c, kind, g):
        def f(T):
            T.fond(c); q = bruit3(P3(T.s * 0.9, T.t * 0.16, g), 1, g, 3); T.h += 1.1 * q; T.c *= (0.80 + 0.36 * q)[..., None]; T.trame(0.03); T.c = mel(T.c, hexa("#7d6f56"), 0.28 * lisse(0.55, 0.85, bruit3(T.P, 0.30, g + 1, 3)))
            w, h = T.w, T.h_
            if kind == "drap": T.mettre(np.abs(T.t - h + 1.4) - 0.35, "#8f9fae", 0.55)
            elif kind == "raye": T.c = np.where((((T.s / 1.5) % 1) < 0.42)[..., None], T.c * hexa("#7f97b0") * 1.35, T.c)
            elif kind == "chemise":
                a = np.minimum(T.rect(w * 0.24, 0.0, w * 0.76, h, 0.3), np.minimum(T.poly([(w * 0.26, 0), (w * 0.26, h * 0.26), (0.2, h * 0.52), (0, h * 0.36)]), T.poly([(w * 0.74, 0), (w * 0.74, h * 0.26), (w - 0.2, h * 0.52), (w, h * 0.36)]))); T.a = np.where(a < 0, 1.0, 0.0)
                T.mettre(np.abs(T.s - w / 2) - 0.05, "#3d3a33", 0.5); [T.mettre(T.disque(w / 2 + 0.25, h * (0.2 + 0.16 * i), 0.14), "#e9e4d6", 0.9) for i in range(5)]
            elif kind == "pantalon": T.a = np.where(np.minimum(T.rect(0.1, 0, w - 0.1, h * 0.30), np.minimum(T.poly([(0.1, h * 0.2), (w * 0.52, h * 0.2), (w * 0.42, h), (0.2, h)]), T.poly([(w * 0.48, h * 0.2), (w - 0.1, h * 0.2), (w - 0.2, h), (w * 0.58, h)]))) < 0, 1.0, 0.0); T.mettre(np.abs(T.t - 0.5) - 0.14, "#1f242b", 0.7)
            elif kind == "chaussette": T.a = np.where(np.minimum(T.rect(0.1, 0, w * 0.62, h * 0.8, 0.2), T.rect(0.1, h * 0.6, w - 0.1, h, 0.5)) < 0, 1.0, 0.0); T.mettre(np.abs(T.t - 0.5) - 0.2, "#7d3530", 0.7)
        return f
    pi = avec(bois, "#b8996b", "#8f7347", 304)
    for i, (x0, x1, l, z, c, k, v) in enumerate(((3.2, 12.4, 14.6, 4.6, "#d8d3c4", "drap", 0.9), (14.4, 21.0, 9.4, 4.6, "#6f8296", "chemise", -0.7), (23.4, 28.0, 12.6, 4.6, "#41506a", "pantalon", 0.8), (4.6, 10.0, 8.6, 11.0, "#8d4a40", "chemise", 0.8), (12.6, 14.4, 4.4, 11.0, "#cfc9b8", "chaussette", 0.3), (15.4, 17.2, 4.4, 11.0, "#cfc9b8", "chaussette", -0.3), (19.4, 28.4, 13.0, 11.0, "#d2cdbd", "raye", -1.0))):
        ya, yb = F[z](x0), F[z](x1); y = min(ya, yb); li = linge(c, k, 310 + i)
        if k in ("drap", "raye"):                                                     # deux pans, bas décalé par le vent
            def h1(T, li=li, l=l): oh = T.h_; T.h_ = l; li(T); T.h_ = oh
            def h2(T, li=li, l=l): oh = T.h_; T.t = T.t + l * 0.5; T.h_ = l; li(T); T.t = T.t - l * 0.5; T.h_ = oh
            o.plan([(x0, ya, z), (x1, yb, z), (x1, yb - l * 0.5, z + v * 0.45), (x0, ya - l * 0.5, z + v * 0.35)], h1, D=3.5, double=True); o.plan([(x0, ya - l * 0.5, z + v * 0.35), (x1, yb - l * 0.5, z + v * 0.45), (x1, yb - l, z + v * 1.7), (x0, ya - l, z + v * 1.4)], h2, D=3.5, double=True)
        else: o.plan([(x0, y, z), (x1, y, z), (x1, y - l, z + v), (x0, y - l, z + v)], li, D=4.5, double=True, cle=(k, c, v))
        for x in ((x0 + 0.7, x1 - 0.7) if x1 - x0 > 3 else ((x0 + x1) / 2,)): o.boite((x - 0.18, F[z](x) - 0.9, z - 0.3), (x + 0.18, F[z](x) + 0.5, z + 0.3), pi, "ar", D=4, cle="pince")


@meuble("balancoire", (3, 2, 1), matiere="metal", noms=("Balançoire", "Swing Set", "Качели"))
def balancoire(o):
    po = avec(peinture, "#8f3b2c", 321, 0.9, 0.25); ja = avec(peinture, "#b08a32", 322, 0.8, 0.25); ch = avec(acier, "#6f7576", 323)
    tube(o, (2.0, 30.4, 8), (46.0, 30.4, 8), 0.95, po, 8, 3, "ab")
    for x, s in ((3.2, 1), (44.8, -1)):
        for z in (0.8, 15.2): tube(o, (x - 1.6 * s, 0, z), (x + 0.4 * s, 30.2, 8), 0.8, ja, 6, 3, cle="jambe")
        tube(o, (x - 1.2 * s + 0.25 * s, 9.0, 3.2), (x - 1.2 * s + 0.25 * s, 9.0, 12.8), 0.55, ja, 6, 3, cle="entretoise")
        o.cylindre((x + 0.4 * s - 1.2, 30.4, 8), (1, 0, 0), [(1.4, 2.4), (1.4, 0)], 8, ja, D=4, cle="manchon", haut=ja, bas=ja)
    def assise(T): bois(T, "#8a6b45", "#5f452a", 324, "s", 0, 0.7, 0.7); T.mettre(np.abs(T.t - T.h_ / 2) - 0.06, "#2c1d10", 0.6)
    def chaine(T): ch(T); q = np.abs(((T.t / 0.9) % 1) - 0.5); T.a = np.where((np.abs(T.s - T.w / 2) < 0.12 + 0.20 * (q < 0.32)) & ~((np.abs(T.s - T.w / 2) < 0.10) & (q < 0.16)), 1.0, 0.0)
    def bal(x, y0, y1, dz):                                                            # deux chaînes et une planche
        for xx, yy in ((x - 3.6, y0), (x + 3.6, y1)):
            if yy is None: continue
            for d in (0, 90):
                ex = np.array([math.cos(math.radians(d)), 0, math.sin(math.radians(d))]) * 0.45; a, b = np.array([xx, 29.6, 8.0]), np.array([xx, yy + 0.4, 8 + dz]); o.plan([a - ex, a + ex, b + ex, b - ex], chaine, D=5, double=True, cle=("chaine", round(yy * 10)))
    bal(15.0, 8.6, 8.6, 1.6); o.boite((10.8, 8.0, 7.6), (19.2, 8.9, 11.6), assise, "agdhrb", D=4)
    bal(33.0, 12.0, 1.4, 0.6)                                                          # celle-ci a lâché d'un côté
    o.barre((29.4, 12.0, 8.6), (36.0, 0.9, 8.8), 3.6, 0.8, assise, "agdhrb", haut=(1, 0.4, 0), D=4)
    o.solide((1.2, 0, 0.4, 4.4, 16, 15.6), (2.4, 16, 3.6, 4.6, 32, 12.4), (43.6, 0, 0.4, 46.8, 16, 15.6), (43.4, 16, 3.6, 45.6, 32, 12.4), (2, 29.4, 7, 46, 31.4, 9), (10.8, 8.0, 7.6, 19.2, 8.9, 11.6))


@meuble("toboggan", (1, 2, 2), matiere="metal", noms=("Toboggan", "Slide", "Горка"))
def toboggan(o):
    """Échelle au fond, glissière vers nous."""
    bl = avec(peinture, "#34607d", 331, 0.7, 0.2); ja = avec(peinture, "#b08a32", 332, 0.8, 0.25)
    def piste(T): acier(T, "#a7adae", 333, "t", 0.3); T.c = mel(T.c, hexa("#7a4f30"), 0.55 * lisse(0.60, 0.85, bruit3(T.P, 0.6, 334, 3))); T.c *= (1 - 0.25 * np.exp(-np.minimum(T.s, T.w - T.s) / 0.9))[..., None]
    P = [(24.4, 7.0), (22.6, 11.4), (13.6, 18.4), (5.4, 25.2), (3.0, 29.6), (3.0, 31.6)]              # (y, z) de la glissière
    for (y0, z0), (y1, z1) in zip(P[:-1], P[1:]):
        o.plan([(3.4, y0, z0), (12.6, y0, z0), (12.6, y1, z1), (3.4, y1, z1)], piste, D=3); o.plan([(13.0, y0 - 0.5, z0), (3.0, y0 - 0.5, z0), (3.0, y1 - 0.5, z1), (13.0, y1 - 0.5, z1)], bl, D=2, cle=("dessous", round(z1 * 10)))
        for x, s in ((3.0, 0), (12.6, 1)):
            for xx, nr in ((x, 0), (x + 0.4, 1)): q = [(xx, y0 + 1.8, z0), (xx, y1 + 1.8, z1), (xx, y1 - 0.5, z1), (xx, y0 - 0.5, z0)]; o.plan(q if nr == 0 else [q[1], q[0], q[3], q[2]], bl, D=3, cle=("rive", round(z1 * 10)))
            o.plan([(x, y0 + 1.8, z0), (x + 0.4, y0 + 1.8, z0), (x + 0.4, y1 + 1.8, z1), (x, y1 + 1.8, z1)], bl, D=3, cle=("chant", round(z1 * 10)))
    for x in (3.2, 12.8): tube(o, (x, 0, 0.8), (x, 24.4, 5.4), 0.55, ja, 6, 3, cle="montant"); tube(o, (x, 24.4, 5.4), (x, 31.2, 5.2), 0.5, ja, 6, 3, cle="garde"); tube(o, (x, 31.0, 5.2), (x, 25.4, 11.6), 0.5, ja, 6, 3, "a", cle="main"); tube(o, (x, 0, 13.4), (x, 20.6, 13.0), 0.5, ja, 6, 3, cle="patte")
    for i in range(6): y = 3.4 + 3.7 * i; z = 0.8 + 4.6 * y / 24.4; o.boite((3.4, y, z - 0.9), (12.6, y + 0.6, z + 0.9), ja, "ahr", D=3, cle="barreau")
    o.boite((2.8, 23.8, 3.6), (13.2, 24.6, 7.4), ja, "agdhbr", h=(lambda T: (acier(T, "#8c9293", 335), poussiere(T, 0.3, 336)), {"D": 3}), D=3); tube(o, (3.2, 9.0, 13.2), (12.8, 9.0, 13.2), 0.4, ja, 6, 3)
    o.solide((2.6, 0, 0, 13.4, 24.6, 8.0), (2.6, 24.6, 4.4, 4.0, 31.4, 8.0), (12.0, 24.6, 4.4, 13.4, 31.4, 8.0), (2.8, 12.0, 8.0, 13.2, 22.0, 13.0), (2.8, 9.0, 13.0, 13.2, 17.4, 18.0), (2.8, 3.0, 18.0, 13.2, 11.6, 25.0), (2.8, 0, 25.0, 13.2, 4.4, 32.0))


@meuble("tourniquet", (2, 1, 2), matiere="metal", noms=("Tourniquet", "Merry-Go-Round", "Карусель"))
def tourniquet(o):
    ja = avec(peinture, "#b08a32", 341, 0.9, 0.25); N = 12
    def plateau(T):
        x, y = T.s - T.w / 2, T.t - T.h_ / 2; d = np.hypot(x, y); a = np.arctan2(y, x); C = np.array([hexa("#8c3a2c"), hexa("#b4b0a2"), hexa("#3b6079")]); k = (np.floor((a + math.pi) / (2 * math.pi) * 12 + 1e-6).astype(int)) % 3
        T.c[:] = C[k]; voile(T, 0.14, 342); T.grain(0.03, 6, 343, 2); T.mettre(np.abs(((a + math.pi) / (2 * math.pi) * 12 + 0.5) % 1 - 0.5) * 2 * math.pi / 12 * d - 0.07, "#1f2122", 0.6, haut=-0.05, rond=0.05)
        T.c = mel(T.c, hexa("#73492b"), 0.75 * lisse(0.56, 0.78, bruit3(T.P, 0.35, 344, 4))); T.mettre(np.abs(d - T.w * 0.485) - 0.3, "#6c7071", 0.8); [T.vis(T.w / 2 + 11.4 * math.cos(q), T.h_ / 2 + 11.4 * math.sin(q), 0.3) for q in np.arange(12) * math.pi / 6]
    def chant(T): peinture(T, "#8c3a2c", 345, 0.9, 0.3)
    with o.place(16, 0, 16, rx=1.6, rz=-1.2):
        o.cylindre((0, 3.0, 0), (0, 1, 0), [(14.4, 1.4), (14.4, 0)], N, chant, D=3, haut=plateau, bas=avec(fonte, "#4d4a45", 346, 0.6)); o.cylindre((0, 4.4, 0), (0, 1, 0), [(1.6, 3.4), (1.6, 0)], 8, ja, D=4, haut=ja)
        for k in range(4):
            a = math.radians(45 + 90 * k); P = lambda r, y, t=0.0: (r * math.cos(a + t), y, r * math.sin(a + t))
            tube(o, P(12.6, 4.4), P(12.6, 15.0), 0.5, ja, 6, 3, cle="montant"); tube(o, P(12.6, 14.6), P(1.2, 7.2), 0.5, ja, 6, 3, cle="rayon"); tube(o, P(12.6, 14.8), P(12.6, 14.8, math.pi / 2), 0.5, ja, 6, 3, cle="cercle")
    o.cylindre((16, 0, 16), (0, 1, 0), [(2.4, 3.2), (4.6, 0)], 8, avec(fonte, "#5a5c5b", 347, 0.4), D=3)
    o.solide((3.2, 0, 3.2, 28.8, 4.6, 28.8), (14.4, 4.6, 14.4, 17.6, 8, 17.6))


@meuble("barbecue", (1, 1, 1), matiere="metal", noms=("Barbecue", "Barbecue", "Барбекю"))
def barbecue(o):
    def no(T): tole(T, "#26282a", 351, 0.0, sale=0.12); T.c = mel(T.c, hexa("#6e4526"), 0.45 * lisse(0.60, 0.80, bruit3(T.P, 0.7, 352, 3)))
    o.cylindre((8, 8.4, 8), (0, 1, 0), [(6.2, 4.4), (6.0, 2.6), (3.6, 0)], 10, no, D=4, bas=no)
    def grille(T):
        T.fond("#26211d"); T.grain(0.2, 3, 353, 3); T.c = mel(T.c, hexa("#8d8a84"), 0.55 * lisse(0.45, 0.75, bruit3(T.P, 0.9, 354, 3))); d = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2)
        for i in range(13): T.mettre(np.abs(T.s - 0.5 - i * 0.95) - 0.13, "#9b9d9c", 0.95, haut=0.16, rond=0.1)
        T.mettre(np.abs(T.t - T.h_ / 2) - 0.14, "#9b9d9c", 0.95, haut=0.16, rond=0.1); T.mettre(-(d - T.w / 2 + 0.55), "#303234", 1)
    o._bout_plat((8, 12.7, 8), (0, 1, 0), 6.1, 10, grille, "grille", 5)
    for a in (60, 180, 300): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); tube(o, (8 + 3.4 * c, 9.0, 8 + 3.4 * s), (8 + 6.4 * c, 0, 8 + 6.4 * s), 0.42, avec(acier, "#7f8586", 355), 6, 3, cle="pied")
    o.cylindre((8, 4.0, 8), (0, 1, 0), [(3.4, 0.5), (2.6, 0)], 8, avec(acier, "#7f8586", 355), D=3, haut=avec(fonte, "#6d6a66", 356, 0.0))
    with o.place(13.4, 0.2, 12.6, rx=0, rz=62, ry=-35, sol=0):
        o.cylindre((0, 0, 0), (0, 1, 0), [(2.4, 3.5), (5.2, 2.2), (6.2, 0)], 10, no, D=3.5, haut=no); o.boite((-1.0, 3.6, -0.35), (1.0, 5.0, 0.35), avec(bois, "#7d5c38", "#553a20", 357), "agdhr", D=4)
    def viande(T): T.fond("#3b2418"); T.grain(0.2, 3, 358)
    for x, z, a in ((5.6, 6.4, 30), (9.4, 9.0, -20)):
        with o.place(x, 12.75, z, ry=a): o.boite((-1.2, 0, -0.45), (1.2, 0.7, 0.45), viande, "agdhr", D=5, cle="saucisse")
    o.solide((2, 0, 2, 14, 12.8, 14))


@meuble("parasol", (1, 3, 1), matiere="tissu", noms=("Parasol fermé", "Closed Parasol", "Сложенный зонт"))
def parasol(o):
    bo = avec(bois, "#9a7c55", "#6f5534", 361, "t", 0, 0.6, 0.4); be = avec(fonte, "#8d8a82", 362, 0.05)
    o.cylindre((8, 0, 8), (0, 1, 0), [(1.6, 3.4), (1.7, 1.8), (5.6, 1.4), (6.0, 0)], 10, be, D=3, haut=be)
    with o.place(8, 0, 8, rz=-2.5):
        tube(o, (0, 3.0, 0), (0, 46.4, 0), 0.72, bo, 6, 3, "b")
        def toile(T, g=0):
            """Pan de toile plié, rayé écru et rouge passé, déchiré en bas."""
            C = (hexa("#b9ab8c"), hexa("#8d4638")); T.c[:] = C[g % 2]; q = bruit3(P3(T.s * 1.1, T.t * 0.10, g * 3.1), 1, 363 + g, 3); T.h += 1.2 * q; T.c *= (0.66 + 0.52 * q)[..., None]; T.trame(0.03); T.c = mel(T.c, hexa("#5a4d38"), 0.35 * lisse(0.5, 0.9, bruit3(T.P, 0.22, 365, 3))); T.ombre_bord(0.35, 0.7, "gd")
            T.a = np.where(T.t > T.h_ - 1.2 - 2.6 * np.abs(((T.s / T.w * 1.5 + g * 0.37) % 1) - 0.5) * (1 + (g % 3)), 0.0, 1.0)
        n = 8; prof = [(45.6, 0.5), (38.0, 2.3), (27.0, 2.9), (17.0, 2.2)]
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; am = (a0 + a1) / 2; f = lambda r, a: (r * math.cos(a), r * math.sin(a))
            for i, ((y0, r0), (y1, r1)) in enumerate(zip(prof[:-1], prof[1:])):
                r0b, r1b = r0 * (1.25 if k % 2 else 0.86), r1 * (1.25 if k % 2 else 0.86); r0c, r1c = r0 * (0.86 if k % 2 else 1.25), r1 * (0.86 if k % 2 else 1.25)
                (x0, z0), (x1, z1), (x2, z2), (x3, z3) = f(r0c, a1), f(r0b, a0), f(r1b, a0), f(r1c, a1)
                def pan(T, g=k, i=i): toile(T, g) if i == 2 else (toile(T, g), T.a.fill(1.0))
                o.plan([(x0, y0, z0), (x1, y0, z1), (x2, y1, z2), (x3, y1, z3)], pan, D=3, double=(i == 2), cle=("toile", k % 4, i))
        o.cylindre((0, 28.6, 0), (0, 1, 0), [(3.4, 1.1), (3.5, 0)], 8, avec(tissu, "#6d3a30", 366), D=3); o.cylindre((0, 45.4, 0), (0, 1, 0), [(0.4, 2.2), (0.9, 1.2), (0.9, 0)], 6, bo, D=4, haut=bo)
    o.solide((2.4, 0, 2.4, 13.6, 1.6, 13.6), (7.0, 1.6, 7.0, 9.2, 46.6, 9.2))


@meuble("transat", (1, 1, 2), matiere="bois", noms=("Transat", "Deck Chair", "Шезлонг"))
def transat(o):
    """Bain de soleil en lattes, dossier relevé au fond."""
    bo = avec(bois, "#a68b63", "#7d6340", 371, "s", 0, 0.55, 0.5); bl = avec(bois, "#a68b63", "#7d6340", 372, "t", 0, 0.55, 0.5)
    for x in (1.6, 13.0): o.boite((x, 4.0, 5.0), (x + 1.4, 5.4, 31.0), bl, "agdhrb", D=3, cle="longeron"); [o.boite((x + 0.1, 0, z), (x + 1.3, 4.0, z + 1.4), bo, "agdr", D=3, cle="pied") for z in (6.0, 27.6)]
    def lattes(T):
        """Lattes et vides (percés) d'un seul tenant ; elles vont de gauche à droite."""
        bo(T); q = T.t % 1.82; T.a = np.where(q < 1.40, 1.0, 0.0); T.c *= (0.72 + 0.34 * lisse(0, 0.35, q) * lisse(1.40, 1.05, q))[..., None]; T.h += 0.12 * lisse(0, 0.25, q) * lisse(1.40, 1.15, q)
    o.plan([(1.6, 6.0, 13.0), (14.4, 6.0, 13.0), (14.4, 6.0, 30.8), (1.6, 6.0, 30.8)], lattes, D=4, double=True); o.boite((1.6, 5.4, 30.2), (14.4, 6.0, 30.8), bo, "agd", D=3)
    with o.place(0, 5.6, 13.0, rx=48):
        o.plan([(1.8, 0.6, -14.6), (14.2, 0.6, -14.6), (14.2, 0.6, -0.4), (1.8, 0.6, -0.4)], lattes, D=4, double=True); o.boite((1.8, 0, -15.2), (14.2, 0.6, -14.6), bo, "gdr", D=3)
        for x in (2.6, 12.4): o.boite((x, -0.6, -15.0), (x + 1.0, 0.5, 0), bl, "gdbr", D=3, cle="longdos")
    for x in (2.4, 12.8): o.barre((x + 0.4, 4.8, 6.8), (x + 0.4, 12.6, 6.2), 0.7, 0.7, bo, "ahrb", haut=(1, 0, 0), D=3, cle="bequille")
    def serviette(T):
        T.fond("#c9c2ae"); T.c = np.where((((T.t / 2.4) % 1) < 0.36)[..., None], hexa("#5f7f93"), T.c); q = bruit3(T.P, 0.5, 373, 3); T.h += 0.35 * q; T.c *= (0.82 + 0.3 * q)[..., None]; T.trame(0.05); T.c = mel(T.c, hexa("#6d6048"), 0.25 * lisse(0.5, 0.8, bruit3(T.P, 0.3, 374, 3)))
    o.plan([(3.6, 6.15, 18.0), (12.0, 6.15, 17.4), (12.4, 6.15, 30.2), (4.0, 6.15, 30.6)], serviette, D=4.5); o.plan([(4.0, 6.15, 30.6), (12.4, 6.15, 30.2), (12.5, 2.6, 31.4), (4.2, 2.2, 31.6)], serviette, D=4, double=True)
    o.solide((1.6, 0, 5.0, 14.4, 6.2, 31.2), (1.8, 6.2, 3.0, 14.2, 15.8, 12.6))


@meuble("niche_chien", (1, 1, 1), matiere="bois", noms=("Niche", "Doghouse", "Собачья будка"))
def niche_chien(o):
    mu = avec(bois, "#8f7650", "#695433", 381, "s", 2.2, 0.5, 0.5); to_ = avec(tole, "#4a4d4b", 382, 0.4)
    def face(T):
        mu(T); y = T.h_ - T.t; k = np.minimum(T.rect(T.w / 2 - 2.6, T.h_ - 4.6, T.w / 2 + 2.6, T.h_ + 1), T.disque(T.w / 2, T.h_ - 4.6, 2.6)); T.mettre(k - 0.45, "#5e4a2d", 1, haut=0.1, rond=0.1); T.mettre(k, "#0d0b09", 1, haut=-0.3, rond=0.1)
    def pignon(T): mu(T)
    o.boite((1.4, 0.6, 1.8), (14.6, 9.0, 13.6), mu, "agdr", a=(face, {"D": 4.5}), D=3); o.boite((1.0, 0, 1.4), (15.0, 0.6, 14.0), avec(bois, "#6d5838", "#4c3b22", 383), "agdr", D=3)
    for z, s in ((13.6, 1), (1.8, -1)): q = [(8, 15.0, z), (8, 15.0, z), (14.6, 9.0, z), (1.4, 9.0, z)]; o.plan(q if s > 0 else [q[0], q[0], (1.4, 9.0, z), (14.6, 9.0, z)], pignon, D=3, cle="pignon")
    def pan(T):
        T.fond("#54534d"); voile(T, 0.15, 384); k = np.floor(T.t / 1.8); d = np.abs(((T.s / 2.0 + 0.5 * (k % 2)) % 1) - 0.5); T.mettre(np.where(T.t % 1.8 < 0.18, -1, 1) * 0.1, "#26251f", 0.8, haut=-0.1); T.mettre(np.where(d > 0.46, -0.1, 0.1), "#2b2a24", 0.7); T.grain(0.14, 6, 385, 2); T.c = mel(T.c, hexa("#59663c"), 0.5 * lisse(0.58, 0.8, bruit3(T.P, 0.5, 386, 3)))
    for s in (-1, 1):
        a = np.array([8 + 0.0 * s, 15.9]); b = np.array([8 + 8.0 * s, 8.4]); q = [(a[0], a[1], 1.0), (a[0], a[1], 15.0), (b[0], b[1], 15.0), (b[0], b[1], 1.0)]; q = [q[1], q[0], q[3], q[2]] if s > 0 else q
        o.plan(q, pan, D=4, cle="pan"); u = np.array([a[0], a[1] - 0.9]); w = np.array([b[0] - 0.55 * s, b[1] - 0.55])
        q2 = [(u[0], u[1], 1.0), (u[0], u[1], 15.0), (w[0], w[1], 15.0), (w[0], w[1], 1.0)]; o.plan(q2 if s > 0 else [q2[1], q2[0], q2[3], q2[2]], mu, D=2, cle="sous")
        for z, r in ((15.0, 1), (1.0, -1)): q3 = [(a[0], a[1], z), (b[0], b[1], z), (w[0], w[1], z), (u[0], u[1], z)]; o.plan(q3 if (s > 0) == (r > 0) else [q3[1], q3[0], q3[3], q3[2]], avec(bois, "#6d5838", "#4c3b22", 387), D=3, cle="rive")
        o.plan([(b[0], b[1], 1.0), (b[0], b[1], 15.0), (w[0], w[1], 15.0), (w[0], w[1], 1.0)] if s < 0 else [(b[0], b[1], 15.0), (b[0], b[1], 1.0), (w[0], w[1], 1.0), (w[0], w[1], 15.0)], avec(bois, "#6d5838", "#4c3b22", 387), D=3, cle="egout")
    o.cylindre((3.2, 0, 15.0), (0, 1, 0), [(1.0, 0.8), (1.3, 0)], 8, avec(acier, "#9aa0a1", 388), D=5, haut=lambda T: (T.fond("#3a2c1e"), T.grain(0.15, 4, 389)))
    fil(o, [(12.6, 3.4, 13.8), (13.0, 0.4, 15.0), (9.6, 0.3, 15.6), (6.2, 0.3, 15.2)], 0.16, avec(acier, "#74797a", 390), 4, 4, cle="chaine")
    o.solide((1.0, 0, 1.4, 15.0, 9.0, 14.0), (4.0, 9.0, 1.0, 12.0, 14.0, 15.0))


@meuble("velo_abandonne", (2, 1, 1), matiere="metal", noms=("Vélo abandonné", "Abandoned Bicycle", "Брошенный велосипед"), traversable=True)
def velo_abandonne(o):
    """Couché sur le flanc, roue avant voilée."""
    ca = avec(peinture, "#3e6a5b", 401, 0.7, 0.2); no = avec(caoutchouc); al = avec(acier, "#8f9596", 402)
    def pneu(T): caoutchouc(T, "#1d1e20", 403); T.grain(0.15, 3, 404)
    def rayons(T):
        """Roue vue à plat : pneu, jante, rayons, moyeu ; le reste est percé."""
        x, y = T.s - T.w / 2, T.t - T.h_ / 2; d = np.hypot(x, y); a = np.arctan2(y, x); R = T.w / 2; T.fond("#8f9596"); n = 14 / (2 * math.pi); k = np.abs(((a * n + 0.35 * d / T.w) % 1) - 0.5) / n * d; k2 = np.abs(((a * n - 0.35 * d / T.w) % 1) - 0.5) / n * d
        T.a = np.where((np.minimum(k, k2) < 0.085) | (d < 0.75) | (d > R - 1.35), 1.0, 0.0) * (d < R); g = d > R - 0.95; T.c = np.where(g[..., None], hexa("#1d1e20") * (0.8 + 0.5 * np.sqrt(np.clip(1 - ((d - R + 0.48) / 0.48) ** 2, 0, 1)))[..., None], T.c)
    def roue(C, r=6.0, rx=0, rz=0):
        with o.place(*C, rx=rx, rz=rz):
            with o.piece("roue"):
                o.cylindre((0, -0.35, 0), (0, 1, 0), [(r, 0.7), (r, 0)], 14, pneu, D=4, cle="pneu"); q = r
                for y, t in ((0.35, 0), (-0.35, 1)): o.plan([(-q, y, -q), (q, y, -q), (q, y, q), (-q, y, q)] if t == 0 else [(q, y, -q), (-q, y, -q), (-q, y, q), (q, y, q)], rayons, D=5, cle="rayons")
                o.cylindre((0, -0.7, 0), (0, 1, 0), [(0.5, 1.4), (0.5, 0)], 4, al, D=5, haut=al)
    with o.place(0, 0, 0, rx=2.0, pivot=(16, 0, 14)):
        roue((6.6, 1.0, 8.8)); roue((24.4, 1.3, 9.6), rx=5, rz=-3); y = 1.4
        A, B, C_, D_, E = (6.6, y, 8.8), (14.2, y, 9.6), (11.6, y + 0.1, 2.6), (21.4, y + 0.1, 2.2), (24.4, y, 9.6)       # moyeu arrière, pédalier, selle, direction, moyeu avant
        for a, b, r in ((A, B, 0.34), (A, C_, 0.34), (B, C_, 0.5), (B, D_, 0.52), (C_, D_, 0.46), (D_, E, 0.42)): tube(o, a, b, r * 1.08, ca, 4, 4, cle=("cadre", round(r * 100), round(float(np.linalg.norm(np.subtract(b, a))) * 10)))
        with o.place(10.6, y + 0.1, 0.9, ry=12): o.coussin((-2.0, -0.7, -0.9), (2.2, 0.8, 0.5), no, 0.5, "agdr", D=4)
        fil(o, [D_, (22.0, y + 0.4, 0.8), (22.4, y + 3.4, 0.9), (24.2, y + 4.4, 1.6)], 0.34, al, 4, 4); fil(o, [(22.0, y + 0.4, 0.8), (22.2, y - 1.0, 0.9), (23.6, y - 1.2, 1.6)], 0.34, al, 4, 4)
        o.cylindre((14.2, y - 0.5, 9.6), (0, 1, 0), [(1.7, 0.4), (1.7, 0)], 8, avec(acier, "#75706a", 405), D=5, haut=avec(acier, "#75706a", 405)); o.barre((14.2, y + 0.4, 9.6), (16.4, y + 0.6, 11.8), 0.5, 0.35, al, "ahrgd", D=4); o.boite((15.8, y + 0.4, 11.4), (17.6, y + 0.9, 12.6), no, "agdhr", D=4)
        o.barre((6.6, y - 0.2, 9.9), (14.2, y - 0.2, 11.2), 0.16, 0.3, no, "ahr", D=3)
    o.solide((1, 0, 3, 30, 1.6, 15))


@meuble("tente_igloo", (2, 1, 2), matiere="tissu", noms=("Tente de camping", "Dome Tent", "Палатка"))
def tente_igloo(o):
    """Dôme bas de deux blocs, entrée ouverte vers nous, arceaux, sardines."""
    T1, T2 = "#5d6b4a", "#8a7a4e"; N = 10
    def couture(P):
        """Distance aux coutures : les plans qui passent par l'axe du dôme et par ses arêtes."""
        a = [2 * math.pi * (k - 0.5) / N for k in range(N)]; x, z = P[..., 0] - 16, P[..., 2] - 16; return np.min([np.where(x * math.sin(q) + z * math.cos(q) > 0, np.abs(x * math.cos(q) - z * math.sin(q)), 99.0) for q in a], 0)
    def toile(c, g):
        def f(T): T.fond(c); q = bruit3(P3(T.P[..., 0] * 0.35, T.P[..., 1] * 0.5, T.P[..., 2] * 0.35), 1, g, 3); T.h += 0.8 * q; T.c *= (0.80 + 0.36 * q)[..., None]; T.trame(0.03); T.mettre(couture(T.P) - 0.24, "#30382a", 0.9, haut=0.3, rond=0.25); T.c = mel(T.c, hexa("#6a5a3e"), 0.45 * lisse(0.45, 0.9, bruit3(T.P, 0.3, g + 1, 3) + 0.25 * (T.t / T.h_ - 0.5) * (T.P[..., 1].min() < 2)))
        return f
    pr = [(0.0, 15.2), (6.6, 14.2), (11.6, 10.2), (14.4, 4.8), (14.9, 0.2)]; C = (16, 16)
    pt = lambda k, i: (C[0] + pr[i][0] * math.sin(2 * math.pi * (k - 0.5) / N), pr[i][1], C[1] + pr[i][0] * math.cos(2 * math.pi * (k - 0.5) / N))
    for k in range(N):
        for i in range(4):
            if k == 0 and i >= 2: continue                                              # l'ouverture
            q = [pt(k, i), pt(k + 1, i), pt(k + 1, i + 1), pt(k, i + 1)]; c = T1 if i < 2 or k % 2 else T2; o.plan(q, toile(c, 411 + (c == T2)), D=3, cle=("toile", i, c), double=True)
    def rabat(T): toile(T1, 417)(T); T.a = np.where(T.poly([(0, 0), (T.w, T.h_ * 0.10), (T.w * 0.75, T.h_), (0, T.h_ * 0.92)]) < 0, 1.0, 0.0)
    g0, g1 = np.array(pt(0, 2)), np.array(pt(0, 4)); o.plan([(g0[0] - 1.8, g0[1] - 0.4, g0[2] + 1.6), tuple(g0), tuple(g1), (g1[0] - 3.8, 0.5, g1[2] + 1.0)], rabat, D=3.5, double=True)
    def sol(T): T.fond("#3d4038"); T.grain(0.08, 3, 418)
    o._bout_plat((16, 0.35, 16), (0, 1, 0), 14.7, 10, sol, "sol", 2)
    def duvet(T): tissu(T, "#7a3f33", 419, 0.04, 0.35); [T.mettre(np.abs(T.t - 2.2 * i) - 0.08, "#4e261f", 0.7, haut=-0.2, rond=0.4) for i in range(1, 9)]
    o.coussin((12.4, 0.4, 7.0), (18.8, 2.2, 23.0), duvet, 0.9, "agdr", D=3); o.coussin((12.8, 0.4, 4.6), (18.4, 2.4, 7.4), avec(tissu, "#8b8772", 420), 0.7, "agdr", D=3)
    for a in (40, 140, 220, 320): c, s = math.sin(math.radians(a)), math.cos(math.radians(a)); fil(o, [(16 + 13.2 * c, 6.2, 16 + 13.2 * s), (16 + 15.4 * np.sign(c), 0.2, 16 + 15.4 * np.sign(s))], 0.08, avec(corde_tex, "#c9bf9c", 421), 3, 2, cle="hauban")
    o.solide((4.0, 0, 4.0, 12.0, 10.0, 28.0), (20.0, 0, 4.0, 28.0, 10.0, 28.0), (12.0, 0, 1.6, 20.0, 12.0, 6.0), (6.0, 10.0, 6.0, 26.0, 14.6, 26.0))
