"""Camp militaire : casier, râtelier, sacs de sable, antenne, parabole."""
from outils_rue2 import *

ka = avec(peinture, KAKI, 121, 0.45, 0.12)


@meuble("casier_militaire", (1, 2, 1), matiere="metal", noms=("Casier militaire", "Military Locker", "Армейский шкафчик"))
def casier_militaire(o):
    def porte(T, i=0):
        ka(T); contour(T, 0.25, 0.12, 0.45); T.h += 0.05 * T.m(T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.5, 0.15)); persiennes(T, 1.5, 1.6, T.w - 1.5, 4.6, 0.75); persiennes(T, 1.5, T.h_ - 4.8, T.w - 1.5, T.h_ - 1.8, 0.75)
        T.mettre(T.rect(1.6, 5.8, T.w - 1.6, 7.4, 0.05), "#cfc9b0", 0.95, haut=0.03); lignes(T, 2.0, 6.05, T.w - 2.0, 7.2, 0.55, "#33362c", g=3 + i, ep=0.2); T.texte("%02d" % (17 + i), T.w / 2, 10.0, 2.2, "#d0cba8", force=0.75)
        x = T.w - 1.0 if i == 0 else 1.0; T.mettre(T.rect(x - 0.4, 13.0, x + 0.4, 15.8, 0.25), "#3b3e33", 1, haut=0.2, rond=0.15); T.crasse(0.18, 122 + i, 0.6, 0.9)
    def flanc(T): ka(T); contour(T, 0.6, 0.10, 0.25)
    o.boite((0.8, 1.2, 1.0), (15.2, 31.0, 13.6), ka, "agdhr", g=(flanc, {"D": 2.5}), d=(flanc, {"D": 2.5}), h=(lambda T: (ka(T), poussiere(T, 0.35, 123)), {"D": 2}), r=(ka, {"D": 1.5}), D=2.5)
    for i, x in enumerate((1.1, 8.05)): o.boite((x, 1.6, 13.6), (x + 6.85, 30.6, 14.2), ka, "agdhb", a=(lambda T, i=i: porte(T, i), {"D": 4.5, "cle": ("porte", i)}), D=2.5, cle="chant")
    for x in (1.2, 13.0): o.boite((x, 0, 1.6), (x + 1.8, 1.2, 13.4), avec(tole, "#2b2d26", 124, 0.2), "agdr", D=2, cle="pied")
    la = avec(acier, "#b09a52", 125)
    with o.piece("cadenas"): o.boite((6.6, 14.4, 14.4), (8.0, 15.8, 15.0), la, "agdhb", D=6); o.boite((6.8, 15.8, 14.6), (7.8, 16.8, 14.8), avec(acier, "#a5a8a9", 126), "agdhr", D=5)
    o.solide((0.8, 0, 1.0, 15.2, 31.0, 14.4))


