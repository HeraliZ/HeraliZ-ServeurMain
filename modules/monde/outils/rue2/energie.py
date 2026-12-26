"""Énergie : armoires électriques, transformateur, groupe moteur, touret de câble."""
from outils_rue2 import *

ARM = "#9da195"


def coffret(o, ouverte=False):
    """Armoire électrique de rue, 14 x 30 x 9, sur socle de béton, adossée au fond."""
    m = avec(peinture, ARM, 3, 0.25, 0.12); so = avec(fonte, "#7d7b74", 4, 0.0)
    def dessus(T): peinture(T, ARM, 5, 0.3, 0.2); poussiere(T, 0.35, 6)
    def flanc(T): m(T); contour(T, 0.7, 0.10, 0.25); persiennes(T, 2.2, 3.0, T.w - 2.2, 8.4)
    o.boite((0.6, 0, 0.4), (15.4, 2.6, 10.4), so, "agdhr", D=3)
    o.boite((1.0, 2.6, 0.8), (15.0, 29.0, 9.6), m, "gdr" if not ouverte else "gd", g=(flanc, {"D": 3}), d=(flanc, {"D": 3}), r=(m, {"D": 1.5}), D=3)
    o.boite((0.3, 29.0, 0.2), (15.7, 30.2, 10.8), m, "agdbr", h=(dessus, {"D": 2.5}), b=(m, {"D": 1.5}), D=3)
    return m


def porte_coffret(T, g=0):
    peinture(T, ARM, 3, 0.25, 0.12); contour(T, 0.35, 0.12, 0.35); T.h += 0.05 * T.m(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6, 0.2)); persiennes(T, 1.5, T.h_ - 6.4, T.w - 1.5, T.h_ - 2.4)
    if g == 0: danger(T, T.w / 2, 5.4, 3.0); plaque(T, 1.6, 8.0, T.w - 1.6, 9.8, 4)
    x = T.w - 0.9 if g == 0 else 0.9; T.mettre(T.rect(x - 0.36, 12.2, x + 0.36, 15.4, 0.3), "#2b2d2f", 1, haut=0.22, rond=0.2)


@meuble("armoire_electrique", (1, 2, 1), matiere="metal", noms=("Armoire électrique", "Electrical Cabinet", "Электрический шкаф"))
def armoire_electrique(o):
    coffret(o)
    for i, x in enumerate((1.2, 8.05)): o.boite((x, 2.9, 9.6), (x + 6.75, 24.0, 10.2), avec(peinture, ARM, 3, 0.2), "agdhb", a=(lambda T, i=i: porte_coffret(T, i), {"D": 4.5, "cle": ("porte", i)}), D=3, cle="chant")
    def bandeau(T):
        peinture(T, "#5d625d", 7, 0.1, 0.05); T.ombre_bord(0.3, 0.3)
        for k, c in enumerate(("#e8e2c8", "#e8e2c8", "#e8e2c8")): voyant(T, 1.6 + 2.2 * k, T.h_ / 2, 0.55, c, False)
        cadran(T, T.w - 3.6, T.h_ / 2, 1.35, 0.55)
    o.boite((1.4, 24.4, 9.6), (14.6, 28.6, 9.9), bandeau, "ah", D=5)
    for x, c in ((3.0, "#66e070"), (5.2, "#66e070"), (7.4, "#ffb347")): o.plan([(x - 0.42, 26.9, 9.95), (x + 0.42, 26.9, 9.95), (x + 0.42, 26.1, 9.95), (x - 0.42, 26.1, 9.95)], uni(c, 0), lum=True, D=4, cle=("lamp", c))
    tube(o, (13.0, 0, 11.4), (13.0, 2.6, 11.4), 0.7, avec(caoutchouc), 6, 3); tube(o, (13.0, 2.6, 11.4), (13.0, 4.4, 9.9), 0.7, avec(caoutchouc), 6, 3)
    o.solide((0.6, 0, 0.4, 15.4, 30.2, 10.6))


