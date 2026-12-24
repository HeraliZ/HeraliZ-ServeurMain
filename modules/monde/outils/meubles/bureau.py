"""Bureaux, chaises, classeurs et leurs versions tombées."""
from atelier_meubles import *
from matieres import *

GRIS, ANTHRA, CLAIR = "#90959a", "#33373c", "#b9bcbd"
KAKI = "#747b68"


# ------------------------------------------------------------------------------------------------ petits objets, communs à la famille
def page(o, x, y, z, ry=0.0, genre=0, courbe=0.0, D=6.5, w=3.9, h=5.5, coul="#e8e5da", rx=0.0, rz=0.0, double=None):
    """Feuille à plat ; courbe : le bout se relève de tant de points."""
    with o.place(x, y, z, rx, ry, rz):
        with o.piece("page%d%d" % (genre, courbe > 0)):
            f = lambda T, g=genre: feuille(T, g, 11 + g * 3, coul); dbl = courbe > 0 if double is None else double
            if courbe <= 0: o.plan([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], f, D=D, double=dbl)
            else:
                k = h * 0.62; b = h - k; a = math.sqrt(max(0.01, b * b - courbe * courbe))
                def part(t0):
                    def g(T): ow, oh = T.w, T.h_; T.t = T.t + t0; T.w, T.h_ = w, h; f(T); T.t = T.t - t0; T.w, T.h_ = ow, oh
                    return g
                o.plan([(-w / 2, courbe, -h / 2 + b - a), (w / 2, courbe, -h / 2 + b - a), (w / 2, 0, -h / 2 + b), (-w / 2, 0, -h / 2 + b)], part(0), D=D, double=True)
                o.plan([(-w / 2, 0, -h / 2 + b), (w / 2, 0, -h / 2 + b), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], part(b), D=D)


def ecran(o, casse=False, pied=True):
    """Moniteur plat, 13 x 8 points ; posé en (0, 0, 0)."""
    noir = lambda T: plastique(T, "#1f2124", 2, 0.25)
    with o.piece("ecran%d%d" % (casse, pied)):
        def face(T):
            ecran_eteint(T); T.mettre(T.disque(T.w - 0.9, T.h_ - 0.32, 0.12), "#3f6d3a", 0.9)
            if casse: fissure(T, T.w * 0.62, T.h_ * 0.42, 4, 11, 6.0)
            else: T.mettre(T.rect(T.w - 2.3, 0.75, T.w - 0.9, 2.1), "#d8c65a", 0.95); lignes(T, T.w - 2.1, 0.95, T.w - 1.05, 2.0, 0.3, "#6b6328", ep=0.10)
        def dos(T):
            noir(T); T.mettre(T.rect(T.w * 0.28, T.h_ * 0.30, T.w * 0.72, T.h_ * 0.80, 0.4), "#2b2e32", haut=0.10, rond=0.2)
            for i in range(9): T.mettre(T.rect(T.w * 0.34, T.h_ * (0.10 + 0.017 * i), T.w * 0.66, T.h_ * (0.108 + 0.017 * i)), "#0b0c0d", 0.8)
        if pied:
            o.boite((-2.7, 0, -1.9), (2.7, 0.4, 1.9), noir, "agdh", rond=0.12); o.boite((-0.7, 0.4, -1.1), (0.7, 5.5, -0.5), noir, "agdr")
        with o.place(0, 0, 0, rx=-5 if pied else 0, pivot=(0, 5.5, 0)):
            o.boite((-6.5, 2.5, -0.45), (6.5, 10.4, 0.35), noir, "agdhrb", a=(face, {"D": 6}), r=(dos, {"D": 3.5}), rond=0.08)


