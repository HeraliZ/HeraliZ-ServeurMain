"""Vieux mobilier de rue refait, identifiants et collisions d'origine : bancs de parc, lampadaire cassé, lampadaire arraché."""
from outils_rue2 import *

FER = "#2c332f"
fer = avec(peinture, FER, 1201, 0.5, 0.25); fer.__name__ = "fer"
def latte(T): bois(T, "#8d6d49", "#5d432b", 1202, "s", 0, 0.7, 0.8); T.c = mel(T.c, hexa("#7f7a6c"), 0.35 * lisse(0.45, 0.8, bruit3(T.P, 0.3, 1203, 3))); [T.mettre(T.disque(x, T.h_ / 2, 0.22), "#3a3b38", 0.9) for x in (1.6, T.w - 1.6)]


PIETEMENT = (((12.9, 0.0), (12.0, 3.8), 1.1), ((12.0, 3.4), (12.6, 7.4), 1.0), ((2.0, 0.0), (3.6, 4.0), 1.1), ((3.6, 3.6), (4.0, 7.4), 1.0), ((3.6, 6.9), (12.9, 6.9), 0.8), ((3.8, 6.9), (1.5, 15.7), 1.0), ((2.6, 11.2), (9.9, 11.6), 0.8), ((9.5, 11.65), (12.9, 10.6), 0.8), ((12.6, 11.0), (12.2, 7.3), 0.8))


def flancs(o):
    """Deux piètements de fonte : pieds galbés, montant du dossier, accoudoir enroulé (profondeur, hauteur, épaisseur)."""
    for x in (1.4, 14.6):
        for a, b, w in PIETEMENT: o.barre((x, a[1], a[0]), (x, b[1], b[0]), 1.0, w, fer, "ahrb", haut=(0, b[0] - a[0], a[1] - b[1]), D=3, cle=("fonte", a))


def loin(o, lattes, dossier):
    """De loin : assise, dossier et piètements en quatre plans découpés."""
    def plan_(n, h):
        def f(T): latte(T); k = np.abs((T.t / T.h_ * n) % 1 - 0.5); T.a = np.where((k < 0.40) & np.isin(np.floor(T.t / T.h_ * n), h), 1.0, 0.0)
        return f
    def flanc(T): fer(T); y = T.h_ - T.t; d = np.min([T.trait(a[0], T.h_ - a[1], b[0], T.h_ - b[1]) - w * 0.6 for a, b, w in PIETEMENT], 0); T.a = np.where(d < 0, 1.0, 0.0)
    o.plan([(0.1, 8.1, 4.4), (15.9, 8.1, 4.4), (15.9, 8.1, 13.8), (0.1, 8.1, 13.8)], plan_(4, lattes), D=2, double=True); o.plan([(0.1, 15.8, 2.2), (15.9, 15.8, 2.2), (15.9, 9.0, 4.0), (0.1, 9.0, 4.0)], plan_(3, dossier), D=2, double=True)
    for x in (1.4, 14.6): o.plan([(x, 16, 0), (x, 16, 14), (x, 0, 14), (x, 0, 0)], flanc, "flanc", 2, double=True)


@meuble("banc_parc", (1, 1, 1), matiere="bois")
def banc_parc(o):
    flancs(o)
    for z in (4.4, 6.9, 9.4, 11.8): o.boite((0.1, 7.3, z), (15.9, 8.2, z + 2.0), latte, "agdhb", D=3.5, cle="assise")
    with o.place(0, 7.2, 3.7, rx=-14.7):
        for y in (2.0, 4.7, 7.2): o.boite((0.1, y, 0.5), (15.9, y + 1.9, 1.3), latte, "agdhr", D=3.5, cle="dossier")
    o.solide((0, 0, 0, 16, 16, 14))


meuble("banc_parc_loin", (1, 1, 1), matiere="bois")(lambda o: loin(o, (0, 1, 2, 3), (0, 1, 2))); meuble("banc_parc_casse_loin", (1, 1, 1), matiere="bois")(lambda o: loin(o, (0, 3), (0,)))


