"""Mobilier à fouiller des zones militaires, des ateliers et des hôpitaux : caisses, casiers, bureau de campagne, armoire à fusils, établi, chariot de
soins, cartons médicaux. Les petits objets (caisse à munitions, casque, bande, radio, flacons...) sont partagés entre les meubles."""
from archives import *

OLIVE, SOMBRE, TOILE = "#5f6848", "#434a34", "#7c7858"
LAITON, CUIVRE = "#b18b40", "#8c5c3c"


def pochoir(T, txt, cx, cy, h, coul="#cbc5a6", angle=0, force=0.85):
    """Marquage au pochoir, un peu passé."""
    av = T.c.copy(); T.texte(txt, cx, cy, h, coul, angle=angle, force=force); q = bruit3(T.P, 1.6, 77, 3); T.c = mel(T.c, av, 0.55 * lisse(0.50, 0.66, q))


def tole_mil(T, g=1, use=0.6, coul=OLIVE): tole(T, coul, 100 + g, use, nu="#8d9186", sale=0.14)


def camo(T, g=1):
    """Toile de treillis : quatre tons, plis."""
    tissu(T, TOILE, 110 + g, 0.05, 0.12, 0.1); f = (0.30, 0.42, 0.30)
    for c, k, s in (("#4b5636", 31, 0.52), ("#54412c", 57, 0.585), ("#23271c", 83, 0.635)): T.c = mel(T.c, hexa(c), 0.92 * lisse(s, s + 0.025, bruit3(T.P, f, g + k, 3)))
    q = bruit3(T.P, (0.55, 0.16, 0.55), g + 9, 2); T.h += 0.55 * q; T.c *= (0.84 + 0.32 * q)[..., None]


def retourner(d):
    """Parois vues du dedans."""
    for f in d.values(): f.tl = f.tl + f.eu * f.w; f.eu = -f.eu; f.n = -f.n
    return d


def pose(T, d, coul, **k):
    """Forme peinte sur une toile découpée : ouvre l'opacité là où elle passe."""
    T.mettre(d, coul, 1.0, **k); T.a = np.maximum(T.a, T.m(d))


# ------------------------------------------------------------------------------------------------ petits objets
def caisse_mun(o, faces="agdhr", ouverte=False):
    """Caisse à munitions en tôle, poignée rabattue ; 4,8 x 3,3 x 2,7, centre au sol."""
    m = avec(tole_mil, 1, 0.7)
    def flanc(T):
        m(T); contour(T, 0.30, 0.10, 0.45); T.mettre(T.rect(0.75, 1.15, T.w - 0.75, 1.42), "#c5a545", 0.85); T.mettre(T.rect(0.75, 1.62, T.w * 0.62, 1.80), "#c5a545", 0.75)
    def bout(T): m(T); T.mettre(T.rect(T.w / 2 - 0.42, 0.10, T.w / 2 + 0.42, 1.75, 0.08), "#777c6c", 0.95, haut=0.10, rond=0.08); T.mettre(T.rect(T.w / 2 - 0.22, 0.95, T.w / 2 + 0.22, 1.10), "#23261d", 0.8)
    def dessus(T):
        m(T); contour(T, 0.28, 0.10, 0.4); T.mettre(np.abs(T.rect(T.w * 0.22, T.h_ * 0.32, T.w * 0.78, T.h_ * 0.68, 0.15)) - 0.10, "#8a8f80", 0.95, haut=0.10, rond=0.08)
    def dedans(T):
        T.fond("#1b1d16")
        for i in range(8):
            for j in range(4): T.mettre(T.disque(0.45 + 0.52 * i, 0.42 + 0.52 * j, 0.20), LAITON, 1, haut=0.08, rond=0.12); T.mettre(T.disque(0.45 + 0.52 * i, 0.42 + 0.52 * j, 0.08), "#6d5222", 0.9)
    with o.piece("mun%d" % ouverte):
        o.boite((-2.4, 0, -1.35), (2.4, 3.3 if not ouverte else 2.9, 1.35), flanc, faces, g=(bout, {"cle": ("munb", 0)}), d=(bout, {"cle": ("munb", 0)}), h=(dedans if ouverte else dessus, {"D": 6}), D=5)


def bande(o, l=9.0):
    """Bande de cartouches à plat."""
    def f(T):
        vide(T); pas = 0.56
        for i in range(int(T.w / pas)):
            x = (i + 0.5) * pas; y = 0.22 + 0.20 * math.sin(i * 0.55)
            pose(T, T.rect(x - 0.19, y + 0.55, x + 0.19, y + 1.75, 0.04), LAITON, haut=0.12, rond=0.16); pose(T, T.poly([(x - 0.17, y + 0.58), (x - 0.10, y + 0.12), (x + 0.10, y + 0.12), (x + 0.17, y + 0.58)]), CUIVRE, haut=0.08, rond=0.12)
            pose(T, T.rect(x - 0.28, y + 1.02, x + 0.28, y + 1.26), "#2c2f2c", haut=0.05, rond=0.05)
    with o.piece("bande"): o.plan([(-l / 2, 0.10, -1.1), (l / 2, 0.10, -1.1), (l / 2, 0.10, 1.1), (-l / 2, 0.10, 1.1)], f, D=7)


def douilles(o, w=6.0, h=4.6, g=1, n=13):
    """Cartouches et douilles répandues."""
    def f(T):
        vide(T); r = np.random.default_rng(g)
        for _ in range(n):
            x, y, a = r.uniform(0.7, T.w - 0.7), r.uniform(0.7, T.h_ - 0.7), r.uniform(0, 6.28); c, s = math.cos(a), math.sin(a); u, v = (T.s - x) * c + (T.t - y) * s, -(T.s - x) * s + (T.t - y) * c
            pose(T, np.maximum(np.abs(u + 0.12) - 0.42, np.abs(v) - 0.17), LAITON, haut=0.10, rond=0.14); pose(T, np.maximum(np.maximum(-(u - 0.28), u - 0.62), np.abs(v) - 0.15 * np.clip((0.66 - u) / 0.38, 0, 1)), CUIVRE, haut=0.06, rond=0.10)
    with o.piece("douilles%d" % g): o.plan([(-w / 2, 0.07, -h / 2), (w / 2, 0.07, -h / 2), (w / 2, 0.07, h / 2), (-w / 2, 0.07, h / 2)], f, D=6)


def chargeur(o):
    def f(T):
        tole(T, "#2f3231", 121, 0.6, nu="#6d7172")
        for i in range(4): T.mettre(T.rect(0.18, 0.7 + 0.75 * i, T.w - 0.18, 0.82 + 0.75 * i), "#17191a", 0.8, haut=-0.05, rond=0.04)
        T.mettre(T.rect(0.2, 0.02, T.w - 0.2, 0.42), LAITON, 1, haut=0.08, rond=0.1)
    with o.piece("chargeur"): o.boite((-0.6, 0, -1.9), (0.6, 0.62, 1.9), avec(tole, "#2f3231", 121, 0.6), "agdh", h=(f, {"D": 7}), D=4)


def boite_cart(o, v=0, faces="agdh"):
    """Boîte de cartouches en carton."""
    c = ("#a4875c", "#7d8462", "#b0aa93")[v]
    def f(T): carton(T, c, 124 + v, 0.1); T.mettre(T.rect(0, T.h_ * 0.30, T.w, T.h_ * 0.62), ("#3f4a35", "#cfc7a6", "#7b3a30")[v], 0.9); T.ombre_bord(0.12, 0.25)
    def d(T): f(T); T.mettre(T.rect(0.35, 0.28, T.w * 0.55, T.h_ * 0.24), "#2d2f28", 0.6); lignes(T, 0.35, T.h_ * 0.68, T.w - 0.4, T.h_ - 0.2, 0.32, "#2d2f28", ep=0.12, g=v)
    with o.piece("cart%d" % v): o.boite((-1.6, 0, -1.1), (1.6, 1.35, 1.1), f, faces, h=(d, {"D": 6}), D=5)


def casque(o):
    """Casque recouvert de toile, posé."""
    def f(T): camo(T, 5); T.mettre(T.h_ - T.t - 0.18, "#2a2c20", 0.75)
    with o.piece("casque"): o.cylindre((0, 0, 0), (0, 1, 0), [(1.5, 3.25), (2.75, 2.35), (3.15, 0)], 7, f, haut=avec(camo, 5), D=4)