def clavier(o, coul="#26282c"):
    with o.piece("clavier"):
        def t(T):
            plastique(T, coul, 4, 0.12); m = 0.28; pas = (T.w - 2 * m) / 15.0; ph = (T.h_ - 2 * m) / 5.0
            for j in range(5):
                for i in range(15):
                    if j == 4 and 3 < i < 9: continue
                    x, y = m + i * pas, m + j * ph; T.mettre(T.rect(x + 0.04, y + 0.05, x + pas - 0.04, y + ph - 0.05, 0.05), "#43474d", 0.95, haut=0.05, rond=0.05)
            T.mettre(T.rect(m + 4 * pas + 0.04, m + 4 * ph + 0.05, m + 9 * pas - 0.04, m + 5 * ph - 0.05, 0.05), "#43474d", 0.95, haut=0.05, rond=0.05)
        o.boite((-4.2, 0, -1.5), (4.2, 0.45, 1.5), avec(plastique, coul, 4), "agdh", h=(t, {"D": 8}))


def souris(o):
    with o.piece("souris"):
        def t(T): plastique(T, "#2b2d31", 5, 0.3); T.mettre(np.maximum(np.abs(T.s - T.w / 2) - 0.03, T.t - T.h_ * 0.45), "#0e0f10", 0.9); T.mettre(T.rect(T.w / 2 - 0.10, 0.25, T.w / 2 + 0.10, 0.6, 0.05), "#6a6e74", 0.9)
        o.boite((-0.55, 0, -0.9), (0.55, 0.5, 0.9), t, "agdh", h=(t, {"D": 9}), rond=0.2)


def tasse(o, coul="#7c2f2a"):
    with o.piece("tasse"):
        def c(T): faience(T, coul, 3, 0.0); T.mettre(T.t - 0.10, "#d9d5cb", 0.7)
        def d(T): faience(T, coul, 3, 0); T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.62), "#24160d", 1.0)
        o.cylindre((0, 0, 0), (0, 1, 0), [(0.80, 1.7), (0.74, 0)], 6, c, haut=d, D=8)
        o.boite((0.70, 0.45, -0.12), (1.30, 1.35, 0.12), c, "ahr", D=8)


def pile_feuilles(o, ep=0.5):
    with o.piece("pile"):
        def bord(T): papier(T, "#d9d4c5", 4); T.c *= (0.86 + 0.20 * bruit3(P3(T.s * 0.4, T.t * 26, 1.0), 1, 6, 1))[..., None]
        o.boite((-2.0, 0, -2.8), (2.0, ep, 2.8), bord, "agdh", h=(lambda T: feuille(T, 2, 21), {"D": 6.5}), D=6)


def lampe(o):
    """Lampe d'architecte, posée."""
    m = avec(tole, "#3d5a48", 8, 0.4, brille=0.25)
    with o.piece("lampe"):
        o.cylindre((0, 0, 0), (0, 1, 0), [(1.7, 0.5), (1.8, 0)], 8, m, haut=m, D=5)
        o.barre((0, 0.4, 0), (-1.5, 5.6, 0), 0.32, 0.32, m, "ahr"); o.barre((-1.5, 5.5, 0), (2.4, 8.8, 0), 0.32, 0.32, m, "ahr")
        with o.place(2.5, 8.7, 0, rz=28):
            def dedans(T): T.fond("#d6d2c2"); T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.55), "#f4efd8", 1)
            o.cylindre((0, 0, 0), (0, 1, 0), [(0.55, 0.9), (1.5, -1.1)], 6, m, haut=m, bas=(dedans), D=5)


def poignee(o, x, y, z, l=3.2, coul="#c3c7c9"):
    """Poignée de tiroir en arceau."""
    with o.place(x, y, z):
        with o.piece("poignee%d" % round(l * 10)):
            m = avec(acier, coul, 5); o.boite((-l / 2, -0.28, 0), (l / 2, 0.28, 0.55), m, "ahb", D=5, rond=0.12, b=(m, {"D": 3}))


