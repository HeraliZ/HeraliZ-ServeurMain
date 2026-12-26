"""Désert : toiles du souk, banquettes, table à plateau, épices, poterie, tissage, tapis, bouts de poutre, climatiseur, étal."""
from outils_rue2 import *

BRIQUE, INDIGO, OCRE, ECRU, BRUN = "#8b3a2b", "#33455f", "#bd883f", "#d6c8a4", "#4b3022"


def tisse(T, force=0.05, vieux=0.25, g=1001):
    """Laine tissée : rangs fins, teintes passées, un peu de sable."""
    T.trame(force); T.c *= (0.90 + 0.20 * bruit3(T.P, 0.5, g, 3))[..., None]; T.c = mel(T.c, hexa("#b7a27c"), vieux * lisse(0.45, 0.85, bruit3(T.P, 0.28, g + 1, 3))); T.h += 0.12 * bruit3(T.P, 3.0, g + 2, 2)


BANDES = [("uni", 0.9, BRUN), ("dents", 1.5, BRIQUE, ECRU), ("uni", 0.45, INDIGO), ("losange", 3.4, BRIQUE, OCRE, INDIGO), ("uni", 0.45, INDIGO), ("dents", 1.5, ECRU, BRIQUE), ("uni", 0.9, BRUN), ("croix", 2.2, OCRE, BRIQUE), ("uni", 0.6, ECRU), ("dents", 1.3, INDIGO, OCRE), ("uni", 0.6, ECRU)]
PALE = [("uni", 1.6, ECRU), ("dents", 1.6, INDIGO, ECRU), ("uni", 1.0, INDIGO), ("losange", 3.8, ECRU, INDIGO, BRIQUE), ("uni", 1.0, INDIGO), ("dents", 1.6, ECRU, INDIGO)]
CHAUD = [("uni", 1.8, OCRE), ("croix", 2.4, BRIQUE, ECRU), ("uni", 0.7, BRUN), ("dents", 1.8, OCRE, BRIQUE), ("uni", 0.7, BRUN), ("losange", 3.6, BRIQUE, ECRU, BRUN)]


def kilim(T, u, v, bandes=BANDES, pas=3.2, dep=0.0):
    """Motifs de kilim : bandes en travers de v ; u court le long de la bande (motifs de « pas » points, 16 en est un multiple)."""
    v = (v + dep) % sum(b[1] for b in bandes); a = 0.0; T.c[:] = hexa(bandes[0][2])
    for b in bandes:
        q = (v >= a) & (v < a + b[1]); w = (v - a) / b[1]; m = np.abs((u / pas) % 1 - 0.5) * 2; genre = b[0]
        if genre == "uni": c = np.broadcast_to(hexa(b[2]), T.c.shape)
        elif genre == "dents": c = np.where((np.floor(w * 5) / 5 > np.floor(m * 5) / 5)[..., None], hexa(b[2]), hexa(b[3]))
        elif genre == "losange": d = m + np.abs(np.floor(w * 9) / 9 + 0.055 - 0.5) * 2; c = np.where((d < 0.42)[..., None], hexa(b[4]), np.where((d < 0.95)[..., None], hexa(b[3]), hexa(b[2])))
        else: x = np.abs((u / (pas / 2)) % 1 - 0.5); c = np.where(((x < 0.14) & (np.abs(w - 0.5) < 0.34) | (np.abs(w - 0.5) < 0.12) & (x < 0.36))[..., None], hexa(b[3]), hexa(b[2]))
        T.c = np.where(q[..., None], c, T.c); a += b[1]


# ------------------------------------------------------------------------------------------------ toiles
def auvent(o, coul, raye=True):
    """Toile en pente, haute contre le mur (derrière), basse devant, bord festonné ; se raccorde à gauche et à droite."""
    def toile_(T):
        x = T.P[..., 0]; T.c[:] = hexa(ECRU) if raye else hexa(coul)
        if raye: T.c = np.where((x % 8 < 4)[..., None], hexa(coul), T.c)
        T.h += 0.22 * np.cos(2 * math.pi * (x - 2) / 4); T.c *= (0.95 + 0.06 * np.cos(2 * math.pi * (x - 2) / 4))[..., None]; z = T.P[..., 2] / 16
        q = 0.5 + 0.25 * np.sin(2 * math.pi * x / 16 + 9 * z) + 0.25 * np.sin(4 * math.pi * x / 16 - 5 * z + 1); T.c = mel(T.c, hexa("#cdbb92"), 0.10 + 0.24 * lisse(0.45, 0.95, q)); T.c = mel(T.c, hexa("#6f6047"), 0.20 * lisse(0.70, 1.0, z)); T.trame(0.014); T.mettre(np.abs((x + 2) % 4 - 2) - 0.06, "#5e4e38", 0.35)
    S = [(15.8, 0.0), (12.8, 4.8), (10.1, 10.2), (8.3, 15.4)]
    for (y0, z0), (y1, z1) in zip(S[:-1], S[1:]): o.plan([(0, y0, z0), (16, y0, z0), (16, y1, z1), (0, y1, z1)], toile_, D=4, double=True)
    def feston(T): toile_(T); b = 1.35 + 1.7 * np.sin(math.pi * (T.P[..., 0] % 4) / 4) ** 0.7; T.a = np.where(T.t < b, 1.0, 0.0); T.mettre(np.abs(T.t - b + 0.32) - 0.20, "#7a2f22" if coul == BRIQUE else "#4b3a26", 0.75); T.mettre(np.abs(T.t - 0.35) - 0.09, "#5e4e38", 0.6)
    ajouree(o.plan([(0, 8.3, 15.4), (16, 8.3, 15.4), (16, 5.1, 15.8), (0, 5.1, 15.8)], feston, D=5, double=True))
    fe = avec(peinture, "#4a4740", 1010, 0.6); o.barre((0, 8.1, 15.1), (16, 8.1, 15.1), 0.7, 0.7, fe, "rb", D=2.5); o.barre((8, 7.4, 0), (8, 7.9, 15.0), 0.6, 0.6, fe, "arb", D=2.5); o.solide((0, 8, 0, 16, 16, 15.8))


