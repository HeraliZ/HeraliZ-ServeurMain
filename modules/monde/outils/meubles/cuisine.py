"""Cuisine : éléments bas et hauts qui s'alignent bord à bord, évier, cuisinière, hotte, réfrigérateurs, table et chaises."""
from atelier_meubles import *
from matieres import *

CREME, SOMBRE = "#cdc7b7", "#2a2a28"
CHENE = ("#a18763", "#786044")


def laque(T, coul=CREME, g=1, use=0.35):
    """Bois peint crème, arêtes un peu passées."""
    T.fond(coul); voile(T, 0.07, g, 0.2); T.grain(0.02, 5, g + 1, 2); T.crasse(0.10, g + 2, 0.4, 0.7, (0.36, 0.30, 0.20)); T.usure("#9c8a6c", 0.55, 0.16 * use, g + 3, 1.4); T.b += 0.10


def facade(T, coul=CREME, g=1):
    """Porte à cadre : panneau en retrait."""
    laque(T, coul, g); m = 1.15; d = T.rect(m, m, T.w - m, T.h_ - m, 0.05); T.h -= 0.16 * lisse(0.12, -0.12, d); T.mettre(np.abs(d) - 0.05, "#5d5546", 0.45); T.c *= np.where(d < 0, 0.965, 1.0)[..., None]


def travail(T, g=2):
    """Plan de travail en chêne lamellé."""
    bois(T, *CHENE, g=g, planches=2.45, contraste=0.55, use=0.2); T.b += 0.08; T.mettre(np.minimum(T.s, T.w - T.s) - 0.05, "#3a2817", 0.6)


def poignee_barre(o, x, y, z, l=2.6, debout=True, coul="#26282b"):
    with o.place(x, y, z):
        with o.piece("pb%d%d" % (debout, round(l * 10))):
            m = avec(plastique, coul, 4, 0.35); a = (0.16, l / 2) if debout else (l / 2, 0.16); o.boite((-a[0], -a[1], 0), (a[0], a[1], 0.5), m, "agdh", D=5, rond=0.08)


def caisse_basse(o, portes=True, plan=travail, nom=""):
    """Caisson de 16 x 14,5 x 15 : plinthe rentrée, corps, plan de travail débordant."""
    c = avec(laque, CREME, 5); s = lambda T: (T.fond(SOMBRE), T.grain(0.05, 4, 3)); dv = {"a": (s, {"D": 1.5, "ao": 0.3})} if portes else {}
    o.boite((0, 0, 0), (16, 1.6, 12.6), s, "agdr", D=2.5, cle="plinthe"); o.boite((0, 1.6, 0), (16, 13.3, 13.6), c, "gdr", r=(c, {"D": 1.5}), D=3, cle="corps", **dv)
    ch = lambda T: (bois(T, *CHENE, g=4, contraste=0.5, use=0.4))
    o.boite((0, 13.3, 0), (16, 14.5, 15), ch, "agdr", h=(plan, {"D": 5, "cle": ("plan", nom)}), D=5, cle="plan"); o.boite((0, 13.28, 13.6), (16, 13.3, 15), ch, "b", D=2, cle="dessousplan")
    if portes:
        for x, q in ((0.12, 0), (8.06, 1)): porte(o, x, 1.8, 13.6, 7.82, 11.3, q)


def porte(o, x, y, z, w, h, q=0, poi=True, bas=False):
    """Porte d'élément ; q : 0 poignée à droite, 1 à gauche."""
    with o.place(x, y, z):
        with o.piece("porte%d_%d" % (round(w * 10), round(h * 10))): o.boite((0, 0, 0), (w, h, 0.6), avec(laque, CREME, 7), "agdh" + ("b" if bas else ""), a=(facade, {"D": 5}), D=4)
    if poi: poignee_barre(o, x + (w - 0.75 if q == 0 else 0.75), y + (h - 2.3 if not bas else 2.3), z + 0.6)


@meuble("cuisine_meuble_bas", (1, 1, 1), matiere="bois", noms=("Meuble bas de cuisine", "Kitchen Base Cabinet", "Нижний кухонный шкаф"))
def cuisine_meuble_bas(o):
    caisse_basse(o); o.solide((0, 0, 0, 16, 14.5, 14.8))


