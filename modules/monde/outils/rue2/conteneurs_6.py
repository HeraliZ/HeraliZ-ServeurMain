"""Conteneurs de butin refaits, T2 : bagages, grenier, cave, jardin, étable (voir conteneurs.py : même repère, mêmes règles)."""
import importlib.util as _iu
import sys as _sys
from pathlib import Path as _Path

if "rue2_conteneurs_5" not in _sys.modules: _d = _iu.spec_from_file_location("rue2_conteneurs_5", _Path(__file__).resolve().parent / "conteneurs_5.py"); _m = _iu.module_from_spec(_d); _sys.modules["rue2_conteneurs_5"] = _m; _d.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_sys.modules["rue2_conteneurs_5"]).items() if not k.startswith("_")})
from salon import plaid  # noqa: E402


def cuir(T, coul, g=1, use=0.6):
    """Cuir patiné : grain fin, plis, arêtes blanchies."""
    plastique(T, coul, 5900 + g, 0.25, use); T.grain(0.05, 4, 5910 + g, 3); T.c *= (0.88 + 0.24 * bruit3(T.P, 0.45, 5920 + g, 3))[..., None]; T.crasse(0.18, 5930 + g, 0.6, 0.6, (0.20, 0.14, 0.09)); T.usure("#b08a62", 0.6, 0.12, 5940 + g, 1.8)


def sangle_(T, d, coul="#3f2617"):
    """Courroie cousue : d est négatif dedans."""
    T.mettre(d, coul, 1, haut=0.18, rond=0.12); T.mettre(np.abs(d + 0.14) - 0.04, "#b98f5e", 0.6)


def boucle_(T, x, y, l=0.8, h=0.62, coul="#b99a4e"): T.mettre(np.abs(T.rect(x - l, y - h, x + l, y + h, 0.12)) - 0.14, coul, 1, haut=0.22, rond=0.12, brillant=0.5); T.mettre(np.maximum(np.abs(T.s - x) - 0.08, np.abs(T.t - y) - h), coul, 1, haut=0.2)


def etiquette_voyage(T, cx, cy, v=0, r=1.15):
    """Vignette de voyage ronde ou carrée, sans aucun nom."""
    F, C = (("#c9992c", "#8a3a2c"), ("#3f6f86", "#e2ddcd"), ("#4a6b46", "#e2d9b4"))[v % 3]; d = T.disque(cx, cy, r) if v % 2 == 0 else T.rect(cx - r * 1.15, cy - r * 0.8, cx + r * 1.15, cy + r * 0.8, 0.12); T.mettre(d, "#e2dcc8", 0.95); T.mettre(d + 0.18, F, 0.9)
    if v % 3 == 0: T.mettre(np.minimum(T.trait(cx - 0.05, cy + 0.65, cx + 0.15, cy - 0.3, 0.2), np.minimum(T.trait(cx + 0.15, cy - 0.3, cx + 0.75, cy - 0.05, 0.2), T.trait(cx + 0.15, cy - 0.3, cx - 0.5, cy - 0.1, 0.2))), C, 0.95)
    elif v % 3 == 1: T.mettre(np.minimum(T.poly([(cx - 0.8, cy + 0.2), (cx + 0.8, cy + 0.2), (cx + 0.5, cy + 0.55), (cx - 0.5, cy + 0.55)]), T.poly([(cx - 0.05, cy - 0.6), (cx + 0.5, cy + 0.1), (cx - 0.05, cy + 0.1)])), C, 0.95)
    else: T.mettre(T.poly([(cx - 0.8, cy + 0.6), (cx - 0.1, cy - 0.5), (cx + 0.3, cy + 0.1), (cx + 0.5, cy - 0.2), (cx + 0.9, cy + 0.6)]), C, 0.95)


# ------------------------------------------------------------------------------------------------ valise de cuir
@ouvrable("t2_valise", (1, 1, 1), matiere="tissu")
def t2_valise(o):
    """Valise de cuir debout, deux sangles à boucles, coins renforcés, vignettes de voyage, une manche coincée."""
    C = "#7a4a2a"; x0, x1, y0, y1, z0, z1 = 4.0, 12.0, 0.2, 12.2, 0.6, 5.6
    def coins(T): [T.mettre(np.maximum(np.maximum(np.abs(T.s - x) - 1.5, np.abs(T.t - y) - 1.5), np.abs(T.s - x) + np.abs(T.t - y) - 2.2), "#4a2c19", 1, haut=0.14, rond=0.1) for x in (0, T.w) for y in (0, T.h_)]
    def av(T):
        cuir(T, C, 1); T.couture([(0.45, 0.45), (T.w - 0.45, 0.45), (T.w - 0.45, T.h_ - 0.45), (0.45, T.h_ - 0.45)], "#c99a66", ferme=True); coins(T); etiquette_voyage(T, 4.1, 3.0, 0); etiquette_voyage(T, 4.2, 9.2, 1); etiquette_voyage(T, 3.4, 6.0, 2, 0.8)
        for x in (1.9, T.w - 1.9): sangle_(T, np.abs(T.s - x) - 0.55); boucle_(T, x, 6.4)
    def fl(T): cuir(T, C, 2); T.mettre(np.abs(T.s - T.w * 0.5) - 0.09, "#24150b", 0.9, haut=-0.12, rond=0.05); T.mettre(np.minimum(T.t, T.h_ - T.t) - 0.4, "#4a2c19", 0.8); [T.mettre(T.rect(T.w / 2 - 0.5, y - 0.4, T.w / 2 + 0.5, y + 0.4, 0.08), "#b99a4e", 1, haut=0.15, rond=0.1) for y in (2.4, T.h_ - 2.4)]
    def ha(T): cuir(T, C, 3); T.mettre(np.abs(T.t - T.h_ * 0.5) - 0.09, "#24150b", 0.9, haut=-0.12); [sangle_(T, np.abs(T.s - x) - 0.55) for x in (1.9, T.w - 1.9)]
    f = (fl, {"D": 4.4}); zc = 3.6; do = lambda T: (tissu(T, "#9a8a66", 5955, 0.04, 0.10, 0.2), T.ombre_bord(0.3, 0.9)); cu = (avec(cuir, C, 2), {"D": 4.4})
    with o.si_ferme(): o.boite((x0, y0, z0), (x1, y1, z1), None, "", a=(av, {"D": 6}), g=f, d=f, h=(ha, {"D": 5}), r=(avec(cuir, C, 4), {"D": 1.6}))
    with o.si_ouvert():
        o.boite((x0, y0, z0), (x1, y1, zc), None, "", g=cu, d=cu, h=(avec(cuir, C, 3), {"D": 5}), r=(avec(cuir, C, 4), {"D": 1.6}), cle="corps_o")
        cavite(o, x0 + 0.4, y0 + 0.4, z0 + 0.5, x1 - 0.4, y1 - 0.4, zc, do, "gdhb", 2.6, 0.5); o.plan([(x0 + 0.4, y1 - 0.4, z0 + 0.5), (x1 - 0.4, y1 - 0.4, z0 + 0.5), (x1 - 0.4, y0 + 0.4, z0 + 0.5), (x0 + 0.4, y0 + 0.4, z0 + 0.5)], do, D=3, ao=0.6)
        with o.place(8.0, y0, zc, rx=90): bord_ouvert(o, x0 - 8.0, x1 - 8.0, -(y1 - y0), 0, 0, avec(cuir, "#4a2c19", 5), 0.4, 4)
        with o.pivote((x1, 0, zc), ry=84): o.boite((x0, y0, zc), (x1, y1, z1), None, "", a=(av, {"D": 6}), g=cu, h=cu, b=cu, r=(do, {"D": 3}), cle="couv_o")
    for x in (6.7, 9.3): o.boite((x - 0.3, y1, 2.6), (x + 0.3, y1 + 0.7, 3.6), avec(acier, "#b99a4e", 5951, "s", 0.5), "agd", D=5, cle="patte")
    o.boite((6.4, y1 + 0.7, 2.6), (9.6, y1 + 1.4, 3.6), avec(cuir, "#4a2c19", 5), "agdhb", D=4.6)
    ma = avec(tissu, "#8f9fae", 5953, 0.04, 0.14, 0.1)
    with o.si_ferme(): o.plan([(x1 + 0.05, 9.2, 4.4), (x1 + 0.05, 9.0, 2.2), (x1 + 0.55, 6.0, 2.0), (x1 + 0.6, 6.3, 4.2)], ma, D=5, double=True)
    def tag(T): T.fond("#c9b98a"); T.mettre(T.disque(T.w / 2, 0.35, 0.16), "#3a2a18", 1); lignes(T, 0.2, 0.8, T.w - 0.2, T.h_ - 0.2, 0.42, "#4a4238", 0.85, 3, 0.14, 0)
    with o.si_ferme(), o.place(6.6, 11.9, z1 + 0.14, rz=9): o.plan([(-0.8, 0, 0), (0.8, 0, 0), (0.8, -2.5, 0), (-0.8, -2.5, 0)], tag, D=6)


