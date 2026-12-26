"""Salle de bain et buanderie : baignoire, douche, lavabo, miroir, toilettes, lave-linge, porte-serviettes."""
from cuisine import *

EMAIL = "#d6d6cf"


def calcaire(T, x, y0, y1, l=0.5, coul="#8a6a3c", force=0.45):
    """Coulure de rouille ou de calcaire sous un robinet."""
    q = np.exp(-((T.s - x + 0.25 * (bruit3(P3(T.s * 0.1, T.t * 0.6, 1.0), 1, 8, 2) - 0.5)) / l) ** 2) * lisse(y0 - 0.2, y0 + 0.3, T.t) * lisse(y1, y1 - 2.0, T.t); T.c = mel(T.c, hexa(coul), force * q)


def cuvette(o, haut, fond_, p, pf, D=4, etapes=2, **k):
    """Creux arrondi : du contour « haut » au contour « fond_ » (vus de dessus), puis le fond."""
    A_ = [np.array(haut), np.array(fond_)]; L = [A_[0] * (1 - t) + A_[1] * t + np.array([0, -(A_[0][0][1] - A_[1][0][1]) * (t ** 0.6 - t), 0]) for t in np.linspace(0, 1, etapes + 1)]; o.gaine([a[::-1] for a in L], p, D=D, **k); o.bouchon(L[-1][::-1], pf, D=D)


def couronne(o, dehors, dedans, p, D=4, **k):
    """Rebord plat entre deux contours (dessus)."""
    o.gaine([np.array(dedans), np.array(dehors)], p, D=D, **k)


@meuble("baignoire", (2, 1, 1), matiere="faience", noms=("Baignoire", "Bathtub", "Ванна"))
def baignoire(o):
    e = lambda T: faience(T, EMAIL, 3, 0.16)
    def tab(T):                                                                     # tablier carrelé
        T.fond("#c9ccc6"); u = 3.1; x, y = (T.s / u) % 1, (T.t / u) % 1; i = np.floor(T.s / u) + 7 * np.floor(T.t / u); T.c *= (0.95 + 0.09 * ((np.sin(i * 12.9) * 43758.5) % 1))[..., None]; d = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) * u; T.mettre(d - 0.10, "#7c7a70", 0.85, haut=-0.08, rond=0.05); T.b += 0.35; T.c = mel(T.c, hexa("#7d745a"), 0.35 * lisse(0.6, 1.0, T.t / T.h_) * lisse(0.4, 0.8, bruit3(T.P, 0.3, 5, 3)))
    o.boite((0.3, 0, 0.3), (31.7, 9.4, 15.4), tab, "agdr", D=4, r=(tab, {"D": 1.5})); c = lambda y, a, b, z0, z1, k=0.35: ovale((a + b) / 2, y, (z0 + z1) / 2, (b - a) / 2, (z1 - z0) / 2, 12, 0.5, k)
    ext, int_ = ovale(16, 10.0, 7.85, 15.9, 7.75, 12, 0.5, 1.0), c(10.2, 1.9, 30.1, 1.7, 14.0, 0.45)
    o.gaine([ext, [(x, 9.3, z) for x, _, z in ext]], e, D=4); couronne(o, ext, int_, e)
    def paroi(T): faience(T, EMAIL, 4, 0.22); T.mettre(np.abs(T.t / T.h_ - 0.45) - 0.03, "#8d7c57", 0.35, doux=2)
    def fd(T): faience(T, EMAIL, 5, 0.4); T.mettre(T.disque(T.w * 0.12, T.h_ / 2, 0.75), "#8f9396", 1); T.mettre(T.disque(T.w * 0.12, T.h_ / 2, 0.45), "#141516", 1); q = np.exp(-(((T.s - T.w * 0.2) / (T.w * 0.22)) ** 2 + ((T.t - T.h_ * 0.52) / 1.1) ** 2)); T.c = mel(T.c, hexa("#7e5c34"), 0.5 * q)
    cuvette(o, int_, c(2.6, 4.4, 26.0, 3.6, 12.2, 0.35), paroi, fd, D=3.4, etapes=2)
    r = avec(acier, "#b4b8bb", 5, "s", 0.6)
    o.boite((2.0, 10.1, 6.0), (2.9, 11.6, 9.8), r, "agdhr", D=5); o.boite((2.9, 10.6, 7.5), (5.2, 11.2, 8.3), r, "arhdb", D=5)
    for z in (5.9, 9.0): o.boite((1.8, 11.6, z), (3.1, 12.5, z + 0.9), r, "agdhr", D=5, cle="croisillon")
    o.barre((2.4, 11.6, 7.9), (1.6, 15.4, 9.6), 0.45, 0.45, r, "ahrb", D=5); o.barre((1.4, 15.2, 9.8), (3.4, 14.6, 9.2), 0.9, 0.7, r, "ahrgdb", D=5)
    def serv(T):
        tissu(T, "#5f7b86", 9, 0.02, 0.08, 0.05)
        for y in (T.h_ - 0.9, T.h_ - 1.7): T.mettre(np.abs(T.t - y) - 0.22, "#d2cdbd", 0.8)
    P = [(15.52, 4.4), (15.84, 10.12), (13.6, 10.42), (12.9, 7.4)]                  # serviette à cheval sur le bord
    for (z0, y0), (z1, y1) in zip(P[:-1], P[1:]): q = np.array([(20.4, y1, z1), (25.0, y1, z1), (25.0, y0, z0), (20.4, y0, z0)]); f = o.plan(q, serv, D=4, double=True); f.exact = q
    o.solide((0.3, 0, 0.3, 31.7, 10.2, 15.4))