@meuble("ratelier_vide", (1, 2, 1), matiere="bois", noms=("Râtelier d'armes vide", "Empty Gun Rack", "Пустая оружейная стойка"))
def ratelier_vide(o):
    bo = avec(bois, "#7d5f3c", "#573d23", 131, "s", 0, 0.6, 0.5); fe = avec(tole, "#383b32", 132, 0.5); mousse = avec(tissu, "#3a3e33", 133)
    for x in (0.4, 14.2): o.boite((x, 0, 1.0), (x + 1.4, 30.6, 3.0), fe, "agdhr", D=3, cle="montant"); o.boite((x, 0, 3.0), (x + 1.4, 1.6, 14.4), fe, "agdhr", D=3, cle="pied"); o.barre((x + 0.7, 1.4, 12.6), (x + 0.7, 14.0, 2.4), 0.8, 0.8, fe, "ahrb", haut=(1, 0, 0), D=2.5, cle="jambe")
    def dos(T):
        bois(T, "#80623e", "#5a4026", 134, "s", 4.6, 0.55, 0.3)
        for i in range(5): x = 1.4 + 2.55 * i; T.c *= (1 - 0.35 * np.exp(-(((T.s - x) / 0.55) ** 2)))[..., None] ** 0.8
        T.mettre(T.rect(4.0, 1.0, T.w - 4.0, 2.8, 0.05), "#cfc9b0", 0.95, haut=0.03); lignes(T, 4.4, 1.3, T.w - 4.4, 2.6, 0.55, "#33362c", g=9, ep=0.2)
    o.boite((1.8, 9.0, 1.2), (14.2, 29.4, 2.0), bo, "arhb", a=(dos, {"D": 4}), D=2)
    # barre haute et sabot : cinq encoches
    def encoche_h(T): bois(T, "#7d5f3c", "#573d23", 135, "s", 0, 0.6, 0.6)
    def haut_b(T):
        encoche_h(T)
        for i in range(5): x = 1.4 + 2.55 * i; T.mettre(T.rect(x - 0.62, T.h_ - 2.0, x + 0.62, T.h_ + 1, 0.5), "#23241e", 1, haut=-0.4, rond=0.15)
    for k in range(6):
        x0 = 1.8 if k == 0 else 1.8 + 1.4 + 2.55 * (k - 1) + 0.62; x1 = 14.2 if k == 5 else 1.8 + 1.4 + 2.55 * k - 0.62
        o.boite((x0, 23.0, 4.4), (x1, 24.6, 6.4), encoche_h, "agdhb", D=4, cle=("dent", k in (0, 5)))
    o.boite((1.8, 23.0, 2.0), (14.2, 24.6, 4.4), encoche_h, "ahb", h=(haut_b, {"D": 4}), D=4)
    def fondsabot(T):
        T.fond("#2a2c24"); T.grain(0.06, 4, 136)
        for i in range(5): x = 1.4 + 2.55 * i; T.mettre(T.rect(x - 0.85, 1.0, x + 0.85, T.h_ - 1.0, 0.2), "#151611", 1, haut=-0.3, rond=0.2)
        poussiere(T, 0.35, 137)
    o.boite((1.8, 1.6, 3.0), (14.2, 3.4, 11.0), bo, "agdr", h=(fondsabot, {"D": 4}), D=3.5); o.boite((1.8, 3.4, 10.0), (14.2, 5.0, 11.0), bo, "ahr", D=3.5)
    for x in (3.4, 11.4): o.boite((x, 26.0, 2.0), (x + 1.2, 27.0, 3.6), fe, "agdhb", D=4, cle="crochet")
    fil(o, [(3.0, 22.6, 6.6), (6.2, 20.6, 7.0), (10.0, 20.4, 7.0), (13.2, 22.8, 6.6)], 0.22, avec(acier, "#8d9192", 138), 4, 4)
    o.solide((0.4, 0, 1.0, 15.6, 3.4, 14.2), (0.4, 3.4, 1.0, 15.6, 30.6, 6.6))


# ------------------------------------------------------------------------------------------------ sacs de sable
def sac(o, x0, x1, y0, y1, z0, z1, g=0, bouts="", ferme=(True, True), axe="x"):
    """Un sac (ou un demi-sac) couché le long de x : section à huit pans ; ferme : bout cousu, pincé (sinon le sac continue dans la case voisine)."""
    C = ("#a08c64", "#97855f", "#a69270", "#8f7e5a")[g % 4]; h, p = y1 - y0, z1 - z0; a, b = h * 0.30, p * 0.16
    S_ = [(y1, z0 + b), (y1, z1 - b), (y1 - a, z1), (y0 + a, z1), (y0, z1 - b), (y0, z0 + b), (y0 + a, z0), (y1 - a, z0)]                       # dessus, avant, dessous, arrière
    def peau(T):
        toile_jute(T, C, 141 + g)
        for x, f in ((0, ferme[0]), (T.w, ferme[1])):
            if f: e = np.abs(T.s - x); T.c *= (1 - 0.55 * np.exp(-e / 0.32))[..., None]; T.h -= 0.45 * np.exp(-e / 0.6); T.c *= (1 - 0.10 * (np.sin(T.t * 7) > 0.2) * np.exp(-e / 1.1))[..., None]
        poussiere(T, 0.10, 145)
    for i in range(8):
        if i == 4: continue                                                        # dessous : posé sur les autres
        (ya, za), (yb, zb) = S_[i], S_[(i + 1) % 8]
        o.plan([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], peau, ("sac", g % 4, round((x1 - x0) * 10), ferme, i), 3.5)
    def bout(T): toile_jute(T, C, 151 + g); T.ombre_bord(0.35, 0.8); T.mettre(np.abs(T.t - T.h_ / 2) - 0.12, "#5f5236", 0.6)
    for q, x, s in (("g", x0, 0), ("d", x1, 1)):
        if q not in bouts: continue
        for A in ((0, 1, 2, 7), (7, 2, 3, 6), (6, 3, 4, 5)):
            Q = [(x, *S_[A[0]]), (x, *S_[A[1]]), (x, *S_[A[2]]), (x, *S_[A[3]])]; o.plan(Q if s == 0 else [Q[1], Q[0], Q[3], Q[2]], bout, ("boutsac", g % 4, A), 3.0)


