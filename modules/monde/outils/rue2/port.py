"""Port, plage et grand froid : bouée, bitte, casier, filet, balise, hélice."""
from outils_rue2 import *

co = avec(corde_tex, "#a98f60", 201); co.__name__ = "corde"


@meuble("bitte_amarrage", (1, 1, 1), matiere="metal", noms=("Bitte d'amarrage", "Mooring Bollard", "Причальная тумба"))
def bitte_amarrage(o):
    fo = avec(fonte, "#3f4346", 202, 0.45)
    def usee(T): fo(T); T.c = mel(T.c, hexa("#7f8283"), 0.45 * lisse(0.3, 0.6, bruit3(T.P, 0.8, 203, 3)))
    def base(T): fo(T); [(T.mettre(T.disque(T.w / 2 + 5.1 * math.cos(a), T.h_ / 2 + 5.1 * math.sin(a), 0.75), "#5b5f60", 1, haut=0.35, rond=0.3)) for a in np.arange(6) * math.pi / 3]
    o.cylindre((8, 0, 8), (0, 1, 0), [(6.6, 1.3), (6.9, 0)], 10, fo, D=3, haut=base)
    o.cylindre((8, 1.3, 8), (0, 1, 0), [(3.0, 7.4), (3.0, 4.6)], 10, usee, D=4); o.cylindre((8, 1.3, 8), (0, 1, 0), [(3.6, 1.4), (4.8, 0)], 10, usee, D=4); o.cylindre((8, 8.7, 8), (0, 1, 0), [(3.6, 3.4), (5.2, 2.2), (3.0, 0)], 10, usee, D=4, haut=usee)
    def tours(T):
        """Trois tours de cordage, en relief."""
        co(T); q = (T.t / T.h_ * 3) % 1; T.h += 0.9 * np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1)); T.c *= (0.45 + 0.62 * np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1)))[..., None]
    o.cylindre((8, 2.5, 8), (0, 1, 0), [(4.1, 4.0), (4.1, 0)], 10, tours, D=5, haut=co)
    pts = [(11.6, 4.6, 9.4), (13.2, 2.2, 10.8), (13.8, 0.6, 12.6), (11.2, 0.6, 14.6), (7.0, 0.6, 14.8), (3.4, 0.6, 13.6), (1.6, 0.6, 15.4)]; fil(o, pts, 0.62, co, 4, 4, cle="brin")
    o.solide((1.6, 0, 1.6, 14.4, 1.4, 14.4), (3.6, 1.4, 3.6, 12.4, 12.0, 12.4))


