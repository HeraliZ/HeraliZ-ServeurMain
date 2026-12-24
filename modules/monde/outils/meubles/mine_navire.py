"""Objets « signature » de la mine et du navire : habits de mineur pendus au plafond, wagonnet renversé, étagère à outils, table à cartes marines,
poste de timonerie, couchettes, treuil de pont."""
from secours import *

ACAJOU, SOMBRE_A, LAIT = "#7c4a2b", "#542d19", "#ad8638"
MARINE = "#8b9a97"
acajou = lambda g=1, sens="s": avec(bois, ACAJOU, SOMBRE_A, 500 + g, sens, 0, 0.55, 0.35)
bois_mine = lambda g=1, sens="s", pl=0: avec(bois, "#7d6647", "#54422c", 520 + g, sens, pl, 0.65, 0.6)
laiton_ = lambda g=1: avec(acier, LAIT, 540 + g, "s", 0.5)


def pierres(T, g=1, pas=2.0, veine="#b98a3e"):
    """Tas de minerai : cailloux ronds serrés, gris-brun, quelques éclats ocre."""
    r = np.random.default_rng(g); a = np.linspace(0, T.w, max(2, int(round(T.w / pas)) + 1)); b = np.linspace(0, T.h_, max(2, int(round(T.h_ / pas)) + 1)); P = [(x + (0.5 * pas if j % 2 else 0) + r.uniform(-0.32, 0.32) * pas, y + r.uniform(-0.28, 0.28) * pas) for j, y in enumerate(b) for x in np.append(a, T.w + pas)]
    T.fond("#2f2a25"); T.grain(0.10, 3, g); ds, k = np.full(T.s.shape, 1e9), np.zeros(T.s.shape, int)
    for i, (x, y) in enumerate(P):                                                                          # du fond vers le devant : chaque caillou cache un peu le précédent
        w, h, an = pas * r.uniform(0.50, 0.68), pas * r.uniform(0.42, 0.56), r.uniform(-0.6, 0.6); u, v = (T.s - x) * math.cos(an) + (T.t - y) * math.sin(an), -(T.s - x) * math.sin(an) + (T.t - y) * math.cos(an)
        q = (np.abs(u / w) ** 2.6 + np.abs(v / h) ** 2.6) ** (1 / 2.6) - 1; d = q * h; T.mettre(d - 0.10, "#1d1916", 0.75); c = hexa(("#7d7467", "#6a6258", "#8c8272", "#5d564d", "#776b58", "#938a7b")[int(r.integers(6))]) * (1.10 - 0.26 * (v / h + 1) / 2 * 1.0)[..., None]; m = T.m(d); T.c = mel(T.c, c, m); T.h = T.h * (1 - m) + m * 0.5 * np.clip(-q, 0, 0.6)
        if i % 4 == 0: T.c = mel(T.c, hexa(veine), 0.8 * m * lisse(0.55, 0.62, bruit3(T.P, 1.3, g + i, 3)))
    T.c *= (0.90 + 0.20 * bruit3(T.P, 2.2, g, 3))[..., None]


def caillou(o, r_=1.3, g=0):
    """Bloc de minerai isolé."""
    with o.piece("caillou%d" % g):
        r = np.random.default_rng(g + 5); A_ = [(r_ * 0.55 * a * r.uniform(0.8, 1.2), r_ * r.uniform(1.0, 1.35), r_ * 0.55 * b * r.uniform(0.8, 1.2)) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))]; B_ = [(r_ * a * r.uniform(0.85, 1.15), 0, r_ * b * r.uniform(0.85, 1.15)) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        p = lambda T: pierres(T, 30 + g, 2.6); o.gaine([A_, B_], p, D=4); o.plan([A_[0], A_[3], A_[2], A_[1]], p, D=4)


# ------------------------------------------------------------------------------------------------ petits objets de la mine
def casque_mine(o, coul="#b8932f", g=0, dessous=False):
    """Casque de mineur : coque nervurée, bord, lampe frontale."""
    def m(T): plastique(T, coul, 560 + g, 0.3, 0.6); T.crasse(0.25, 561, 0.8, 0.5, (0.16, 0.14, 0.12)); T.mettre(T.h_ - T.t - 0.16, "#2a2723", 0.7)
    def la(T): plastique(T, "#24262a", 562, 0.2); T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.62), "#d9d6c4", 1, haut=0.05, rond=0.15); T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 0.62)) - 0.09, "#8f9599", 1)
    with o.piece("cmine%d%d" % (g, dessous)):
        o.cylindre((0, 0, 0), (0, 1, 0), [(1.3, 3.0), (2.45, 1.9), (3.1, 0.2)], 6, m, haut=avec(plastique, coul, 560 + g, 0.3), bas=(uni("#17181a") if dessous else None), D=4)
        o.boite((-0.8, 1.1, 1.9), (0.8, 2.7, 3.0), avec(plastique, "#24262a", 562, 0.2), "gdh", a=(la, {"D": 7}), D=4)


def lampe_mine(o):
    """Lampe de sûreté de mineur : pied de laiton, verre, tamis d'acier, crochet ; 6,4 de haut."""
    def m(T):
        T.fond(LAIT); T.b += 0.4; h = T.h_; T.mettre(T.rect(-1, h * 0.36, T.w + 1, h * 0.66), "#a9b8b4", 1, brillant=0.6); T.mettre(T.rect(T.w * 0.3, h * 0.40, T.w * 0.45, h * 0.62), "#eef3ef", 0.8)
        T.mettre(T.t - h * 0.36, "#5a5f62", 1); T.mettre(np.maximum(T.t - h * 0.33, np.abs(((T.t + T.s) / 0.42) % 1 - 0.5) - 0.24), "#3a3e41", 0.6)
        for y in (0.36, 0.66): T.mettre(np.abs(T.t - h * y) - 0.14, "#7c5f26", 1, haut=0.1, rond=0.08)
        T.mettre(h - T.t - 0.30, "#7c5f26", 1)
    def anse(T): vide(T); pose(T, np.where(T.t < 1.2, np.abs(T.disque(T.w / 2, 1.0, 0.72)) - 0.15, 9), "#7d8386"); pose(T, T.trait(T.w / 2, 1.7, T.w / 2, T.h_) - 0.16, "#7d8386")
    with o.piece("lampem"): o.cylindre((0, 0, 0), (0, 1, 0), [(0.95, 4.4), (1.2, 0)], 6, m, haut=avec(tole, "#5a5f62", 565), D=6); o.plan([(-0.9, 6.4, 0), (0.9, 6.4, 0), (0.9, 4.3, 0), (-0.9, 4.3, 0)], anse, D=7, double=True)


def pioche(o):
    """Pioche debout, plaquée contre z = 0, fer en haut ; 19 de haut."""
    ma = avec(bois, "#a07c4d", "#74542f", 571, "t", 0, 0.6, 0.5); fe = avec(tole, "#555b5f", 572, 0.8, nu="#a6abae", brille=0.25, sale=0.25)
    with o.piece("pioche"):
        o.boite((-0.45, 0, 0.3), (0.45, 18.6, 1.1), ma, "agd", D=4); o.boite((-1.0, 16.4, 0.0), (1.0, 18.4, 1.4), fe, "agdhb", D=5)
        for s in (-1, 1): q = [(1.0, 18.3), (5.6, 16.2), (5.5, 15.8), (1.0, 16.6)]; prisme(o, q if s > 0 else [(-x, y) for x, y in (q[1], q[0], q[3], q[2])], 0.35, 1.05, fe, 5, "hb")


