"""Objets d'avant le 23/12 refaits, premier lot : chaises et tables, voie de mine, balustrade, lampes, projecteurs, toits. Identifiants, états, place et
collisions d'origine (fabriquer_objets.py écrit les modèles). Même repère que les autres : x à droite, y en haut, avant vers celui qui regarde (z)."""
from outils_rue2 import *
from photos import bois, peinture, tole, fonte, acier, ecailler, coulures, boulon  # vraies matières (photos.py)  # noqa: E402


def bois_n(clair, fonce, g, sens="s", use=0.35, planches=0, sale=0.0):
    """Bois massif nommé (chaque teinte a ses images)."""
    def f(T): bois(T, clair, fonce, g, sens, planches, 0.62, use); T.crasse(sale, g + 1, 0.5, 0.5, (0.16, 0.11, 0.07)) if sale else None
    f.__name__ = "bois%d%s" % (g, sens); return f


def nomme(nom, p):
    def f(T): p(T)
    f.__name__ = nom; return f


def lueur(T, coul="#ffd890", coeur="#fff6dc", r=0.55):
    """Verre éclairé de l'intérieur : cœur clair, bords plus chauds."""
    d = np.hypot((T.s - T.w / 2) / (T.w / 2), (T.t - T.h_ / 2) / (T.h_ / 2)); T.c = mel(hexa(coeur), hexa(coul), lisse(0.1, r * 2, d)); T.g[:] = 1


# ------------------------------------------------------------------------------------------------ chaises
def pied_tourne(o, p0, p1, r, p, cle, N=5):
    tube(o, p0, p1, r, p, N, 4, cle=cle, r1=r * 0.78)


@meuble("chaise_bistrot", (1, 1, 1), matiere="bois")
def chaise_bistrot(o):
    """Chaise de café en bois courbé : assise ronde cannée, dossier en arceau, cercle entre les pieds."""
    b = bois_n("#955b34", "#5f351f", 1301, "t", 0.5); b2 = bois_n("#955b34", "#5f351f", 1301, "s", 0.5); C = (8.0, 8.4)
    def cannage(T):
        """Cannage : brins en long, en large et en biais, petits trous sombres."""
        b2(T); d = T.disque(T.w / 2, T.h_ / 2, T.w / 2 - 1.0); c = mel(hexa("#b58f55"), hexa("#93703f"), bruit3(T.P, 0.8, 1302, 3)); k = T.m(d, 0.3); T.c = mel(T.c, c, k); u, v = T.s / 0.62, T.t / 0.62; tr = np.hypot(u % 1 - 0.5, v % 1 - 0.5) < 0.27; T.c = np.where((tr & (d < -0.15))[..., None], hexa("#4a3219"), T.c); T.h -= 0.10 * tr * (d < 0); T.mettre(np.abs(d) - 0.10, "#22140b", 0.7, haut=-0.1)
    o.cylindre((C[0], 8.2, C[1]), (0, 1, 0), [(5.3, 1.0), (5.3, 0)], 12, b2, D=4, haut=cannage, bas=b2, cle="assise")
    for sx, sz in ((-1, 1), (1, 1)): pied_tourne(o, (C[0] + sx * 4.6, 0, C[1] + 4.7), (C[0] + sx * 3.7, 8.3, C[1] + 3.6), 0.62, b, "pied")
    # montants arrière et arceau d'une seule pièce courbée
    P = [(-4.4, 0.0, -5.0), (-3.9, 8.6, -4.2), (-3.75, 12.6, -4.9), (-2.9, 15.6, -5.5), (-1.1, 16.9, -5.8), (1.1, 16.9, -5.8), (2.9, 15.6, -5.5), (3.75, 12.6, -4.9), (3.9, 8.6, -4.2), (4.4, 0.0, -5.0)]; P = [(C[0] + x, y, C[1] + z) for x, y, z in P]
    for i, (a, c) in enumerate(zip(P[:-1], P[1:])): o.barre(a, c, 0.95, 0.95, b2, "ahrb", haut=(0, 0, 1), D=4, cle=("arc", min(i, 8 - i)))
    def arceau(T):
        """Second arceau, à l'intérieur du premier : découpé dans une plaque."""
        b2(T); L = [(T.w / 2 - 2.1, T.h_), (T.w / 2 - 2.1, T.h_ * 0.42), (T.w / 2 - 1.5, T.h_ * 0.16), (T.w / 2, 0.5), (T.w / 2 + 1.5, T.h_ * 0.16), (T.w / 2 + 2.1, T.h_ * 0.42), (T.w / 2 + 2.1, T.h_)]; d = np.min([T.trait(*p, *q) for p, q in zip(L[:-1], L[1:])], 0) - 0.42; T.a = np.where(d < 0, 1.0, 0.0); T.h += 0.4 * np.sqrt(np.clip(-d / 0.42, 0, 1))
    y0, y1, z0, z1 = 9.0, 15.6, C[1] - 4.25, C[1] - 5.45; ajouree(o.plan([(C[0] - 2.8, y1, z1), (C[0] + 2.8, y1, z1), (C[0] + 2.8, y0, z0), (C[0] - 2.8, y0, z0)], arceau, "arceau", 5, double=True, ao=0.3))
    N = 8; R = 4.1; Q = [(C[0] + R * math.cos(2 * math.pi * k / N), 3.6, C[1] - 0.1 + (R + 0.2) * math.sin(2 * math.pi * k / N)) for k in range(N)]
    for k in range(N): o.barre(Q[k], Q[(k + 1) % N], 0.55, 0.55, b2, "ahr", D=3.5, cle="cercle")
    o.solide((2.4, 0, 2.9, 13.6, 9.2, 13.6))


@meuble("chaise_paillee", (1, 1, 1), matiere="bois")
def chaise_paillee(o):
    """Chaise de ferme : montants de hêtre, trois barreaux galbés, assise de paille tressée en quatre coins."""
    b = bois_n("#c09a62", "#8f6a3c", 1311, "t", 0.5); b2 = bois_n("#c09a62", "#8f6a3c", 1311, "s", 0.5)
    for x in (4.1, 11.9):
        o.barre((x, 0, 12.0), (x, 9.6, 12.0), 1.3, 1.3, b, "ahrbd", haut=(0, 0, 1), D=4, cle="pieda"); o.barre((x, 0, 4.0), (x, 9.4, 4.2), 1.3, 1.3, b, "ahrb", haut=(0, 0, 1), D=4, cle="piedr"); o.barre((x, 9.2, 4.2), (x, 19.4, 3.2), 1.25, 1.25, b, "ahrbd", haut=(0, 0, 1), D=4, cle="montant")
    def dos(T): b2(T); T.a = np.where(T.t > 0.55 * (np.abs(T.s - T.w / 2) / (T.w / 2)) ** 2, 1.0, 0.0)
    for i, y in enumerate((11.6, 14.4, 17.2)): z = 4.1 - 0.098 * (y - 9.2); o.boite((4.6, y, z - 0.35), (11.4, y + 1.7, z + 0.3), dos, "ar", D=4, cle="dossier", h=(b2, {"D": 3}), b=(b2, {"D": 2}))
    def paille(T):
        """Tressage de paille : brins couchés vers chaque bord, quatre triangles."""
        x, y = T.s - T.w / 2, T.t - T.h_ / 2; k = np.abs(x) > np.abs(y); u = np.where(k, y, x); w = np.where(k, np.abs(x), np.abs(y)); T.c = mel(hexa("#b59a56"), hexa("#86702f"), 0.75 * bruit3(P3(u * 3.4, w * 0.3, k * 7.0), 1, 1312, 3)); q = (w / 0.62) % 1; T.h += 0.16 * np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1)); T.c *= (0.72 + 0.34 * np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1)))[..., None]; T.mettre(np.abs(np.abs(x) - np.abs(y)) - 0.10, "#4d3d18", 0.6, haut=-0.12); T.usure("#6d5520", 0.5, 0.25, 1313, 1.2)
    def tranche(T): T.c = mel(hexa("#ab9150"), hexa("#7d682c"), bruit3(P3(T.s * 3.0, T.t * 0.3, 1), 1, 1314, 3)); q = (T.s / 0.62) % 1; T.h += 0.1 * np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1)); T.c *= (0.7 + 0.35 * np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1)))[..., None]
    o.coussin((3.3, 8.0, 3.7), (12.7, 9.7, 12.7), tranche, 0.55, "agdr", D=4, h=paille, cle="paille")
    for y in (3.0, 5.6): o.barre((4.4, y, 12.0), (11.6, y, 12.0), 0.7, 0.7, b2, "ahrb", D=3.5, cle="barreau"); [o.barre((x, y - 0.8, 4.3), (x, y - 0.8, 11.7), 0.7, 0.7, b2, "ahrb", D=3.5, cle="barreau2") for x in (4.1, 11.9)]
    o.barre((4.4, 4.2, 4.1), (11.6, 4.2, 4.1), 0.7, 0.7, b2, "ahrb", D=3.5, cle="barreau"); o.solide((3, 0, 3, 13, 9.7, 13))


