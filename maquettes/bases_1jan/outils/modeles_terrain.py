"""Proposition de modèles 3D du terrain de clan : meubles à acheter (une forme par taille), portails, porte de garage, plans, trousse de soins.

Une seule règle pour les tailles : on COMPTE. Un rangement, c'est une, deux ou trois caisses ; une étagère, un, deux ou trois rayons ; une armoire, un, deux ou trois étages de portes.
Le coffre-fort, lui, grandit. Tout est en acier sombre ou en vert armée passé, comme la sécurité (modeles.py, qui écrit aussi ces modèles-ci)."""
from modeles import *  # noqa: F401,F403
from modeles import A, COFFRET, MIENS, avec, modele, picto

NOIR, SOMBRE, CLAIR = "#2f3335", "#3f4548", "#6d7374"
_DEBUT = len(MIENS)


def carre(T, m=0.45, f=0.3):
    contour(T, m, 0.10, f)


# ------------------------------------------------------------------------------------------------ rangement : une, deux, trois caisses
def caisse(o, y, dessous=False, x0=1.4, x1=14.6, z0=1.0, z1=13.6, h=8.0):
    """Caisse de matériel : couvercle, deux grenouillères, poignée."""
    m = avec(peinture, COFFRET, 101, 0.30, 0.14)

    def devant(T):
        m(T); carre(T)
        T.mettre(np.abs(T.t - 2.3) - 0.16, "#16181a", 0.9, haut=-0.1, rond=0.1)
        for x in (2.4, T.w - 2.4): T.mettre(T.rect(x - 0.7, 1.3, x + 0.7, 3.9, 0.15), "#8d9088", 1, haut=0.2, rond=0.2); T.mettre(T.rect(x - 0.35, 2.6, x + 0.35, 3.5, 0.1), "#4c5050", 1)
        T.mettre(T.rect(T.w / 2 - 2.0, 4.1, T.w / 2 + 2.0, 6.3, 0.3), "#1b1d1e", 1, haut=-0.15, rond=0.2); T.mettre(np.abs(T.t - 4.9) - 0.28 + 9 * (np.abs(T.s - T.w / 2) > 1.7), "#8d9088", 1, haut=0.15, rond=0.2)

    def cote(T): m(T); carre(T); T.mettre(np.abs(T.t - 2.3) - 0.16, "#16181a", 0.9)
    def dessus(T): m(T); carre(T, 0.7, 0.4); poussiere(T, 0.25, 102); [T.mettre(np.abs(T.t - k) - 0.15, "#3d4334", 0.8, haut=-0.08) for k in (T.h_ * 0.33, T.h_ * 0.66)]
    o.boite((x0, y, z0), (x1, y + h, z1), m, "agdh", a=(devant, {"D": 8}), g=(cote, {"D": 5}), d=(cote, {"D": 5}), h=(dessus, {"D": 5}), D=4, cle="caisse_dessous" if dessous else "caisse")


def rayonnage(o, n, pas, x0, x1, z0=0.5, z1=14.2, coul=SOMBRE, dessus=True, D=4, ep=1.0, marge=0.0):
    """Quatre montants et n plateaux."""
    m = avec(peinture, coul, 103, 0.25, 0.1)
    H = n * pas + marge
    for x in (x0, x1 - 1.1):
        for z in (z0, z1 - 1.1): o.boite((x, 0, z), (x + 1.1, H, z + 1.1), m, "agdhr" if z == z0 else "agdh", D=D, cle="montant%d" % n)
    for k in range(n): o.boite((x0 + 0.1, k * pas + 0.4, z0 + 0.1), (x1 - 0.1, k * pas + 0.4 + ep, z1 - 0.1), m, "ahb", D=D, cle="plateau")


@modele("rangement_petit")
def rangement_petit(o): caisse(o, 0)


@modele("rangement_moyen", (1, 2, 1))
def rangement_moyen(o): caisse(o, 0, True); caisse(o, 8.1)


@modele("rangement_grand", (1, 2, 1))
def rangement_grand(o):
    rayonnage(o, 3, 9.9, 0.3, 15.7, marge=0.6)
    for k in range(3): caisse(o, 1.4 + 9.9 * k, k < 2)