@meuble("douche", (1, 2, 1), matiere="faience", noms=("Douche", "Shower", "Душ"))
def douche(o):
    e = lambda T: faience(T, EMAIL, 3, 0.2); c = lambda y, a, b, z0, z1, k: ovale((a + b) / 2, y, (z0 + z1) / 2, (b - a) / 2, (z1 - z0) / 2, 8, 0.5, k)
    o.boite((0.2, 0, 0.2), (15.8, 1.7, 15.8), e, "agdr", D=3.5); ext = c(1.7, 0.2, 15.8, 0.2, 15.8, 1.0); int_ = c(1.7, 1.3, 14.7, 1.3, 14.7, 0.85); couronne(o, ext, int_, e)
    def fd(T):
        faience(T, EMAIL, 5, 0.35); T.mettre(T.disque(T.w / 2, T.h_ / 2, 1.1), "#8f9396", 1); T.c = mel(T.c, hexa("#7d6a45"), 0.35 * lisse(0.5, 0.85, bruit3(T.P, 0.3, 6, 3)))
        for a in np.arange(6) * 1.047: T.mettre(T.disque(T.w / 2 + 0.55 * math.cos(a), T.h_ / 2 + 0.55 * math.sin(a), 0.16), "#141516", 1)
    cuvette(o, int_, c(0.8, 2.0, 14.0, 2.0, 14.0, 0.8), e, fd, D=3.5, etapes=1)
    r = avec(acier, "#b4b8bb", 5, "t", 0.6)
    def pomme(T):
        T.fond("#7d8184")
        for q in (0.55, 1.1, 1.6):
            for a in np.arange(8) * 0.785 + q: T.mettre(T.disque(T.w / 2 + q * math.cos(a), T.h_ / 2 + q * math.sin(a), 0.12), "#202224", 1)
    o.boite((7.7, 12.0, 0.4), (8.3, 29.4, 1.0), r, "agd", D=4); o.boite((7.7, 29.4, 0.4), (8.3, 30.0, 6.4), r, "gdhb", D=4); o.cylindre((8, 28.9, 6.4), (0, 1, 0), [(0.5, 0.6), (2.0, 0.0), (2.0, -0.35)], 8, r, bas=pomme, D=5)
    o.boite((5.4, 13.0, 0.2), (10.6, 14.2, 1.6), r, "agdhb", D=5)
    for x in (4.8, 10.4): o.boite((x, 12.8, 0.5), (x + 0.9, 14.4, 1.5), avec(acier, "#c2c6c8", 6, "s", 0.6), "agdhb", D=5, cle="mitigeur")
    # paroi de verre à gauche et rideau taché, à moitié tiré
    al = avec(acier, "#a9adb0", 7, "t", 0.5)
    def vitre(T):
        vide(T); q = ((T.s * 1.4 + T.t) / T.h_) % 0.5; k = ((q > 0.18) & (q < 0.20)) | ((q > 0.235) & (q < 0.245)); T.c[:] = hexa("#c7d3d6"); g = bruit3(T.P, 1.6, 4, 2); T.a = (k & (T.t > 2) & (T.t < T.h_ - 3) | (g > 0.90 - 0.22 * lisse(0.86, 1.0, T.t / T.h_))) * 1.0
    o.plan([(0.45, 30.4, 0.6), (0.45, 30.4, 15.4), (0.45, 1.8, 15.4), (0.45, 1.8, 0.6)], vitre, D=4, double=True, ao=0.0)
    for a, b in (((0.2, 30.2, 0.3), (0.7, 30.8, 15.2)), ((0.2, 1.7, 0.3), (0.7, 2.2, 15.2))): o.boite(a, b, al, "gdh", D=3, cle="rail")
    o.boite((0.2, 1.7, 15.2), (0.7, 30.8, 15.7), al, "agdhr", D=3, cle="montant"); o.boite((0.7, 30.2, 15.2), (15.8, 30.7, 15.6), al, "ahbr", D=3)
    def rid(T, k=0):
        T.fond("#b9b7a6"); T.mettre(np.abs((T.t / 3.2) % 1 - 0.5) * 3.2 - 0.14, "#6b8790", 0.55); T.c *= 0.86 + 0.14 * k; T.c = mel(T.c, hexa("#4d4a33"), 0.65 * lisse(0.72, 1.02, T.t / T.h_ + 0.35 * (bruit3(T.P, 0.45, 8, 3) - 0.5))); T.grain(0.03, 3, 5)
    X = np.linspace(8.6, 15.6, 6); Z = [15.0 if i % 2 else 13.7 for i in range(6)]
    for i in range(5): o.plan([(X[i], 30.0, Z[i]), (X[i + 1], 30.0, Z[i + 1]), (X[i + 1], 2.6, Z[i + 1]), (X[i], 2.6, Z[i])], (lambda T, k=i % 2: rid(T, k)), D=3.4, double=True, cle=("rideau", i % 2))
    o.solide((0.2, 0, 0.2, 15.8, 1.7, 15.8), (0.2, 1.7, 0.2, 0.8, 30.8, 15.8))