# ------------------------------------------------------------------------------------------------ tables
@meuble("table_bistrot", (1, 1, 1), matiere="metal")
def table_bistrot(o):
    """Guéridon de café : marbre clair cerclé de laiton, pied de fonte à quatre griffes."""
    fo = nomme("fonte_noire", avec(fonte, "#34383a", 1321, 0.22)); la = nomme("laiton_t", avec(acier, "#9a7d42", 1322, "s", 0.4))
    def marbre(T):
        T.fond("#c9c5ba"); voile(T, 0.10, 1323, 0.3); q = np.abs(bruit3(T.P, (0.22, 0.22, 0.22), 1324, 4) - 0.5); T.c = mel(T.c, hexa("#7f7c76"), 0.75 * lisse(0.035, 0.0, q)); q = np.abs(bruit3(T.P, 0.42, 1325, 4) - 0.5); T.c = mel(T.c, hexa("#9b8f7c"), 0.5 * lisse(0.02, 0.0, q)); T.b += 0.25
        T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, T.w / 2 - 0.5)) - 0.09, "#5c4a22", 0.7); T.c = mel(T.c, hexa("#6b5136"), 0.45 * lisse(0.12, 0.0, np.abs(T.disque(T.w * 0.62, T.h_ * 0.40, 1.3)))); T.crasse(0.10, 1326, 0.6, 0)
    o.cylindre((8, 14.6, 8), (0, 1, 0), [(7.2, 1.4), (7.2, 0.0)], 14, la, D=4, haut=marbre, bas=fo, cle="plateau")
    def fut(T): fo(T); T.c *= (0.86 + 0.28 * (np.abs((T.s / T.w * 2) % 1 - 0.5) * 2))[..., None]
    o.cylindre((8, 0, 8), (0, 1, 0), [(2.2, 14.6), (0.95, 13.2), (0.85, 6.6), (1.45, 5.6), (0.95, 4.8), (1.7, 2.6)], 8, fut, D=4, cle="fut")
    for k in range(4):
        with o.place(8, 0, 8, ry=45 + 90 * k):
            with o.piece("griffe"):
                for (z0, y0, e0), (z1, y1, e1) in (((1.0, 3.6, 1.5), (4.2, 1.7, 1.2)), ((4.2, 1.7, 1.2), (6.6, 0.75, 1.5))): o.plan([(-0.75, y0 + e0 / 2, z0), (0.75, y0 + e0 / 2, z0), (0.75, y1 + e1 / 2, z1), (-0.75, y1 + e1 / 2, z1)], fo, D=4); [o.plan([(s * 0.75, y1 + e1 / 2, z1), (s * 0.75, y0 + e0 / 2, z0), (s * 0.75, y0 - e0 / 2, z0), (s * 0.75, y1 - e1 / 2, z1)][::s], fo, ("flanc", s, z0), 4) for s in (1, -1)]
                o.plan([(-0.75, 1.5, 6.6), (0.75, 1.5, 6.6), (0.75, 0, 6.6), (-0.75, 0, 6.6)], fo, D=4)
    o.solide((0.8, 14, 0.8, 15.2, 16, 15.2), (5, 0, 5, 11, 14, 11))


@meuble("table_rustique", (1, 1, 1), matiere="bois")
def table_rustique(o):
    """Table de ferme : plateau de planches épaisses à emboîtures, tiroir, entretoise usée par les pieds."""
    b = bois_n("#b07c48", "#7a5230", 1331, "s", 0.5); bt = bois_n("#a3713f", "#6f4a2a", 1332, "t", 0.5); bs = bois_n("#a3713f", "#6f4a2a", 1332, "s", 0.4)
    def plateau(T):
        bois(T, "#b98550", "#805733", 1333, "s", 3.75, 0.68, 0.6); T.mettre(np.minimum(np.abs(T.s - 1.7), np.abs(T.s - T.w + 1.7)) - 0.08, "#22150b", 0.7, haut=-0.1); q = bruit3(T.P, 0.35, 1334, 3); T.c = mel(T.c, hexa("#3b2613"), 0.30 * lisse(0.55, 0.8, q))
        for x, y in ((0.8, 2.0), (0.8, 7.5), (0.8, 13.0), (15.2, 2.0), (15.2, 7.5), (15.2, 13.0)): T.mettre(T.disque(x, y, 0.20), "#24170d", 0.9)
        T.mettre(T.trait(5.0, 9.6, 8.2, 9.2, 0.10), "#3b2613", 0.5); T.mettre(T.trait(5.8, 10.6, 8.0, 10.4, 0.08), "#3b2613", 0.45)
    o.boite((0.0, 14.4, 0.5), (16.0, 16.0, 15.5), b, "agdr", D=4, h=(plateau, {"D": 4}), b=(bs, {"D": 1.5}))
    for x in (1.3, 12.7):
        for z in (1.7, 12.3): o.boite((x, 0, z), (x + 2.0, 14.4, z + 2.0), bt, "agdr", D=4, cle="pied")
    def ceinture(T): bs(T); T.c *= (1 - 0.30 * np.exp(-T.t / 0.5))[..., None]
    o.boite((3.3, 11.4, 13.4), (12.7, 14.4, 13.9), ceinture, "ar", D=3.5, cle="ceint"); o.boite((3.3, 11.4, 2.1), (12.7, 14.4, 2.6), ceinture, "ar", D=3, cle="ceint"); [o.boite((x, 11.4, 3.7), (x + 0.5, 14.4, 12.3), ceinture, "gd", D=3, cle="ceintc") for x in (1.7, 13.8)]
    def tiroir(T): b(T); T.mettre(np.abs(T.rect(0.35, 0.3, T.w - 0.35, T.h_ - 0.3)) - 0.07, "#22150b", 0.6, haut=-0.08)
    o.boite((5.0, 11.8, 13.9), (11.0, 14.1, 14.25), tiroir, "aghdb", D=4); o.cylindre((8, 12.9, 14.25), (0, 0, 1), [(0.55, 0.8), (0.35, 0)], 6, nomme("bouton", avec(fonte, "#3a3835", 1335, 0.1)), D=5, haut=nomme("bouton", avec(fonte, "#3a3835", 1335, 0.1)))
    for x in (1.9, 13.1): o.boite((x, 2.6, 3.7), (x + 1.0, 4.0, 12.3), bs, "gdh", D=3.5, cle="traverse")
    o.boite((2.9, 2.7, 7.4), (13.1, 3.9, 8.6), nomme("entretoise", lambda T: (bs(T), T.usure("#b08a5a", 0.6, 0.5, 1336, 1.0))), "arhb", D=3.5); o.solide((0, 14, 0.5, 16, 16, 15.5), (1.3, 0, 1.7, 14.7, 14, 14.3))


# ------------------------------------------------------------------------------------------------ voie de mine
def P_rail(T):
    fonte(T, "#5a4a40", 1341, 0.75); T.c = mel(T.c, hexa("#6e4630"), 0.45 * bruit3(T.P, 0.8, 1342, 3))


def P_dessus(T):
    """Table de roulement : acier poli au milieu, rouille au bord."""
    P_rail(T); u = np.minimum(T.s, T.w - T.s) if T.w < T.h_ else np.minimum(T.t, T.h_ - T.t); T.c = mel(T.c, hexa("#a9a69f") * (0.88 + 0.2 * bruit3(T.P, (0.4, 0.4, 0.4), 1343, 2))[..., None], lisse(0.10, 0.30, u)); T.b += 0.3


