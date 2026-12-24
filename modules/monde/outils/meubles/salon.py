"""Salon et chambre : canapé, fauteuil, tables, télévision, bibliothèques, lits, chevet, armoires."""
from cuisine import *

LIN, LIN2 = "#8c8474", "#7c7566"
LIVRES = ["#5a2c2a", "#2f4258", "#3f4b38", "#7a6238", "#2c2e33", "#8a7f6a", "#6a3b30", "#34505a", "#4a3a4c", "#99866a", "#26384a", "#5c5a4c"]


def coutil(coul, g=1, coutures=True, plis=0.12):
    def f(T):
        tissu(T, coul, g, 0.018, plis * 0.6, 0.12); T.ombre_bord(0.14, 0.45)
        if coutures and min(T.w, T.h_) > 3: T.mettre(np.abs(T.rect(0.28, 0.28, T.w - 0.28, T.h_ - 0.28, 0.3)) - 0.07, "#%02x%02x%02x" % tuple(int(255 * v * 0.72) for v in hexa(coul)), 0.6, haut=0.04, rond=0.05)
    return f


def plaid(T):
    """Plaid à carreaux, rouge sombre et gris."""
    tissu(T, "#7d2f2b", 21, 0.02, 0.06, 0.05)
    for p, l, c, f in ((3.0, 0.75, "#2b2b2e", 0.55), (3.0, 0.14, "#d6cdb8", 0.55)):
        for q in (T.s, T.t): d = np.abs((q / p + (0.5 if l < 0.5 else 0)) % 1 - 0.5) * p - l / 2; T.mettre(d, c, f)
    T.mettre(T.h_ - T.t - 0.18, "#5a211e", 0.8)


# ------------------------------------------------------------------------------------------------ canapé, fauteuil
def siege(o, w, places):
    """Canapé ou fauteuil en tissu, de largeur w, dos au mur : socle, accoudoirs, dossier, coussins."""
    t, t2 = coutil(LIN, 1), coutil(LIN2, 2); b = 3.1; p = avec(bois, *NOYER, g=3)
    for x in (0.6, w - 2.0):
        o.boite((x, 0, 12.4), (x + 1.4, 1.4, 13.8), p, "agd", D=4, cle="pied")
    o.boite((b - 0.2, 1.4, 1.2), (w - b + 0.2, 5.0, 13.6), t2, "ab", D=3.2, b=(avec(uni("#2c2a27")), {"D": 1})); o.boite((0.3, 1.4, 0.4), (w - 0.3, 9.6, 1.0), t2, "r", D=2); o.boite((b - 0.4, 9.6, 0.4), (w - b + 0.4, 13.7, 0.5), t2, "r", D=2)
    for s, x in ((0, 0.3), (1, w - 0.3 - b)): o.coussin((x, 1.4, 0.4), (x + b, 9.6, 14.4), t, 0.8, "agd", D=3.6, cle="accoudoir%d" % s, ao=0.6, h=coutil(LIN, 3))
    o.coussin((b - 0.4, 4.0, 0.5), (w - b + 0.4, 14.6, 3.8), t, 0.9, "agdr", D=3, ao=0.4)
    l = (w - 2 * b) / places
    for i in range(places):
        x = b + l * i
        with o.piece("assise%d_%d" % (round(l * 10), i % 2)): 
            with o.place(x, 5.0, 3.4, rx=2): o.coussin((0.06, 0, 0), (l - 0.06, 2.9, 10.8), coutil(LIN, 5 + i), 0.75, "agd", D=4)
        with o.place(x + l / 2, 7.7, 3.7, rx=-12, ry=(4, -5)[i % 2] if places > 1 else 3, rz=(2, -2)[i % 2]):
            with o.piece("doss%d_%d" % (round(l * 10), i % 2)):
                with o.place(0, 0, 0, rx=90): o.coussin((-l / 2 + 0.12, 0, -7.0), (l / 2 - 0.12, 2.5, 0), coutil(LIN, 8 + i), 0.8, "agdr", D=4)


@meuble("canape_use", (2, 1, 1), matiere="tissu", noms=("Canapé usé", "Worn Sofa", "Потёртый диван"))
def canape_use(o):
    siege(o, 32, 2)
    # plaid jeté sur l'accoudoir droit et l'assise
    e = 0.14; P = [(32.0 - 0.3 + e, 4.2), (32 - 0.3 + e, 8.9), (32 - 1.1, 9.6 + e), (32 - 3.4 + 0.8, 9.6 + e), (32 - 3.4 - e, 8.8), (32 - 3.4 - e, 8.15), (25.4, 8.10), (22.6, 8.02)]; z0, z1 = 5.6, 12.6
    for (x0, y0), (x1, y1), i in zip(P[:-1], P[1:], range(9)):
        q = np.array([(x0, y0, z0 + 0.25 * (i % 2)), (x0, y0, z1 - 0.3 * (i % 2)), (x1, y1, z1 - 0.3 * ((i + 1) % 2)), (x1, y1, z0 + 0.25 * ((i + 1) % 2))])
        f = o.plan(q, plaid, D=4, double=i < 4); f.exact = q
    with o.place(8.4, 7.9, 9.4, ry=16, rx=64, rz=8): o.coussin((-2.9, 0, -5.8), (2.9, 1.9, 0), coutil("#a8772f", 14), 0.8, "agdr", D=4)
    o.solide((0.3, 0, 0.8, 31.7, 8, 14.4), (0.3, 8, 0.8, 3.4, 9.6, 14.4), (28.6, 8, 0.8, 31.7, 9.6, 14.4), (3.4, 8, 0.5, 28.6, 14.8, 5.4))


@meuble("fauteuil_use", (1, 1, 1), matiere="tissu", noms=("Fauteuil usé", "Worn Armchair", "Потёртое кресло"))
def fauteuil_use(o):
    siege(o, 16, 1); o.solide((0.3, 0, 0.8, 15.7, 8, 14.4), (0.3, 8, 0.8, 3.4, 9.6, 14.4), (12.6, 8, 0.8, 15.7, 9.6, 14.4), (3.4, 8, 0.5, 12.6, 14.8, 5.4))