# ------------------------------------------------------------------------------------------------ coffre-fort : il grandit
def coffre(o, l, h, p, n, r):
    """Coffre d'acier : porte épaisse en relief, volant, cadran, n gonds."""
    x0, x1 = 8 - l / 2, 8 + l / 2
    m, c = avec(peinture, SOMBRE, 111, 0.22, 0.1), avec(peinture, "#4b5255", 112, 0.15, 0.08)

    def porte(T):
        c(T); carre(T, 0.6, 0.4); rivets(T, 0.9, 2.6, 0.2)
        cadran(T, T.w * 0.5, T.h_ * 0.5 - r - 1.9, 1.1, 0.3) if h > 14 else T.mettre(T.disque(T.w * 0.24, T.h_ * 0.3, 0.8), "#c9c5b6", 1, haut=0.2, rond=0.3)
        for k in range(n): T.mettre(T.rect(T.w / 2 - 0.75 * n + 1.5 * k + 0.15, T.h_ - 2.3, T.w / 2 - 0.75 * n + 1.5 * k + 1.35, T.h_ - 1.5, 0.1), "#c98a2c", 1)
    def cote(T): m(T); carre(T)
    o.boite((x0, 0.8, 0.6), (x1, h, p), m, "agdh", g=(cote, {"D": 4}), d=(cote, {"D": 4}), h=(cote, {"D": 4}), D=4)
    o.boite((x0 + 0.6, 0, 1.2), (x1 - 0.6, 0.8, p - 0.6), avec(caoutchouc), "agd", D=3, cle="pied")
    o.boite((x0 + 1.0, 1.8, p), (x1 - 1.0, h - 1.0, p + 1.1), c, "agdhb", a=(porte, {"D": 8}), D=4)
    for k in range(max(2, n)):
        y = h * (0.22 + 0.56 * k / max(1, max(2, n) - 1)); o.boite((x0 + 0.1, y - 0.9, p), (x0 + 1.3, y + 0.9, p + 1.5), avec(acier, CLAIR, 113), "agdh", D=5, cle="gond")
    volant(o, (8, h * 0.5, p + 1.9), r, avec(acier, "#8f9491", 114), 8, 0.7, 3)


@modele("coffre_fort_petit")
def coffre_fort_petit(o): coffre(o, 11, 10.5, 11.5, 1, 1.9)


@modele("coffre_fort_moyen", (1, 2, 1))
def coffre_fort_moyen(o): coffre(o, 13, 19.5, 12.5, 2, 2.7)


@modele("coffre_fort_grand", (1, 2, 1))
def coffre_fort_grand(o): coffre(o, 15.4, 30.5, 13.0, 3, 3.6)


# ------------------------------------------------------------------------------------------------ étagère : un, deux, trois rayons
def carton(T, g=1):
    T.fond("#a5845a"); voile(T, 0.12, 120 + g); T.grain(0.04, 6, g, 2); contour(T, 0.3, 0.05, 0.25); T.mettre(np.abs(T.s - T.w / 2) - 0.55, "#c4a877", 0.8)


def bidon(T): plastique(T, "#8f3b2c", 121, 0.25); carre(T, 0.8, 0.4); T.mettre(np.minimum(T.trait(1, 1, T.w - 1, T.h_ - 1, 0.5), T.trait(T.w - 1, 1, 1, T.h_ - 1, 0.5)), "#6c2a1f", 0.8)
def munitions(T): peinture(T, "#57603f", 122, 0.2, 0.1); carre(T, 0.4, 0.35); T.mettre(T.rect(0.8, T.h_ * 0.45, T.w - 0.8, T.h_ * 0.62), "#c6a23a", 0.9)
def bac(T): plastique(T, "#46606f", 123, 0.2); carre(T, 0.4, 0.35); T.mettre(T.rect(T.w / 2 - 1.3, 1.0, T.w / 2 + 1.3, 2.2, 0.2), "#e1ddcf", 1)