@meuble("armoire_electrique_ouverte", (1, 2, 1), matiere="metal", noms=("Armoire électrique ouverte", "Open Electrical Cabinet", "Открытый электрошкаф"))
def armoire_electrique_ouverte(o):
    coffret(o, True); fo = avec(tole, "#6d716b", 9, 0.1)
    def fond(T):
        """Platine : disjoncteurs, goulottes, compteurs, borniers."""
        tole(T, "#7b7f78", 9, 0.1); T.ombre_bord(0.5, 1.2)
        for y in (4.6, 11.2, 17.6): T.mettre(T.rect(0.5, y, T.w - 0.5, y + 0.9), "#b4b7b0", 1, haut=0.15, rond=0.08); T.c *= np.where((T.rect(0.5, y, T.w - 0.5, y + 0.9) < 0) & ((T.s * 1.6) % 1 < 0.35), 0.62, 1.0)[..., None]
        r = np.random.default_rng(4)
        for y, h, C in ((1.0, 3.2, ("#26282a", "#2f3235")), (6.0, 4.6, ("#d5d3c8", "#cfcdc2", "#26282a")), (12.6, 4.4, ("#d5d3c8", "#7d3b34", "#cfcdc2"))):
            x = 0.9
            while x < T.w - 2.2:
                w = r.choice([1.15, 1.15, 1.7, 2.3]); c = C[r.integers(len(C))]; T.mettre(T.rect(x, y, x + w - 0.10, y + h, 0.08), c, 1, haut=0.22, rond=0.10); T.mettre(T.rect(x + w * 0.28, y + h * 0.38, x + w * 0.62, y + h * 0.62, 0.05), "#141516" if c[1] == "d" or c[1] == "c" else "#c9c7bc", 1, haut=0.12, rond=0.06); x += w
        for i in range(16): T.mettre(T.disque(1.1 + i * 0.74, 20.6, 0.24), "#b08a3a", 1, haut=0.08, rond=0.1)
        T.mettre(T.rect(0.8, 21.6, T.w - 0.8, T.h_ - 0.5), "#25272a", 0.7)
    dans = o.boite((1.4, 3.0, 1.2), (14.6, 28.6, 9.6), fo, "gdhb", D=2, cle="dedans")
    for f in dans.values(): f.tl = f.tl + f.eu * f.w; f.eu = -f.eu; f.n = -f.n
    o.plan([(1.4, 28.6, 2.6), (14.6, 28.6, 2.6), (14.6, 3.0, 2.6), (1.4, 3.0, 2.6)], fond, D=5)
    C = ("#a5342b", "#2f5f9a", "#c9a02d", "#3a7a45", "#2a2c2e")
    L = [((3.0, 12.4, 3.2), (3.4, 9.0, 8.6), (2.2, 4.6, 11.4), (3.6, 1.2, 13.6)), ((5.6, 12.6, 3.2), (6.4, 10.4, 9.4), (6.6, 6.0, 12.6), (5.2, 2.6, 13.2)), ((8.0, 12.4, 3.2), (8.4, 8.0, 8.4), (9.6, 4.0, 11.8), (8.2, 0.5, 14.2)),
         ((10.2, 19.0, 3.2), (10.8, 13.0, 9.8), (11.0, 8.0, 12.0), (12.2, 5.0, 11.4)), ((12.2, 12.4, 3.2), (12.6, 9.6, 8.2), (12.2, 5.0, 10.6), (13.6, 0.4, 13.0))]
    for i, pts in enumerate(L): fil(o, pts, 0.26, avec(caoutchouc, C[i], 11 + i), 3, 4, cle=("fil", i))
    for i, c in enumerate(("#a5342b", "#2f5f9a", "#c9a02d")): fil(o, [(4.0 + 2.6 * i, 21.5, 3.0), (4.6 + 2.6 * i, 19.8, 4.6), (4.2 + 2.6 * i, 17.2, 3.0)], 0.22, avec(caoutchouc, c, 20 + i), 3, 4, cle=("boucle", i))
    def dos(T): peinture(T, "#8b8f84", 12, 0.2); T.mettre(T.rect(1.2, 3.0, T.w - 1.2, 11.0, 0.05), "#ddd8c6", 0.95, haut=0.02); lignes(T, 1.6, 3.4, T.w - 1.6, 10.6, 0.7, g=5, ep=0.2); contour(T, 0.4, 0.1, 0.3)
    for x, a, i in ((1.1, 118, 0), (14.9, -104, 1)):
        with o.place(x, 0, 9.6, ry=a):
            s = 1 if i == 0 else -1; q = sorted((0, s * 6.75))
            o.boite((q[0], 2.9, 0), (q[1], 28.4, 0.6), avec(peinture, ARM, 3, 0.2), "agdhbr", a=(lambda T, i=i: porte_coffret(T, i), {"D": 4.5, "cle": ("porte", i)}), r=(dos, {"D": 3.5, "cle": "dosporte"}), D=2.5, cle="chanto")
    o.solide((0.6, 0, 0.4, 15.4, 30.2, 10.0))