def traverse(o, x0, x1, z, y=0.0, l=2.4, h=1.9, ry=0.0, g=0):
    """Traverse de chêne noircie, tire-fond peints de chaque côté des rails."""
    def p(T):
        bois(T, "#735539", "#463120", 1351 + g % 3, "s", 0, 0.7, 0.4); T.crasse(0.3, 1354, 0.6, 0.3, (0.10, 0.08, 0.06))
        if T.w > 9 and T.h_ > 1.2 and abs(T.n[1]) > 0.7:
            for q in (4 - x0 - 1.35, 4 - x0 + 1.35, 12 - x0 - 1.35, 12 - x0 + 1.35): T.vis(q, T.h_ / 2, 0.34, "#7a5d48")
    p.__name__ = "traverse%d" % (g % 3)
    with o.place(0, y, z, ry=ry, pivot=((x0 + x1) / 2, 0, 0)): o.boite((x0, 0, -l / 2), (x1, h, l / 2), p, "agdh" + ("r" if True else ""), D=3.5, cle=("trav", g % 3, round(x1 - x0, 1)))


def cailloux(T, g=1361, bord=True):
    """Pierres du ballast posées à plat : percé entre les pierres, plus rares vers les bords."""
    a = np.random.default_rng(g); T.fond("#5a554e"); T.a[:] = 0
    for i in range(int(T.w * T.h_ * 0.9)):
        x, y, r, t = a.uniform(0.5, T.w - 0.5), a.uniform(0.0, T.h_), a.uniform(0.22, 0.62), a.uniform(0, 3.1); e = min(x, T.w - x) / 2.2 if bord else 1
        if a.random() > min(1, 0.25 + e): continue
        u, v = (T.s - x) * math.cos(t) + (T.t - y) * math.sin(t), -(T.s - x) * math.sin(t) + (T.t - y) * math.cos(t); d = np.maximum(np.abs(u) - r, np.abs(v) - r * 0.72) + 0.25 * r * (np.abs(u) + np.abs(v)) / r - 0.12; k = d < 0; c = hexa(("#6d675e", "#57524b", "#7c766b", "#4a4641")[i % 4]) * a.uniform(0.85, 1.12); T.c = np.where(k[..., None], c * (1.10 - 0.35 * lisse(-0.35, 0.35, v / r))[..., None], T.c); T.a = np.where(k, 1.0, T.a)


def rail_droit(o, L, y=1.9):
    for x in (4.0, 12.0):
        o.boite((x - 1.1, y, 0), (x + 1.1, y + 0.4, L), P_rail, "gdh", D=3, cle=("patin", L)); o.boite((x - 0.6, y + 0.4, 0), (x + 0.6, y + 1.3, L), P_rail, "gd", D=3.5, cle=("champ", L), h=(P_dessus, {"D": 3.5}))


@meuble("rail_mine", (1, 1, 1), matiere="metal")
def rail_mine(o):
    ajouree(o.plan([(0.4, 0.12, 0), (15.6, 0.12, 0), (15.6, 0.12, 16), (0.4, 0.12, 16)], cailloux, D=3.5, ao=0.6))
    for i, z in enumerate((2.6, 8.0, 13.4)): traverse(o, (1.2, 1.7, 1.3)[i], (14.6, 14.7, 14.9)[i], z, 0, 2.5, 1.9, (0.8, -1.2, 0.5)[i], i)
    rail_droit(o, 16); o.solide((0, 0, 0, 16, 2, 16))


@meuble("rail_mine_pente", (1, 1, 1), matiere="metal")
def rail_mine_pente(o):
    """La même voie, à 45 degrés : elle monte vers l'avant."""
    L = 16 * math.sqrt(2)
    with o.place(0, 0, 0, rx=-45):
        for i in range(4): traverse(o, (1.2, 1.7, 1.3, 1.6)[i], (14.6, 14.7, 14.9, 14.5)[i], L * (i + 0.5) / 4, 0.0, 2.5, 1.35, (0.8, -1.2, 0.5, -0.6)[i], i)
        rail_droit(o, L, 1.35)
        for x in (1.9, 13.1): o.boite((x - 0.6, -1.6, 0), (x + 0.6, 0.0, L), bois_n("#735539", "#463120", 1355, "s"), "agdb", D=2.5, cle="longrine")
    o.solide((0, 0, 0, 16, 4, 4), (0, 0, 4, 16, 8, 8), (0, 0, 8, 16, 12, 12), (0, 0, 12, 16, 16, 16))


@meuble("rail_mine_virage", (1, 1, 1), matiere="metal")
def rail_mine_virage(o):
    """Quart de tour entre l'avant et la gauche, centré sur le coin avant gauche."""
    C = np.array([0.0, 0.0, 16.0]); pt = lambda r, a, y: C + np.array([r * math.sin(a), y, -r * math.cos(a)])
    ajouree(o.plan([(0.2, 0.12, 0.6), (15.4, 0.12, 0.6), (15.4, 0.12, 16), (0.2, 0.12, 16)], nomme("cailloux_v", lambda T: (cailloux(T, 1362, False), T.a.__imul__((np.hypot(T.s + 0.2, T.h_ - T.t) < 14.8) & (np.hypot(T.s + 0.2, T.h_ - T.t) > 1.6)))), D=3.5, ao=0.6))
    for i, a in enumerate((9, 29, 45, 61, 81)):
        with o.place(0, 0, 16, ry=0):
            t = math.radians(a); d = np.array([math.sin(t), 0, -math.cos(t)]); o.barre(d * (2.0 if i % 2 else 2.6) + [0, 0.95, 0], d * 14.7 + [0, 0.95, 0], 2.3, 1.9, nomme("travv", lambda T: (bois(T, "#735539", "#463120", 1356, "s", 0, 0.7, 0.4), T.crasse(0.3, 1354, 0.6, 0.3, (0.10, 0.08, 0.06)))), "ahrd", D=3.5, cle=("travv", i % 2))
    for r, n in ((4.0, 3), (12.0, 5)):
        for k in range(n):
            a, b = math.pi / 2 * k / n, math.pi / 2 * (k + 1) / n; q = lambda r0, y0, r1, y1: [pt(r1, a, y1), pt(r1, b, y1), pt(r0, b, y0), pt(r0, a, y0)]
            o.plan(q(r - 0.6, 3.2, r + 0.6, 3.2), P_dessus, ("vd", n), 3.5, ao=0.6); o.plan(q(r - 1.1, 2.3, r + 1.1, 2.3), P_rail, ("vp", n), 3)
            o.plan([pt(r + 0.6, b, 3.2), pt(r + 0.6, a, 3.2), pt(r + 0.6, a, 2.3), pt(r + 0.6, b, 2.3)], P_rail, ("ve", n), 3.5); o.plan([pt(r - 0.6, a, 3.2), pt(r - 0.6, b, 3.2), pt(r - 0.6, b, 2.3), pt(r - 0.6, a, 2.3)], P_rail, ("vi", n), 3.5)
            o.plan([pt(r + 1.1, b, 2.3), pt(r + 1.1, a, 2.3), pt(r + 1.1, a, 1.9), pt(r + 1.1, b, 1.9)], P_rail, ("vf", n), 3)
    o.solide((0, 0, 0, 16, 2, 16))


# ------------------------------------------------------------------------------------------------ balustrade de fer (poteau et côté, comme une barrière)
def P_fer(T): fonte(T, "#3b464e", 1371, 0.10); T.usure("#6a6e70", 0.55, 0.10, 1372, 1.6)


@meuble("balustrade_fer_poteau", (1, 1, 1), matiere="metal")
def balustrade_fer_poteau(o):
    def fut(T): P_fer(T); [T.mettre(np.abs(T.t - y) - e, "#3d4245", 0.9, haut=0.25, rond=0.15) for y, e in ((2.4, 0.35), (6.2, 0.28), (12.6, 0.45))]
    o.boite((7.15, 0, 7.15), (8.85, 15.0, 8.85), fut, "agdr", D=5, cle="fut", rond=0.2); o.boite((6.8, 15.0, 6.8), (9.2, 16.0, 9.2), P_fer, "agdrhb", D=5, cle="chapeau", rond=0.25); o.solide((6, 0, 6, 10, 16, 10))