@meuble("lavabo_colonne", (1, 1, 1), matiere="faience", noms=("Lavabo sur colonne", "Pedestal Sink", "Раковина на пьедестале"))
def lavabo_colonne(o):
    e = lambda T: faience(T, EMAIL, 3, 0.14); c = lambda y, rx, z0, z1, k=0.45: ovale(8, y, (z0 + z1) / 2, rx, (z1 - z0) / 2, 8, 0.5, k)
    o.gaine([c(9.6, 1.9, 2.0, 5.8, 0.3), c(1.4, 1.6, 2.2, 5.4, 0.3), c(0, 2.6, 1.4, 6.6, 0.4)], e, D=4)
    o.gaine([c(14.6, 6.6, 0.2, 11.6), c(13.4, 6.6, 0.2, 11.6), c(9.4, 3.0, 1.2, 7.2)], e, D=4); int_ = c(14.6, 5.4, 2.8, 10.6, 0.4); couronne(o, c(14.6, 6.6, 0.2, 11.6), int_, e)
    def fd(T): faience(T, EMAIL, 5, 0.3); T.mettre(T.disque(T.w / 2, T.h_ * 0.4, 0.62), "#8f9396", 1); T.mettre(T.disque(T.w / 2, T.h_ * 0.4, 0.36), "#141516", 1); calcaire(T, T.w / 2, 0.0, T.h_ * 0.4, 0.5)
    cuvette(o, int_, c(11.4, 3.2, 4.2, 9.0, 0.3), avec(faience, EMAIL, 6, 0.3), fd, D=4, etapes=1)
    r = avec(acier, "#b9bdc0", 5, "t", 0.6); o.boite((7.4, 14.6, 1.0), (8.6, 17.0, 2.2), r, "agdhr", D=5); o.boite((7.6, 16.0, 2.2), (8.4, 16.7, 5.6), r, "agdhb", D=5)
    for x in (4.9, 10.1): o.boite((x, 14.6, 1.1), (x + 1.0, 15.9, 2.1), r, "agdhr", D=5, cle="rob")
    with o.place(12.4, 14.6, 3.0, ry=20): o.boite((-1.0, 0, -0.65), (1.0, 0.6, 0.65), avec(plastique, "#c9a59a", 3, 0.3), "agdh", D=5, rond=0.2)
    o.boite((7.4, 5.0, 0.0), (8.6, 9.6, 2.0), avec(plastique, "#8d9092", 4, 0.3), "gdb", D=3)
    o.solide((1.6, 9.4, 0.2, 14.4, 14.6, 11.6), (5.8, 0, 1.4, 10.2, 9.4, 6.6))