@meuble("transformateur", (2, 2, 2), matiere="metal", noms=("Transformateur", "Transformer", "Трансформатор"))
def transformateur(o):
    G = "#7f867f"; m = avec(peinture, G, 21, 0.45, 0.16)
    def cuve(T): m(T); contour(T, 0.6, 0.12, 0.3); rivets(T, 0.9, 2.6); danger(T, 5.0, 6.4, 4.0); plaque(T, 11.4, 4.0, 16.4, 9.2, 8); T.mettre(np.abs(T.t - T.h_ * 0.62) - 0.35, "#6c736d", 0.8, haut=0.25, rond=0.2)
    def dessus(T): m(T); rivets(T, 0.8, 2.4); poussiere(T, 0.3, 22)
    for z in (6.0, 23.0): o.boite((3, 0, z), (29, 2.4, z + 3.0), avec(fonte, "#54585a", 23, 0.4), "agdhr", D=2.5, cle="patin")
    o.boite((6, 2.4, 8), (26, 21, 24), m, "agdhr", a=(cuve, {"D": 4}), r=(cuve, {"D": 2}), g=(m, {"D": 2.5}), d=(m, {"D": 2.5}), h=(dessus, {"D": 3}), D=3)
    o.boite((5.2, 20.2, 7.2), (26.8, 21.6, 24.8), avec(peinture, "#737a74", 24, 0.4), "agdhrb", h=(dessus, {"D": 3}), b=(m, {"D": 1}), D=3)
    ai = avec(peinture, "#858c85", 25, 0.5)
    def ailette(T): ai(T); T.c *= (0.86 + 0.14 * lisse(0, T.h_, T.t))[..., None]; T.mettre(np.abs(T.t - 1.4) - 0.5, "#6d746e", 0.6, haut=0.2, rond=0.3); T.mettre(np.abs(T.t - T.h_ + 1.4) - 0.5, "#6d746e", 0.6, haut=0.2, rond=0.3)
    for x0, x1 in ((1.0, 6.0), (26.0, 31.0)):
        for k in range(5):
            z = 9.0 + 3.1 * k; o.boite((x0, 4.4, z), (x1, 18.6, z + 0.9), ailette, "ar" + ("g" if x0 < 5 else "d") + "h", D=3, cle="ailette%d" % (x0 < 5))
        for y in (5.4, 17.0): o.barre((3.4 if x0 < 5 else 28.6, y, 8.6), (3.4 if x0 < 5 else 28.6, y, 22.6), 1.4, 1.4, ai, "gdh", D=2.5, cle="collecteur")
    tube(o, (7.0, 26.6, 10.4), (20.5, 26.6, 10.4), 2.5, m, 8, 3, "ab"); o.boite((9.0, 21.6, 9.6), (10.4, 24.6, 11.2), m, "agdr", D=2.5); o.boite((17.4, 21.6, 9.6), (18.8, 24.6, 11.2), m, "agdr", D=2.5)
    def po(T): faience(T, "#6e3d2c", 26, 0.05, 0.5); q = (T.P[..., 1] - 21.6) % 1.9; T.c *= (0.76 + 0.34 * lisse(0.2, 1.0, q))[..., None]; T.h += 0.25 * lisse(0.2, 1.1, q)
    for i, x in enumerate((10.0, 16.0, 22.0)):
        with o.place(x, 21.6, 19.2, rx=9):
            with o.piece("isolateur"):
                o.cylindre((0, 0, 0), (0, 1, 0), [(0.55, 9.2), (1.15, 7.0), (1.75, 3.4), (1.3, 0)], 6, po, D=4, haut=avec(acier, "#b0a892", 3))
    fil(o, [(10.0, 30.2, 20.6), (10.6, 31.6, 24.6), (10.4, 29.0, 29.6)], 0.32, avec(caoutchouc), 4, 3)
    with o.place(22.6, 6.4, 24.0): volant(o, (0, 0, 1.2), 1.5, avec(peinture, ROUGE, 27, 0.4), 8, 0.4)
    o.solide((3, 0, 6, 29, 2.4, 26), (1, 2.4, 7.4, 31, 21.6, 25), (7, 21.6, 7.8, 24, 29.2, 21.6))