@meuble("balustrade_fer_cote", (1, 1, 1), matiere="metal")
def balustrade_fer_cote(o):
    """Demi-travée, du poteau vers le fond (nord) : main courante, frise de cercles, barreaux ronds, lisse basse."""
    o.boite((7.1, 14.3, 0), (8.9, 15.3, 7.2), P_fer, "gdhb", D=4, cle="main"); o.boite((7.4, 1.4, 0), (8.6, 2.3, 7.2), P_fer, "gdhb", D=4, cle="lisse")
    def travee(T):
        """Vu du flanc : t depuis le haut, s depuis le poteau ; tout est rond et ombré."""
        P_fer(T); s, t = T.s, T.t; d = np.full(s.shape, 9.0); h = np.zeros(s.shape)
        def pose(e, r): nonlocal d, h; d = np.minimum(d, e); h[:] = np.maximum(h, 0.45 * np.sqrt(np.clip(-e / r, 0, 1)))
        for x in (T.w, T.w - 2.667, T.w - 5.333): pose(np.maximum(np.abs(s - x) - 0.36, 2.9 - t), 0.36); [pose(np.hypot((s - x) / 0.72, (t - y) / 0.5) * 0.6 - 0.6, 0.5) for y in (7.4,)]
        pose(np.abs(t - 3.0) - 0.30, 0.30)
        for x in (T.w - 1.333, T.w - 4.0, T.w - 6.667): pose(np.abs(np.hypot(s - x, t - 1.55) - 0.92) - 0.27, 0.27)
        T.a = np.where(d < 0, 1.0, 0.0); T.h += h; T.c *= (0.72 + 0.5 * h / 0.45)[..., None]
    f = o.plan([(8, 14.3, 7.2), (8, 14.3, 0), (8, 2.3, 0), (8, 2.3, 7.2)], travee, D=5, double=True, ao=0.3); ajouree(f); o.solide((7, 0, 0, 9, 15, 7))


# ------------------------------------------------------------------------------------------------ file d'attente
@meuble("barriere_file_attente_poteau", (1, 1, 1), matiere="metal")
def barriere_poteau(o):
    ch = nomme("chrome_f", avec(acier, "#a4a8aa", 1381, "t", 0.5)); no = nomme("noir_f", avec(plastique, "#25282b", 1382, 0.3))
    def base(T): acier(T, "#9da1a3", 1383, "s", 0.4); T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 2.4)) - 0.06, "#4a4e50", 0.5); T.crasse(0.2, 1384, 0.8, 0)
    o.cylindre((8, 0, 8), (0, 1, 0), [(2.2, 0.9), (3.0, 0.45), (3.0, 0)], 10, ch, D=4, haut=base); o.cylindre((8, 0.8, 8), (0, 1, 0), [(0.72, 11.0), (0.72, 0)], 8, ch, D=4, cle="fut"); o.cylindre((8, 11.8, 8), (0, 1, 0), [(0.6, 4.1), (1.05, 3.6), (1.05, 0)], 8, no, D=4, haut=no, bas=no, cle="tete"); o.solide((6, 0, 6, 10, 16, 10))


@meuble("barriere_file_attente_cote", (1, 1, 1), matiere="tissu")
def barriere_cote(o):
    """Sangle à enrouleur, bleu nuit, liserés clairs."""
    def sangle(T): tissu(T, "#2c3b52", 1385, 0.07, 0.05, 0.2); T.mettre(np.abs(T.t - 0.32) - 0.09, "#b9bcb8", 0.75); T.mettre(np.abs(T.t - T.h_ + 0.32) - 0.09, "#b9bcb8", 0.75); T.c *= (0.9 + 0.12 * np.sin(T.s * 0.9))[..., None]
    o.boite((7.8, 12.4, 0), (8.2, 14.6, 7.0), sangle, "gd", D=5, h=(sangle, {"D": 1}), b=(sangle, {"D": 1}), cle="sangle"); o.solide((7.3, 12, 0, 8.7, 15, 7))


# ------------------------------------------------------------------------------------------------ lampes
@meuble("lampe_urgence", (1, 1, 1), matiere="metal", lumiere=11)
def lampe_urgence(o):
    """Hublot de secours au plafond : embase d'acier, verre rouge allumé derrière son panier (peint sur le verre : autant de faces qu'avant)."""
    e = nomme("embase", avec(fonte, "#4a4f52", 1391, 0.25))
    def barreaux(T, d): av, g = T.c.copy(), T.g.copy(); e(T); k = d < 0; om = np.clip(1 - np.maximum(d, 0) / 0.35, 0, 1); T.c = np.where(k[..., None], T.c * 1.1, av * (1 - 0.35 * om)[..., None]); T.g = np.where(k, 0.0, g); T.h += 0.3 * k
    def rouge(T): T.c = mel(hexa("#ff7a5c"), hexa("#b81c12"), lisse(0.0, 1.0, np.abs(T.t / T.h_ - 0.45) * 1.7)); T.g[:] = 1; barreaux(T, np.minimum(np.minimum(np.minimum(T.s, T.w - T.s) - 0.20, np.abs(T.t - 0.22) - 0.22), np.abs(T.t - T.h_ + 0.25) - 0.25))
    def fond_(T): u, v = T.s - T.w / 2, T.t - T.h_ / 2; r = np.hypot(u, v); T.c = mel(hexa("#ff9a78"), hexa("#c22116"), lisse(0.1, 1.0, r / (T.w / 2))); T.g[:] = 1; barreaux(T, np.minimum(np.minimum(np.abs(u), np.abs(v)) - 0.22, np.minimum(np.abs(r - 1.5) - 0.2, T.w / 2 * 0.90 - r)))
    o.boite((4.2, 14.6, 4.2), (11.8, 16.0, 11.8), e, "agdrb", D=4, rond=0.25); o.cylindre((8, 10.8, 8), (0, 1, 0), [(3.3, 3.8), (3.0, 0)], 6, rouge, D=5, bas=fond_, lum=True, cle="verre"); o.solide((4, 10.5, 4, 12, 16, 12))


def lampe_mineur(o, y):
    """Lampe de mineur : réservoir de laiton, verre épais et flamme, cheminée d'acier, anneau ; y : hauteur du dessous."""
    la = nomme("laiton_m", lambda T: (acier(T, "#94763d", 1401, "s", 0.4), T.crasse(0.30, 1402, 1.0, 0.4, (0.20, 0.14, 0.06)))); ac = nomme("acier_m", avec(fonte, "#5b5f60", 1403, 0.25))
    def reservoir(T): la(T); T.mettre(np.abs(T.t - 0.5) - 0.12, "#4d3a18", 0.6, haut=-0.08); T.mettre(np.abs(T.t - T.h_ + 0.4) - 0.12, "#4d3a18", 0.6, haut=-0.08)
    def verre_(T):
        q = np.hypot((T.s - T.w / 2) / (T.w * 0.42), (T.t - T.h_ * 0.60) / (T.h_ * 0.40)); T.c = mel(hexa("#fff3c8"), hexa("#e69a3c"), lisse(0.15, 1.15, q)); T.mettre(np.minimum(T.s, T.w - T.s) - 0.14, "#6d5020", 0.8); T.g[:] = 1
    def cheminee(T):
        ac(T); q = (np.abs((T.s / 0.55) % 1 - 0.5) < 0.26) & (np.abs((T.t / 0.55) % 1 - 0.5) < 0.26) & (T.t > 0.6) & (T.t < T.h_ - 0.5); T.c = np.where(q[..., None], hexa("#1a1c1d"), T.c); T.h -= 0.1 * q
    c = (8, y, 8)
    o.cylindre(c, (0, 1, 0), [(2.2, 2.6), (2.6, 2.2), (2.6, 0.3), (2.3, 0)], 8, reservoir, D=4, haut=la, bas=la, cle="reservoir"); o.cylindre((8, y + 2.6, 8), (0, 1, 0), [(1.75, 2.9), (1.75, 0)], 8, verre_, D=5, lum=True, cle="verre"); o.cylindre((8, y + 5.5, 8), (0, 1, 0), [(2.2, 0.6), (2.2, 0)], 8, la, D=4, haut=la, bas=la, cle="bague")
    o.cylindre((8, y + 6.1, 8), (0, 1, 0), [(1.1, 2.7), (1.55, 2.3), (1.55, 0)], 8, cheminee, D=5, haut=la, cle="cheminee")
    for k in range(4): a = math.pi / 4 + math.pi / 2 * k; x, z = 8 + 2.25 * math.cos(a), 8 + 2.25 * math.sin(a); o.barre((x, y + 2.3, z), (x, y + 5.7, z), 0.42, 0.42, la, "ahrb", haut=(math.cos(a), 0, math.sin(a)), D=3, cle="tige")
    return y + 8.8