# ------------------------------------------------------------------------------------------------ table basse, télévision
def magazine(o, g=0):
    """Magazine à plat."""
    C = [("#8c3230", "#d9cfb0"), ("#2f5270", "#e0dccf"), ("#c08a2e", "#33302b")][g % 3]
    def c(T):
        T.fond(C[0]); T.grain(0.03, 4, g); T.b += 0.2; T.mettre(T.rect(0.35, 0.35, T.w - 0.35, 1.2), C[1], 0.95); T.mettre(T.rect(0.5, 1.7, T.w - 0.5, T.h_ - 1.3), ["#5d7584", "#9a7f5b", "#6d7a55"][g % 3], 1); T.mettre(T.disque(T.w * 0.55, T.h_ * 0.48, T.w * 0.2), C[1], 0.6); lignes(T, 0.5, T.h_ - 1.05, T.w - 0.5, T.h_ - 0.25, 0.36, C[1], 0.9, g + 2, 0.14)
    with o.piece("mag%d" % (g % 3)): o.boite((-1.9, 0, -2.6), (1.9, 0.18, 2.6), avec(papier, "#cfcabb"), "agdh", h=(c, {"D": 6}), D=4)


@meuble("table_basse", (2, 1, 1), matiere="bois", noms=("Table basse", "Coffee Table", "Журнальный столик"))
def table_basse(o):
    p = lambda T: bois(T, *NOYER, g=6, sens="t" if T.h_ > T.w else "s", contraste=0.6, use=0.5); des = lambda T: (bois(T, *NOYER, g=11, planches=4.0, contraste=0.6, use=0.5), T.mettre(np.abs(T.disque(9, 8.4, 0.9)) - 0.08, "#3a2514", 0.5))
    o.boite((1.6, 6.0, 2), (30.4, 7.0, 14), p, "agdhr", h=(des, {"D": 4}), D=4); o.boite((2.8, 2.0, 3.0), (29.2, 2.5, 13.0), p, "ar", h=(des, {"D": 2.5}), D=3)
    for x in (2.2, 28.2):
        for z in (2.6, 11.8): o.boite((x, 0, z), (x + 1.6, 6.0, z + 1.6), p, "agdr", D=4, cle="piedb")
    for x, y, z, a, g in ((8.2, 7.0, 7.4, 18, 0), (9.0, 7.18, 8.2, -12, 1), (23.6, 2.5, 7.8, 8, 2), (23.2, 2.68, 7.6, -14, 0)):
        with o.place(x, y, z, ry=a): magazine(o, g)
    def tele(T):
        plastique(T, "#26282b", 3, 0.2)
        for j in range(6):
            for i in range(3): T.mettre(T.disque(0.32 + 0.30 * i, 0.6 + 0.5 * j, 0.11), ["#b5302a", "#8d9297", "#8d9297"][i] if j == 0 else "#8d9297", 0.95)
    with o.place(17.4, 7.0, 9.2, ry=-34): o.boite((-0.62, 0, -2.0), (0.62, 0.4, 2.0), avec(plastique, "#26282b", 3), "agdh", h=(tele, {"D": 8}), D=4)
    def cendre(T): T.fond("#5f4a2f"); T.mettre(T.disque(T.w / 2, T.h_ / 2, 1.0), "#3a3632", 1); [T.mettre(T.trait(0.8 + 0.5 * i, 0.9 + 0.3 * i, 1.5 + 0.2 * i, 1.7 - 0.1 * i, 0.22), "#d5cdb8", 1) for i in range(3)]
    with o.place(24.4, 7.0, 6.6): o.cylindre((0, 0, 0), (0, 1, 0), [(1.45, 0.7), (1.2, 0)], 7, avec(verre, "#a08a5c"), haut=cendre, D=5)
    with o.place(20.8, 7.0, 5.0): o.cylindre((0, 0, 0), (0, 1, 0), [(0.75, 2.0), (0.65, 0)], 6, avec(verre, "#a7b9be"), haut=avec(uni("#6f7f84")), D=5)
    o.solide((1.6, 0, 2, 30.4, 7.0, 14))


@meuble("meuble_tele", (2, 1, 1), matiere="bois", noms=("Meuble télé", "TV Stand", "Тумба с телевизором"))
def meuble_tele(o):
    p = lambda T: bois(T, *NOYER, g=6, sens="t" if T.h_ > T.w else "s", contraste=0.6, use=0.5); des = lambda T: (bois(T, *NOYER, g=12, contraste=0.6, use=0.5), poussiere(T, 0.14, 5))
    def pt(T): bois(T, *NOYER, g=13, contraste=0.55, use=0.4); contour(T, 0.12, 0.10, 0.6); T.mettre(np.abs(T.rect(0.9, 0.7, T.w - 0.9, T.h_ - 0.7, 0.1)) - 0.06, "#3c2817", 0.6, haut=-0.05)
    o.boite((0.5, 6.9, 1.4), (31.5, 7.7, 13.6), p, "agdr", h=(des, {"D": 3}), D=4); o.boite((0.9, 1.0, 1.8), (31.1, 6.9, 13.0), p, "gdr", D=3)
    for x in (1.6, 28.4): o.boite((x, 0, 3), (x + 2, 1.0, 12.2), avec(uni("#2a1e14")), "agd", D=3, cle="socl")
    for x, q in ((0.9, 1), (21.6, 0)): o.boite((x, 1.0, 12.8), (x + 9.5, 6.9, 13.0), p, "a", a=(pt, {"D": 5, "cle": ("ptv",)})); poignee_barre(o, x + (8.4 if q else 1.1), 4.0, 13.0, 1.6, True, "#8f8a78")
    n = lambda T: (T.fond("#2b1f16"), T.grain(0.06, 3, 4), T.ombre_bord(0.35, 0.7)); o.boite((10.4, 1.0, 3.2), (21.6, 6.9, 3.4), n, "a", D=2.5); o.plan([(10.4, 1.4, 3.4), (21.6, 1.4, 3.4), (21.6, 1.4, 13.0), (10.4, 1.4, 13.0)], p, D=3); o.boite((10.4, 1.0, 12.9), (21.6, 1.4, 13.0), p, "a", D=4)
    o.plan([(10.4, 6.9, 13.0), (10.4, 6.9, 3.4), (10.4, 1.4, 3.4), (10.4, 1.4, 13.0)], p, D=2.5); o.plan([(21.6, 6.9, 3.4), (21.6, 6.9, 13.0), (21.6, 1.4, 13.0), (21.6, 1.4, 3.4)], p, D=2.5)
    def lect(T): plastique(T, "#1f2124", 5, 0.3); T.mettre(T.rect(0.6, 0.4, 5.4, 0.62), "#0a0b0c", 1); T.mettre(T.rect(5.9, 0.35, 7.6, 0.75), "#22301f", 1); [T.mettre(T.disque(8.2 + 0.42 * i, 0.55, 0.13), "#8d9297", 0.9) for i in range(2)]
    with o.place(16, 1.4, 11.4, ry=3): o.boite((-4.7, 0, -5.6), (4.7, 1.2, 0), avec(plastique, "#26282b", 6), "ah", a=(lect, {"D": 6}), D=3)
    with o.place(14.6, 2.6, 9.4): rang_dvd(o)
    # télévision plate
    noir = avec(plastique, "#1a1b1e", 2, 0.3)
    with o.place(16, 7.7, 6.4, ry=-3):
        o.boite((-4.0, 0, -2.2), (4.0, 0.4, 2.2), noir, "agdh", D=4); o.boite((-1.0, 0.4, -0.9), (1.0, 2.0, -0.1), noir, "agdr", D=4)
        def dos(T): noir(T); T.mettre(T.rect(T.w * 0.2, T.h_ * 0.35, T.w * 0.8, T.h_ * 0.9, 0.4), "#26282b", haut=0.12, rond=0.2)
        o.boite((-9.6, 1.6, -0.6), (9.6, 12.6, 0.4), noir, "agdhr", a=(lambda T: ecran_eteint(T, 0.5), {"D": 5}), r=(dos, {"D": 2}), D=3)
    o.solide((0.5, 0, 1.4, 31.5, 7.7, 13.6), (6.4, 7.7, 5.4, 25.6, 16, 7.4))