def botte(o):
    c = avec(plastique, "#2b2722", 126, 0.25, 0.3)
    def dv(T): c(T); T.mettre(T.h_ - T.t - 0.35, "#141210", 0.9); [T.mettre(T.trait(T.w * 0.25, 0.4 + 0.5 * i, T.w * 0.75, 0.6 + 0.5 * i) - 0.05, "#6e6657", 0.8) for i in range(3)]
    def cote(T): c(T); T.mettre(T.h_ - T.t - 0.35, "#141210", 0.9)
    with o.piece("botte"):
        o.boite((-0.85, 0, -1.7), (0.85, 1.35, 2.3), cote, "agdh", D=4); o.boite((-0.80, 1.35, -1.6), (0.80, 4.3, 0.5), cote, "agdr", a=dv, h=(uni("#15120f"), {"D": 2}), D=4)


def vetement(o, w=7.0, h=1.5, p=5.0, g=3):
    """Vêtement en boule."""
    with o.piece("habit%d" % g): o.coussin((-w / 2, 0, -p / 2), (w / 2, h, p / 2), avec(camo, g), 0.9, D=3.4)


def radio(o, couchee=False):
    """Poste de campagne : façade à cadran et boutons, combiné sur le côté ; 8 x 5,6 x 4,4."""
    m = avec(tole_mil, 7, 0.7)
    def face(T):
        m(T); contour(T, 0.25, 0.10, 0.5); T.mettre(T.rect(0.7, 0.7, 3.4, 2.5, 0.1), "#17191a", 1, haut=-0.06, rond=0.05); T.mettre(T.rect(0.85, 0.85, 3.25, 2.35, 0.05), "#cdbf8c", 0.95)
        for i in range(7): T.mettre(T.trait(1.05 + 0.33 * i, 1.0, 1.05 + 0.33 * i, 1.35 + 0.15 * (i % 2)) - 0.03, "#3b362a", 0.8)
        T.mettre(T.trait(2.05, 2.3, 2.7, 1.15) - 0.05, "#8e2f26", 1)
        for x, y, r in ((4.5, 1.4, 0.62), (6.4, 1.4, 0.62), (4.3, 3.2, 0.36), (5.4, 3.2, 0.36), (6.5, 3.2, 0.36)): T.mettre(T.disque(x, y, r), "#1c1e1d", 1, haut=0.16, rond=0.2, brillant=0.4); T.mettre(T.trait(x, y, x + r * 0.6, y - r * 0.6) - 0.05, "#d8d3bd", 0.9)
        for i in range(5): T.mettre(T.rect(0.8, 3.0 + 0.36 * i, 3.3, 3.16 + 0.36 * i), "#101211", 0.9)
        pochoir(T, "R-7", 5.6, 4.55, 0.5)
    with o.piece("radio%d" % couchee):
        o.boite((-4.0, 0, -2.2), (4.0, 5.6, 2.2), m, "agdhr" + ("b" if couchee else ""), a=(face, {"D": 7}), r=(m, {"D": 2.5}), D=3.5)
        o.barre((-2.6, 6.1, 0), (2.6, 6.1, 0), 0.7, 0.35, avec(plastique, "#1e201e", 9), "ahr", D=4)
        if not couchee: o.barre((3.4, 5.6, -1.6), (3.9, 13.6, -1.9), 0.18, 0.18, avec(acier, "#4b4f4c", 10), "ah", haut=(0, 0, 1), D=4)


def combine(o):
    """Combiné téléphonique noir et son cordon."""
    n = avec(plastique, "#1b1d1c", 11, 0.3)
    with o.piece("combine"):
        o.boite((-2.1, 0.45, -0.4), (2.1, 1.0, 0.4), n, "agdh", D=5); o.boite((-2.4, 0, -0.55), (-1.3, 0.8, 0.55), n, "agdh", D=5, cle="cb"); o.boite((1.3, 0, -0.55), (2.4, 0.8, 0.55), n, "agdh", D=5, cle="cb")


def carte(o, w=12.0, h=8.5, D=6.0):
    """Carte d'état-major : relief, forêts, rivière, routes, quadrillage, annotations au crayon rouge. Un coin se relève."""
    def f(T):
        papier(T, "#d8cfa9", 131, 0.2); q = bruit3(P3(T.s * 0.20, T.t * 0.20, 3.1), 1, 7, 4); T.c = mel(T.c, hexa("#93a673"), 0.85 * lisse(0.50, 0.53, q)); T.c = mel(T.c, hexa("#c0a478"), 0.6 * lisse(0.42, 0.38, q))
        T.c = mel(T.c, hexa("#8a6b45"), 0.55 * T.m(np.abs((q * 17) % 1 - 0.5) * 0.7 - 0.05)); y = T.h_ * (0.56 + 0.20 * np.sin(T.s * 0.55) + 0.05 * np.sin(T.s * 1.7)); T.mettre(np.abs(T.t - y) * 0.8 - 0.16, "#6d97ab", 0.95)
        for a in ((0, 2.2, 5.2, 3.6), (5.2, 3.6, 8.0, 2.0), (8.0, 2.0, 12.0, 2.8), (5.2, 3.6, 6.4, 8.5)): T.mettre(T.trait(*a) - 0.09, "#f0e6c2", 1); T.mettre(np.abs(T.trait(*a) - 0.12) - 0.03, "#7a4a33", 0.8)
        for i in range(1, 6): T.mettre(np.abs(T.s - T.w * i / 6) - 0.02, "#5c6b72", 0.5); T.mettre(np.abs(T.t - T.h_ * i / 5) - 0.02, "#5c6b72", 0.5)
        for x, y in ((3.4, 3.0), (3.9, 3.3), (8.2, 2.3), (8.6, 2.7), (8.0, 2.8), (6.2, 6.4)): T.mettre(T.rect(x, y, x + 0.26, y + 0.22), "#3a3834", 0.95)
        T.mettre(np.abs(T.disque(8.3, 2.5, 1.05)) - 0.07, "#b0302a", 0.95); T.mettre(T.trait(4.2, 6.8, 7.4, 3.5) - 0.07, "#b0302a", 0.95); T.mettre(T.trait(7.4, 3.5, 6.75, 3.6) - 0.07, "#b0302a", 0.95); T.mettre(T.trait(7.4, 3.5, 7.25, 4.15) - 0.07, "#b0302a", 0.95)
        T.mettre(T.croix(3.6, 3.2, 0.5, 0.12), "#b0302a", 0.0); e = np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)); T.mettre(e - 0.28, "#e3dcc0", 0.95); T.mettre(np.abs(e - 0.30) - 0.03, "#4c4a42", 0.8)
        for i in (1, 2): T.h -= 0.05 * np.exp(-((T.s - T.w * i / 3) / 0.10) ** 2)
    with o.piece("carte%d" % w): o.plan([(-w / 2, 0.05, -h / 2), (w / 2, 0.05, -h / 2), (w / 2, 0.05, h / 2), (-w / 2, 0.05, h / 2)], f, D=D, double=False)


def flacon(o, v=0):
    c, b = (("#b5672a", "#e2e0d8"), ("#dcdad2", "#3f6f8c"), ("#5b3a22", "#22262a"))[v]
    def f(T): plastique(T, c, 141 + v, 0.35); T.mettre(np.maximum(np.abs(T.t - T.h_ * 0.55) - T.h_ * 0.26, -9 + 0 * T.t), "#eceae2", 0.95); T.mettre(np.abs(T.t - T.h_ * 0.42) - 0.09, "#3c6a86", 0.9)
    with o.piece("flacon%d" % v):
        o.cylindre((0, 0, 0), (0, 1, 0), [(0.75, 1.9), (0.75, 0)], 5, f, D=6); o.cylindre((0, 1.9, 0), (0, 1, 0), [(0.62, 0.6), (0.62, 0)], 5, avec(plastique, b, 144), haut=avec(plastique, b, 144), D=5)


def rouleau(o):
    """Rouleau de bande."""
    def f(T): papier(T, "#e4e1d6", 146, 0.1); T.c *= (0.94 + 0.08 * bruit3(P3(T.s * 0.5, T.t * 9, 1), 1, 3, 1))[..., None]
    def b(T): papier(T, "#dedacd", 147, 0.1); r = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); T.mettre(np.abs((r * 4.2) % 1 - 0.5) * 0.24 - 0.05, "#b3ae9e", 0.6); T.mettre(r - 0.22, "#6f6a5c", 0.9)
    with o.piece("rouleau"): o.cylindre((0, 0, 0), (0, 1, 0), [(1.05, 1.5), (1.05, 0)], 6, f, haut=b, bas=b, D=5)


def boite_med(o, v=0, faces="agdhr"):
    """Petite boîte de médicaments ou de gants."""
    c = ("#3f7d5c", "#3d6f96", "#c07c34")[v]
    def f(T): papier(T, "#e6e4dc", 151 + v, 0.08); T.mettre(T.h_ - T.t - T.h_ * 0.30, c, 0.95); T.ombre_bord(0.10, 0.25)
    def d(T): papier(T, "#e6e4dc", 151 + v, 0.08); T.mettre(T.rect(0, 0, 0.75, T.h_), c, 0.95); lignes(T, 1.0, 0.3, T.w - 0.3, T.h_ - 0.2, 0.42, "#565b60", g=v, ep=0.14)
    with o.piece("med%d" % v): o.boite((-1.9, 0, -1.1), (1.9, 1.5, 1.1), f, faces, h=(d, {"D": 6}), D=5)