def anneau_m(o, y, haut=1.4):
    def f(T): fonte(T, "#5b5f60", 1404, 0.2); d = np.abs(np.hypot(T.s - T.w / 2, T.t - T.h_ / 2) - T.w / 2 + 0.32) - 0.26; T.a = np.where(d < 0, 1.0, 0.0)
    ajouree(o.plan([(8 - haut / 2, y + haut, 8), (8 + haut / 2, y + haut, 8), (8 + haut / 2, y, 8), (8 - haut / 2, y, 8)], f, "anneau", 6, double=True, ao=0.2))


@meuble("lampe_mineur_sol", (1, 1, 1), matiere="metal", lumiere=15)
def lampe_mineur_sol(o): y = lampe_mineur(o, 0.0); anneau_m(o, y - 0.2, 1.8); o.solide((5, 0, 5, 11, 10, 11))


@meuble("lampe_mineur_plafond", (1, 1, 1), matiere="metal", lumiere=15, sol=False)
def lampe_mineur_plafond(o):
    """Pendue à un crochet vissé sous une poutre, par sa chaîne."""
    y = lampe_mineur(o, 3.4); anneau_m(o, y - 0.2); fe = nomme("acier_m", avec(fonte, "#5b5f60", 1403, 0.25))
    def chaine(T): fe(T); d = np.abs(np.hypot((T.s - T.w / 2) / 0.42, ((T.t / 0.95) % 1 - 0.5) * 0.95 / 0.62) - 0.75) - 0.28; T.a = np.where(d < 0, 1.0, 0.0)
    for r in (45, 135):
        with o.place(8, 0, 8, ry=r): ajouree(o.plan([(-0.6, 15.6, 0), (0.6, 15.6, 0), (0.6, y + 0.9, 0), (-0.6, y + 0.9, 0)], chaine, "chaine", 6, double=True, ao=0.2))
    o.cylindre((8, 15.4, 8), (0, 1, 0), [(1.3, 0.6), (1.3, 0)], 6, fe, D=4, bas=fe); o.solide((5, 3.4, 5, 11, 16, 11))


@meuble("lampe_mineur_mur", (1, 1, 1), matiere="metal", lumiere=15, sol=False)
def lampe_mineur_mur(o):
    """Pendue au bout d'une potence de fer, vissée au mur (z = 0)."""
    y = lampe_mineur(o, 2.8); anneau_m(o, y - 0.2, 1.3); fe = nomme("acier_m", avec(fonte, "#5b5f60", 1403, 0.25))
    def platine(T): fe(T); [T.vis(T.w / 2, q, 0.3, "#8b8d8c") for q in (0.8, T.h_ - 0.8)]
    o.boite((6.9, 9.4, 0), (9.1, 14.6, 0.5), platine, "agdhb", D=4); o.barre((8, 13.2, 0.4), (8, 13.2, 8.6), 0.7, 0.8, fe, "ahrbd", D=4); o.barre((8, 10.0, 0.4), (8, 12.8, 5.4), 0.5, 0.6, fe, "ahrb", D=4); o.barre((8, 12.9, 8.0), (8, y + 0.9, 8.0), 0.4, 0.4, fe, "ahrb", haut=(0, 0, 1), D=4); o.solide((5, 3, 1, 11, 13, 11))


# ------------------------------------------------------------------------------------------------ projecteur
def tete_projecteur(o):
    """Tête de projecteur, centre au milieu du boîtier, verre vers l'avant (z) : boîtier à ailettes, cadre, visière, verre allumé."""
    co = nomme("boitier", avec(peinture, "#747b70", 1411, 0.30, 0.2)); no = nomme("cadre_p", avec(peinture, "#2c3033", 1412, 0.25, 0.15))
    def ailettes(T): co(T); q = np.abs((T.s / 0.95) % 1 - 0.5); T.h -= 0.25 * (q < 0.2); T.c *= np.where(q < 0.2, 0.62, 1.0)[..., None]
    def dos(T): co(T); persiennes(T, 1.0, 1.0, T.w - 1.0, T.h_ - 1.0, 0.95); T.mettre(T.rect(T.w / 2 - 0.9, T.h_ - 1.0, T.w / 2 + 0.9, T.h_ - 0.2), "#1d1f21", 1)
    x, h = 4.9, 3.7
    A = [(-x, h, 1.6), (x, h, 1.6), (x, -h, 1.6), (-x, -h, 1.6)]; Bp = [(-x * 0.78, h * 0.74, -2.6), (x * 0.78, h * 0.74, -2.6), (x * 0.78, -h * 0.74, -2.6), (-x * 0.78, -h * 0.74, -2.6)]
    o.plan([Bp[0], Bp[1], A[1], A[0]], ailettes, "dessus", 4); o.plan([A[3], A[2], Bp[2], Bp[3]], ailettes, "dessous", 3); o.plan([Bp[0], A[0], A[3], Bp[3]], ailettes, "flancg", 4); o.plan([A[1], Bp[1], Bp[2], A[2]], ailettes, "flancd", 4); o.plan([Bp[1], Bp[0], Bp[3], Bp[2]], dos, "dos", 4)
    def verre_(T):
        q = np.hypot((T.s - T.w / 2) / (T.w * 0.5), (T.t - T.h_ / 2) / (T.h_ * 0.5)); T.c = mel(hexa("#fffaea"), hexa("#f0c878"), lisse(0.15, 1.2, q)); d = np.minimum(np.abs(T.s - T.w * 0.33), np.abs(T.s - T.w * 0.67)) - 0.10; T.mettre(d, "#8a6a30", 0.55); T.mettre(T.rect(T.w * 0.2, T.h_ / 2 - 0.3, T.w * 0.8, T.h_ / 2 + 0.3, 0.3), "#ffffff", 0.9); T.g[:] = 1
    o.boite((-x - 0.4, -h - 0.4, 1.6), (x + 0.4, h + 0.4, 2.5), no, "gdhb", D=4, cle="cadre", rond=0.2)
    def cadre_(T): no(T); T.a = np.where(T.rect(0.8, 0.8, T.w - 0.8, T.h_ - 0.8) < 0, 0.0, 1.0); [T.vis(a, b, 0.24, "#8d9092") for a in (0.42, T.w - 0.42) for b in (0.42, T.h_ - 0.42)]
    ajouree(o.plan([(-x - 0.4, h + 0.4, 2.5), (x + 0.4, h + 0.4, 2.5), (x + 0.4, -h - 0.4, 2.5), (-x - 0.4, -h - 0.4, 2.5)], cadre_, "facade", 4)); o.plan([(-x - 0.3, h + 0.3, 2.2), (x + 0.3, h + 0.3, 2.2), (x + 0.3, -h - 0.3, 2.2), (-x - 0.3, -h - 0.3, 2.2)], verre_, "verre", 4, lum=True)
    o.plan([(-x - 0.4, h + 0.45, 2.4), (x + 0.4, h + 0.45, 2.4), (x + 0.4, h - 0.3, 4.6), (-x - 0.4, h - 0.3, 4.6)], no, "visiere", 4, double=True)


def etrier(o, bas, larg=5.9, h=4.6):
    """Étrier plat qui tient la tête par ses deux axes ; bas : -1 dessous, 1 dessus."""
    fe = nomme("etrier", avec(fonte, "#474b4d", 1413, 0.35))
    for x in (-larg, larg - 0.6): o.boite((x, min(0, bas * h) - (0.8 if bas < 0 else 0.8), -0.8), (x + 0.6, max(0, bas * h) + 0.8, 0.8), fe, "agdrh", D=4, cle="branche")
    y = bas * h; o.boite((-larg, y - 0.3 + (0.4 if bas > 0 else -0.4), -0.8), (larg, y + 0.3 + (0.4 if bas > 0 else -0.4), 0.8), fe, "ahbr", D=4, cle="semelle"); [o.cylindre((s * larg, 0, 0), (s, 0, 0), [(0.75, 0.5), (0.75, 0)], 6, fe, D=4, haut=nomme("ecrou", lambda T: (fe(T), T.vis(T.w / 2, T.h_ / 2, 0.45, "#8a8d8c"))), cle="axe") for s in (-1, 1)]