def pelle(o):
    """Pelle debout, manche en haut ; 21 de haut."""
    ma = avec(bois, "#a07c4d", "#74542f", 574, "t", 0, 0.6, 0.5); fe = avec(tole, "#666d71", 575, 0.9, nu="#b3b8ba", brille=0.3, sale=0.25)
    def lame(T): fe(T); T.mettre(np.abs(T.s - T.w / 2) - 0.45 * np.clip(1 - T.t / (T.h_ * 0.6), 0, 1), "#7b8286", 0.9, haut=0.2, rond=0.2); T.mettre(T.h_ - T.t - 0.4, "#b9bdbf", 0.9)
    with o.piece("pelle"):
        o.boite((-0.38, 6.4, 0.3), (0.38, 19.6, 0.95), ma, "agd", D=4); o.boite((-1.5, 19.6, 0.25), (1.5, 20.5, 1.0), ma, "agdhb", D=4)
        o.plan([(-1.9, 7.0, 0.9), (1.9, 7.0, 0.9), (1.9, 2.0, 1.4), (-1.9, 2.0, 1.4)], lame, D=5); o.plan([(-1.9, 2.0, 1.4), (1.9, 2.0, 1.4), (0.8, 0.2, 1.0), (-0.8, 0.2, 1.0)], fe, D=5); o.plan([(-1.9, 7.0, 0.3), (1.9, 7.0, 0.3), (1.9, 7.0, 0.9), (-1.9, 7.0, 0.9)], fe, D=4)


# ------------------------------------------------------------------------------------------------ salle des pendus
@meuble("casier_mineur_suspendu", (1, 2, 1), matiere="tissu", traversable=True, sol=False, noms=("Casier de mineur suspendu", "Hanging Miner's Locker", "Подвесной шкафчик шахтёра"))
def casier_mineur_suspendu(o):
    ac = avec(tole, "#6d7478", 580, 0.6, nu="#a8adb0", brille=0.2)
    def chaine(T):
        vide(T); pas = 1.15
        for i in range(int(T.h_ / pas) + 1):
            y = (i + 0.5) * pas
            if i % 2 == 0: pose(T, np.abs(np.hypot((T.s - T.w / 2) * 1.5, T.t - y) - 0.56) - 0.14, "#8b9195", haut=0.1, rond=0.1)
            else: pose(T, T.rect(T.w / 2 - 0.13, y - 0.72, T.w / 2 + 0.13, y + 0.72, 0.1), "#747b7f", haut=0.1, rond=0.1)
    for a, b in (((-0.6, 0), (0.6, 0)), ((0, 0.6), (0, -0.6))): o.plan([(8 + a[0], 32, 8 + a[1]), (8 + b[0], 32, 8 + b[1]), (8 + b[0], 24.9, 8 + b[1]), (8 + a[0], 24.9, 8 + a[1])], chaine, D=7, double=True, cle="chaine")
    for y, ry in ((24.7, 28), (24.6, 118)):
        with o.place(8, y, 8, ry=ry): o.barre((-5.2, 0, 0), (5.2, 0, 0), 0.5, 0.5, ac, "ahrb", D=4, cle="croisee")
    def grille(T):
        vide(T); d = np.minimum(np.abs((T.s / 0.86) % 1 - 0.5), np.abs((T.t / 0.86) % 1 - 0.5)) * 0.86 - 0.12; pose(T, d, "#7a8185", haut=0.05, rond=0.05); pose(T, np.minimum(T.t, T.h_ - T.t) - 0.34, "#8d9498", haut=0.1, rond=0.1)
    H_, B_ = ovale(8, 23.4, 8, 3.8, 3.8, 6), ovale(8, 19.0, 8, 3.0, 3.0, 6); o.gaine([H_, B_], grille, D=5, double=True); o.bouchon(B_, grille, D=5)                          # panier de fil d'acier
    with o.place(7.4, 19.8, 8.2, ry=24, rz=-14): casque_mine(o, "#b8932f", 0, True)
    def toile(c, g): return lambda T: (tissu(T, c, 582 + g, 0.05, 0.16, 0.15), T.crasse(0.30, 583 + g, 0.7, 0.3, (0.12, 0.11, 0.10)))
    BLEU_ = "#46617d"
    def veste(T):
        toile(BLEU_, 0)(T); w = T.w; T.mettre(np.abs(T.s - w / 2) - 0.08, "#1d2a38", 0.9, haut=-0.05, rond=0.05); T.mettre(T.poly([(w * 0.28, 0), (w * 0.72, 0), (w * 0.5, 1.9)]), "#1f2b37", 0.95); [T.mettre(T.disque(w / 2 + 0.35, 2.8 + 1.7 * i, 0.16), "#c9c4b2", 1) for i in range(4)]
        for a in (0.12, 0.60): T.mettre(np.abs(T.rect(w * a, 5.8, w * (a + 0.28), 8.0, 0.1)) - 0.06, "#26374a", 0.9); T.mettre(T.rect(w * a, 5.8, w * (a + 0.28), 6.4, 0.1), "#527091", 0.8, haut=0.06, rond=0.06)
    with o.place(5.2, 24.5, 12.0, ry=16):
        o.boite((-2.7, -10.6, -1.0), (2.7, 0, 1.0), veste, "agdhb", D=4, r=(toile(BLEU_, 1), {"D": 2.6}))
        for s in (-1, 1):
            with o.place(s * 2.7, -0.3, 0, rz=s * 6): o.boite((-0.85, -9.0, -0.8), (0.85, 0, 0.8), toile(BLEU_, 2), "arb" + ("d" if s > 0 else "g"), D=3, cle="manchem")
    def pant(T): toile("#5a5247", 5)(T); T.mettre(np.maximum(np.abs(T.s - T.w / 2) - 0.22, 3.4 - T.t), "#17140f", 1); T.mettre(np.abs(T.t - 0.6) - 0.35, "#2e281f", 0.9)
    with o.place(11.6, 24.4, 4.4, ry=30): o.boite((-2.0, -12.6, -0.85), (2.0, 0, 0.85), pant, "ar", D=3.4, g=(toile("#5a5247", 6), {"D": 3}), d=(toile("#5a5247", 6), {"D": 3}), b=(toile("#4a4339", 7), {"D": 2}))
    cu = avec(plastique, "#4a3c2e", 588, 0.25, 0.6)
    def semelle(T): cu(T); T.mettre(T.h_ - T.t - 0.32, "#1d1813", 0.95)
    def lacee(T): cu(T); [T.mettre(T.trait(T.w * 0.22, 0.5 + 0.6 * i, T.w * 0.78, 0.8 + 0.6 * i) - 0.08, "#b3a27a", 0.9) for i in range(5)]
    for x, z, y, ry in ((12.0, 11.8, 9.6, 30), (13.6, 10.2, 8.8, 62)):                                       # bottes pendues par les lacets
        with o.place(x, y, z, ry=ry):
            with o.piece("bottem"): o.boite((-0.82, 0.9, -0.9), (0.82, 5.0, 0.95), cu, "gdr", D=4, a=(lacee, {"D": 6}), h=(uni("#15110d"), {"D": 2})); o.boite((-0.9, 0, -1.0), (0.9, 1.7, 2.6), semelle, "agdhb", D=4, b=(uni("#1d1813"), {"D": 3}))
    def lacet(T): vide(T); pose(T, T.trait(0.4, T.h_, T.w / 2, 0) - 0.12, "#4a4032"); pose(T, T.trait(T.w - 0.4, T.h_ - 0.6, T.w / 2, 0) - 0.12, "#4a4032")
    o.plan([(11.8, 24.6, 11.4), (13.8, 24.6, 10.6), (13.8, 13.6, 10.6), (11.8, 13.6, 11.4)], lacet, D=5, double=True)
    def plaque_(T): faience(T, "#d8d5c8", 590, 0.2, 0.4); T.texte("214", T.w / 2, T.h_ / 2, 1.05, "#2a4a68"); T.mettre(np.abs(T.rect(0.12, 0.12, T.w - 0.12, T.h_ - 0.12, 0.2)) - 0.07, "#2a4a68", 1)
    with o.place(11.0, 24.4, 9.8, ry=62): o.plan([(-1.4, 0, 0), (1.4, 0, 0), (1.4, -2.0, 0), (-1.4, -2.0, 0)], plaque_, D=7, double=True)
    o.solide((2.4, 9.0, 2.6, 14.4, 25.0, 13.6))