# ------------------------------------------------------------------------------------------------ bureaux
def corps_bureau(o):
    """Bureau à plateau de bois et caisson de trois tiroirs ; 31 x 12 x 14,5."""
    def plateau(T):
        stratifie(T, "#b3966f", "#8c6f4c", 5); T.ombre_bord(0.10, 0.5); contour(T, 0.10, 0.10, 0.25)
        T.mettre(np.abs(T.disque(T.w * 0.79, T.h_ * 0.70, 0.85)) - 0.10, "#6b4a2c", 0.35); T.usure("#d2b48b", 0.5, 0.25, 9, 0.8)
    chant = avec(stratifie, "#8f7350", "#6f5638", 7); g = avec(tole, GRIS, 2, 0.35)
    o.boite((0.5, 11, 1), (31.5, 12, 15.5), chant, "agdhr", h=(plateau, {"D": 4}), b=(avec(stratifie, "#8a8175", "#77705f", 9), {"D": 2}))
    def tiroirs(T):
        tole(T, GRIS, 2, 0.35); y = 0.35
        for h in (2.5, 2.5, 4.7): d = T.rect(0.35, y, T.w - 0.35, y + h, 0.08); rainure(T, d, 0.14); T.h += 0.05 * T.m(d); T.c *= (1 + 0.05 * T.m(d))[..., None]; y += h + 0.18
        T.mettre(T.disque(T.w - 0.95, 0.95, 0.24), "#c9ccce", haut=0.05, rond=0.1); T.mettre(T.rect(T.w - 1.0, 0.80, T.w - 0.90, 1.10), "#1a1b1c")
    o.boite((21.5, 0.4, 2), (30.5, 11, 14.4), g, "agdr", a=(tiroirs, {"D": 5}), b=(g, {"D": 2}))
    for y in (9.4, 6.7, 3.6): poignee(o, 26, y, 14.4)
    an = avec(tole, ANTHRA, 3, 0.4)
    o.boite((1.2, 0, 2), (2.2, 11, 14.4), an, "agdr", b=(an, {"D": 2})); o.boite((2.2, 4, 2.4), (21.5, 11, 2.9), avec(tole, GRIS, 4, 0.2), "ar", D=2.5)


@meuble("bureau_travail", (2, 1, 1), matiere="bois", noms=("Bureau de travail", "Office Desk", "Рабочий стол"))
def bureau_travail(o):
    corps_bureau(o)
    with o.place(12.4, 12, 5.6, ry=6): ecran(o)
    with o.place(12.0, 12, 11.2, ry=3): clavier(o)
    with o.place(17.8, 12, 11.5, ry=-8): souris(o)
    with o.place(25.4, 12, 11.0, ry=40): tasse(o)
    with o.place(25.2, 12, 5.6, ry=14): pile_feuilles(o)
    page(o, 4.3, 12.06, 10.2, -18, 1); page(o, 5.0, 12.14, 6.0, 9, 0)
    def uc(T):
        plastique(T, "#2a2c30", 6, 0.15); T.mettre(T.rect(0.5, 0.6, T.w - 0.5, 1.7, 0.05), "#3a3d42", haut=0.05, rond=0.05); T.mettre(T.rect(0.5, 2.0, T.w - 0.5, 2.6, 0.05), "#3a3d42", haut=0.05, rond=0.05)
        for i in range(8): T.mettre(T.rect(0.6, 4.2 + 0.42 * i, T.w - 0.6, 4.38 + 0.42 * i), "#0c0d0e", 0.9)
        T.mettre(T.disque(T.w / 2, 3.35, 0.25), "#8d9297")
    n = avec(plastique, "#2a2c30", 6, 0.12); o.boite((4.2, 0, 4), (7.6, 8, 13), n, "agdh", a=(uc, {"D": 6}), D=2.5)
    o.solide((0.5, 11, 1, 31.5, 12, 15.5), (21.5, 0, 2, 30.5, 11, 14.5), (1.2, 0, 2, 7.6, 11, 14.4), (6, 12, 4, 19, 22, 7))