@meuble("projecteur_sol", (1, 1, 1), matiere="metal", lumiere=15)
def projecteur_sol(o):
    """Projecteur de chantier posé sur son châssis, tête levée."""
    fe = nomme("chassis", avec(peinture, "#8d7a2c", 1414, 0.4, 0.25)); ca = avec(caoutchouc)
    for x in (3.0, 12.2): o.boite((x, 0.0, 2.2), (x + 0.8, 0.8, 13.8), fe, "agdhr", D=3.5, cle="patin")
    for z in (3.4, 11.8): o.boite((3.8, 0.2, z), (12.2, 0.9, z + 0.8), fe, "arh", D=3.5, cle="barre")
    o.boite((6.6, 0.9, 6.9), (9.4, 1.5, 9.1), fe, "agdrh", D=3.5); o.boite((3.8, 0.3, 7.0), (12.2, 0.9, 9.0), fe, "arh", D=3.5)
    with o.place(8, 6.6, 8): etrier(o, -1)
    with o.place(8, 6.6, 8, rx=-22): tete_projecteur(o)
    fil(o, [(8, 5.0, 5.4), (7.2, 1.6, 3.2), (5.4, 0.3, 1.6), (3.4, 0.3, 0.6)], 0.24, ca, 4, 3); o.solide((2, 0, 2, 14, 16, 14))


@meuble("projecteur_mur", (1, 1, 1), matiere="metal", lumiere=15, sol=False)
def projecteur_mur(o):
    """Fixé au mur par une platine et un bras, tête penchée vers le bas."""
    fe = nomme("etrier", avec(fonte, "#474b4d", 1413, 0.35))
    def platine(T): fe(T); [T.vis(x, y, 0.32, "#8b8d8c") for x in (0.7, T.w - 0.7) for y in (0.7, T.h_ - 0.7)]
    o.boite((5.4, 7.6, 0), (10.6, 12.8, 0.6), platine, "agdhb", D=4); o.boite((7.2, 9.4, 0.6), (8.8, 11.0, 4.6), fe, "gdhb", D=4)
    with o.place(8, 10.2, 8.4, rx=90): etrier(o, -1, h=3.6)
    with o.place(8, 10.2, 8.4, rx=26): tete_projecteur(o)
    fil(o, [(8, 11.6, 5.4), (8, 13.6, 2.8), (8, 13.0, 0.4)], 0.24, avec(caoutchouc), 4, 3); o.solide((5, 3, 1, 11, 13, 14))


@meuble("projecteur_plafond", (1, 1, 1), matiere="metal", lumiere=15, sol=False)
def projecteur_plafond(o):
    fe = nomme("etrier", avec(fonte, "#474b4d", 1413, 0.35)); o.cylindre((8, 14.6, 8), (0, 1, 0), [(2.0, 1.4), (2.4, 0.6), (2.4, 0)], 8, fe, D=4, bas=fe)
    with o.place(8, 9.4, 8): etrier(o, 1)
    with o.place(8, 9.4, 8, rx=30): tete_projecteur(o)
    fil(o, [(8, 10.8, 5.4), (8, 13.4, 4.4), (8, 15.8, 5.6)], 0.24, avec(caoutchouc), 4, 3); o.solide((2, 4, 2, 14, 16, 14))


# ------------------------------------------------------------------------------------------------ toits
def ventilo(T, cx, cy, R, pales=5, fond="#141618", grille=True):
    """Ventilateur vu de dessus : pales au fond, grille de fil par-dessus."""
    d = T.disque(cx, cy, R); T.mettre(d, fond, 1, haut=-0.4, rond=0.3); x, y = T.s - cx, T.t - cy; r = np.hypot(x, y); a = np.arctan2(y, x) + 0.10 * r; q = (a / (2 * math.pi) * pales) % 1; k = (r < R * 0.93) & (r > R * 0.16) & (q < 0.62); T.c = np.where(k[..., None], hexa("#5d6466") * (0.70 + 0.75 * q)[..., None], T.c); T.mettre(T.disque(cx, cy, R * 0.18), "#3a3f41", 1, haut=0.2, rond=0.4)
    if grille:
        g = np.minimum(np.abs((r / 1.15) % 1 - 0.5) * 1.15 - 0.0, 9); g = np.abs(g - 0.575) - 0.13; b = np.abs(((np.arctan2(y, x) / math.pi * 4) % 1) - 0.5) * math.pi / 4 * r; m = ((g < 0) | (np.abs(b - math.pi / 8 * r) < 0.16)) & (r < R * 0.98); T.c = np.where(m[..., None], hexa("#aab0b0"), T.c); T.h += 0.25 * m
    T.mettre(np.abs(d) - 0.30, "#7b8283", 1, haut=0.2, rond=0.2)


def tole_clim(coul, g):
    def f(T): peinture(T, coul, g, 0.22, 0.22); T.mettre(np.abs(T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.35)) - 0.05, "#3d4242", 0.45); [T.vis(x, y, 0.20, "#8d9291") for x in (0.75, T.w - 0.75) for y in (0.75, T.h_ - 0.75)]
    f.__name__ = "clim%d" % g; return f


def ailettes_clim(p, m=1.2, pas=0.62):
    """Échangeur : fines lames debout, enfoncées dans la carrosserie."""
    def f(T): p(T); d = T.rect(m, m, T.w - m, T.h_ - m, 0.2); k = T.m(d); q = np.abs((T.s / pas) % 1 - 0.5); T.c = mel(T.c, hexa("#24282a") * (1 + 1.5 * (q < 0.22))[..., None], k); T.h -= 0.35 * lisse(0, 0.3, -d); T.mettre(np.abs(d) - 0.09, "#101213", 0.7); [T.mettre(np.maximum(np.abs(T.t - y) - 0.10, d), "#7f8685", 0.8) for y in np.arange(m + 2.2, T.h_ - m, 2.4)]
    f.__name__ = p.__name__ + "ail"; return f


@meuble("grand_groupe_ventilation", (2, 1, 2), matiere="metal")
def grand_groupe(o):
    """Gros climatiseur de toit : deux échangeurs, grand ventilateur, trappe de service, tuyaux et boîtier électrique."""
    sobre(o)
    t = tole_clim("#8f9590", 1421); so = nomme("socle_c", avec(fonte, "#54585a", 1422, 0.4)); x0, x1, z0, z1 = 1.2, 30.8, 1.2, 30.8
    for z in (2.6, 27.0): o.boite((0.6, 0, z), (31.4, 1.2, z + 2.4), so, "agdhr", D=2.5, cle="longeron")
    def avant(T): t(T); T.mettre(np.abs(T.s - T.w * 0.62) - 0.08, "#2d3233", 0.7); ailettes = T.rect(1.3, 1.4, T.w * 0.58, T.h_ - 1.4, 0.2); q = np.abs((T.s / 0.62) % 1 - 0.5); T.c = mel(T.c, hexa("#24282a") * (1 + 1.5 * (q < 0.22))[..., None], T.m(ailettes)); T.h -= 0.35 * lisse(0, 0.3, -ailettes); T.mettre(np.abs(ailettes) - 0.09, "#101213", 0.7); plaque(T, T.w * 0.68, 2.2, T.w * 0.84, 4.8, 1423); danger(T, T.w * 0.91, 3.6, 2.2); persiennes(T, T.w * 0.68, 7.4, T.w * 0.92, T.h_ - 1.4, 0.8)
    o.boite((x0, 1.2, z0), (x1, 13.6, z1), t, "", a=(avant, {"D": 3.5}), g=(ailettes_clim(t), {"D": 3}), d=(ailettes_clim(t), {"D": 3}), r=(ailettes_clim(t), {"D": 3}), cle="corps")
    def toit(T): t(T); T.fond("#8f9590"); voile(T, 0.15, 1424); T.crasse(0.22, 1425, 0.3, 0); ventilo(T, T.w / 2, T.h_ / 2, 11.2, 5); [T.vis(x, y, 0.3, "#9da2a1") for x in (1.2, T.w / 2, T.w - 1.2) for y in (1.2, T.h_ - 1.2)]
    o.boite((x0 - 0.4, 13.6, z0 - 0.4), (x1 + 0.4, 14.5, z1 + 0.4), t, "agdr", D=3, h=(toit, {"D": 3}), cle="toit")
    def bague(T): t(T); T.c *= 0.92
    o.cylindre((16, 14.5, 16), (0, 1, 0), [(12.0, 0.8), (12.3, 0)], 16, bague, D=3, cle="bague"); 
    cu = nomme("cuivre", avec(acier, "#96603c", 1426, "s", 0.3)); [tube(o, (26.6 + 1.6 * i, 0.4, 30.8), (26.6 + 1.6 * i, 4.2, 30.9), 0.55, cu if i else avec(caoutchouc), 6, 3) for i in (0, 1)]; o.solide((1, 0, 1, 31, 14, 31))