# ------------------------------------------------------------------------------------------------ tonneau
@meuble("t2_tonneau", (1, 1, 1), matiere="bois")
def t2_tonneau(o):
    """Tonneau couché sur son chantier, robinet de laiton, bouteille et vin répandu."""
    cx, cy, N = 7.2, 7.1, 10; b = lambda T: (bois(T, "#8a6238", "#5a3d20", g=5961, sens="t", planches=1.0, contraste=0.7, use=0.3), T.crasse(0.25, 5962, 0.4, 0.6, (0.2, 0.14, 0.08)))
    def cercle(T, y): T.mettre(np.abs(T.t - y) - 0.42, "#4f4a45", 1, haut=0.18, rond=0.1); T.c = np.where((np.abs(T.t - y) < 0.42)[..., None], mel(T.c, hexa("#7a4a2a"), 0.7 * lisse(0.42, 0.62, bruit3(T.P, 0.9, 5963, 3))), T.c)
    def douve(T): b(T); [cercle(T, y) for y in ((0.6, T.h_ - 1.6) if T.P[..., 2].mean() > 6 else (1.6, T.h_ - 0.6))]
    def fond_(T):
        bois(T, "#8a6238", "#5a3d20", g=5965, sens="t", planches=1.7, contraste=0.7, use=0.2); q = T.disque(T.w / 2, T.h_ / 2, 0); T.mettre(np.abs(q - T.w * 0.46) - 0.35, "#4f4a45", 1, haut=0.2, rond=0.1); T.c *= (1 - 0.5 * np.exp(-np.maximum(T.w * 0.46 - 0.35 - q, 0) / 0.4) * (q < T.w * 0.46))[..., None]; T.texte("VIN", T.w / 2, T.h_ * 0.34, 1.5, "#2b1a0d", force=0.85); T.texte("1997", T.w / 2, T.h_ * 0.54, 1.1, "#2b1a0d", force=0.8); T.c = mel(T.c, hexa("#4a1a22"), 0.7 * lisse(0.7, 0.2, np.abs(T.s - T.w / 2)) * (T.t > T.h_ * 0.76))
    o.cylindre((cx, cy, 1.0), (0, 0, 1), [(4.5, 10.8), (5.35, 5.4), (4.5, 0)], N, douve, D=4, avant=(0, -1, 0), haut=fond_)
    p = fil_bois("#6d5236", "#46331f", 5967, 0.5)
    for z in (2.2, 8.6):
        o.boite((1.0, 0, z), (13.4, 1.6, z + 1.8), p, "agdhr", D=3.4, cle="chantier")
        for x, s in ((3.5, 1), (10.9, -1)):
            with o.place(x, 1.4, z + 0.9, rz=s * -38): o.boite((-1.5, 0, -0.8), (1.5, 1.5, 0.8), p, "agdh", D=3.4, cle="cale%d" % s)
    la = avec(acier, "#b0914a", 5969, "s", 0.6); tube(o, (cx, 4.2, 11.4), (cx, 4.2, 13.4), 0.42, la, 6, 4.4, "b"); o.boite((cx - 0.4, 2.7, 13.0), (cx + 0.4, 4.4, 13.8), la, "agdhb", D=4.4); o.boite((cx - 0.75, 5.0, 12.6), (cx + 0.75, 5.5, 13.0), fil_bois("#7d5434", "#4c311c", 5970), "agdhb", D=4.4); o.boite((cx - 0.18, 4.5, 12.6), (cx + 0.18, 5.0, 13.0), la, "agd", D=4)
    ajouree(o.plan([(5.0, 0.1, 11.8), (11.4, 0.1, 11.8), (11.4, 0.1, 15.6), (5.0, 0.1, 15.6)], lambda T: flaque(T, "#4a1a22", 5971, 0.10, 0.62), D=4))
    with o.place(6.2, 0.72, 13.8, ry=-14): bouteille(o, "#3f5a34", True)


# ------------------------------------------------------------------------------------------------ valises anciennes
def valise_plate(o, w, h, p, coul, nom, v=0, vig=(), dessous=False):
    """Valise couchée, centre au sol : cuir ou toile rayée, sangles, serrures, poignée devant."""
    def corps(T):
        if v == 1: T.fond(coul); T.trame(0.05); [T.mettre(np.abs((T.s / 1.5) % 1 - 0.5) * 1.5 - e, c, 0.75) for e, c in ((0.26, "#7a3a32"), (0.09, "#e2d9b9"))]; T.crasse(0.22, 5981, 0.5, 0.6, (0.24, 0.19, 0.11))
        else: cuir(T, coul, 6 + v)
    def coins(T, xs): [T.mettre(np.maximum(np.abs(T.s - x) - 1.0, np.abs(T.t - y) - 1.0), "#4a2c19", 1, haut=0.14, rond=0.1) for x in xs for y in (0, T.h_)]
    def av(T):
        corps(T); T.mettre(np.abs(T.t - T.h_ * 0.42) - 0.08, "#1f130a", 0.9, haut=-0.12); coins(T, (0, T.w))
        for x in (T.w * 0.22, T.w * 0.78): sangle_(T, np.abs(T.s - x) - 0.5); boucle_(T, x, T.h_ * 0.42, 0.72, 0.5)
        [T.mettre(T.rect(x - 0.4, T.h_ * 0.42 - 0.35, x + 0.4, T.h_ * 0.42 + 0.5, 0.08), "#b99a4e", 1, haut=0.18, rond=0.1) for x in (T.w * 0.36, T.w * 0.64)]
    def co(T): corps(T); T.mettre(np.abs(T.t - T.h_ * 0.42) - 0.08, "#1f130a", 0.9, haut=-0.12); coins(T, (0, T.w))
    def de(T): corps(T); [sangle_(T, np.abs(T.s - x) - 0.5) for x in (T.w * 0.22, T.w * 0.78)]; coins(T, (0, T.w)); [etiquette_voyage(T, T.w * x, T.h_ * y, i) for x, y, i in vig]; poussiere(T, 0.16, 5983)
    c = (co, {"D": 4}); o.boite((-w / 2, 0, -p / 2), (w / 2, h, p / 2), None, "", a=(av, {"D": 5}), g=c, d=c, r=(corps, {"D": 1.4}), h=(de, {"D": 4.4}), b=(co, {"D": 3}) if dessous else None); o.boite((-1.1, h * 0.30, p / 2), (1.1, h * 0.62, p / 2 + 0.5), avec(cuir, "#4a2c19", 9), "ahb", D=4.6, cle="poignee_v")


@meuble("t2_valises_anciennes", (1, 1, 1), matiere="tissu")
def t2_valises_anciennes(o):
    """Pile de valises de grenier, sangles et laiton, carton à chapeau sur le dessus."""
    with o.place(6.4, 0, 4.0, ry=2): valise_plate(o, 11.6, 3.6, 6.8, "#6d4426", "va", 0, ((0.5, 0.5, 1),))
    with o.place(6.2, 3.6, 3.9, ry=-4): valise_plate(o, 9.8, 3.2, 6.2, "#a08d66", "vb", 1)
    with o.place(6.4, 6.8, 3.7, ry=5): valise_plate(o, 8.0, 2.6, 5.4, "#5a3322", "vc", 2, ((0.36, 0.45, 0), (0.6, 0.6, 2)))
    with o.place(12.6, 4.5, 4.0, rz=-90): valise_plate(o, 8.6, 2.6, 6.4, "#3f4a3c", "vd", 3, ((0.5, 0.5, 0),), True)
    def ch(T): T.fond("#8d7a5c"); T.mettre(np.abs((T.s / 1.4) % 1 - 0.5) * 1.4 - 0.34, "#4f5d5a", 0.8); T.mettre(T.t - 0.75, "#5b3a24", 1, haut=0.14, rond=0.08); T.crasse(0.2, 5985)
    def dc(T): cuir(T, "#7a5434", 11); T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, T.w * 0.40)) - 0.10, "#3f2617", 0.7); sangle_(T, np.abs(T.s - T.w / 2) - 0.4)
    o.cylindre((5.6, 9.4, 3.5), (0, 1, 0), [(2.3, 2.6), (2.25, 0)], 10, ch, haut=dc, D=4, plein=False, garder=lambda k: k not in (5,))