# ------------------------------------------------------------------------------------------------ wagonnet
def wagonnet_(o):
    """Berline de mine debout, longueur selon x, centre au sol ; 22 x 10,6 x 11,6."""
    F_ = "#6a5a4b"
    def m(T): tole(T, F_, 601, 1.0, nu="#9c9992", sale=0.20); q = lisse(0.48, 0.72, bruit3(T.P, 0.35, 602, 4)); T.c = mel(T.c, hexa("#7a4a2d"), 0.65 * q)
    def flanc(T):
        m(T); n = 5 if T.w > 14 else 3
        for i in range(n): x = T.w * (i + 0.5) / n; T.mettre(np.abs(T.s - x) - 0.42, "#574b40", 1, haut=0.25, rond=0.1); [T.vis(x, y, 0.17, "#97918a") for y in (1.1, T.h_ / 2, T.h_ - 1.0)]
        if n == 5: pochoir(T, "14", T.w * 0.40, T.h_ * 0.48, 2.6, "#d2ccb6")
    def dedans(T): tole(T, "#5a5046", 604, 0.4, nu="#8f8b84", sale=0.35); T.ombre_bord(0.35, 1.6); T.c *= (1 - 0.25 * T.t / T.h_)[..., None]
    k = lambda y, a, b: [(-a, y, -b), (-a, y, b), (a, y, b), (a, y, -b)]; H_, B_, I_ = k(10.4, 11.0, 5.8), k(3.4, 9.8, 4.6), k(4.0, 9.4, 4.2)
    o.gaine([H_, B_], flanc, D=3.6); o.bouchon(B_, m, D=1.6); R = lambda L: L[::-1]; o.gaine([R(H_), R(I_)], dedans, D=2.6, ao=0.7); o.plan([I_[0], I_[3], I_[2], I_[1]], dedans, D=2.6, ao=0.7)
    fe = avec(tole, "#4c4a48", 606, 0.9, nu="#9a9a98", sale=0.2)
    for a, b in (((-11.2, 10.4, 5.9), (11.2, 10.4, 5.9)), ((11.2, 10.4, -5.9), (-11.2, 10.4, -5.9)), ((-11.0, 10.32, -5.9), (-11.0, 10.32, 5.9)), ((11.0, 10.32, 5.9), (11.0, 10.32, -5.9))): o.barre(a, b, 0.7, 0.9, fe, "ahr", D=3)
    for z in (-2.6, 2.6): o.boite((-10.8, 2.3, z - 0.55), (10.8, 3.5, z + 0.55), fe, "agdrb", D=2.6, cle="longeron")
    for x in (-6.2, 6.2):
        for z in (-4.0, 4.0):
            with o.place(x, 1.8, z, ry=90): roulette(o, 1.8, 1.1, "#77716a")


@meuble("wagonnet_renverse", (2, 1, 1), matiere="metal", noms=("Wagonnet de mine renversé", "Overturned Mine Cart", "Опрокинутая шахтная вагонетка"))
def wagonnet_renverse(o):
    with o.place(0, 0, 0, ry=-4, pivot=(16, 0, 8)):
        with o.place(16.4, 0, 0.4, rx=72, sol=0): wagonnet_(o)                                              # sur le flanc, l'ouverture vers nous
    p = lambda T: pierres(T, 11, 1.9)
    H_ = [(7.8, 3.4, 6.4), (8.8, 3.6, 9.6), (12.8, 4.2, 11.2), (18.2, 4.6, 11.4), (22.0, 3.6, 10.0), (23.0, 3.2, 6.4)]; B_ = [(4.8, 0, 6.8), (3.0, 0, 12.2), (9.6, 0, 15.6), (19.6, 0, 15.9), (27.6, 0, 13.4), (26.8, 0, 6.8)]
    o.gaine([H_, B_], p, D=4.4, ferme=False); o.bouchon(H_[::-1], p, D=4.4)
    for x, z, s, ry, g in ((3.4, 14.4, 1.1, 20, 0), (28.6, 11.4, 1.6, 50, 1), (25.4, 15.0, 0.8, 10, 0)):
        with o.place(x, 0, z, ry=ry): caillou(o, s, g)
    def eclats(T): vide(T); r = np.random.default_rng(4); [pose(T, np.hypot((T.s - x) * f, T.t - y) - q, c, haut=0.2, rond=0.2) for x, y, q, f, c in zip(r.uniform(0.6, T.w - 0.6, 34), r.uniform(0.5, T.h_ - 0.5, 34), r.uniform(0.14, 0.42, 34), r.uniform(0.7, 1.3, 34), ["#6d655a", "#57514a", "#7d7264", "#9a7238"] * 9)]
    o.plan([(1.0, 0.08, 9.6), (31.2, 0.08, 9.6), (31.2, 0.08, 15.9), (1.0, 0.08, 15.9)], eclats, D=5)
    o.solide((4.4, 0, 0.6, 28.6, 12.6, 6.0), (4.6, 0, 6.0, 28.0, 8.0, 10.6), (4.6, 0, 10.6, 26.6, 2.6, 15.6))


# ------------------------------------------------------------------------------------------------ étagère à outils de mine
@meuble("etagere_mine", (2, 2, 1), matiere="bois", noms=("Étagère à outils de mine", "Mine Tool Shelf", "Стеллаж с шахтными инструментами"))
def etagere_mine(o):
    b, bt = bois_mine(1), bois_mine(2, "t")
    def fond(T): bois_mine(3, "s", 3.3)(T); T.ombre_bord(0.15, 0.8); [T.vis(x, y * 3.3 + 1.6, 0.17, "#4a4640") for x in (0.9, T.w - 0.9) for y in range(int(T.h_ / 3.3))]
    o.boite((2.2, 8.4, 0.7), (29.8, 30.2, 1.3), b, "", a=(fond, {"D": 3.6}), r=(fond, {"D": 1.4}), D=2)
    for x, z, h in ((0.6, 0.5, 31.0), (29.2, 0.5, 31.0), (0.6, 9.4, 22.6), (17.8, 9.4, 22.6)): o.boite((x, 0, z), (x + 2.2, h, z + 2.2), bt, "agdr" + "h", D=2.8, cle="poteaum%d" % h)
    o.boite((0.0, 28.6, 0.2), (32.0, 31.4, 3.6), b, "agdhb", D=3, rond=0.3)
    tab = lambda T: (bois_mine(5, "s", 3.4)(T), poussiere(T, 0.20, 525))
    for y in (2.4, 12.4, 21.8): o.boite((0.9, y - 1.1, 1.3), (19.6, y, 11.2), b, "ab", h=(tab, {"D": 2.8, "ao": 0.7}), D=3, cle="tabm")
    with o.place(6.0, 21.8, 6.4, ry=14): casque_mine(o, "#b8932f", 0)
    with o.place(13.8, 21.8, 6.2, ry=-16): casque_mine(o, "#a5a69c", 1)
    for x, z in ((4.6, 7.2), (8.4, 5.6)):
        with o.place(x, 12.4, z, ry=x * 9): lampe_mine(o)
    def bidon(T): tole(T, "#8a3a2c", 611, 0.8, sale=0.22); T.mettre(T.rect(0.7, 1.6, T.w - 0.7, 4.0), "#cbc3a6", 0.9); lignes(T, 1.0, 1.9, T.w - 1.0, 3.8, 0.55, "#4a2a22", ep=0.18, g=3); contour(T, 0.2, 0.10, 0.5)
    with o.place(14.4, 12.4, 6.0, ry=-12): o.boite((-2.3, 0, -1.6), (2.3, 6.0, 1.6), bidon, "agdhr", D=4); o.boite((0.8, 6.0, -0.6), (1.9, 6.8, 0.6), avec(tole, "#4b4f51", 612), "agdh", D=4)
    def meches(T): bois(T, "#93784f", "#6b5435", 613, "s", 2.4, 0.5, 0.5); pochoir(T, "MÈCHES", T.w / 2, T.h_ * 0.5, 1.35, "#2b2419"); T.ombre_bord(0.10, 0.3)
    def dedans_m(T): T.fond("#1b1610"); T.ombre_bord(0.3, 0.6); [T.mettre(np.maximum(np.abs(T.s - x) - 0.26, 0.4 - T.t), "#7f878b", 1, haut=0.12, rond=0.15) for x in np.arange(0.9, T.w - 0.6, 0.86)]
    with o.place(7.6, 2.4, 6.4, ry=5): o.boite((-4.6, 0, -3.4), (4.6, 5.0, 3.4), bois_mine(6), "gdr", a=(meches, {"D": 5}), h=(dedans_m, {"D": 4}), D=3)
    def corde(T):                                                                                          # glène de corde accrochée
        vide(T); x, y = T.s - T.w / 2, T.t - T.h_ * 0.54; q = np.hypot(x * 1.18, y * 0.92); an = np.arctan2(y, x)
        for r_ in (1.6, 2.1, 2.6, 3.1): pose(T, np.abs(q - r_ - 0.08 * np.sin(an * 3 + r_ * 5)) - 0.27, "#a3885a", haut=0.15, rond=0.2)
        T.c *= (0.86 + 0.20 * (np.sin(an * 46 + q * 9) > 0))[..., None]; pose(T, T.rect(T.w / 2 - 0.5, 0.2, T.w / 2 + 0.5, 1.7, 0.2), "#8b7146", haut=0.2, rond=0.2)
    o.plan([(20.2, 14.6, 2.3), (26.2, 14.6, 2.3), (26.2, 7.0, 2.9), (20.2, 7.0, 2.9)], corde, D=6, double=True)
    with o.place(23.2, 9.2, 1.4, rz=-3): pioche(o)
    with o.place(27.4, 7.6, 1.4, rz=2): pelle(o)
    o.solide((0.6, 0, 0.5, 20.0, 23.0, 11.6), (0.6, 23.0, 0.5, 31.4, 31.4, 3.6), (20.0, 0, 0.5, 31.4, 23.0, 3.2))