@meuble("bureau_metal", (2, 1, 1), matiere="metal", noms=("Bureau en métal", "Metal Desk", "Металлический стол"))
def bureau_metal(o):
    m = avec(tole, KAKI, 12, 0.7, sale=0.16); som = avec(tole, "#23251f", 13, 0)
    def lino(T):
        T.fond("#353c37"); voile(T, 0.08, 14, 0.12); T.grain(0.05, 5, 15); e = np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)); T.mettre(e - 0.42, "#9b9f98", 0.95, haut=0.05, rond=0.1); T.mettre(np.abs(e - 0.46) - 0.05, "#101210", 0.8)
        for a in ((6, 4, 11, 4.6), (19, 8.4, 22.5, 7.6), (24, 3, 25.5, 5.2)): T.mettre(T.trait(*a) - 0.03, "#59625b", 0.6)
        T.mettre(np.abs(T.disque(8.2, 9.4, 0.9)) - 0.09, "#1f2420", 0.6); poussiere(T, 0.08, 16)
    o.boite((0.2, 11, 0.8), (31.8, 12.1, 15.4), avec(tole, "#8d918a", 17, 0.3), "agdhr", h=(lino, {"D": 4}))
    def cote(T): m(T); contour(T, 0.7, 0.10, 0.35)
    def face(hs, serrure=True):
        def f(T):
            m(T); y = 0.40
            for h in hs:
                d = T.rect(0.40, y, T.w - 0.40, y + h, 0.12); rainure(T, d, 0.16); T.h += 0.06 * T.m(d); T.c *= (1 + 0.05 * T.m(d))[..., None]
                T.mettre(T.rect(T.w / 2 - 1.5, y + 0.35, T.w / 2 + 1.5, y + 1.05), "#4b4f46", 0.9, haut=-0.05, rond=0.06); T.mettre(T.rect(T.w / 2 - 1.35, y + 0.45, T.w / 2 + 1.35, y + 0.95), "#cfc9b4", 0.9); y += h + 0.22
            if serrure: T.vis(T.w - 0.85, 0.95, 0.22)
            T.usure("#8a5a35", 0.5, 0.35, 19, 0.9)
        return f
    for x, hs in ((0.8, (2.9, 2.9, 3.4)), (22.4, (2.9, 6.6))):
        o.boite((x, 0.8, 1.6), (x + 8.8, 11, 14.6), cote, "agdr", a=(face(hs), {"D": 5}), D=3.2); o.boite((x + 0.5, 0, 2.2), (x + 8.3, 0.8, 14.0), som, "agd", D=2, cle="socle")
        y = 11 - 0.40
        for h in hs: poignee(o, x + 4.4, y - 1.75, 14.6, 2.6); y -= h + 0.22
    def dans(T):
        T.fond("#3c4038"); T.grain(0.06, 3, 20); T.ombre_bord(0.55, 0.9)
        for a, c in (((2, 2.2, 6.4, 2.7), "#b48a2f"), ((3, 3.0, 7.0, 2.4), "#2f4f7a"), ((8.4, 1.6, 10.2, 3.2), "#8b2f2a")): T.mettre(T.trait(*a) - 0.09, c, 1.0, haut=0.05, rond=0.05)
        T.mettre(T.rect(9.6, 0.8, 11.6, 2.4), "#cdc8b8", 0.9)
    def tc(T): m(T); contour(T, 0.25, 0.10, 0.4)
    o.boite((9.7, 8.9, 5), (22.3, 10.9, 16.6), m, "agdb", a=(tc, {"D": 5}), D=3); o.boite((10.0, 8.9, 14.2), (22.0, 10.2, 16.3), m, "h", h=(dans, {"D": 5})); poignee(o, 16, 10.0, 16.6, 2.6)
    o.boite((9.6, 3.0, 2.0), (22.4, 10.9, 2.5), cote, "ar", D=2.2)
    o.solide((0.2, 11, 0.8, 31.8, 12, 15.4), (0.8, 0, 1.6, 9.6, 11, 14.8), (22.4, 0, 1.6, 31.2, 11, 14.8))


@meuble("bureau_renverse", (2, 1, 1), matiere="bois", noms=("Bureau renversé", "Overturned Desk", "Опрокинутый стол"))
def bureau_renverse(o):
    with o.place(0, 0, -1.0, ry=3.5, pivot=(16, 0, 7.0)):
        with o.place(0, 0, -14.6, rx=84.5, pivot=(16, 0, 15.5), sol=0): corps_bureau(o)          # sur la tranche avant, plateau vers nous
    with o.place(23.6, 0, 14.6, rx=-20, ry=8, rz=-4, sol=0.0):
        with o.place(0, -2.5, 0): ecran(o, casse=True, pied=False)
    with o.place(9.5, 0.02, 15.7, ry=-32): clavier(o)
    page(o, 14.6, 0.10, 14.6, 35, 0); page(o, 4.4, 0.12, 15.6, -22, 1, courbe=0.7); page(o, 17.4, 0.20, 15.4, -48, 4)
    with o.place(29.4, 0, 14.4, rx=90, ry=35, sol=0): tasse(o)
    o.solide((0.8, 0, 0.4, 31.2, 14.6, 12.6))