@meuble("cuisine_evier", (1, 1, 1), matiere="bois", noms=("Évier de cuisine", "Kitchen Sink", "Кухонная мойка"))
def cuisine_evier(o):
    X0, Z0, X1, Z1 = 2.6, 3.4, 13.4, 12.2
    def plan(T): travail(T); d = T.rect(X0, Z0, X1, Z1, 0.5); T.mettre(np.abs(d) - 0.42, "#a9adb0", 1, haut=0.08, rond=0.15, brillant=0.5); T.a = np.minimum(T.a, 1 - T.m(d + 0.05, 0.1))
    caisse_basse(o, True, plan, "evier"); ac = lambda T: (acier(T, "#a2a6a9", 3, "s", 0.45), T.ombre_bord(0.10, 0.6)); y0, y1 = 10.6, 14.42
    def fond_(T):
        acier(T, "#9ea2a5", 4, "s", 0.45); T.mettre(T.disque(T.w / 2, T.h_ * 0.42, 1.0), "#7a7e81", 1, haut=-0.08, rond=0.1); T.mettre(T.disque(T.w / 2, T.h_ * 0.42, 0.62), "#141516", 1); T.c = mel(T.c, hexa("#7f6f4c"), 0.35 * lisse(0.45, 0.85, bruit3(T.P, 0.5, 6, 3)))
    o.plan([(X0, y0, Z0), (X1, y0, Z0), (X1, y0, Z1), (X0, y0, Z1)], fond_, D=4)
    for q in ([(X0, y1, Z0), (X1, y1, Z0), (X1, y0, Z0), (X0, y0, Z0)], [(X1, y1, Z1), (X0, y1, Z1), (X0, y0, Z1), (X1, y0, Z1)], [(X0, y1, Z1), (X0, y1, Z0), (X0, y0, Z0), (X0, y0, Z1)], [(X1, y1, Z0), (X1, y1, Z1), (X1, y0, Z1), (X1, y0, Z0)]): o.plan(q, ac, D=4)
    r = avec(acier, "#b9bdc0", 5, "t", 0.6)
    o.boite((7.4, 14.5, 1.2), (8.6, 15.1, 2.4), r, "agdh", D=5); o.boite((7.7, 15.1, 1.5), (8.3, 18.6, 2.1), r, "agdr", D=5); o.boite((7.7, 18.6, 1.5), (8.3, 19.2, 6.6), r, "agdhb", D=5); o.boite((7.75, 17.9, 6.0), (8.25, 18.6, 6.55), r, "agdb", D=5)
    o.barre((8.3, 15.7, 1.8), (10.0, 16.3, 1.8), 0.35, 0.3, r, "ahr", D=5)
    def torchon(T): tissu(T, "#b9b4a4", 8, 0.05, 0.05); [T.mettre(np.abs(T.t - y) - 0.16, "#7d2f2b", 0.85) for y in (0.8, 1.4, T.h_ - 0.9)]
    with o.place(12.0, 0, 14.72): o.boite((-1.5, 8.6, -0.3), (1.5, 14.62, 0.42), torchon, "agdh", D=5)
    o.solide((0, 0, 0, 16, 14.5, 14.8))


def fonte(T): T.fond("#1b1c1e"); T.grain(0.10, 5, 7, 2); T.b += 0.08