@meuble("sacs_sable", (1, 1, 1), matiere="tissu", noms=("Sacs de sable", "Sandbags", "Мешки с песком"))
def sacs_sable(o):
    sac(o, 0, 16, 0, 5.5, 1.4, 14.6, 0, "gd"); sac(o, 0, 8, 5.3, 10.8, 2.0, 14.2, 1, "g", (False, True)); sac(o, 8, 16, 5.3, 10.8, 2.0, 14.2, 2, "d", (True, False)); sac(o, 0, 16, 10.6, 16.0, 2.4, 13.6, 3, "gd")
    o.solide((0, 0, 1.6, 16, 16, 14.4))


@meuble("sacs_sable_angle", (1, 1, 1), matiere="tissu", noms=("Angle de sacs de sable", "Sandbag Corner", "Угол из мешков с песком"))
def sacs_sable_angle(o):
    """Angle : le mur arrive par la droite (x = 16) et repart vers le devant (z = 16)."""
    def rang(y0, y1, k, g):
        r = 0.6 * k
        if k % 2 == 0:
            sac(o, 1.4 + r, 16, y0, y1, 1.4 + r, 14.6 - r, g, "gd"); n = len(o.faces); sac(o, -16, -13.0, y0, y1, 1.4 + r, 14.6 - r, g + 1, "g", (True, False))
        else:
            n = len(o.faces); sac(o, -16, -1.4 - r, y0, y1, 1.4 + r, 14.6 - r, g, "gd", (True, True))
        for f in o.faces[n:]:                                                       # le long de z : quart de tour autour du coin (x, z) -> (z, -x)
            R = rot(0, 90, 0); f.tl = R @ f.tl; f.eu, f.ev, f.n = R @ f.eu, R @ f.ev, R @ f.n
        if k % 2: sac(o, 13.0, 16, y0, y1, 1.4 + r, 14.6 - r, g + 1, "d", (False, True))
    rang(0, 5.5, 0, 0); rang(5.3, 10.8, 1, 1); rang(10.6, 16.0, 2, 2)
    o.solide((1.6, 0, 1.6, 16, 16, 14.4), (1.6, 0, 14.4, 14.4, 16, 16))


@meuble("antenne_mobile", (1, 3, 1), matiere="metal", noms=("Antenne mobile", "Mobile Antenna", "Мобильная антенна"))
def antenne_mobile(o):
    al = avec(acier, "#8b9090", 161, "t", 0.2); fe = avec(tole, "#4e5342", 162, 0.6); no = avec(caoutchouc)
    tube(o, (8, 1.4, 8), (8, 20.0, 8), 1.15, fe, 6, 3); tube(o, (8, 20.0, 8), (8, 33.0, 8), 0.80, al, 6, 3); tube(o, (8, 33.0, 8), (8, 47.4, 8), 0.45, al, 6, 3, "b")
    for y, r in ((19.4, 1.5), (32.4, 1.15)): o.cylindre((8, y, 8), (0, 1, 0), [(r, 1.4), (r, 0)], 6, avec(acier, "#6d7272", 163), D=4, haut=avec(acier, "#6d7272", 163))
    for a in (90, 210, 330):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); P = lambda r, y: (8 + r * c, y, 8 + r * s)
        o.barre(P(1.0, 9.6), P(7.0, 0.4), 0.7, 0.7, fe, "ahrb", D=3, cle="pied"); o.barre(P(0.8, 3.0), P(4.2, 4.6), 0.4, 0.4, fe, "ahrb", D=3, cle="tirant"); o.boite((8 + 7.0 * c - 0.8, 0, 8 + 7.0 * s - 0.8), (8 + 7.0 * c + 0.8, 0.5, 8 + 7.0 * s + 0.8), no, "agdhr", D=3, cle="patin")
        fil(o, [P(0.4, 32.6), P(7.4, 0.6)], 0.10, no, 3, 2, cle="hauban")
    for y, l in ((45.4, 5.4), (42.4, 6.4), (39.4, 7.4), (36.4, 7.8)): tube(o, (8 - l, y, 8), (8 + l, y, 8), 0.24, al, 3, 3, cle=("dipole", round(l * 10)))
    o.boite((7.7, 35.6, 7.0), (8.3, 46.2, 7.4), al, "agdr", D=3)
    def boite(T): fe(T); T.ombre_bord(0.2, 0.3); [T.mettre(T.disque(1.1 + 1.3 * i, T.h_ - 1.2, 0.45), "#17191a", 1, haut=0.25, rond=0.2) for i in range(3)]; plaque(T, 0.6, 0.6, T.w - 0.6, 2.4, 6)
    o.boite((5.8, 11.0, 9.2), (10.2, 16.6, 11.4), fe, "agdhbr", a=(boite, {"D": 5}), D=3); fil(o, [(7.0, 11.0, 10.4), (6.4, 6.0, 11.6), (5.2, 0.4, 13.4), (2.0, 0.4, 14.8)], 0.28, no, 4, 3)
    o.solide((6.6, 0, 6.6, 9.4, 47.4, 9.4), (1.6, 0, 1.6, 14.4, 1.0, 14.4), (5.8, 11, 9.2, 10.2, 16.6, 11.4))


