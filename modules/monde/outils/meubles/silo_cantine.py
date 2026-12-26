"""Silo et réfectoires : ogive sur son berceau, longue table à bancs soudés, plateau-repas renversé."""
from secours import *

JAUNE_B = "#c79a2e"


def radiation(T, cx, cy, r, noir="#17191a"):
    """Trèfle de rayonnement."""
    q = np.hypot(T.s - cx, T.t - cy); a = np.degrees(np.arctan2(T.s - cx, T.t - cy)) % 120; T.mettre(q - r * 0.20, noir, 1); T.mettre(np.where((q > r * 0.32) & (q < r * 0.96) & (np.abs(a - 60) > 30), -1, 1), noir, 1)


@meuble("ogive_berceau", (2, 2, 2), matiere="metal", noms=("Ogive sur son berceau", "Warhead on Cradle", "Боеголовка на тележке"))
def ogive_berceau(o):
    K_ = "#69704c"; N_ = 12; C = (16.0, 0, 16.4)
    k = lambda g: avec(tole, K_, 700 + g, 0.35, nu="#9aa08c", sale=0.10, brille=0.12)
    def cone(T):                                                                                           # un seul pan, de la pointe à la jupe : tout est peint dessus
        k(1)(T); h = T.h_; nez = h * 0.19
        T.c = mel(T.c, hexa("#3b3f36") * (0.94 + 0.12 * bruit3(T.P, 0.8, 703, 2))[..., None], T.m(T.t - nez)); T.b += 0.2 * T.m(T.t - nez); T.mettre(np.abs(T.t - nez) - 0.18, "#a2a894", 0.95)
        T.mettre(np.abs(T.t - h * 0.46) - 0.55, "#8a2f2a", 0.95)
        for y in (0.34, 0.60, 0.94): T.mettre(np.abs(T.t - h * y) - 0.09, "#2f3423", 0.85, haut=-0.08, rond=0.05)
        for y in (0.63, 0.91): [T.vis(T.w / 2 + s * T.w * 0.24, h * y, 0.18, "#a5aa95") for s in (-1, 1)]
    def nez(T): tole(T, "#3b3f36", 703, 0.3, nu="#8c918a", brille=0.3)
    def jupe(T): tole(T, "#2c302c", 704, 0.4, sale=0.15); T.ombre_bord(0.15, 0.3)
    o.cylindre(C, (0, 1, 0), [(1.1, 31.2), (9.4, 8.6)], N_, cone, haut=nez, D=4.5, ao=0.4); o.cylindre(C, (0, 1, 0), [(9.4, 8.6), (9.0, 6.8)], N_, jupe, D=3.4, ao=0.4)
    # plaques posées sur les pans : trèfle, matricule, trappe
    def facette(ang, y0, y1, l, p, D=7):
        """Plaque appliquée sur le cône, à l'angle « ang » (0 : devant)."""
        ap = math.cos(math.pi / N_); r = lambda y: float(np.interp(y, [8.6, 31.2], [9.4, 1.1])) * ap + 0.10
        with o.place(C[0], 0, C[2], ry=ang): o.plan([(-l / 2, y1, r(y1)), (l / 2, y1, r(y1)), (l / 2, y0, r(y0)), (-l / 2, y0, r(y0))], p, D=D)
    def trefle(T): plastique(T, "#cda32f", 705, 0.2); T.ombre_bord(0.10, 0.2); T.mettre(np.abs(T.rect(0.15, 0.15, T.w - 0.15, T.h_ - 0.15, 0.2)) - 0.08, "#17191a", 1); radiation(T, T.w / 2, T.h_ / 2, T.w * 0.40)
    def matricule(T): k(1)(T); pochoir(T, "N7-03", T.w / 2, T.h_ * 0.30, 0.85, "#ded8c0"); T.mettre(T.rect(0.4, T.h_ * 0.52, T.w - 0.4, T.h_ * 0.60), "#ded8c0", 0.8); pochoir(T, "DANGER", T.w / 2, T.h_ * 0.80, 0.75, "#d8b13c")
    def trappe(T): k(1)(T); d = T.rect(0.3, 0.3, T.w - 0.3, T.h_ - 0.3, 0.35); rainure(T, d, 0.16); T.h += 0.08 * T.m(d); [T.vis(x, y, 0.20, "#b3b7a4") for x in (0.75, T.w - 0.75) for y in (0.75, T.h_ - 0.75)]; T.mettre(T.rect(T.w / 2 - 0.8, T.h_ / 2 - 0.25, T.w / 2 + 0.8, T.h_ / 2 + 0.25, 0.2), "#23261d", 1, haut=-0.1, rond=0.08)
    facette(0, 10.6, 15.0, 3.6, trefle); facette(-60, 10.4, 14.4, 3.7, matricule); facette(60, 10.6, 14.6, 3.4, trappe); facette(180, 10.6, 15.0, 3.6, trefle)
    # berceau
    ja = lambda g: avec(tole, JAUNE_B, 710 + g, 0.9, nu="#6d6250", sale=0.14, brille=0.15); ra = lambda T: (ja(3)(T), T.mettre(np.where(((T.s + T.t) / 2.6) % 1 < 0.5, -1, 1), "#1d1f20", 0.95))
    for z in (5.4, 27.4): o.boite((3.0, 3.2, z - 0.9), (29.0, 5.2, z + 0.9), ja(1), "gdhrb", a=(ra, {"D": 3}), D=2.8, cle="longb%d" % z)
    for x in (4.0, 28.0): o.boite((x - 0.9, 3.25, 6.3), (x + 0.9, 5.15, 26.5), ja(2), "gdhb", D=2.8, cle="travb")
    o.cylindre((C[0], 0, C[2]), (0, 1, 0), [(10.3, 6.9), (10.3, 5.0)], N_, ja(4), haut=avec(tole, "#4a4e50", 715, 0.6), D=3, ao=0.4)
    for a in (47, 133, 227, 313):                                                                          # quatre bras, du coin du châssis aux mâchoires de caoutchouc
        with o.place(C[0], 0, C[2], ry=a):
            with o.piece("brasb"): o.barre((0, 4.6, 15.6), (0, 12.6, 8.7), 1.2, 1.2, ja(5), "ahrb", D=3); o.boite((-1.3, 11.4, 7.5), (1.3, 13.4, 8.9), avec(plastique, "#23262a", 716, 0.15), "agdh", D=4, rond=0.3)
    for x in (4.0, 28.0):
        for z in (5.4, 27.4):
            with o.place(x, 1.6, z, ry=(12 if z > 16 else -20)): roulette(o, 1.6, 1.2, "#8f9599")
    o.barre((16.0, 4.0, 28.2), (16.0, 1.2, 31.6), 0.9, 0.9, ja(6), "ahr", haut=(0, 1, 0), D=3); o.barre((13.6, 1.3, 31.5), (18.4, 1.3, 31.5), 0.8, 0.8, avec(plastique, "#23262a", 718, 0.2), "ahrgd", D=4)                  # timon
    o.solide((3.0, 2.0, 4.4, 29.0, 6.9, 28.4), (7.0, 6.9, 7.4, 25.0, 13.0, 25.4), (9.8, 13.0, 10.2, 22.2, 20.0, 22.6), (12.6, 20.0, 13.0, 19.4, 31.0, 19.8), (2.6, 0, 3.6, 5.4, 3.2, 7.2), (26.6, 0, 3.6, 29.4, 3.2, 7.2), (2.6, 0, 25.6, 5.4, 3.2, 29.2), (26.6, 0, 25.6, 29.4, 3.2, 29.2))