# ------------------------------------------------------------------------------------------------ chaise de bureau
def chaise(o, dessous=False):
    """Chaise à roulettes, assise vers +z, centre au sol en (0, 0, 0) ; dessous : couchée, on voit le dessous du piètement."""
    n = avec(plastique, "#1e2023", 3, 0.25); a = avec(acier, "#8f9498", 4, "t"); t = avec(tissu, "#3b4657", 5)
    for i in range(5):
        with o.place(0, 0, 0, ry=72 * i + 18):
            with o.piece("branche%d" % dessous):
                o.plan([(-0.55, 2.3, 0.4), (0.55, 2.3, 0.4), (0.52, 1.5, 6.1), (-0.52, 1.5, 6.1)], n, D=5)
                o.plan([(-0.55, 2.3, 0.4), (-0.52, 1.5, 6.1), (-0.52, 1.0, 6.1), (-0.55, 1.3, 0.4)], n, D=4, cle="br_c"); o.plan([(0.52, 1.5, 6.1), (0.55, 2.3, 0.4), (0.55, 1.3, 0.4), (0.52, 1.0, 6.1)], n, D=4, cle="br_c")
                def roue(T): plastique(T, "#2b2e32", 6, 0.3); T.mettre(np.abs(T.s - T.w / 2) - 0.05, "#0b0c0d", 0.8)
                o.boite((-0.5, 0, 4.7), (0.5, 1.5, 6.1), roue, "agdb" if dessous else "agdr", D=6)
                if dessous: o.plan([(-0.52, 1.0, 6.1), (0.52, 1.0, 6.1), (0.55, 1.3, 0.4), (-0.55, 1.3, 0.4)], n, D=5)
    o.boite((-0.6, 1.4, -0.6), (0.6, 6.2, 0.6), a, "agdrb" if dessous else "agdr", D=5, rond=0.3); o.boite((-2.4, 5.7, -2.4), (2.4, 6.3, 2.4), n, "agdb", D=3)
    def assise(T): t(T); T.couture([(0.8, 0.8), (T.w - 0.8, 0.8), (T.w - 0.8, T.h_ - 0.8), (0.8, T.h_ - 0.8)], "#6d7889", ferme=True, pas=0.4)
    with o.place(0, 6.3, 0.3): o.coussin((-4.4, 0, -4.1), (4.4, 1.8, 4.3), t, 0.7, "agdr", h=assise); o.boite((-4.4, -0.02, -4.1), (4.4, 0, 4.3), n, "b", D=2)
    with o.place(0, 9.2, -4.0, rx=-9):
        with o.place(0, 0, 0, rx=90): o.coussin((-3.9, -0.4, -7.2), (3.9, 1.1, 0), t, 0.6, "agdr")
        def dos(T): plastique(T, "#1e2023", 7, 0.2); T.mettre(T.rect(T.w * 0.38, T.h_ * 0.45, T.w * 0.62, T.h_, 0.3), "#2c2f34", haut=0.1, rond=0.2)
        o.boite((-3.9, 0, -0.42), (3.9, 7.2, -0.4), dos, "r", D=4)
    o.barre((0, 6.0, -2.0), (0, 11.0, -5.1), 1.5, 0.35, n, "ahrb", D=3)
    for s in (-1, 1):
        with o.place(s * 4.8):
            with o.piece("bras"): o.boite((-0.65, 10.4, -2.4), (0.65, 11.0, 2.8), n, "agdhb", D=4); o.boite((-0.35, 6.6, -0.8), (0.35, 10.4, 0.8), n, "agdr", D=3)


@meuble("chaise_bureau", (1, 1, 1), matiere="tissu", noms=("Chaise de bureau", "Office Chair", "Офисное кресло"))
def chaise_bureau(o):
    with o.place(8, 0, 8.6): chaise(o)
    o.solide((3.4, 0, 4, 12.6, 8.2, 13), (3.8, 8.2, 2.4, 12.2, 16, 5.2))