@meuble("bouee_cardinale", (1, 2, 1), matiere="metal", noms=("Bouée de port", "Harbour Buoy", "Навигационный буй"))
def bouee_cardinale(o):
    ja = avec(peinture, "#c39a2a", 211, 0.55, 0.25); no = avec(peinture, "#26292b", 212, 0.5, 0.2); fe = avec(tole, "#33373a", 213, 0.6)
    def flotteur(T): ja(T); T.c = mel(T.c, hexa("#4f5a3a"), 0.75 * lisse(T.h_ * 0.55, T.h_, T.t + 1.6 * bruit3(T.P, 0.9, 214, 3)) if T.P[..., 1].min() < 3 else 0.0)
    with o.place(0, 0, 0, rz=-7, rx=5, pivot=(8, 0, 8)):
        o.cylindre((8, 0.6, 8), (0, 1, 0), [(5.4, 9.2), (7.4, 7.4), (7.4, 2.6), (5.0, 0)], 10, flotteur, D=4, haut=ja, bas=ja)
        for a in (45, 135, 225, 315): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); o.barre((8 + 4.4 * c, 9.6, 8 + 4.4 * s), (8 + 2.0 * c, 21.0, 8 + 2.0 * s), 0.7, 0.7, no, "ahrb", D=3, cle="membrure")
        for y, r in ((14.0, 3.5), (18.0, 2.7)):
            for k in range(4): a0, a1 = math.radians(45 + 90 * k), math.radians(135 + 90 * k); o.barre((8 + r * math.cos(a0), y, 8 + r * math.sin(a0)), (8 + r * math.cos(a1), y, 8 + r * math.sin(a1)), 0.5, 0.5, no, "ar", D=3, cle=("traverse", y))
        o.cylindre((8, 20.6, 8), (0, 1, 0), [(2.6, 0.7), (2.6, 0)], 6, no, D=4, haut=no, bas=no)
        def feu(T): T.fond("#d9d6b0"); T.mettre(np.abs((T.s / 0.5) % 1 - 0.5) - 0.16, "#f0eed2", 0.7); T.b += 0.4; T.mettre(T.t - 0.18, "#26292b", 1); T.mettre(T.h_ - T.t - 0.18, "#26292b", 1)
        o.cylindre((8, 21.3, 8), (0, 1, 0), [(1.35, 2.5), (1.35, 0)], 6, feu, D=5, haut=no); tube(o, (8, 23.6, 8), (8, 30.8, 8), 0.28, no, 4, 4, "b")
        for y0, y1 in ((25.0, 27.4), (28.0, 30.4)): o.cylindre((8, y0, 8), (0, 1, 0), [(0.05, y1 - y0), (1.7, 0)], 6, no, D=4, bas=no, cle="cone")
        def panneau(T): ja(T); contour(T, 0.25, 0.12, 0.3); T.mettre(T.rect(0.5, 0.5, T.w - 0.5, T.h_ * 0.42), "#26292b", 0.95); T.texte("N", T.w / 2, T.h_ * 0.70, 1.7, "#26292b", force=0.9)
        o.boite((5.6, 12.6, 10.6), (10.4, 18.0, 10.9), no, "arg", a=(panneau, {"D": 5}), D=3)
    o.solide((0.8, 0, 0.8, 15.2, 9.6, 15.2), (4.6, 9.6, 4.6, 11.4, 24.0, 11.4))


def maille(T, coul="#4f6b52", pas=1.0, ep=0.085, g=1):
    """Filet : mailles en losange, vraiment percées."""
    T.fond(coul); T.grain(0.10, 5, g, 2); u, v = (T.s + T.t) / pas, (T.s - T.t) / pas; d = np.minimum(np.abs((u + 0.5) % 1 - 0.5), np.abs((v + 0.5) % 1 - 0.5)) * pas * 0.707; T.a = np.where(d < ep * 1.6, 1.0, 0.0); T.c *= (0.8 + 0.4 * bruit3(T.P, 1.5, g + 1, 2))[..., None]


