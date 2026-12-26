"""Archives : rayonnages, cartons, papiers."""
from bureau import *

KRAFT = "#a5835a"


def face_carton(T, v=0):
    """Bout d'un carton d'archives : couvercle, trou de main, étiquette."""
    blanc = v == 3; carton(T, "#c9c6bb" if blanc else KRAFT, 50 + v, 0.10); T.ombre_bord(0.18, 0.35)
    T.mettre(np.abs(T.t - 1.5) - 0.07, "#3a2a18", 0.6, haut=-0.06, rond=0.04); T.c *= np.where(T.t < 1.5, 1.05, 1.0)[..., None]
    T.mettre(T.rect(T.w / 2 - 0.95, 1.95, T.w / 2 + 0.95, 2.6, 0.32), "#17110a", 1, haut=-0.06, rond=0.05)
    y = 3.0; T.mettre(T.rect(0.9, y, T.w - 0.9, T.h_ - 0.55, 0.05), "#e4dfcf", 1, haut=0.02, rond=0.03); T.mettre(T.rect(0.9, y, T.w - 0.9, y + 0.55), ["#8d3430", "#345272", "#5b6b43", "#2f3438"][v], 0.95)
    lignes(T, 1.2, y + 0.75, T.w - 1.2, T.h_ - 0.65, 0.48, "#42474d", 0.85, 5 + v, 0.17, 0.0, 9)


def carton_archive(o, v=0, faces="ah", ouvert=False):
    """Carton d'archives 6,4 x 5,8 x 9, coin bas gauche avant en (0, 0, 0), vers le fond."""
    c = "#c9c6bb" if v == 3 else KRAFT; t = "w" if v == 3 else "k"
    def dessus(T): carton(T, c, 60, 0.10); T.ombre_bord(0.10, 0.4); poussiere(T, 0.20, 61)
    def cote(T): carton(T, c, 62, 0.10); T.mettre(np.abs(T.t - 1.5) - 0.07, "#3a2a18", 0.6, haut=-0.06, rond=0.04); T.ombre_bord(0.14, 0.35)
    P = {"a": (lambda T: face_carton(T, v), {"cle": ("cart", v), "D": 5.5}), "r": (lambda T: face_carton(T, v), {"cle": ("cart", v), "D": 5.5}), "h": (dessus, {"cle": ("carth", t), "D": 3}), "g": (cote, {"cle": ("cartc", t), "D": 3.5}), "d": (cote, {"cle": ("cartc", t), "D": 3.5})}
    with o.piece("carton%d" % v): o.boite((0, 0, -9), (6.4, 5.8, 0), cote, "", **{q: P[q] for q in faces})


def rang_classeurs(o, n=8, g=1, faces="ahgd"):
    """Rangée de classeurs à levier : dos de couleurs sobres, étiquettes, anneaux."""
    C = ["#2c3036", "#5b2b29", "#2c3036", "#2b4058", "#3d4a35", "#2c3036", "#6b5a35", "#2b4058", "#474b50", "#5b2b29"]; w = 1.28
    def dos(T):
        for i in range(n):
            c = C[(i * 3 + g) % 10]; d = T.rect(i * w + 0.04, 0.05, (i + 1) * w - 0.04, T.h_, 0.05); T.mettre(d, c, 1, haut=0.08, rond=0.12); T.mettre(T.rect(i * w + 0.22, 1.1, (i + 1) * w - 0.22, 3.5, 0.03), "#ddd8c8", 0.95); T.mettre(T.rect(i * w + 0.36, 1.35, (i + 1) * w - 0.36, 1.6), "#4a4f55", 0.9); T.mettre(T.rect(i * w + 0.36, 1.85, (i + 1) * w - 0.50, 2.05), "#6b7076", 0.8)
            T.mettre(np.abs(T.disque((i + 0.5) * w, 4.6, 0.30)) - 0.09, "#a5a9ac", 0.95, haut=0.04, rond=0.05); T.mettre(T.disque((i + 0.5) * w, 4.6, 0.20), "#08090a", 1)
        T.c *= (0.94 + 0.12 * bruit3(T.P, 1.2, g, 2))[..., None]
    def des(T):
        for i in range(n): T.mettre(T.rect(i * w + 0.04, 0, (i + 1) * w - 0.04, T.h_), C[(i * 3 + g) % 10], 1); T.mettre(T.rect(i * w + 0.20, 0, (i + 1) * w - 0.20, T.h_ - 0.18), "#d3cdbd", 0.95, haut=-0.04)
        poussiere(T, 0.15, 63)
    def flanc(T, k): plastique(T, C[(k * 3 + g) % 10], 9, 0.08); contour(T, 0.12, 0.06, 0.3)
    with o.piece("rang%d_%d" % (n, g)): o.boite((0, 0, -5.4), (n * w, 5.9, 0), None, faces, a=(dos, {"D": 6}), h=(des, {"D": 3.5}), g=(lambda T: flanc(T, 0), {"D": 2.5}), d=(lambda T: flanc(T, n - 1), {"D": 2.5}), r=(des, {"D": 2}))


