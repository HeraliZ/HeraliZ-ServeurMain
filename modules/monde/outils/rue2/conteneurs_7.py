"""Conteneurs de butin refaits, T2 : ferme, réserve, sport, rangement (voir conteneurs.py : même repère, mêmes règles)."""
import importlib.util as _iu
import sys as _sys
from pathlib import Path as _Path

if "rue2_conteneurs_6" not in _sys.modules: _d = _iu.spec_from_file_location("rue2_conteneurs_6", _Path(__file__).resolve().parent / "conteneurs_6.py"); _m = _iu.module_from_spec(_d); _sys.modules["rue2_conteneurs_6"] = _m; _d.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_sys.modules["rue2_conteneurs_6"]).items() if not k.startswith("_")})
CAGEOT = ("#a08259", "#6f5535")


def cageot(o, w, h, p, nom, dedans, texte="", lattes=3, creux=0.7):
    """Caisse de lattes clouées, remplie ; centre au sol. dedans : peintre du contenu vu de dessus et entre les lattes."""
    b = lambda T: (bois(T, *CAGEOT, g=6201, contraste=0.8, use=0.4), T.crasse(0.22, 6202, 0.5, 0.7, (0.22, 0.17, 0.1)))
    def paroi(T):
        dedans(T); T.c *= 0.5; L = Copie(T); b(L); e = T.h_ / lattes; y = np.abs((T.t / e) % 1 - 0.5) * e; m = min(0.75, T.w * 0.14); po = np.minimum(T.s, T.w - T.s) - m; d = np.minimum(y - e * 0.36, 9 + 0 * y); k = T.m(d); T.c = mel(T.c, L.c * (0.94 + 0.10 * ((T.t // e) % 2))[..., None], k); T.h = np.where((d < 0) | (po < 0), 0.0, T.h) + 0.25 * lisse(0, 0.12, -d); T.mettre(np.abs(d) - 0.05, "#1d140a", 0.6); LP = Copie(T); bois(LP, "#8a6d47", "#5b442a", g=6203, sens="t", contraste=0.8, use=0.3); k = T.m(po); T.c = mel(T.c, LP.c, k); T.h += 0.12 * k; T.mettre(np.abs(po) - 0.05, "#1d140a", 0.5)
        for x in (m * 0.5, T.w - m * 0.5): [T.mettre(T.disque(x, e * (i + 0.5), 0.13), "#3a2f22", 0.9) for i in range(lattes)]
        if texte and T.w > 5 and abs(T.n[2]) > 0.7: x, y = T.w / 2, e * 1.42; T.mettre(T.rect(x - 1.7, y - 1.05, x + 1.7, y + 1.05, 0.08), "#ddd5bd", 1, haut=0.05); T.mettre(np.abs(T.rect(x - 1.5, y - 0.85, x + 1.5, y + 0.85, 0.08)) - 0.07, "#4a6b3a", 0.9); T.mettre(np.minimum(T.disque(x - 0.22, y + 0.15, 0.46), T.disque(x + 0.22, y + 0.15, 0.46)), "#9a3428", 1); T.mettre(T.trait(x, y - 0.2, x + 0.32, y - 0.6, 0.2), "#4a6b3a", 1)
    def haut(T): dedans(T); T.ombre_bord(0.35, 0.8)
    with o.piece("cageot" + nom): f = (paroi, {"D": 4.4}); o.boite((-w / 2, 0, -p / 2), (w / 2, h, p / 2), None, "", a=f, g=f, d=f, r=(paroi, {"D": 1.6})); dedans_boite(o, -w / 2 + 0.4, h - creux, -p / 2 + 0.4, w / 2 - 0.4, h, p / 2 - 0.4, assombri(b, 0.7), 2, "agdr"); o.plan([(-w / 2 + 0.4, h - creux, -p / 2 + 0.4), (w / 2 - 0.4, h - creux, -p / 2 + 0.4), (w / 2 - 0.4, h - creux, p / 2 - 0.4), (-w / 2 + 0.4, h - creux, p / 2 - 0.4)], haut, D=4.4, ao=0.5); bord_ouvert(o, -w / 2, w / 2, -p / 2, p / 2, h, b, 0.42, 4)


# ------------------------------------------------------------------------------------------------ caisse de ferme bâchée
@meuble("t2_caisse_ferme", (1, 1, 1), matiere="bois")
def t2_caisse_ferme(o):
    """Grande caisse de ferme à demi bâchée, pommes de terre et carottes, quelques-unes au sol."""
    def legumes(T):
        fruits(T, PATATE, 0.95, 21, fond_="#2b2015"); r = np.random.default_rng(6)
        for k in range(5): x, y, a = r.uniform(1.4, max(1.5, T.w * 0.7)), r.uniform(0.8, T.h_ - 0.8), r.uniform(-0.6, 0.6); e, f = math.cos(a) * 1.3, math.sin(a) * 1.3; d = T.trait(x - e, y - f, x + e, y + f, 0.62); T.c *= (1 - 0.4 * np.exp(-np.maximum(d, 0) / 0.2) * (d > 0))[..., None]; T.mettre(d, "#b8622a", 1, haut=0.3, rond=0.25); T.mettre(T.trait(x - e, y - f, x - e * 1.8, y - f * 1.8, 0.4), "#5a7a34", 1, haut=0.2)
    with o.place(8.0, 0, 4.3, ry=2): cageot(o, 9.8, 7.8, 7.4, "ferme", legumes, "", 4, 0.8)
    v = lambda T: (toile_jute(T, "#5d6448", 6211), T.crasse(0.25, 6212, 0.5, 0.6, (0.22, 0.2, 0.13)), T.ombre_bord(0.14, 0.4), T.mettre(np.abs(T.rect(0.4, 0.4, T.w - 0.4, T.h_ - 0.4)) - 0.07, "#3c4230", 0.6))
    def ourlet(T): v(T); T.a = np.where(T.t > T.h_ - 0.25 - 0.8 * bruit3(P3(T.s * 0.8, 0 * T.s, 2.0), 1, 6213, 2), 0.0, T.a); [T.mettre(np.abs(T.disque(T.w * q, T.h_ * 0.62, 0.26)) - 0.12, "#a48c4e", 1, haut=0.12, rond=0.08) for q in (0.2, 0.55, 0.9)]
    X0, X1, y, Z0, Z1 = 7.6, 13.15, 8.15, 0.35, 8.3; o.plan([(X0, y - 0.25, Z0), (X1, y, Z0), (X1, y, Z1), (X0 + 0.6, y - 0.25, Z1)], v, D=4); ajouree(o.plan([(X0 + 0.6, y - 0.25, Z1), (X1, y, Z1), (X1 + 0.3, 2.2, Z1 + 0.35), (X0 + 0.9, 3.0, Z1 + 0.35)], ourlet, D=4.4)); ajouree(o.plan([(X1, y, Z1), (X1, y, Z0), (X1 + 0.3, 2.0, Z0), (X1 + 0.3, 2.2, Z1 + 0.35)], ourlet, D=4))
    for x, z, a, g in ((4.0, 9.4, 20, 0), (7.4, 9.8, 70, 1)):
        with o.place(x, 0, z, ry=a, rz=78, sol=0): boule(o, 0.85, lambda T: (T.fond("#a5885a"), T.grain(0.14, 2.4, 6215, 3), T.crasse(0.3, 6216)), "patate", 5, True)
    with o.place(10.6, 0.42, 9.9, ry=-8): tube(o, (1.1, 0, 0), (-1.6, 0, 0), 0.42, lambda T: (T.fond("#b8622a"), T.mettre(np.abs((T.t * 1.7) % 1 - 0.5) - 0.06, "#8a451c", 0.5)), 5, 4.4, "a", r1=0.14)
    def fanes(T): vide(T); r = np.random.default_rng(2); [decoupe(T, uni(("#5a7a34", "#6d8a42")[k % 2]), ligne_souple(T, [(0.1, T.h_ / 2), (T.w * 0.5, T.h_ / 2 + r.uniform(-0.6, 0.6)), (T.w - 0.2, T.h_ / 2 + r.uniform(-1.0, 1.0))]) - 0.13) for k in range(6)]
    with o.place(10.6, 0.3, 9.9, ry=-8): ajouree(o.plan([(1.0, 0, -1.0), (2.9, 0, -1.0), (2.9, 0, 1.0), (1.0, 0, 1.0)], fanes, D=5.4, double=True, ao=0.2))


# ------------------------------------------------------------------------------------------------ boîtes à chaussures
def semelle_picto(T, cx, cy, e, coul):
    """Petite chaussure de profil."""
    T.mettre(np.minimum(T.poly([(cx + a * e, cy + b * e) for a, b in ((-1.2, 0.42), (-1.28, -0.30), (-1.05, -0.62), (-0.42, -0.62), (-0.18, -0.24), (0.45, -0.04), (1.12, 0.10), (1.34, 0.42))]), T.rect(cx - 1.25 * e, cy + 0.56 * e, cx + 1.38 * e, cy + 0.80 * e)), coul, 0.95)


def boite_chaussures(o, v=0, ouverte=False):
    """Boîte à chaussures, couvercle marqué ; centre au sol (6,2 x 2 x 4,2)."""
    C = (("#8a3a30", "#e2dccb"), ("#a08a62", "#3a2a1c"), ("#8d989c", "#2b3036"), ("#34597f", "#e2dccb"), ("#4a5f46", "#e2dccb"))[v % 5]; w, h, p = 3.1, 2.0, 2.1
    def cote(T): carton(T, C[0], 6221 + v, 0.10); T.mettre(np.abs(T.t - 0.62) - 0.06, "#1a1613", 0.7, haut=-0.1); T.ombre_bord(0.12, 0.3)
    def av(T): cote(T); T.mettre(T.rect(0.6, 0.80, 3.4, 1.85, 0.05), "#e6e0cf", 1); semelle_picto(T, 1.5, 1.28, 0.52, "#24262a"); lignes(T, 2.35, 0.95, 3.3, 1.75, 0.36, "#4a4e58", 0.8, v, 0.13, 0)
    def de(T): carton(T, C[0], 6221 + v, 0.10); semelle_picto(T, T.w / 2, T.h_ / 2, 1.3, C[1]); T.ombre_bord(0.14, 0.4); poussiere(T, 0.12, 6225)
    c = (cote, {"D": 4.4})
    with o.piece("bchauss%d%d" % (v % 5, ouverte)):
        if not ouverte: o.boite((-w, 0, -p), (w, h, p), None, "", a=(av, {"D": 5.4}), g=c, d=c, h=(de, {"D": 4.4}))
        else: o.boite((-w, 0, -p), (w, h, p), None, "", a=(av, {"D": 5.4}), g=c, d=c, r=c); dedans_boite(o, -w + 0.15, 0.5, -p + 0.15, w - 0.15, h, p - 0.15, avec(carton, "#b9a987", 6227, 0.1), 2); o.plan([(-w + 0.15, 0.6, -p + 0.15), (w - 0.15, 0.6, -p + 0.15), (w - 0.15, 0.6, p - 0.15), (-w + 0.15, 0.6, p - 0.15)], lambda T: (papier(T, "#d9d4c6", 6228, 0.1), T.h.__iadd__(0.9 * bruit3(T.P, 1.0, 6229, 3)), T.ombre_bord(0.25, 0.5)), D=4, ao=0.4)


@meuble("t2_boites_chaussures", (1, 1, 1), matiere="carton")
def t2_boites_chaussures(o):
    """Boîtes à chaussures empilées de travers, une ouverte devant avec sa paire, couvercle à côté."""
    for i, (v, dx, a) in enumerate(((0, 0, 2), (3, 0.3, -5), (2, -0.2, 3), (1, 0.2, -3), (0, 0.1, 7))):
        with o.place(4.5 + dx, 2.0 * i, 2.7, ry=a): boite_chaussures(o, v)
    for i, (v, dx, a) in enumerate(((2, 0, -3), (4, 0.2, 4), (1, -0.2, -6), (3, 0, 9))):
        with o.place(11.3 + dx, 2.0 * i, 2.7, ry=a): boite_chaussures(o, v)
    with o.place(11.0, 0, 7.8, ry=-7): boite_chaussures(o, 3, True)
    for dx, a in ((-1.2, 82), (1.0, 96)):
        with o.place(11.0 + dx, 0.65, 7.8 + 0.1 * dx, ry=a): soulier(o, "#5b3b28", 0, 1, "#d8d3c4")
    def cv(T): carton(T, "#34597f", 6224, 0.10); semelle_picto(T, T.w / 2, T.h_ / 2, 1.3, "#e2dccb"); T.ombre_bord(0.14, 0.4)
    with o.place(4.4, 0, 8.6, ry=16): o.boite((-3.2, 0, -2.2), (3.2, 0.65, 2.2), avec(carton, "#34597f", 6224, 0.1), "agd", D=4.4, h=(cv, {"D": 4.4}))


# ------------------------------------------------------------------------------------------------ panier d'osier
def osier(T, coul="#a5814f", g=6241):
    """Vannerie : brins croisés, bordure tressée."""
    y = T.t / 0.62; j = np.floor(y); x = T.s / 1.3 + 0.5 * (j % 2); T.fond(coul); T.c *= (0.72 + 0.36 * np.abs(np.sin(math.pi * x)) * np.sin(math.pi * (y % 1)))[..., None]; T.h += 0.10 * np.abs(np.sin(math.pi * x)); T.c *= (0.86 + 0.26 * bruit3(T.P, 1.2, g, 3))[..., None]; T.crasse(0.2, g + 1, 0.6, 0.6, (0.2, 0.15, 0.08))
    if T.h_ > 2: u = np.abs(((T.s + T.t * 1.5) / 0.9) % 1 - 0.5); k = T.t < 0.75; T.c = np.where(k[..., None], hexa("#8a6a3c") * (0.7 + 0.8 * u)[..., None], T.c); T.h = np.where(k, 0.3 + 0.2 * u, T.h)


@meuble("t2_panier", (1, 1, 1), matiere="tissu")
def t2_panier(o):
    """Panier d'osier couvert d'un torchon à carreaux, pain et bouteille qui dépassent."""
    N = 10; cx, cz = 8.3, 4.5; A_ = [ovale(cx, y, cz, a, b, N, 0.5, 0.25) for y, a, b in ((4.8, 4.5, 2.8), (2.6, 4.4, 2.7), (0.02, 3.5, 2.1))]; o.gaine(A_, osier, D=4.4, sauf=(6,))
    def ca(T): tissu(T, "#d8d2c0", 6245, 0.02, 0.06, 0); [T.mettre(np.abs((q / 1.5) % 1 - 0.5) * 1.5 - 0.36, "#8f3a30", 0.52) for q in (T.P[..., 0] + 0.2 * T.P[..., 2], T.P[..., 2] - 0.2 * T.P[..., 0])]; T.h += 0.35 * bruit3(T.P, 0.7, 6246, 3); T.c *= (0.86 + 0.28 * bruit3(T.P, 0.7, 6246, 3))[..., None]
    B_ = [ovale(cx, 5.9, cz, 2.0, 1.2, N, 0.5, 0.2), ovale(cx, 4.7, cz, 4.4, 2.7, N, 0.5, 0.25)]; o.gaine(B_, ca, D=4.4, ao=0.4); o.bouchon(B_[0][::-1], ca, D=4.4, ao=0.4); o.plan([(6.4, 4.85, cz + 2.72), (10.4, 4.85, cz + 2.72), (10.0, 2.6, cz + 2.95), (7.0, 2.2, cz + 2.95)], ca, D=4.8)
    with o.place(10.2, 4.0, 4.0, rz=-34, rx=-8, ry=10): o.cylindre((0, 0, 0), (0, 1, 0), [(0.35, 4.4), (0.75, 3.6), (0.75, 0)], 6, lambda T: (T.fond("#b07a3c"), T.c.__imul__((0.8 + 0.35 * bruit3(T.P, 0.8, 5551, 3))[..., None]), T.mettre(np.abs(((T.t + T.s * 0.8) / 1.4) % 1 - 0.5) * 1.4 - 0.2, "#dcbf8c", 0.9)), haut=avec(uni("#c99a5c")), D=4.6, plein=False)
    with o.place(6.2, 3.4, 4.0, rz=24, rx=-6): bouteille(o, "#3f5a34", h=4.6, r=0.66)
    def anse(T): vide(T); decoupe(T, lambda L: osier(L, "#8a6a3c", 6248), ligne_souple(T, [(0.4, T.h_), (0.5, T.h_ * 0.5), (T.w * 0.25, 0.7), (T.w / 2, 0.45), (T.w * 0.75, 0.7), (T.w - 0.5, T.h_ * 0.5), (T.w - 0.4, T.h_)]) - 0.38)
    with o.place(cx, 4.3, cz + 0.2, rx=16): ajouree(o.plan([(-4.6, 3.6, 0), (4.6, 3.6, 0), (4.6, 0, 0), (-4.6, 0, 0)], anse, D=4.6, double=True, ao=0.2))


# ------------------------------------------------------------------------------------------------ sac de sport
@meuble("t2_sac_sport", (1, 1, 1), matiere="tissu")
def t2_sac_sport(o):
    """Sac de sport vert, fermeture ouverte sur une serviette, gourde et basket à côté."""
    v = avec(tissu, "#3f5f46", 6261, 0.03, 0.10, 0.3); no = avec(tissu, "#24282a", 6262, 0.03, 0.06, 0.2); x0, x1 = 3.2, 12.6
    prof = [(1.3, 0.05), (0.5, 1.2), (0.6, 3.4), (1.9, 5.0), (3.9, 5.0), (5.3, 3.4), (5.4, 1.2), (4.6, 0.05)]                                # (z, y) du dos vers l'avant
    def corps(T):
        v(T); [T.mettre(np.abs(T.s - x) - 0.5, "#24282a", 1, haut=0.1, rond=0.1) for x in (2.6, T.w - 2.6)]
        T.mettre(np.minimum(T.s, T.w - T.s) - 1.0, "#24282a", 1)
        if T.n[2] > 0.9: T.mettre(np.abs(T.t - 0.35) - 0.16, "#d9d4c4", 0.8)
    for (za, ya), (zb, yb) in zip(prof[:-1], prof[1:]):
        if ya == yb and ya > 4: continue
        if zb < 0.7 and ya < 1: continue
        o.plan([(x0, max(ya, yb), za if ya > yb else zb), (x1, max(ya, yb), za if ya > yb else zb), (x1, min(ya, yb), zb if ya > yb else za), (x0, min(ya, yb), zb if ya > yb else za)] if (za + zb) / 2 > 2.9 else [(x1, max(ya, yb), zb), (x0, max(ya, yb), zb), (x0, min(ya, yb), za), (x1, min(ya, yb), za)], corps, D=4.6)
    def dess(T): corps(T); d = np.hypot((T.s - T.w * 0.55) / 3.0, (T.t - T.h_ / 2) / 0.8) - 1; T.mettre(d, "#1b1d1c", 1, haut=-0.2); T.mettre(d + 0.22, "#c9c3b0", 1, haut=0.2, rond=0.3); T.mettre(np.maximum(d + 0.22, np.abs((T.s * 0.8 + T.t * 0.6) % 1 - 0.5) - 0.2), "#7f97a3", 0.7); T.mettre(np.maximum(np.abs(T.t - T.h_ / 2) - 0.12, -d), "#b9b4a6", 0.8)
    o.plan([(x0, 5.0, 1.9), (x1, 5.0, 1.9), (x1, 5.0, 3.9), (x0, 5.0, 3.9)], dess, D=5); bt = lambda T: (no(T), T.mettre(np.abs(T.rect(1.0, 1.2, T.w - 1.0, T.h_ - 1.0, 0.3)) - 0.08, "#8d8a80", 0.7))
    o.bouchon([(x1, y, z) for z, y in prof[::-1]], bt, "bout", D=4.4); o.bouchon([(x0, y, z) for z, y in prof], bt, "boutg", D=4.4)
    def anse(T): vide(T); decoupe(T, no, ligne_souple(T, [(0.4, T.h_), (0.7, T.h_ * 0.4), (T.w / 2, 0.4), (T.w - 0.7, T.h_ * 0.4), (T.w - 0.4, T.h_)]) - 0.34)
    for a, z in ((38, 4.6), (-20, 1.4)):
        with o.place(8.0, 4.4, z, rx=a): ajouree(o.plan([(-2.4, 2.4, 0), (2.4, 2.4, 0), (2.4, 0, 0), (-2.4, 0, 0)], anse, "anse", 5, double=True, ao=0.2))
    with o.place(10.6, 0, 6.6, ry=-70): soulier(o, "#d8d3c4", 0, 13, "#a5382b")
    def gou(T): plastique(T, "#8f3a28", 6265, 0.4); T.mettre(np.abs(T.t - T.h_ * 0.5) - 0.5, "#d9d4c4", 0.9)
    with o.place(6.8, 0.62, 6.4, ry=12): o.cylindre((-1.5, 0, 0), (1, 0, 0), [(0.36, 3.0), (0.36, 2.4), (0.62, 2.0), (0.62, 0)], 6, gou, haut=avec(uni("#1d1f21")), bas=gou, D=4.6, plein=False)


# ------------------------------------------------------------------------------------------------ congélateur coffre
@ouvrable("t2_congelateur_coffre", (2, 1, 1), matiere="metal")
def t2_congelateur_coffre(o):
    """Congélateur coffre rouillé, couvercle entrouvert sur des sachets givrés, flaque au pied."""
    em = lambda T: (tole(T, "#cdcabd", 6281, 0.5, "#8a7a5c", 0.22, 0.25), setattr(T, "c", mel(T.c, hexa("#7a4f30"), 0.75 * lisse(4.4, 0.2, T.P[..., 1]) * lisse(0.44, 0.60, bruit3(T.P, 0.8, 6282, 4))))); x0, x1, z0, z1, H = 0.7, 18.0, 0.6, 11.2, 12.4
    f = (em, {"D": 3}); o.boite((x0, 0.8, z0), (x1, H, z1), None, "", g=f, d=f, r=(em, {"D": 1})); o.boite((x0 + 0.5, 0, 1.2), (x1 - 0.5, 0.8, z1 - 0.6), avec(uni("#17181a")), "agd", D=1.6)
    def face(T):
        em(T); T.mettre(np.abs(T.t - 1.0) - 0.07, "#6d6a5c", 0.7); T.mettre(T.rect(1.0, 1.7, 4.4, 3.6, 0.15), "#3a4146", 1, haut=0.06, rond=0.08); T.mettre(T.disque(1.9, 2.65, 0.5), "#c3c5bf", 1, haut=0.2, rond=0.12); T.mettre(T.trait(1.9, 2.65, 2.15, 2.3) - 0.07, "#26282b", 1); [T.mettre(T.disque(3.0 + 0.75 * i, 2.65, 0.22), c, 1) for i, c in enumerate(("#3f7a4a", "#8a2f26"))]
        T.mettre(T.rect(5.4, 1.9, 8.4, 3.1, 0.1), "#4f7391", 0.9); [T.mettre(np.minimum.reduce([T.trait(6.9 - 0.45 * math.cos(a), 2.5 - 0.45 * math.sin(a), 6.9 + 0.45 * math.cos(a), 2.5 + 0.45 * math.sin(a)) for a in (0, 1.05, 2.09)]) - 0.07, "#e2ecef", 1)]
        for k in range(5): T.mettre(T.rect(T.w - 5.0, T.h_ - 3.0 + 0.45 * k, T.w - 1.4, T.h_ - 2.8 + 0.45 * k, 0.08), "#26282a", 1, haut=-0.1)
        T.mettre(T.rect(9.8, 4.4, 12.4, 7.6, 0.03), "#ded8c4", 1); lignes(T, 10.1, 4.8, 12.1, 7.3, 0.55, "#4a4e58", 0.85, 6, 0.16, 0); T.mettre(T.disque(11.1, 4.5, 0.3), "#a5382b", 1, haut=0.12, rond=0.15)
        T.c = mel(T.c, hexa("#8a6a45"), 0.35 * lisse(0.62, 0.8, bruit3(T.P, 0.35, 6285, 3)))
    o.plan([(x0, H, z1), (x1, H, z1), (x1, 0.8, z1), (x0, 0.8, z1)], face, D=4.4)
    def givre_(T):
        T.fond("#aebcc0"); T.c *= (0.8 + 0.36 * bruit3(T.P, 0.9, 6286, 3))[..., None]; r = np.random.default_rng(4)
        for k in range(9): x, y, a = r.uniform(1.2, T.w - 1.2), r.uniform(1.0, T.h_ - 1.0), r.uniform(-0.5, 0.5); u, w = (T.s - x) * math.cos(a) + (T.t - y) * math.sin(a), -(T.s - x) * math.sin(a) + (T.t - y) * math.cos(a); d = np.maximum(np.abs(u) - 1.5, np.abs(w) - 1.0) + 0.3 * (bruit3(T.P, 1.2, 6287 + k, 2) - 0.5); T.c *= (1 - 0.35 * np.exp(-np.maximum(d, 0) / 0.25) * (d > 0))[..., None]; T.mettre(d, ("#4f6f3f", "#a5452c", "#c9a24a", "#d9d6c8", "#3f6f86")[k % 5], 0.85, haut=0.3, rond=0.3)
        T.mettre(0.46 - bruit3(T.P, 0.8, 6288, 3), "#dfe8ea", 0.7); T.ombre_bord(0.35, 1.4)
    bl = avec(plastique, "#9da5a6", 6289, 0.2)
    with o.si_ferme(): o.plan([(x0 + 0.8, H - 0.9, z0 + 0.8), (x1 - 0.8, H - 0.9, z0 + 0.8), (x1 - 0.8, H - 0.9, z1 - 0.8), (x0 + 0.8, H - 0.9, z1 - 0.8)], givre_, D=3.4, ao=0.35); dedans_boite(o, x0 + 0.8, H - 0.9, z0 + 0.8, x1 - 0.8, H, z1 - 0.8, bl, 1.6)
    with o.si_ouvert(): caisse_vide(o, x0, x1, z0, z1, H - 5.4, H, bl, 0.8, 2.0, fond_fouille("#7c898c", 6297, 2, "#dfe8ea"), bord=False)
    bord_ouvert(o, x0, x1, z0, z1, H, em, 0.8, 3)
    with o.place(0, H + 0.05, z0 + o.ouv(0, 1.5), rx=o.ouv(-15, -55)):
        d_ = z1 - z0 + 0.2; o.boite((x0 - 0.15, 0, 0), (x1 + 0.15, 1.6, d_), em, "agd", D=3.4, h=(lambda T: (em(T), poussiere(T, 0.28, 6291)), {"D": 3}), r=(em, {"D": 1}), b=(lambda T: (T.fond("#aab3b2"), T.crasse(0.35, 6292), T.mettre(np.abs(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6, 0.3)) - 0.2, "#4a4f50", 0.9), T.mettre(0.42 - bruit3(T.P, 0.7, 6293, 3), "#dfe8ea", 0.6)), {"D": 2.6}))
        o.boite((8.0, 0.4, d_), (10.8, 1.1, d_ + 0.6), avec(acier, "#b3b7b5", 6294, "s", 0.5), "aghdb", D=4)
    ajouree(o.plan([(9.6, 0.1, 10.4), (16.6, 0.1, 10.4), (16.6, 0.1, 13.4), (9.6, 0.1, 13.4)], lambda T: flaque(T, "#5b5a48", 6295, 0.10, 0.60), D=3))


# ------------------------------------------------------------------------------------------------ ruche
@meuble("t2_ruche", (1, 1, 1), matiere="bois")
def t2_ruche(o):
    """Ruche de bois peint, toit de tôle calé par une pierre, cadre de miel posé contre elle, enfumoir."""
    def peint(coul, g):
        def f(T): bois(T, "#a5895c", "#7a6240", g=g, contraste=0.6, use=0); L = Copie(T); L.fond(coul); L.grain(0.06, 4, g + 1, 3); k = lisse(0.34, 0.40, bruit3(P3(T.s * 0.35, T.t * 1.2, g), 1, g + 2, 4)); T.c = mel(T.c, L.c, k); T.h += 0.08 * k; T.crasse(0.25, g + 3, 0.5, 0.7, (0.2, 0.18, 0.1))
        return f
    b1, b2 = peint("#5f8a80", 6301), peint("#b99a44", 6305); x0, x1, z0, z1 = 2.8, 12.4, 0.8, 8.8; p = fil_bois("#6d5638", "#46361f", 6309, 0.6)
    for x in (2.2, 11.2): o.boite((x, 0, 0.6), (x + 1.8, 2.0, 9.6), p, "agdr", D=3.4, cle="cale")
    o.boite((1.8, 2.0, 0.5), (13.4, 2.8, 10.6), p, "agdr", D=3.6, h=(p, {"D": 3.4}))
    def poi(T, y): T.mettre(T.rect(T.w / 2 - 1.3, y - 0.35, T.w / 2 + 1.3, y + 0.35, 0.3), "#2b2014", 1, haut=-0.25, rond=0.1)
    def bas_(T): b1(T); poi(T, 1.5); T.mettre(T.rect(1.2, T.h_ - 0.7, T.w - 1.2, T.h_ - 0.1), "#17110a", 1, haut=-0.2) if T.n[2] > 0.8 else None; [(T.mettre((np.hypot((T.s - x) / 0.32, (T.t - y) / 0.2) - 1) * 0.2, "#a5762a", 1), T.mettre(np.maximum((np.hypot((T.s - x) / 0.32, (T.t - y) / 0.2) - 1) * 0.2, np.abs(T.s - x) - 0.07), "#1d150c", 1)) for x, y in ((2.6, T.h_ - 1.3), (5.4, T.h_ - 0.9), (6.6, T.h_ - 2.0), (3.6, T.h_ - 2.4))] if T.n[2] > 0.8 else None
    f1, f2 = (bas_, {"D": 4.4}), (lambda T: (b2(T), poi(T, 1.4)), {"D": 4.4}); o.boite((x0, 2.8, z0), (x1, 8.2, z1), None, "", a=f1, g=f1, d=f1, r=(b1, {"D": 1.4}))
    with o.place(7.6, 8.2, 4.8, ry=3): o.boite((-4.8, 0, -4.0), (4.8, 3.6, 4.0), None, "", a=f2, g=f2, d=f2, r=(b2, {"D": 1.4}), h=(b2, {"D": 1}))
    zn = lambda T: (fonte(T, "#969c9e", 6313, 0.35), T.crasse(0.2, 6314))
    with o.place(7.6, 11.8, 4.8, ry=3): o.boite((-5.4, 0, -4.4), (5.4, 1.4, 4.6), zn, "agdr", D=3.8, h=(lambda T: (zn(T), poussiere(T, 0.2, 6315)), {"D": 3.6}), b=(avec(uni("#1d1c1a")), {"D": 1}))
    pi = lambda T: (T.fond("#7d7a70"), T.grain(0.25, 1.8, 6317, 4), T.h.__iadd__(0.8 * bruit3(T.P, 0.9, 6318, 3)), T.mettre(bruit3(T.P, 1.0, 6319, 3) - 0.33, "#6b7548", 0.7)); A_ = [anneau(8.0, 14.4, 4.6, 0.9, 0.7, 6, 101, 0.1), anneau(8.0, 13.2, 4.6, 1.6, 1.2, 6, 102, 0.1)]; o.gaine(A_, pi, D=4); o.bouchon(A_[0][::-1], pi, D=4)
    # cadre de miel appuyé, enfumoir
    def miel(T):
        T.fond("#a5742a"); a = 0.62; X = T.s / a; Y = T.t / (a * 0.86); j = np.floor(Y); u = (X + 0.5 * (j % 2)) % 1 - 0.5; w = Y % 1 - 0.5; d = np.hypot(u, w); T.c *= (0.55 + 0.75 * lisse(0.18, 0.46, d))[..., None]; T.h += 0.35 * lisse(0.2, 0.45, d); T.mettre(bruit3(T.P, 0.6, 6321, 2) - 0.42, "#c9a04a", 0.8); T.mettre(0.36 - bruit3(T.P, 0.5, 6322, 2), "#4a2c12", 0.7); L = Copie(T); p(L); k = T.rect(0.5, 0.75, T.w - 0.5, T.h_ - 0.5) > 0; T.c = np.where(k[..., None], L.c * 1.25, T.c); T.h = np.where(k, 0.3, T.h)
    with o.place(6.6, 0.0, 11.8, rx=-24, ry=4, sol=0): o.boite((-3.6, 0, 0), (3.6, 4.6, 0.6), p, "gdh", D=3.6, a=(miel, {"D": 5.4}), r=(miel, {"D": 2})); o.boite((-4.4, 4.5, 0.05), (4.4, 5.0, 0.55), p, "agdhb", D=3.6)
    with o.place(14.0, 0, 5.2, ry=-10):
        ac = avec(acier, "#8d9396", 6325, "t", 0.4); o.cylindre((0, 0, 0), (0, 1, 0), [(0.35, 3.8), (1.15, 2.8), (1.2, 0)], 7, ac, haut=avec(uni("#17110a")), D=4.4, plein=False); o.boite((-1.0, 0.5, 1.1), (1.0, 2.9, 1.9), lambda T: (cuir(T, "#5a3219", 31), T.mettre(np.abs((T.s / 0.3) % 1 - 0.5) - 0.2, "#2b170b", 0.6) if T.w < 1.2 else None), "agdh", D=4.4)


# ------------------------------------------------------------------------------------------------ cageots de pommes
POMME = ("#9a3428", "#b0442c", "#8a2f26", "#a8752f")


def pomme(o):
    def p(T): plastique(T, "#9a3428", 6341, 0.4); T.c = mel(T.c, hexa("#c9a04a"), 0.7 * lisse(0.52, 0.72, bruit3(T.P, 1.0, 6342, 2))); T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.11), "#4a2a14", 1) if abs(T.n[1]) > 0.8 else None
    boule(o, 0.82, p, "pomme", 5)


@meuble("t2_caisses_pommes", (1, 1, 1), matiere="bois")
def t2_caisses_pommes(o):
    """Cageots de pommes empilés, un à moitié vidé, des fruits roulés au sol."""
    pl = lambda T: fruits(T, POMME, 0.80, 13); r_ = lambda T: (fruits(T, POMME, 0.80, 15), T.mettre(bruit3(T.P, 0.35, 6343, 2) - 0.45, "#2b2015", 0.9))
    with o.place(4.2, 0, 3.4, ry=2): cageot(o, 7.2, 4.6, 5.8, "pommes", pl, "POMMES", 3)
    with o.place(11.9, 0, 3.4, ry=-3): cageot(o, 7.2, 4.6, 5.8, "pommes2", r_, "POMMES", 3, 1.6)
    with o.place(7.8, 4.6, 3.3, ry=6): cageot(o, 7.2, 4.6, 5.8, "pommes", pl, "POMMES", 3)
    for x, z in ((10.4, 8.2), (12.8, 9.4), (8.4, 9.9)):
        with o.place(x, 0, z, ry=x * 50): pomme(o)
    ajouree(o.plan([(3.4, 0.1, 6.8), (8.0, 0.1, 6.8), (8.0, 0.1, 10.0), (3.4, 0.1, 10.0)], lambda T: feuilles_mortes(T, 7, 9), D=4, ao=0.3))


# ------------------------------------------------------------------------------------------------ bottes de paille
@meuble("t2_bottes_paille", (1, 1, 1), matiere="tissu")
def t2_bottes_paille(o):
    """Deux bottes de paille ficelées, une fourche appuyée, brins répandus."""
    def pa(T):
        T.fond("#b59a58"); q = bruit3(P3(T.s * 0.30, T.t * 3.4, 1.0) if T.w >= T.h_ or T.h_ > 5 else P3(T.s * 3.4, T.t * 0.3, 1.0), 1, 6361, 4); T.c *= (0.48 + 0.92 * q)[..., None]; T.h += 0.6 * q; T.mettre(0.30 - bruit3(P3(T.s * 0.5 + T.t * 0.2, T.t * 5.0, 3.0), 1, 6362, 2), "#dcc584", 0.7); T.mettre(bruit3(T.P, 0.5, 6363, 3) - 0.30, "#7a6636", 0.6); T.ombre_bord(0.12, 0.4)
    def fic(T): pa(T); [T.mettre(np.abs(T.s - T.w * q) - 0.14, "#8a3a2c", 1, haut=0.15, rond=0.12) for q in (0.28, 0.72)]
    def bout(T): T.fond("#a88d4e"); T.grain(0.45, 3.2, 6365, 3); T.h += 0.6 * bruit3(T.P, 3.0, 6366, 2); T.ombre_bord(0.15, 0.4)
    with o.piece("botte"): f = (bout, {"D": 3.6}); o.boite((0.6, 0, 0.6), (13.6, 5.8, 8.4), None, "", a=(fic, {"D": 4}), g=f, d=f, h=(fic, {"D": 3.6}), r=(pa, {"D": 1.2}))
    with o.place(0.5, 5.8, -0.1, ry=-3):
        with o.piece("botte2"): f = (bout, {"D": 3.6}); o.boite((0.2, 0, 0.8), (13.0, 5.7, 8.4), None, "", a=(fic, {"D": 4}), g=f, d=f, h=(fic, {"D": 3.6}), r=(pa, {"D": 1.2}))
    m = fil_bois("#a5834f", "#75572f", 6367, 0.8, 0.4); tube(o, (14.4, 0.1, 5.6), (15.0, 13.0, 1.6), 0.36, m, 6, 3.6, "a")
    def dents_(T): vide(T); w = T.w; decoupe(T, avec(acier, "#7d7a74", 6369, "t", 0.4), np.minimum.reduce([T.trait(x, 0.3, x, T.h_ * 0.72, 0.28) for x in (0.3, w * 0.36, w * 0.64, w - 0.3)] + [T.trait(0.3, T.h_ * 0.72, w - 0.3, T.h_ * 0.72, 0.4), T.trait(w / 2, T.h_ * 0.72, w / 2, T.h_, 0.6)]))
    with o.place(15.0, 12.8, 1.65, rx=-17, rz=-3): ajouree(o.plan([(-1.4, 5.4, 0), (1.4, 5.4, 0), (1.4, 0, 0), (-1.4, 0, 0)], dents_, D=5, double=True, ao=0.2))
    for q, g in ([(0.4, 0.1, 8.0), (8.4, 0.1, 8.0), (8.4, 0.1, 11.0), (0.4, 0.1, 11.0)], 7), ([(8.0, 0.12, 8.0), (15.6, 0.12, 8.0), (15.6, 0.12, 10.6), (8.0, 0.12, 10.6)], 11): ajouree(o.plan(q, lambda T, g=g: brins_paille(T, 30, g), D=4.4, ao=0.3))


# ------------------------------------------------------------------------------------------------ sacs d'engrais
def sac_engrais(o, w=8.2, p=5.4, h=2.5, dechire_=False):
    """Sac de plastique tissé, couché, bouts cousus ; centre au sol."""
    def base(T): T.fond("#cfcbb9"); T.trame(0.025, 0.3); T.h += 0.25 * bruit3(T.P, 0.3, 6381, 2); T.c *= (0.90 + 0.18 * bruit3(T.P, 0.3, 6381, 2))[..., None]; T.crasse(0.25, 6382, 0.5, 0.6, (0.3, 0.26, 0.16))
    def de(T):
        base(T); T.mettre(np.abs(T.t - T.h_ / 2) - T.h_ * 0.34, "#4f7a42", 0.9); T.texte("NPK", T.w * 0.62, T.h_ * 0.5, 1.5, "#e6e2d2", force=0.97); [T.mettre(np.abs(T.t - T.h_ * q) - 0.10, "#d9c24a", 0.9) for q in (0.20, 0.80)]; x, y = T.w * 0.24, T.h_ * 0.5; T.mettre(np.maximum(T.disque(x - 0.45, y - 0.45, 1.15), T.disque(x + 0.45, y + 0.45, 1.15)), "#c9d98a", 1); T.mettre(T.trait(x - 0.7, y + 0.7, x + 0.5, y - 0.5, 0.14), "#3a5f30", 0.9)
        if dechire_: d = T.poly([(T.w * 0.70, T.h_ * 0.42), (T.w * 0.98, T.h_ * 0.30), (T.w, T.h_ * 0.80), (T.w * 0.76, T.h_ * 0.74)]) + 0.4 * (bruit3(T.P, 1.4, 6383, 2) - 0.5); T.mettre(d, "#8f8a78", 1, haut=-0.3); T.c = np.where((d < 0)[..., None], T.c * (0.7 + 0.7 * bruit3(T.P, 4, 6384, 2))[..., None], T.c)
    def co(T): base(T); T.mettre(np.abs(T.t - T.h_ * 0.5) - 0.05, "#8a8672", 0.5)
    with o.piece("engrais%d" % dechire_): o.coussin((-w / 2, 0, -p / 2), (w / 2, h, p / 2), co, 0.9, "agd", D=3.8, h=de, sa=base, bas=0.15)


@meuble("t2_sacs_engrais", (2, 1, 1), matiere="tissu")
def t2_sacs_engrais(o):
    """Palette de sacs d'engrais, un sac crevé par terre, granulés répandus et pelle."""
    p = lambda T: (bois(T, "#94784f", "#5f482c", g=6391, sens="t" if T.h_ > T.w else "s", contraste=0.9, use=0.4), T.crasse(0.3, 6392, 0.5, 0.7, (0.2, 0.16, 0.1)))
    def pont(T): bois(T, "#94784f", "#5f482c", g=6393, sens="t", contraste=0.9, use=0.4); k = (T.s / T.w * 7) % 1; T.a = np.where(k < 0.80, 1.0, 0.0); T.crasse(0.3, 6394, 0.5, 0.6, (0.2, 0.16, 0.1))
    ajouree(o.plan([(0.8, 2.0, 0.8), (20.0, 2.0, 0.8), (20.0, 2.0, 14.0), (0.8, 2.0, 14.0)], pont, D=3)); o.boite((0.8, 1.5, 13.9), (20.0, 2.0, 14.0), p, "a", D=3.4)
    for z in (0.9, 6.5, 12.2): o.boite((0.8, 0, z), (20.0, 1.5, z + 1.7), p, "agd", D=3.2, cle="longeron")
    for x, y, z, a in ((5.2, 2.05, 4.2, 91), (10.4, 2.05, 4.4, 88), (15.6, 2.05, 4.2, 92), (6.6, 2.05, 11.0, 3), (15.2, 2.05, 11.0, -4), (7.4, 4.5, 4.4, 4), (14.6, 4.5, 5.0, 82), (10.6, 6.95, 4.8, -9)):
        with o.place(x, y, z, ry=a): sac_engrais(o)
    with o.place(26.4, 0, 5.4, ry=12): sac_engrais(o, 8.2, 5.6, 2.9, True)
    def gran(T): flaque(T, "#a5a08c", 6397, 0.10, 0.66); T.b[...] = 0; T.grain(0.45, 5.0, 6398, 2)
    A_ = [anneau(27.8, 1.3, 9.0, 0.7, 0.5, 7, 111, 0.1), anneau(27.6, 0.03, 9.4, 2.6, 1.9, 7, 112, 0.14)]; gt = lambda T: (T.fond("#a5a08c"), T.grain(0.45, 5.0, 6398, 2)); o.gaine(A_, gt, D=4); o.bouchon(A_[0][::-1], gt, D=4); ajouree(o.plan([(23.0, 0.08, 7.4), (31.2, 0.08, 7.4), (31.2, 0.08, 13.0), (23.0, 0.08, 13.0)], gran, D=3.6))


# ------------------------------------------------------------------------------------------------ pile de cartons
def pictos(T, x, y, e=0.9, coul="#3a2a18"):
    """Marques d'emballage : verre, sens, parapluie."""
    b = lambda d: T.mettre(d, coul, 0.8); b(np.abs(T.rect(x - e, y - e, x + e, y + e, 0.1)) - 0.06); b(np.minimum.reduce([T.poly([(x - 0.5 * e, y - 0.7 * e), (x + 0.5 * e, y - 0.7 * e), (x + 0.12 * e, y + 0.1 * e), (x - 0.12 * e, y + 0.1 * e)]), T.rect(x - 0.08 * e, y, x + 0.08 * e, y + 0.6 * e), T.rect(x - 0.4 * e, y + 0.55 * e, x + 0.4 * e, y + 0.72 * e)]))
    x += 2.3 * e; b(np.abs(T.rect(x - e, y - e, x + e, y + e, 0.1)) - 0.06); [b(np.minimum(T.rect(x + q * e - 0.10 * e, y - 0.2 * e, x + q * e + 0.10 * e, y + 0.65 * e), T.poly([(x + (q - 0.34) * e, y - 0.15 * e), (x + q * e, y - 0.75 * e), (x + (q + 0.34) * e, y - 0.15 * e)]))) for q in (-0.42, 0.42)]


@meuble("t2_cartons", (1, 1, 1), matiere="carton")
def t2_cartons(o):
    """Pile de cartons de livraison : marques d'emballage, ruban, celui du dessus ouvert sur du papier à bulles."""
    def bo(w, h, p, nom, g, rouge="", ouvert=False):
        c = avec(carton, "#a5814f", g, 0.16, apres=lambda T: T.ombre_bord(0.14, 0.35))
        def av(T):
            c(T); T.mettre(np.maximum(np.abs(T.s - T.w / 2) - 0.6, T.t - 1.4), "#c3a368", 0.75); pictos(T, T.w - 4.0, T.h_ - 1.7, 0.85)
            if rouge: T.mettre(np.abs(T.rect(0.8, 1.7, 0.8 + 4.9, 3.5, 0.1)) - 0.10, "#8f2c26", 0.75); T.texte(rouge, 3.25, 2.62, 1.05, "#8f2c26", force=0.8, etire=0.95)
            else: T.mettre(T.rect(0.9, 1.6, 3.9, 3.6, 0.05), "#ded8c6", 1); lignes(T, 1.2, 1.9, 3.6, 3.3, 0.45, "#3a3d42", 0.85, g, 0.14, 0)
            T.c = mel(T.c, hexa("#5b4329"), 0.45 * lisse(0.55, 0.75, bruit3(T.P, 0.3, g + 1, 3)))
        def de(T): c(T); T.mettre(np.abs(T.t - T.h_ / 2) - 0.6, "#c3a368", 0.75); T.mettre(np.abs(T.t - T.h_ / 2) - 0.05, "#4c3822", 0.5); poussiere(T, 0.2, g + 3)
        o.boite((-w / 2, 0, -p / 2), (w / 2, h, p / 2), None, "", a=(av, {"D": 4.8}), g=(c, {"D": 3.4, "ao": 0.6}), d=(c, {"D": 3.4, "ao": 0.6}), r=(c, {"D": 1.4}), h=None if ouvert else (de, {"D": 3}))
        if ouvert:
            def bulles(T): T.fond("#a9b3b0"); X, Y = T.s / 0.55, T.t / 0.48; j = np.floor(Y); d = np.hypot((X + 0.5 * (j % 2)) % 1 - 0.5, Y % 1 - 0.5); T.c *= (0.78 + 0.45 * lisse(0.45, 0.1, d))[..., None]; T.h += 0.5 * bruit3(T.P, 0.8, 6411, 2); T.ombre_bord(0.3, 0.8)
            dedans_boite(o, -w / 2 + 0.1, h - 1.2, -p / 2 + 0.1, w / 2 - 0.1, h, p / 2 - 0.1, avec(carton, "#8f704b", 6412, 0.1), 2); o.plan([(-w / 2 + 0.1, h - 1.2, -p / 2 + 0.1), (w / 2 - 0.1, h - 1.2, -p / 2 + 0.1), (w / 2 - 0.1, h - 1.2, p / 2 - 0.1), (-w / 2 + 0.1, h - 1.2, p / 2 - 0.1)], bulles, D=4.6, ao=0.4)
            for (l, dx, dz, ry, a) in ((w, 0, p / 2, 0, 116), (p, w / 2, 0, 90, 58), (w, 0, -p / 2, 180, 8), (p, -w / 2, 0, 270, 34)):
                with o.place(dx, h, dz, ry=ry):
                    with o.place(0, 0, 0, rx=a): o.plan([(-l / 2, 2.6, 0), (l / 2, 2.6, 0), (l / 2, 0, 0), (-l / 2, 0, 0)], c, ("rabat", nom, l == w), 3.4, double=True)
    with o.place(6.0, 0, 4.7, ry=3): bo(9.6, 7.0, 8.2, "g", 6421, "FRAGILE")
    with o.place(5.8, 7.0, 4.2, ry=-9): bo(7.2, 4.6, 6.0, "m", 6425, "", True)
    with o.place(13.0, 0, 7.6, ry=-13): bo(5.6, 3.8, 4.8, "p", 6429)


# ------------------------------------------------------------------------------------------------ bacs de rangement
@meuble("t2_bac_rangement", (1, 1, 1), matiere="tissu")
def t2_bac_rangement(o):
    """Bacs de plastique empilés, celui du dessus ouvert : guirlande, câbles et jouets ; son couvercle au sol."""
    def paroi(coul, g):
        def f(T): plastique(T, coul, g, 0.35, 0.4); T.mettre(np.abs((T.s / 1.3) % 1 - 0.5) * 1.3 - 0.12, None, haut=0.14, rond=0.12); T.mettre(np.abs(T.t - 0.55) - 0.55, None, haut=0.25, rond=0.1); T.crasse(0.25, g + 1, 0.6, 0.7, (0.24, 0.21, 0.13)); (T.mettre(T.rect(T.w / 2 - 1.8, T.h_ * 0.36, T.w / 2 + 1.8, T.h_ * 0.72, 0.1), "#e0dac8", 1), lignes(T, T.w / 2 - 1.5, T.h_ * 0.42, T.w / 2 + 1.5, T.h_ * 0.68, 0.55, "#3a3d42", 0.85, g, 0.15, 0)) if T.n[2] > 0.7 else T.mettre(T.rect(T.w / 2 - 1.2, 1.3, T.w / 2 + 1.2, 2.0, 0.3), "#17191a", 1, haut=-0.2)
        return f
    def bac_(y, coul, g, dedans=None):
        A_ = [[(-5.2, y + 5.4, -3.8), (5.2, y + 5.4, -3.8), (5.2, y + 5.4, 3.8), (-5.2, y + 5.4, 3.8)], [(-4.6, y, -3.3), (4.6, y, -3.3), (4.6, y, 3.3), (-4.6, y, 3.3)]]; q = lambda i, j: (A_[0][i], A_[0][j], A_[1][j], A_[1][i]); f = paroi(coul, g); o.plan(q(3, 2), f, ("av", g), 4.4); o.plan(q(2, 1), f, ("co", g), 4); o.plan(q(0, 3), f, ("co", g), 4); o.plan(q(1, 0), f, ("ar", g), 1.4)
        if dedans: dedans_boite(o, -4.9, y + 4.2, -3.5, 4.9, y + 5.4, 3.5, assombri(avec(plastique, coul, g, 0.2), 0.7), 2); o.plan([(-4.9, y + 4.2, -3.5), (4.9, y + 4.2, -3.5), (4.9, y + 4.2, 3.5), (-4.9, y + 4.2, 3.5)], dedans, D=5, ao=0.35); bord_ouvert(o, -5.2, 5.2, -3.8, 3.8, y + 5.4, avec(plastique, coul, g, 0.35), 0.3, 4)
    cv = avec(plastique, "#33393d", 6447, 0.3, 0.4)
    def couvercle(T): cv(T); T.mettre(np.abs(T.rect(0.7, 0.7, T.w - 0.7, T.h_ - 0.7, 0.4)) - 0.12, None, haut=0.18, rond=0.12); T.mettre(T.rect(1.6, 1.5, T.w - 1.6, T.h_ - 1.5, 0.4), None, haut=0.1, rond=0.15); poussiere(T, 0.22, 6448)
    def fouillis(T):
        T.fond("#1f221f"); r = np.random.default_rng(12); [T.mettre(np.abs(np.hypot((T.s - x) / a, (T.t - y) / b) - 1) * b - 0.16, c, 1, haut=0.25, rond=0.12) for x, y, a, b, c in ((2.6, 2.4, 1.6, 1.1, "#26282b"), (2.9, 2.6, 1.1, 0.7, "#3a3d42"), (7.0, 4.8, 1.9, 1.2, "#b5622b"))]
        L = ligne_souple(T, [(0.4, 5.6), (2.4, 4.6), (4.6, 5.8), (6.2, 3.4), (8.0, 2.0), (9.4, 3.0)]); T.mettre(L - 0.14, "#3a6b3f", 1, haut=0.2)
        for k, (x, y) in enumerate(((1.4, 5.3), (2.6, 4.7), (3.8, 5.2), (4.9, 5.6), (5.8, 4.2), (6.6, 3.0), (7.6, 2.2), (8.8, 2.6))): T.mettre(T.disque(x, y, 0.34), ("#a5382b", "#c9a22c", "#3f6f9a", "#4a8a4a")[k % 4], 1, haut=0.35, rond=0.3)
        T.mettre(T.rect(3.6, 0.7, 6.4, 2.4, 0.15), "#8a3a30", 1, haut=0.35, rond=0.15); T.mettre(T.rect(3.9, 1.0, 6.1, 1.4), "#e0dac8", 0.9); T.mettre(T.disque(8.4, 5.6, 0.9), "#c9992c", 1, haut=0.4, rond=0.7); T.ombre_bord(0.3, 0.7)
    with o.place(8.4, 0, 4.2, ry=1): bac_(0, "#3f6a4a", 6441); o.boite((-5.4, 5.4, -4.0), (5.4, 5.95, 4.0), cv, "agd", D=4, h=(couvercle, {"D": 3.4}))
    with o.place(8.3, 5.95, 4.2, ry=-5): bac_(0, "#4f6f8a", 6451, fouillis)
    with o.place(8.6, 0, 11.6, ry=9, rx=0): o.boite((-5.3, 0, -3.2), (5.3, 0.6, 3.2), cv, "agdr", D=4, h=(couvercle, {"D": 3.8}))


# ------------------------------------------------------------------------------------------------ casiers à lait
@meuble("t2_caisse_lait", (1, 1, 1), matiere="metal")
def t2_caisse_lait(o):
    """Casiers de laitier en fil bleu, bouteilles de verre encore pleines ou caillées."""
    fi = avec(acier, "#3f6484", 6461, "s", 0.4)
    def paroi(T):
        T.fond("#171b1d"); n = max(2, round(T.w / 1.75))
        for i in range(n):
            cx, H_ = (i + 0.5) * T.w / n, T.h_; c = ("#d6d2c2", "#c9c2a0", "#9aa8a8")[(i * 2) % 3]
            peindre_corps(T, T.poly([(cx - 0.68, H_), (cx - 0.68, H_ * 0.44), (cx - 0.34, H_ * 0.16), (cx - 0.34, 0), (cx + 0.34, 0), (cx + 0.34, H_ * 0.16), (cx + 0.68, H_ * 0.44), (cx + 0.68, H_)]), c, cx, 1.4, 0.3)
        T.a[:] = 1; decoupe(T, fi, np.minimum(np.minimum(np.abs((T.s / T.w * n + 0.5) % 1 - 0.5) * T.w / n - 0.11, np.minimum(np.abs(T.t - 0.24), np.minimum(np.abs(T.t - T.h_ * 0.55), np.abs(T.t - T.h_ + 0.3))) - 0.22), np.minimum(T.s, T.w - T.s) - 0.24))
    def dessus(T):
        T.fond("#14181a"); n, m = max(2, round(T.w / 1.75)), max(2, round(T.h_ / 1.75))
        for i in range(n):
            for j in range(m): x, y = (i + 0.5) * T.w / n, (j + 0.5) * T.h_ / m; (i * 3 + j * 5) % 7 != 0 and T.mettre(T.disque(x, y, 0.72), ("#cfcbbb", "#8fa0a0", "#c9c2a0")[(i + j) % 3], 1, haut=0.2, rond=0.4)
        decoupe(T, fi, np.minimum(np.minimum(np.abs((T.s / T.w * n + 0.5) % 1 - 0.5) * T.w / n, np.abs((T.t / T.h_ * m + 0.5) % 1 - 0.5) * T.h_ / m) - 0.12, -T.rect(0.22, 0.22, T.w - 0.22, T.h_ - 0.22))); T.a[:] = 1
    def casier(w, h, p):
        with o.piece("clait"): f = (paroi, {"D": 4.8}); o.boite((-w / 2, 0, -p / 2), (w / 2, h, p / 2), None, "", a=f, g=f, d=f, r=(paroi, {"D": 1.8})); o.plan([(-w / 2, h - 0.15, -p / 2), (w / 2, h - 0.15, -p / 2), (w / 2, h - 0.15, p / 2), (-w / 2, h - 0.15, p / 2)], dessus, D=4.8)
    def goulot(o, v=0):
        c = ("#d6d2c2", "#c9c2a0")[v % 2]
        with o.piece("goulot%d" % (v % 2)): o.cylindre((0, 0, 0), (0, 1, 0), [(0.42, 1.9), (0.40, 1.1), (0.74, 0)], 5, lambda T: (faience(T, c, 6465, 0.1), T.mettre(T.t - 0.4, ("#8f3a30", "#b9bcbe")[v % 2], 1) if T.h_ < 1.0 else None), haut=avec(uni(("#8f3a30", "#b9bcbe")[v % 2])), D=5, plein=False)
    with o.place(4.9, 0, 3.8, ry=2): casier(5.4, 5.2, 5.2)
    with o.place(5.0, 5.2, 3.7, ry=-5):
        casier(5.4, 5.2, 5.2)
        for x, z, v in ((-1.8, 1.7, 0), (0, 1.7, 1), (-1.8, -0.1, 1), (1.8, 0, 0), (0, -1.7, 0)):
            with o.place(x, 5.0, z): goulot(o, v)
    with o.place(11.4, 0, 4.6, ry=-9):
        casier(5.4, 5.2, 5.2)
        for x, z, v in ((-1.8, 1.7, 1), (1.8, 1.7, 0), (0, -0.1, 0)):
            with o.place(x, 5.0, z): goulot(o, v)
    ajouree(o.plan([(8.4, 0.1, 6.8), (13.4, 0.1, 6.8), (13.4, 0.1, 8.6), (8.4, 0.1, 8.6)], lambda T: eclats_verre(T, 9, 10), D=4.4, ao=0.2))