@meuble("moteur_diesel", (2, 2, 1), matiere="metal", noms=("Groupe moteur", "Diesel Generator", "Дизель-генератор"))
def moteur_diesel(o):
    V = "#4f6353"; ve = avec(peinture, V, 31, 0.4, 0.2); fo = avec(fonte, "#3c4042", 32, 0.2); no = avec(tole, "#26282a", 33, 0.4)
    for z in (1.6, 12.0): o.boite((0.6, 0, z), (31.4, 2.6, z + 2.4), avec(peinture, "#5a5d5b", 34, 0.5), "agdhr", D=2.5, cle="longeron")
    def bloc(T):
        ve(T); contour(T, 0.4, 0.10, 0.3)
        for i in range(4): x = 2.2 + 3.3 * i; T.mettre(T.rect(x - 1.2, 5.0, x + 1.2, 8.2, 0.4), "#46594a", 0.9, haut=0.25, rond=0.25); T.vis(x, 6.6, 0.32)
        for x in np.linspace(0.9, T.w - 0.9, 9): T.vis(x, 0.8, 0.22); T.vis(x, T.h_ - 0.9, 0.22)
        T.crasse(0.35, 35, 0.5, 0.9, (0.07, 0.06, 0.05))
    o.boite((8.0, 4.6, 3.6), (21.0, 14.6, 12.4), ve, "agdhr", a=(bloc, {"D": 4.5}), r=(bloc, {"D": 2}), D=3); o.boite((9.0, 2.4, 4.6), (20.0, 4.6, 11.4), fo, "agdr", D=3)
    def culasse(T): ve(T); T.ombre_bord(0.2, 0.3); [T.vis(1.6 + 3.2 * i, T.h_ / 2, 0.34) for i in range(4)]
    o.boite((8.4, 14.6, 4.6), (20.6, 17.6, 11.0), avec(peinture, "#5b7060", 36, 0.4), "agdhr", h=(culasse, {"D": 4}), D=4)
    for i in range(4): fil(o, [(10.0 + 3.2 * i, 17.2, 10.2), (10.4 + 3.2 * i, 16.4, 12.6), (11.0 + 3.2 * i, 12.6, 13.0)], 0.26, avec(acier, "#a08f62", 37), 3, 4, cle="injecteur")
    def grille(T):
        T.fond("#0f1011"); a = np.minimum(np.abs(((T.s + T.t) / 0.62) % 1 - 0.5), np.abs(((T.s - T.t) / 0.62) % 1 - 0.5)); T.mettre(0.10 - a, "#3b3e40", 0.9); T.mettre(-T.rect(0.8, 0.8, T.w - 0.8, T.h_ - 0.8, 0.4), "#2b2d2f", 1, haut=0.2, rond=0.2)
    o.boite((1.4, 2.6, 1.8), (6.0, 20.6, 14.2), no, "agdhr", g=(grille, {"D": 4}), D=3); o.cylindre((6.0, 10.4, 8.0), (1, 0, 0), [(4.6, 1.4), (4.6, 0)], 8, no, D=3, haut=avec(caoutchouc)); tube(o, (5.8, 18.4, 8.0), (8.8, 16.0, 8.0), 1.0, avec(caoutchouc), 6, 3)
    o.cylindre((3.6, 20.6, 8.0), (0, 1, 0), [(1.1, 0.9), (1.1, 0)], 6, avec(peinture, ROUGE, 38, 0.3), D=4, haut=avec(peinture, ROUGE, 38, 0.3))
    al = avec(peinture, "#8a8f8d", 39, 0.3)
    def flasque(T): al(T); [T.mettre(T.rect(T.w / 2 - 2.4, 1.6 + 0.8 * i, T.w / 2 + 2.4, 2.0 + 0.8 * i, 0.1), "#121314", 0.9, haut=-0.1, rond=0.05) for i in range(8)]
    o.cylindre((21.0, 9.4, 8.0), (1, 0, 0), [(4.9, 9.0), (5.6, 8.0), (5.6, 0)], 8, al, D=3, haut=flasque)
    def boite(T):
        tole(T, "#6c706c", 40, 0.3); T.ombre_bord(0.2, 0.3); cadran(T, 1.9, 2.0, 1.2, 0.3); cadran(T, 5.1, 2.0, 1.2, 0.6); [voyant(T, 1.2 + 1.5 * i, 4.6, 0.36, c, False) for i, c in enumerate(("#c0392b", "#4caf50", "#d9a520"))]; T.mettre(T.disque(5.9, 4.7, 0.7), "#8f2a22", 1, haut=0.3, rond=0.3)
    o.boite((22.0, 15.0, 5.0), (29.0, 21.0, 11.4), avec(tole, "#6c706c", 40, 0.4), "agdhr", a=(boite, {"D": 5.5}), D=3)
    ec = avec(fonte, "#6a5a4c", 41, 0.6)
    fil(o, [(12.0, 16.0, 4.4), (12.0, 20.8, 3.6), (12.0, 24.6, 3.6)], 0.9, ec, 6, 3); tube(o, (9.0, 25.8, 3.8), (20.0, 25.8, 3.8), 1.9, ec, 8, 3, "ab"); tube(o, (19.0, 26.8, 3.8), (19.0, 31.0, 3.8), 0.8, ec, 6, 3, "b")
    o.cylindre((17.4, 17.6, 7.6), (0, 1, 0), [(2.3, 3.6), (2.3, 0)], 8, no, D=4, haut=no); fil(o, [(28.0, 15.2, 11.2), (29.6, 10.0, 13.4), (30.6, 1.0, 14.6)], 0.42, avec(caoutchouc), 4, 3)
    o.solide((0.6, 0, 1.6, 31.4, 2.6, 14.4), (1.4, 2.6, 1.8, 6.4, 20.6, 14.2), (8, 2.6, 3.6, 30, 17.6, 13), (9, 17.6, 1.9, 29, 27.6, 11.4))