def rang_dvd(o):
    C = ["#2f4258", "#7a2f2a", "#26282b", "#8a7f6a", "#3f4b38", "#2f4258", "#99866a"]
    def dos(T):
        for i in range(int(T.w / 0.5)): T.mettre(T.rect(0.5 * i + 0.03, 0, 0.5 * i + 0.47, T.h_), C[i % 7], 1, haut=0.06, rond=0.08); T.mettre(T.rect(0.5 * i + 0.14, 0.4, 0.5 * i + 0.36, 1.8), "#d9d2be", 0.8)
    o.boite((-3.5, 0, -3), (3.5, 2.7, 0), dos, "ah", h=(avec(uni("#3a3733")), {"D": 2}), D=6)


# ------------------------------------------------------------------------------------------------ bibliothèques
def dos_livres(g, n_=99):
    def f(T):
        T.fond("#1c140d"); r = np.random.default_rng(g); x = 0.05; i = 0
        while x < T.w - 0.35 and i < n_:
            l = min(r.uniform(0.55, 1.25), T.w - x); h = T.h_ * r.uniform(0.74, 1.0); c = LIVRES[int(r.integers(12))]; d = T.rect(x + 0.03, T.h_ - h, x + l - 0.03, T.h_ + 0.2, 0.06); T.mettre(d, c, 1, haut=0.10, rond=0.18); cl = "#c9b98a" if r.random() < 0.6 else "#ddd6c4"
            for y in ((0.14, 0.18), (0.80, 0.84)) if r.random() < 0.6 else ((0.12, 0.30),): T.mettre(np.maximum(d + 0.07, np.maximum(T.h_ - h * (1 - y[0]) - T.t, T.t - T.h_ + h * (1 - y[1]))), cl, 0.75)
            if l > 0.75: T.mettre(np.maximum(d + 0.20, np.maximum(T.h_ - h * 0.62 - T.t, T.t - T.h_ + h * 0.36)), cl, 0.35)
            x += l; i += 1
        T.a = np.maximum(T.a, 0) * 1.0
    return f


def tranches(T): T.fond("#b9ae95"); T.grain(0.10, 4, 5); [T.mettre(np.abs(T.s - x) - 0.06, "#3a2c20", 0.9) for x in np.cumsum(np.random.default_rng(4).uniform(0.6, 1.2, 40)) if x < T.w]


def fouillis_livres(T, g=3):
    """Livres en vrac, vus de dessus."""
    T.fond("#17100b"); r = np.random.default_rng(g)
    for k in range(int(T.w * T.h_ / 3.4)):
        a, cx, cy = r.uniform(-1.2, 1.2), r.uniform(0.05, 0.95) * T.w, r.uniform(0.1, 0.9) * T.h_; c, s = math.cos(a), math.sin(a); x, y = (T.s - cx) * c + (T.t - cy) * s, -(T.s - cx) * s + (T.t - cy) * c; w, h = r.uniform(1.2, 1.7), r.uniform(1.8, 2.3); d = np.maximum(np.abs(x) - w, np.abs(y) - h)
        T.c *= (1 - 0.45 * np.exp(-np.maximum(d, 0) / 0.35) * (d > 0))[..., None]; T.mettre(d, LIVRES[int(r.integers(12))], 1, haut=0.12, rond=0.10); T.mettre(np.abs(d + 0.28) - 0.05, "#b9a878", 0.5); T.mettre(np.maximum(np.abs(x) - w * 0.55, np.abs(y + h * 0.45) - 0.35), "#cbb98c", 0.6)
        if k % 3 == 0: T.mettre(np.maximum(np.abs(x - w) - 0.22, np.abs(y) - h + 0.12), "#d3cab2", 0.95)


def livre(o, g=0, w=3.0, h=4.4, e=0.9):
    """Livre fermé, à plat."""
    c = LIVRES[(g * 5 + 1) % 12]
    def plat(T): plastique(T, c, 4, 0.1); T.mettre(np.abs(T.rect(0.25, 0.25, T.w - 0.25, T.h_ - 0.25, 0.05)) - 0.05, "#b9a878", 0.6); T.mettre(T.rect(0.7, 0.8, T.w - 0.7, 1.7), "#c9b98a", 0.55)
    def pages(T): papier(T, "#cfc6ae", 5); T.c *= (0.86 + 0.2 * bruit3(P3(T.s * 0.3, T.t * 20, 1), 1, 6, 1))[..., None]; T.mettre(np.minimum(T.t, T.h_ - T.t) - 0.10, c, 1)
    with o.piece("livre%d" % (g % 4)): o.boite((-w / 2, 0, -h / 2), (w / 2, e, h / 2), pages, "adr", g=(avec(plastique, c, 4), {"D": 4}), h=(plat, {"D": 5}), D=5)