CHARGES = [((1.8, 7.6, 7.0, munitions), (9.2, 17.6, 5.6, carton), (19.2, 24.0, 7.4, bidon), (24.8, 29.8, 7.4, bidon)),
           ((1.8, 9.8, 5.0, bac), (11.0, 18.8, 5.0, bac), (20.2, 29.6, 6.6, carton)),
           ((2.0, 11.2, 7.0, carton), (13.0, 18.6, 7.0, munitions), (19.4, 25.0, 7.0, munitions))]


def etagere(o, n):
    rayonnage(o, n, 9.9, 0.3, 31.7, marge=0.6)
    for k in range(n):
        for i, (x0, x1, h, p) in enumerate(CHARGES[k]):
            y = 1.4 + 9.9 * k; o.boite((x0, y, 2.2), (x1, y + h, 12.4 - (i % 2)), p, "agdh", D=5, cle=(p.__name__, round(x1 - x0), round(h)))


def armoire(o, n):
    """Armoire blindée : n étages de deux portes grillagées, une barre et un cadenas par étage."""
    m = avec(peinture, SOMBRE, 131, 0.22, 0.1); H = 0.8 + 9.9 * n

    def portes(T):
        m(T)
        for k in range(2):
            a = T.w * k / 2; T.mettre(np.abs(T.rect(a + 0.35, 0.35, a + T.w / 2 - 0.35, T.h_ - 0.35, 0.2)) - 0.12, "#16181a", 0.95, haut=-0.1)
            x0, x1, y0, y1 = a + 1.6, a + T.w / 2 - 1.6, 1.5, T.h_ - 4.0
            T.mettre(T.rect(x0, y0, x1, y1, 0.1), "#121415", 1, haut=-0.2)
            d = T.rect(x0, y0, x1, y1, 0.1)
            for x in np.arange(x0 + 1.4, x1 - 0.5, 2.1):                # silhouettes d'armes derrière la grille
                T.mettre(np.maximum(T.rect(x, y0 + 0.6, x + 0.55, y1), d), "#57503f", 1); T.mettre(np.maximum(T.rect(x - 0.2, y1 - 1.5, x + 0.9, y1), d), "#4a3a28", 1)
            g = np.minimum(np.abs(((T.s + T.t) / 1.1) % 1 - 0.5), np.abs(((T.s - T.t) / 1.1) % 1 - 0.5)) - 0.09; T.mettre(np.maximum(g, d), "#7d8382", 0.95, haut=0.1, rond=0.1)
            T.mettre(np.abs(d) - 0.22, "#5b6163", 1, haut=0.12, rond=0.15)
        T.mettre(T.rect(1.2, T.h_ - 2.9, T.w - 1.2, T.h_ - 1.5, 0.15), "#767c7b", 1, haut=0.25, rond=0.3)
        T.mettre(T.rect(T.w / 2 - 1.0, T.h_ - 3.2, T.w / 2 + 1.0, T.h_ - 0.9, 0.2), "#b58a3c", 1, haut=0.35, rond=0.3); T.mettre(T.disque(T.w / 2, T.h_ - 2.0, 0.3), "#1b1712", 1)
    def cote(T): m(T); carre(T, 0.7); persiennes(T, 3, 2.0, T.w - 3, 5.0)
    def dessus(T): m(T); carre(T, 0.7); poussiere(T, 0.25, 132)
    o.boite((0.6, 0.8, 0.5), (31.4, H, 12.6), m, "gdh", g=(cote, {"D": 4}), d=(cote, {"D": 4}), h=(dessus, {"D": 3}), D=3)
    for k in range(n): o.plan([(0.6, 0.8 + 9.9 * (k + 1), 12.6), (31.4, 0.8 + 9.9 * (k + 1), 12.6), (31.4, 0.8 + 9.9 * k, 12.6), (0.6, 0.8 + 9.9 * k, 12.6)], portes, D=8, cle="portes")
    o.boite((1.2, 0, 1.2), (30.8, 0.8, 12.0), avec(caoutchouc), "agd", D=3, cle="socle")


for _n, _t in enumerate(("petite", "moyenne", "grande"), 1):
    modele("etagere_" + _t, (2, 1 if _n == 1 else 2, 1))(lambda o, n=_n: etagere(o, n))
    modele("armoire_securisee_" + _t, (2, 1 if _n == 1 else 2, 1))(lambda o, n=_n: armoire(o, n))