def classeur_seul(o, g=0, faces="agdh"):
    C = ["#5b2b29", "#2b4058", "#2c3036"][g % 3]
    def dos(T): plastique(T, C, 8, 0.15); T.mettre(T.rect(0.22, 1.1, T.w - 0.22, 3.5, 0.03), "#ddd8c8", 0.95); T.mettre(T.rect(0.36, 1.35, T.w - 0.36, 1.6), "#4a4f55", 0.9); T.mettre(T.disque(T.w / 2, 4.6, 0.26), "#0a0b0c", 1)
    def plat(T): plastique(T, C, 9, 0.12); contour(T, 0.14, 0.07, 0.35)
    def tr(T): papier(T, "#d6d1c1", 6); T.c *= (0.84 + 0.22 * bruit3(P3(T.s * 26, T.t * 0.3, 1), 1, 6, 1))[..., None]; e = np.minimum(T.s, T.w - T.s); T.mettre(e - 0.16, C, 1)
    with o.piece("levier%d" % (g % 3)): o.boite((-0.64, 0, -5.4), (0.64, 5.9, 0), plat, faces, a=(dos, {"D": 6}), h=(tr, {"D": 4}), r=(tr, {"D": 3}), b=(tr, {"D": 3}), D=3)


def pile_dossiers(o, h=3.2, g=1, w=4.6, faces="agdhr"):
    """Dossiers empilés, tranches de toutes les couleurs."""
    C = ["#c3ad79", "#a4b19a", "#b97f5e", "#cfc6ae", "#8fa0ae", "#c9b98a"]
    def tranche(T):
        T.fond("#6e6654"); y, k = 0.0, g
        while y < T.h_:
            e = 0.24 + 0.22 * ((k * 0.618) % 1); x = 0.18 * ((k * 0.37) % 1); T.mettre(T.rect(x, y, T.w - 0.18 * ((k * 0.71) % 1), y + e - 0.05), C[k % 6], 1, haut=0.06, rond=0.06)
            if k % 2: T.mettre(T.rect(x + 0.1, y + e * 0.35, T.w - 0.3, y + e * 0.6), "#e9e5d8", 0.9)
            y += e; k += 1
    def couv(T): papier(T, C[g % 6], 70 + g, 0.2); T.mettre(T.rect(T.w * 0.2, T.h_ * 0.16, T.w * 0.8, T.h_ * 0.34), "#ece7d8", 0.95); lignes(T, T.w * 0.26, T.h_ * 0.19, T.w * 0.74, T.h_ * 0.32, 0.36, ep=0.14, g=g); T.mettre(np.abs(T.t - T.h_ * 0.62) - 0.10, "#6b3b32", 0.7, haut=0.04, rond=0.05); T.ombre_bord(0.08, 0.2)
    with o.piece("dossiers%d%d%d" % (g, round(h * 10), round(w * 10))): o.boite((-w / 2, 0, -3.2), (w / 2, h, 3.2), tranche, faces, h=(couv, {"D": 5}), D=5)