# ------------------------------------------------------------------------------------------------ table à cartes marines
def carte_marine(T):
    """Carte marine : terre bistre, hauts-fonds bleus, sondes, roses des vents, graduations, route au crayon."""
    papier(T, "#dcdac9", 621, 0.15); q = bruit3(P3(T.s * 0.13 + 3, T.t * 0.16, 4.2), 1, 9, 4); T.c = mel(T.c, hexa("#b9cfd4"), 0.85 * lisse(0.47, 0.49, q)); T.c = mel(T.c, hexa("#93b7c3"), 0.7 * lisse(0.53, 0.55, q)); T.c = mel(T.c, hexa("#cdb683"), 0.95 * lisse(0.60, 0.61, q))
    for s in (0.47, 0.53, 0.60): T.c = mel(T.c, hexa("#5e6f76"), 0.6 * T.m(np.abs(q - s) * 6 - 0.03))
    r = np.random.default_rng(6)
    for _ in range(70): x, y = r.uniform(1, T.w - 1), r.uniform(1, T.h_ - 1); T.mettre(np.maximum(np.abs(T.s - x) - 0.13, np.abs(T.t - y) - 0.06), "#4a565c", 0.6)
    for cx, cy, R in ((T.w * 0.24, T.h_ * 0.68, 1.75), (T.w * 0.78, T.h_ * 0.28, 1.25)):
        p = np.hypot(T.s - cx, T.t - cy); a = np.arctan2(T.t - cy, T.s - cx); T.mettre(np.abs(p - R) - 0.06, "#a0486a", 0.9); T.mettre(np.maximum(np.abs(p - R * 0.86) - 0.10, np.abs((a / (2 * math.pi) * 36) % 1 - 0.5) - 0.2), "#a0486a", 0.8); T.mettre(T.etoile(cx, cy, R * 0.8, 0.22, 4), "#a0486a", 0.85)
    e = np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)); T.mettre(e - 0.55, "#e4e1d1", 1); T.mettre(np.abs(e - 0.55) - 0.05, "#3d474c", 0.9); l = np.where(np.minimum(T.s, T.w - T.s) < np.minimum(T.t, T.h_ - T.t), T.t, T.s); T.mettre(np.where((e > 0.30) & (e < 0.52), np.abs((l / 0.9) % 1 - 0.5) - 0.25, 1), "#3d474c", 0.85)
    P_ = [(T.w * 0.08, T.h_ * 0.86), (T.w * 0.36, T.h_ * 0.48), (T.w * 0.60, T.h_ * 0.62), (T.w * 0.90, T.h_ * 0.20)]
    for (x0, y0), (x1, y1) in zip(P_[:-1], P_[1:]): T.mettre(T.trait(x0, y0, x1, y1) - 0.07, "#9c2f28", 0.95); T.mettre(np.abs(T.disque(x1, y1, 0.30)) - 0.06, "#9c2f28", 0.95)
    for i in (1, 2, 3): T.h -= 0.05 * np.exp(-((T.s - T.w * i / 4) / 0.10) ** 2)