# ------------------------------------------------------------------------------------------------ trousse de soins, plans
@modele("trousse")
def trousse(o):
    """Coffre de secours : on y revient quand on meurt ; couverture pliée et sacoche dessus."""
    b = avec(peinture, "#8a2c22", 141, 0.25, 0.16)
    def devant(T):
        b(T); carre(T, 0.5); T.mettre(np.abs(T.t - T.h_ * 0.5) - 0.12, "#3b3c3a", 0.8); picto(T, "croix", T.w / 2, T.h_ * 0.5, 6.0, "#ddd8c8")
        T.mettre(T.rect(T.w - 2.0, T.h_ / 2 - 1.3, T.w - 1.1, T.h_ / 2 + 1.3, 0.2), "#55595a", 1, haut=0.2, rond=0.2)
    def cote(T): b(T); carre(T, 0.5); picto(T, "croix", T.w / 2, T.h_ * 0.5, 3.6, "#ddd8c8")
    o.boite((2.4, 0.8, 1.0), (13.6, 11.0, 11.6), b, "agdh", a=(devant, {"D": 9}), g=(cote, {"D": 5}), d=(cote, {"D": 5}), D=4)
    o.boite((3.0, 0, 1.6), (13.0, 0.8, 11.0), avec(caoutchouc), "agd", D=3, cle="pied")
    def laine(T): T.fond("#6a6f5c"); voile(T, 0.12, 142); T.trame(0.03); [T.mettre(np.abs(T.t - T.h_ * k) - 0.08, "#3f4337", 0.9) for k in (0.34, 0.67)]
    o.boite((3.4, 11.0, 2.2), (8.6, 13.2, 9.4), laine, "agdh", D=5)
    def sac(T): T.fond("#8f2a22"); voile(T, 0.14, 143); carre(T, 0.4); picto(T, "croix", T.w / 2, T.h_ / 2, min(T.w, T.h_) * 0.6, "#e6e1d2")
    o.boite((9.4, 11.0, 3.0), (13.0, 14.4, 8.6), sac, "agdh", D=7)


def papier(T, g=150):
    T.fond("#d8cfb4"); voile(T, 0.10, g); T.grain(0.03, 7, g, 2); T.crasse(0.18, g + 1, 0.8)
    for k in np.arange(1, T.w, 1.0): T.mettre(np.abs(T.s - k) - 0.02, "#9fb0b5", 0.5)
    for k in np.arange(1, T.h_, 1.0): T.mettre(np.abs(T.t - k) - 0.02, "#9fb0b5", 0.5)


def trace(T, x0, y0, x1, y1, e=0.13, coul="#22384a", plein=None):
    if plein: T.mettre(T.rect(x0, y0, x1, y1), plein, 0.85)
    T.mettre(np.abs(T.rect(x0, y0, x1, y1)) - e, coul, 0.95)