@meuble("cuisine_plaques", (1, 1, 1), matiere="metal", noms=("Cuisinière", "Kitchen Stove", "Кухонная плита"))
def cuisine_plaques(o):
    b = avec(tole, "#d2d0c8", 9, 0.35, "#8a8a86", 0.14, 0.25)
    def feux(T):
        T.fond("#2a2b2d"); T.grain(0.05, 5, 3); T.b += 0.3; e = np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)); T.mettre(e - 0.35, "#c9c7bf", 1, haut=0.06, rond=0.1)
        for x, y, r_ in ((4.4, 4.3, 1.5), (11.6, 4.3, 1.15), (4.4, 10.2, 1.15), (11.6, 10.2, 1.7)): T.mettre(T.disque(x, y, r_ + 0.5), "#3d3f42", 1, haut=0.04, rond=0.2); T.mettre(T.disque(x, y, r_), "#17181a", 1, haut=0.08, rond=0.1); T.mettre(np.abs(T.disque(x, y, r_ * 0.75)) - 0.07, "#5f6164", 0.8)
        T.c = mel(T.c, hexa("#5b3d22"), 0.35 * lisse(0.55, 0.9, bruit3(T.P, 0.6, 5, 3)))
    def dev(T):
        b(T)
        for i, x in enumerate((2.2, 4.9, 8.0, 11.1, 13.8)): T.mettre(T.disque(x, 1.45, 0.82), "#1c1d1f", 1, haut=0.12, rond=0.25, brillant=0.4); T.mettre(T.trait(x, 1.45, x + (0.1, -0.35, 0.0, 0.4, 0.0)[i], 0.85, 0.16), "#d9d7cf", 0.95)
        d = T.rect(0.6, 3.1, T.w - 0.6, 11.9, 0.2); rainure(T, d, 0.14); f = T.rect(2.4, 5.6, T.w - 2.4, 10.6, 0.4); T.mettre(f, "#101112", 1, haut=-0.06, rond=0.08, brillant=0.6); T.c = mel(T.c, hexa("#5e6468"), 0.35 * T.m(f) * lisse(0.6, 0.62, (T.s + T.t) / 16 % 1) * lisse(0.85, 0.83, (T.s + T.t) / 16 % 1)); T.c = mel(T.c, hexa("#4a2f18"), 0.4 * T.m(f) * lisse(0.5, 0.9, bruit3(T.P, 0.7, 8, 2)))
        rainure(T, T.rect(0.6, 12.2, T.w - 0.6, T.h_ - 0.4, 0.2), 0.14)
    o.boite((0.3, 0.8, 0.4), (15.7, 14.6, 14.4), b, "agdr", a=(dev, {"D": 5}), h=(feux, {"D": 5}), r=(b, {"D": 1.5}), D=3.2); o.boite((0.9, 0, 1), (15.1, 0.8, 13.6), avec(uni("#1d1d1c")), "agd", D=2)
    a = avec(acier, "#aeb2b5", 5, "s", 0.6); o.boite((2.2, 10.0, 14.4), (13.8, 10.6, 15.3), a, "ahb", D=4)
    def grille(T):
        vide(T); x, y = T.s - T.w / 2, np.abs(T.t - T.h_ / 2) - T.h_ / 4; d = np.minimum(np.abs(T.rect(0.2, 0.2, T.w - 0.2, T.h_ - 0.2, 0.3)), np.abs(T.t - T.h_ / 2)); r_ = np.hypot(x, y); d = np.minimum(d, np.where(r_ > 0.9, np.minimum(np.abs(x), np.abs(y)), 9)); k = T.m(d - 0.17, 0.1); T.c = mel(T.c, hexa("#2b2c2e"), k); T.a = np.maximum(T.a, k); T.h += 0.1 * k
    for x in (1.2, 8.3): o.boite((x, 14.7, 1.2), (x + 6.5, 15.35, 13.4), fonte, "ar", h=(grille, {"D": 5, "ao": 0.2, "cle": ("grille",)}), D=4, cle="gr")
    al = avec(acier, "#8f9396", 7, "s", 0.5)
    def int_(T): acier(T, "#75797c", 8, "s", 0.3); T.mettre(T.disque(T.w / 2, T.h_ / 2, T.w * 0.40), "#4b2a17", 0.9); T.grain(0.10, 2, 4)
    with o.place(4.5, 15.35, 9.6): o.cylindre((0, 0, 0), (0, 1, 0), [(2.4, 2.6), (2.3, 0)], 8, al, haut=int_, D=4); o.barre((2.2, 2.2, 0.6), (6.4, 2.7, 2.2), 0.6, 0.35, avec(plastique, "#1b1c1e", 3), "ahrd", D=4)
    o.solide((0.3, 0, 0.4, 15.7, 15.4, 14.6))


@meuble("cuisine_meuble_haut", (1, 1, 1), matiere="bois", traversable=True, sol=False, noms=("Placard mural de cuisine", "Kitchen Wall Cabinet", "Навесной кухонный шкаф"))
def cuisine_meuble_haut(o):
    c = avec(laque, CREME, 5); o.boite((0, 3.4, 0), (16, 16, 6.6), c, "gdbh", h=(c, {"D": 1.5}), b=(c, {"D": 2.5}), D=3, cle="corpsh")
    for x, q in ((0.12, 0), (8.06, 1)): porte(o, x, 3.5, 6.6, 7.82, 12.3, q, bas=True)
    o.solide((0, 3.4, 0, 16, 16, 7.2))