@meuble("banc_parc_casse", (1, 1, 1), matiere="bois")
def banc_parc_casse(o):
    """Le même après des années : une latte tombée, une autre fendue qui pend, une troisième disparue."""
    flancs(o)
    for z in (4.4, 11.8): o.boite((0.1, 7.3, z), (15.9, 8.2, z + 2.0), latte, "agdhb", D=3.5, cle="assise")
    def fendue(T): latte(T); T.a = np.where(T.s < T.w - 2.2 + 1.8 * np.abs(((T.t * 1.1) % 1) - 0.5) + 0.7 * np.sin(T.t * 3), 1.0, 0.0)
    with o.place(0.1, 7.6, 7.0, rz=-34): o.boite((0, -0.3, 0), (10.6, 0.6, 2.0), fendue, "ahrb", D=3.5)
    with o.place(0, 7.2, 3.7, rx=-14.7): o.boite((0.1, 7.2, 0.5), (15.9, 9.1, 1.3), latte, "agdhr", D=3.5, cle="dossier")
    with o.place(0.6, 9.8, 2.6, rz=-13, rx=-10): o.boite((0, 0, 0), (15.4, 1.9, 0.8), latte, "agdhr", D=3.5, cle="dossier2")
    with o.place(8.0, 0.1, 12.2, ry=22, rx=4): o.boite((-7.2, 0, -1.0), (7.0, 0.9, 1.0), latte, "agdhr", D=3.5)
    def feuilles(T):
        T.fond("#6d4a26"); T.a[:] = 0; a = np.random.default_rng(1205)
        for i in range(26): x, y, t = a.uniform(0.6, T.w - 0.6), a.uniform(0.6, T.h_ - 0.6), a.uniform(0, 3.1); u, w = (T.s - x) * math.cos(t) + (T.t - y) * math.sin(t), -(T.s - x) * math.sin(t) + (T.t - y) * math.cos(t); k = np.hypot(u / 0.75, w / 0.38) < 1; T.c = np.where(k[..., None], hexa(("#6d4a26", "#84602f", "#5b5a2c", "#8a5426")[i % 4]) * a.uniform(0.8, 1.15), T.c); T.a = np.where(k, 1.0, T.a)
    ajouree(o.plan([(2, 0.15, 2), (15, 0.15, 2), (15, 0.15, 13), (2, 0.15, 13)], feuilles, D=4)); o.solide((0, 0, 0, 16, 16, 14))


def lanterne(o):
    """Lanterne à quatre pans, debout dans son repère (le haut en y = 0, elle descend) ; verres brisés."""
    def verre_(T): T.fond("#b9b59c"); T.c *= (0.8 + 0.3 * bruit3(T.P, 0.8, 1211, 3))[..., None]; e = T.poly([(0, T.h_), (0, T.h_ * 0.45), (T.w * 0.22, T.h_ * 0.62), (T.w * 0.5, T.h_ * 0.78), (T.w * 0.62, T.h_)]); f = T.poly([(T.w, 0), (T.w * 0.66, 0), (T.w * 0.80, T.h_ * 0.30), (T.w, T.h_ * 0.42)]); b = np.minimum(np.minimum(T.s, T.w - T.s), T.h_ - T.t) < 0.35; T.c = np.where(b[..., None], hexa(FER), T.c); T.a = np.where(b | (e < 0) | (f < 0), 1.0, 0.0)
    o.cylindre((0, 0, 0), (0, 1, 0), [(0.5, 0), (3.6, -1.6), (3.6, -2.0)], 4, fer, D=4, bas=fer)
    ajouree_avant = len(o.faces); o.cylindre((0, 0, 0), (0, 1, 0), [(3.2, -2.0), (2.2, -6.2)], 4, verre_, D=5, double=True); [ajouree(f) for f in o.faces[ajouree_avant:]]
    o.cylindre((0, 0, 0), (0, 1, 0), [(2.3, -6.2), (1.4, -6.9)], 4, fer, D=4, bas=fer, haut=fer)


def socle(T): fer(T); T.mettre(np.abs(T.s - T.w * 0.5) - T.w * 0.12, "#1f2421", 0.6, haut=-0.3, rond=0.2)