@meuble("groupe_ventilation", (1, 1, 1), matiere="metal")
def groupe_ventilation(o):
    t = tole_clim("#8f9590", 1421); so = nomme("socle_c", avec(fonte, "#54585a", 1422, 0.4)); o.boite((0.8, 0, 1.8), (15.2, 1.0, 3.6), so, "agd", D=2.5, cle="longeron"); o.boite((0.8, 0, 12.4), (15.2, 1.0, 14.2), so, "agd", D=2.5, cle="longeron")
    a = ailettes_clim(t, 1.0); o.boite((1.0, 1.0, 1.0), (15.0, 12.4, 15.0), a, "agdr", D=3.5, cle="corps")
    def toit(T): t(T); ventilo(T, T.w / 2, T.h_ / 2, 5.6, 5)
    o.boite((0.7, 12.4, 0.7), (15.3, 13.2, 15.3), t, "agdr", D=3.5, h=(toit, {"D": 4}), cle="toit"); o.solide((1, 0, 1, 15, 13, 15))


@meuble("grille_toit", (1, 1, 1), matiere="metal")
def grille_toit(o):
    """Caillebotis d'acier galvanisé : plats porteurs et barreaux, vraiment percé."""
    ac = nomme("galva", avec(acier, "#777d7f", 1431, "s", 0.2))
    def dessus(T): ac(T); q = np.minimum(np.abs((T.s / 2.0 + 0.5) % 1 - 0.5) * 2.0 - 0.28, np.abs((T.t / 4.0 + 0.5) % 1 - 0.5) * 4.0 - 0.28); T.a = np.where(q < 0, 1.0, 0.0); T.c *= (0.85 + 0.25 * lisse(0, -0.2, q))[..., None]; T.crasse(0.25, 1432, 0.6, 0)
    def flanc(T): ac(T); q = np.minimum(np.minimum(np.abs((T.s / 2.0 + 0.5) % 1 - 0.5) * 2.0 - 0.2, T.t - 0.55), T.h_ - T.t - 0.45); T.a = np.where(q < 0, 1.0, 0.0)
    ajouree(o.plan([(0, 15.98, 0), (16, 15.98, 0), (16, 15.98, 16), (0, 15.98, 16)], dessus, "d", 4)); ajouree(o.plan([(0, 14.2, 16), (16, 14.2, 16), (16, 14.2, 0), (0, 14.2, 0)], nomme("dessous", lambda T: (dessus(T), T.c.__imul__(0.6))), "b", 4))
    for q in (0.0, 4.0, 8.0, 12.0, 16.0): z = min(max(q, 0.05), 15.95); ajouree(o.plan([(0, 15.98, z), (16, 15.98, z), (16, 14.2, z), (0, 14.2, z)], flanc, "plat", 3.5, double=True, ao=0.4))
    o.solide((0, 13, 0, 16, 16, 16))


@meuble("antenne_parabolique", (1, 1, 1), matiere="metal")
def antenne_parabolique(o):
    """Parabole de toit sur son mât lesté : réflecteur creux, bras et tête de réception."""
    pa = nomme("parabole", lambda T: (peinture(T, "#b4b6b0", 1441, 0.30, 0.25))); ga = nomme("galva_p", avec(acier, "#83898b", 1442, "t", 0.25)); be = nomme("parpaing", lambda T: (T.fond("#8b877d"), T.grain(0.14, 3, 1443, 3), voile(T, 0.15, 1444)))
    for s in (0, 1): o.boite((2.0 + 7.2 * s, 0, 4.0), (6.8 + 7.2 * s, 2.0, 12.0), be, "agdhr", D=3, cle="lest")
    o.boite((1.4, 2.0, 7.3), (14.6, 2.7, 8.7), ga, "agdhr", D=3); tube(o, (8, 2.6, 8), (8, 15.6, 8), 0.8, ga, 8, 3.5, "b"); [o.barre((8 + s * 5.0, 2.7, 8), (8 + s * 0.7, 8.4, 8), 0.5, 0.5, ga, "ahrb", D=3, cle="jambe") for s in (-1, 1)]
    with o.place(8, 17.0, 9.4, rx=-28):
        def creux_(T): pa(T); T.crasse(0.2, 1445, 0.4, 0.5); T.mettre(np.minimum(T.s, 9) * 0 + T.t - 0.18, "#7f8380", 0.6)
        R = [(7.0, 2.3), (4.6, 0.75), (1.6, 0.05)]; N = 12
        o.gaine([[(r * math.sin(2 * math.pi * k / N), r * math.cos(2 * math.pi * k / N), z) for k in range(N)] for r, z in R[::-1]], creux_, "cuve", 3.5, ao=0.7); o.bouchon([(R[2][0] * math.sin(2 * math.pi * k / N), R[2][0] * math.cos(2 * math.pi * k / N), R[2][1]) for k in range(N)], creux_, "fondc", 3)
        o.gaine([[(r * math.sin(2 * math.pi * k / N), r * math.cos(2 * math.pi * k / N), z - 0.25) for k in range(N)] for r, z in (R[0], R[2])], nomme("dosp", lambda T: (pa(T), T.c.__imul__(0.9))), "dosc", 2.5, ao=0.6)
        o.boite((-1.2, -1.2, -2.4), (1.2, 1.2, 0.0), ga, "gdhbr", D=3); o.barre((0, -6.4, 2.2), (0, -1.6, 8.4), 0.5, 0.5, ga, "ahrb", D=3); o.cylindre((0, -1.4, 6.8), (0, 0.16, 1), [(0.75, 2.6), (0.75, 1.2), (1.0, 0)], 6, nomme("lnb", avec(plastique, "#c2c2b6", 1446, 0.2, 0.3)), D=4, haut=nomme("lnb", avec(plastique, "#c2c2b6", 1446, 0.2, 0.3)), bas=nomme("lnbo", avec(plastique, "#5a5d5a", 1447, 0.2)))
    fil(o, [(8.4, 14.6, 6.6), (9.0, 9.0, 8.9), (8.9, 3.2, 9.0), (11.0, 2.8, 10.2)], 0.18, avec(caoutchouc), 3, 3); o.solide((2, 0, 4, 14, 16, 12))


# ------------------------------------------------------------------------------------------------ défense et échafaudage
@meuble("herisson", (1, 1, 1), matiere="metal")
def herisson(o):
    """Hérisson tchèque : trois profilés en I croisés, goussets boulonnés, bouts sciés ; l'âme creuse est peinte (six faces par profilé, comme avant)."""
    ac = nomme("profile", lambda T: (fonte(T, "#5e5a54", 1451, 0.45), T.usure("#8a5a38", 0.7, 0.30, 1452, 1.2)))
    def ame(T): ac(T); e = np.minimum(T.t, T.h_ - T.t) - 0.50; k = lisse(-0.02, 0.06, e); T.c *= (1 - 0.48 * k)[..., None]; T.c *= (1 - 0.45 * np.exp(-np.maximum(T.t - 0.5, 0) / 0.35) * k)[..., None]; T.mettre(np.abs(e) - 0.07, "#a39a8c", 0.45, haut=0.1); T.h -= 0.6 * k; [T.mettre(T.disque(x, T.h_ / 2, 0.30), "#121212", 0.95) for x in (2.2, T.w - 2.2)]; T.mettre(T.rect(T.w / 2 - 2.2, 0.5, T.w / 2 + 2.2, T.h_ - 0.5), "#4a4641", 0.8, haut=0.3); [boulon(T, T.w / 2 + x, T.h_ / 2, 0.26) for x in (-1.5, 1.5)]
    def bout(T): ac(T); d = np.minimum(np.minimum(T.t, T.h_ - T.t) - 0.42, np.abs(T.s - T.w / 2) - 0.25); T.c = np.where((d < 0)[..., None], hexa("#8b8880") * 0.95, hexa("#141414"))
    L = 11.6
    for i, u in enumerate(((1, 1, 1), (-1, 1, 1), (1, 1, -1))):
        u = np.array(u, float) / math.sqrt(3); a = np.array([8, 7.4, 8]) + (np.array([1.3, 0, 0]), np.array([-0.6, 0, -1.2]), np.array([-0.6, 0, 1.2]))[i]; v = np.cross(u, [0, 1, 0]); v /= np.linalg.norm(v); w = np.cross(u, v)
        with o.piece("profile"): o.barre(a - u * L, a + u * L, 2.3, 2.7, ame, "ar", haut=w, D=4, cle="ame"); o.barre(a - u * L, a + u * L, 2.3, 2.7, ac, "hb", haut=w, D=4, cle="aile"); o.barre(a - u * L, a + u * L, 2.3, 2.7, bout, "gd", haut=w, D=5, cle="bout")
    o.solide((2, 0, 2, 14, 14, 14))