def carton_ouvert(o, v=0, w=8.0, h=6.0, p=9.0, rabats=(35, 110, 60, 125), fond=False):
    """Carton brun ouvert, quatre rabats de travers ; centre au sol."""
    def ext(T): carton(T, KRAFT, 66 + v, 0.12); T.ombre_bord(0.14, 0.4); T.mettre(np.abs(T.s - T.w / 2) - 0.55, "#c0a067", 0.35 if T.w > 8.5 else 0.0); T.usure("#c8ab7d", 0.5, 0.25, 67, 1.0)
    def inte(T): carton(T, "#8f704b", 68, 0.1); T.c *= (1 - 0.45 * T.t / T.h_)[..., None]
    def rab(T): carton(T, KRAFT, 69, 0.08); T.mettre(T.h_ - T.t - 0.10, "#5d452a", 0.5)
    def cont(T):
        T.fond("#221a10"); r = np.random.default_rng(5 + v)
        for k in range(9):
            a = r.uniform(-0.5, 0.5); cx, cy = r.uniform(0.2, 0.8) * T.w, r.uniform(0.2, 0.8) * T.h_; c, s_ = math.cos(a), math.sin(a); x, y = (T.s - cx) * c + (T.t - cy) * s_, -(T.s - cx) * s_ + (T.t - cy) * c; d = np.maximum(np.abs(x) - 1.9, np.abs(y) - 2.6)
            T.mettre(d - 0.06, "#1a140c", 0.4); T.mettre(d, ["#e2ddce", "#c3ad79", "#d7d2c4", "#a4b19a"][k % 4], 1, haut=0.06, rond=0.08); T.mettre(np.maximum(d + 0.5, np.abs((y / 0.55) % 1 - 0.5) - 0.17), "#777b80", 0.55)
    x, z = w / 2, p / 2
    with o.piece("ouvert%d%d" % (v, fond)):
        o.boite((-x, 0, -z), (x, h, z), ext, "agdrb" if fond else "agdr", D=4)
        ax = o.boite((-x + 0.05, 1.0, -z + 0.05), (x - 0.05, h, z - 0.05), inte, "agdr", D=2)
        for f in ax.values(): f.tl = f.tl + f.eu * f.w; f.eu = -f.eu; f.n = -f.n                  # parois vues du dedans
        o.plan([(-x, h - 1.4, -z), (x, h - 1.4, -z), (x, h - 1.4, z), (-x, h - 1.4, z)], cont, D=5)
        L = p * 0.46
        for (a, l, dx, dz, ry), ang in zip((("a", w, 0, z, 0), ("d", p, x, 0, 90), ("r", w, 0, -z, 180), ("g", p, -x, 0, 270)), rabats):
            with o.place(dx, h, dz, ry=ry):
                with o.place(0, 0, 0, rx=ang): o.plan([(-l / 2, L, 0), (l / 2, L, 0), (l / 2, 0, 0), (-l / 2, 0, 0)], rab, D=3, double=True, cle=("rabat", a in "gd"))


# ------------------------------------------------------------------------------------------------ rayonnages
def rayonnage(o, w, h, p=11.0, ys=(1.4, 8.6, 15.8, 23.0, 30.4), dessous=25.0, etat="", faces="ar", coul="#69747d", fin=3.0, apres=None):
    """Étagère d'atelier en acier : cornières percées, tablettes ; coin bas gauche avant en (0, 0, 0), vers le fond. coul : peinture ; apres : retouche
    des tablettes et des cornières (givre...)."""
    B, ap = coul, apres or (lambda T: None); m = avec(tole, B, 80, 0.7, sale=0.10, apres=ap); sombre = "#%02x%02x%02x" % tuple(int(v * 218) for v in hexa(B)); clair = "#%02x%02x%02x" % tuple(int(min(1, v * 1.28) * 255) for v in hexa(B))
    def corn(T):
        m(T); n = max(1, int(T.h_ / 0.9))
        for i in range(n): T.mettre(T.rect(T.w / 2 - 0.13, 0.25 + 0.9 * i, T.w / 2 + 0.13, 0.75 + 0.9 * i, 0.10), "#14171a", 0.9)
    def tab(T): tole(T, B, 82, 0.5, sale=0.14); poussiere(T, 0.22, 83); contour(T, 0.35, 0.08, 0.3); ap(T)
    def chant(T): m(T); T.mettre(T.t - 0.10, clair, 0.6)
    def des(T): tole(T, sombre, 84, 0.1); T.ombre_bord(0.2, 0.6)
    e = 1.15
    for x in (0, w - e):
        for z, f in ((0, "agd"), (-p + 0.18, "agdr")):
            o.boite((x, 0, z - (e if z == 0 else 0)), (x + e, h, z if z == 0 else z + 0.0 + 0.0 + e - 0.18), corn, "agdr" if z else "agd", D=4, cle=("corn", coul), rond=0.04)
    for y in ys:
        o.boite((0.12, y - 0.8, -p + 0.12), (w - 0.12, y, -0.12), None, "", **{q: (chant, {"D": 4, "ao": 0.3}) for q in faces}, h=(tab, {"D": fin, "ao": 0.55, "cle": ("tab", coul, "haut" if y == ys[-1] else etat)}), b=(des if y > dessous else None, {"D": 1.6, "ao": 0.5}), D=4, cle=("tab", coul))
    if True:
        for a, b, z in (((0.8, 2.0), (w - 0.8, h - 2.0), -p + 0.05), ((0.8, h - 2.0), (w - 0.8, 2.0), -p - 0.03)): o.barre((a[0], a[1], z), (b[0], b[1], z), 0.02, 0.75, m, "ar" if etat != "plein" else "r", haut=(0, 1, 0), D=2.5, cle=("croix", coul))