@meuble("lampadaire_casse", (1, 1, 1), matiere="metal")
def lampadaire_casse(o):
    """Fût de fonte plié en haut, lanterne qui pend à ses fils."""
    o.cylindre((8, 0, 8), (0, 1, 0), [(4.1, 1.2), (4.3, 0)], 8, fer, D=4, haut=fer); o.cylindre((8, 1.2, 8), (0, 1, 0), [(1.7, 5.2), (2.6, 3.8), (3.2, 0)], 8, socle, D=4)
    tube(o, (8, 6.0, 8), (8.2, 19.0, 8), 1.15, fer, 8, 4, r1=1.05); o.cylindre((8.05, 11.0, 8), (0, 1, 0), [(1.6, 1.0), (1.6, 0)], 8, fer, D=4, haut=fer, bas=fer); tube(o, (8.2, 18.6, 8), (11.4, 28.6, 8.2), 1.0, fer, 8, 4, "b", r1=0.8)
    fil(o, [(11.2, 28.0, 8.4), (12.4, 28.6, 9.0), (12.6, 25.4, 8.8), (11.8, 23.6, 8.4)], 0.18, avec(caoutchouc), 3, 3); fil(o, [(11.4, 28.2, 7.9), (11.0, 25.6, 7.2), (11.8, 23.4, 8.2)], 0.15, avec(uni("#7a3328")), 3, 3)
    with o.place(11.8, 23.6, 8.3, rz=13, rx=8, ry=20): lanterne(o)
    o.solide((4, 0, 4, 12, 24, 12))


@meuble("lampadaire_tombe", (1, 1, 1), matiere="metal")
def lampadaire_tombe(o):
    """Arraché : la semelle et sa motte dressées, le fût couché vers l'avant sur trois cases, la lanterne éclatée au sol."""
    with o.place(8, 4.4, 2.6, rx=88):
        o.cylindre((0, 0, 0), (0, 1, 0), [(4.3, 0), (4.5, -1.2)], 8, fer, D=4, haut=fer, bas=avec(fonte, "#5b5246", 1221, 0.6)); o.cylindre((0, 0, 0), (0, 1, 0), [(1.6, 7.2), (2.6, 4.6), (3.2, 0)], 8, socle, D=4)
        def terre(T): T.fond("#5b4d3b"); T.grain(0.2, 1.6, 1222, 3); T.h += 0.8 * bruit3(T.P, 0.8, 1223, 3)
        o.cylindre((0, 0, 0), (0, 1, 0), [(4.0, -1.0), (3.4, -2.2), (1.4, -3.4)], 7, terre, D=3, bas=terre)
        for a in range(4): t = math.radians(45 + 90 * a); tube(o, (3.2 * math.cos(t), -1.0, 3.2 * math.sin(t)), (3.4 * math.cos(t) + 0.2, -3.6, 3.4 * math.sin(t)), 0.3, avec(fonte, "#6b4a33", 1224, 0.8), 4, 3, "a", cle="tige")
    tube(o, (8, 4.0, 9.0), (8.3, 2.0, 30.0), 1.2, fer, 8, 3.5, r1=1.05); tube(o, (8.3, 2.0, 30.0), (7.8, 1.2, 42.4), 1.05, fer, 8, 3.5, "b", r1=0.85); o.cylindre((8.15, 3.05, 19.0), (0.0143, -0.095, 0.995), [(1.6, 1.0), (1.6, 0)], 8, fer, D=4, haut=fer, bas=fer)
    with o.place(8.4, 2.9, 41.6, rx=72, rz=18, ry=-14): lanterne(o)
    def eclats(T): T.fond("#c3cfc9"); k = bruit3(T.P, 1.4, 1225, 3); d = np.hypot((T.s - T.w / 2) / (T.w / 2), (T.t - T.h_ / 2) / (T.h_ / 2)); T.a = np.where((k > 0.60 + 0.14 * d) & (d < 1), 1.0, 0.0); T.c *= (0.6 + 0.6 * bruit3(T.P, 2.2, 1226, 2))[..., None]
    ajouree(o.plan([(2, 0.12, 36), (15, 0.12, 36), (15, 0.12, 48), (2, 0.12, 48)], eclats, D=4)); o.solide((3, 0, 0, 13, 9, 9))