@meuble("miroir_mural", (1, 1, 1), matiere="faience", traversable=True, sol=False, noms=("Miroir mural", "Wall Mirror", "Настенное зеркало"))
def miroir_mural(o):
    b = avec(acier, "#9a9ea0", 5, "s", 0.4)
    def g(T):
        acier(T, "#9a9ea0", 5, "s", 0.4); T.h[:] = 0; d = T.rect(0.55, 0.55, T.w - 0.55, T.h_ - 0.55, 0.05); k = T.m(d); T.mettre(d, "#66757d", 1, haut=-0.05, rond=0.05); T.c = mel(T.c, hexa("#98a9b1"), 0.55 * k * lisse(1.0, 0.0, T.t / T.h_)); q = (T.s * 0.9 + T.t * 0.7) / T.h_
        for a, w, f in ((0.42, 0.10, 0.5), (0.56, 0.03, 0.35), (1.05, 0.07, 0.35)): T.c = mel(T.c, hexa("#d3dde1"), f * k * lisse(a, a + 0.01, q) * lisse(a + w + 0.01, a + w, q))
        e = np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)); T.c = mel(T.c, hexa("#3a3327"), 0.55 * k * lisse(1.6, 0.5, e) * lisse(0.42, 0.75, bruit3(T.P, 0.7, 4, 3))); fissure(T, T.w * 0.70, T.h_ * 0.30, 6, 8, 4.4, "#dfe7ea", 2)
    o.boite((2.0, 3.4, 0), (14.0, 15.4, 0.5), b, "gdhb", a=(g, {"D": 6}), D=4)
    v = avec(verre, "#a9bcc2"); o.boite((2.4, 1.6, 0), (13.6, 1.9, 3.2), v, "agdhb", D=4)
    with o.place(4.4, 1.9, 1.7): o.cylindre((0, 0, 0), (0, 1, 0), [(0.75, 1.9), (0.62, 0)], 6, v, haut=avec(uni("#6f7f84")), D=5); o.barre((0.1, 0.3, 0), (0.9, 3.2, 0.2), 0.26, 0.26, avec(plastique, "#b5302a", 3, 0.3), "ahrgdb", D=5)
    with o.place(10.6, 1.9, 1.6, ry=-14): o.boite((-0.55, 0, -0.45), (0.55, 2.0, 0.45), avec(plastique, "#d7d9d6", 4, 0.3, apres=lambda T: T.mettre(np.abs(T.t - T.h_ * 0.6) - 0.35, "#2f6a8a", 1)), "agdh", D=6)
    o.solide((2, 1.6, 0, 14, 15.4, 1.0))