def cartons_sur(o, y, L, z=-0.6):
    """Pose des cartons : (x, variante, avancée, pivot, faces)."""
    for x, v, av, ry, f in L:
        with o.place(x, y, z + av, ry=ry): carton_archive(o, v, f)


@meuble("etagere_archives", (2, 2, 1), matiere="metal", noms=("Étagère d'archives", "Archive Shelf", "Архивный стеллаж"))
def etagere_archives(o):
    with o.place(0.4, 0, 14.4):
        rayonnage(o, 31.2, 31.4, 13.0, etat="plein")
        cartons_sur(o, 1.4, ((1.7, 0, 0, 0, "ahgr"), (8.8, 1, -0.4, 0, "ahr"), (16.0, 0, 0.3, -2, "ahr"), (23.4, 2, 0, 0, "ahdr")))
        cartons_sur(o, 8.6, ((16.6, 3, 0.2, 2, "ahgr"), (23.6, 1, -0.2, 0, "ahdr")))
        with o.place(1.8, 8.6, -1.0): rang_classeurs(o, 9, 1, "ahgr")
        with o.place(14.6, 8.6, -1.2, rz=-14, pivot=(0.6, 0, 0)): classeur_seul(o, 1, "adh")
        cartons_sur(o, 15.8, ((1.6, 2, 0.1, 0, "ahgr"), (9.0, 0, 0.8, 5, "ahdr"), (23.2, 0, 0, -1, "ahgdr")))
        with o.place(19.2, 15.8, -4.4, ry=6): pile_dossiers(o, 3.6, 1, faces="ahr")
        cartons_sur(o, 23.0, ((1.7, 1, 0, 0, "ahgr"), (23.0, 3, -0.3, 0, "ahdr")))
        with o.place(9.6, 23.0, -1.0): rang_classeurs(o, 9, 4, "ahr")
    o.solide((0.4, 0, 1.4, 31.6, 31.6, 14.4))


@meuble("etagere_archives_vide", (2, 2, 1), matiere="metal", noms=("Étagère d'archives vide", "Empty Archive Shelf", "Пустой архивный стеллаж"))
def etagere_archives_vide(o):
    with o.place(0.4, 0, 14.4):
        rayonnage(o, 31.2, 31.4, 13.0, etat="vide")
        cartons_sur(o, 1.4, ((3.2, 2, -0.6, 7, "ahgdr"),)); cartons_sur(o, 15.8, ((22.0, 0, -1.0, -9, "ahgdr"),))
        with o.place(9.4, 8.6 + 0.64, -2.0, rz=90, ry=0): classeur_seul(o, 0, "agdhr")
        with o.place(6.6, 23.0, -5.0, ry=20): pile_dossiers(o, 1.4, 3)
        page(o, 20.4, 8.68, -4.4, 24, 0); page(o, 12.0, 15.88, -3.6, -30, 1); page(o, 17.0, 1.48, -4.0, 12, 2); page(o, 15.0, 23.08, -1.6, 70, 0, courbe=0.8)
    o.solide((0.4, 0, 1.4, 31.6, 31.6, 14.4))