def compresses(o, w=7.0, h=5.0, g=1):
    """Sachets de compresses et plaquettes de comprimés, à plat."""
    def f(T):
        vide(T); r = np.random.default_rng(g + 40)
        for i in range(8):
            x, y, a = r.uniform(1.0, T.w - 1.0), r.uniform(0.9, T.h_ - 0.9), r.uniform(-0.8, 0.8); c, s = math.cos(a), math.sin(a); u, v = (T.s - x) * c + (T.t - y) * s, -(T.s - x) * s + (T.t - y) * c
            if i % 3 == 2:
                pose(T, np.maximum(np.abs(u) - 0.95, np.abs(v) - 0.50), "#b9bdc0", haut=0.04, rond=0.04)
                for k in range(8): T.mettre(np.hypot(u + 0.72 - 0.48 * (k % 4), v - 0.24 + 0.48 * (k // 4)) - 0.15, "#e8e6de", 1, haut=0.07, rond=0.1)
            else:
                pose(T, np.maximum(np.abs(u) - 0.85, np.abs(v) - 0.85), "#eceae3", haut=0.04, rond=0.05); T.mettre(np.maximum(np.abs(u) - 0.85, np.abs(v + 0.55) - 0.14), ("#3f7d5c", "#3d6f96")[i % 2], 0.9); T.mettre(np.abs(np.maximum(np.abs(u) - 0.70, np.abs(v) - 0.70)) - 0.03, "#c5c2b8", 0.7)
    with o.piece("compresses%d" % g): o.plan([(-w / 2, 0.08, -h / 2), (w / 2, 0.08, -h / 2), (w / 2, 0.08, h / 2), (-w / 2, 0.08, h / 2)], f, D=6)


# ------------------------------------------------------------------------------------------------ caisses militaires
def caisse_bois(o, w=17.0, h=7.4, p=9.6, contenu=0, couvercle=None, fond=False, creux=2.6, g=0):
    """Caisse de bois peinte en vert, cornières d'acier, poignées de corde ; centre au sol. couvercle : angle d'ouverture autour de l'arête arrière."""
    vert = avec(bois, "#6a7150", "#50573b", 161 + g, "s", 2.5, 0.35, 0.5)
    def ferrures(T):
        for a in (0, T.w - 1.0): T.mettre(T.rect(a, 0, a + 1.0, T.h_), "#4a4f49", 1, haut=0.06, rond=0.06); [T.vis(a + 0.5, y, 0.17, "#7b807a") for y in (0.9, T.h_ - 0.9)]
    def face(T):
        vert(T); ferrures(T); pochoir(T, "LOT 14" if g == 0 else "LOT 27", T.w * 0.36, T.h_ * 0.36, 1.15); T.mettre(T.rect(1.8, T.h_ * 0.62, T.w * 0.62, T.h_ * 0.70), "#cbc5a6", 0.65)
        d = T.rect(T.w * 0.70, T.h_ * 0.26, T.w * 0.70 + 2.6, T.h_ * 0.26 + 2.6); T.mettre(np.abs(d) - 0.10, "#cbc5a6", 0.75); T.mettre(T.poly([(T.w * 0.70 + 1.3, T.h_ * 0.26 + 0.35), (T.w * 0.70 + 2.2, T.h_ * 0.26 + 2.2), (T.w * 0.70 + 0.4, T.h_ * 0.26 + 2.2)]), "#cbc5a6", 0.7)
    def bout(T): vert(T); ferrures(T); T.mettre(T.rect(T.w * 0.28, 1.6, T.w * 0.72, 2.3, 0.2), "#3c412d", 1, haut=0.12, rond=0.1); cable(T, [(T.w * 0.32, 2.0), (T.w * 0.40, 3.6), (T.w * 0.60, 3.6), (T.w * 0.68, 2.0)], 0.45, "#a08a5c", decoupe=False)
    def dedans(T): bois(T, "#8c7753", "#6c5a3d", 165, "s", 2.5, 0.4, 0.1); T.c *= (1 - 0.55 * T.t / T.h_)[..., None]
    def munitions(T):
        T.fond("#1c1a13"); r = np.random.default_rng(6); n = 3
        for i in range(n):
            x = 0.5 + i * (T.w - 1.0) / n
            for j in range(2):
                y = 0.45 + j * (T.h_ - 0.9) / 2; a, b = x + (T.w - 1.0) / n - 0.3, y + (T.h_ - 0.9) / 2 - 0.3
                if (i, j) == (1, 1): T.mettre(T.rect(x, y, a, b), "#2a2519", 1); [T.mettre(T.rect(x + 0.2 + 0.62 * k, y + 0.3, x + 0.62 + 0.62 * k, b - 0.4, 0.08), LAITON, 1, haut=0.10, rond=0.15) for k in range(int((a - x) / 0.62))]; continue
                T.mettre(T.rect(x, y, a, b, 0.10), "#5a6343", 1, haut=0.10, rond=0.10); T.mettre(np.abs(T.rect(x + 0.9, y + 1.1, a - 0.9, b - 1.1, 0.15)) - 0.11, "#878c7c", 0.95, haut=0.08, rond=0.06); T.mettre(T.rect(x + 0.5, y + 0.35, x + 2.2, y + 0.58), "#c5a545", 0.8)
    def equipement(T):
        camo(T, 8); T.ombre_bord(0.45, 1.2)
        for x, y, a, b, c in ((1.2, 1.0, 6.0, 4.6, "#5a5b41"), (7.2, 3.2, 12.2, 7.8, "#4a5038"), (11.4, 0.8, 15.2, 3.4, "#6c6647")): T.mettre(T.rect(x, y, a, b, 0.4), c, 1, haut=0.25, rond=0.4); T.mettre(np.abs(T.t - (y + b) / 2) - 0.14 + 9 * ((T.s < x) | (T.s > a)), "#2b2d22", 0.85, haut=0.05, rond=0.05)
    x, z = w / 2, p / 2
    with o.piece("caisse%d%d%d" % (g, contenu, fond)):
        o.boite((-x, 0, -z), (x, h, z), face, "agdr" + ("b" if fond else ""), g=(bout, {"cle": ("cbout", g)}), d=(bout, {"cle": ("cbout", g)}), r=(vert, {"D": 2}), b=(vert, {"D": 2.5}), D=4.2)
        retourner(o.boite((-x + 0.7, h - creux, -z + 0.7), (x - 0.7, h, z - 0.7), dedans, "agdr", D=2.2))
        o.plan([(-x + 0.7, h - creux, -z + 0.7), (x - 0.7, h - creux, -z + 0.7), (x - 0.7, h - creux, z - 0.7), (-x + 0.7, h - creux, z - 0.7)], equipement if contenu else munitions, D=4.5)
        chant = avec(bois, "#6f7654", "#545b3f", 167, "s", 0, 0.3, 0.6)                             # épaisseur des planches
        for a, b, c, d in ((-x, -z, x, -z + 0.7), (-x, z - 0.7, x, z), (-x, -z + 0.7, -x + 0.7, z - 0.7), (x - 0.7, -z + 0.7, x, z - 0.7)): o.plan([(a, h, b), (c, h, b), (c, h, d), (a, h, d)], chant, D=3)
        if couvercle is not None:
            with o.place(0, h, -z, rx=-couvercle): couvercle_bois(o, w, p, g)


def couvercle_bois(o, w=17.0, p=9.6, g=0):
    """Couvercle, charnière en (0, 0, 0), vers l'avant."""
    vert = avec(bois, "#6a7150", "#50573b", 171 + g, "s", 2.5, 0.35, 0.5); x = w / 2
    def dessus(T): vert(T); [T.mettre(T.rect(a, 0, a + 1.2, T.h_), "#565d40", 1, haut=0.12, rond=0.08) for a in (1.6, T.w - 2.8)]; pochoir(T, "MUNITIONS" if g == 0 else "MATERIEL", T.w / 2, T.h_ * 0.5, 1.1)
    def dessous_(T): bois(T, "#8c7753", "#6c5a3d", 172, "s", 2.5, 0.4, 0.2); [T.mettre(T.rect(a, 0.4, a + 1.2, T.h_ - 0.4), "#7a6746", 1, haut=0.12, rond=0.08) for a in (1.6, T.w - 2.8)]
    with o.piece("couv%d" % g): o.boite((-x, 0, 0), (x, 0.8, p), vert, "agdr", h=(dessus, {"D": 4}), b=(dessous_, {"D": 3}), D=3)


@meuble("caisses_militaires_renversees", (2, 1, 2), matiere="bois", noms=("Caisses militaires renversées", "Spilled Military Crates", "Опрокинутые военные ящики"))
def caisses_militaires_renversees(o):
    with o.place(19.0, 0, 8.0, ry=-7): caisse_bois(o, contenu=1, couvercle=104, g=1)
    with o.place(11.0, 0, 17.6, ry=17):                                                             # la seconde, basculée vers nous
        with o.place(0, 0, 0, rx=78, sol=0): caisse_bois(o, contenu=0, fond=True, creux=3.4)
    with o.place(22.4, 0, 23.6, ry=82, sol=0): couvercle_bois(o, 15.0, 8.6, 0)
    with o.place(9.4, 0, 26.0, ry=-24): caisse_mun(o)
    with o.place(16.6, 0, 25.0, ry=38, rz=90, sol=0): caisse_mun(o, "agdhrb")
    with o.place(3.4, 0, 27.6, ry=30): boite_cart(o, 0)
    with o.place(8.2, 0, 30.4, ry=-20): boite_cart(o, 1)
    with o.place(26.4, 0.8, 22.4, ry=-20): casque(o)
    with o.place(16.4, 0, 29.8, ry=8): bande(o)
    with o.place(4.6, 0, 22.8, ry=70): douilles(o, g=1)
    with o.place(3.0, 0, 24.0, ry=-35): chargeur(o)
    with o.place(27.2, 7.4, 6.4, ry=25, rz=0): vetement(o, 5.6, 1.2, 4.4)
    o.solide((9.6, 0, 2.4, 28.4, 7.6, 13.6), (1.6, 0, 11.6, 20.6, 9.8, 23.2), (6.6, 0, 24, 19.4, 3.4, 28))


# ------------------------------------------------------------------------------------------------ cartons médicaux
def carton_med(o, v=0, w=8.0, h=6.0, p=8.0, rabats=(40, 105, 60, 120), fond=False):
    """Carton blanc ouvert, bandeau vert à croix blanche ; centre au sol."""
    C = "#cfcdc4"
    def ext(T):
        carton(T, C, 181 + v, 0.10); T.mettre(np.abs(T.t - T.h_ * 0.50) - 1.05, "#3f7d5c", 0.95); cx = T.w * 0.24; T.mettre(T.croix(cx, T.h_ * 0.50, 0.72, 0.46), "#e8e6de", 1); lignes(T, T.w * 0.42, T.h_ * 0.38, T.w * 0.90, T.h_ * 0.64, 0.42, "#dfe5dc", 0.9, 3 + v, 0.15, 0)
        T.ombre_bord(0.14, 0.4); T.usure("#a89d86", 0.6, 0.22, 183, 1.0)
    def inte(T): carton(T, "#a7a294", 184, 0.05); T.c *= (1 - 0.5 * T.t / T.h_)[..., None]
    def rab(T): carton(T, C, 185, 0.08); T.mettre(T.h_ - T.t - 0.10, "#8d8776", 0.5)
    def cont(T):
        T.fond("#2a2822"); r = np.random.default_rng(15 + v)
        for k in range(10):
            a = r.uniform(-0.6, 0.6); cx, cy = r.uniform(0.15, 0.85) * T.w, r.uniform(0.15, 0.85) * T.h_; c, s = math.cos(a), math.sin(a); x, y = (T.s - cx) * c + (T.t - cy) * s, -(T.s - cx) * s + (T.t - cy) * c; d = np.maximum(np.abs(x) - 1.7, np.abs(y) - 1.1)
            T.mettre(d - 0.10, "#15140f", 0.45); T.mettre(d, ["#e6e4dc", "#dfe3e0", "#d9d5c8"][k % 3], 1, haut=0.08, rond=0.1); T.mettre(np.maximum(d, np.abs(y - 0.55) - 0.28), ["#3f7d5c", "#3d6f96", "#c07c34"][k % 3], 0.95)
    x, z = w / 2, p / 2
    with o.piece("cmed%d%d" % (v, fond)):
        o.boite((-x, 0, -z), (x, h, z), ext, "agdr" + ("b" if fond else ""), D=4.4, b=(rab, {"D": 2}))
        retourner(o.boite((-x + 0.05, 1.0, -z + 0.05), (x - 0.05, h, z - 0.05), inte, "agdr", D=2))
        o.plan([(-x, h - 1.4, -z), (x, h - 1.4, -z), (x, h - 1.4, z), (-x, h - 1.4, z)], cont, D=5)
        for (a, l, dx, dz, ry), ang in zip((("a", w, 0, z, 0), ("d", p, x, 0, 90), ("r", w, 0, -z, 180), ("g", p, -x, 0, 270)), rabats):
            with o.place(dx, h, dz, ry=ry):
                with o.place(0, 0, 0, rx=ang): o.plan([(-l / 2, p * 0.44, 0), (l / 2, p * 0.44, 0), (l / 2, 0, 0), (-l / 2, 0, 0)], rab, D=3, double=True, cle=("rabm", a in "gd"))


@meuble("cartons_medicaux_eventres", (1, 1, 1), matiere="carton", noms=("Cartons médicaux éventrés", "Torn Medical Boxes", "Разорванные медицинские коробки"))
def cartons_medicaux_eventres(o):
    with o.place(5.4, 0, 5.4, ry=11): carton_med(o, 0, 7.0, 6.2, 6.6, (106, 60, 40, 22))
    with o.place(11.3, 0, 8.6, ry=20, rx=90, sol=0): carton_med(o, 1, 5.6, 5.4, 5.2, (18, 30, 98, 66), True)
    with o.place(11.6, 0, 14.0, ry=0): compresses(o, 7.4, 3.6)
    with o.place(3.4, 0, 12.0, ry=-30): boite_med(o, 0)
    with o.place(6.8, 0, 14.4, ry=18): boite_med(o, 1)
    with o.place(13.6, 0, 3.0, rx=90, ry=30, sol=0): rouleau(o)
    with o.place(8.8, 0, 12.0, rx=90, ry=-40, sol=0): flacon(o, 0)
    with o.place(2.2, 0, 14.8): flacon(o, 1)
    o.solide((1, 0, 1.6, 9.4, 6.4, 9.4), (9, 0, 5, 15.4, 5.8, 11.6))


# ------------------------------------------------------------------------------------------------ casiers
def corps_casier(o, z0=0.5, z1=9.3, dessous=False, portes=(103, 34), vide_=False):
    """Vestiaire de caserne à deux portes, 13 x 29,5 ; intérieur : étagère, tringle, treillis pendu, bottes."""
    m = avec(tole_mil, 3, 0.7); D_ = avec(tole_mil, 4, 0.2, "#505842")
    def flanc(T): m(T); contour(T, 0.6, 0.10, 0.25); T.h -= 0.12 * np.exp(-((T.s - 4) ** 2 + (T.t - 17) ** 2) / 4.0)
    o.boite((1.5, 0, z0), (14.5, 29.5, z1), flanc, "gdhr" + ("b" if dessous else ""), h=(avec(tole_mil, 5, 0.6), {}), r=(m, {"D": 2}), b=(m, {"D": 2}), D=3)
    for a, b, c, d in ((1.5, 0, 14.5, 1.3), (1.5, 29.0, 14.5, 29.5), (1.5, 1.3, 2.0, 29.0), (14.0, 1.3, 14.5, 29.0)): o.boite((a, b, z1 - 0.1), (c, d, z1), m, "a", D=3)
    def fond(T): D_(T); T.ombre_bord(0.45, 1.6)
    retourner(o.boite((2.0, 1.3, z0 + 0.3), (14.0, 29.0, z1 - 0.1), (fond, {"ao": 0.6}), "gdrhb", D=2.2))
    o.boite((2.0, 22.6, z0 + 0.3), (14.0, 23.1, z1 - 0.6), m, "ah", b=(D_, {"D": 1.6}), D=3)
    def battant(ch):
        def dehors(T):
            m(T); contour(T, 0.35, 0.10, 0.4)
            for i in range(5): T.mettre(T.rect(1.3, 2.0 + 0.62 * i, T.w - 1.3, 2.3 + 0.62 * i, 0.12), "#1c1f17", 0.95, haut=-0.08, rond=0.05)
            pochoir(T, ch, T.w / 2, 7.2, 1.2); T.mettre(T.rect(T.w - 1.25, 13.2, T.w - 0.65, 15.4, 0.12), "#7c8174", 1, haut=0.14, rond=0.1)
        def interieur(T):
            m(T); T.c *= 0.86; contour(T, 0.7, 0.12, 0.4)
            if ch == "07": T.mettre(T.rect(1.5, 5.0, 4.6, 9.0), "#cfd6d8", 1, haut=0.03); T.mettre(T.rect(1.5, 5.0, 4.6, 9.0) + 0.25, "#7f8f98", 0.8); T.mettre(T.rect(1.7, 10.2, 4.3, 13.6), "#d8d1b8", 1, haut=0.03); lignes(T, 1.9, 10.5, 4.1, 13.3, 0.45, ep=0.14)
        return dehors, interieur
    L, H = 6.2, 27.4
    for s, ch, ang in ((1, "07", portes[0]), (-1, "08", portes[1])):                                   # charnières aux deux bords
        de, dd = battant(ch); x0 = 1.8 if s > 0 else 14.2
        with o.place(x0, 1.4, z1, ry=-s * ang):
            lo, hi = ((0, 0, 0), (L, H, 0.4)) if s > 0 else ((-L, 0, 0), (0, H, 0.4)); o.boite(lo, hi, m, "arh" + ("d" if s > 0 else "g"), a=(de, {"D": 4}), r=(dd, {"D": 3.4}), D=3)
    zc = (z0 + z1) / 2
    if not vide_:
        with o.place(5.4, 23.1, zc, ry=20): casque(o)
        with o.place(11.2, 23.1, zc, ry=8): caisse_mun(o, "agdh")
        def veste(T):
            camo(T, 12); w = T.w; T.mettre(np.abs(T.s - w / 2) - 0.06, "#23261b", 0.8, haut=-0.05, rond=0.05)
            for a in (0.14, 0.58): T.mettre(np.abs(T.rect(w * a, 3.2, w * (a + 0.28), 5.4, 0.1)) - 0.06, "#2b2f21", 0.75); T.mettre(T.rect(w * a, 3.2, w * (a + 0.28), 3.8, 0.1), "#4b5038", 0.5, haut=0.06, rond=0.06)
            T.mettre(T.poly([(w * 0.34, 0), (w * 0.66, 0), (w * 0.5, 2.2)]), "#1e2018", 0.9); T.mettre(T.rect(w * 0.62, 2.5, w * 0.86, 2.95), "#cbc5a6", 0.75)
        o.barre((2.0, 21.4, zc), (14.0, 21.4, zc), 0.4, 0.4, avec(acier, "#7f847d", 12), "ah", D=3)
        with o.place(5.6, 9.8, zc, ry=9): o.boite((-2.7, 0, -1.3), (2.7, 11.2, 1.3), veste, "agdh", D=3.6)
        with o.place(5.0, 1.3, zc + 0.2, ry=-14): botte(o)
        with o.place(7.6, 1.3, zc - 0.2, ry=12): botte(o)
    with o.place(11.0, 1.3, zc, ry=-10): vetement(o, 5.0, 1.6, 5.0)


@meuble("casier_militaire_ouvert", (1, 2, 1), matiere="metal", noms=("Casier militaire ouvert", "Open Military Locker", "Открытый армейский шкафчик"))
def casier_militaire_ouvert(o):
    corps_casier(o); page(o, 6.6, 0.10, 12.6, 24, 0)
    with o.place(11.4, 0, 13.0, ry=52): chargeur(o)
    o.solide((1.5, 0, 0.5, 14.5, 29.5, 9.4), (0.4, 1.4, 9.4, 2.2, 28.8, 15.6))


@meuble("casier_militaire_tombe", (1, 1, 2), matiere="metal", noms=("Casier militaire tombé", "Fallen Military Locker", "Упавший армейский шкафчик"))
def casier_militaire_tombe(o):
    with o.place(0, 0, 0.6, ry=2.5, pivot=(8, 0, 15)):
        with o.place(0, 0, 0, rz=-2, pivot=(14, 0, 0)):
            with o.place(0, 0, 29.6, rx=-90, sol=0): corps_casier(o, 0.5, 9.0, dessous=True, portes=(86, 93), vide_=True)       # sur le dos, le pied vers nous
    with o.place(7.6, 5.6, 13.4, ry=12): vetement(o, 8.4, 3.0, 9.0, 12)
    with o.place(10.6, 5.4, 22.6, ry=-20): vetement(o, 5.6, 2.2, 6.4, 5)
    with o.place(5.4, 0, 21.4, ry=-24, rx=-90, sol=5.6): botte(o)
    with o.place(5.2, 0, 25.6, ry=38, rx=-90, sol=4.0): botte(o)
    with o.place(9.4, 6.6, 4.4, ry=30, rx=14): casque(o)
    with o.place(10.8, 5.6, 27.0, ry=64, rx=10): caisse_mun(o, "agdhr")
    page(o, 4.6, 6.4, 8.6, 35, 0, courbe=0.8)
    o.solide((1.2, 0, 0.8, 14.8, 9.4, 30.4), (0.8, 9.4, 1.6, 2.4, 15.4, 29))


# ------------------------------------------------------------------------------------------------ bureau militaire
def corps_militaire(o, dessous=False):
    """Bureau de campagne : plateau à tapis de caoutchouc, deux caissons d'acier vert ; 31,4 x 12 x 14,6."""
    m = avec(tole_mil, 13, 0.8); som = avec(tole, "#23251f", 14, 0)
    def tapis(T):
        T.fond("#272b26"); voile(T, 0.10, 15, 0.12); T.grain(0.05, 5, 16); e = np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)); T.mettre(e - 0.55, "#767c5f", 0.95, haut=0.05, rond=0.1); T.mettre(np.abs(e - 0.60) - 0.05, "#0f110e", 0.8)
        for x in (0.28, T.w - 0.28):
            for y in (0.28, T.h_ - 0.28): T.vis(x, y, 0.15, "#9a9f8c")
        for a in ((7, 11.4, 11.5, 12.2), (20, 11.0, 23, 10.4)): T.mettre(T.trait(*a) - 0.03, "#525a50", 0.6)
        poussiere(T, 0.08, 17)
    o.boite((0.3, 11, 0.7), (31.7, 12.1, 15.3), m, "agdhr" + ("b" if dessous else ""), h=(tapis, {"D": 4}), b=(m, {"D": 2}))
    def face(T):
        m(T); y = 0.45
        for i, h in enumerate((2.7, 2.7, 3.6)):
            d = T.rect(0.45, y, T.w - 0.45, y + h, 0.10); rainure(T, d, 0.16); T.h += 0.06 * T.m(d); T.c *= (1 + 0.06 * T.m(d))[..., None]; pochoir(T, "ABC"[i], 1.35, y + h / 2, 0.8); y += h + 0.25
        T.usure("#80603f", 0.5, 0.30, 18, 0.9)
    def cote(T): m(T); contour(T, 0.8, 0.10, 0.35); pochoir(T, "7", T.w - 2.4, 2.6, 1.6)
    for x in (0.9, 22.4):
        o.boite((x, 0.9, 1.6), (x + 8.7, 11, 14.5), cote, "agdr" + ("b" if dessous else ""), a=(face, {"D": 5, "cle": ("bmil", "f")}), r=(m, {"D": 2, "cle": ("bmil", "r")}), b=(som, {"D": 1.6}), D=3, cle="bmil_c")
        for y in (9.35, 6.40, 3.0): poignee(o, x + 4.9, y, 14.5, 2.6, "#8f9484")
        for a in (x + 0.3, x + 6.9):
            for z in (2.2, 12.4): o.boite((a, 0, z), (a + 1.5, 0.9, z + 1.5), som, "agd", D=2, cle="pied")
    o.boite((9.6, 4.2, 2.0), (22.4, 11, 2.5), m, "ar", D=2.2)


@meuble("bureau_militaire", (2, 1, 1), matiere="metal", noms=("Bureau militaire", "Military Desk", "Военный стол"))
def bureau_militaire(o):
    corps_militaire(o)
    with o.place(6.0, 12.1, 4.8, ry=10): radio(o)
    with o.place(7.4, 12.1, 10.4, ry=-24): combine(o)
    with o.place(17.4, 12.1, 9.6, ry=-5): carte(o)
    with o.place(27.6, 12.1, 4.4, ry=-150): lampe(o)
    with o.place(26.6, 12.1, 11.2, ry=-14): pile_dossiers(o, 1.8, 1, 4.6, "agdh")
    with o.place(12.6, 12.15, 4.2, ry=30): chargeur(o)
    o.solide((0.3, 11, 0.7, 31.7, 12.1, 15.3), (0.9, 0, 1.6, 9.6, 11, 14.8), (22.4, 0, 1.6, 31.1, 11, 14.8), (1.8, 12.1, 2.2, 10.4, 16, 7.6))


@meuble("bureau_militaire_renverse", (2, 1, 1), matiere="metal", noms=("Bureau militaire renversé", "Overturned Military Desk", "Опрокинутый военный стол"))
def bureau_militaire_renverse(o):
    with o.place(0, 0, -1.2, ry=-3.5, pivot=(16, 0, 7.0)):
        with o.place(0, 0, -14.6, rx=85, pivot=(16, 0, 15.3), sol=0): corps_militaire(o)            # sur la tranche avant, plateau vers nous
    with o.place(6.4, 0, 15.0, ry=22, rz=88, sol=0):
        with o.place(0, -2.8, 0): radio(o, True)
    with o.place(20.6, 0, 14.4, ry=12): carte(o, 10.4, 6.6)
    with o.place(12.8, 0, 14.8, ry=-52): combine(o)
    page(o, 28.4, 0.14, 14.8, -30, 0); page(o, 15.4, 0.20, 13.8, 40, 2, courbe=0.7)
    with o.place(29.2, 0, 13.4, ry=70): chargeur(o)
    o.solide((0.6, 0, 0.4, 31.4, 14.8, 12.4))


# ------------------------------------------------------------------------------------------------ armoire à fusils
def fusil(o):
    """Fusil à crosse de bois, debout, crosse en bas ; 21 de haut, plaqué contre z = 0."""
    bo = avec(bois, "#7d5a38", "#573a21", 191, "t", 0, 0.6, 0.5); ac = avec(tole, "#2c2f31", 192, 0.7, nu="#6f7478", brille=0.25)
    with o.piece("fusil"):
        o.plan([(-0.5, 5.6, 0.9), (0.9, 5.6, 0.9), (1.7, 0, 0.9), (-0.9, 0, 0.9)], bo, D=5)                                # crosse
        o.plan([(0.9, 5.6, 0.9), (0.9, 5.6, 0), (1.7, 0, 0), (1.7, 0, 0.9)], bo, D=4); o.plan([(-0.5, 5.6, 0), (-0.5, 5.6, 0.9), (-0.9, 0, 0.9), (-0.9, 0, 0)], bo, D=4)
        o.boite((-0.7, 5.6, 0), (0.9, 10.4, 1.0), ac, "agd", D=5); o.boite((-0.55, 10.4, 0.1), (0.55, 16.0, 0.95), bo, "agdh", D=4.5); o.boite((-0.22, 16.0, 0.3), (0.22, 21.6, 0.7), ac, "agdh", D=4)
        with o.place(0.9, 9.4, 0.2, rz=-24): o.boite((0, -1.0, 0), (2.9, 0.1, 0.6), ac, "ahdb", D=5)                          # chargeur
        o.boite((-1.2, 10.6, 0.35), (-0.7, 6.4, 0.65), ac, "ag", D=4)


@meuble("armoire_fusils_ouverte", (1, 2, 1), matiere="metal", noms=("Armoire à fusils forcée", "Forced Rifle Cabinet", "Взломанный оружейный шкаф"))
def armoire_fusils_ouverte(o):
    C = "#4a504c"; m = avec(tole, C, 195, 0.7, nu="#8b908c", sale=0.12); z0, z1 = 0.4, 8.8
    def flanc(T): m(T); contour(T, 0.6, 0.10, 0.25)
    o.boite((1.2, 0, z0), (14.8, 30.5, z1), flanc, "gdhr", h=(m, {}), r=(m, {"D": 2}), D=3)
    for a, b, c, d in ((1.2, 0, 14.8, 0.9), (1.2, 29.9, 14.8, 30.5), (1.2, 0.9, 1.8, 29.9), (14.2, 0.9, 14.8, 29.9)): o.boite((a, b, z1 - 0.1), (c, d, z1), m, "a", D=3)
    def fond(T):
        T.fond("#5a5142"); T.grain(0.08, 3, 197); T.ombre_bord(0.30, 1.2)                                # feutrine : cinq places, traces des fusils partis
        for i in range(5):
            x = 1.35 + 2.42 * i; T.mettre(T.rect(x - 0.70, 1.6, x + 0.70, T.h_ - 0.8, 0.4), "#3d372d", 0.85, haut=-0.06, rond=0.15); T.texte(str(i + 1), x, 0.95, 0.75, "#d8cfae", force=0.9)
    retourner(o.boite((1.8, 7.2, z0 + 0.3), (14.2, 29.9, z1 - 0.1), avec(tole, "#474d49", 198, 0.1), "gdhr", r=(fond, {"D": 4, "ao": 0.45}), D=2))
    def tiroir_(T): m(T); contour(T, 0.4, 0.14, 0.7); pochoir(T, "MUNITIONS", T.w / 2, T.h_ * 0.32, 0.9); T.mettre(T.rect(T.w / 2 - 1.8, T.h_ * 0.60, T.w / 2 + 1.8, T.h_ * 0.74, 0.15), "#1b1e1c", 1, haut=-0.08, rond=0.05)
    o.boite((1.8, 0.9, z1 - 0.7), (14.2, 6.7, z1 - 0.2), m, "a", a=(tiroir_, {"D": 4})); o.boite((1.8, 6.7, z0 + 0.3), (14.2, 7.2, z1 - 0.1), m, "ah", h=(avec(tole, "#363b38", 199, 0.3), {}), D=3)
    def peigne(T):
        m(T)
        for i in range(5): x = 1.35 + 2.42 * i; T.mettre(T.rect(x - 0.45, -1, x + 0.45, T.h_ * 0.6, 0.35), "#121311", 1)
    o.boite((1.8, 21.0, z0 + 0.3), (14.2, 22.2, z0 + 3.4), m, "a", h=(peigne, {"D": 4}), D=4)
    with o.place(8.0, 7.2, z0 + 1.6, rx=-3): fusil(o)
    with o.place(3.4, 7.2, 5.6, ry=70): boite_cart(o, 2)
    with o.place(12.6, 7.2, 5.4, ry=-12): boite_cart(o, 0)
    def grille(T):
        vide(T); d = np.minimum(np.abs((T.s / 1.30) % 1 - 0.5), np.abs((T.t / 1.30) % 1 - 0.5)) * 1.30 - 0.14; pose(T, d, "#6b726e", haut=0.05, rond=0.05); e = np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)) - 0.75
        pose(T, e, C, haut=0.10, rond=0.10); pose(T, T.rect(0, T.h_ * 0.52, T.w, T.h_ * 0.52 + 1.0), C, haut=0.10, rond=0.10); T.c = np.where((e < 0)[..., None], T.c * (0.92 + 0.16 * bruit3(T.P, 1.2, 9, 3))[..., None], T.c)
    L, H = 6.5, 28.6
    with o.place(1.5, 1.2, z1, ry=-101): o.plan([(0, H, 0), (L, H, 0), (L, 0, 0), (0, 0, 0)], grille, D=4.2, double=True, cle="grille")
    with o.place(14.5, 1.2, z1, ry=58, rx=0):                                                          # l'autre, arrachée du gond du haut
        with o.place(0, 0, 0, rz=-7, rx=-5): o.plan([(-L, H, 0), (0, H, 0), (0, 0, 0), (-L, 0, 0)], grille, D=4.2, double=True, cle="grille")
    with o.place(5.4, 0, 12.6, ry=30): douilles(o, 6.0, 4.6, 1)
    with o.place(10.2, 0, 12.4, ry=-34): chargeur(o)
    o.solide((1.2, 0, 0.4, 14.8, 30.5, 8.9), (0.6, 1.2, 8.9, 2.0, 29.8, 15.4))