@meuble("cuisine_hotte", (1, 1, 1), matiere="metal", traversable=True, sol=False, noms=("Hotte de cuisine", "Range Hood", "Кухонная вытяжка"))
def cuisine_hotte(o):
    a = lambda T: (acier(T, "#a4a8ab", 6, "s", 0.45), T.crasse(0.18, 7, 0.5, 0.8, (0.35, 0.27, 0.14))); at = lambda T: (acier(T, "#a4a8ab", 6, "t", 0.45), T.ombre_bord(0.10, 0.5))
    def filtre(T):
        acier(T, "#6f7376", 8, "s", 0.2)
        for x0 in (0.9, 8.3): d = T.rect(x0, 1.0, x0 + 6.8, T.h_ - 1.0, 0.1); T.mettre(np.maximum(d, np.abs((T.s * 1.4) % 1 - 0.5) - 0.24), "#2c2d2e", 0.95); contour_ = np.abs(d) - 0.10; T.mettre(contour_, "#b7bbbd", 0.8)
        T.c = mel(T.c, hexa("#5a4220"), 0.30 * bruit3(T.P, 0.6, 9, 3))
    o.boite((0, 4.6, 0), (16, 6.2, 9.4), a, "agd", b=(filtre, {"D": 4}), D=4)
    def lvr(T): a(T); [T.mettre(T.rect(T.w / 2 - 2.4 + 1.25 * k, 0.5, T.w / 2 - 1.6 + 1.25 * k, 1.1, 0.05), "#191a1c", 1, haut=0.05, rond=0.05) for k in range(4)]
    o.faces[-4].peindre = lvr
    o.plan([(5.2, 11.4, 5.4), (10.8, 11.4, 5.4), (16, 6.2, 9.4), (0, 6.2, 9.4)], a, D=4); o.plan([(5.2, 11.4, 0), (5.2, 11.4, 5.4), (0, 6.2, 9.4), (0, 6.2, 0)], a, D=3); o.plan([(10.8, 11.4, 5.4), (10.8, 11.4, 0), (16, 6.2, 0), (16, 6.2, 9.4)], a, D=3)
    o.boite((5.2, 11.4, 0), (10.8, 16, 5.4), at, "agd", D=4); o.solide((0, 4.6, 0, 16, 7.5, 9.4), (4, 7.5, 0, 12, 16, 6))