@meuble("etagere_archives_penchee", (2, 2, 1), matiere="metal", noms=("Étagère d'archives penchée", "Leaning Archive Shelf", "Накренившийся архивный стеллаж"))
def etagere_archives_penchee(o):
    t = 11.0
    with o.place(0.6, 0, 13.6, rz=-t, pivot=(25.6, 0, 0)):
        with o.place(0, 0, 0):
            rayonnage(o, 25.4, 28.0, 12.0, (1.4, 8.0, 14.6, 21.2, 27.4), etat="penche")
            cartons_sur(o, 1.4, ((17.9, 1, 0.2, 0, "ahgr"), (11.2, 0, 1.4, 4, "ahgdr")))
            cartons_sur(o, 8.0, ((17.8, 2, 0, 0, "ahgr"),))
            with o.place(15.8, 8.0, -1.2, rz=-16, pivot=(0.6, 0, 0)): classeur_seul(o, 2)
            with o.place(13.6, 8.0, -1.0, rz=-24, pivot=(0.6, 0, 0)): classeur_seul(o, 0)
            cartons_sur(o, 14.6, ((17.9, 0, 2.6, -7, "ahgdr"),))
            with o.place(7.2, 21.2, -5.0, ry=12): pile_dossiers(o, 2.4, 3)
            with o.place(13.6, 21.2, -1.0): rang_classeurs(o, 8, 6, "ahgr")
    with o.place(5.0, 0, 11.4, rz=100, ry=24, sol=0):
        with o.place(-3.2, 0, 4.5): carton_archive(o, 0, "aghdr")
    page(o, 11.6, 0.10, 13.2, 20, 0, courbe=0.8); page(o, 8.4, 0.14, 11.8, -34, 1); page(o, 15.6, 0.18, 12.6, 62, 2); page(o, 12.6, 0.22, 10.6, -10, 0)
    with o.place(18.8, 0, 13.0, rx=-88, ry=40, sol=0): classeur_seul(o, 1, "agdhr")
    o.solide((1.0, 0, 6, 9.0, 6.4, 16), (4, 5, 1.6, 27.0, 16, 13.6), (8, 16, 1.6, 31.6, 31.5, 13.6), (12, 0, 1.6, 26.5, 5, 13.6))


@meuble("etagere_archives_tombee", (2, 1, 2), matiere="metal", noms=("Étagère d'archives tombée", "Fallen Archive Shelf", "Упавший архивный стеллаж"))
def etagere_archives_tombee(o):
    with o.place(3.4, 0, 25.6, ry=90 - 5, sol=0):                          # tombée sur sa face, la tête à droite, soulevée par ses cartons ; tablette du haut arrachée
        with o.place(0, 0, 0, rx=74): rayonnage(o, 21.4, 24.6, 10.4, (1.4, 8.4, 15.4, 22.4), 0.0, "vide")
    with o.place(27.6, 0, 8.0, ry=66, rx=-62, sol=0):                       # la tablette, appuyée contre l'étagère
        m = avec(tole, "#69747d", 80, 0.7, sale=0.10); t = lambda T: (tole(T, "#69747d", 82, 0.5, sale=0.14), contour(T, 0.35, 0.08, 0.3))
        o.boite((-9.0, 0, -4.4), (9.0, 0.8, 4.4), m, "argd", h=(t, {"D": 3}), b=(t, {"D": 2}), D=4)
    def pose(x, z, ry, v, rx=0, f="aghdr"):
        with o.place(x, 0, z, ry=ry, rx=rx, sol=0):
            with o.place(-3.2, 0, 4.5): carton_archive(o, v, f)
    pose(26.6, 17.4, 78, 0, 0, "ahdg"); pose(20.4, 21.6, 118, 1, 6); pose(13.2, 14.0, 96, 2, 0, "ahgr")
    with o.place(8.2, 0, 26.6, ry=-20, sol=0): carton_ouvert(o, 1, 7.0, 4.8, 7.6, (104, 95, 40, 112))
    with o.place(26.4, 0, 27.0, ry=34, rx=90, sol=0): carton_ouvert(o, 2, 5.6, 5.4, 6.0, (20, 62, 100, 70), True)
    with o.place(17.0, 0, 28.4, ry=-34): pile_dossiers(o, 1.4, 3)
    with o.place(2.4, 0, 20.4, rx=-88, ry=-52, sol=0): classeur_seul(o, 0, "agdhr")
    for x, z, a, g, c in ((21.0, 29.4, 25, 0, 0.8), (13.0, 30.0, -30, 1, 0), (29.8, 30.4, 64, 2, 0), (3.0, 29.6, 12, 0, 0), (22.2, 26.4, 80, 4, 0.6), (30.2, 22.0, -58, 1, 0), (24.6, 31.0, 8, 0, 0)): page(o, x, 0.06 + 0.012 * (x % 11), z, a, g, courbe=c)
    o.solide((3, 0, 4, 16, 11.0, 26.4), (16, 0, 4, 28.4, 14.5, 26.4), (5, 0, 23, 12, 5, 30.4), (23.4, 0, 21, 29.6, 5.6, 30.4))