# ------------------------------------------------------------------------------------------------ seaux
@meuble("t2_seau", (1, 1, 1), matiere="metal")
def t2_seau(o):
    """Seau de zinc et son balai à franges, un autre retourné, serpillière jetée."""
    def zinc(T): fonte(T, "#9aa1a2", 5991, 0.3); T.c *= (0.88 + 0.22 * bruit3(T.P, 0.8, 5992, 3))[..., None]; [T.mettre(np.abs(T.t - y) - 0.12, "#7d8486", 0.7, haut=0.14, rond=0.1) for y in (T.h_ * 0.22, T.h_ * 0.80)] if T.h_ > 3 else None; T.c = mel(T.c, hexa("#7a5236"), 0.6 * lisse(1.6, 0.0, T.P[..., 1]) * lisse(0.45, 0.65, bruit3(T.P, 0.9, 5993, 3)))
    N = 9; o.cylindre((5.9, 0, 3.4), (0, 1, 0), [(2.7, 5.8), (1.95, 0)], N, zinc, D=4); o.cylindre((5.9, 5.7, 3.4), (0, 1, 0), [(2.82, 0.4), (2.82, 0)], N, zinc, D=4)
    o._bout_plat((5.9, 4.6, 3.4), (0, 1, 0), 2.5, N, lambda T: (T.fond("#4a4a40"), T.b.__iadd__(0.6), T.grain(0.08, 1.2, 5995, 3), T.mettre(np.abs(T.disque(T.w * 0.4, T.h_ * 0.6, 1.2)) - 0.08, "#8f948a", 0.5)), "eau", 3.6)
    for k in range(N): a0, a1 = 2 * math.pi * k / N, 2 * math.pi * (k + 1) / N; q = lambda a, y: (5.9 + 2.6 * math.sin(a), y, 3.4 + 2.6 * math.cos(a)); o.plan([q(a1, 6.0), q(a0, 6.0), q(a0, 4.6), q(a1, 4.6)], assombri(zinc, 0.6), "dedans", 2.4, ao=0.4) if 2 <= k <= 6 else None
    def anse(T): vide(T); decoupe(T, FERRAILLE, ligne_souple(T, [(0.3, T.h_ - 0.2), (0.7, T.h_ * 0.35), (T.w / 2, 0.35), (T.w - 0.7, T.h_ * 0.35), (T.w - 0.3, T.h_ - 0.2)]) - 0.17); decoupe(T, avec(bois, "#a5784a", "#7a5430", g=5996), T.rect(T.w / 2 - 0.9, 0.05, T.w / 2 + 0.9, 0.7, 0.2))
    with o.place(5.9, 5.7, 3.4, rx=38): ajouree(o.plan([(-2.8, 3.6, 0), (2.8, 3.6, 0), (2.8, 0, 0), (-2.8, 0, 0)], anse, "anse", 5, double=True, ao=0.2))
    ma = fil_bois("#a5834f", "#75572f", 5997, 0.8, 0.4); tube(o, (5.0, 4.0, 4.0), (6.6, 18.8, 0.7), 0.36, ma, 6, 3.4, "b")
    def franges(T): T.fond("#a39c88"); u = T.s * 2.2 + 0.6 * np.sin(T.t * 1.3); T.c *= (0.66 + 0.5 * np.abs(np.sin(u * math.pi)))[..., None]; T.h += 0.3 * np.abs(np.sin(u * math.pi)); T.crasse(0.4, 5998, 0.8, 0.8, (0.26, 0.23, 0.16)); r = np.random.default_rng(3); T.a = np.where(T.t > T.h_ - 0.2 - 0.7 * bruit3(P3(T.s * 3, 0 * T.s, 1.0), 1, 5999, 2), 0.0, T.a) if T.h_ > 1.4 else T.a
    o.cylindre((5.0, 4.3, 4.0), (0, 1, 0), [(0.7, 1.9), (1.7, 0)], 6, franges, D=4)
    # seau retourné
    def fond_s(T): zinc(T); T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, T.w * 0.40)) - 0.14, "#747b7d", 0.8, haut=0.12, rond=0.1); T.mettre(T.disque(T.w * 0.62, T.h_ * 0.4, 0.3), "#17120e", 1)
    with o.place(11.8, 0, 3.6, ry=20): o.cylindre((0, 0, 0), (0, 1, 0), [(1.95, 5.6), (2.7, 0.3), (2.82, 0)], N, zinc, haut=fond_s, D=4)
    def serp(T): froisse("#8a7f6a", 61, 10.4, 6.6, None, 3)(T); T.mettre(np.abs((T.t / 1.1) % 1 - 0.5) * 1.1 - 0.10, "#8f4a3c", 0.5); e = np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)); T.a = np.where(e < 0.9 * bruit3(T.P, 0.9, 6000, 2), 0.0, T.a)
    ajouree(o.plan([(7.6, 0.25, 5.4), (13.0, 0.5, 5.0), (13.4, 0.12, 8.2), (8.0, 0.12, 8.6)], serp, D=4.4, ao=0.3))


# ------------------------------------------------------------------------------------------------ machine à coudre
@meuble("t2_machine_coudre", (1, 1, 1), matiere="metal")
def t2_machine_coudre(o):
    """Machine à coudre à pédale : table de chêne, piètement de fonte ajouré, bras noir à filets dorés, étoffe sous l'aiguille."""
    p = fil_bois("#8a5f38", "#553820", 6001, 0.6); no = lambda T: (plastique(T, "#1d1f21", 6002, 0.5, 0.4)); fe = avec(fonte, "#2b2e30", 6003, 0.25); H = 11.2
    def dessus(T): p(T); T.mettre(np.abs(T.rect(4.4, 1.2, T.w - 0.9, T.h_ - 1.3)) - 0.06, "#2b190c", 0.7); poussiere(T, 0.15, 6004)
    o.boite((1.0, H, 1.0), (15.0, H + 0.9, 8.8), p, "agdr", D=4, h=(dessus, {"D": 4.2}), b=(assombri(p, 0.5), {"D": 1.2}))
    # piètement : deux flancs de fonte en volutes, traverse, roue, pédale
    def flanc(T):
        vide(T); w, h = T.w, T.h_; L = [T.trait(0.4, h - 0.3, w - 0.4, h - 0.3, 0.7), T.trait(0.6, 0.3, w - 0.6, 0.3, 0.7), ligne_souple(T, [(1.0, h - 0.3), (2.2, h * 0.62), (1.2, h * 0.34), (1.6, 0.3)]) - 0.26, ligne_souple(T, [(w - 1.0, h - 0.3), (w - 2.2, h * 0.62), (w - 1.2, h * 0.34), (w - 1.6, 0.3)]) - 0.26, np.abs(T.disque(w / 2, h * 0.30, 1.4)) - 0.2, np.abs(T.disque(w / 2, h * 0.62, 1.1)) - 0.2, T.trait(w / 2, h * 0.4, w / 2, h * 0.52, 0.36), T.trait(w / 2, h * 0.72, w / 2, h - 0.4, 0.36), T.trait(w / 2, 0.4, w / 2, h * 0.18, 0.36)]; decoupe(T, fe, np.minimum.reduce(L))
    for x in (5.6, 14.0): ajouree(o.plan([(x, H, 8.2), (x, H, 1.4), (x, 0, 1.0), (x, 0, 8.6)], flanc, "flanc", 4.4, double=True, ao=0.3))
    def traverse(T): vide(T); w, h = T.w, T.h_; decoupe(T, fe, np.minimum.reduce([T.trait(0, 0.4, w, 0.4, 0.5), T.trait(0, h - 0.4, w, h - 0.4, 0.5), ligne_souple(T, [(0, h - 0.4), (w * 0.25, 0.8), (w * 0.5, h - 0.8), (w * 0.75, 0.8), (w, h - 0.4)]) - 0.2]))
    ajouree(o.plan([(5.6, 7.6, 1.8), (14.0, 7.6, 1.8), (14.0, 3.4, 1.8), (5.6, 3.4, 1.8)], traverse, D=4.4, double=True, ao=0.3))
    def roue(T): vide(T); c = T.w / 2; q = T.disque(c, c, 0); a = np.arctan2(T.t - c, T.s - c); decoupe(T, fe, np.minimum(np.minimum(np.abs(q - c + 0.45) - 0.36, q - 0.6), np.where(q < c - 0.3, np.abs(np.sin(a * 2.5)) * q * 0.4 - 0.16, 9)))
    ajouree(o.plan([(13.3, 7.6, 7.4), (13.3, 7.6, 1.8), (13.3, 2.0, 1.8), (13.3, 2.0, 7.4)], roue, "roue", 5, double=True, ao=0.3))
    def pedale(T): vide(T); decoupe(T, fe, np.minimum(np.abs(T.rect(0.3, 0.3, T.w - 0.3, T.h_ - 0.3, 0.3)) - 0.26, np.where(T.rect(0.3, 0.3, T.w - 0.3, T.h_ - 0.3) < 0, np.minimum(np.abs((T.s / 1.1) % 1 - 0.5) * 1.1 - 0.15, np.abs(T.t - T.h_ / 2) - 0.2), 9)))
    with o.place(9.6, 1.5, 5.4, rx=14): ajouree(o.plan([(-3.0, 0, -2.0), (3.0, 0, -2.0), (3.0, 0, 2.0), (-3.0, 0, 2.0)], pedale, D=5, double=True, ao=0.3))
    # caisson à tiroirs, celui du bas tiré
    def tir(T): p(T); moulure(T, 0.4, 0.35, T.w - 0.4, T.h_ - 0.35, bombe=0); T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.36), "#b99a4e", 1, haut=0.25, rond=0.2)
    def fc(T): p(T); T.mettre(T.rect(0.35, 0.3, T.w - 0.35, 2.5), "#7d5532", 1); L = Copie(T); T.mettre(np.abs(T.rect(0.35, 0.3, T.w - 0.35, 2.5)) - 0.08, "#2b190c", 0.9); T.mettre(T.disque(T.w / 2, 1.4, 0.36), "#b99a4e", 1, haut=0.25, rond=0.2); T.mettre(T.rect(0.35, 2.9, T.w - 0.35, T.h_ - 0.3), "#150c06", 1)
    ca = (p, {"D": 3.6}); o.boite((1.3, 5.8, 1.6), (5.0, H, 8.0), None, "", a=(fc, {"D": 5}), g=ca, d=ca, b=(p, {"D": 2}), r=(p, {"D": 1.4})); o.boite((1.75, 6.2, 8.0), (4.55, 7.9, 10.4), avec(bois, "#a98a62", "#7f6242", g=6005, contraste=0.5, use=0.2), "gdb", D=3, h=(lambda T: (fouillis_ecole(T), T.mettre(np.minimum(T.s, T.w - T.s) - 0.25, "#a98a62", 1)), {"D": 5.4})); o.boite((1.6, 6.0, 10.4), (4.7, 8.3, 10.8), p, "gdhbr", D=4, a=(tir, {"D": 5}))
    # la machine
    y = H + 0.9; x0 = 5.8; fil_or = lambda T: (no(T), T.mettre(np.abs(T.rect(0.3, 0.3, T.w - 0.3, T.h_ - 0.3, 0.2)) - 0.05, "#c9a24a", 0.85)); o.boite((x0, y, 3.0), (14.2, y + 0.5, 6.6), no, "agd", D=4, h=(fil_or, {"D": 5}))
    def bras(T): fil_or(T); T.mettre(np.abs(T.disque(T.w * 0.45, T.h_ / 2, 0.42)) - 0.07, "#c9a24a", 0.9); [T.mettre(np.abs(T.trait(T.w * 0.45 + s * 0.6, T.h_ / 2, T.w * 0.45 + s * 2.2, T.h_ / 2 - 0.25)) - 0.06, "#c9a24a", 0.9) for s in (-1, 1)]
    o.coussin((12.0, y + 0.5, 3.6), (13.9, y + 3.6, 5.8), no, 0.4, "agdr", D=4); o.boite((x0 + 1.6, y + 2.3, 3.9), (12.2, y + 3.8, 5.5), no, "hrb", D=4, a=(bras, {"D": 6})); o.boite((x0 + 0.4, y + 0.9, 3.7), (x0 + 1.9, y + 3.9, 5.7), no, "agdhr", D=4.6)
    st = avec(acier, "#b9bcbe", 6007, "t", 0.6); o.boite((x0 + 1.05, y + 0.5, 4.6), (x0 + 1.25, y + 0.9, 4.8), st, "agd", D=4); o.cylindre((13.9, y + 2.9, 4.7), (1, 0, 0), [(1.25, 0.6), (1.25, 0)], 8, st, haut=lambda T: (no(T), T.mettre(0.95 - T.disque(T.w / 2, T.h_ / 2, 0), "#b9bcbe", 1)), D=4.4, plein=False)
    with o.place(10.4, y + 3.8, 4.7): o.cylindre((0, 0, 0), (0, 1, 0), [(0.42, 0.9), (0.42, 0)], 5, lambda T: (T.fond("#a5382b"), T.c.__imul__((0.8 + 0.3 * np.abs(np.sin(T.t * 14)))[..., None])), haut=avec(uni("#c9b98a")), D=5, plein=False)
    et = drap("#5a7a86", 6009, 0.35); bande(o, [(7.2, y + 0.56, 2.6), (7.2, y + 0.56, 7.0), (7.3, y + 0.10, 8.9), (7.6, 7.4, 9.5)], 3.6, lambda T: (et(T), T.mettre(np.abs((T.s / 1.2) % 1 - 0.5) * 1.2 - 0.1, "#c9d2cb", 0.6)), 4.2)