@meuble("cuisine_meuble_casse", (1, 1, 1), matiere="bois", noms=("Meuble de cuisine cassé", "Broken Kitchen Cabinet", "Сломанный кухонный шкаф"))
def cuisine_meuble_casse(o):
    def plan(T): travail(T, 2); [T.mettre(T.poly([(a, T.h_ + 0.5), (a + 0.4, T.h_ - b), (a + 1.9, T.h_ - b * 0.6), (a + 2.5, T.h_ + 0.5)]), "#4d3824", 1, haut=-0.1) for a, b in ((3.0, 0.9), (11.4, 0.6))]; T.mettre(np.abs(T.disque(10.4, 6.2, 1.5)) - 0.12, "#4a3018", 0.5)
    caisse_basse(o, False, plan, "casse"); d_ = lambda k: (lambda T: (T.fond("#a39b85"), T.grain(0.04, 3, 6), T.crasse(0.25, 5, 0.5, 0.5), setattr(T, "c", T.c * k)))
    x0, x1, y0, y1, z0, z1 = 0.6, 15.4, 2.1, 13.3, 0.5, 13.6
    o.plan([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], d_(0.62), D=2.5)                                                            # dedans : fond, joues, plancher, tablette
    o.plan([(x0, y1, z1), (x0, y1, z0), (x0, y0, z0), (x0, y0, z1)], d_(0.72), D=2.5); o.plan([(x1, y1, z0), (x1, y1, z1), (x1, y0, z1), (x1, y0, z0)], d_(0.72), D=2.5); o.plan([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], d_(0.85), D=2.5)
    c = avec(laque, CREME, 5)
    for a, b in (((0, 1.6, z1 - 0.02), (0.6, 13.3, z1)), ((15.4, 1.6, z1 - 0.02), (16, 13.3, z1)), ((0.6, 1.6, z1 - 0.02), (15.4, 2.1, z1)), ((0.6, 9.4, z1 - 0.02), (15.4, 9.9, z1)), ((7.75, 9.9, z1 - 0.02), (8.25, 13.3, z1))): o.boite(a, b, c, "a", D=4)
    o.boite((x0, 5.6, z0), (x1, 6.0, 11.0), c, "a", h=(d_(0.9), {"D": 2.5}), D=3)
    # tiroir de gauche sorti, de travers ; celui de droite en place
    def tf(T): laque(T, CREME, 8); contour(T, 0.45, 0.08, 0.35)
    def dedans(T):
        T.fond("#5f5846"); T.grain(0.05, 3, 4); T.ombre_bord(0.45, 0.6)
        for a, k in (((1.0, 1.0, 1.4, 5.4), "#b9bdc0"), ((2.2, 0.8, 2.0, 5.0), "#a6aaad"), ((4.0, 1.6, 5.6, 4.6), "#7a5534"), ((5.2, 0.9, 4.6, 3.0), "#b9bdc0")): T.mettre(T.trait(*a) - 0.13, k, 1, haut=0.05, rond=0.08)
    with o.place(4.2, 9.95, 13.7, ry=-7, rx=5, rz=0, pivot=(0, 0, -4)): o.boite((-3.55, 0, -4), (3.55, 3.1, 4.6), c, "agdb", a=(tf, {"D": 5}), D=3); o.boite((-3.2, 0, -3.8), (3.2, 2.2, 4.2), c, "", h=(dedans, {"D": 4.5})); poignee_barre(o, 0, 1.6, 4.6, 2.6, False)
    with o.place(8.35, 9.95, 13.6): o.boite((0, 0, 0), (7.4, 3.2, 0.6), c, "agh", a=(tf, {"D": 5, "cle": ("tirc",)}), D=4); poignee_barre(o, 3.7, 1.6, 0.6, 2.6, False)
    with o.place(15.6, 1.9, 13.7, rz=-13, ry=16, pivot=(0, 0, 0)):                                                                                # porte qui pend par la charnière du bas
        with o.place(-7.4, 0, 0): porte(o, 0, 0, 0, 7.4, 7.4, 1, False)
    with o.place(5.4, 0, 16.6, rx=-79, ry=24, sol=0): o.boite((-3.7, 0, -0.3), (3.7, 7.4, 0.3), c, "agdhr", a=(facade, {"D": 5}), r=(c, {"D": 3}), D=4)     # porte arrachée, au sol
    m = lambda T: (acier(T, "#9a9ea1", 3, "s", 0.4), T.ombre_bord(0.1, 0.3))
    with o.place(5.0, 6.0, 7.0): o.cylindre((0, 0, 0), (0, 1, 0), [(2.2, 2.0), (2.1, 0)], 7, m, haut=avec(uni("#2c2a27")), D=4)
    with o.place(11.4, 2.1, 9.0, rx=88, rz=0, ry=30, sol=2.1): o.cylindre((0, 0, 0), (0, 1, 0), [(1.2, 3.0), (1.2, 0)], 7, lambda T: (T.fond("#a6382e"), T.mettre(np.abs(T.t - T.h_ / 2) - 0.6, "#e2d9bf", 0.95), T.ombre_bord(0.15, 0.2)), haut=m, bas=m, D=5)
    o.solide((0, 0, 0, 16, 14.5, 14.8))


# ------------------------------------------------------------------------------------------------ réfrigérateurs
BLANC = "#d8d8d2"


def email(T, coul=BLANC, g=1, use=0.3): tole(T, coul, g, use, "#8c8b85", 0.10, 0.30)


def photo(T, x, y, w, h, coul, g=1):
    T.mettre(T.rect(x - 0.08, y - 0.02, x + w + 0.1, y + h + 0.14), "#000000", 0.25); T.mettre(T.rect(x, y, x + w, y + h), "#ece8db", 1)
    if coul: T.mettre(T.rect(x + 0.18, y + 0.18, x + w - 0.18, y + h - 0.5), coul, 1); T.mettre(T.disque(x + w * 0.4, y + h * 0.42, w * 0.16), "#c9a184", 0.9); T.mettre(T.rect(x + w * 0.22, y + h * 0.54, x + w * 0.6, y + h - 0.5), "#3d4c66", 0.9)
    else: lignes(T, x + 0.25, y + 0.3, x + w - 0.25, y + h - 0.2, 0.42, "#4c5a7a", ep=0.12, g=g)


def poignee_frigo(o, x, y, z, l):
    m = avec(acier, "#b4b8bb", 6, "t", 0.6)
    with o.piece("pf%d" % round(l * 10)):
        with o.place(x, y, z): o.boite((-0.3, 0, 0), (0.3, l, 1.0), m, "agdhb", D=5, rond=0.15)