@meuble("echaf_croix", (1, 1, 1), matiere="bois", sol=False)
def echaf_croix(o):
    """Croix de deux chevrons, boulonnés au milieu (contre le devant de la case)."""
    b = bois_n("#8a7350", "#5f4d33", 1461, "s", 0.5, 0, 0.2); av = nomme("chevron_a", lambda T: (b(T), boulon(T, T.w / 2, T.h_ / 2, 0.55), [T.mettre(T.disque(x, T.h_ / 2, 0.16), "#2a2622", 0.9) for x in (1.2, T.w - 1.2)]))
    for i, (a, z) in enumerate(((45, 14.0), (-45, 15.0))):
        with o.place(8, 8, 0, rz=a): o.boite((-11.6, -0.95, z - 0.5), (11.6, 0.95, z + 0.5), b, "hbgd", D=3.5, cle="chevron", a=(av, {"D": 4, "cle": "chevron_f"}), r=(av, {"D": 4, "cle": "chevron_f"}))
    o.solide((0, 0, 13.5, 16, 16, 15.5))


# ------------------------------------------------------------------------------------------------ fût gelé, extincteur
@meuble("fut_gele", (1, 1, 1), matiere="metal")
def fut_gele(o):
    """Fût d'huile pris dans la glace : tôle bleue nervurée, givre épais en haut et au pied, stalactites au bord."""
    def givre(T, k): q = bruit3(T.P, 0.9, 1471, 4); m = lisse(0.42, 0.60, q * 0.5 + k); T.c = mel(T.c, mel(hexa("#dfe9ee"), hexa("#a9c0cb"), bruit3(T.P, 1.8, 1472, 3)), m); T.h += 0.35 * m
    def flanc(T):
        peinture(T, "#3c566b", 1473, 0.35, 0.15); y = 16 - T.P[..., 1]; [T.mettre(np.abs(y - c) - 0.42, "#48647a", 0.8, haut=0.35, rond=0.35) for c in (5.6, 10.8)]; givre(T, np.maximum(lisse(5.5, 0.0, y) * 0.75, lisse(12.0, 16.0, y) * 0.62))
    o.cylindre((8, 0, 8), (0, 1, 0), [(5.75, 15.3), (5.75, 0)], 10, flanc, D=4, cle="flanc")
    def neige(T): T.fond("#dbe5ea"); q = bruit3(T.P, 0.5, 1474, 4); T.h += 0.7 * q; T.c *= (0.90 + 0.14 * q)[..., None]; T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, T.w / 2 - 0.6)) - 0.15, "#b4c6cf", 0.6); d = T.disque(T.w * 0.68, T.h_ * 0.38, 1.0); T.mettre(d, "#4a5a64", 0.9, haut=-0.3, rond=0.2); T.mettre(np.abs(d) - 0.16, "#7f8d95", 0.9)
    o.cylindre((8, 15.3, 8), (0, 1, 0), [(5.3, 0.7), (5.9, 0.0), (5.9, -0.9)], 10, nomme("bourrelet", lambda T: (T.fond("#d5e1e7"), voile(T, 0.12, 1475, 0.6))), D=3, haut=neige, cle="bourrelet")
    def glacons(T):
        T.fond("#c4d9e3"); T.a[:] = 0; a = np.random.default_rng(int(T.P[0, 0, 0] * 10) % 97 + 3); x = 0.2
        while x < T.w - 0.2: l, h = a.uniform(0.35, 0.75), a.uniform(0.6, T.h_ * 0.95); k = (np.abs(T.s - x - l / 2) < l / 2 * (1 - T.t / h)) & (T.t < h); T.c = np.where(k[..., None], mel(hexa("#e9f2f6"), hexa("#9dbccb"), np.clip((T.s - x) / l, 0, 1)), T.c); T.a = np.where(k, 1.0, T.a); x += l * a.uniform(0.9, 1.7)
    n = len(o.faces); o.cylindre((8, 11.6, 8), (0, 1, 0), [(6.0, 2.9), (6.0, 0)], 10, glacons, D=4.5, double=True, garder=lambda k: k % 2 == 0, cle="glacons"); [ajouree(f) for f in o.faces[n:]]
    o.cylindre((8, 0, 8), (0, 1, 0), [(5.8, 1.5), (7.0, 0)], 10, nomme("congere", lambda T: (T.fond("#d5e0e5"), voile(T, 0.12, 1476, 0.5), T.h.__iadd__(0.3 * bruit3(T.P, 0.8, 1477, 3)))), D=2.5, cle="congere"); o.solide((2, 0, 2, 14, 16, 14))


@meuble("extincteur_mural", (1, 1, 1), matiere="metal", sol=False)
def extincteur_mural(o):
    """Extincteur sur son support, au mur : bouteille rouge, manomètre, tuyau noir, étiquette de vérification."""
    def rouge(T): peinture(T, "#9a2f26", 1481, 0.12, 0.15); T.b += 0.25
    def corps(T):
        rouge(T); y = T.t
        T.c *= (0.80 + 0.35 * np.clip(1 - np.abs(T.s / T.w - 0.35) * 1.4, 0, 1))[..., None]
    def etiq(T): T.fond("#ddd8c8"); T.mettre(T.rect(0, 0, T.w, 0.9), "#9a2f26", 1); lignes(T, 0.3, 1.3, T.w - 0.3, T.h_ - 1.4, 0.45, "#3a3d42", 0.85, 4, 0.2, 0.05); T.mettre(T.rect(0.3, T.h_ - 1.2, 1.1, T.h_ - 0.4), "#3f6b4d", 0.9); T.mettre(T.rect(1.4, T.h_ - 1.2, 2.2, T.h_ - 0.4), "#c99a2c", 0.9)
    no = avec(plastique, "#202326", 1482, 0.25); ac = avec(acier, "#8f9496", 1483, "s", 0.3); C = (8, 0, 3.0)
    o.boite((6.9, 9.0, 0), (9.1, 12.6, 0.4), ac, "agdhb", D=3); o.cylindre((8, 1.6, 3.0), (0, 1, 0), [(0.8, 9.6), (2.0, 8.6), (2.1, 8.0), (2.1, 0.5), (1.8, 0)], 8, corps, D=4, bas=no, cle="corps"); o.cylindre((8, 7.0, 3.0), (0, 1, 0), [(2.2, 0.7), (2.2, 0)], 8, ac, D=3, cle="collier")
    o.plan([(6.95, 6.8, 5.06), (9.05, 6.8, 5.06), (9.05, 3.0, 5.06), (6.95, 3.0, 5.06)], etiq, D=5); o.cylindre((8, 11.2, 3.0), (0, 1, 0), [(0.7, 1.0), (0.7, 0)], 6, ac, D=4, haut=ac)
    o.barre((8, 12.6, 1.8), (8, 13.4, 5.4), 0.8, 0.35, no, "ahbrd", D=4); o.barre((8, 12.1, 3.4), (8, 12.2, 5.6), 0.7, 0.3, no, "ahbrd", D=4); o.cylindre((8.7, 11.6, 3.2), (1, 0, 0), [(0.55, 0.4), (0.55, 0)], 6, ac, D=5, haut=nomme("mano", lambda T: cadran(T, T.w / 2, T.h_ / 2, 0.45, 0.7)))
    fil(o, [(7.3, 11.8, 3.2), (5.8, 10.6, 3.4), (5.5, 7.0, 3.4), (5.9, 3.6, 3.4)], 0.34, no, 5, 3.5); o.cylindre((5.95, 1.9, 3.4), (0, 1, 0), [(0.4, 1.9), (0.62, 0)], 6, no, D=4, bas=no); o.solide((6, 1.5, 0, 10, 13.6, 5.8))