@meuble("casier_peche", (1, 1, 1), matiere="bois", noms=("Casier à homards", "Lobster Pot", "Ловушка для омаров"))
def casier_peche(o):
    bo = avec(bois, "#94805f", "#6d5c42", 221, "s", 0, 0.6, 0.6); fi = avec(maille, "#3f6a72", 1.5, 0.11, 222)
    for x in (0.8, 7.4, 14.0): o.boite((x, 0, 2.0), (x + 1.2, 1.2, 14.0), bo, "agdhr", D=3.5, cle="semelle")
    for z in (2.4, 5.2, 8.0, 10.8, 13.2): o.boite((0.4, 1.2, z - 0.6), (15.6, 1.9, z + 0.6), bo, "gdh" + ("a" if z > 13 else "r" if z < 3 else ""), D=3, cle="latte")
    N = 5; P = [(8 - 5.8 * math.cos(math.pi * k / N), 1.9 + 14.0 * math.sin(math.pi * k / N)) for k in range(N + 1)]             # arceau (z, y) ; haut d'une case : ils s'empilent
    for x in (0.9, 7.45, 14.0):
        for (z0, y0), (z1, y1) in zip(P[:-1], P[1:]): o.barre((x + 0.55, y0, z0), (x + 0.55, y1, z1), 1.1, 0.7, bo, "arh", haut=(1, 0, 0), D=3, cle="arceau")
    for k in (1, 2, 3, 4): z, y = P[k]; o.boite((0.6, y - 0.15, z - 0.55), (15.4, y + 0.5, z + 0.55), bo, "agdhbr", D=3, cle="lisse")
    for (z0, y0), (z1, y1) in zip(P[:-1], P[1:]):
        o.plan([(1.4, y1, z1), (14.6, y1, z1), (14.6, y0, z0), (1.4, y0, z0)] if y1 >= y0 else [(1.4, y0, z0), (14.6, y0, z0), (14.6, y1, z1), (1.4, y1, z1)], fi, D=5, double=True, cle=("flanc", round(math.hypot(z1 - z0, y1 - y0) * 10)))
    def bout(T): fi(T); y = T.h_ - T.t; k = (np.hypot((T.s - T.w / 2) / 5.8, y / 14.0) < 1.0); e = T.disque(T.w / 2, T.h_ * 0.60, 2.4); T.a = np.where(k, np.where(np.abs(e) < 0.35, 1.0, np.where(e < 0, 0.0, T.a)), 0.0); T.c = np.where((np.abs(e) < 0.35)[..., None], hexa("#a98f60"), T.c)
    for x in (1.45, 14.55): o.plan([(x, 15.9, 2.2), (x, 15.9, 13.8), (x, 1.9, 13.8), (x, 1.9, 2.2)], bout, D=5, double=True, cle="bout")
    fil(o, [(9.4, 14.6, 11.2), (11.4, 13.6, 13.0), (13.0, 9.0, 14.6), (13.6, 4.0, 14.9), (12.0, 0.5, 15.3)], 0.3, co, 4, 4)
    o.solide((0.6, 0, 2.0, 15.4, 11.0, 14.0), (0.6, 11.0, 4.2, 15.4, 16, 11.8))


@meuble("filet_peche", (2, 1, 1), matiere="tissu", noms=("Filet de pêche", "Fishing Net", "Рыболовная сеть"))
def filet_peche(o):
    """Tas de filet : une butte pliée, des nappes percées dessus, flotteurs et cordage."""
    def tas(T): T.fond("#35523f"); q = bruit3(P3(T.P[..., 0] * 0.55, T.P[..., 1] * 0.9, T.P[..., 2] * 0.55), 1, 231, 4); T.h += 0.9 * q; T.c *= (0.55 + 0.85 * q)[..., None]; u, v = (T.s + T.t) * 1.15, (T.s - T.t) * 1.15; d = np.minimum(np.abs(u % 1 - 0.5), np.abs(v % 1 - 0.5)); T.c = mel(T.c, hexa("#6b8f70"), 0.55 * (d < 0.12))
    X = [0.8, 6.0, 12.0, 18.0, 24.4, 31.2]; Z = [1.0, 5.2, 9.8, 15.2]; r = np.random.default_rng(12)
    H = np.array([[0.2, 0.3, 0.3, 0.2, 0.3, 0.1], [0.4, 5.6, 7.6, 6.2, 3.4, 0.3], [0.3, 5.0, 8.8, 7.2, 3.8, 0.4], [0.1, 0.4, 0.6, 0.5, 0.3, 0.1]]); jx = r.uniform(-0.9, 0.9, H.shape); jz = r.uniform(-0.6, 0.6, H.shape); jx[:, [0, -1]] = 0; jz[[0, -1]] *= 0.6
    P = lambda i, j: np.array([X[i] + jx[j, i], H[j, i], Z[j] + jz[j, i]])
    def tri(a, b, c, cle):                                                          # triangle, vu de dessus
        o.plan([a, b, c, c], tas, cle, 4)
    for j in range(3):
        for i in range(5):
            a, b, c, d = P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)
            if (i + j) % 2: tri(a, b, c, ("t", i, j, 0)); tri(a, c, d, ("t", i, j, 1))
            else: tri(a, b, d, ("t", i, j, 0)); tri(b, c, d, ("t", i, j, 1))
    na = avec(maille, "#5f8a68", 1.3, 0.10, 232)
    for q in ([(4.0, 7.2, 5.0), (13.4, 9.6, 5.6), (12.0, 1.0, 15.6), (2.6, 0.5, 14.6)], [(14.0, 9.4, 4.6), (23.0, 6.4, 6.0), (25.6, 0.5, 15.0), (15.4, 1.2, 15.8)]): o.plan(q, na, D=4, double=True)
    fl = avec(plastique, "#b5522f", 233, 0.2)
    for x, y, z, a in ((4.2, 5.4, 11.6, 20), (9.6, 9.4, 8.2, -35), (15.2, 8.8, 11.2, 60), (21.8, 6.6, 10.4, 10), (7.0, 1.4, 15.0, 80)):
        with o.place(x, y, z, ry=a, rz=12):
            with o.piece("flotteur"): o.cylindre((-1.2, 0, 0), (1, 0, 0), [(0.95, 2.4), (0.95, 0)], 6, fl, D=5, haut=fl, bas=fl)
    fil(o, [(3.0, 4.4, 9.0), (4.6, 6.0, 11.4), (9.8, 9.2, 8.6), (15.0, 9.2, 10.8), (21.6, 7.0, 10.0), (26.8, 2.4, 12.4), (30.6, 0.5, 14.0)], 0.28, co, 3, 4, cle="ralingue")
    o.solide((2, 0, 2, 30, 2.4, 15), (6, 2.4, 4, 24, 7.6, 12.4))