@modele("table_plan")
def table_plan(o):
    """Table de chantier dehors, près de la porte : le terrain vu de dessus (maison, dépendances, contour, portail)."""
    b = avec(bois, "#7c6249", "#4d3826", 151, "t")
    for x in (1.2, 13.2):
        for z in (2.4, 12.0): o.boite((x, 0, z), (x + 1.6, 10.6 if z > 8 else 12.0, z + 1.6), b, "agdr", D=4, cle="pied%d" % (z > 8))
        o.boite((x + 0.3, 4.0, 4.0), (x + 1.3, 5.2, 12.0), b, "gdh", D=3, cle="traverse")
    def planches(T): bois(T, "#8f7452", "#5d4530", 152, "s", 0, 0.45, 0.4); [T.mettre(np.abs(T.t - T.h_ * k) - 0.08, "#2c2118", 0.9) for k in (0.34, 0.67)]
    def plan(T):
        papier(T); w, h = T.w, T.h_
        trace(T, 1.2, 0.9, w - 1.2, h - 0.9, 0.16); T.mettre(T.rect(w / 2 - 1.1, h - 1.3, w / 2 + 1.1, h - 0.5), "#d8cfb4", 1); T.mettre(np.minimum(T.disque(w / 2 - 1.1, h - 0.9, 0.3), T.disque(w / 2 + 1.1, h - 0.9, 0.3)), "#22384a", 1)
        trace(T, w / 2 - 2.3, 1.7, w / 2 + 2.3, 4.5, 0.15, "#8f2a22", "#dcae9c"); trace(T, 1.9, 4.9, 4.5, 7.5, 0.13, plein="#b9c6c4"); trace(T, w - 4.5, 4.9, w - 1.9, 7.5, 0.13, plein="#b9c6c4")
        T.mettre(np.abs(T.s - w / 2) - 0.06 + 9 * ((T.t < 4.6) | (T.t > h - 1.2) | ((T.t / 0.8) % 1 > 0.55)), "#8f2a22", 0.9)
    with o.place(0, 12.0, 1.6, rx=7):
        o.boite((0.4, 0, 0), (15.6, 1.0, 13.0), b, "agdrhb", h=(planches, {"D": 5}), D=4)
        o.plan([(1.4, 1.06, 1.2), (14.4, 1.06, 1.2), (14.4, 1.06, 11.6), (1.4, 1.06, 11.6)], plan, D=11)
        o.cylindre((13.2, 1.0, 2.6), (0, 1, 0), [(1.0, 2.2), (1.0, 0)], 6, avec(peinture, "#7d8a86", 153, 0.3), D=6, haut=avec(caoutchouc, "#2a1c12"))
        o.boite((3.0, 1.06, 10.2), (8.2, 1.5, 10.7), lambda T: T.fond("#b3422f"), "agdh", D=5, cle="crayon")


@modele("plan_mural")
def plan_mural(o):
    """Plan de la maison punaisé au mur : les pièces, et une pastille de couleur par place."""
    b = avec(bois, "#7c6249", "#4d3826", 161, "s")
    def plan(T):
        bois(T, "#8f7452", "#5d4530", 162, "s"); e = 0.9; d = T.rect(e, e, T.w - e, T.h_ - e)
        c, a = T.c.copy(), T.a.copy(); papier(T, 163); k = (d < 0)[..., None]; T.c = np.where(k, T.c, c); T.a = a; w, h = T.w, T.h_
        trace(T, 2.2, 2.0, w - 2.2, h - 2.0, 0.2); [T.mettre(T.trait(*q) - 0.13, "#22384a", 0.95) for q in ((2.2, 5.4, 5.6, 5.4), (7.2, 5.4, w - 2.2, 5.4), (7.8, 2.0, 7.8, 5.4))]
        T.mettre(T.rect(w / 2 - 0.9, h - 2.5, w / 2 + 0.9, h - 1.5), "#d8cfb4", 1)
        for x, y, q in ((3.3, 3.1, "#60be54"), (5.2, 3.1, "#60be54"), (9.0, 3.1, "#e8962c"), (10.6, 3.1, "#e8962c"), (12.0, 4.4, "#4a9ee8"), (3.3, 7.6, "#46d2d6"), (w - 3.2, 8.0, "#d64e3e")): T.mettre(T.disque(x, y, 0.55), q, 1); T.mettre(np.abs(T.disque(x, y, 0.55)) - 0.07, "#1d1f20", 1)
        for x in (1.6, T.w - 1.6): T.mettre(T.disque(x, 1.6, 0.35), "#a52a20", 1, haut=0.3, rond=0.35)
    o.boite((0.6, 2.2, 0), (15.4, 13.8, 0.8), b, "agdhb", a=(plan, {"D": 11}), D=4)


# ------------------------------------------------------------------------------------------------ portails : une famille, du grillage au blindé
def ondule(T, coul, g=171, pas=2.0):
    """Tôle ondulée peinte, sombre et usée : coulures de rouille par le bas."""
    peinture(T, coul, g, 0.0, 0.12); q = np.sin(2 * math.pi * T.s / pas); T.h += 0.3 * q; T.c *= (0.90 + 0.13 * q)[..., None]
    k = bruit3(P3(T.P[..., 0] * 0.7 + T.P[..., 2] * 0.7, T.P[..., 1] * 0.09, g), 1, g + 1, 3); T.c = mel(T.c, hexa("#5b3a26"), 0.55 * lisse(0.58, 0.85, k + 0.18 * T.t / T.h_))