# ------------------------------------------------------------------------------------------------ matériel de camping
@meuble("t2_materiel_camping", (1, 1, 1), matiere="tissu")
def t2_materiel_camping(o):
    """Sac de couchage roulé, réchaud et casserole, bidon d'eau, lanterne, carte dépliée."""
    v = avec(tissu, "#4f5f38", 6021, 0.03, 0.14, 0.2)
    def rouleau(T): v(T); T.h += 0.2 * np.abs(np.sin(T.t * 1.5)); [T.mettre(np.abs(T.t - y) - 0.35, "#1d1f1c", 1, haut=0.14, rond=0.1) for y in (T.h_ * 0.24, T.h_ * 0.76)]
    def spirale(T): v(T); q = T.disque(T.w / 2, T.h_ / 2, 0); a = np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2); u = (q / 0.62 + a / (2 * math.pi)) % 1; T.c *= (1 - 0.55 * lisse(0.24, 0.06, np.abs(u - 0.5)))[..., None]; T.mettre(np.where(u > 0.8, 0, 1) + q * 0, "#8a5a34", 0.0)
    o.cylindre((0.5, 2.4, 2.9), (1, 0, 0), [(2.4, 8.4), (2.4, 0)], 10, rouleau, haut=spirale, bas=spirale, D=4, plein=False, garder=lambda k: k not in (5,))
    with o.place(8.0, 0, 9.0, ry=-16): bidon(o, "#7f9db0", "eau", 4.4, 5.6, 2.8, "#d9d9cf", bouche="#2f5a86")
    # réchaud et casserole
    g = lambda T: (plastique(T, "#2f5a86", 6023, 0.4), T.mettre(np.abs(T.t - T.h_ * 0.55) - T.h_ * 0.22, "#d9d4c4", 0.95), T.mettre(np.abs(T.t - T.h_ * 0.55) - 0.12, "#b5622b", 0.95)); al = avec(acier, "#a9adb0", 6024, "s", 0.5)
    with o.place(11.4, 0, 3.0):
        o.cylindre((0, 0, 0), (0, 1, 0), [(0.75, 2.1), (1.3, 1.7), (1.3, 0)], 7, g, D=4.6); o.boite((-0.35, 2.1, -0.35), (0.35, 3.0, 0.35), al, "agd", D=5); o.boite((-1.3, 2.85, -0.12), (1.3, 3.1, 0.12), al, "ah", D=5); o.boite((-0.12, 2.85, -1.3), (0.12, 3.1, 1.3), al, "gdh", D=5)
        o.cylindre((0, 3.1, 0), (0, 1, 0), [(1.6, 1.7), (1.45, 0)], 8, lambda T: (al(T), T.crasse(0.4, 6025, 0.8, 0.8, (0.12, 0.10, 0.08))), haut=lambda T: (al(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, 1.35), "#5b3a20", 1, haut=-0.1), T.mettre(0.5 - bruit3(T.P, 1.2, 6026, 2) + np.maximum(T.disque(T.w / 2, T.h_ / 2, 1.3), 0) * 9, "#8a5a30", 0.7)), D=4.6, plein=False); o.boite((1.5, 4.0, -0.25), (3.0, 4.4, 0.25), avec(uni("#26282b")), "agdh", D=4.4)
    # lanterne
    r = avec(peinture, "#8f3a28", 6027, 0.5, 0.15)
    with o.place(3.6, 0, 9.2, ry=20):
        o.cylindre((0, 0, 0), (0, 1, 0), [(1.25, 1.2), (1.35, 0)], 7, r, haut=r, D=4.6, plein=False); o.cylindre((0, 1.2, 0), (0, 1, 0), [(0.8, 2.2), (0.95, 0)], 7, lambda T: (T.fond("#c9c4a4"), T.c.__imul__((0.75 + 0.4 * lisse(0.6, 0.0, np.abs(T.s - T.w / 2)))[..., None]), T.mettre(np.abs(T.s) - 0.10, "#8f3a28", 1)), D=5); o.cylindre((0, 3.4, 0), (0, 1, 0), [(0.5, 1.0), (1.2, 0)], 7, r, haut=r, D=4.6, plein=False)
        def anse(T): vide(T); decoupe(T, uni("#8d9092"), ligne_souple(T, [(0.2, T.h_), (0.3, 1.2), (T.w / 2, 0.25), (T.w - 0.3, 1.2), (T.w - 0.2, T.h_)]) - 0.13)
        ajouree(o.plan([(-1.4, 5.6, 0), (1.4, 5.6, 0), (1.4, 1.2, 0), (-1.4, 1.2, 0)], anse, D=6, double=True, ao=0.1))
    def carte(T): papier(T, "#d6cfb2", 6029, 0.3); [T.mettre(np.abs(bruit3(T.P, 0.35, 6030, 2) - 0.32 - 0.07 * i) - 0.012, "#9a7a4a", 0.8) for i in range(6)]; T.mettre(bruit3(T.P, 0.35, 6030, 2) - 0.33, "#8fa56a", 0.6); T.mettre(ligne_souple(T, [(0, T.h_ * 0.3), (T.w * 0.4, T.h_ * 0.5), (T.w, T.h_ * 0.35)]) - 0.13, "#4f7f9f", 0.9); T.mettre(ligne_souple(T, [(T.w * 0.2, 0), (T.w * 0.5, T.h_ * 0.6), (T.w * 0.8, T.h_)]) - 0.10, "#a5382b", 0.9); [T.mettre(np.abs(T.s - T.w * q) - 0.05, "#8a8062", 0.6) for q in (0.25, 0.5, 0.75)]
    with o.place(12.0, 0.1, 9.0, ry=-24): o.plan([(-2.6, 0, -1.9), (2.6, 0, -1.9), (2.6, 0, 1.9), (-2.6, 0, 1.9)], carte, D=6, ao=0.4)