@meuble("table_navigation", (2, 1, 1), matiere="bois", noms=("Table à cartes marines", "Chart Table", "Штурманский стол"))
def table_navigation(o):
    b = acajou(1); la = laiton_(1)
    def face(T):
        b(T); T.ombre_bord(0.10, 0.3); y = 0.7
        for i in range(4):                                                                                 # tiroirs à cartes, plats et larges
            d = T.rect(0.8, y, 19.4, y + 2.1, 0.08); rainure(T, d, 0.18); T.h += 0.08 * T.m(d); T.c *= (1 + 0.07 * T.m(d))[..., None]
            for x in (4.6, 15.6): T.mettre(T.rect(x - 1.1, y + 0.75, x + 1.1, y + 1.45, 0.3), LAIT, 1, haut=0.14, rond=0.15, brillant=0.5); T.mettre(T.rect(x - 0.75, y + 1.0, x + 0.75, y + 1.35, 0.15), "#3a2412", 0.9)
            T.mettre(T.rect(8.9, y + 0.6, 11.3, y + 1.5, 0.05), "#d8cfae", 1, haut=0.03); T.mettre(T.rect(9.2, y + 0.95, 11.0, y + 1.15), "#4a3d2a", 0.8); y += 2.3
        T.mettre(T.rect(20.4, 0.7, T.w - 0.8, T.h_ - 0.7, 0.1), "#1a0f08", 1, haut=-0.3, rond=0.2)                    # niche : cartes roulées
        for x, yy, r_ in ((22.2, 8.0, 1.05), (24.6, 8.1, 1.0), (27.0, 8.0, 1.05), (23.4, 6.2, 1.0), (25.9, 6.2, 1.05), (24.7, 4.4, 1.0)):
            q = np.hypot(T.s - x, T.t - yy); T.mettre(q - r_, "#c9c2ab", 1, haut=0.25, rond=0.2); T.mettre(np.where(q < r_, np.abs((q / 0.26) % 1 - 0.5) * 0.26 - 0.05, 1), "#7d7560", 0.8); T.mettre(q - 0.22, "#1a0f08", 1)
    o.boite((1.0, 1.0, 1.6), (31.0, 11.4, 13.4), b, "gdr", a=(face, {"D": 5}), r=(b, {"D": 1.6}), D=3); o.boite((1.6, 0, 2.2), (30.4, 1.0, 12.8), avec(bois, "#3d2314", "#2a170c", 505), "agdr", D=2)
    def dessus(T): b(T); T.usure("#b98a5c", 0.4, 0.2, 622, 0.9); T.ombre_bord(0.08, 0.4)
    o.boite((0.3, 11.4, 0.8), (31.7, 12.4, 14.8), acajou(3), "agdr", h=(dessus, {"D": 2.6}), b=(b, {"D": 1.5}), D=3.4)
    for a, c in (((0.3, 12.7, 14.5), (31.7, 12.7, 14.5)), ((31.7, 12.7, 1.1), (0.3, 12.7, 1.1)), ((0.66, 12.62, 1.1), (0.66, 12.62, 14.5)), ((31.34, 12.62, 14.5), (31.34, 12.62, 1.1))): o.barre(a, c, 0.6, 0.6, la, "ahr", D=2.6)
    with o.place(13.4, 12.46, 7.9, ry=-3): o.plan([(-9.6, 0, -5.6), (9.6, 0, -5.6), (9.6, 0, 5.6), (-9.6, 0, 5.6)], carte_marine, D=6.5)
    def regle(T): T.fond("#8d6a3a"); T.b += 0.2; T.mettre(np.abs(T.t - T.h_ / 2) - 0.10, "#2f2010", 1); [T.mettre(np.maximum(np.abs(T.s - x) - 0.04, np.abs(T.t - y) - 0.16), "#2f2010", 0.9) for x in np.arange(0.5, T.w, 0.55) for y in (0.2, T.h_ - 0.2)]; [T.mettre(T.trait(x, 0.5, x + 0.8, T.h_ - 0.5) - 0.13, LAIT, 1, haut=0.1, rond=0.1) for x in (1.6, T.w - 2.4)]
    with o.place(16.2, 12.5, 9.4, ry=27): o.boite((-4.0, 0, -0.95), (4.0, 0.28, 0.95), avec(bois, "#8d6a3a", "#6d4e28", 624), "agd", h=(regle, {"D": 7}), D=5)
    def compas(T):
        vide(T); c = "#c1c6c8"; pose(T, T.trait(T.w / 2, 0.9, 0.5, T.h_ - 0.3) - 0.17, c, haut=0.1, rond=0.1); pose(T, T.trait(T.w / 2, 0.9, T.w - 0.5, T.h_ - 0.3) - 0.17, c, haut=0.1, rond=0.1); pose(T, T.disque(T.w / 2, 0.75, 0.55), LAIT, haut=0.2, rond=0.2)
    with o.place(8.4, 12.62, 6.2, ry=-38): o.plan([(-1.7, 0, -2.2), (1.7, 0, -2.2), (1.7, 0, 2.2), (-1.7, 0, 2.2)], compas, D=7)
    def journal(T): papier(T, "#e2ddcb", 626, 0.2); T.mettre(np.abs(T.s - T.w / 2) - 0.12, "#8c8367", 0.8, haut=-0.15, rond=0.2); lignes(T, 0.5, 0.6, T.w / 2 - 0.5, T.h_ - 0.5, 0.46, "#3f4b6a", g=3, ep=0.13); lignes(T, T.w / 2 + 0.5, 0.6, T.w - 0.5, T.h_ * 0.6, 0.46, "#3f4b6a", g=4, ep=0.13)
    with o.place(26.8, 12.4, 10.2, ry=-9): o.boite((-3.4, 0, -2.4), (3.4, 0.7, 2.4), avec(papier, "#cfc8b2", 627), "agd", h=(journal, {"D": 6.5}), D=4)
    def rose(T): faience(T, "#d9d4c0", 628, 0.1); T.mettre(np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)) - 0.35, SOMBRE_A, 1); d = T.disque(T.w / 2, T.h_ / 2, 1.25); T.mettre(np.abs(d) - 0.12, LAIT, 1, haut=0.1, rond=0.1); T.mettre(T.etoile(T.w / 2, T.h_ / 2, 1.1, 0.2, 4), "#2a3238", 1); T.mettre(np.maximum(T.etoile(T.w / 2, T.h_ / 2, 1.1, 0.2, 4), T.t - T.h_ / 2), "#a0302a", 1)
    with o.place(25.4, 12.4, 4.6, ry=14): o.boite((-1.75, 0, -1.75), (1.75, 1.5, 1.75), acajou(5), "agdr", h=(rose, {"D": 8}), D=4)
    for x, z, ry, g in ((9.6, 2.3, 2, 0), (13.4, 3.3, -5, 1)):
        with o.place(x, 13.3 if g == 0 else 13.2, z, ry=ry):
            with o.piece("roulcarte"):
                def rc(T): papier(T, "#cfc9b4", 630, 0.25); T.mettre(np.abs(T.t - T.h_ / 2) - 0.28, "#8a2f2a", 0.9)
                def bt_(T): papier(T, "#c2bba4", 631); q = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); T.mettre(np.abs((q / 0.24) % 1 - 0.5) * 0.24 - 0.04, "#7d7560", 0.8); T.mettre(q - 0.22, "#2a2318", 1)
                o.cylindre((0, 0, 0), (1, 0, 0), [(0.82, 6.0), (0.82, -6.0)], 6, rc, haut=bt_, bas=bt_, D=4)
    m = avec(tole, "#24272a", 632, 0.4, brille=0.3); rg = avec(tole, "#7d2622", 633, 0.3, brille=0.35)             # lampe à carte, rouge
    with o.place(3.6, 12.4, 3.4, ry=-24):
        o.cylindre((0, 0, 0), (0, 1, 0), [(1.2, 0.7), (1.4, 0)], 6, m, haut=m, D=5); o.barre((0, 0.6, 0), (-0.4, 5.8, 0), 0.34, 0.34, la, "ahr", D=4); o.barre((-0.4, 5.7, 0), (3.6, 7.6, 1.2), 0.34, 0.34, la, "ahr", D=4)
        with o.place(3.8, 7.5, 1.3, rz=22): o.cylindre((0, 0, 0), (0, 1, 0), [(0.5, 1.0), (1.35, -0.9)], 6, rg, haut=rg, bas=lambda T: (T.fond("#c9b7a4"), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.5), "#efe3cf", 1)), D=5)
    o.solide((0.3, 11.4, 0.8, 31.7, 12.9, 14.8), (1.0, 0, 1.6, 31.0, 11.4, 13.4))


# ------------------------------------------------------------------------------------------------ poste de timonerie
def cadran(T, x, y, r, v=0.3, fond="#dcd8c8", rouge=True):
    """Cadran à aiguille cerclé de laiton."""
    q = np.hypot(T.s - x, T.t - y); a = np.arctan2(T.t - y, T.s - x); T.mettre(q - r, "#8a6f34", 1, haut=0.2, rond=0.2, brillant=0.5); T.mettre(q - r * 0.84, fond, 1, haut=-0.05); T.mettre(np.where((q > r * 0.60) & (q < r * 0.78) & ~((a > 0.7) & (a < 2.44)), np.abs((a * 4.2) % 1 - 0.5) - 0.18, 1), "#2a2d30", 0.9)
    if rouge: T.mettre(np.where((q > r * 0.60) & (q < r * 0.78) & (a > -0.9) & (a < 0.6), -1, 1), "#a0302a", 0.8)
    w = math.pi * (0.9 + 1.3 * v); T.mettre(T.trait(x, y, x + r * 0.68 * math.cos(w), y + r * 0.68 * math.sin(w)) - r * 0.07, "#1a1c1e", 1); T.mettre(q - r * 0.13, "#1a1c1e", 1)