# ------------------------------------------------------------------------------------------------ réfectoire
@meuble("banc_cantine_fixe", (3, 1, 1), matiere="metal", noms=("Table de réfectoire à bancs", "Fixed Canteen Table", "Стол столовой со скамьями"))
def banc_cantine_fixe(o):
    ac = avec(acier, "#9ca3a6", 721, "s", 0.4); st = avec(tole, "#59636a", 722, 0.8, nu="#a4a9ab", sale=0.14)
    def plateau_(T):
        ac(T); T.ombre_bord(0.10, 0.4); r = np.random.default_rng(5)
        for _ in range(26): x, y, a, l = r.uniform(1, T.w - 1), r.uniform(0.6, T.h_ - 0.6), r.uniform(-0.6, 0.6), r.uniform(0.6, 2.8); T.mettre(T.trait(x, y, x + l * math.cos(a), y + l * math.sin(a)) - 0.03, "#767d80", 0.7)
        for x, y, q in ((9.0, 2.2, 0.9), (31.0, 5.0, 1.0)): T.mettre(np.abs(T.disque(x, y, q)) - 0.10, "#7a6b52", 0.5)
        for x in (15.9, 31.9): T.mettre(np.abs(T.s - x) - 0.08, "#4f5659", 0.8, haut=-0.06, rond=0.04)
    def chant(T): ac(T); T.mettre(T.h_ - T.t - 0.2, "#6d7477", 0.8)
    o.boite((0.1, 11.0, 4.2), (47.9, 12.0, 11.8), chant, "agdr", h=(plateau_, {"D": 3}), b=(st, {"D": 1.2}), D=3, cle="tabc")
    def assise_(T): ac(T); T.ombre_bord(0.10, 0.3); T.usure("#c3c8ca", 0.4, 0.3, 723, 0.8)
    for z0 in (0.4, 12.4): o.boite((0.6, 6.6, z0), (47.4, 7.4, z0 + 3.2), chant, "agdr", h=(assise_, {"D": 3}), b=(st, {"D": 1.2}), D=3, cle="banc")
    for x in (6.0, 24.0, 42.0):                                                                            # trois pieds soudés : poteau, semelle, bras des bancs
        with o.place(x, 0, 8.0):
            with o.piece("piedt"):
                o.boite((-0.9, 0.5, -0.9), (0.9, 11.0, 0.9), st, "agdr", D=3); o.boite((-1.4, 0, -4.4), (1.4, 0.5, 4.4), st, "agdhr", D=2.6)
                o.boite((-0.6, 5.4, -6.4), (0.6, 6.6, 6.4), st, "gdarb", D=2.6)
    o.solide((0.1, 11.0, 4.2, 47.9, 12.0, 11.8), (0.6, 0, 0.4, 47.4, 7.4, 3.6), (0.6, 0, 12.4, 47.4, 7.4, 15.6), (4.6, 0, 6.8, 7.4, 11.0, 9.2), (22.6, 0, 6.8, 25.4, 11.0, 9.2), (40.6, 0, 6.8, 43.4, 11.0, 9.2))