def bibli(o, livres=True, g0=0, dessous=False, W_=15.6, H_=31.0, P_=9.0):
    """Bibliothèque en bois ; coin bas gauche avant en (0, 0, 0)."""
    p = lambda T: bois(T, *NOYER, g=6, sens="t" if T.h_ > T.w else "s", contraste=0.55, use=0.4); s = lambda T: (bois(T, "#5f452f", "#40301f", g=7, contraste=0.4, use=0), T.ombre_bord(0.35, 0.8))
    o.boite((0, 0, -P_), (W_, H_, 0), p, "gdhr" + ("b" if dessous else ""), r=(avec(bois, "#6d5238", "#4c3825", g=9, contraste=0.4, use=0.1), {"D": 2}), D=3, h=(lambda T: (p(T), poussiere(T, 0.2, 8)), {"D": 3}))
    o.boite((0.9, 1.6, -P_ + 0.4), (W_ - 0.9, H_ - 1.0, -P_ + 0.5), s, "a", D=2.5)
    for x in (0, W_ - 0.9): o.boite((x, 0, -0.02), (x + 0.9, H_, 0), p, "a", D=4, cle="chantb")
    o.plan([(0.9, H_ - 1, 0), (0.9, H_ - 1, -P_ + 0.5), (0.9, 1.6, -P_ + 0.5), (0.9, 1.6, 0)], s, D=2, cle="jouei"); o.plan([(W_ - 0.9, H_ - 1, -P_ + 0.5), (W_ - 0.9, H_ - 1, 0), (W_ - 0.9, 1.6, 0), (W_ - 0.9, 1.6, -P_ + 0.5)], s, D=2, cle="jouei")
    e_ = (H_ - 2.6) / 5; ys = tuple(1.6 + e_ * i for i in range(5)); o.plan([(0.9, 1.6, -P_ + 0.5), (W_ - 0.9, 1.6, -P_ + 0.5), (W_ - 0.9, 1.6, -0.1), (0.9, 1.6, -0.1)], s, D=2, cle=("tabl", W_), ao=0.5); o.boite((0.9, 0, -0.3), (W_ - 0.9, 1.6, -0.1), p, "a", D=4); o.boite((0.9, H_ - 1.0, -0.3), (W_ - 0.9, H_, -0.02), p, "ab", D=4)
    for y in ys[1:]: o.boite((0.9, y - 0.7, -P_ + 0.5), (W_ - 0.9, y, -0.25), p, "a", h=(s, {"D": 2, "cle": ("tabl", W_), "ao": 0.5}), b=(s, {"D": 1.5, "cle": ("tabl2", W_)}) if y > 24 or not livres else None, D=4, cle="chantt")
    o.plan([(0.9, H_ - 1.0, -0.3), (W_ - 0.9, H_ - 1.0, -0.3), (W_ - 0.9, H_ - 1.0, -P_ + 0.5), (0.9, H_ - 1.0, -P_ + 0.5)], s, D=1.5, ao=0.5)
    if not livres: return ys
    L = ((0, 1.0, 13.7, 5.0, 1), (1, 1.0, 9.2, 4.6, 2), (2, 1.0, 13.7, 4.8, 3), (3, 4.4, 10.3, 4.7, 4), (4, 1.0, 11.0, 4.2, 5))
    for i, x, w, h, g in L: o.boite((x, ys[i], -7.6), (x + w, ys[i] + h, -1.3 - 0.4 * (i % 2)), None, "", a=(dos_livres(g + g0), {"D": 5.5}), h=(tranches, {"D": 2.5}), d=(avec(plastique, LIVRES[g], 4), {"D": 2}) if x + w < 14 else None, g=(avec(plastique, LIVRES[g + 3], 4), {"D": 2}) if x > 2 else None)
    with o.place(10.8, ys[1], -4.6, rz=-16): o.boite((0, 0, -2.6), (0.9, 4.4, 2.4), avec(plastique, LIVRES[1], 4), "agdh", a=(dos_livres(21, 1), {"D": 5}), D=3)
    with o.place(2.7, ys[3], -4.8, ry=8): livre(o, 0); 
    with o.place(2.5, ys[3] + 0.9, -4.8, ry=-12): livre(o, 1, 2.8, 4.0, 0.8)
    with o.place(13.0, ys[4], -4.4): o.cylindre((0, 0, 0), (0, 1, 0), [(0.7, 3.4), (1.25, 1.6), (0.8, 0)], 6, avec(faience, "#50697a", 3, 0), haut=avec(uni("#14181b")), D=4)
    return ys


@meuble("bibliotheque", (1, 2, 1), matiere="bois", noms=("Bibliothèque", "Bookcase", "Книжный шкаф"))
def bibliotheque(o):
    with o.place(0.2, 0, 10.0): bibli(o)
    o.solide((0.2, 0, 1, 15.8, 31, 10))