@meuble("toilettes", (1, 1, 1), matiere="faience", noms=("Toilettes", "Toilet", "Унитаз"))
def toilettes(o):
    e = lambda T: faience(T, EMAIL, 3, 0.12); c = lambda y, rx, z0, z1, k=0.25: ovale(8, y, (z0 + z1) / 2, rx, (z1 - z0) / 2, 8, 0.5, k)
    o.gaine([c(7.2, 3.9, 4.6, 14.6), c(5.4, 3.5, 4.6, 13.8), c(1.6, 2.4, 4.6, 10.6), c(0, 2.9, 4.2, 11.6)], e, D=4)
    a, s = c(7.9, 4.2, 4.4, 14.9), avec(plastique, "#cfcfc6", 4, 0.35, apres=lambda T: T.crasse(0.12, 5)); int_ = c(7.9, 2.6, 6.4, 13.2); o.gaine([a, c(7.2, 4.1, 4.5, 14.8)], s, D=4); couronne(o, a, int_, s)
    def eau(T): T.fond("#6b6a4c"); T.grain(0.06, 1, 3); T.b += 0.6; T.c = mel(T.c, hexa("#3f3d28"), 0.6 * lisse(0.4, 0.8, bruit3(T.P, 0.6, 5, 3)))
    cuvette(o, int_, c(4.6, 1.5, 7.4, 11.0), avec(faience, "#c9c7b8", 7, 0.5, apres=lambda T: T.ombre_bord(0.2, 0.5)), eau, D=4, etapes=1)
    def lun(T): plastique(T, "#cfcfc6", 6, 0.35); T.mettre(np.abs(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6, 2.2)) - 0.08, "#9c9c92", 0.5)
    with o.place(8, 8.0, 4.62, rx=-1.5):                                                                                               # abattant relevé, contre le réservoir
        o.bouchon([(4.0 * math.sin(t), 3.75 - 3.75 * math.cos(t), 0) for t in (2 * math.pi * (k + 0.5) / 8 for k in range(8))][::-1], lun, D=4)
    o.boite((3.3, 7.4, 0.4), (12.7, 14.4, 3.9), e, "agdr", D=4, r=(e, {"D": 1.5})); o.boite((3.0, 14.4, 0.2), (13.0, 15.4, 4.2), e, "agdhr", D=4); o.boite((7.2, 15.4, 1.7), (8.8, 15.7, 2.7), avec(acier, "#b9bdc0", 5, "s", 0.6), "agdh", D=5)
    o.boite((5.6, 5.4, 0.5), (10.4, 7.4, 4.8), e, "gdr", D=3)
    def rouleau(T): papier(T, "#dcd8cc", 4, 0.1); T.mettre(np.abs(T.t - T.h_ / 2) - 0.02, "#b5b0a2", 0.5)
    with o.place(14.2, 0, 7.4, ry=30): o.cylindre((0, 0, 0), (0, 1, 0), [(0.95, 1.8), (0.95, 0)], 7, rouleau, haut=avec(papier, "#d3cec0", 4, apres=lambda T: T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.38), "#6b5a40", 1)), D=5)
    o.solide((3.8, 0, 4.2, 12.2, 8.0, 14.8), (3.0, 5.4, 0.2, 13.0, 15.4, 4.4))