for _n, _c, _r, _t in (("rouge", BRIQUE, True, ("Auvent de toile rouge", "Red Canvas Awning", "Красный тканевый навес")), ("bleue", INDIGO, True, ("Auvent de toile bleue", "Blue Canvas Awning", "Синий тканевый навес")),
                       ("safran", "#bf8a3c", False, ("Auvent de toile safran", "Saffron Canvas Awning", "Шафрановый тканевый навес"))):
    meuble("auvent_toile_" + _n, (1, 1, 1), matiere="tissu", noms=_t, sol=False, traversable=True)(lambda o, _c=_c, _r=_r: auvent(o, _c, _r))


@meuble("toile_tendue", (1, 1, 1), matiere="tissu", noms=("Toile tendue", "Stretched Canvas", "Натянутое полотно"), sol=False, traversable=True)
def toile_tendue(o):
    """Voile écru à plat en haut de la case, léger creux ; se raccorde des quatre côtés."""
    def voile_(T):
        x, z = T.P[..., 0] * 2 * math.pi / 16, T.P[..., 2] * 2 * math.pi / 16; T.fond("#d3c6a6"); q = 0.5 + 0.20 * np.sin(x + 1.3) + 0.16 * np.sin(2 * x + z) + 0.14 * np.sin(3 * x - 1.0) * np.sin(z); T.h += 0.5 * q; T.c *= (0.88 + 0.20 * q)[..., None]; T.c = mel(T.c, hexa("#a98f63"), 0.30 * lisse(0.62, 0.9, q)); T.trame(0.014); T.mettre(np.abs((T.P[..., 0] + 8) % 16 - 8) - 0.10, "#8d7a55", 0.5)
    h = lambda x, z: 14.3 if (x == 8 and z == 8) else (14.9 if 8 in (x, z) else 15.4)
    for x0, x1 in ((0, 8), (8, 16)):
        for z0, z1 in ((0, 8), (8, 16)):
            P = [(x, h(x, z), z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
            for k in (((0, 1, 2), (0, 2, 3)) if (x0 == 0) == (z0 == 0) else ((0, 1, 3), (1, 2, 3))): a, b, d = (P[i] for i in k); o.plan([a, b, d, d], voile_, D=4, double=True)
    o.solide((0, 14, 0, 16, 15.6, 16))


# ------------------------------------------------------------------------------------------------ banquettes et table
def matelas(T):
    kilim(T, T.P[..., 0] if abs(T.n[2]) > 0.5 or abs(T.n[1]) > 0.7 else T.P[..., 2], T.t if abs(T.n[1]) < 0.7 else T.P[..., 2], dep=2.0 if abs(T.n[1]) < 0.7 else 0.0); tisse(T, 0.05, 0.22, 1021); T.h += 0.5 * lisse(0, 1.2, np.minimum(T.t, T.h_ - T.t))


def housse(coul, motif):
    """Housse de coussin : losange brodé, piqûre au bord."""
    def f(T):
        T.fond(coul); q = bruit3(T.P, 0.35, 1031, 3); T.h += 0.9 * q; T.c *= (0.84 + 0.28 * q)[..., None]; x, y = np.abs(T.s - T.w / 2), np.abs(T.t - T.h_ / 2)
        if T.w > 5 and T.h_ > 4: d = np.floor((x + y) / 0.55) * 0.55; T.c = np.where(((np.abs(d - 2.75) < 0.3) | (d < 1.0))[..., None], hexa(motif), T.c); T.couture([(0.7, 0.7), (T.w - 0.7, 0.7), (T.w - 0.7, T.h_ - 0.7), (0.7, T.h_ - 0.7)], motif, ferme=True)
        T.trame(0.05); T.c = mel(T.c, hexa("#b7a27c"), 0.22 * lisse(0.5, 0.85, bruit3(T.P, 0.3, 1032, 3)))
    return f


def dossier(o, x, z, ry=0, l=12.4, coul=BRIQUE, motif=ECRU, h=8.6, rx=-13):
    """Coussin carré appuyé au mur."""
    with o.place(x, 5.0, z, ry=ry):
        with o.place(0, 0, 0, rx=rx): o.coussin((-l / 2, 0, 0), (l / 2, h, 2.9), housse(coul, motif), 1.1, "agd", D=4)


def bout_matelas(o, x):
    """Bout du matelas (x = 0 ou 16), avec son arête cassée devant."""
    for q in ([(x, 5.0, 0.2), (x, 5.0, 12.5), (x, 0, 12.5), (x, 0, 0.2)], [(x, 5.0, 12.5), (x, 4.1, 13.4), (x, 0, 13.4), (x, 0, 12.5)]): o.plan(q if x == 0 else [q[1], q[0], q[3], q[2]], matelas, D=3)


@meuble("banquette_orientale", (1, 1, 1), matiere="tissu", noms=("Banquette orientale", "Oriental Bench Seat", "Восточный диван"))
def banquette_orientale(o):
    o.coussin((0, 0, 0.2), (16, 5.0, 13.4), matelas, 0.9, "a", D=4); dossier(o, 8.0, 1.0)
    for x in (0, 16): bout_matelas(o, x)
    with o.place(3.8, 6.5, 9.2, ry=24): o.cylindre((-2.6, 0, 0), (1, 0, 0), [(1.1, 5.2), (1.6, 4.4), (1.6, 0.8), (1.1, 0)], 7, housse(INDIGO, OCRE), D=4, haut=housse(OCRE, OCRE), bas=housse(OCRE, OCRE))
    o.solide((0, 0, 0, 16, 5.0, 13.4), (1.8, 5.0, 0, 14.2, 13.4, 4.4))


@meuble("banquette_orientale_angle", (1, 1, 1), matiere="tissu", noms=("Banquette orientale d'angle", "Oriental Corner Seat", "Угловой восточный диван"))
def banquette_orientale_angle(o):
    """Angle : dossiers derrière et à gauche ; se raccorde à droite et devant."""
    X, Y, Z = 13.4, 5.0, 13.4; r = 0.9; m = lambda q, D=4: o.plan(q, matelas, D=D)
    m([(0, Y, 0.2), (16, Y, 0.2), (16, Y, Z - r), (0, Y, Z - r)]); m([(0, Y, Z - r), (X - r, Y, Z - r), (X - r, Y, 16), (0, Y, 16)])
    m([(X - r, Y, Z - r), (16, Y, Z - r), (16, Y - r, Z), (X, Y - r, Z)]); m([(X, Y - r, Z), (16, Y - r, Z), (16, 0, Z), (X, 0, Z)]); m([(X - r, Y, 16), (X - r, Y, Z - r), (X, Y - r, Z), (X, Y - r, 16)]); m([(X, Y - r, 16), (X, Y - r, Z), (X, 0, Z), (X, 0, 16)])
    m([(0, Y, 16), (X - r, Y, 16), (X - r, 0, 16), (0, 0, 16)], 3); m([(X - r, Y, 16), (X, Y - r, 16), (X, 0, 16), (X - r, 0, 16)], 3); bout_matelas(o, 16)
    dossier(o, 10.4, 1.0, 0, 10.6, INDIGO, OCRE); dossier(o, 1.0, 10.4, 90, 10.6, "#a8712f", BRUN); dossier(o, 4.4, 4.4, 45, 7.6, BRIQUE, ECRU, 7.4, -18)
    o.solide((0, 0, 0, 16, 5.0, 13.4), (0, 0, 13.4, 13.4, 5.0, 16), (0, 5, 0, 16, 13.4, 4.4), (0, 5, 4.4, 4.4, 13.4, 16))


@meuble("table_plateau", (1, 1, 1), matiere="metal", noms=("Table à plateau de cuivre", "Copper Tray Table", "Столик с медным подносом"))
def table_plateau(o):
    """Pieds de bois pliants, plateau de cuivre martelé, théière, verres et dattes."""
    bo = avec(bois, "#7a5232", "#4d3119", 1041, "s", 0, 0.6, 0.4)
    for a in (20, 80, 140):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        for q in (-1, 1): o.barre((8 - 4.8 * c * q, 0.3, 8 - 4.8 * s * q), (8 + 4.4 * c * q, 6.4, 8 + 4.4 * s * q), 1.0, 0.9, bo, "ahrb", D=3, cle="pied")
    def cuivre(T): acier(T, "#a9673a", 1042, "s", 0.45); T.c = mel(T.c, hexa("#5a3a24"), 0.45 * lisse(0.5, 0.8, bruit3(T.P, 0.5, 1043, 3))); T.c = mel(T.c, hexa("#5f7f68"), 0.35 * lisse(0.68, 0.82, bruit3(T.P, 0.8, 1044, 3)))
    def plateau(T):
        cuivre(T); x, y = T.s - T.w / 2, T.t - T.h_ / 2; d, a = np.hypot(x, y), np.arctan2(y, x); R = T.w / 2
        for r in (0.92, 0.70, 0.40): T.mettre(np.abs(d - R * r) - 0.07, "#4d2f1c", 0.75, haut=-0.15, rond=0.05)
        T.mettre(np.where((d > R * 0.72) & (d < R * 0.90), np.abs(np.abs((a * 10 / math.pi) % 1 - 0.5) * 1.5 - (d / R - 0.72) / 0.18 * 0.75) - 0.10, 9), "#5a3722", 0.7); T.mettre(np.where(d < R * 0.40, np.abs(d - R * (0.24 + 0.09 * np.cos(8 * a))) - 0.08, 9), "#5a3722", 0.7)
    o.cylindre((8, 6.4, 8), (0, 1, 0), [(6.8, 0.9), (6.2, 0)], 12, cuivre, D=4, bas=cuivre); o._bout_plat((8, 6.75, 8), (0, 1, 0), 6.6, 12, plateau, "plateau", 5)
    def argent(T): acier(T, "#a7a59a", 1046, "t", 0.5); T.c = mel(T.c, hexa("#4f4a40"), 0.35 * lisse(0.5, 0.8, bruit3(T.P, 1.0, 1047, 3))); T.mettre(np.abs(T.t - T.h_ * 0.5) - 0.06, "#5b564a", 0.6)
    with o.place(6.0, 6.8, 7.0, ry=-30):
        o.cylindre((0, 0, 0), (0, 1, 0), [(0.75, 4.2), (1.9, 2.6), (1.9, 1.4), (1.2, 0)], 8, argent, D=5); o.cylindre((0, 4.2, 0), (0, 1, 0), [(0.05, 1.7), (0.95, 0.2), (0.95, 0)], 6, argent, D=5); fil(o, [(1.6, 1.4, 0), (2.9, 2.6, 0), (3.4, 4.0, 0)], 0.36, argent, 4, 4)
        def anse(T): argent(T); d = np.abs(np.hypot((T.s - T.w) / 0.8, T.t - T.h_ / 2) - T.h_ * 0.40); T.a = np.where(d < 0.30, 1.0, 0.0)
        ajouree(o.plan([(-3.6, 4.4, 0), (-1.0, 4.4, 0), (-1.0, 0.8, 0), (-3.6, 0.8, 0)], anse, D=6, double=True))
    def verre_(T): T.fond("#8d6a3a"); T.mettre(T.t - T.h_ * 0.30, "#b9c4ba", 0.9); T.mettre(np.abs(T.t - T.h_ * 0.55) - 0.10, "#c9a04a", 0.95); T.mettre(np.abs(T.s - T.w * 0.3) - 0.08, "#e5ecdf", 0.5); T.b += 0.4
    for x, z in ((10.6, 6.0), (11.2, 9.4), (8.2, 11.6)): o.cylindre((x, 6.8, z), (0, 1, 0), [(0.75, 1.9), (0.5, 0)], 6, verre_, D=6, cle="verre", haut=uni("#6b4a22"))
    def dattes(T): T.fond("#4a2a1a"); q = bruit3(T.P, 1.5, 1048, 2); T.h += 1.2 * q; T.c *= (0.6 + 0.9 * q)[..., None]; T.b += 0.2
    o.cylindre((6.4, 6.8, 11.4), (0, 1, 0), [(0.3, 1.5), (1.5, 0.7), (1.9, 0.9), (1.2, 0)], 7, dattes, D=5); o.solide((1.6, 0, 1.6, 14.4, 7.4, 14.4))


# ------------------------------------------------------------------------------------------------ épices, poterie
def sac_ouvert(o, x, z, r, h, coul, g, avant):
    """Sac de jute au bord roulé, plein d'épice en tas ; avant : son côté dégagé."""
    def ju(T): toile_jute(T, "#a48d62", 1051); T.mettre(np.abs(T.s - T.w * 0.5) - 0.05, "#7a6540", 0.3)
    def epice(T): T.fond(coul); T.grain(0.16, 6, g, 2); q = bruit3(T.P, 0.9, g + 1, 3); T.h += 0.8 * q; T.c *= (0.72 + 0.50 * q)[..., None]
    o.cylindre((x, 0, z), (0, 1, 0), [(r, h), (r * 1.12, h * 0.45), (r * 0.92, 0)], 8, ju, D=4, avant=avant); o.cylindre((x, h - 0.6, z), (0, 1, 0), [(r * 0.90, 1.2), (r * 1.12, 1.3), (r * 1.16, 0)], 8, avec(toile_jute, "#b39b6d", 1052), D=4, avant=avant); o.cylindre((x, h + 0.2, z), (0, 1, 0), [(0.05, r * 0.86), (r * 0.42, r * 0.66), (r * 0.92, 0)], 8, epice, D=5, avant=avant)


@meuble("sacs_epices", (1, 1, 1), matiere="tissu", noms=("Sacs d'épices", "Spice Sacks", "Мешки со специями"))
def sacs_epices(o):
    sac_ouvert(o, 4.6, 5.4, 3.5, 6.4, "#96402a", 1053, (-1, 0, 0)); sac_ouvert(o, 11.6, 4.8, 3.3, 7.4, "#b98430", 1055, (1, 0, 0)); sac_ouvert(o, 8.4, 11.6, 3.4, 5.6, "#6a4526", 1057, (0, 0, 1))
    bo = avec(bois, "#8d6a45", "#63452a", 1059, "s", 0, 0.5, 0.4)
    with o.place(11.9, 9.6, 5.2, rz=-38, ry=-25): o.barre((0, 0.4, 0), (0, 4.4, 0), 0.6, 0.5, bo, "ahr", D=5); o.boite((-0.9, -0.8, -0.7), (0.9, 0.6, 0.7), bo, "agdrh", D=5)
    o.solide((0.8, 0, 1.4, 8.4, 8.6, 9.4), (8.0, 0, 1.0, 15.4, 9.4, 8.6), (4.6, 0, 7.8, 12.2, 7.6, 15.4))


def terre_cuite(coul="#a8623c", g=1061, decor=None):
    def f(T):
        T.fond(coul); T.grain(0.06, 3.0, g, 2); T.c *= (0.86 + 0.26 * bruit3(P3(T.P[..., 0] * 0.3, T.P[..., 1] * 1.4, T.P[..., 2] * 0.3), 1, g + 1, 3))[..., None]; T.c = mel(T.c, hexa("#d9b48c"), 0.25 * lisse(0.6, 0.85, bruit3(T.P, 0.6, g + 2, 3)))
        if decor: y = np.abs(T.t / T.h_ - 0.5) * T.h_; T.mettre(y - 0.55, decor, 0.9); T.mettre(np.abs(y - 0.9) - 0.09, decor, 0.9)
    return f


POTS = [([(1.5, 5.4), (2.3, 3.0), (1.3, 0)], "#99583a", None), ([(2.4, 2.0), (1.0, 0)], "#84492e", None), ([(0.9, 6.2), (1.9, 2.6), (1.1, 0)], "#a66d47", None), ([(1.1, 4.8), (1.9, 2.8), (1.3, 0)], "#93523a", "#d8c8a4"), ([(2.6, 1.8), (1.4, 0)], "#3f5f6a", "#d0c29c")]


def pot(o, x, y, z, k, ry=0):
    """Pots tournés : 0 jarre, 1 bol, 2 vase à col, 3 cruche décorée, 4 plats empilés."""
    P, coul, decor = POTS[k]
    with o.place(x, y, z, ry=ry):
        with o.piece("pot%d" % k): o.cylindre((0, 0, 0), (0, 1, 0), P, 6, terre_cuite(coul, 1061 + 5 * k, decor), D=4, haut=terre_cuite(coul, 1062 + 5 * k) if k in (1, 4) else uni("#2e1c12"))


@meuble("etagere_poteries", (1, 2, 1), matiere="bois", noms=("Étagère à poteries", "Pottery Shelf", "Полка с глиняной посудой"))
def etagere_poteries(o):
    bo = avec(bois, "#8a6a47", "#5d432a", 1071, "s", 0, 0.7, 0.6); bt = avec(bois, "#7c5d3d", "#523a25", 1072, "t", 0, 0.7, 0.6)
    for x in (0.4, 14.4):
        for z in (1.2, 11.8): o.boite((x, 0, z), (x + 1.2, 31.0, z + 1.2), bt, "agdr", D=3, cle="montant")
    for y in (1.4, 9.4, 17.4, 25.0): o.boite((0.6, y, 1.0), (15.4, y + 0.9, 13.2), bo, "arhb", D=3, cle="tablette")
    o.barre((1.0, 2.6, 1.0), (15.0, 24.6, 1.0), 0.9, 0.5, bt, "ar", D=2.5, haut=(0, 0, 1))
    for x, y, z, k, r in ((4.2, 2.3, 7.4, 0, 0), (11.2, 2.3, 6.6, 0, 40), (3.8, 10.3, 7.2, 4, 0), (8.6, 10.3, 5.6, 2, 0), (12.4, 10.3, 8.6, 3, 10), (4.0, 18.3, 6.8, 3, 60), (9.4, 18.3, 7.6, 1, 0), (9.4, 19.4, 7.6, 1, 30), (13.0, 18.3, 5.2, 2, 80), (4.6, 25.9, 6.4, 2, 15)): pot(o, x, y, z, k, r)
    with o.place(9.0, 28.2, 7.0, rz=-90, ry=-24): pot(o, 0, 0, 0, 0)
    o.solide((0.4, 0, 1.0, 15.6, 31.0, 13.2))


@meuble("tour_potier", (1, 1, 1), matiere="bois", noms=("Tour de potier", "Potter's Wheel", "Гончарный круг"))
def tour_potier(o):
    """Volant de bois au pied, girelle, vase encore humide, seau d'eau et motte d'argile."""
    bo = avec(bois, "#86684a", "#5b432c", 1081, "s", 0, 0.7, 0.7); X, Z = 7.6, 8.4
    def disque(T): bois(T, "#7d5f42", "#553d28", 1082, "s", 2.6, 0.6, 0.6); T.crasse(0.5, 1083, 0.5, 0.0, (0.55, 0.44, 0.33))
    o.cylindre((X, 1.0, Z), (0, 1, 0), [(6.4, 1.4), (6.4, 0)], 12, bo, D=3, haut=disque); tube(o, (X, 2.4, Z), (X, 9.4, Z), 0.8, avec(fonte, "#55595a", 1084), 6, 3); o.cylindre((X, 9.2, Z), (0, 1, 0), [(3.6, 1.0), (3.6, 0)], 10, bo, D=4, haut=disque, bas=bo)
    for x in (0.6, 13.4): o.boite((x, 0, 1.0), (x + 1.4, 7.4, 2.4), bo, "agdr", D=3, cle="pied")
    o.boite((0.2, 7.4, 0.6), (15.8, 8.6, 3.4), bo, "agdhrb", D=3); o.barre((X - 0.4, 7.6, 3.4), (X - 0.4, 7.6, 7.6), 1.4, 1.0, bo, "ahrb", D=3)
    ar = terre_cuite("#8d8071", 1085)
    def humide(T): ar(T); T.mettre(np.abs((T.t % 0.55) - 0.27) - 0.10, "#6d6154", 0.45, haut=-0.1, rond=0.05); T.b += 0.35
    o.cylindre((X, 10.2, Z), (0, 1, 0), [(1.7, 5.2), (1.2, 4.2), (2.4, 2.2), (1.5, 0)], 10, humide, D=5, haut=uni("#3a322a")); o.cylindre((X, 10.2, Z), (0, 1, 0), [(2.6, 0.35), (3.0, 0)], 8, humide, D=4)
    def seau(T): bois(T, "#6f5236", "#4a3522", 1086, "t", 1.3, 0.6, 0.6); [T.mettre(np.abs(T.t - T.h_ * k) - 0.22, "#55524a", 1, haut=0.2, rond=0.1) for k in (0.2, 0.8)]
    def eau(T): T.fond("#7a7062"); T.b += 0.5; T.mettre(np.abs(T.disque(T.w * 0.45, T.h_ * 0.5, T.w * 0.22)) - 0.06, "#a79c8a", 0.6)
    o.cylindre((13.2, 0, 12.6), (0, 1, 0), [(2.4, 4.6), (2.0, 0)], 8, seau, D=4); o._bout_plat((13.2, 3.9, 12.6), (0, 1, 0), 2.35, 8, eau, "eau", 4)
    with o.place(2.8, 0, 13.0, ry=20): o.coussin((-2.0, 0, -1.6), (2.0, 2.6, 1.6), ar, 1.0, "agdr", D=4)
    o.solide((1.2, 0, 2.0, 14.0, 2.4, 14.8), (0.2, 2.4, 0.6, 15.8, 8.6, 3.4), (4.0, 2.4, 4.8, 11.2, 10.2, 12.0), (5.2, 10.2, 6.0, 10.0, 15.4, 10.8))


# ------------------------------------------------------------------------------------------------ tissage et tapis
def laine(c):
    def f(T): T.fond(c); q = np.sin((T.s * 1.3 + T.t * 0.8) * 5) * 0.5 + 0.5; T.h += 0.25 * q; T.c *= (0.86 + 0.20 * q)[..., None]
    return f


@meuble("metier_a_tisser", (2, 2, 1), matiere="bois", noms=("Métier à tisser", "Weaving Loom", "Ткацкий станок"))
def metier_a_tisser(o):
    """Métier droit : tapis à moitié tissé, fils tendus, pelotes et peigne au pied."""
    bo = avec(bois, "#86643f", "#593f26", 1091, "s", 0, 0.7, 0.6); bt = avec(bois, "#7a5a38", "#4f3821", 1092, "t", 0, 0.7, 0.6)
    for x in (0.8, 28.8): o.boite((x, 0, 4.0), (x + 2.4, 31.4, 6.4), bt, "agdrh", D=3, cle="montant"); o.boite((x - 0.2, 0, 0.6), (x + 2.6, 1.6, 12.4), bo, "agdrh", D=3, cle="patin"); o.barre((x + 1.2, 1.4, 11.6), (x + 1.2, 13.0, 6.2), 1.0, 1.0, bt, "ahrb", D=3, cle="jambe")
    o.cylindre((0.2, 28.8, 5.2), (1, 0, 0), [(1.3, 31.6), (1.3, 0)], 8, bo, D=3, haut=bt, bas=bt)
    def rouleau(T): kilim(T, T.P[..., 0], T.t + 3); tisse(T, 0.05, 0.12, 1093)
    o.cylindre((3.2, 4.0, 5.2), (1, 0, 0), [(2.0, 25.6), (2.0, 0)], 8, rouleau, D=4, haut=rouleau, bas=rouleau)
    def ouvrage(T):
        """Tapis en bas, fils nus en haut."""
        kilim(T, T.P[..., 0], T.h_ - T.t); tisse(T, 0.05, 0.10, 1094); l = T.h_ * 0.52 + 0.8 * bruit3(P3(T.s * 0.4, 1, 1), 1, 1095, 2); f = np.abs((T.s / 0.55) % 1 - 0.5) * 0.55; h = T.t < l; T.c = np.where(h[..., None], hexa("#d9cdb0") * (0.8 + 0.3 * bruit3(P3(T.s * 2, T.t * 0.05, 1), 1, 1096, 2))[..., None], T.c); T.a = np.where(h & (f > 0.125), 0.0, 1.0); T.mettre(np.abs(T.t - l) - 0.25, "#cdbd98", 0.8)
        for x in (0.3, T.w - 0.3): T.mettre(np.where(~h, np.abs(T.s - x) - 0.3, 9), BRUN, 0.9)
    ajouree(o.plan([(3.6, 28.0, 6.5), (28.4, 28.0, 6.5), (28.4, 5.2, 7.0), (3.6, 5.2, 7.0)], ouvrage, D=5, double=True))
    o.boite((2.0, 18.6, 6.8), (30.0, 19.8, 8.0), bo, "agdhrb", D=3); o.boite((2.6, 22.8, 6.2), (29.4, 23.6, 6.9), bt, "arhb", D=2.5)
    for x, z, r, c in ((8.0, 12.2, 1.7, BRIQUE), (12.2, 13.2, 1.5, OCRE), (10.4, 10.2, 1.5, INDIGO), (22.4, 12.6, 1.6, ECRU)): o.cylindre((x, 0, z), (0, 1, 0), [(r * 0.5, r * 1.9), (r, r * 1.35), (r, r * 0.55), (r * 0.5, 0)], 6, laine(c), D=4, haut=laine(c))
    fil(o, [(22.4, 0.3, 14.0), (18.6, 0.2, 14.8), (15.0, 0.2, 13.8), (16.4, 6.0, 7.4)], 0.14, laine(ECRU), 3, 3)
    with o.place(26.4, 8.4, 8.2, rz=12): o.boite((-1.4, 0, 0), (1.4, 1.0, 0.7), bo, "agdhr", D=4); o.boite((-0.4, 1.0, 0.1), (0.4, 4.0, 0.6), bo, "agdhr", D=4)
    o.solide((0.6, 0, 0.6, 3.4, 31.4, 12.4), (28.6, 0, 0.6, 31.4, 31.4, 12.4), (3.2, 2.0, 3.2, 28.8, 30.0, 8.0))


def tapis_roule(o, r, L, dep, g, bandes=BANDES, N=8):
    """Tapis roulé debout : motif en travers, spirale aux deux bouts."""
    def corps(T): kilim(T, T.s, T.t, bandes, T.w / max(1, round(T.w / 1.6)), dep); tisse(T, 0.05, 0.22, g)
    def spirale(T):
        x, y = T.s - T.w / 2, T.t - T.h_ / 2; d, a = np.hypot(x, y), np.arctan2(y, x); T.fond("#b79a70"); q = (d / 0.62 + a / (2 * math.pi)) % 1; T.c = mel(T.c, hexa("#4a3020"), 0.85 * lisse(0.30, 0.12, np.minimum(q, 1 - q))); T.grain(0.08, 4, g, 2)
    o.cylindre((0, 0, 0), (0, 1, 0), [(r, L), (r, 0)], N, corps, D=4, haut=spirale, bas=spirale)


@meuble("rouleaux_tapis", (1, 1, 1), matiere="tissu", noms=("Rouleaux de tapis", "Rolled Rugs", "Рулоны ковров"))
def rouleaux_tapis(o):
    """Trois tapis roulés debout contre le mur, deux couchés devant."""
    for x, z, r, L, rx, rz, d, g, p in ((3.2, 3.0, 2.0, 15.4, -5, 4, 0, 1101, BANDES), (8.0, 2.8, 2.2, 14.2, -5, -2, 4, 1103, PALE), (12.8, 3.2, 1.9, 15.0, -6, -5, 2, 1105, CHAUD)):
        with o.place(x, 0, z, rx=rx, rz=rz): tapis_roule(o, r, L, d, g, p)
    for y, z, L, ry, d, g, p in ((2.0, 9.0, 15.0, 3, 6, 1107, CHAUD), (1.9, 13.2, 14.4, -5, 1, 1109, BANDES)):
        with o.place(8, y, z, ry=ry):
            with o.place(-L / 2, 0, 0, rz=-90): tapis_roule(o, y, L, d, g, p)
    o.solide((1.0, 0, 0.6, 15.0, 15, 5.4), (0.6, 0, 6.8, 15.4, 4.0, 15.2))


# ------------------------------------------------------------------------------------------------ murs : poutre, climatiseur
@meuble("bout_poutre", (1, 1, 1), matiere="bois", noms=("Bout de poutre", "Beam End", "Торец балки"), sol=False, traversable=True)
def bout_poutre(o):
    def fut(T): bois(T, "#8a6b48", "#5b4229", 1111, "t", 0, 0.7, 0.5); T.mettre(np.abs(T.s - T.w * 0.4 - 0.2 * np.sin(T.t)) - 0.07, "#2a1b10", 0.7, haut=-0.15, rond=0.05)
    def coupe(T):
        cx, cy = T.w * 0.48, T.h_ * 0.52; d = np.hypot(T.s - cx, T.t - cy); T.fond("#a5835a"); T.c *= (0.78 + 0.26 * np.sin(d * 6.5) ** 2)[..., None]; T.grain(0.06, 3, 1112, 2)
        for a, l, w in ((0.5, 3.1, 0.10), (2.5, 1.7, 0.06), (4.4, 1.3, 0.06)): T.mettre(T.trait(cx, cy, cx + l * math.cos(a), cy + l * math.sin(a)) - w * (1 - 0.6 * d / 3.6), "#4a331e", 0.7, haut=-0.15, rond=0.05)
        T.mettre(T.w / 2 - 0.35 - np.hypot(T.s - T.w / 2, T.t - T.h_ / 2), "#5b4229", 0.8)
    o.cylindre((8, 12.0, 0), (0, 0, 1), [(3.6, 12), (3.6, 0)], 8, fut, D=4, haut=coupe, avant=(0, 1, 0)); o.solide((4.5, 8.5, 0, 11.5, 15.5, 12))


@meuble("climatiseur", (1, 1, 1), matiere="metal", noms=("Climatiseur", "Air Conditioner", "Кондиционер"), sol=False)
def climatiseur(o):
    """Bloc extérieur accroché au mur : ventilateur derrière sa grille, coulures, gaine qui entre dans le mur."""
    def blanc(T): tole(T, "#b5b09f", 1121, 0.6, "#7a5a3c", 0.35); T.c = mel(T.c, hexa("#7a5b3a"), 0.45 * lisse(0.58, 0.82, bruit3(P3(T.P[..., 0] * 1.2 + T.P[..., 2], T.P[..., 1] * 0.14, 2), 1, 1122, 3)))
    def face(T):
        blanc(T); y0 = T.h_ / 2; x, y = T.s - 5.4, T.t - y0; d, a = np.hypot(x, y), np.arctan2(y, x); gris = "#8f8b7d"; T.mettre(d - 4.0, "#141617", 1, haut=-0.6, rond=0.3); T.c = np.where(((d < 3.7) & (np.abs(((a * 5 / (2 * math.pi) + d * 0.10) % 1) - 0.5) < 0.24) & (d > 0.9))[..., None], hexa("#4d5254"), T.c); T.mettre(d - 0.95, "#5f6466", 1, haut=0.3, rond=0.3)
        T.mettre(np.where(d < 4.1, np.minimum(np.abs((d / 0.75) % 1 - 0.5) * 0.75 - 0.10, np.minimum(np.abs(x), np.abs(y)) - 0.14), 9), gris, 0.95, haut=0.4, rond=0.1); T.mettre(np.abs(d - 4.1) - 0.16, "#79756a", 0.9); persiennes(T, 10.0, 1.6, T.w - 0.8, 5.8, 0.9, "#2b2d2c"); plaque(T, 10.0, 6.6, T.w - 0.8, 8.2, 1123, "#c9c5b2")
    def ailettes(T): blanc(T); T.mettre(np.abs((T.s / 0.5) % 1 - 0.5) * 0.5 - 0.09, "#55584f", 0.8)
    o.boite((1.0, 4.4, 1.0), (14.6, 14.2, 6.2), blanc, "agdhb", a=(face, {"D": 5}), g=(ailettes, {"D": 4}), D=3.5); fe = avec(peinture, "#5a5a52", 1124, 0.8)
    for x in (2.6, 11.8): o.boite((x, 3.6, 0), (x + 1.2, 4.4, 6.8), fe, "agdb", D=3, cle="bras"); o.barre((x + 0.6, 0.8, 0.4), (x + 0.6, 3.7, 5.6), 0.8, 0.6, fe, "ahrb", D=3, cle="equerre")
    fil(o, [(14.4, 6.0, 3.4), (15.4, 4.6, 3.2), (15.2, 1.6, 2.4), (13.6, 0.8, 0)], 0.6, avec(caoutchouc, "#8d8a7e", 1125), 5, 4); o.solide((1.0, 3.6, 0, 15.6, 14.2, 6.8))


# ------------------------------------------------------------------------------------------------ étal
def grains(coul, taille=1.1, g=1131, var=0.30):
    """Tas de graines ou de légumes : bosses serrées."""
    def f(T):
        T.fond(coul); T.c *= 0.55; r = np.random.default_rng(g); n = int(T.w * T.h_ / (taille * taille) * 1.8)
        for _ in range(min(n, 300)): x, y = r.uniform(0, T.w), r.uniform(0, T.h_); q = taille * r.uniform(0.40, 0.62); c = hexa(coul) * r.uniform(1 - var, 1 + var); d = np.hypot(T.s - x, T.t - y) / q; k = d < 1; b = np.sqrt(np.clip(1 - d ** 2, 0, 1)); T.c = np.where(k[..., None], np.clip(c * (0.55 + 0.55 * b)[..., None], 0, 1), T.c); T.h = np.where(k, 0.6 * b, T.h)
    return f


@meuble("etal_bois", (2, 1, 1), matiere="bois", noms=("Étal en bois", "Wooden Market Stall", "Деревянный прилавок"))
def etal_bois(o):
    """Table de marché : trois cageots (oignons, pois chiches, piments secs), un panier de lentilles, une tresse d'ail."""
    bo = avec(bois, "#8d6d49", "#61472d", 1141, "s", 3.3, 0.7, 0.7); bc = avec(bois, "#7d5f3f", "#543c26", 1142, "s", 0, 0.7, 0.6); ca = avec(bois, "#b0925f", "#836440", 1143, "s", 0, 0.6, 0.5)
    o.boite((0.6, 9.0, 1.2), (31.4, 10.2, 14.8), bo, "agdrhb", D=3)
    for x in (2.6, 27.8):
        for s in (-1, 1): o.barre((x + 0.8, 0, 8 + 5.6 * s), (x + 0.8, 9.0, 8 + 2.6 * s), 1.4, 1.4, bc, "ahrb", D=3, cle="pied")
        o.boite((x + 0.2, 3.4, 4.0), (x + 1.4, 4.6, 12.0), bc, "gdhb", D=3, cle="traverse")
    o.boite((3.6, 3.6, 7.4), (28.4, 4.4, 8.6), bc, "arhb", D=2.5)
    def latte(T): ca(T); k = (T.t / T.h_ * 2) % 1; c = np.minimum(T.s, T.w - T.s) < 0.9; T.a = np.where((k < 0.80) | c, 1.0, 0.0); T.mettre(np.where(c, 9, np.abs(k - 0.80) * T.h_ / 2 - 0.06), "#4a3520", 0.7)
    for x, z, contenu, ry in ((5.6, 7.4, grains("#a9683a", 2.2, 1145), 3), (15.0, 7.0, grains("#c9a56a", 0.9, 1147, 0.18), -2), (24.4, 7.6, grains("#8d2f20", 1.5, 1149), 5)):
        with o.place(x, 10.2, z, ry=ry):
            with o.place(0, 0, 0, rx=8, sol=0): o.boite((-4.3, 0, -3.7), (4.3, 3.6, 3.7), latte, "agdr", D=4, double=True, cle="cageot"); o.plan([(-4.3, 3.1, -3.7), (4.3, 3.1, -3.7), (4.3, 3.1, 3.7), (-4.3, 3.1, 3.7)], contenu, D=5)
    for x, z, r, y in ((4.4, 6.0, 1.3, 13.2), (7.0, 8.4, 1.25, 12.8), (5.2, 9.2, 1.2, 12.7)): o.cylindre((x, y, z), (0, 1, 0), [(0.05, r * 1.95), (r * 0.62, r * 1.5), (r, r * 0.8), (r * 0.6, 0)], 6, avec(faience, "#96592f", 1151, 0.35, 0.3), D=5, cle="oignon")
    def tresse(T):
        """Tresse d'ail : paille au milieu, têtes striées de chaque côté."""
        T.fond("#8f7d52"); T.a[:] = 0; x0 = T.w / 2; k = np.abs(T.s - x0 - 0.25 * np.sin(T.t * 3)) < 0.35; T.a = np.where(k, 1.0, T.a)
        for i in range(7): x, y = x0 + (0.80 if i % 2 else -0.80), 1.3 + i * (T.h_ - 2.4) / 6; d = np.hypot(T.s - x, (T.t - y) * 1.1) / 0.92; b = np.sqrt(np.clip(1 - d ** 2, 0, 1)); T.c = np.where((d < 1)[..., None], hexa("#c9bda2") * (0.42 + 0.62 * b)[..., None] * (0.90 + 0.12 * np.cos((T.s - x) * 9))[..., None], T.c); T.a = np.where(d < 1, 1.0, T.a)
    ajouree(o.plan([(28.4, 9.6, 15.1), (31.4, 9.6, 15.1), (31.4, 2.4, 15.0), (28.4, 2.4, 15.0)], tresse, D=7, double=True))
    def panier(T): T.fond("#8d6f45"); k = np.floor(T.t / 0.5); q = np.abs((T.s + (k % 2) * 0.5) % 1 - 0.5); T.c *= (0.66 + 0.75 * q)[..., None]; T.h += 0.3 * q
    o.cylindre((9.0, 0, 11.6), (0, 1, 0), [(3.4, 4.2), (2.6, 0)], 8, panier, D=4); o._bout_plat((9.0, 3.7, 11.6), (0, 1, 0), 3.3, 8, grains("#6f5a35", 0.8, 1155, 0.2), "lentilles", 5)
    o.solide((0.6, 9.0, 1.2, 31.4, 14.0, 14.8), (2.0, 0, 2.4, 4.8, 9.0, 13.8), (27.2, 0, 2.4, 30.0, 9.0, 13.8), (5.6, 0, 8.2, 12.4, 4.2, 15.0))