@meuble("balise_polaire", (1, 2, 1), matiere="tissu", noms=("Balise polaire", "Polar Marker", "Полярная веха"))
def balise_polaire(o):
    ba = avec(peinture, "#c9a23a", 241, 0.3, 0.15); fe = avec(acier, "#8f9596", 242)
    def piquet(T): ba(T); T.mettre(np.abs(((T.t + 1) % 6) - 3) - 0.9, "#26282a", 0.95)
    with o.place(8, 0, 8, rz=-4, rx=2):
        tube(o, (0, 0, 0), (0, 31.0, 0), 0.55, piquet, 6, 4, "b"); o.cylindre((0, 30.6, 0), (0, 1, 0), [(0.75, 0.8), (0.75, 0)], 6, fe, D=5, haut=fe)
        def toile(T):
            T.fond("#a62a22"); q = bruit3(T.P, (0.5, 0.25, 0.5), 243, 3); T.h += 0.5 * q; T.c *= (0.78 + 0.40 * q)[..., None]; T.trame(0.05); T.couture([(0.4, 0.4), (T.w, 0.4)], "#d8d0c0"); T.couture([(0.4, T.h_ - 0.4), (T.w, T.h_ - 0.4)], "#d8d0c0"); T.mettre(np.abs(T.s - 0.5) - 0.5, "#7d1f19", 0.8)
        def bout(T): toile(T); y = T.t / T.h_; T.a = np.where(T.s < T.w * (0.62 + 0.30 * np.abs(((y * 3.3) % 1) - 0.5) + 0.12 * np.sin(y * 9)), 1.0, 0.0)
        with o.place(0.5, 0, 0): o.plan([(0, 29.6, 0), (3.6, 29.2, 1.5), (3.6, 23.6, 1.5), (0, 23.6, 0)], toile, D=5, double=True); o.plan([(3.6, 29.2, 1.5), (7.0, 28.2, 0.2), (7.0, 22.6, 0.2), (3.6, 23.6, 1.5)], bout, D=5, double=True)
    def neige(T): T.fond("#dfe6ea"); q = bruit3(T.P, 0.35, 244, 3); T.h += 0.6 * q; T.c *= (0.93 + 0.10 * q)[..., None]
    o.cylindre((8, 0, 8), (0, 1, 0), [(0.6, 2.4), (2.6, 1.7), (5.4, 0)], 8, neige, D=3)
    for a in (30, 150, 270): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); fil(o, [(8.4, 17.0, 8.0), (8 + 7.0 * c, 0.4, 8 + 7.0 * s)], 0.09, avec(caoutchouc), 3, 2, cle="hauban")
    o.solide((7.0, 0, 7.0, 9.6, 31.4, 9.4))