@meuble("poste_timonerie", (2, 1, 1), matiere="metal", noms=("Poste de timonerie", "Ship's Helm Station", "Пост рулевого"))
def poste_timonerie(o):
    m = avec(tole, MARINE, 641, 0.6, nu="#6a7270", sale=0.12); b = acajou(7); la = laiton_(3)
    def face(T):
        m(T); T.ombre_bord(0.10, 0.4)
        for x, w in ((0.8, 7.4), (8.7, 14.0), (23.2, 7.0)): d = T.rect(x, 0.8, x + w, T.h_ - 0.7, 0.15); rainure(T, d, 0.16); T.h += 0.08 * T.m(d); [T.vis(x + a, y, 0.16, "#5d6563") for a in (0.6, w - 0.6) for y in (1.4, T.h_ - 1.3)]
        for i in range(6): T.mettre(T.rect(2.0, 3.0 + 0.8 * i, 7.0, 3.35 + 0.8 * i, 0.1), "#2b3130", 1, haut=-0.08, rond=0.05)
        T.mettre(T.rect(29.0, 4.0, 29.5, 6.0, 0.1), LAIT, 1, haut=0.12, rond=0.1)
    o.boite((0.6, 1.0, 0.6), (31.4, 10.4, 9.4), m, "gd", a=(face, {"D": 4}), D=3); o.boite((1.0, 0, 1.0), (31.0, 1.0, 8.6), avec(tole, "#2b3130", 642), "agd", D=2)
    o.plan([(31.4, 14.8, 0.6), (0.6, 14.8, 0.6), (0.6, 1.0, 0.6), (31.4, 1.0, 0.6)], m, D=1.6)
    for s in (0, 1): x = 31.4 if s else 0.6; q = [(x, 14.8, 0.6), (x, 14.8, 4.8), (x, 10.4, 10.6), (x, 10.4, 0.6)]; o.plan(q if not s else [q[1], q[0], q[3], q[2]], m, D=3)
    def tableau(T):
        plastique(T, "#2c3335", 643, 0.15); T.ombre_bord(0.15, 0.4); h = T.h_; contour(T, 0.25, 0.12, 0.6)
        q = np.hypot(T.s - 4.6, T.t - h * 0.50); T.mettre(q - 3.0, "#171b1c", 1, haut=0.25, rond=0.25); T.mettre(q - 2.5, "#143027", 1, haut=-0.1); [T.mettre(np.where(q < 2.45, np.abs(q - k) - 0.05, 1), "#3f8a68", 0.7) for k in (0.8, 1.6, 2.4)]; T.mettre(np.where(q < 2.45, T.trait(4.6, h * 0.5, 6.4, h * 0.5 - 1.6) - 0.10, 1), "#7fd0a4", 0.9)       # radar
        for x, yy, r_, v in ((10.0, h * 0.32, 1.25, 0.2), (12.9, h * 0.32, 1.25, 0.55), (18.0, h * 0.32, 1.25, 0.4), (20.9, h * 0.32, 1.25, 0.75)): cadran(T, x, yy, r_, v)
        cadran(T, 15.45, h * 0.40, 1.75, 0.5, "#e6e2d2", False)
        for i in range(8): x = 9.4 + 1.72 * i; T.mettre(T.rect(x - 0.45, h * 0.74, x + 0.45, h * 0.90, 0.1), "#14181a", 1, haut=0.05, rond=0.05); T.mettre(T.rect(x - 0.24, h * 0.75, x + 0.24, h * 0.83, 0.05), ("#c9c5b6", "#a0302a", "#c9c5b6", "#c9a235")[i % 4], 1, haut=0.12, rond=0.08)
        for i in range(4): T.mettre(T.disque(24.2 + 1.7 * i, h * 0.28, 0.42), ("#a0302a", "#c9a235", "#3f8a68", "#33383a")[i], 1, haut=0.15, rond=0.2, brillant=0.6)
        T.mettre(T.rect(23.6, h * 0.45, 29.8, h * 0.88, 0.15), "#d8d3c0", 1); lignes(T, 24.0, h * 0.50, 29.4, h * 0.84, 0.46, "#42474b", g=7, ep=0.14)
    o.plan([(0.6, 14.8, 4.8), (31.4, 14.8, 4.8), (31.4, 10.4, 10.6), (0.6, 10.4, 10.6)], tableau, D=5.5); o.plan([(0.6, 14.8, 0.6), (31.4, 14.8, 0.6), (31.4, 14.8, 4.8), (0.6, 14.8, 4.8)], m, D=3)
    o.boite((0.3, 9.6, 9.6), (31.7, 10.8, 11.2), b, "agdhb", D=3.4, rond=0.25)
    # compas sous son dôme de laiton
    with o.place(16.0, 14.8, 2.8):
        def dome(T): acier(T, LAIT, 645, "s", 0.55); T.mettre(np.maximum(np.abs(T.s - T.w / 2) - T.w * 0.36, np.abs(T.t - T.h_ * 0.5) - T.h_ * 0.30), "#9fb6b4", 0.0)
        o.cylindre((0, 0, 0), (0, 1, 0), [(1.0, 3.5), (2.1, 2.3), (2.3, 0)], 7, dome, haut=dome, D=4)
        def vitre(T): T.fond("#22282a"); T.mettre(T.rect(0.18, 0.18, T.w - 0.18, T.h_ - 0.18, 0.3), "#cfd8d4", 1, brillant=0.6); [T.mettre(np.maximum(np.abs(T.s - x) - 0.05, np.abs(T.t - T.h_ * 0.62) - (0.35 if i % 3 else 0.55)), "#1f2426", 1) for i, x in enumerate(np.arange(0.4, T.w, 0.36))]; T.mettre(np.abs(T.s - T.w / 2) - 0.07, "#a0302a", 1)
        o.plan([(-1.3, 2.0, 2.22), (1.3, 2.0, 2.22), (1.3, 0.6, 2.34), (-1.3, 0.6, 2.34)], vitre, D=8)
    with o.place(5.4, 14.8, 2.7, ry=4):                                                                    # radio de bord
        def vhf(T): plastique(T, "#23282a", 647, 0.2); T.mettre(T.rect(0.4, 0.5, 2.8, 1.5, 0.1), "#6d8a55", 1, haut=-0.05); T.mettre(T.rect(0.7, 0.85, 2.4, 1.2), "#24331c", 0.9); T.mettre(T.disque(T.w - 1.0, 1.1, 0.55), "#0f1213", 1, haut=0.2, rond=0.15); [T.mettre(T.rect(0.5 + 0.8 * i, 1.9, 1.1 + 0.8 * i, 2.3, 0.05), "#c9c5b6", 0.95) for i in range(4)]
        o.boite((-2.6, 0, -1.4), (2.6, 2.8, 1.4), avec(plastique, "#23282a", 647, 0.2), "gdh", a=(vhf, {"D": 7}), D=3)
    # barre à roue
    R = 5.4; Rm = 6.9
    def roue(T):
        vide(T); x, y = T.s - T.w / 2, T.t - T.h_ / 2; q = np.hypot(x, y); w, w2 = ACAJOU, "#8d5835"
        for i in range(8):
            a = math.pi * i / 4; u, v = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a); pose(T, np.maximum(np.abs(v) - 0.30 - 0.10 * np.sin(np.clip(u, 0, 9) * 1.6), np.maximum(0.8 - u, u - R)), w2, haut=0.2, rond=0.25); pose(T, np.maximum(np.abs(v) - 0.42 * np.clip((Rm + 0.1 - u) / 0.4, 0, 1) - 0.0, np.maximum(R - u, u - Rm)), w, haut=0.25, rond=0.3)
        pose(T, np.abs(q - R + 0.55) - 0.62, w, haut=0.25, rond=0.25); T.mettre(np.abs(q - R + 0.55) - 0.10, LAIT, 1, brillant=0.6); pose(T, q - 1.35, LAIT, haut=0.3, rond=0.3); T.mettre(np.abs(q - 0.85) - 0.07, "#6b5120", 0.9); k = bruit3(P3(x * 0.4, y * 0.4, 1.0), 1.6, 9, 3); T.c *= (0.88 + 0.22 * k)[..., None]
    with o.place(16.0, 8.4, 12.9, rx=-7):
        for z, s in ((0.55, 1), (-0.55, -1)): o.plan([(-Rm * s, Rm, z), (Rm * s, Rm, z), (Rm * s, -Rm, z), (-Rm * s, -Rm, z)], roue, D=6, cle="roueb")
        o.cylindre((0, 0, 0), (0, 0, 1), [(R + 0.05, 0.5), (R + 0.05, -0.5)], 10, b, D=3); o.cylindre((0, 0, 0), (0, 0, 1), [(1.0, 1.5), (1.3, 0.5)], 6, la, haut=la, D=5)
        o.boite((-0.7, -0.7, -3.6), (0.7, 0.7, -0.55), avec(acier, "#8f9698", 649), "gdhb", D=3)
    # transmetteur d'ordres aux machines
    with o.place(27.4, 0, 13.2, ry=-10):
        o.cylindre((0, 0, 0), (0, 1, 0), [(0.75, 11.2), (0.95, 0.8), (1.9, 0)], 6, la, D=3.6)
        def ordres(T):
            acier(T, LAIT, 651, "s", 0.5); q = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); a = np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2); k = q < 2.45; C = ("#2f6d4c", "#e2ddca", "#c9a235", "#a0302a", "#e2ddca", "#2f6d4c"); n = np.floor((a + math.pi) / (2 * math.pi) * 10).astype(int)
            T.mettre(q - 2.5, "#e2ddca", 1); [T.mettre(np.where(k & (q > 1.15) & (n == i), -1, 1), C[i - 0], 0.95) for i in range(6)]; T.mettre(np.where(k & (q > 1.1), np.abs(((a + math.pi) / (2 * math.pi) * 10) % 1 - 0.5) * -1 + 0.46, 1), "#22261f", 0.9); T.mettre(np.abs(q - 1.15) - 0.07, "#22261f", 1); T.mettre(np.abs(q - 2.5) - 0.10, "#6b5120", 1); T.texte("STOP", T.w / 2, T.h_ * 0.70, 0.62, "#22261f")
        with o.place(0, 13.4, 0): o.cylindre((0, 0, 0), (0, 0, 1), [(2.9, 1.0), (2.9, -1.0)], 8, la, haut=(ordres), bas=la, D=6); o.barre((0, 0, 1.35), (1.9, 3.5, 1.35), 0.55, 0.35, la, "ahrb", haut=(0, 0, 1), D=4); o.boite((1.3, 3.1, 1.0), (2.7, 4.4, 1.8), avec(plastique, "#17191a", 652, 0.3), "agdhb", D=4, rond=0.3)
    o.solide((0.6, 0, 0.6, 31.4, 10.8, 10.6), (0.6, 10.8, 0.6, 31.4, 14.8, 6.0), (10.0, 1.6, 11.0, 22.0, 15.0, 14.0), (25.4, 0, 11.6, 30.0, 16.0, 15.0))