@meuble("plateau_repas_renverse", (1, 1, 1), matiere="metal", traversable=True, noms=("Plateau-repas renversé", "Spilled Meal Tray", "Опрокинутый поднос с едой"))
def plateau_repas_renverse(o):
    ac = avec(acier, "#a5acaf", 731, "s", 0.45)
    def dos(T):                                                                                            # dessous du plateau : les cinq creux en bosse
        ac(T); T.ombre_bord(0.08, 0.3)
        for r in ((0.7, 0.7, 4.0, 3.4), (4.6, 0.7, 7.6, 3.4), (8.2, 0.7, 10.6, 3.4), (0.7, 4.0, 6.2, 7.4), (6.8, 4.0, 10.6, 7.4)): d = T.rect(*r, 0.5); T.mettre(np.abs(d) - 0.08, "#7a8184", 0.7); T.h += 0.35 * lisse(0, 0.5, -d); T.c *= (1 + 0.05 * T.m(d))[..., None]
    with o.place(6.4, 0, 7.4, ry=24):
        with o.place(0, 0, 0, rx=-13, sol=0): o.boite((-5.7, 0, -4.1), (5.7, 0.8, 4.1), ac, "agdr", h=(dos, {"D": 5}), b=(ac, {"D": 2}), D=4)
    def restes(T):
        """Purée, sauce, petits pois, tranche de pain : ce qui a giclé du plateau."""
        vide(T); n = bruit3(P3(T.s * 0.5, T.t * 0.5, 3.0), 1, 41, 3) - 0.5; q = np.hypot((T.s - 6.4) / 1.25, T.t - 5.2) - 2.7 - 3.2 * n
        pose(T, q, "#7a4f30", haut=0.06, rond=0.3); T.mettre(q + 0.35, "#8d5e39", 0.8); d = np.hypot((T.s - 5.4) / 1.3, T.t - 4.6) - 1.5 - 2.0 * n; T.mettre(d, "#cdb98a", 1, haut=0.35, rond=0.6); T.mettre(np.hypot(T.s - 5.0, T.t - 4.2) - 0.5, "#dccba0", 0.8)
        r = np.random.default_rng(6)
        for _ in range(26): x, y = 8.4 + r.normal(0, 1.9), 6.2 + r.normal(0, 1.5); pose(T, T.disque(x, y, 0.30), "#6f8a44", haut=0.15, rond=0.2); T.mettre(T.disque(x - 0.08, y - 0.1, 0.12), "#9ab368", 0.8)
    o.plan([(1.8, 0.07, 7.0), (15.4, 0.07, 7.0), (15.4, 0.07, 15.8), (1.8, 0.07, 15.8)], restes, D=6)
    def pain(T): T.fond("#b98a4e"); T.ombre_bord(0.35, 0.4); T.mettre(T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.35, 0.4), "#dcc391", 1); T.grain(0.08, 4, 33)
    with o.place(12.4, 0.05, 4.6, ry=-34): o.boite((-1.6, 0, -1.2), (1.6, 0.6, 1.2), uni("#9d733f"), "agdr", h=(pain, {"D": 6}), D=4)
    def gob(T): plastique(T, "#6d8aa0", 733, 0.25); T.mettre(T.t - 0.25, "#8ba5b8", 0.9)
    with o.place(13.0, 0, 9.6, rx=90, ry=58, sol=0): o.cylindre((0, 0, 0), (0, 1, 0), [(1.15, 2.6), (0.85, 0)], 6, gob, haut=lambda T: (T.fond("#2a3843"), T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 1.0)) - 0.12, "#8ba5b8", 1)), bas=gob, D=5)
    def cuil(T): vide(T); c = "#cfd4d6"; pose(T, np.hypot((T.s - 1.0) / 1.35, T.t - T.h_ / 2) - 0.62, c, haut=-0.1, rond=0.3); pose(T, T.rect(1.6, T.h_ / 2 - 0.17, T.w - 0.2, T.h_ / 2 + 0.17, 0.1), c, haut=0.1, rond=0.1)
    with o.place(3.6, 0.12, 13.4, ry=-22): o.plan([(-2.4, 0, -0.8), (2.4, 0, -0.8), (2.4, 0, 0.8), (-2.4, 0, 0.8)], cuil, D=7)
    o.solide((1.0, 0, 1.6, 14.6, 1.6, 14.6))