@meuble("helice_avion", (3, 3, 1), matiere="metal", noms=("Hélice d'avion", "Aircraft Propeller", "Авиационный винт"))
def helice_avion(o):
    """Hélice à trois pales et son cône, posée contre un mur ou montée sur un moteur : l'axe est au milieu, le cône vers nous."""
    def pale(T):
        tole(T, "#666c6e", 251, 0.25, sale=0.10); T.mettre(T.t - 3.2, "#c39a2a", 0.95); T.mettre(np.abs(T.t - 3.4) - 0.16, "#26282a", 0.8); T.c *= (0.86 + 0.22 * lisse(0, T.w, T.s))[..., None]
    def dosp(T): plastique(T, "#2f3335", 254, 0.1); T.mettre(T.t - 3.2, "#c39a2a", 0.95)
    # profil d'une pale (largeur, vrillage) du pied vers le bout
    S_ = [(3.2, 1.1, 52), (6.0, 2.1, 40), (12.0, 2.5, 28), (18.0, 2.2, 20), (22.6, 1.4, 16)]
    for k in range(3):
        with o.place(24, 24, 7.2, rz=120 * k + 14):
            with o.piece("pale"):
                R_ = []
                for r, w, a in S_: c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); R_.append((np.array([-w * c, r, w * s]), np.array([w * c, r, -w * s])))
                for i in range(len(S_) - 1):
                    (g0, d0), (g1, d1) = R_[i], R_[i + 1]
                    def f(T, i=i): ow, oh, ot = T.w, T.h_, T.t; T.t = T.t + (S_[-1][0] - S_[i + 1][0]); pale(T); T.t = ot
                    def b(T, i=i): ot = T.t; T.t = T.t + (S_[-1][0] - S_[i + 1][0]); dosp(T); T.t = ot
                    # quadrilatère vrillé : coupé en deux triangles
                    o.plan([g1, d1, d0, d0], f, ("pa", i, 0), 4); o.plan([g1, d0, g0, g0], f, ("pa", i, 1), 4); z = np.array([0, 0, -0.45]); o.plan([d1 + z, g1 + z, g0 + z, g0 + z], b, ("pd", i, 0), 2.5); o.plan([d1 + z, g0 + z, d0 + z, d0 + z], b, ("pd", i, 1), 2.5)
                tube(o, (0, 3.4, 0), (0, 4.8, 0), 1.25, avec(acier, "#6d7273", 255), 6, 4)
    def cone(T): peinture(T, "#9c2f26", 256, 0.35, 0.15); T.mettre(np.abs(T.t - T.h_ * 0.9) - 0.12, "#5c1b16", 0.6)
    o.cylindre((24, 24, 4.6), (0, 0, 1), [(0.05, 10.8), (2.6, 9.0), (4.2, 4.4), (4.4, 0)], 10, cone, D=4); o.cylindre((24, 24, 3.4), (0, 0, 1), [(4.7, 1.2), (4.7, 0)], 10, avec(acier, "#73797a", 257), D=3, haut=None, bas=avec(acier, "#73797a", 257)); tube(o, (24, 24, 0), (24, 24, 3.4), 2.4, avec(fonte, "#4a4e50", 258), 8, 3)
    o.solide((19, 19, 0, 29, 29, 15), (4, 21, 5.4, 44, 27, 9), (21, 4, 5.4, 27, 44, 9))