# ------------------------------------------------------------------------------------------------ établi
def panneau_outils(T):
    """Panneau perforé : scie, marteaux, clés, pinces, tournevis, équerre ; deux silhouettes vides."""
    T.fond("#9c8861"); voile(T, 0.10, 201); T.grain(0.03, 6, 202)
    T.mettre(np.hypot((T.s % 0.95) - 0.475, (T.t % 0.95) - 0.475) - 0.12, "#4d4028", 0.85, haut=-0.04, rond=0.03); T.ombre_bord(0.18, 0.7)
    fer, manche, rouge = "#8e9498", "#8a5f37", "#8f3a2e"
    def forme(d, c, h=0.16, r=0.12): T.mettre(d - 0.10 + 0 * d, "#2d2517", 0.35); T.mettre(d, c, 1, haut=h, rond=r, brillant=0.35 if c == fer else None)
    forme(T.poly([(4.3, 2.0), (11.6, 2.6), (11.6, 3.3), (4.3, 4.8)]), fer, 0.10); [T.mettre(T.poly([(4.6 + 0.42 * i, 4.72 - 0.086 * i), (5.0 + 0.42 * i, 4.64 - 0.086 * i), (4.8 + 0.42 * i, 4.98 - 0.086 * i)]), fer, 1) for i in range(16)]        # scie
    forme(T.rect(1.6, 1.7, 4.5, 5.0, 0.8), manche, 0.24, 0.3); T.mettre(T.rect(2.4, 2.6, 3.7, 4.1, 0.5), "#9c8861", 1); T.mettre(np.hypot((T.s % 0.95) - 0.475, (T.t % 0.95) - 0.475) - 0.12 + 9 * (T.rect(2.4, 2.6, 3.7, 4.1, 0.5) > 0), "#4d4028", 0.85)
    for x, c in ((14.0, fer), (16.6, fer)):                                                              # marteaux
        forme(T.rect(x - 0.22, 2.4, x + 0.22, 7.6, 0.12), manche, 0.2, 0.15); forme(T.rect(x - 1.15, 1.5, x + 0.75, 2.6, 0.15), c, 0.24, 0.2)
    for i in range(6):                                                                                   # clés plates, de la plus grande à la plus petite
        x, h = 19.3 + 1.25 * i, 6.4 - 0.72 * i
        if i == 3: T.mettre(np.abs(T.rect(x - 0.24, 1.9, x + 0.24, 1.9 + h, 0.2)) - 0.05, "#e4ddc4", 0.8); continue
        forme(T.rect(x - 0.17, 2.0, x + 0.17, 1.6 + h), fer, 0.14, 0.1); forme(T.disque(x, 1.95, 0.46), fer, 0.16, 0.15); T.mettre(T.rect(x - 0.17, 1.2, x + 0.17, 1.95), "#9c8861", 1); forme(T.disque(x, 1.75 + h, 0.40), fer, 0.16, 0.15); T.mettre(T.disque(x, 1.75 + h, 0.18), "#5b4d33", 1)
    for i in range(6):                                                                                   # tournevis
        x = 2.2 + 1.35 * i; forme(T.rect(x - 0.10, 9.6, x + 0.10, 12.4), fer, 0.1, 0.08); forme(T.rect(x - 0.30, 7.4, x + 0.30, 9.7, 0.2), (rouge, "#c39a35", rouge, "#2d3134", "#c39a35", rouge)[i], 0.22, 0.2)
    for x in (12.0, 14.6):                                                                               # pinces
        for s in (-1, 1): forme(T.trait(x + 0.12 * s, 10.2, x + 0.62 * s, 13.4) - 0.22, (rouge, "#2f5a7c")[x > 13], 0.18, 0.15)
        forme(T.poly([(x - 0.45, 10.3), (x - 0.12, 8.6), (x + 0.12, 8.6), (x + 0.45, 10.3)]), fer, 0.18, 0.15); T.mettre(T.disque(x, 10.2, 0.20), "#4a4f53", 1)
    forme(np.minimum(T.rect(17.4, 9.2, 18.1, 13.8), T.rect(17.4, 13.1, 22.4, 13.8)), fer, 0.08, 0.06); T.mettre(np.maximum(T.rect(18.0, 13.2, 22.3, 13.4), np.abs((T.s / 0.4) % 1 - 0.5) - 0.12), "#33383c", 0.8)      # équerre
    T.mettre(np.abs(T.disque(25.2, 11.2, 1.75)) - 0.05, "#e4ddc4", 0.75); forme(np.abs(T.disque(25.2, 11.2, 1.75)) - 0.30, "#2c3035", 0.14, 0.15); forme(np.abs(T.disque(25.2, 11.2, 1.15)) - 0.26, "#353a40", 0.14, 0.15)        # rallonge enroulée
    T.mettre(np.abs(T.rect(28.0, 8.4, 28.6, 13.4, 0.1)) - 0.05, "#e4ddc4", 0.75)