def vantail(o, genre, l, h, sens):
    """Un vantail de 0 à l (gonds en 0 si sens = 1, en l si sens = -1), centré sur z = 0."""
    a = avec(peinture, NOIR, 172, 0.22, 0.1); e = 1.0 if genre != "blinde" else 1.5
    if genre == "grillage":
        def maille(T):
            T.fond("#737a79"); T.grain(0.05, 5, 173, 2); p = 2.0
            g = np.minimum(np.abs(((T.s + T.t) / p) % 1 - 0.5), np.abs(((T.s - T.t) / p) % 1 - 0.5)) * p / math.sqrt(2); T.a = np.where(g < 0.22, 1.0, 0.0)
        o.plan([(1, h - 1, 0), (l - 1, h - 1, 0), (l - 1, 1, 0), (1, 1, 0)], maille, D=5, double=True, cle="maille")
        for p, q in (((0.9, 0, 0), (0.9, h, 0)), ((l - 0.9, 0, 0), (l - 0.9, h, 0)), ((0.9, h - 0.9, 0), (l - 0.9, h - 0.9, 0)), ((0.9, 1.2, 0), (l - 0.9, 1.2, 0)), ((0.9, h * 0.5, 0), (l - 0.9, h * 0.5, 0))):
            o.barre(p, q, 1.8, 1.8, a, "agdhrb" if p[0] == q[0] else "ahrb", D=4, cle="cadre%d" % (p[0] == q[0]))
    else:
        def face(T):
            if genre == "tole":
                ondule(T, "#474d50"); d = T.rect(2.2, 2.2, T.w - 2.2, T.h_ - 2.2)
            else:
                peinture(T, "#454b4e", 174, 0.22, 0.12); d = T.rect(2.2, 2.2, T.w - 2.2, T.h_ - 2.2)
                for y in (T.h_ * 0.33, T.h_ * 0.66): T.mettre(np.abs(T.t - y) - 0.14, "#1b1d1e", 0.95, haut=-0.15)
                T.mettre(T.rect(T.w / 2 - 7, T.h_ * 0.2 - 1.3, T.w / 2 + 7, T.h_ * 0.2 + 1.3, 0.3), "#0e0f10", 1, haut=-0.3); T.mettre(np.abs(T.rect(T.w / 2 - 7, T.h_ * 0.2 - 1.3, T.w / 2 + 7, T.h_ * 0.2 + 1.3, 0.3)) - 0.35, "#6d7374", 1, haut=0.2, rond=0.2)
                impacts(T, 4, 175, 5, 0.42); T.crasse(0.25, 176, 0.5)
            av = T.c.copy(); peinture(T, NOIR, 177, 0.25, 0.1); T.c = np.where((d < 0)[..., None], av, T.c); T.mettre(np.abs(d) - 0.12, "#121314", 0.9); rivets(T, 1.1, 5.0, 0.35)
            if genre == "blinde":
                k = T.rect(2.4, T.h_ - 6.8, T.w - 2.4, T.h_ - 3.0); T.mettre(k, "#a8842f", 0.75); T.c = np.where(((k < 0) & ((((T.s + T.t) / 6) % 1) < 0.5))[..., None], hexa("#1d1e1f"), T.c); T.c = np.where((k < 0)[..., None], mel(T.c, hexa("#454b4e"), 0.85 * lisse(0.45, 0.62, bruit3(T.P, 0.35, 178, 4))), T.c)
        o.boite((0, 0.4, -e), (l, h, e), a, "agdrh", a=(face, {"D": 4}), r=(face, {"D": 4}), D=3, cle="vantail")
        R = ((h * 0.30, 2.2), (h * 0.74, 2.2)) if genre == "tole" else ((h * 0.16, 3.0), (h * 0.5, 3.4), (h * 0.66, 3.0))
        for s in (1, -1):                                             # traverses en relief, des deux côtés
            for y, ep in R: o.boite((1.0, y - ep / 2, min(s * e, s * (e + 1.0))), (l - 1.0, y + ep / 2, max(s * e, s * (e + 1.0))), a, ("a" if s > 0 else "r") + "ghdb", D=3, cle="traverse")
        x = l - 5.5 if sens > 0 else 2.5
        for s in (1, -1): o.boite((x, h * 0.46, min(s * e, s * (e + 1.8))), (x + 3.0, h * 0.60, max(s * e, s * (e + 1.8))), avec(acier, CLAIR, 179), ("a" if s > 0 else "r") + "ghdb", D=4, cle="serrure")
    for y in (h * 0.14, h * 0.84):                                     # gonds
        o.cylindre((0.6 if sens > 0 else l - 0.6, y, 0), (0, 1, 0), [(1.5, 4.0), (1.5, 0)], 6, avec(acier, CLAIR, 180), D=4, haut=avec(acier, CLAIR, 180), cle="gond")