# ------------------------------------------------------------------------------------------------ cartons, papiers
@meuble("cartons_archives", (1, 1, 1), matiere="carton", noms=("Cartons d'archives", "Archive Boxes", "Архивные коробки"))
def cartons_archives(o):
    for x, y, z, ry, v, f in ((1.0, 0, 13.0, 3, 0, "aghdr"), (8.4, 0, 12.4, -4, 1, "aghdr"), (4.2, 5.8, 12.4, 9, 2, "aghdr")):
        with o.place(x, y, z, ry=ry): carton_archive(o, v, f)
    with o.place(12.6, 5.8, 7.4, ry=-12): pile_dossiers(o, 2.2, 1, 4.2)
    with o.place(7.9, 11.6, 7.4, ry=-8, rz=0): pile_dossiers(o, 1.3, 3)
    page(o, 13.6, 0.08, 14.6, -24, 0)
    o.solide((1, 0, 3, 15.2, 5.8, 13.4), (4, 5.8, 3, 11.4, 11.8, 12.6))


@meuble("cartons_eventres", (1, 1, 1), matiere="carton", noms=("Cartons éventrés", "Torn Boxes", "Разорванные коробки"))
def cartons_eventres(o):
    with o.place(5.4, 0, 6.2, ry=14): carton_ouvert(o, 0, 6.8, 5.6, 7.8, (104, 62, 92, 78))
    with o.place(12.0, 0, 7.2, ry=20, rx=90, sol=0): carton_ouvert(o, 2, 5.6, 5.4, 6.0, (20, 62, 100, 70), True)
    with o.place(3.6, 0, 13.6, ry=-20): pile_dossiers(o, 0.8, 3)
    for x, z, a, g, c in ((9.6, 14.0, 30, 0, 0.9), (12.8, 13.0, -15, 1, 0), (14.4, 15.4, 70, 2, 0), (12.6, 2.2, 8, 0, 0), (7.4, 15.2, 44, 4, 0.6)): page(o, x, 0.06 + 0.03 * g, z, a, g, courbe=c)
    o.solide((1, 0, 2, 9.6, 6.2, 11), (9.6, 0, 3, 15.4, 6.4, 11.4))


@meuble("papiers_au_sol", (1, 1, 1), matiere="carton", traversable=True, noms=("Papiers au sol", "Scattered Papers", "Разбросанные бумаги"))
def papiers_au_sol(o):
    r = np.random.default_rng(12)
    for i, (x, z, g) in enumerate(((3.2, 3.4, 0), (8.0, 2.8, 1), (12.9, 4.0, 0), (5.4, 7.6, 2), (10.6, 8.2, 0), (13.6, 10.8, 4), (2.6, 11.6, 1), (7.4, 12.4, 0), (11.6, 13.6, 3))): page(o, x, 0.06 + 0.035 * i, z, r.uniform(-80, 80), g, courbe=(0.9 if i in (2, 6) else 0))
    with o.place(8.6, 0.36, 7.2, ry=-28): pile_dossiers(o, 0.35, 3, faces="agdh")
    o.solide((1, 0, 1, 15, 1, 15))