@meuble("parabole_sol", (2, 2, 2), matiere="metal", noms=("Parabole au sol", "Ground Satellite Dish", "Наземная спутниковая антенна"))
def parabole_sol(o):
    bl = avec(peinture, "#b9b9ae", 171, 0.35, 0.18); fe = avec(tole, "#50554a", 172, 0.6); no = avec(caoutchouc)
    N = 12; R = 13.4; pr = lambda r: 0.0185 * r * r                                         # profondeur du creux
    cad = [2.4, 7.4, R]
    def panneau(T): bl(T); T.mettre(np.abs(T.s) - 0.10, "#77786f", 0.6); T.mettre(np.abs(T.s - T.w) - 0.10, "#77786f", 0.6); T.mettre(T.t - 0.25, "#8d8e84", 0.7)
    def dosp(T): peinture(T, "#8f9086", 173, 0.45, 0.25); T.mettre(np.abs(T.s) - 0.25, "#5f6158", 0.8, haut=0.2, rond=0.2)
    with o.place(16, 17.4, 14.6, rx=-38):
        P = lambda r, k: np.array([r * math.sin(2 * math.pi * k / N), r * math.cos(2 * math.pi * k / N), pr(r)])
        for k in range(N):
            for i in range(2):
                a, b = cad[i + 1], cad[i]; q = [P(a, k), P(a, k + 1), P(b, k + 1), P(b, k)]; o.plan(q, panneau, ("av", i), 3); d = [v - np.array([0, 0, 0.35]) for v in q]; o.plan([d[1], d[0], d[3], d[2]], dosp, ("dos", i), 2)
        o.cylindre((0, 0, -0.4), (0, 0, 1), [(2.5, 0.9), (2.5, 0)], 8, bl, D=4, haut=bl); o.cylindre((0, 0, -4.4), (0, 0, 1), [(2.6, 4.2), (2.6, 0)], 6, fe, D=3, bas=fe)
        for a in (90, 210, 330): tube(o, P(R - 1.2, a / 360 * N), (1.0 * math.sin(math.radians(a)), 1.0 * math.cos(math.radians(a)), 14.6), 0.30, avec(acier, "#8b8f8c", 174), 3, 3, cle="bras")
        o.cylindre((0, 0, 13.0), (0, 0, 1), [(1.1, 4.4), (1.3, 3.0), (0.9, 0)], 6, avec(plastique, "#d2cfc0", 175), D=5, haut=fe, bas=no)
    o.boite((14.2, 3.0, 10.4), (17.8, 14.6, 14.0), fe, "agdhr", D=3); o.barre((16, 13.6, 12.2), (16, 16.8, 11.0), 3.0, 2.4, fe, "ahrbgd", D=3)
    o.cylindre((16, 2.2, 12.2), (0, 1, 0), [(4.2, 1.4), (4.2, 0)], 10, avec(acier, "#6f7472", 176), D=3, haut=avec(acier, "#6f7472", 176))
    for a in (45, 135, 225, 315):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); o.barre((16 + 3.0 * c, 2.4, 14 + 3.0 * s), (16 + 14.0 * c, 0.7, 14 + 14.0 * s), 1.5, 1.2, fe, "ahr", D=2.5, cle="pied"); o.boite((16 + 14.0 * c - 1.6, 0, 14 + 14.0 * s - 1.6), (16 + 14.0 * c + 1.6, 0.6, 14 + 14.0 * s + 1.6), fe, "agdhr", D=2.5, cle="patin")
    def coffret_(T): fe(T); T.ombre_bord(0.2, 0.3); plaque(T, 0.8, 0.8, 4.4, 3.0, 7); [voyant(T, 5.8 + 1.4 * i, 1.8, 0.36, c, False) for i, c in enumerate(("#4caf50", "#d9a520"))]; T.mettre(T.rect(0.8, 4.2, T.w - 0.8, T.h_ - 0.8, 0.1), "#44493d", 1, haut=0.06, rond=0.1)
    o.boite((3.4, 0.4, 22.0), (12.0, 7.4, 28.0), fe, "agdhr", a=(coffret_, {"D": 5}), D=3); fil(o, [(12.0, 2.0, 25.0), (14.4, 0.4, 22.0), (15.4, 1.0, 17.0), (15.8, 5.0, 14.6)], 0.4, no, 4, 3)
    o.solide((5.4, 0, 3.4, 26.6, 2.6, 24.6), (13.6, 2.6, 9.6, 18.4, 16, 14.6), (5, 11.6, 6.4, 27, 28, 20), (3.4, 0, 22, 12, 7.4, 28))