@meuble("bibliotheque_renversee", (1, 1, 2), matiere="bois", noms=("Bibliothèque renversée", "Toppled Bookcase", "Опрокинутый книжный шкаф"))
def bibliotheque_renversee(o):
    with o.place(0.9, 0, 27.6, ry=-3, rz=-5, sol=0):                                       # sur le dos, le pied vers nous, des livres coincés dessous
        with o.place(0, 0, 0, rx=-90):
            ys = bibli(o, False, dessous=True, W_=13.0, H_=26.6, P_=8.4)
            for i, y in enumerate(ys):                                                       # tas de livres au fond de chaque case, quelques-uns par-dessus
                z = -4.6 + 0.8 * (i % 2); o.plan([(0.9, y + 4.1, z), (12.1, y + 4.1, z), (12.1, y, z), (0.9, y, z)], (lambda T, i=i: fouillis_livres(T, 3 + i)), D=4, ao=0.35)
            for x, k, n, a, t in ((3.6, 0, 0, 12, 10), (9.0, 2, 1, -24, -8), (5.4, 4, 2, 30, 12), (9.2, 1, 3, 8, -12)):
                with o.place(x, ys[k] + 2.1, -4.0 + 0.8 * (k % 2), rx=90 - t, rz=a): livre(o, n, 3.0, 3.8, 0.9)
    for i, (x, z, a) in enumerate(((14.4, 24.4, 78), (4.4, 30.0, 20), (9.4, 29.6, -30), (15.0, 9.4, 94), (13.4, 30.6, 55))):
        with o.place(x, 0, z, ry=a): livre(o, i + 1)
    with o.place(9.8, 0.9, 29.4, ry=14): livre(o, 7)
    def ouvert(T): papier(T, "#ddd6c3", 5, 0.2); T.c *= (1 - 0.35 * np.exp(-np.abs(T.s - T.w / 2) / 0.3))[..., None]; lignes(T, 0.4, 0.5, T.w / 2 - 0.4, T.h_ - 0.5, 0.36, ep=0.12, g=2); lignes(T, T.w / 2 + 0.4, 0.5, T.w - 0.4, T.h_ - 0.5, 0.36, ep=0.12, g=5)
    with o.place(13.6, 0, 17.0, ry=70, sol=0): o.boite((-2.9, 0, -2.1), (2.9, 0.4, 2.1), avec(papier, "#c5bda6"), "agd", h=(ouvert, {"D": 6}), D=4)
    o.solide((0.8, 0, 1.0, 14.6, 9.2, 27.8))


# ------------------------------------------------------------------------------------------------ lits
def drap(coul, g=1, plis=0.35):
    def f(T):
        T.fond(coul); q = bruit3(T.P, (0.10, 0.45, 0.42), g, 3); T.h += plis * 1.1 * q; T.c *= (0.955 + 0.09 * q)[..., None]; T.grain(0.02, 3, g + 1, 2)
        L = np.array([-0.38, 0.82, 0.43]); k = float(np.clip(T.n @ (L / np.linalg.norm(L)), 0, 1)); T.c *= 1.0 if abs(T.n[1]) < 0.62 or T.n[1] > 0.998 else 0.70 + 0.36 * k          # pans inclinés : le jeu ne les ombre pas
    return f


def matelas_nu(T):
    T.fond("#c7c0ae"); T.grain(0.03, 3, 7); T.trame(0.03); T.mettre(np.abs((T.s / 1.1) % 1 - 0.5) * 1.1 - 0.05, "#8b95a0", 0.45)
    T.c = mel(T.c, hexa("#8f7d52"), 0.35 * lisse(0.55, 0.85, bruit3(T.P, 0.16, 9, 3)))


def cadre_lit(o, w, p, tete=14.6, pied=8.4):
    b = lambda T: bois(T, *NOYER, g=6, sens="t" if T.h_ > T.w else "s", contraste=0.6, use=0.5)
    def tet(T): bois(T, *NOYER, g=14, contraste=0.6, use=0.5); T.mettre(np.abs(T.rect(1.4, 1.4, T.w - 1.4, T.h_ * 0.62, 0.1)) - 0.09, "#38261a", 0.6, haut=-0.08, rond=0.06)
    o.boite((0.3, 0, 0.2), (w - 0.3, tete, 1.6), b, "gdhr", a=(tet, {"D": 3.5}), r=(b, {"D": 1.5}), D=3.5); o.boite((0.3, 0, p - 1.6), (w - 0.3, pied, p - 0.4), b, "gdhr", a=(tet, {"D": 3.5}), D=3.5)
    o.boite((0.5, 2.0, 1.6), (w - 0.5, 4.8, p - 1.6), b, "gd", D=3)


def oreiller(o, x, y, z, ry=0, w=8.4, p=5.0, rx=0, coul="#d8d4c6", g=0, h=2.0):
    """Oreiller : bombé, coins pincés."""
    t = drap(coul, 31 + g, 0.45)
    with o.place(x, y, z, rx=rx, ry=ry):
        with o.piece("oreiller%d%d%d" % (round(w), g, rx > 20)):
            A_ = [(-w * 0.32, h, -p * 0.24), (w * 0.32, h, -p * 0.24), (w * 0.32, h, p * 0.24), (-w * 0.32, h, p * 0.24)]; B_ = [(-w / 2, h * 0.45, -p / 2), (w / 2, h * 0.45, -p / 2), (w / 2, h * 0.45, p / 2), (-w / 2, h * 0.45, p / 2)]; C_ = [(-w * 0.42, 0, -p * 0.4), (w * 0.42, 0, -p * 0.4), (w * 0.42, 0, p * 0.4), (-w * 0.42, 0, p * 0.4)]
            R = lambda L: [L[3], L[2], L[1], L[0]]; o.bouchon(A_, t, D=4); o.gaine([R(A_), R(B_), R(C_)], t, D=4)