def portail(o, genre, L, H, ouvert):
    l = L * 8 - 0.5
    with o.place(0.3, 0, 8, ry=90 if ouvert else 0, pivot=(0.6, 0, 0)): vantail(o, genre, l, H * 16 - 0.8, 1)
    with o.place(L * 16 - l - 0.3, 0, 8, ry=-90 if ouvert else 0, pivot=(l - 0.6, 0, 0)): vantail(o, genre, l, H * 16 - 0.8, -1)


for _g, _L, _H in (("grillage", 3, 3), ("tole", 5, 4), ("blinde", 5, 4)):
    for _o in (False, True): modele("portail_%s%s" % (_g, "_ouvert" if _o else ""), (_L, _H, 1))(lambda o, g=_g, L=_L, H=_H, u=_o: portail(o, g, L, H, u))


def rideau(o, ouvert):
    """Rideau d'acier de garage, 5 x 3 : deux rails, un coffre en haut ; ouvert, il ne reste que la barre du bas sous le coffre."""
    a = avec(peinture, NOIR, 181, 0.22, 0.1); bas = 39.5 if ouvert else 0.6
    def lames(T):
        peinture(T, "#50575a", 182, 0.0, 0.14); y = ((T.h_ - T.t) / 2.6) % 1; T.h += 0.5 * np.sin(math.pi * y); T.c *= (0.72 + 0.36 * np.sin(math.pi * np.clip(y, 0.06, 1)))[..., None]
        k = bruit3(P3(T.P[..., 0] * 0.5, T.P[..., 1] * 0.08, 3), 1, 183, 3); T.c = mel(T.c, hexa("#5b3a26"), 0.5 * lisse(0.60, 0.88, k + 0.2 * T.t / max(T.h_, 30)))
    if not ouvert:
        for s in (1, -1):
            q = [(2 if s > 0 else 78, 42, 8 + s * 0.6), (78 if s > 0 else 2, 42, 8 + s * 0.6), (78 if s > 0 else 2, 2.8, 8 + s * 0.6), (2 if s > 0 else 78, 2.8, 8 + s * 0.6)]; o.plan(q, lames, D=4, cle="lames")
    o.boite((1.8, bas, 6.6), (78.2, bas + 2.4, 9.4), a, "arhb", D=3, cle="barre")
    o.boite((36, bas + 0.6, 9.4), (44, bas + 1.8, 10.4), avec(acier, CLAIR, 184), "agdhb", D=5, cle="poignee")
    for x in (0, 77.6): o.boite((x, 0, 5.8), (x + 2.4, 42, 10.2), a, "ardg", D=3, cle="rail")
    def coffre_(T): a(T); rivets(T, 1.0, 9.0, 0.35)
    o.boite((0, 41.8, 2.4), (80, 48, 13.6), coffre_, "arb", D=3, cle="coffre")


modele("porte_garage", (5, 3, 1))(lambda o: rideau(o, False))
modele("porte_garage_ouvert", (5, 3, 1))(lambda o: rideau(o, True))

_N = MIENS[_DEBUT:]
GROUPES = {"caisses": [n for n in _N if n.startswith(("rangement", "coffre"))], "etageres": [n for n in _N if n.startswith(("etagere", "armoire"))], "plans": ["trousse", "table_plan", "plan_mural"],
           "portails": [n for n in _N if n.startswith("portail")], "garage": [n for n in _N if n.startswith("porte_")]}