@meuble("etabli_outils", (2, 2, 1), matiere="bois", noms=("Établi d'atelier", "Tool Workbench", "Верстак с инструментами"))
def etabli_outils(o):
    ac = avec(tole, "#4d565c", 211, 0.7, sale=0.12)
    def dessus(T):
        bois(T, "#a27a4c", "#744f2c", 212, "s", 3.4, 0.55, 0.5); T.mettre(T.disque(9.5, 8.6, 1.7) + (bruit3(T.P, 0.8, 5, 3) - 0.5) * 2.4, "#2d2013", 0.42); T.mettre(T.disque(20.8, 4.6, 0.9) + (bruit3(T.P, 1.1, 6, 3) - 0.5) * 1.6, "#2d2013", 0.35)
        for a in ((12, 10.4, 15.6, 9.6), (13, 11.5, 14.2, 7.6), (4, 11.8, 6.6, 12.2)): T.mettre(T.trait(*a) - 0.04, "#553a20", 0.7, haut=-0.05)
    ch = avec(bois, "#94703f", "#6d4a29", 213, "s", 0, 0.6, 0.6); o.boite((0.4, 12, 0.6), (31.6, 13.7, 14.6), ch, "agdh", h=(dessus, {"D": 4}), b=(ch, {"D": 1.6}), D=3.5)
    for x in (21.2, 29.6):
        for z in (1.4, 12.4): o.boite((x, 0, z), (x + 1.5, 12, z + 1.5), ac, "agdr", D=3, cle="piedet")
    def tir(T):
        ac(T); y = 0.45
        for h in (2.5, 3.2, 4.6):
            d = T.rect(0.45, y, T.w - 0.45, y + h, 0.10); rainure(T, d, 0.16); T.h += 0.06 * T.m(d); T.c *= (1 + 0.06 * T.m(d))[..., None]; T.mettre(T.rect(T.w / 2 - 2.4, y + 0.45, T.w / 2 + 2.4, y + 1.05, 0.15), "#171a1c", 0.95, haut=-0.08, rond=0.05); y += h + 0.25
    o.boite((1.2, 0, 1.2), (11.4, 12, 13.8), ac, "agdr", a=(tir, {"D": 4}), r=(ac, {"D": 1.6}), D=2.8)
    def tab(T): bois(T, "#8a6a43", "#64472a", 214, "s", 3.2, 0.5, 0.4); poussiere(T, 0.25, 215)
    o.boite((11.4, 2.6, 1.8), (30.8, 3.3, 13.4), ch, "ah", h=(tab, {"D": 2.6}), D=3)
    with o.place(15.6, 3.3, 7.4, ry=8): carton_ouvert(o, 0, 6.6, 4.6, 7.0, (112, 100, 96, 108))
    with o.place(24.8, 3.3, 6.8, ry=-12):                                                                # bidon
        def bid(T): tole(T, "#7c3b2f", 216, 0.7, sale=0.16); T.mettre(np.abs(T.t - T.h_ * 0.5) - 1.0, "#c9c1a4", 0.85); contour(T, 0.25, 0.10, 0.5)
        o.boite((-2.2, 0, -1.5), (2.2, 5.6, 1.5), bid, "agdhr", D=3.6)
    o.boite((0.8, 14.0, 0.2), (31.2, 31.0, 0.8), avec(bois, "#7a5c38", "#5a4025", 217, "s", 0, 0.5, 0.3), "gdh", a=(panneau_outils, {"D": 6.6, "ao": 0.5}), r=(avec(bois, "#8a7550", "#75623f", 225, "s", 0, 0.3, 0.1), {"D": 1.6}), D=3)
    # étau
    fo = avec(tole, "#33505f", 218, 0.8, nu="#8b9296", brille=0.2); me = avec(acier, "#8a8f93", 219)
    with o.place(27.0, 13.7, 11.6, ry=-10):
        o.boite((-1.7, 0, -1.9), (1.7, 0.7, 1.5), fo, "agdhr", D=4); o.boite((-1.1, 0.7, -1.7), (1.1, 2.2, 1.2), fo, "agdr", D=4)
        o.boite((-1.9, 2.2, -1.5), (1.9, 3.9, -0.4), fo, "agdhr", D=4, cle="mors"); o.boite((-1.9, 2.2, 0.7), (1.9, 3.9, 1.8), fo, "agdhrb", D=4, cle="mors")
        o.boite((-0.5, 1.6, 1.8), (0.5, 2.6, 3.4), me, "agdhb", D=4); o.barre((-1.9, 2.1, 3.1), (1.9, 2.1, 3.1), 0.28, 0.28, me, "ahgdb", D=4)
    # caisse à outils et marteau posés
    ro = avec(tole, "#7f3328", 221, 0.8, sale=0.12, brille=0.18)
    def ferm(T): ro(T); T.mettre(np.abs(T.t - 1.35) - 0.07, "#2a120e", 0.85); [T.mettre(T.rect(x - 0.35, 0.9, x + 0.35, 1.9, 0.08), "#a9aeb1", 1, haut=0.10, rond=0.08) for x in (T.w * 0.25, T.w * 0.75)]
    with o.place(6.4, 13.7, 5.0, ry=7):
        o.boite((-4.2, 0, -2.0), (4.2, 3.7, 2.0), ro, "agdhr", a=(ferm, {"D": 5}), D=3.4); o.barre((-2.0, 4.5, 0), (2.0, 4.5, 0), 0.5, 0.4, avec(plastique, "#1d1f21", 222), "ahrb", D=4); [o.boite((x - 0.2, 3.7, -0.2), (x + 0.2, 4.4, 0.2), avec(plastique, "#1d1f21", 222), "agdr", D=3, cle="pg") for x in (-1.9, 1.9)]
    with o.place(16.4, 13.7, 10.2, ry=-28):
        o.boite((-3.2, 0.1, -0.24), (1.9, 0.55, 0.24), avec(bois, "#8a5f37", "#64411f", 223, "s", 0, 0.6, 0.4), "agh", D=5); o.boite((1.9, 0, -1.1), (2.8, 0.95, 0.9), avec(tole, "#6e7478", 224, 0.7, brille=0.3), "agdhr", D=5)
    o.solide((0.4, 12, 0.6, 31.6, 13.7, 14.6), (1.2, 0, 1.2, 11.4, 12, 13.8), (11.4, 2.6, 1.8, 31.1, 8, 13.4), (21.2, 0, 1.4, 31.1, 2.6, 13.9), (0.8, 14, 0, 31.2, 31, 1.2), (24.8, 13.7, 9, 29.2, 17.6, 15.4))