@meuble("refrigerateur", (1, 2, 1), matiere="metal", noms=("Réfrigérateur", "Refrigerator", "Холодильник"))
def refrigerateur(o):
    e = avec(email, BLANC, 2); o.boite((1, 0.9, 0.3), (15, 29.4, 12.6), e, "gdhr", a=(avec(uni("#3a3a37")), {"D": 2, "ao": 0.4}), h=(lambda T: (email(T, BLANC, 3), poussiere(T, 0.3, 4)), {"D": 3}), r=(avec(tole, "#55575a", 6, 0), {"D": 1.5}), D=3); o.boite((1.4, 0, 0.8), (14.6, 0.9, 12.4), avec(uni("#232322")), "agd", D=2)
    def bas_(T):
        email(T, BLANC, 5); T.ombre_bord(0.08, 0.4); photo(T, 3.0, 2.0, 2.3, 2.9, "#6d8f9e"); photo(T, 6.2, 1.4, 3.1, 3.9, None, 4); photo(T, 3.6, 5.8, 2.6, 2.1, "#a8895b")
        for x, y, c in ((4.1, 2.0, "#b5302a"), (7.7, 1.5, "#2f63b5"), (4.9, 5.8, "#d0a52a"), (9.4, 8.0, "#3b8a48"), (2.3, 9.6, "#b5302a")): T.mettre(T.disque(x, y, 0.27), c, 1, haut=0.08, rond=0.15, brillant=0.4)
        T.mettre(T.trait(8.6, 13.4, 10.9, 15.6) - 0.04, "#a8a7a0", 0.7)
    def haut_(T): email(T, BLANC, 7); T.ombre_bord(0.08, 0.4); T.mettre(T.rect(T.w / 2 - 1.5, 1.1, T.w / 2 + 1.5, 1.7, 0.1), "#9ea2a5", 1, haut=0.05, rond=0.08)
    o.boite((1, 1.2, 12.8), (15, 19.6, 14.2), e, "agdhb", a=(bas_, {"D": 5}), D=4); o.boite((1, 19.9, 12.8), (15, 29.4, 14.2), e, "agdhb", a=(haut_, {"D": 4}), D=4)
    poignee_frigo(o, 13.6, 11.2, 14.2, 7.2); poignee_frigo(o, 13.6, 20.8, 14.2, 4.6); o.solide((1, 0, 0.3, 15, 29.4, 14.4))