# ------------------------------------------------------------------------------------------------ sacoche de cuir
@meuble("t2_sacoche", (1, 1, 1), matiere="tissu")
def t2_sacoche(o):
    """Sacoche de cuir à rabat, papiers qui dépassent, bandoulière défaite, carnet et stylo."""
    C = "#7a4628"; c = avec(cuir, C, 21)
    def rab(T): cuir(T, "#6d3d22", 22); T.couture([(0.3, 0), (0.3, T.h_ - 0.35), (T.w - 0.3, T.h_ - 0.35), (T.w - 0.3, 0)], "#c99a66"); [(sangle_(T, np.maximum(np.abs(T.s - x) - 0.42, 0.3 - T.t)), boucle_(T, x, T.h_ - 0.75, 0.62, 0.42)) for x in (T.w * 0.25, T.w * 0.75)]
    with o.place(7.0, 0, 2.8, ry=5, rx=-9):
        o.coussin((-3.4, 0, -1.3), (3.4, 5.2, 1.4), c, 0.4, "agdr", D=4.4); o.plan([(-3.5, 5.24, 0.9), (3.5, 5.24, 0.9), (3.45, 1.7, 1.56), (-3.45, 1.7, 1.56)], rab, D=6); o.plan([(-3.5, 5.26, -1.0), (3.5, 5.26, -1.0), (3.5, 5.26, 0.95), (-3.5, 5.26, 0.95)], avec(cuir, "#6d3d22", 23), D=4.4)
        for x, a, g in ((-1.4, -7, 0), (0.9, 5, 2)):
            with o.place(x, 4.6, -0.95, rz=a): o.plan([(-1.4, 2.0, 0), (1.4, 2.0, 0), (1.4, 0, 0), (-1.4, 0, 0)], lambda T, g=g: feuille(T, g, 31 + g), D=5.4, double=True)
    def lani(T): vide(T); decoupe(T, avec(cuir, "#5a3219", 24), ligne_souple(T, [(0.6, 0.6), (2.6, 2.6), (1.4, 4.6), (4.2, 5.2), (6.4, 3.0), (5.0, 1.2)]) - 0.34); decoupe(T, avec(acier, "#b99a4e", 6041, "s", 0.5), np.abs(T.rect(4.4, 0.6, 5.6, 1.5, 0.1)) - 0.16)
    ajouree(o.plan([(7.0, 0.14, 2.6), (13.6, 0.14, 2.6), (13.6, 0.14, 8.0), (7.0, 0.14, 8.0)], lani, D=5, ao=0.2))
    with o.place(5.4, 0, 6.2, ry=-18): cahier(o, "#3f4a3c", 5, 2.8, 2.6)
    with o.place(8.6, 0.16, 6.8, ry=30): tube(o, (-1.0, 0, 0), (0.7, 0, 0), 0.16, avec(uni("#22364f")), 4, 5); tube(o, (0.7, 0, 0), (1.2, 0, 0), 0.12, avec(uni("#b99a4e")), 4, 5, "b")


# ------------------------------------------------------------------------------------------------ tondeuse
@meuble("t2_tondeuse", (1, 1, 1), matiere="metal")
def t2_tondeuse(o):
    """Tondeuse à essence, carter vert, moteur à ailettes, bac de ramassage encore plein."""
    v = avec(peinture, "#4a6b35", 6051, 0.55, 0.3); no = avec(plastique, "#232527", 6052, 0.25, 0.4); al = avec(acier, "#8d9396", 6053, "s", 0.45)
    def dessus(T): v(T); T.c = mel(T.c, hexa("#7d8a4a"), 0.5 * lisse(0.55, 0.7, bruit3(T.P, 0.8, 6054, 3)))
    with o.piece("carter"): o.coussin((1.2, 1.5, 2.0), (10.0, 3.7, 10.4), v, 0.9, "agdr", D=4, h=dessus)
    def flanc_r(T): caoutchouc(T, "#1f2123", 6055); q = T.disque(T.w / 2, T.h_ / 2, 0); T.mettre(q - T.w * 0.32, "#b9b4a4", 1, haut=0.12, rond=0.12); T.mettre(np.abs(q - T.w * 0.20) - 0.10, "#6d6a60", 0.8); T.mettre(q - 0.34, "#5d6163", 1, haut=0.12, rond=0.1)
    for x, r in ((2.2, 1.6), (9.2, 1.9)):
        for z, s in ((1.2, -1), (11.2, 1)): o.cylindre((x, r, z - 0.5), (0, 0, 1), [(r, 1.0), (r, 0)], 8, avec(caoutchouc, "#1f2123", 6055), cle="roue%d" % (r * 10), haut=flanc_r, bas=flanc_r, D=4.4, plein=False, avant=(0, -1, 0))
    def ailettes(T): al(T); k = np.abs((T.t / 0.5) % 1 - 0.5); T.c *= (0.55 + 0.9 * k)[..., None]; T.h += 0.2 * k
    def lanceur(T): no(T); q = T.disque(T.w / 2, T.h_ / 2, 0); a = np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2); T.mettre(np.maximum(np.maximum(0.5 - q, q - 1.4), np.abs(np.sin(a * 5)) - 0.45), "#0c0d0e", 1, haut=-0.1); T.mettre(q - 0.42, "#a5382b", 1, haut=0.12, rond=0.1); T.mettre(np.abs(q - 1.62) - 0.08, "#4a4d50", 0.8)
    o.cylindre((4.8, 3.6, 6.2), (0, 1, 0), [(2.1, 2.4), (2.1, 0)], 8, ailettes, D=4.4); o.cylindre((4.8, 6.0, 6.2), (0, 1, 0), [(1.7, 1.5), (2.0, 0.9), (2.0, 0)], 8, no, haut=lanceur, D=4.6, plein=False)
    o.boite((6.6, 3.6, 3.4), (8.8, 5.6, 6.0), avec(peinture, "#a5382b", 6057, 0.3, 0.2), "agdhr", D=4.4); o.cylindre((7.7, 5.6, 4.7), (0, 1, 0), [(0.55, 0.5), (0.55, 0)], 6, no, haut=no, D=4.4, plein=False); o.boite((3.6, 3.9, 8.2), (6.0, 5.1, 9.3), avec(fonte, "#5b4a3c", 6058, 0.6), "agdh", D=4.4)
    # bac de ramassage
    toile = lambda T: (tissu(T, "#2f3a2f", 6059, 0.05, 0.12, 0.3), T.mettre(np.minimum(T.t, T.h_ - T.t) - 0.25, "#17190f", 0.6)); herbe = lambda T: (T.fond("#66703a"), T.grain(0.35, 3.0, 6060, 3), T.h.__iadd__(0.6 * bruit3(T.P, 2.0, 6061, 3)), T.mettre(-T.rect(0.3, 0.3, T.w - 0.3, T.h_ - 0.3), "#1d1f1c", 1))
    o.gaine([[(9.6, 7.2, 3.0), (9.6, 7.2, 9.4), (13.4, 6.6, 9.4), (13.4, 6.6, 3.0)], [(9.8, 2.6, 3.6), (9.8, 2.6, 8.8), (12.6, 2.2, 8.8), (12.6, 2.2, 3.6)]], toile, D=4); o.plan([(9.6, 7.1, 3.0), (13.4, 6.5, 3.0), (13.4, 6.5, 9.4), (9.6, 7.1, 9.4)], herbe, D=4.4)
    for z in (2.4, 10.0): tube(o, (8.6, 3.2, z), (14.8, 14.2, z), 0.32, al, 5, 3.4, cle="bras")
    tube(o, (14.8, 14.2, 2.1), (14.8, 14.2, 10.3), 0.42, no, 6, 3.6, "ab"); tube(o, (12.4, 9.9, 2.4), (12.4, 9.9, 10.0), 0.22, al, 4, 3); fil(o, [(13.6, 12.4, 10.3), (11.0, 9.2, 10.7), (8.2, 5.6, 9.0)], 0.14, avec(uni("#17181a")), 3, 2.5)