# ------------------------------------------------------------------------------------------------ chariot de soins
BLEU = ("#c9d4d6", "#b7c7cb")


def facade(T, i, x0=0.0, y0=0.0, w=None, h=None):
    """Façade d'un tiroir : poignée creuse, étiquette de couleur."""
    w, h = w or T.w, h or T.h_; T.mettre(T.rect(x0, y0, x0 + w, y0 + h, 0.12), BLEU[i > 1], 1, haut=0.10, rond=0.10); T.mettre(np.abs(T.rect(x0, y0, x0 + w, y0 + h, 0.12)) - 0.06, "#39474c", 0.6)
    T.mettre(T.rect(x0 + w / 2 - 1.9, y0 + 0.45, x0 + w / 2 + 1.9, y0 + 1.05, 0.2), "#4b585c", 0.95, haut=-0.10, rond=0.05); T.mettre(T.rect(x0 + 0.6, y0 + 0.5, x0 + 1.9, y0 + 1.15), ("#3f7d5c", "#3d6f96", "#c07c34", "#8d3a33")[i], 0.95)


def tiroir_soins(o, i, h, prof):
    """Tiroir sorti : façade vers +z en z = 0, caisse derrière, plein de boîtes et de sachets ; bas en y = 0."""
    bl = avec(plastique, "#d9dcd9", 232, 0.2)
    def cont(T):
        T.fond("#8c9699"); T.ombre_bord(0.45, 0.8); r = np.random.default_rng(60 + i)
        for k in range(14):
            x, z, a = r.uniform(0.8, T.w - 0.8), r.uniform(0.6, T.h_ - 0.4), r.uniform(-0.5, 0.5); c, s = math.cos(a), math.sin(a); u, v = (T.s - x) * c + (T.t - z) * s, -(T.s - x) * s + (T.t - z) * c; d = np.maximum(np.abs(u) - 0.95, np.abs(v) - 0.6)
            T.mettre(d - 0.08, "#3b4345", 0.35); T.mettre(d, ["#e8e6de", "#dfe3e4", "#d6c79c", "#e8e6de"][k % 4], 1, haut=0.10, rond=0.1); T.mettre(np.maximum(d, u + 0.40), ["#3f7d5c", "#3d6f96", "#c07c34"][k % 3], 0.95)
    with o.piece("tirs%d" % i):
        o.boite((-4.2, 0, -0.5), (4.2, h, 0), bl, "agdhb", a=(lambda T: (plastique(T, BLEU[i > 1], 235, 0.2), facade(T, i)), {"D": 5}), D=2.6)
        o.boite((-3.9, 0.2, -prof), (3.9, h - 0.5, -0.5), bl, "gdbr", h=(cont, {"D": 5}), D=2.4)