def couette(o, x0, x1, z0, z1, y, coul, g=1, tombe=3.4, revers="#d8d4c6", ep=1.1):
    """Couette bien tirée : dessus bombé, tombés sur les côtés et le pied, drap rabattu."""
    t = drap(coul, 40 + g, 0.40); w = x1 - x0; yh, r = y + ep, 1.0
    o.plan([(x0 + r, yh, z0), (x1 - r, yh, z0), (x1 - r, yh, z1 - r), (x0 + r, yh, z1 - r)], t, D=3.6)
    o.plan([(x0 + r, yh, z1 - r), (x1 - r, yh, z1 - r), (x1, yh - r, z1), (x0, yh - r, z1)], t, D=3.6); o.plan([(x0, yh - r, z1), (x1, yh - r, z1), (x1, y - tombe, z1), (x0, y - tombe, z1)], t, D=3.2)
    o.plan([(x0 + r, yh, z0), (x0 + r, yh, z1 - r), (x0, yh - r, z1), (x0, yh - r, z0)], t, D=3.6, cle=("ctg", self_nom(o), 0)); o.plan([(x0, yh - r, z0), (x0, yh - r, z1), (x0, y - tombe, z1), (x0, y - tombe, z0)], t, D=3.2, cle=("ctg", self_nom(o), 1))
    o.plan([(x1 - r, yh, z1 - r), (x1 - r, yh, z0), (x1, yh - r, z0), (x1, yh - r, z1)], t, D=3.6); o.plan([(x1, yh - r, z1), (x1, yh - r, z0), (x1, y - tombe, z0), (x1, y - tombe, z1)], t, D=3.2)
    d = drap(revers, 50 + g, 0.3); e = 0.18; L = 3.0
    o.plan([(x0 + r, yh + e, z0 - 0.2), (x1 - r, yh + e, z0 - 0.2), (x1 - r, yh + e, z0 + L), (x0 + r, yh + e, z0 + L)], d, D=4); o.plan([(x0 + r, yh + e, z0 + L), (x1 - r, yh + e, z0 + L), (x1 - r, yh - 0.1, z0 + L + 0.15), (x0 + r, yh - 0.1, z0 + L + 0.15)], d, D=4)
    for s, x in ((-1, x0), (1, x1)):
        q = [(x - s * r, yh + e, z0 - 0.2), (x - s * r, yh + e, z0 + L), (x + s * e, yh - r + e, z0 + L), (x + s * e, yh - r + e, z0 - 0.2)]; q2 = [(x + s * e, yh - r + e, z0 - 0.2), (x + s * e, yh - r + e, z0 + L), (x + s * e, y - tombe + 0.6, z0 + L), (x + s * e, y - tombe + 0.6, z0 - 0.2)]
        for k in (q, q2): o.plan(k if s < 0 else [k[1], k[0], k[3], k[2]], d, D=4)
    o.plan([(x1 - r, yh, z0 - 0.02), (x0 + r, yh, z0 - 0.02), (x0, yh - r, z0 - 0.02), (x1, yh - r, z0 - 0.02)], d, D=3)


def self_nom(o): return o.nom


def matelas(o, x0, x1, z0, z1, y0=4.0, y1=7.0, p=None): o.coussin((x0, y0, z0), (x1, y1, z1), p or drap("#cfcab9", 60, 0.12), 0.7, "agdr", D=3)


@meuble("lit_simple", (1, 1, 2), matiere="tissu", noms=("Lit simple", "Single Bed", "Односпальная кровать"))
def lit_simple(o):
    cadre_lit(o, 16, 32); matelas(o, 1.0, 15.0, 1.8, 30.2); couette(o, 0.7, 15.3, 10.4, 30.3, 7.0, "#3a4d63", 1); oreiller(o, 8, 7.0, 5.0, 4, 10.4, 5.6, 6); o.solide((0.3, 0, 0.2, 15.7, 8.2, 31.6), (0.3, 8.2, 0.2, 15.7, 14.6, 1.6))


@meuble("lit_double", (2, 1, 2), matiere="tissu", noms=("Lit double", "Double Bed", "Двуспальная кровать"))
def lit_double(o):
    cadre_lit(o, 32, 32, 15.4); matelas(o, 1.0, 31.0, 1.8, 30.2); couette(o, 0.7, 31.3, 10.4, 30.3, 7.0, "#8b8676", 3)
    for x, a in ((8.8, 3), (23.2, -4)): oreiller(o, x, 7.0, 5.2, a, 11.6, 5.8, 8)
    t = drap("#7a4a34", 71, 0.35); y = 8.24; z0, z1 = 21.4, 28.0                          # jeté de lit au pied
    o.plan([(1.7, y, z0), (30.3, y, z0), (30.3, y, z1), (1.7, y, z1)], t, D=3.4)
    for s, x in ((-1, 0.7), (1, 31.3)):
        q = [(x - s * 1.0, y, z0), (x - s * 1.0, y, z1), (x + s * 0.14, 7.2, z1), (x + s * 0.14, 7.2, z0)]; q2 = [(x + s * 0.14, 7.2, z0), (x + s * 0.14, 7.2, z1), (x + s * 0.14, 2.8, z1), (x + s * 0.14, 2.8, z0)]
        for k in (q, q2): o.plan(k if s < 0 else [k[1], k[0], k[3], k[2]], t, D=3.4)
    o.solide((0.3, 0, 0.2, 31.7, 8.2, 31.6), (0.3, 8.2, 0.2, 31.7, 15.4, 1.6))


@meuble("lit_defait", (2, 1, 2), matiere="tissu", noms=("Lit défait", "Unmade Bed", "Разобранная кровать"))
def lit_defait(o):
    cadre_lit(o, 32, 32, 15.4); matelas(o, 1.0, 31.0, 1.8, 30.2, p=matelas_nu); t = drap("#5f7387", 3, 0.35); d = drap("#d2cdbd", 33, 0.4)
    # couette en boule : bosses douces tendues sur une grille, les bords posés sur le matelas, un côté qui retombe
    r = np.random.default_rng(5); nx, nz = 7, 6; bosses = [(r.uniform(13, 27), r.uniform(12, 27), r.uniform(1.6, 3.2), r.uniform(3.0, 5.0)) for _ in range(7)]; G = np.zeros((nz, nx, 3))
    for j in range(nz):
        for i in range(nx):
            x, z = 9.6 + 20.4 * i / (nx - 1) - 1.6 * j / nz + r.uniform(-0.7, 0.7), 10.4 + 18.8 * j / (nz - 1) + r.uniform(-0.8, 0.8); y = 8.2 + sum(h * math.exp(-((x - a) ** 2 + (z - b) ** 2) / (2 * l * l)) for a, b, h, l in bosses)
            G[j, i] = (x, 7.12 if i == 0 or j in (0, nz - 1) else min(y, 12.6), z)
    for j in range(nz): G[j, nx - 2, 0] = min(G[j, nx - 2, 0], 27.6); G[j, nx - 1] = (31.2, 8.0, G[j, nx - 1][2])
    for j in range(nz - 1):
        for i in range(nx - 1): q = np.array([G[j, i], G[j, i + 1], G[j + 1, i + 1], G[j + 1, i]]); f = o.plan(q, t, D=3.2, ao=0.6); f.exact = q
        a, b = G[j, nx - 1], G[j + 1, nx - 1]; v = lambda p, k: (31.55 + 0.35 * k, 3.0 - 1.3 * k, p[2]); q = np.array([b, a, v(a, j % 2), v(b, (j + 1) % 2)]); f = o.plan(q, t, D=3, ao=0.5); f.exact = q
    o.plan([(0.62, 7.05, 15.0), (0.62, 7.05, 25.0), (0.50, 0.5, 26.4), (0.50, 0.3, 16.0)], d, D=3.4, double=True); o.plan([(0.62, 7.08, 15.0), (9.8, 7.10, 14.0), (9.4, 7.10, 25.8), (0.62, 7.08, 25.0)], d, D=3.4)
    oreiller(o, 9.0, 7.0, 5.4, 24, 11.6, 5.8, 10, g=1); oreiller(o, 23.6, 8.6, 4.4, -8, 11.6, 5.8, 62)
    o.solide((0.3, 0, 0.2, 31.7, 8.2, 31.6), (0.3, 8.2, 0.2, 31.7, 15.4, 1.6))