@meuble("refrigerateur_ouvert", (1, 2, 1), matiere="metal", noms=("Réfrigérateur ouvert", "Open Refrigerator", "Открытый холодильник"))
def refrigerateur_ouvert(o):
    e = avec(email, BLANC, 2); Z = 9.8; o.boite((1, 0.9, 0.3), (15, 29.4, Z), e, "gdhr", h=(lambda T: (email(T, BLANC, 3), poussiere(T, 0.3, 4)), {"D": 3}), r=(avec(tole, "#55575a", 6, 0), {"D": 1.5}), D=3); o.boite((1.4, 0, 0.8), (14.6, 0.9, Z - 0.2), avec(uni("#232322")), "agd", D=2)
    y0, y1, x0, x1, z0 = 2.0, 18.8, 2.2, 13.8, 2.0
    for q in ((1, 0.9, 15, y0), (1, y1, 15, 19.9), (1, y0, x0, y1), (x1, y0, 15, y1)): o.boite((q[0], q[1], Z - 0.02), (q[2], q[3], Z), avec(email, "#c4c2b8", 9, 0), "a", D=3)
    def sale(k):
        def f(T): plastique(T, "#cbc8ba", 11, 0.25); T.c = mel(T.c, hexa("#6b6a3c"), 0.55 * lisse(0.45, 0.8, bruit3(T.P, 0.35, 12, 3) + 0.25 * (T.t / T.h_ - 0.5))); T.c = mel(T.c, hexa("#3d3a22"), 0.5 * lisse(0.62, 0.85, bruit3(T.P, 0.8, 14, 3))); T.c *= k
        return f
    o.plan([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], sale(0.80), D=3.5); o.plan([(x0, y1, Z), (x0, y1, z0), (x0, y0, z0), (x0, y0, Z)], sale(0.86), D=3); o.plan([(x1, y1, z0), (x1, y1, Z), (x1, y0, Z), (x1, y0, z0)], sale(0.86), D=3); o.plan([(x0, y0, z0), (x1, y0, z0), (x1, y0, Z), (x0, y0, Z)], sale(0.78), D=3)
    def clay(T): vide(T); d = np.minimum(np.abs(T.rect(0.12, 0.12, T.w - 0.12, T.h_ - 0.12)), np.where(T.t > 0, np.abs((T.s / 0.95) % 1 - 0.5) * 0.95, 9)) - 0.12; k = T.m(d, 0.2); T.c = mel(T.c, hexa("#a9a9a2"), k); T.a = np.maximum(T.a, k)
    for y, a in ((7.2, 0), (11.4, -7), (15.4, 0)):
        with o.place(8, y, 6.0, rz=a): o.plan([(-5.8, 0, -3.8), (5.8, 0, -3.8), (5.8, 0, 4.0), (-5.8, 0, 4.0)], clay, D=4.5, double=True, ao=0.0, cle=("clay",))
    br = lambda T: (plastique(T, "#e0dccb", 3, 0.2), T.mettre(np.abs(T.t - T.h_ * 0.55) - 0.6, "#2f63b5", 0.95), T.mettre(np.abs(T.t - T.h_ * 0.55) - 0.25, "#ece8db", 1))
    with o.place(5.0, 2.0, 6.4, ry=20): o.boite((-1.1, 0, -1.1), (1.1, 3.6, 1.1), br, "agdh", D=5)
    with o.place(9.6, 7.2, 6.6): o.cylindre((0, 0, 0), (0, 1, 0), [(1.5, 1.5), (1.5, 0)], 6, avec(verre, "#8a9a76"), haut=avec(uni("#8f8b56")), D=4)
    # portes : celle du bas grande ouverte, celle du haut fermée
    def balc(T):
        sale(0.95)(T)
        for y in (3.2, 8.4, 13.6): T.mettre(T.rect(1.0, y, T.w - 1.0, y + 2.4, 0.15), "#b4b1a3", 1, haut=0.22, rond=0.12); T.mettre(T.rect(1.0, y - 0.3, T.w - 1.0, y, 0.05), "#4c4a3a", 0.6)
    def dehors(T): email(T, BLANC, 5); photo(T, 5.0, 2.4, 3.1, 3.9, None, 6); T.mettre(T.disque(6.5, 2.5, 0.27), "#b5302a", 1, haut=0.08, rond=0.15)
    with o.place(1.0, 1.2, Z + 0.1, ry=-60): o.boite((0, 0, 0), (14, 18.4, 1.3), e, "agdhb", a=(dehors, {"D": 4}), r=(balc, {"D": 4}), D=3); poignee_frigo(o, 12.6, 10.0, 1.3, 7.2)
    o.boite((1, 19.9, Z + 0.1), (15, 29.4, Z + 1.5), e, "agdhb", a=(lambda T: (email(T, BLANC, 7), T.ombre_bord(0.08, 0.4), T.mettre(T.rect(T.w / 2 - 1.5, 1.1, T.w / 2 + 1.5, 1.7, 0.1), "#9ea2a5", 1, haut=0.05, rond=0.08)), {"D": 4}), D=4); poignee_frigo(o, 13.6, 20.8, Z + 1.5, 4.6)
    o.solide((1, 0, 0.3, 15, 29.4, 11.4), (1, 1, 11.4, 4.6, 19.6, 16))


# ------------------------------------------------------------------------------------------------ table et chaises
NOYER = ("#987553", "#694d36")