def chariot(o, manque=2, ouvert=1, sortie=4.4):
    """Desserte d'hôpital debout, façade vers +z, centre au sol : quatre tiroirs (un parti, un sorti), plateau à rebord, roulettes ; 9,6 x 16,6 x 8,4."""
    HS = (2.6, 2.6, 3.4, 3.8); Y = [14.8 - sum(HS[:i + 1]) for i in range(4)]
    def tole_(T): tole(T, "#a9b7ba", 231, 0.5, nu="#7f8a8e", sale=0.10, brille=0.15)
    def flanc(T): tole_(T); contour(T, 0.6, 0.10, 0.3); T.mettre(T.rect(T.w / 2 - 1.7, 3.0, T.w / 2 + 1.7, 6.4, 0.25), "#3f7d5c", 1, haut=0.02); T.mettre(T.croix(T.w / 2, 4.7, 1.15, 0.72), "#e8eae6", 1)
    def face(T):
        tole_(T); T.c *= 0.8
        for i, h in enumerate(HS):
            y = 15.0 - (Y[i] + h) + 0.08
            if i == manque:
                T.mettre(T.rect(0.25, y, T.w - 0.25, y + h - 0.16, 0.1), "#1b1f20", 1, haut=-0.2, rond=0.1); T.mettre(T.rect(0.6, y + h - 0.7, T.w - 0.6, y + h - 0.45), "#737d80", 0.9)
            elif i != ouvert: facade(T, i, 0.22, y, T.w - 0.44, h - 0.16)
    g_ = avec(plastique, "#26292b", 233, 0.2); m = tole_
    o.boite((-4.4, 1.6, -3.8), (4.4, 15.0, 3.4), m, "", a=(face, {"D": 5}), g=(flanc, {"D": 4}), d=(lambda T: flanc(T), {"D": 4}), b=(avec(tole, "#5f6a6d", 234, 0.4), {"D": 3}))
    with o.place(0, Y[ouvert], 3.4 + sortie, rx=5): tiroir_soins(o, ouvert, HS[ouvert] - 0.15, sortie)
    def plateau(T): acier(T, "#b9bfc1", 236, "s", 0.3); T.ombre_bord(0.25, 0.6)
    o.boite((-4.8, 15.0, -4.0), (4.8, 15.5, 4.2), m, "agdb", h=(plateau, {"D": 3}), D=3); ch = avec(acier, "#c3c8ca", 237)
    for a, b in (((-4.7, 16.5, 4.0), (4.7, 16.5, 4.0)), ((-4.7, 16.5, 4.0), (-4.7, 16.5, -4.0)), ((4.7, 16.5, 4.0), (4.7, 16.5, -4.0))): o.barre(a, b, 0.32, 0.32, ch, "arh", D=3)
    for x in (-3.4, 3.4):
        for z in (-2.7, 2.4):
            with o.place(x, 0, z):
                with o.piece("roul"): o.boite((-0.38, 0, -0.80), (0.38, 1.6, 0.80), g_, "agdb", D=4)