@meuble("touret_cable", (1, 1, 1), matiere="bois", noms=("Touret de câble", "Cable Drum", "Кабельный барабан"))
def touret_cable(o):
    bo = avec(bois, "#a07a50", "#6f4f30", 45, "s", 0, 0.6, 0.4)
    def disque(T):
        bois(T, "#a4805a", "#735435", 46, "t", 2.5, 0.6, 0.3); r = T.w / 2
        for k in range(8): a = 2 * math.pi * (k + 0.5) / 8; T.vis(r + 4.3 * math.cos(a), r + 4.3 * math.sin(a), 0.32)
        T.mettre(T.disque(r, r, 1.7), "#7b7f80", 1, haut=0.12, rond=0.12); T.mettre(T.disque(r, r, 0.85), "#0c0c0d", 1, haut=-0.2, rond=0.1); T.texte("380 V", r, r + 5.6, 1.1, "#2c1d10", force=0.75, angle=180); T.mettre(np.abs(T.disque(r, r, r - 0.35)) - 0.22, "#5f6466", 0.8, haut=0.05, rond=0.1)
    def cable(T): caoutchouc(T, "#202226", 47); q = 0.5 + 0.5 * np.cos(2 * math.pi * T.t / 0.95); T.h += 0.35 * q; T.c *= (0.62 + 0.75 * q)[..., None]
    with o.place(8, 7.6, 8, ry=24):
        o.cylindre((0, 0, 4.0), (0, 0, 1), [(7.6, 1.2), (7.6, 0)], 12, bo, D=4, haut=disque, bas=bo, cle="flasque", dep=math.pi / 12)
        o.cylindre((0, 0, -4.0), (0, 0, -1), [(7.6, 1.2), (7.6, 0)], 12, bo, D=4, haut=disque, bas=bo, cle="flasque", dep=math.pi / 12)
        o.cylindre((0, 0, -4.0), (0, 0, 1), [(5.7, 8.0), (5.7, 0)], 12, cable, D=5, dep=math.pi / 12)
        fil(o, [(5.4, -1.6, 2.0), (7.6, -5.4, 2.6), (8.4, -7.3, 4.2)], 0.45, avec(caoutchouc, "#202226", 47), 5, 4)
    for x in (2.4, 11.4): o.boite((x, 0, 4), (x + 2.0, 1.5, 12), bo, "agdh", D=3, cle="cale")
    o.solide((1.4, 0, 2.2, 14.6, 14.6, 13.8))