@meuble("machine_a_laver", (1, 1, 1), matiere="metal", noms=("Machine à laver", "Washing Machine", "Стиральная машина"))
def machine_a_laver(o):
    e = avec(tole, "#d6d6d0", 2, 0.3, "#8c8b85", 0.12, 0.3)
    def dev(T):
        e(T); T.mettre(np.abs(T.t - 3.1) - 0.05, "#7d7c74", 0.8, haut=-0.05); T.mettre(T.rect(0.7, 0.6, 5.0, 2.6, 0.15), "#c9c9c2", 1, haut=0.05, rond=0.08); rainure(T, T.rect(0.7, 0.6, 5.0, 2.6, 0.15), 0.10, 0.6); T.mettre(T.rect(1.8, 1.8, 3.9, 2.2, 0.15), "#8b8a82", 0.9, haut=-0.08, rond=0.05)
        T.mettre(T.rect(9.4, 0.8, 12.0, 2.0, 0.08), "#131a16", 1); T.mettre(T.rect(0.8, T.h_ - 2.0, 4.0, T.h_ - 0.7, 0.1), "#cfcfc8", 1); rainure(T, T.rect(0.8, T.h_ - 2.0, 4.0, T.h_ - 0.7, 0.1), 0.09, 0.6)
        for i in range(3): T.mettre(T.disque(12.7, 0.9 + 0.75 * i, 0.22), "#8d9297", 1, haut=0.05, rond=0.05)
        calcaire(T, T.w / 2 - 0.4, 12.0, T.h_, 0.7, "#8a6a3c", 0.4)
    o.boite((0.7, 0.5, 0.5), (15.3, 15.0, 13.6), e, "agdhr", a=(dev, {"D": 5}), h=(avec(tole, "#d6d6d0", 3, 0.3, "#8c8b85", 0.12, 0.3, apres=lambda T: (contour(T, 0.4, 0.08, 0.35), poussiere(T, 0.15, 5))), {"D": 3}), r=(avec(tole, "#7d7f80", 6, 0), {"D": 1.5}), D=3.4); o.boite((1.2, 0, 1), (14.8, 0.5, 13.2), avec(uni("#222221")), "agd", D=2)
    r = avec(acier, "#a9adb0", 5, "s", 0.55)
    def hublot(T):
        c = T.w / 2; d = np.hypot(T.s - c, T.t - c); acier(T, "#a9adb0", 5, "s", 0.5); T.mettre(d - 3.0, "#16191c", 1, haut=-0.25, rond=0.4); k = T.m(d - 3.0); T.c = mel(T.c, hexa("#7a3a32"), 0.75 * k * T.m(T.disque(c - 0.6, c + 1.5, 1.6), 2)); T.c = mel(T.c, hexa("#8fa3ad"), 0.55 * k * lisse(0.25, 0.0, np.abs(d - 2.3)) * lisse(0.0, 1.2, c - T.t) * lisse(0.0, 1.0, c - T.s)); T.mettre(np.abs(d - 3.9) - 0.06, "#6d7174", 0.7)
    with o.place(8, 7.2, 13.6): o.cylindre((0, 0, 0), (0, 0, 1), [(3.9, 1.1), (4.3, 0)], 10, r, haut=hublot, D=5)
    o.boite((11.5, 6.4, 14.5), (12.3, 8.0, 15.1), avec(plastique, "#c9c9c2", 3, 0.3), "agdhb", D=5)
    with o.place(7.1, 13.35, 13.6): o.cylindre((0, 0, 0), (0, 0, 1), [(0.85, 0.7), (0.95, 0)], 6, avec(plastique, "#c4c4bd", 4, 0.3), haut=avec(plastique, "#d2d2cb", 4, 0.3, apres=lambda T: T.mettre(T.rect(T.w / 2 - 0.1, 0.1, T.w / 2 + 0.1, T.h_ * 0.5), "#33363a", 1)), D=6)
    def lessive(T): T.fond("#2f63a0"); T.grain(0.03, 4, 2); T.mettre(T.rect(0.4, T.h_ * 0.28, T.w - 0.4, T.h_ * 0.72, 0.4), "#d9c13a", 1); T.mettre(T.rect(0.7, T.h_ * 0.4, T.w - 0.7, T.h_ * 0.54), "#c23a2c", 1)
    with o.place(4.6, 15.0, 5.4, ry=14): o.boite((-1.6, 0, -1.0), (1.6, 3.6, 1.0), lessive, "agdhr", D=6)
    o.solide((0.7, 0, 0.5, 15.3, 15.0, 14.4))


@meuble("porte_serviettes", (1, 1, 1), matiere="tissu", traversable=True, sol=False, noms=("Porte-serviettes", "Towel Rail", "Полотенцесушитель"))
def porte_serviettes(o):
    r = avec(acier, "#b9bdc0", 5, "s", 0.6)
    for x in (1.6, 13.6): o.boite((x, 13.2, 0), (x + 0.8, 14.0, 1.6), r, "gdhb", D=4, cle="pat")
    o.boite((1.2, 13.35, 1.6), (14.8, 13.85, 2.1), r, "arhbgd", D=4)
    def serv(coul, bande, g):
        def f(T):
            tissu(T, coul, g, 0.02, 0.10, 0.08); T.h += 0.10 * np.sin(T.s * 1.9 + g)
            if T.h_ > 4:
                for y in (T.h_ - 1.0, T.h_ - 1.9): T.mettre(np.abs(T.t - y) - 0.24, bande, 0.85)
        return f
    for x0, x1, y, c, b, g in ((2.6, 7.8, 3.0, "#5f7b86", "#d2cdbd", 3), (8.6, 13.2, 5.6, "#c6bfab", "#8a4136", 5)): o.boite((x0, y, 1.42), (x1, 14.03, 2.28), serv(c, b, g), "agdhb", D=4)
    o.solide((1.2, 3, 0, 14.8, 14.2, 2.4))