@meuble("chariot_soins_renverse", (1, 1, 2), matiere="metal", noms=("Chariot de soins renversé", "Overturned Medical Cart", "Опрокинутая медицинская тележка"))
def chariot_soins_renverse(o):
    with o.place(-0.6, 0, 0, ry=8, pivot=(8, 0, 12)):
        with o.place(7.4, 0, 20.4, rx=-90, sol=0): chariot(o)                                         # couché sur le dos, tiroirs vers le haut, roulettes vers nous
    with o.place(10.6, 0, 29.6, ry=-24): tiroir_soins(o, 2, 3.2, 6.0)                                  # le tiroir parti
    with o.place(4.2, 0, 26.6, ry=14): compresses(o, 6.6, 5.6, 2)
    with o.place(3.0, 0, 29.6, ry=-34): boite_med(o, 1)
    with o.place(13.4, 0, 21.0, ry=12): boite_med(o, 0)
    with o.place(6.2, 0, 23.6, rx=90, ry=50, sol=0): flacon(o, 0)
    with o.place(2.0, 0, 23.2): flacon(o, 1)
    with o.place(6.4, 0, 30.8, rx=90, ry=70, sol=0): rouleau(o)
    def haricot(T): acier(T, "#b4babc", 238, "s", 0.4); T.ombre_bord(0.35, 0.5)
    with o.place(13.6, 0, 3.4, ry=60): o.boite((-2.2, 0, -1.2), (2.2, 0.8, 1.2), avec(acier, "#aab0b3", 239), "agdr", h=(haricot, {"D": 5}), D=4)
    o.solide((2.0, 0, 3.6, 12.4, 8.2, 20.4), (6.4, 0, 22.8, 15.2, 3.4, 30.6))