@meuble("chaise_bureau_renversee", (1, 1, 1), matiere="tissu", noms=("Chaise de bureau renversée", "Overturned Office Chair", "Опрокинутое офисное кресло"))
def chaise_bureau_renversee(o):
    with o.place(8.3, 0, 8.2, ry=128):
        with o.place(0, 0, 7.6, rx=-83, sol=0):
            with o.place(0, 0, 0, ry=30): chaise(o, True)
    o.solide((1.5, 0, 2, 14.5, 9.5, 14))


# ------------------------------------------------------------------------------------------------ classeurs à tiroirs
BEIGE = "#a3a091"


def tiroir_face(T, g=1, etq=True):
    tole(T, BEIGE, 30 + g, 0.45, sale=0.12); T.ombre_bord(0.10, 0.25); d = T.rect(T.w / 2 - 2.1, 0.75, T.w / 2 + 2.1, 2.05, 0.08); T.mettre(d, "#6f6c60", 1, haut=0.04, rond=0.05)
    if etq: T.mettre(T.rect(T.w / 2 - 1.8, 0.95, T.w / 2 + 1.8, 1.85), "#e2dcc6", 1, haut=-0.02); lignes(T, T.w / 2 - 1.5, 1.05, T.w / 2 + 1.4, 1.8, 0.36, "#3e4348", g=g, ep=0.14, vide=0.0, alinea=9)


def tiroir(o, z0, z1, i=0, ty="", ouvert=0.0):
    """Tiroir suspendu, 12 x 6,2 : façade de z1 - 0,6 à z1, caisse de z0 à la façade s'il est ouvert."""
    m = avec(tole, BEIGE, 31, 0.5, sale=0.14)
    o.boite((1.95, 0, z1 - 0.6 if ouvert else z1 - 0.35), (14.05, 6.2, z1), m, "agdh" + ("br" if ouvert else ""), a=(lambda T: tiroir_face(T, i), {"D": 5, "cle": ("tir", ty, i)}), D=3, cle="tch%d" % bool(ouvert)); poignee(o, 8, 2.4, z1, 3.6)
    if not ouvert: return
    def dd(T):
        T.fond("#23231f")
        for k in range(int(T.h_ / 0.42)): T.mettre(T.rect(0.5, 0.15 + 0.42 * k, T.w - 0.5, 0.42 + 0.42 * k), ["#b8a67a", "#c9bb92", "#9fb0a0", "#c4b48a", "#b98f6a"][(k * 7 + i) % 5], 0.95, haut=0.1, rond=0.12); T.mettre(T.rect(0.8 + (k * 3.1 + i) % 7, 0.12 + 0.42 * k, 2.6 + (k * 3.1 + i) % 7, 0.36 + 0.42 * k), "#ece6d4", 0.95)
    o.boite((2.4, 0.4, z0), (13.6, 5.0, z1 - 0.6), avec(tole, "#8f8d80", 35, 0.2), "gdb" + ("r" if ouvert > 8 else ""), h=(dd, {"D": 5}), D=2.5, cle=("caisse", round(ouvert * 10)))
    for k in range(3):
        z = z0 + (z1 - z0) * (0.22 + 0.27 * k); c = ["#c2ae7e", "#a9b7a4", "#c49a72"][(k + i) % 3]
        def ch(T, c=c, k=k): papier(T, c, 40 + k, 0.2); T.mettre(T.rect(0.9 + 3.2 * k, 0.12, 3.7 + 3.2 * k, 0.75), "#eee9da", 0.95); lignes(T, 1.2 + 3.2 * k, 0.2, 3.5 + 3.2 * k, 0.7, 0.4, ep=0.14, g=k + i)
        o.plan([(2.8, 5.7 + 0.25 * k, z - 0.5), (13.2, 5.7 + 0.25 * k, z - 0.5), (13.2, 4.5, z), (2.8, 4.5, z)], ch, D=5, double=True, cle=("chm", (k + i) % 3, k))