@meuble("table_cuisine", (2, 1, 1), matiere="bois", noms=("Table de cuisine", "Kitchen Table", "Кухонный стол"))
def table_cuisine(o):
    p = lambda T: bois(T, *NOYER, g=6, sens="t" if T.h_ > T.w else "s", contraste=0.6, use=0.5)
    def des(T): bois(T, *NOYER, g=5, planches=3.7, contraste=0.6, use=0.6); T.mettre(np.abs(T.disque(8.4, 5.0, 0.95)) - 0.09, "#3e2815", 0.45); T.mettre(np.abs(T.disque(23.0, 10.4, 0.9)) - 0.08, "#3e2815", 0.35)
    o.boite((0.4, 11.4, 0.6), (31.6, 12.5, 15.4), p, "agdhr", h=(des, {"D": 4}), D=4); o.boite((1.8, 9.6, 1.9), (30.2, 11.4, 14.1), p, "agdr", D=3)
    for x in (1.2, 28.8):
        for z in (1.4, 12.6): o.boite((x, 0, z), (x + 2.0, 11.4, z + 2.0), p, "agdr", D=3.5, cle="pied")
    def ass(T): vide(T); d = T.disque(T.w / 2, T.h_ / 2, T.w / 2 - 0.1); k = T.m(d, 0.1); T.c = mel(T.c, hexa("#d9d6cb"), k); T.a = np.maximum(T.a, k); T.mettre(np.abs(d + 0.35) - 0.10, "#39567a", 0.9); T.mettre(np.abs(d + 0.95) - 0.05, "#a9a598", 0.7, haut=-0.1, rond=0.1); T.b += 0.3
    with o.place(8.2, 12.62, 9.4, ry=20): o.plan([(-2.3, 0, -2.3), (2.3, 0, -2.3), (2.3, 0, 2.3), (-2.3, 0, 2.3)], ass, D=6, ao=0.2)
    with o.place(12.0, 12.5, 9.6, ry=6): o.boite((-0.22, 0, -2.0), (0.22, 0.14, 2.0), avec(acier, "#b6babd", 3, "t", 0.6), "ahgd", D=5)
    def jour(T): papier(T, "#cfcabb", 7, 0.2); T.mettre(T.rect(0.4, 0.35, T.w - 0.4, 1.1), "#2f3236", 0.9); T.mettre(T.rect(0.4, 1.6, T.w * 0.55, 3.6), "#7f8488", 0.9); lignes(T, T.w * 0.6, 1.6, T.w - 0.3, 3.7, 0.34, ep=0.12, g=2); lignes(T, 0.4, 3.9, T.w - 0.3, T.h_ - 0.3, 0.34, ep=0.12, g=3)
    with o.place(22.0, 12.5, 7.2, ry=-16): o.boite((-2.5, 0, -3.2), (2.5, 0.3, 3.2), avec(papier, "#bdb8a8"), "agdh", h=(jour, {"D": 6}), D=4)
    v = avec(verre, "#a7b9be")
    with o.place(16.4, 12.5, 5.6): o.cylindre((0, 0, 0), (0, 1, 0), [(0.85, 2.2), (0.7, 0)], 6, v, haut=avec(uni("#6f7f84")), D=5)
    o.solide((0.4, 11.2, 0.6, 31.6, 12.5, 15.4), (1.2, 0, 1.4, 3.2, 11.2, 14.6), (28.8, 0, 1.4, 30.8, 11.2, 14.6))


def chaise_b(o, dessous=False):
    """Chaise en bois à barreaux ; assise vers +z, centre au sol en (0, 0, 0)."""
    p = lambda T: bois(T, *NOYER, g=8, sens="t" if T.h_ > T.w else "s", contraste=0.6, use=0.6)
    def assise(T): bois(T, *NOYER, g=9, planches=2.8, contraste=0.6, use=0.5); T.h -= 0.12 * lisse(3.6, 0.6, np.hypot(T.s - T.w / 2, T.t - T.h_ / 2)); T.b += 0.08
    o.boite((-4.3, 7.4, -4.0), (4.3, 8.3, 4.4), p, "agdr" + ("b" if dessous else ""), h=(assise, {"D": 5}), D=4)
    for x in (-3.9, 2.9): o.boite((x, 0, 3.0), (x + 1.0, 7.4, 4.0), p, "agdr" + ("b" if dessous else ""), D=4, cle="pav")
    with o.place(0, 0, 0, rx=-5, pivot=(0, 7.4, -3.4)):
        for x in (-4.1, 3.1): o.boite((x, 0.1, -4.0), (x + 1.0, 17.2, -3.0), p, "agdhr", D=3.5, cle="par")
        for y, h in ((14.6, 1.9), (11.6, 1.2), (9.6, 0.9)): o.boite((-3.1, y, -3.75), (3.1, y + h, -3.25), p, "arhb", D=4)
    o.boite((-2.9, 3.4, 3.3), (2.9, 4.1, 3.8), p, "arh", D=4, cle="trav")
    for x in (-3.65, 3.15): o.boite((x, 2.6, -3.0), (x + 0.5, 3.3, 3.0), p, "gdh", D=4, cle="travc")


@meuble("chaise_bois", (1, 1, 1), matiere="bois", noms=("Chaise en bois", "Wooden Chair", "Деревянный стул"))
def chaise_bois(o):
    with o.place(8, 0, 7.8): chaise_b(o)
    o.solide((3.7, 0, 3.4, 12.3, 8.3, 12.2), (3.8, 8.3, 2.4, 12.2, 16, 5.0))


@meuble("chaise_bois_renversee", (1, 1, 1), matiere="bois", noms=("Chaise en bois renversée", "Overturned Wooden Chair", "Опрокинутый деревянный стул"))
def chaise_bois_renversee(o):
    with o.place(8.6, 0, 8.4, ry=-38):
        with o.place(8.2, 0, 0, rz=88, rx=0, sol=0): chaise_b(o, True)
    o.solide((1.6, 0, 2.4, 14.6, 8.6, 13.8))