# ------------------------------------------------------------------------------------------------ chevet, armoires
@meuble("table_chevet", (1, 1, 1), matiere="bois", noms=("Table de chevet", "Nightstand", "Прикроватная тумбочка"))
def table_chevet(o):
    p = lambda T: bois(T, *NOYER, g=6, sens="t" if T.h_ > T.w else "s", contraste=0.6, use=0.5)
    def f(T): p(T); d = T.rect(0.5, 0.5, T.w - 0.5, 3.6, 0.05); rainure(T, d, 0.14, 0.7); T.h += 0.05 * T.m(d); rainure(T, T.rect(0.5, 4.1, T.w - 0.5, T.h_ - 0.5, 0.05), 0.14, 0.7)
    o.boite((2.6, 9.0, 2), (13.4, 9.8, 12.4), p, "agdr", h=(lambda T: (p(T), T.ombre_bord(0.05, 0.3)), {"D": 4}), D=4); o.boite((3.1, 1.2, 2.4), (12.9, 9.0, 11.8), p, "agdr", a=(f, {"D": 5}), r=(p, {"D": 1.5}), D=3.4); o.boite((3.6, 0, 3), (12.4, 1.2, 11.2), avec(uni("#2a1e14")), "agd", D=2)
    for y in (7.3, 4.6): o.boite((7.4, y - 0.35, 11.8), (8.6, y + 0.35, 12.5), avec(acier, "#a3935f", 5, "s", 0.5), "ahb", D=5, cle="bouton")
    def pied(T): faience(T, "#5a6b62", 4, 0.1, 0.4)
    def abat(T): T.fond("#cdbf9c"); T.trame(0.04); voile(T, 0.10, 4); T.mettre(np.minimum(T.t, T.h_ - T.t) - 0.18, "#a08f68", 0.8)
    with o.place(6.0, 9.8, 6.4): o.cylindre((0, 0, 0), (0, 1, 0), [(0.45, 4.2), (1.25, 1.9), (0.9, 0)], 6, pied, D=4); o.cylindre((0, 0, 0), (0, 1, 0), [(1.7, 8.2), (2.7, 4.0)], 8, abat, haut=avec(uni("#8d8263")), bas=avec(uni("#b9a981")), D=4)
    def rev(T): plastique(T, "#1f2124", 5, 0.3); T.mettre(T.rect(0.3, 0.3, T.w - 0.3, T.h_ - 0.35, 0.05), "#120d0c", 1); [T.mettre(T.rect(0.55 + 0.55 * i + (0.2 if i > 1 else 0), 0.45, 0.62 + 0.55 * i + (0.2 if i > 1 else 0), T.h_ - 0.5), "#5a1c18", 0.8) for i in range(4)]
    with o.place(10.6, 9.8, 9.4, ry=-16): o.boite((-1.5, 0, -0.8), (1.5, 1.5, 0.8), avec(plastique, "#1f2124", 5), "agdhr", a=(rev, {"D": 8}), D=4)
    with o.place(10.8, 9.8, 4.6, ry=12): livre(o, 2, 3.0, 4.0, 0.7)
    o.solide((2.6, 0, 2, 13.4, 9.8, 12.4), (3.6, 9.8, 4, 8.4, 16, 8.8))


ARM = ("#96724f", "#664a34")


def battant(T, miroir=False, g=15):
    bois(T, *ARM, g=g, sens="t", contraste=0.6, use=0.4); m = 1.5
    if miroir:
        d = T.rect(m, m, T.w - m, T.h_ - m, 0.05); T.mettre(d, "#5f6d75", 1); T.h = np.where(d < 0, -0.08, T.h); q = (T.s * 0.9 + T.t * 0.55) / T.h_; k = T.m(d); T.c = mel(T.c, hexa("#93a4ac"), k * (0.45 * lisse(0.0, 1.0, 1 - T.t / T.h_))); T.c = mel(T.c, hexa("#cbd6da"), 0.45 * k * lisse(0.30, 0.32, q) * lisse(0.44, 0.42, q)); T.c = mel(T.c, hexa("#cbd6da"), 0.25 * k * lisse(0.48, 0.49, q) * lisse(0.52, 0.51, q)); T.b += 0.4 * k
        T.c = mel(T.c, hexa("#4a4136"), 0.4 * k * lisse(0.6, 0.9, bruit3(T.P, 0.3, 6, 3)))
    else:
        for y0, y1 in ((m, T.h_ * 0.42), (T.h_ * 0.42 + m, T.h_ - m)): d = T.rect(m, y0, T.w - m, y1, 0.05); T.h -= 0.18 * lisse(0.14, -0.14, d); T.mettre(np.abs(d) - 0.06, "#33241a", 0.55); T.c *= np.where(d < 0, 0.95, 1.0)[..., None]