# ------------------------------------------------------------------------------------------------ cuisinière à bois
@meuble("t2_cuisiniere_bois", (1, 1, 1), matiere="metal")
def t2_cuisiniere_bois(o):
    """Cuisinière à bois émaillée verte : foyer ouvert, thermomètre du four, tuyau, bouilloire, bûches au pied."""
    em = lambda T: (tole(T, "#6f9276", 6071, 0.5, "#5a3b28", 0.18, 0.3), setattr(T, "c", mel(T.c, hexa("#6d4a2e"), 0.65 * lisse(3.6, 0.2, T.P[..., 1]) * lisse(0.45, 0.62, bruit3(T.P, 0.9, 6072, 4))))); fe = avec(fonte, "#2a2b2c", 6073, 0.2); x0, x1, z0, z1, H = 0.9, 14.3, 0.6, 10.4, 13.0
    f = (em, {"D": 3.2}); o.boite((x0, 1.4, z0), (x1, H, z1), None, "", g=f, d=f, r=(em, {"D": 1.1}))
    for x in (x0 + 0.2, x1 - 1.4): o.boite((x, 0, z1 - 1.4), (x + 1.2, 1.4, z1 - 0.2), fe, "agd", D=3.6, cle="pied"); o.boite((x, 0, z0 + 0.4), (x + 1.2, 1.4, z0 + 1.4), fe, "gd", D=2.4, cle="piedr")
    def face(T):
        em(T); T.mettre(T.rect(0.2, 0.2, T.w - 0.2, 1.7, 0.1), "#b9bab4", 1, haut=0.06, rond=0.1, brillant=0.4); percer(T, T.rect(0.9, 2.6, 5.0, 7.2, 0.1)); T.mettre(np.abs(T.rect(0.9, 2.6, 5.0, 7.2, 0.1)) - 0.22, "#26282a", 1, haut=0.12, rond=0.1); rainure(T, T.rect(5.8, 2.5, T.w - 0.5, T.h_ - 0.9, 0.2), 0.16, 0.8); T.h += 0.1 * T.m(T.rect(5.8, 2.5, T.w - 0.5, T.h_ - 0.9, 0.2)); cadran(T, (5.8 + T.w - 0.5) / 2, 5.2, 1.25, 0.8, "#ddd6c0"); T.mettre(np.abs(T.disque((5.8 + T.w - 0.5) / 2, 5.2, 1.35)) - 0.14, "#b9a55e", 1, haut=0.12, rond=0.1)
        T.mettre(T.rect(0.9, 8.4, 5.0, T.h_ - 0.7, 0.1), "#2a2b2c", 1, haut=0.08, rond=0.1); T.mettre(T.rect(2.2, 9.3, 3.7, 9.7, 0.1), "#b9bab4", 1, haut=0.2, rond=0.1); [T.mettre(T.disque(1.6 + 0.9 * i, T.h_ - 1.4, 0.2), "#0c0d0e", 1) for i in range(4)]
    ajouree(o.plan([(x0, H, z1), (x1, H, z1), (x1, 1.4, z1), (x0, 1.4, z1)], face, D=4.8))
    fo = lambda T: (T.fond("#241d18"), T.grain(0.2, 2.4, 6075, 3), T.ombre_bord(0.3, 0.8)); cavite(o, x0 + 0.8, 5.7, 4.6, x0 + 5.1, 10.5, z1 - 0.02, fo, "rgdb", 2.6, 0.5)
    def braises(T): T.fond("#3a3431"); T.grain(0.4, 2.2, 6076, 3); T.mettre(0.42 - bruit3(T.P, 1.4, 6077, 3), "#8a3a1c", 0.7); T.mettre(bruit3(T.P, 1.1, 6078, 3) - 0.40, "#8d8780", 0.6)
    o.plan([(x0 + 0.9, 6.6, 5.0), (x0 + 5.0, 6.6, 5.0), (x0 + 5.0, 6.1, 10.2), (x0 + 0.9, 6.1, 10.2)], braises, D=4.6, ao=0.4)
    with o.place(x0 + 0.8, 0, z1 + 0.05, ry=-116): o.boite((0, 5.7, 0), (4.2, 10.4, 0.5), fe, "gdh", D=3.6, a=(lambda T: (em(T), T.mettre(np.abs(T.rect(0.4, 0.4, T.w - 0.4, T.h_ - 0.4, 0.1)) - 0.08, "#3f5a46", 0.8)), {"D": 4.4}), r=(lambda T: (fo(T), T.mettre(np.abs(T.rect(0.4, 0.4, T.w - 0.4, T.h_ - 0.4)) - 0.12, "#4a4640", 0.8)), {"D": 4}))
    tube(o, (x0 + 0.4, 11.4, z1 + 1.3), (x1 - 0.4, 11.4, z1 + 1.3), 0.26, avec(acier, "#b9bcb8", 6079, "s", 0.6), 5, 3.6, "ab"); [o.boite((x - 0.2, 11.2, z1), (x + 0.2, 11.6, z1 + 1.2), fe, "gdh", D=3.6, cle="patte") for x in (x0 + 1.0, x1 - 1.0)]
    # plaque, dosseret, tuyau
    def plaque_(T): T.fond("#2d2e2f"); T.grain(0.08, 4, 6081, 3); T.b += 0.25; [(T.mettre(np.abs(T.disque(x, y, r)) - 0.09, "#101112", 1, haut=-0.1), T.mettre(np.abs(T.disque(x, y, r * 0.55)) - 0.07, "#101112", 1)) for x, y, r in ((3.6, 4.6, 2.1), (9.0, 5.4, 1.8))]; T.c = mel(T.c, hexa("#6b4426"), 0.5 * lisse(0.55, 0.8, bruit3(T.P, 0.6, 6082, 3)))
    o.boite((x0 - 0.4, H, z0 - 0.1), (x1 + 0.4, H + 0.9, z1 + 0.5), fe, "agdr", D=4, h=(plaque_, {"D": 4.4})); o.boite((x0 - 0.2, H + 0.9, z0), (x1 + 0.2, 15.6, z0 + 0.5), em, "agdhr", D=3.4)
    N = 7; o.cylindre((11.9, H + 0.9, 3.0), (0, 1, 0), [(1.25, 2.1), (1.25, 0)], N, fe, haut=fe, D=3.8, plein=False); o.cylindre((11.9, H + 0.9, 3.0), (0, 1, 0), [(1.55, 0.4), (1.55, 0)], N, fe, D=3.8)
    with o.place(4.6, H + 0.9, 5.2, ry=-34): bouilloire_bleue(o)
    # bûches et tisonnier
    ec = lambda T: (bois(T, "#6b5a45", "#41352a", g=6085, sens="t" if T.h_ > T.w else "s", contraste=0.9, use=0), T.grain(0.2, 2.6, 6086, 3)); co = lambda T: (bois(T, "#b08f62", "#8a6a42", g=6087, contraste=0.3, use=0), [T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, r)) - 0.05, "#6b4c2c", 0.6) for r in (0.35, 0.7)], T.mettre(0.86 - T.disque(T.w / 2, T.h_ / 2, 0), "#41352a", 1))
    for x, y, z, a in ((10.6, 1.0, 12.4, 6), (10.4, 1.0, 14.3, -8), (10.7, 2.6, 13.3, 14)):
        with o.place(x, y, z, ry=a), o.piece("buche"): o.cylindre((-2.6, 0, 0), (1, 0, 0), [(1.0, 5.2), (1.0, 0)], 6, ec, haut=co, bas=co, D=4, plein=False)


def bouilloire_bleue(o):
    """Bouilloire émaillée bleue, écaillée."""
    a = lambda T: tole(T, "#4f7391", 6091, 0.6, "#26221f", 0.15, 0.35)
    with o.piece("bouilloire_b"):
        o.cylindre((0, 0, 0), (0, 1, 0), [(0.7, 2.0), (1.4, 1.5), (1.55, 0)], 7, a, haut=lambda T: (a(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.24), "#1d1e20", 1)), D=4.4, plein=False); o.barre((1.2, 0.7, 0), (2.4, 1.8, 0), 0.5, 0.5, a, "ahrd", D=4)
        def an(T): vide(T); decoupe(T, uni("#1d1e20"), ligne_souple(T, [(0.4, T.h_), (0.3, 0.7), (T.w / 2, 0.3), (T.w - 0.3, 0.7), (T.w - 0.4, T.h_)]) - 0.2)
        ajouree(o.plan([(-1.2, 3.2, 0), (1.2, 3.2, 0), (1.2, 1.5, 0), (-1.2, 1.5, 0)], an, D=6, double=True, ao=0.2))