# ------------------------------------------------------------------------------------------------ couchettes
@meuble("couchette_marin", (2, 2, 1), matiere="bois", noms=("Couchettes de marin", "Sailor's Bunks", "Матросские койки"))
def couchette_marin(o):
    m = avec(tole, "#a3aaa4", 661, 0.6, nu="#77807b", sale=0.14); b, bt = acajou(9), acajou(10, "t"); X0, X1 = 0.4, 31.6; Z1 = 14.6
    def pan(T): bt(T); T.ombre_bord(0.10, 0.5); T.mettre(np.abs(T.rect(1.2, 1.4, T.w - 1.2, T.h_ - 1.4, 0.2)) - 0.10, "#3a1f10", 0.7, haut=-0.08, rond=0.06)
    o.boite((X0, 0, 0.4), (X0 + 1.0, 30.6, Z1), bt, "agh", D=3, g=(pan, {"D": 3}), d=(pan, {"D": 3})); o.boite((X1 - 1.0, 0, 0.4), (X1, 30.6, Z1), bt, "agh", D=3, g=(pan, {"D": 3}), d=(pan, {"D": 3}))
    xa, xb = X0 + 1.0, X1 - 1.0
    def tirs(T):
        b(T); w = T.w / 2
        for i in (0, 1): d = T.rect(i * w + 0.5, 0.5, (i + 1) * w - 0.5, T.h_ - 0.4, 0.1); rainure(T, d, 0.18); T.h += 0.08 * T.m(d); x = (i + 0.5) * w; T.mettre(T.rect(x - 1.5, T.h_ * 0.35, x + 1.5, T.h_ * 0.55, 0.3), LAIT, 1, haut=0.15, rond=0.15, brillant=0.5)
    o.boite((xa, 0.6, 0.4), (xb, 5.0, 13.8), b, "", a=(tirs, {"D": 4.5})); o.boite((xa, 0, 1.0), (xb, 0.6, 12.8), avec(bois, "#3d2314", "#2a170c", 663), "a", D=2)
    def cloison(T): m(T); T.mettre(np.abs((T.s % 4.9) - 2.45) * -1 + 2.38, "#5d6661", 0.7, haut=-0.08, rond=0.05); [T.vis(x, y, 0.16, "#6d7671") for x in np.arange(1.2, T.w, 4.9) for y in (1.0, T.h_ / 2, T.h_ - 1.0)]
    def fond(T):
        cloison(T); T.ombre_bord(0.15, 1.2)
        for x, y, w, h, g in ((20.4, 3.2, 3.4, 4.4, 0), (24.6, 4.2, 2.8, 2.2, 1)): T.mettre(T.rect(x, y, x + w, y + h), "#d8d2bd", 1, haut=0.03); T.mettre(T.rect(x + 0.25, y + 0.25, x + w - 0.25, y + h - (1.0 if g == 0 else 0.25)), ("#7f98a4", "#8d7f62")[g], 0.95); T.mettre(np.maximum(T.rect(x + 0.25, y + 0.25, x + w - 0.25, y + h * 0.7), y + h * 0.45 - T.t), "#4d6470", 0.7)
    o.plan([(xa, 30.6, 0.5), (xb, 30.6, 0.5), (xb, 5.0, 0.5), (xa, 5.0, 0.5)], fond, D=3); o.plan([(X1, 30.6, 0.4), (X0, 30.6, 0.4), (X0, 0, 0.4), (X1, 0, 0.4)], cloison, D=1.4)
    for y in (5.0, 17.8): o.boite((xa, y, 13.4), (xb, y + 2.6, 14.2), b, "arh", D=3.4, cle="planche")
    o.boite((xa, 17.0, 0.6), (xb, 17.8, 14.2), b, "ab", D=3)
    toile = drap("#b9b29c", 62, 0.2)
    # couchette du bas : couverture bleue au carré, oreiller
    lai = lambda c, g: lambda T: (tissu(T, c, g, 0.06, 0.10, 0.1), T.mettre(np.abs(T.s - T.w * 0.12) - 0.35, "#b9b29c", 0.7) if T.w > 12 else None)
    o.boite((xa, 5.0, 0.6), (xb, 7.2, 13.4), toile, "h", D=2.4)
    with o.place(0, 0, 0): o.coussin((8.4, 7.0, 0.8), (xb - 0.2, 8.6, 13.3), lai("#34495f", 664), 0.8, "ag", D=3)
    from salon import oreiller
    oreiller(o, 4.8, 7.1, 7.2, 90, 9.0, 5.2, g=1)
    # couchette du haut : défaite, couverture grise qui pend
    o.boite((xa, 17.8, 0.6), (xb, 20.0, 13.4), toile, "h", D=2.4); oreiller(o, 27.4, 19.9, 6.4, 74, 8.6, 5.0, g=2)
    gr = lai("#6d6a62", 666)
    with o.place(13.2, 19.8, 6.8, ry=7): o.coussin((-5.6, 0, -4.8), (5.2, 1.7, 4.4), drap("#75726a", 64, 0.7), 1.3, "agdr", D=3)
    def pend(T): gr(T); y = T.h_ - 0.3 - 1.6 * bruit3(P3(T.s * 0.3, 0 * T.t, 2.0), 1, 12, 2); T.a = np.minimum(T.a, T.m(T.t - y)); T.c *= (0.90 + 0.14 * np.sin(T.s * 1.5))[..., None]
    for q, p in (([(8.6, 21.4, 9.0), (17.4, 21.4, 9.4), (17.8, 20.5, 14.35), (8.2, 20.5, 14.35)], gr), ([(8.2, 20.5, 14.35), (17.8, 20.5, 14.35), (17.2, 11.6, 14.6), (8.8, 11.6, 14.6)], pend)): f = o.plan(q, p, D=3.6, double=True); f.exact = np.array(q, float)
    # rideau à demi tiré devant la couchette du bas
    la = laiton_(5); o.barre((xa, 16.2, 13.9), (xb, 16.2, 13.9), 0.35, 0.35, la, "ahb", D=2.6)
    ri = lambda T: (tissu(T, "#7d3029", 668, 0.05, 0.05, 0.1), T.mettre(np.abs(T.t - 0.5) - 0.3, "#5a211c", 0.9))
    P_ = [(21.4, 13.5), (22.8, 14.5), (24.2, 13.4), (25.6, 14.5), (27.0, 13.4), (28.6, 14.5), (30.4, 13.6)]
    for i, ((x0, z0), (x1, z1)) in enumerate(zip(P_[:-1], P_[1:])): o.plan([(x0, 16.4, z0), (x1, 16.4, z1), (x1, 7.6, z1), (x0, 7.6, z0)], ri, D=3, double=True, cle=("rideau", i % 2))
    # échelle
    for x in (3.0, 6.6): o.barre((x, 0.4, 15.4), (x, 22.0, 14.7), 0.6, 0.7, m, "ahr" + "b", haut=(1, 0, 0), D=3, cle="ech")
    for y in (4.0, 8.0, 12.0, 16.0): z = 15.4 - 0.7 * (y - 0.4) / 21.6; o.barre((3.3, y, z), (6.3, y, z), 0.5, 0.5, m, "ahb", D=3, cle="barreau")
    o.solide((0.4, 0, 0.4, 31.6, 8.4, 14.4), (0.4, 17.0, 0.4, 31.6, 20.6, 14.4), (0.4, 8.4, 0.4, 1.6, 30.6, 14.6), (30.4, 8.4, 0.4, 31.6, 30.6, 14.6))