def armoire(o, manque=(), dessous=False, h=30.6):
    """Armoire à deux portes, 31 x 31 x 12 ; coin bas gauche avant en (0, 0, 0)."""
    p = lambda T: bois(T, *ARM, g=6, sens="t" if T.h_ > T.w else "s", contraste=0.6, use=0.45); W_, P_ = 30.6, 11.4
    o.boite((0, 1.2, -P_), (W_, h - 1.2, -0.6), p, "gdr" + ("b" if dessous else ""), r=(avec(bois, "#6b533b", "#4b3926", g=9, contraste=0.35, use=0.1), {"D": 1.5}), D=2.6); o.boite((-0.3, h - 1.2, -P_), (W_ + 0.3, h, 0.2), p, "agdhr", h=(lambda T: (p(T), poussiere(T, 0.2, 4)), {"D": 2}), D=3.5); o.boite((0.3, 0, -P_ + 0.6), (W_ - 0.3, 1.2, -1.0), avec(uni("#2a1e14")), "agdr" if dessous else "agd", D=2)
    o.boite((W_ / 2 if 0 in manque else 0.1, 1.2, -0.7), (W_ - 0.1, h - 1.2, -0.62), avec(uni("#1c140e")), "a", D=1)
    for i, x in enumerate((0.0, W_ / 2 + 0.05)):
        if i in manque: continue
        with o.place(x, 1.3, -0.6): o.boite((0, 0, 0), (W_ / 2 - 0.05, h - 2.6, 0.6), p, "agdh", a=((lambda T, i=i: battant(T, i == 1)), {"D": 4, "cle": ("batt", i)}), D=3, cle="battc")
        o.boite((W_ / 2 + (-1.5 if i == 0 else 0.9), 13.4, 0), (W_ / 2 + (-0.9 if i == 0 else 1.5), 16.2, 0.7), avec(acier, "#a3935f", 5, "t", 0.5), "agdh", D=4, cle="boutona")


@meuble("armoire_chambre", (2, 2, 1), matiere="bois", noms=("Armoire de chambre", "Wardrobe", "Платяной шкаф"))
def armoire_chambre(o):
    with o.place(0.7, 0, 12.4): armoire(o)
    o.solide((0.7, 0, 1, 31.3, 30.6, 12.4))


def habit(o, x, y, z, coul, g=0, ry=0, w=6.5, p=5.0, h=1.1):
    """Vêtement en tas."""
    t = drap(coul, 80 + g, 0.7)
    with o.place(x, y, z, ry=ry):
        with o.piece("habit%d" % g):
            r = np.random.default_rng(g); R = lambda k, yy: [(k * w / 2 * math.sin(a) * r.uniform(0.8, 1.15), yy, k * p / 2 * math.cos(a) * r.uniform(0.8, 1.15)) for a in (-math.pi / 2 + 2 * math.pi * (i + 0.5) / 6 for i in range(6))]; a, b = R(0.55, h), R(1.0, 0.02); a = [(q[0], h * r.uniform(0.75, 1.25), q[2]) for q in a]; o.gaine([a, b], t, D=4)
            c = np.mean(a, 0); q = [np.array(k) for k in a]
            for i in (0, 2, 4): v = np.array([q[(i + 2) % 6], q[(i + 1) % 6], q[i], c]); f = o.plan(v, t, D=4); f.exact = v


@meuble("armoire_renversee", (2, 1, 2), matiere="bois", noms=("Armoire renversée", "Toppled Wardrobe", "Опрокинутый платяной шкаф"))
def armoire_renversee(o):
    n = lambda k: (lambda T: (bois(T, "#6d5239", "#4a3726", g=7, contraste=0.4, use=0), T.ombre_bord(0.2, 1.0), setattr(T, "c", T.c * k))); p = lambda T: bois(T, *ARM, g=6, sens="t" if T.h_ > T.w else "s", contraste=0.6, use=0.45)
    with o.place(0, 0, 0, ry=-3, pivot=(16, 0, 16)):
        with o.place(0.7, 0, 31.0, rx=-90, sol=0): armoire(o, (0,), dessous=True)                                                       # sur le dos, le pied vers nous
        x0, x1, z0, z1, y0, y1 = 0.9, 15.9, 1.6, 29.7, 1.2, 10.8; k = dict(D=2, ao=0.55)                                             # dedans, du côté sans porte
        o.plan([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], n(0.85), **k); o.plan([(x0, y1, z1), (x0, y1, z0), (x0, y0, z0), (x0, y0, z1)], n(0.8), **k); o.plan([(x1, y1, z0), (x1, y1, z1), (x1, y0, z1), (x1, y0, z0)], n(0.8), **k)
        o.plan([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], n(0.8), **k); o.plan([(x1, y1, z1), (x0, y1, z1), (x0, y0, z1), (x1, y0, z1)], n(0.75), **k)
        habit(o, 6.8, 1.2, 8.0, "#4f6176", 1, 20, 12.5, 11.0, 7.0); habit(o, 9.4, 1.2, 16.6, "#8a4136", 2, -30, 12.0, 10.0, 6.0); habit(o, 7.0, 1.2, 24.0, "#9b9279", 3, 50, 11.5, 10.5, 7.6)
        def cintre(T): vide(T); d = np.minimum(T.trait(0.4, T.h_ - 0.4, T.w - 0.4, T.h_ - 0.4), np.minimum(T.trait(0.4, T.h_ - 0.4, T.w / 2, 1.5), T.trait(T.w - 0.4, T.h_ - 0.4, T.w / 2, 1.5))); d = np.minimum(d, np.where(T.t < 1.3, np.abs(T.disque(T.w / 2, 0.8, 0.5)), 9)) - 0.15; q = T.m(d, 0.15); T.c = mel(T.c, hexa("#9a9ea1"), q); T.a = np.maximum(T.a, q)
        for x, z, a in ((10.6, 11.4, 30), (4.6, 20.4, -50)):
            with o.place(x, 9.6, z, ry=a, rx=6): o.plan([(-2.8, 0, -1.6), (2.8, 0, -1.6), (2.8, 0, 1.6), (-2.8, 0, 1.6)], cintre, D=6, double=True, ao=0.0, cle=("cintre",))
    with o.place(25.2, 0, 15.4, ry=11, rx=-90 + 4, pivot=(0, 0, 0), sol=11.75): o.boite((-7.5, -14.0, 0), (7.5, 14.0, 0.6), p, "agdhrb", a=(lambda T: battant(T, False), {"D": 3}), r=(p, {"D": 2}), D=3)       # porte arrachée, posée de travers sur l'autre
    habit(o, 4.0, 0, 30.6, "#5b6a4a", 4, 15, 6.0, 4.0, 1.0)
    o.solide((0.8, 0, 0.6, 31.2, 12, 31.0))