# ------------------------------------------------------------------------------------------------ coffre de bout de lit
@ouvrable("t2_coffre_bois", (1, 1, 1), matiere="bois")
def t2_coffre_bois(o):
    """Coffre de bout de lit en chêne à panneaux, couvercle entrouvert sur des couvertures."""
    p = fil_bois("#7d5a38", "#4a3320", 6101, 0.7, 0.7); x0, x1, z0, z1, y0, y1 = 1.0, 15.0, 0.9, 9.0, 1.2, 7.0
    def losange(T, cx, cy, a, b): T.mettre(np.abs(np.abs(T.s - cx) / a + np.abs(T.t - cy) / b - 1) * min(a, b) - 0.10, "#2b1a0d", 0.7, haut=-0.12); T.mettre((np.abs(T.s - cx) / a + np.abs(T.t - cy) / b - 0.42) * min(a, b), "#94704a", 0.7, haut=0.12, rond=0.15)
    def av(T): p(T); [(moulure(T, x + 0.3, 1.0, x + T.w / 3 - 0.3, T.h_ - 0.9, bombe=0), losange(T, x + T.w / 6, T.h_ * 0.51, 1.35, 1.35)) for x in (0.2, T.w / 3, 2 * T.w / 3 - 0.2)]; T.mettre(T.rect(T.w / 2 - 0.75, 0.05, T.w / 2 + 0.75, 1.5, 0.1), "#4a4640", 1, haut=0.16, rond=0.1); T.mettre(np.minimum(T.disque(T.w / 2, 0.65, 0.2), T.rect(T.w / 2 - 0.08, 0.65, T.w / 2 + 0.08, 1.15)), "#0c0a08", 1)
    def cote(T): p(T); moulure(T, 0.7, 1.0, T.w - 0.7, T.h_ - 0.9, bombe=0)
    c = (cote, {"D": 3.8}); a_soi(o, o.boite((x0, y0, z0), (x1, y1, z1), None, "", a=(av, {"D": 5}), g=c, d=c, r=(p, {"D": 1.2}))["a"])
    for x in (x0 - 0.15, x1 - 1.15): o.boite((x, 0, z1 - 1.1), (x + 1.3, y0 + 0.4, z1 + 0.15), p, "agd", D=3.6, cle="pied"); o.boite((x, 0, z0), (x + 1.3, y0, z0 + 1.2), p, "gd", D=2.4, cle="piedr")
    with o.si_ferme(): o.plan([(x0 + 0.3, y1 - 0.3, z0 + 0.3), (x1 - 0.3, y1 - 0.3, z0 + 0.3), (x1 - 0.3, y1 - 0.3, z1 - 0.2), (x0 + 0.3, y1 - 0.3, z1 - 0.2)], lambda T: linge_vrac(T, 6103, ("#6b5a44", "#8a7f6a", "#7a3a32", "#4a5a46")), D=2.6)
    with o.si_ouvert(): caisse_vide(o, x0, x1, z0, z1, y0 + 0.5, y1, p, 0.4, 2.4, fond_fouille("#2a1d12", 6111, 2, "#8a7f6a"))
    with o.place(0, y1, z0 + o.ouv(0, 1.2), rx=o.ouv(-13, -58)):
        def cv(T): p(T); poussiere(T, 0.25, 6105); [T.mettre(np.abs(T.s - x) - 0.4, "#4a4640", 1, haut=0.12, rond=0.1) for x in (2.6, T.w - 2.6)]
        o.boite((x0 - 0.4, 0, -0.2), (x1 + 0.4, 0.95, z1 - z0 + 0.5), p, "agd", D=4, h=(cv, {"D": 3.8}), b=(assombri(p, 0.45), {"D": 1.6}), r=(p, {"D": 1.4}))
    def couv(T): plaid(T); T.ombre_bord(0.15, 0.3); T.mettre(T.h_ - T.t - 0.35, "#c9b98a", 0.0)
    with o.si_ferme(): bande(o, [(6.0, 7.3, 6.6), (6.0, 7.75, 9.35), (5.8, 3.0, 9.7)], 4.6, couv, 4.6)
    def lai(T): tissu(T, "#c9bf9c", 6107, 0.02, 0.05, 0); u = np.abs(((T.s + (T.t % 1.0 - 0.5) * 0.7 * np.sign((T.t // 1.0) % 2 - 0.5)) / 0.8) % 1 - 0.5); T.c *= (0.76 + 0.5 * u)[..., None]
    with o.si_ferme(): bande(o, [(11.0, 7.4, 6.8), (11.0, 7.7, 9.35), (11.1, 5.0, 9.65)], 2.8, lai, 4.6)


# ------------------------------------------------------------------------------------------------ matériel de pêche
@meuble("t2_caisse_peche", (1, 1, 1), matiere="tissu")
def t2_caisse_peche(o):
    """Boîte de pêche ouverte sur ses casiers de leurres, cannes et épuisette contre le mur, flotteurs au sol."""
    v = avec(plastique, "#3f5f42", 6121, 0.3, 0.5); x0, x1, z0, z1 = 0.9, 9.3, 4.4, 9.4; no = avec(uni("#1d1f21"))
    o.boite((x0, 0, z0), (x1, 3.0, z1), v, "agdr", D=4, a=(lambda T: (v(T), T.mettre(np.abs(T.t - 0.5) - 0.12, "#22331f", 0.8), [T.mettre(T.rect(x - 0.7, 0.2, x + 0.7, 1.5, 0.1), "#8d9294", 1, haut=0.2, rond=0.1) for x in (1.8, T.w - 1.8)]), {"D": 4.6}))
    def leurres(T, g=1):
        T.fond("#22331f"); r = np.random.default_rng(g); n = max(2, round(T.w / 1.4)); m = max(1, round(T.h_ / 1.5)); C = ("#a5382b", "#c9992c", "#d9d4c4", "#3f7f9a", "#7a9a3a", "#b5622b")
        for i in range(n):
            for j in range(m):
                x, y = (i + 0.5) * T.w / n, (j + 0.5) * T.h_ / m; T.mettre(T.rect(x - T.w / n / 2 + 0.1, y - T.h_ / m / 2 + 0.1, x + T.w / n / 2 - 0.1, y + T.h_ / m / 2 - 0.1), "#4a5f45", 1, haut=-0.15)
                if r.random() < 0.8: a = r.uniform(-0.9, 0.9); e, f = 0.42 * math.cos(a), 0.42 * math.sin(a); d = T.trait(x - e, y - f, x + e, y + f, 0.36); T.mettre(d, C[int(r.integers(6))], 1, haut=0.25, rond=0.15); T.mettre(T.disque(x + e, y + f, 0.09), "#101214", 1)
    o.plan([(x0 + 0.3, 2.3, z0 + 0.3), (x1 - 0.3, 2.3, z0 + 0.3), (x1 - 0.3, 2.3, z1 - 0.3), (x0 + 0.3, 2.3, z1 - 0.3)], lambda T: leurres(T, 3), D=4.6, ao=0.5); bord_ouvert(o, x0, x1, z0, z1, 3.0, v, 0.35, 4)
    for dx, y, s in ((x0 - 0.9, 3.9, 0), (x1 + 0.9 - 4.2, 3.9, 1)): o.boite((dx, y, z0 + 0.3), (dx + 4.2, y + 0.9, z1 - 0.3), v, "agdr", D=4, h=(lambda T, s=s: (leurres(T, 5 + s), T.mettre(-T.rect(0.18, 0.18, T.w - 0.18, T.h_ - 0.18), "#3f5f42", 1, haut=0.15)), {"D": 5}), b=(assombri(v, 0.5), {"D": 1.4}))
    for x, u in ((x0 + 0.6, x0 - 0.2), (x1 - 0.6, x1 + 0.2)): o.barre((x, 3.0, z1 - 0.35), (u, 4.0, z1 - 0.35), 0.14, 0.4, avec(uni("#8d9294")), "ar", D=3)
    # cannes, moulinet, épuisette
    C1, C2 = avec(plastique, "#5b2a24", 6125, 0.4), avec(plastique, "#26282b", 6126, 0.4); li = avec(bois, "#b98f5e", "#94693a", g=6127, contraste=0.3)
    for (a, b, c) in (((10.4, 0.1, 5.4), (11.0, 19.2, 0.5), C1), ((11.4, 0.1, 4.6), (12.6, 18.2, 0.5), C2)):
        a_, b_ = np.array(a), np.array(b); m = a_ + (b_ - a_) * 0.24; tube(o, a, tuple(m), 0.30, li, 5, 3.6, "a"); tube(o, tuple(m), b, 0.16, c, 3, 2.6)
    m = np.array((10.4, 0.1, 5.4)) + (np.array((11.0, 19.2, 0.5)) - np.array((10.4, 0.1, 5.4))) * 0.29
    with o.place(m[0], m[1], m[2] + 0.4): o.cylindre((-0.5, 0, 0.5), (1, 0, 0), [(0.8, 1.0), (0.8, 0)], 6, avec(acier, "#8d9294", 6129, "s", 0.5), haut=C2, bas=C2, D=4.4, plein=False)
    def filet(T): vide(T); cx, cy = T.w / 2, T.w / 2 + 0.1; q = T.disque(cx, cy, 0); R = T.w / 2 - 0.35; k = (np.minimum(np.abs(((T.s + T.t) / 0.8) % 1 - 0.5), np.abs(((T.s - T.t) / 0.8) % 1 - 0.5)) < 0.13) & (q < R); T.c = np.where(k[..., None], hexa("#6d7d5a"), T.c); T.a = np.where(k, 1.0, T.a); decoupe(T, avec(acier, "#9da2a4", 6131, "s", 0.4), np.abs(q - R) - 0.24)
    with o.place(14.0, 13.6, 0.9, rx=-3): ajouree(o.plan([(-1.9, 3.8, 0), (1.9, 3.8, 0), (1.9, -0.3, 0), (-1.9, -0.3, 0)], filet, D=5, double=True, ao=0.2))
    tube(o, (13.2, 0.1, 4.0), (14.0, 13.6, 0.95), 0.26, avec(acier, "#9da2a4", 6131, "s", 0.4), 5, 3, "a")
    def sol(T):
        vide(T); decoupe(T, uni("#d9d4c4"), ligne_souple(T, [(0.3, 2.6), (2.0, 1.4), (3.4, 2.8), (5.6, 1.2), (7.0, 2.2)]) - 0.07)
        for x, y, c in ((2.0, 1.4, "#a5382b"), (5.6, 1.2, "#c9992c")): decoupe(T, uni("#e2ddcd"), T.disque(x, y, 0.55)); decoupe(T, uni(c), np.maximum(T.disque(x, y, 0.55), T.t - y)); decoupe(T, uni("#26282b"), T.trait(x, y - 0.5, x, y - 1.1, 0.16))
        decoupe(T, uni("#8d9294"), np.maximum(np.abs(T.disque(7.2, 2.6, 0.4)) - 0.1, 7.0 - T.s))
    ajouree(o.plan([(2.4, 0.12, 10.2), (10.4, 0.12, 10.2), (10.4, 0.12, 13.6), (2.4, 0.12, 13.6)], sol, D=6, ao=0.2))


# ------------------------------------------------------------------------------------------------ clapier
@meuble("t2_clapier", (2, 1, 1), matiere="bois")
def t2_clapier(o):
    """Clapier sur pieds, deux cases grillagées, une porte ouverte, paille et toit de feutre."""
    p = fil_bois("#7d6446", "#4f3e2a", 6141, 0.6, 0.7, 0.2); x0, x1, z0, z1, y0, y1 = 0.8, 19.6, 0.8, 10.4, 5.0, 14.0; m = 10.2
    pl = lambda T: (bois(T, "#7d6446", "#4f3e2a", g=6143, sens="t", planches=2.0, contraste=0.8, use=0.4), T.crasse(0.25, 6144, 0.4, 0.7, (0.2, 0.16, 0.1)))
    c = (pl, {"D": 3.4}); o.boite((x0, y0, z0), (x1, y1, z1), None, "", g=c, d=c, r=(pl, {"D": 1.2}), b=(assombri(p, 0.45), {"D": 1}))
    for x in (x0, x1 - 1.2): o.boite((x, 0, z1 - 1.2), (x + 1.2, y0, z1), p, "agdr", D=3.4, cle="pied"); o.boite((x, 0, z0), (x + 1.2, y0, z0 + 1.2), p, "agd", D=2.4, cle="piedr")
    def face(T): p(T); percer(T, T.rect(1.0, 0.9, m - x0 - 0.5, T.h_ - 1.0)); percer(T, T.rect(m - x0 + 0.5, 0.9, T.w - 1.0, T.h_ - 1.0)); [T.mettre(np.abs(T.rect(a, 0.9, b, T.h_ - 1.0)) - 0.08, "#22180e", 0.8) for a, b in ((1.0, m - x0 - 0.5), (m - x0 + 0.5, T.w - 1.0))]
    ajouree(o.plan([(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], face, D=4))
    n = lambda T: (bois(T, "#5b4630", "#3a2c1c", g=6145, sens="t", planches=2.0, contraste=0.6, use=0), T.ombre_bord(0.35, 1.4)); cavite(o, x0 + 0.5, y0 + 0.5, 2.6, m - 0.2, y1 - 0.4, z1 - 0.03, n, "rgd", 2, 0.6); cavite(o, m + 0.2, y0 + 0.5, 2.6, x1 - 0.5, y1 - 0.4, z1 - 0.03, n, "rgd", 2, 0.6)
    def paille(T): T.fond("#a58d52"); T.c *= (0.55 + 0.75 * bruit3(P3(T.s * 0.7 + T.t * 0.5, T.t * 3.2 - T.s * 1.7, 1.0), 1, 6147, 3))[..., None]; T.h += 0.5 * bruit3(T.P, 2.0, 6148, 3); T.ombre_bord(0.3, 0.9)
    o.plan([(x0 + 0.5, y0 + 1.3, 2.7), (x1 - 0.5, y0 + 1.3, 2.7), (x1 - 0.5, y0 + 0.7, z1 - 0.2), (x0 + 0.5, y0 + 0.7, z1 - 0.2)], paille, D=3.4, ao=0.4)
    with o.place(5.0, y0 + 0.9, 7.0): o.cylindre((0, 0, 0), (0, 1, 0), [(1.5, 1.0), (1.2, 0)], 7, avec(faience, "#a5704a", 6149, 0.2), haut=lambda T: (faience(T, "#a5704a", 6149, 0.2), T.mettre(T.disque(T.w / 2, T.h_ / 2, 1.2), "#6d5a34", 1), T.grain(0.2, 3, 6150)), D=4, plein=False)
    def grille(T): vide(T); decoupe(T, avec(uni("#8a8d88")), np.minimum(np.abs((T.s / 0.85) % 1 - 0.5) * 0.85, np.abs((T.t / 0.85) % 1 - 0.5) * 0.85) - 0.09); decoupe(T, p, -T.rect(0.75, 0.75, T.w - 0.75, T.h_ - 0.75))
    l = m - x0 - 1.0; h = y1 - y0 - 1.4
    ajouree(o.plan([(x0 + 0.75, y1 - 0.7, z1 + 0.1), (x0 + 0.75 + l, y1 - 0.7, z1 + 0.1), (x0 + 0.75 + l, y0 + 0.7, z1 + 0.1), (x0 + 0.75, y0 + 0.7, z1 + 0.1)], grille, "porte", 4.4, ao=0.2))
    with o.place(m + 0.3, 0, z1 + 0.15, ry=-42): f = ajouree(o.plan([(0, y1 - 0.7, 0), (l, y1 - 0.7, 0), (l, y0 + 0.7, 0), (0, y0 + 0.7, 0)], grille, "porte", 4.4, double=True, ao=0.2))
    o.boite((x0 + l + 0.1, 9.0, z1 + 0.1), (x0 + l + 1.3, 9.6, z1 + 0.6), p, "agdh", D=4)
    def feutre(T): T.fond("#33363a"); T.grain(0.16, 4, 6153, 3); T.crasse(0.3, 6154, 0.4, 0.5, (0.32, 0.30, 0.22)); [T.mettre(np.abs(T.s - q) - 0.06, "#1a1c1e", 0.8) for q in (T.w * 0.33, T.w * 0.66)]; T.mettre(bruit3(T.P, 0.5, 6155, 3) - 0.30, "#5f6b46", 0.6)
    q = np.array([(0.2, 16.0, 0.2), (20.2, 16.0, 0.2), (20.2, 14.1, 11.6), (0.2, 14.1, 11.6)]); o.plan(q, feutre, D=3.6); o.plan([(0.2, 14.1, 11.6), (20.2, 14.1, 11.6), (20.2, 13.4, 11.5), (0.2, 13.4, 11.5)], p, D=3.6)
    o.plan([(x0, y1 + 1.75, z0), (x0, y1 + 0.2, z1), (x0, y1, z1), (x0, y1, z0)], pl, "pignon", 3); o.plan([(x1, y1 + 0.2, z1), (x1, y1 + 1.75, z0), (x1, y1, z0), (x1, y1, z1)], pl, "pignon2", 3)
    for x, s in ((0.2, 0), (20.2, 1)): f = o.plan([(x, 16.0, 0.2), (x, 14.1, 11.6), (x, 13.4, 11.5), (x, 15.3, 0.2)] if not s else [(x, 14.1, 11.6), (x, 16.0, 0.2), (x, 15.3, 0.2), (x, 13.4, 11.5)], p, "rive%d" % s, 3.4)
    ajouree(o.plan([(11.6, 0.1, 9.4), (18.6, 0.1, 9.4), (18.6, 0.1, 15.0), (11.6, 0.1, 15.0)], lambda T: brins_paille(T), D=4.4, ao=0.3))


def brins_paille(T, n=26, g=5):
    vide(T); r = np.random.default_rng(g)
    for k in range(n): x, y, a, l = r.uniform(0.6, T.w - 0.6), r.uniform(0.5, T.h_ - 0.5), r.uniform(0, 3.1), r.uniform(0.4, 1.1); decoupe(T, uni(("#b89c5c", "#a08546", "#c9b070")[k % 3]), T.trait(x - l * math.cos(a), y - l * math.sin(a), x + l * math.cos(a), y + l * math.sin(a), 0.16))


# ------------------------------------------------------------------------------------------------ bidons à lait
def bidon_lait(o, couvercle=True, n=8, garder=None):
    """Bidon à lait d'aluminium cabossé : corps, épaule, col, couvercle ; anses sur les côtés."""
    al = lambda T: (fonte(T, "#a3a8a8", 6171, 0.12), T.crasse(0.25, 6172, 0.7, 0.7, (0.26, 0.23, 0.17)), [T.mettre(np.abs(T.t - y) - 0.16, "#8a9090", 0.8, haut=0.2, rond=0.12) for y in ((0.5, T.h_ - 0.7) if T.h_ > 4 else ())])
    with o.piece("bidonlait%d" % couvercle):
        o.cylindre((0, 0, 0), (0, 1, 0), [(1.55, 9.0), (1.55, 7.9), (2.55, 6.4), (2.55, 0)], n, al, D=4, garder=garder)
        if couvercle: o.cylindre((0, 9.0, 0), (0, 1, 0), [(1.75, 0.8), (1.8, 0)], n, al, haut=lambda T: (al(T), T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 1.1)) - 0.1, "#7d8383", 0.8), T.mettre(T.rect(T.w / 2 - 0.7, T.h_ / 2 - 0.2, T.w / 2 + 0.7, T.h_ / 2 + 0.2, 0.1), "#c3c7c6", 1, haut=0.3, rond=0.1)), D=4, plein=False)
        else: o._bout_plat((0, 8.6, 0), (0, 1, 0), 1.5, n, lambda T: (T.fond("#1d1c19"), T.mettre(0.9 - T.disque(T.w / 2, T.h_ / 2, 0), "#8a9090", 1)), "trou", 4)
        def anse(T): vide(T); decoupe(T, al, np.abs(T.rect(-0.6, 0.3, T.w - 0.3, T.h_ - 0.3, 0.4)) - 0.2)
        for s in (-1, 1): ajouree(o.plan([(s * 1.9, 8.6, 0), (s * 3.1, 8.6, 0), (s * 3.1, 6.4, 0), (s * 1.9, 6.4, 0)] if s > 0 else [(-1.9, 8.6, 0), (-3.1, 8.6, 0), (-3.1, 6.4, 0), (-1.9, 6.4, 0)], anse, "anse", 5, double=True, ao=0.2))


@meuble("t2_bidons_lait", (1, 1, 1), matiere="metal")
def t2_bidons_lait(o):
    """Bidons à lait : deux debout, un couché qui a perdu son couvercle, lait caillé au sol."""
    with o.place(4.2, 0, 3.4, ry=8): bidon_lait(o, True, 8, lambda k: k != 4)
    with o.place(10.2, 0, 3.2, ry=-14): bidon_lait(o, True, 8, lambda k: k != 4)
    with o.place(4.0, 0, 9.4, ry=-10, rz=-90, sol=0): bidon_lait(o, False, 8)
    al = lambda T: (fonte(T, "#a3a8a8", 6171, 0.12), T.crasse(0.25, 6172, 0.7, 0.7, (0.26, 0.23, 0.17)), T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, T.w * 0.36)) - 0.14, "#7d8383", 0.8, haut=0.15, rond=0.1))
    with o.place(4.0, 2.55, 9.4, ry=-10, rz=-90): o._bout_plat((0, 0, 0), (0, -1, 0), 2.55, 8, al, "cul", 4)
    ajouree(o.plan([(9.2, 0.1, 9.4), (15.0, 0.1, 9.4), (15.0, 0.1, 13.6), (9.2, 0.1, 13.6)], lambda T: flaque(T, "#cfcab6", 6175, 0.10, 0.60), D=3.6))
    with o.place(13.4, 0, 8.4, ry=20): o.cylindre((0, 0, 0), (0, 1, 0), [(1.75, 0.7), (1.8, 0)], 8, al, haut=al, D=4, plein=False)
    ajouree(o.plan([(1.4, 0.12, 11.4), (8.4, 0.12, 11.4), (8.4, 0.12, 14.0), (1.4, 0.12, 14.0)], lambda T: brins_paille(T, 16, 8), D=4.4, ao=0.3))