# ------------------------------------------------------------------------------------------------ treuil de pont
@meuble("treuil_pont", (2, 1, 1), matiere="metal", noms=("Treuil de pont", "Deck Winch", "Палубная лебёдка"))
def treuil_pont(o):
    V_ = "#3f6a52"; m = avec(tole, V_, 681, 1.0, nu="#8a6b4e", sale=0.18, brille=0.15); fe = avec(tole, "#4d5356", 682, 0.9, nu="#a0a4a5", sale=0.2, brille=0.2); ja = "#c39d30"
    for z in (2.0, 12.6): o.boite((0.6, 0, z), (31.4, 1.8, z + 1.8), fe, "agdhr", D=2.6, cle="patin")
    o.boite((1.6, 0.9, 3.8), (30.4, 1.5, 12.6), fe, "h", D=2.2)
    def joue(T): m(T); contour(T, 0.4, 0.12, 0.5); q = np.hypot(T.s - T.w / 2, T.t - 5.2); T.mettre(q - 1.9, "#4d5356", 1, haut=0.25, rond=0.2); T.mettre(q - 1.0, "#a9aeb0", 1, haut=0.2, rond=0.2, brillant=0.5); [T.vis(T.w / 2 + 1.45 * math.cos(a), 5.2 + 1.45 * math.sin(a), 0.2, "#b9bdbe") for a in np.arange(0.4, 6.4, 1.047)]
    for x in (4.2, 20.0):                                                                                  # flasques du bâti
        q = [(x, 13.0, 5.4), (x, 13.0, 11.0), (x, 1.5, 13.4), (x, 1.5, 3.0)]; q2 = [(x + 1.2, *p[1:]) for p in q]; o.plan(q, joue, D=3.6, cle="joue"); o.plan([q2[1], q2[0], q2[3], q2[2]], joue, D=3.6, cle="joue2")
        for i, j in ((0, 1), (1, 2), (3, 0)): o.plan([q[i], q2[i], q2[j], q[j]] if (i, j) != (3, 0) else [q2[0], q[0], q[3], q2[3]], m, D=3)
    CY, CZ = 7.8, 8.2
    def cable_(T):
        T.fond("#575b5d"); k = T.t / 0.62; T.c *= (0.62 + 0.62 * np.abs(np.sin(math.pi * k)))[..., None]; T.h += 0.25 * np.abs(np.sin(math.pi * k)); T.c *= (0.90 + 0.20 * (np.sin((T.s * 7 + T.t * 9)) > 0))[..., None]; T.c = mel(T.c, hexa("#7a5236"), 0.35 * lisse(0.55, 0.8, bruit3(T.P, 0.5, 684, 3)))
    o.cylindre((0, CY, CZ), (1, 0, 0), [(3.5, 18.6), (3.5, 6.8)], 9, cable_, D=4.4, ao=0.2)
    def bride(T): fe(T); q = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); T.mettre(np.abs(q - 4.5) - 0.12, "#23282a", 0.8); [T.mettre(T.disque(T.w / 2 + 3.9 * math.cos(a), T.h_ / 2 + 3.9 * math.sin(a), 0.42), "#1c2022", 1, haut=-0.1, rond=0.1) for a in np.arange(0, 6.2, 0.785)]
    for x in (6.0, 18.6): o.cylindre((x, CY, CZ), (1, 0, 0), [(5.0, 0.8), (5.0, 0)], 9, avec(tole, ja, 685, 1.0, nu="#6d6250", sale=0.2), haut=bride, bas=bride, D=3.4, cle="flasque")
    def mot(T): m(T); T.mettre(np.where((T.t > 1.0) & (T.t < T.h_ - 1.0), np.abs((T.t / 0.72) % 1 - 0.5) - 0.22, 1), "#223a2d", 0.95, haut=-0.2, rond=0.1)
    def bout(T): m(T); q = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); T.mettre(q - 2.1, "#1e2a24", 1); [T.mettre(np.where(q < 2.1, np.abs(q - k) - 0.12, 1), "#5d7a69", 1) for k in (0.6, 1.2, 1.8)]
    o.cylindre((22.6, 6.6, CZ), (1, 0, 0), [(3.0, 8.0), (3.0, 0)], 8, mot, haut=bout, D=4)
    def boitier(T): m(T); contour(T, 0.3, 0.10, 0.5); T.mettre(T.rect(0.8, 0.8, T.w - 0.8, 2.2, 0.1), "#d3cdb6", 1); lignes(T, 1.0, 1.0, T.w - 1.0, 2.1, 0.45, "#2f3435", ep=0.15, g=5)
    o.boite((24.0, 9.2, 5.8), (28.6, 12.2, 10.6), m, "gdhr", a=(boitier, {"D": 5}), D=3.4); o.boite((21.2, 1.5, 5.6), (30.0, 3.8, 10.8), fe, "agdr", D=2.6); o.boite((21.2, 5.6, 7.2), (22.6, 9.0, 9.2), fe, "ahr", D=3)
    # poupée d'amarrage, frein, crochet
    o.cylindre((0.8, CY, CZ), (1, 0, 0), [(1.6, 3.4), (2.5, 0)], 7, fe, bas=(bride), D=3.4, cle="poupee")
    o.barre((13.4, 1.6, 13.2), (14.6, 14.6, 14.8), 0.6, 0.6, fe, "ahrb", haut=(1, 0, 0), D=3); o.boite((14.1, 13.4, 14.2), (15.3, 15.9, 15.4), avec(plastique, "#8a2f2a", 687, 0.25), "agdhr", D=4, rond=0.3)
    def brin(T):
        vide(T); cable(T, [(1.6, 0.2), (1.5, 2.4), (1.7, 4.4)], 0.62, "#8a8f91"); pose(T, np.abs(T.disque(1.7, 4.9, 0.5)) - 0.18, "#a9aeb0"); x, y = T.s - 1.7, T.t - 6.5; pose(T, np.where((x < 0.55) | (y > -0.1), np.abs(np.hypot(x, y) - 0.95) - 0.32, 9), ja, haut=0.15, rond=0.15); pose(T, T.rect(1.45, 5.2, 1.95, 5.8), ja)
    o.plan([(10.4, 9.6, 11.75), (13.8, 9.6, 11.75), (13.8, 1.8, 12.4), (10.4, 1.8, 12.4)], brin, D=7, double=True)
    o.solide((0.6, 0, 2.0, 31.4, 1.8, 14.4), (4.2, 1.8, 3.4, 21.2, 13.0, 13.2), (21.2, 1.8, 5.0, 30.8, 12.2, 11.4), (0.8, 5.2, 5.6, 4.2, 10.4, 10.8))