def corps_classeur(o, z0, z1, ouverts=(), ty="", manque=(), dessous=False):
    """Armoire à quatre tiroirs suspendus, 13 x 27."""
    m = avec(tole, BEIGE, 31, 0.5, sale=0.14)
    def cadre(T):
        T.fond("#2b2b28"); T.grain(0.05, 4, 3)
        for i in manque:
            y = 26.4 - 6.5 * i - 6.2; T.mettre(T.rect(0.8, y, T.w - 0.8, y + 6.0), "#121211", 1)
            for x in (1.0, T.w - 1.0): T.mettre(T.rect(x - 0.12, y + 0.2, x + 0.12, y + 5.8), "#6c6b62", 0.8)
            for k in range(5): T.mettre(T.rect(1.6 + 1.9 * k, y + 0.9 + 0.3 * (k % 3), 3.2 + 1.9 * k, y + 5.2), ["#6d6349", "#59624f", "#6f5a42"][k % 3], 0.8, haut=0.05, rond=0.1)
    def flanc(T): m(T); contour(T, 0.6, 0.10, 0.22); T.mettre(T.trait(3, 8, 4.6, 12.5) - 0.05, "#c4c1b2", 0.5); T.h -= 0.10 * np.exp(-((T.s - 8) ** 2 + (T.t - 19) ** 2) / 3.0)
    o.boite((1.5, 0, z0), (14.5, 27, z1), m, "agdhr" + ("b" if dessous else ""), a=(cadre, {"D": 3, "ao": 0.6}), g=flanc, d=flanc, h=(avec(tole, BEIGE, 33, 0.5, apres=lambda T: poussiere(T, 0.22)), {}), r=(m, {"D": 2}), D=3)
    for i in range(4):
        if i in manque: continue
        av = dict(ouverts).get(i, 0.0)
        with o.place(0, 0.6 + 6.5 * i, 0): tiroir(o, z1, z1 + 0.35 + av, i, ty, av)


@meuble("classeur_metal", (1, 2, 1), matiere="metal", noms=("Classeur à tiroirs", "Filing Cabinet", "Картотечный шкаф"))
def classeur_metal(o):
    corps_classeur(o, 0.6, 14.4); o.solide((1.5, 0, 0.6, 14.5, 27, 14.8))


@meuble("classeur_ouvert", (1, 2, 1), matiere="metal", noms=("Classeur ouvert", "Open Filing Cabinet", "Открытый картотечный шкаф"))
def classeur_ouvert(o):
    corps_classeur(o, 0.3, 11.2, ((1, 4.2), (2, 6.6))); page(o, 4.6, 0.10, 13.6, 24, 0); page(o, 10.8, 0.16, 14.4, -35, 1, courbe=0.9)
    o.solide((1.5, 0, 0.3, 14.5, 27, 11.5), (2, 7, 11.5, 14, 13.3, 15.7), (2, 13.6, 11.5, 14, 19.8, 16))


@meuble("classeur_tombe", (1, 1, 2), matiere="metal", noms=("Classeur renversé", "Toppled Filing Cabinet", "Упавший картотечный шкаф"))
def classeur_tombe(o):
    with o.place(0, 0, 0, ry=4, pivot=(8, 0, 15)):
        with o.place(0, 0, 0, rz=-3, pivot=(14, 0, 0)):
            with o.place(0, 0, 29.0, rx=-90, sol=0): corps_classeur(o, 0.3, 11.2, manque=(2,), dessous=True)          # sur le dos, pied vers nous
    with o.place(-0.4, 0, 24.4, rx=9, ry=-21, rz=4, pivot=(8, 0, 6), sol=11.55):
        with o.place(0, 0, -9.0): tiroir(o, 0.5, 10.0, 1, "", 9.5)
    for x, z, a, g, c in ((1.4, 30.4, 55, 4, 0), (6.4, 31.4, -20, 0, 0.9), (12.6, 30.6, 12, 2, 0), (14.6, 9.0, 30, 0, 0.8), (1.2, 17.0, -15, 1, 0.7)): page(o, x, 0.06 + 0.02 * g, z, a, g, courbe=c)
    o.solide((1.2, 0, 2, 14.8, 11.6, 29.5), (2, 11.6, 15, 14, 16, 26))
