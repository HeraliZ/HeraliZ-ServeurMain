"""Conteneurs de butin refaits, fin : atelier, cuisine de campagne, marché, essence (voir conteneurs.py : même repère, mêmes règles)."""
import importlib.util as _iu
import sys as _sys
from pathlib import Path as _Path

if "rue2_conteneurs_2" not in _sys.modules: _d = _iu.spec_from_file_location("rue2_conteneurs_2", _Path(__file__).resolve().parent / "conteneurs_2.py"); _m = _iu.module_from_spec(_d); _sys.modules["rue2_conteneurs_2"] = _m; _d.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_sys.modules["rue2_conteneurs_2"]).items() if not k.startswith("_")})
from articles import mun  # noqa: E402,F401


def dedans_boite(o, x0, y0, z0, x1, y1, z1, p, D=2.5, faces="agdr", ao=0.6):
    """Quatre parois vues du dedans (caisse ouverte dessus)."""
    n = len(o.faces); o.boite((x0, y0, z0), (x1, y1, z1), (p, {"ao": ao}), faces, D=D)
    for f in o.faces[n:]: f.tl = f.tl + f.eu * f.w; f.eu = -f.eu; f.n = -f.n


# ------------------------------------------------------------------------------------------------ coffre à jouets
def ourson(o):
    """Ours en peluche assis, face à z."""
    C = "#9a6a3c"; p = lambda T: (tissu(T, C, 3201, 0.05, 0.16, 0.1), T.grain(0.10, 2.6, 3202, 3)); cl = avec(tissu, "#c7a071", 3203, 0.04, 0.08, 0)
    def tete(T): p(T); m = T.w / 2; T.mettre(np.hypot((T.s - m) / 0.85, (T.t - T.h_ * 0.66) / 0.62) - 1, "#c7a071", 1, haut=0.3, rond=0.4); T.mettre(np.hypot((T.s - m) / 0.28, (T.t - T.h_ * 0.54) / 0.20) - 1, "#241812", 1, haut=0.2, rond=0.1); [T.mettre(T.disque(m + a, T.h_ * 0.38, 0.19), "#15100c", 1, haut=0.1, rond=0.1, brillant=0.6) for a in (-0.62, 0.62)]; T.mettre(T.trait(m, T.h_ * 0.60, m, T.h_ * 0.76) - 0.05, "#241812", 0.9)
    def ventre(T): p(T); T.mettre(np.hypot((T.s - T.w / 2) / 1.05, (T.t - T.h_ * 0.56) / 1.15) - 1, "#c7a071", 0.9, doux=1.2); T.couture([(T.w / 2, 0.4), (T.w / 2, T.h_ - 0.3)], "#5f3f20")
    with o.piece("ourson"):
        o.coussin((-1.7, 0, -1.3), (1.7, 3.6, 1.2), p, 0.7, "agdr", D=4.5, a=ventre, sa=p)
        with o.place(0, 3.4, 0.0, rz=7): o.coussin((-1.6, 0, -1.3), (1.6, 2.7, 1.3), p, 0.7, "agdr", D=5.5, a=tete, sa=p); [o.boite((x - 0.55, 2.2, -0.4), (x + 0.55, 3.2, 0.1), p, "agdh", D=5, a=(lambda T: (p(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.32), "#c7a071", 0.9)), {"D": 5}), cle="oreille") for x in (-1.25, 1.25)]
        pa = lambda T: (p(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.5), "#c7a071", 0.9))
        for s in (-1, 1): o.barre((s * 1.6, 2.9, 0.1), (s * 2.5, 0.9, 1.1), 1.1, 1.1, p, "ahrbd", D=4, cle="bras"); o.barre((s * 1.0, 0.62, 0.8), (s * 1.6, 0.62, 3.5), 1.25, 1.25, p, "ahrd", D=4, cle="jambe", d=pa)


def cube_jeu(T, lettre, coul): bois(T, "#d9c08c", "#c0a26a", g=3211, contraste=0.3, use=0.5); T.mettre(np.abs(T.rect(0.2, 0.2, T.w - 0.2, T.h_ - 0.2, 0.1)) - 0.10, coul, 0.95); T.texte(lettre, T.w / 2, T.h_ / 2, T.h_ * 0.42, coul)


@ouvrable("t1_coffre_jouets", (1, 1, 1), matiere="bois")
def t1_coffre_jouets(o):
    """Coffre à jouets bleu, ouvert ; un ours assis devant, cubes et camion au sol."""
    B = "#7fa3b5"; x0, x1, z0, z1, y1 = 2.2, 13.8, 1.2, 7.8, 7.2
    def b(T): T.fond(B); voile(T, 0.12, 3221, 0.25); T.usure("#b99a6c", 0.95, 0.24, 3222, 1.2); T.c = mel(T.c, hexa("#b99a6c"), 0.85 * lisse(0.75, 0.79, bruit3(T.P, 0.9, 3223, 4))); T.crasse(0.16, 3224, 0.5, 0.8, (0.28, 0.24, 0.16)); T.b += 0.08
    def etoiles(T):
        b(T); [T.mettre(T.etoile(x, y, r_, 0.45, 5, a), c, 0.92) for x, y, r_, a, c in ((2.0, 2.2, 0.95, 0.2, "#d9b34a"), (9.6, 1.7, 0.75, -0.2, "#d9b34a"), (7.8, 5.2, 0.6, 0.4, "#e4dcc4"), (3.9, 5.4, 0.55, 0.1, "#e4dcc4"))]; lune = np.maximum(T.disque(5.8, 3.0, 1.35), -T.disque(6.5, 2.6, 1.15)); T.mettre(lune, "#e4dcc4", 0.92)
        T.mettre(T.h_ - T.t - 0.55, "#5f8295", 0.9)
    c = (lambda T: (b(T), T.mettre(T.h_ - T.t - 0.55, "#5f8295", 0.9), T.mettre(T.rect(T.w / 2 - 1.1, 1.3, T.w / 2 + 1.1, 2.1, 0.35), "#1c2226", 1, haut=-0.2, rond=0.1)), {"D": 4}); o.boite((x0, 0.3, z0), (x1, y1, z1), None, "", a=(etoiles, {"D": 5}), g=c, d=c, r=(b, {"D": 1.3}))
    int_ = lambda T: (b(T), setattr(T, "c", T.c * 0.72)); dedans_boite(o, x0 + 0.5, o.ouv(5.4, 1.0), z0 + 0.5, x1 - 0.5, y1, z1 - 0.5, int_)
    def bord(T): b(T); T.a = np.minimum(T.a, 1 - T.m(T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.5), 0.1))
    ajouree(o.plan([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], bord, D=4))
    def jouets(T):
        T.fond("#2a2c2e"); r = np.random.default_rng(14); C = ("#b8432f", "#d9a72c", "#3f6f9a", "#5c8a4a", "#d9d2c0", "#8a5a8a")
        for k in range(26): a, cx, cy, u, w = r.uniform(0, 1.6), r.uniform(0.2, T.w - 0.2), r.uniform(0.2, T.h_ - 0.2), r.uniform(0.5, 1.1), r.uniform(0.4, 0.8); x, y = (T.s - cx) * math.cos(a) + (T.t - cy) * math.sin(a), -(T.s - cx) * math.sin(a) + (T.t - cy) * math.cos(a); d = (np.hypot(x, y) - u) if k % 3 == 0 else np.maximum(np.abs(x) - u, np.abs(y) - w); T.c *= (1 - 0.4 * np.exp(-np.maximum(d, 0) / 0.2) * (d > 0))[..., None]; T.mettre(d, C[int(r.integers(6))], 1, haut=0.35, rond=0.35)
    with o.si_ferme(): o.plan([(x0 + 0.5, 6.0, z0 + 0.5), (x1 - 0.5, 6.0, z0 + 0.5), (x1 - 0.5, 6.0, z1 - 0.5), (x0 + 0.5, 6.0, z1 - 0.5)], jouets, D=5, ao=0.5)
    with o.si_ouvert(): o.plan([(x0 + 0.5, 1.0, z0 + 0.5), (x1 - 0.5, 1.0, z0 + 0.5), (x1 - 0.5, 1.0, z1 - 0.5), (x0 + 0.5, 1.0, z1 - 0.5)], fond_fouille("#2a2c2e", 3233, 3, "#d9a72c"), D=3.4, ao=0.5)       # vidé : deux cubes oubliés au fond
    def ballon(T): a = np.arctan2(T.P[..., 0] - 9.0, T.P[..., 2] - 4.4); T.fond("#c4452f"); T.c = np.where((np.floor(a / (math.pi / 3)) % 2 == 0)[..., None], hexa("#e4dcc4"), T.c); T.b += 0.35; T.grain(0.03, 4, 3)
    R = lambda y, r_: ovale(9.0, y, 4.4, r_, r_, 8, 0.5)
    with o.si_ferme(): o.gaine([R(9.7, 0.9), R(8.9, 1.75), R(7.4, 2.2), R(6.0, 1.9)], ballon, D=4.5); o.bouchon(R(9.7, 0.9)[::-1], ballon, D=4.5)
    with o.si_ferme(), o.place(5.0, 6.0, 4.2, ry=24, rz=10): o.boite((-1.1, 0, -1.1), (1.1, 2.2, 1.1), None, "", a=(lambda T: cube_jeu(T, "A", "#b8432f"), {"D": 6}), g=(lambda T: cube_jeu(T, "B", "#3f6f9a"), {"D": 6}), d=(lambda T: cube_jeu(T, "C", "#5c8a4a"), {"D": 6}), h=(lambda T: cube_jeu(T, "D", "#d9a72c"), {"D": 6}))
    with o.place((x0 + x1) / 2, y1, z0, rx=-4): o.boite((-5.9, 0, -0.75), (5.9, 6.6, 0), b, "gdh", a=(lambda T: (int_(T), T.mettre(np.abs(T.rect(0.8, 0.8, T.w - 0.8, T.h_ - 0.8, 0.1)) - 0.08, "#4d6b7a", 0.6)), {"D": 4}), r=(b, {"D": 1.3}), D=4)
    with o.place(4.4, 0, 9.4, ry=12): ourson(o)
    with o.place(13.6, 0, 9.0, ry=-22): o.boite((-1.0, 0, -1.0), (1.0, 2.0, 1.0), None, "", a=(lambda T: cube_jeu(T, "E", "#5c8a4a"), {"D": 6}), g=(lambda T: cube_jeu(T, "F", "#d9a72c"), {"D": 6}), d=(lambda T: cube_jeu(T, "G", "#b8432f"), {"D": 6}), h=(lambda T: cube_jeu(T, "H", "#3f6f9a"), {"D": 6}))
    # petit camion de bois
    rouge = avec(peinture, "#b8432f", 3231, 0.0, 0.1); jaune = avec(peinture, "#d9a72c", 3232, 0.0, 0.1); roue = lambda T: (T.fond("#26282b"), T.mettre(T.disque(T.w / 2, T.h_ / 2, T.w * 0.22), "#d9d2c0", 1))
    with o.place(10.6, 0, 11.2, ry=-14):
        o.boite((-2.4, 0.55, -0.85), (1.0, 1.9, 0.85), jaune, "agdhr", D=5); o.boite((1.05, 0.55, -0.8), (2.3, 2.3, 0.8), rouge, "agdhr", D=5, a=(lambda T: (rouge(T), T.mettre(T.rect(0.3, 0.3, T.w - 0.25, 0.9, 0.05), "#22303a", 1)), {"D": 6}))
        for x in (-1.5, 1.5): o.boite((x - 0.55, 0, 0.8), (x + 0.55, 1.1, 1.1), avec(uni("#1b1c1e")), "gdh", a=(roue, {"D": 6}), D=3, cle="rouet")


# ------------------------------------------------------------------------------------------------ établi
@meuble("t2_etabli", (2, 1, 1), matiere="bois")
def t2_etabli(o):
    """Établi de ferme : étau, rabot, scie, copeaux ; caisse et pots sur la tablette du bas."""
    b = fil_bois("#93704a", "#664a2f", 3301, 0.8, 0.65, 0.2); x0, x1, z0, z1 = 0.8, 24.2, 0.6, 12.2; ac = avec(acier, "#9da2a3", 3302, "s", 0.5); fo = avec(fonte, "#48616e", 3303, 0.35)
    def plateau(T):
        bois(T, "#a07c52", "#705133", g=3304, planches=T.h_ / 3, contraste=0.6, use=0.6); T.crasse(0.25, 3305, 0.5, 0.0, (0.18, 0.13, 0.08)); a = np.random.default_rng(5)
        for _ in range(9): x, y, t = a.uniform(1, T.w - 1), a.uniform(1, T.h_ - 1), a.uniform(-0.5, 0.5); T.mettre(T.trait(x, y, x + 1.6 * math.cos(t), y + 1.6 * math.sin(t)) - 0.04, "#4a3521", 0.6)
        for x, y, r_ in ((15.4, 7.2, 1.3), (6.2, 3.4, 0.9)): T.mettre(T.disque(x, y, r_) + 0.5 * (bruit3(T.P, 1.2, 7, 2) - 0.5), "#3b2a1a", 0.45, doux=2.0)
    o.boite((x0 - 0.3, 12.0, z0), (x1 + 0.3, 13.5, z1 + 0.4), b, "agdr", D=3.6, h=(plateau, {"D": 3.6}), b=(b, {"D": 1.2})); o.boite((x0 - 0.3, 13.5, z0 - 0.1), (x1 + 0.3, 15.9, z0 + 0.6), b, "agdhr", D=3.4)
    for x in (x0, x1 - 1.9):
        o.boite((x, 0, z1 - 2.0), (x + 1.9, 12.0, z1), b, "agdr", D=3.4, cle="pied"); o.boite((x, 0, z0 + 0.2), (x + 1.9, 12.0, z0 + 2.0), b, "agd", D=2.6, cle="piedr"); o.boite((x + 0.4, 9.8, z0 + 2.0), (x + 1.5, 11.6, z1 - 2.0), b, "gd", D=2.4, cle="trav")
    o.boite((x0 + 1.9, 10.4, z1 - 1.0), (x1 - 1.9, 12.0, z1 - 0.3), b, "a", D=3.4)
    def tab(T): bois(T, "#86694a", "#5b4430", g=3307, planches=T.h_ / 4, contraste=0.6, use=0.5); poussiere(T, 0.35, 3308)
    o.boite((x0 + 0.3, 2.4, z0 + 0.6), (x1 - 0.3, 3.1, z1 - 0.5), b, "agd", D=3, h=(tab, {"D": 3}))
    # étau
    with o.place(4.4, 13.5, 10.6, ry=0):
        o.boite((-1.5, 0, -2.0), (1.5, 0.6, 1.4), fo, "agdh", D=4.5); o.boite((-1.0, 0.6, -1.6), (1.0, 1.5, 1.2), fo, "agdr", D=4.5); o.boite((-1.5, 1.3, -0.5), (1.5, 2.4, 0.2), fo, "agdhr", D=5); o.boite((-1.5, 1.3, 0.8), (1.5, 2.4, 1.6), fo, "agdhr", D=5); tube(o, (0, 1.6, 1.6), (0, 1.6, 2.9), 0.28, ac, 5, 4, "b"); o.boite((-1.3, 1.45, 2.4), (1.3, 1.75, 2.7), ac, "agdhb", D=5)
    # rabot, marteau, scie, copeaux
    with o.place(10.2, 13.5, 8.0, ry=-24):
        r_ = avec(bois, "#a5703c", "#7a4d26", g=3311, contraste=0.5, use=0.4); o.boite((-2.8, 0, -0.9), (2.8, 0.9, 0.9), r_, "agdhr", D=4.5); o.boite((0.0, 0.9, -0.6), (0.4, 2.1, 0.6), ac, "agdhr", D=4.5); o.boite((-2.3, 0.9, -0.35), (-1.4, 2.0, 0.35), r_, "agdhr", D=4.5)
    with o.place(20.4, 13.5, 9.6, ry=35): marteau(o)
    def scie(T): vide(T); h = T.h_; lame_ = T.poly([(3.0, h * 0.18), (T.w - 0.1, h * 0.52), (T.w - 0.1, h * 0.80), (3.0, h * 0.95)]); L = Copie(T); ac(L); k = (lame_ < 0) & ~((T.t > h * 0.95 - (T.s - 3) * 0.02 - 0.20 * np.abs((T.s * 2.2) % 1 - 0.5)) & (T.s > 3)); T.c = np.where(k[..., None], L.c, T.c); T.a = np.where(k, 1.0, 0.0); p_ = np.maximum(T.rect(0.2, h * 0.08, 3.5, h * 0.98, 0.5), -T.rect(1.0, h * 0.35, 2.5, h * 0.75, 0.3)); q = p_ < 0; L2 = Copie(T); bois(L2, "#8a5a30", "#5f3b1e", g=3313, contraste=0.5, use=0.4); T.c = np.where(q[..., None], L2.c, T.c); T.a = np.where(q, 1.0, T.a)
    ajouree(o.plan([(13.4, 13.62, 2.0), (22.6, 13.62, 3.4), (22.2, 13.62, 6.4), (13.0, 13.62, 5.0)], scie, D=5, ao=0.2))
    def copeaux(T): vide(T); a = np.random.default_rng(8); [(lambda d: (setattr(T, "c", np.where((d < 0)[..., None], hexa(("#d9b784", "#c9a26a", "#e2c899")[k % 3]) * a.uniform(0.85, 1.1), T.c)), setattr(T, "a", np.where(d < 0, 1.0, T.a))))(np.maximum(np.abs(np.hypot(T.s - x, T.t - y) - r1) - 0.14, np.cos(np.arctan2(T.t - y, T.s - x) - t) * -1 - 0.2)) for k in range(18) for x, y, r1, t in [(a.uniform(0.6, T.w - 0.6), a.uniform(0.5, T.h_ - 0.5), a.uniform(0.25, 0.5), a.uniform(0, 6.2))]]
    ajouree(o.plan([(8.0, 13.58, 9.4), (15.0, 13.58, 9.4), (15.0, 13.58, 12.4), (8.0, 13.58, 12.4)], copeaux, D=5, ao=0.0)); ajouree(o.plan([(8.6, 0.1, 9.0), (16.0, 0.1, 9.0), (16.0, 0.1, 13.6), (8.6, 0.1, 13.6)], copeaux, D=4, ao=0.0))
    # bocal de crayons et pinceaux
    with o.place(2.6, 13.5, 3.4): silhouettes(o, "pinceaux", 3.0, 2.4, lambda T, k: (peindre_corps(T, T.rect(0.6, T.h_ - 1.5, 2.2, T.h_, 0.1), "#a8b2ae", 1.4, 1.6, 0.25), [peindre_corps(T, T.trait(1.1 + 0.3 * i, T.h_ - 1.2, 0.5 + 0.8 * i, 0.3, 0.28), c, 1.4, 3.0) for i, c in enumerate(("#a5382b", "#d0a02c", "#3f6f9a"))]), ((0.0, 0),), 7)
    # tablette du bas : caisse de bois, pots
    pot_peinture(o, 4.6, 7.4, 1.5, 3.0, "#3f6a46", "", 3.1, 8, 10); pot_peinture(o, 7.8, 6.2, 1.5, 3.0, "#a03a2c", "", 3.1, 8, -30)
    with o.place(12.6, 3.1, 9.4, ry=4): petit_carton(o, 7.4, 4.2, 6.0, "chutes", "CHUTES", "#a98357", 3318, "ahgd")


# ------------------------------------------------------------------------------------------------ benne à ordures
@meuble("t1_benne", (2, 2, 1), matiere="metal")
def t1_benne(o):
    """Benne de rue en acier vert, deux couvercles rabattus au mur, pleine à ras bord ; un sac à côté."""
    V = "#3b5f49"; v = avec(peinture, V, 3401, 1.0, 0.25); x0, x1 = 4.2, 27.6; zb, zh = 11.4, 13.6; y0, y1 = 2.2, 17.6
    def face(T):
        v(T); [T.mettre(np.abs(T.s - x) - 0.45, None, haut=0.35, rond=0.3) for x in (0.6, T.w * 0.27, T.w * 0.5, T.w * 0.73, T.w - 0.6)]; T.mettre(T.t - 0.9, None, haut=0.3, rond=0.3); T.mettre(np.abs(T.t - 0.95) - 0.08, "#1d2f25", 0.7)
        T.texte("DÉCHETS", T.w * 0.385, T.h_ * 0.30, 1.35, "#d5d2c2", force=0.75, etire=0.92); T.c = mel(T.c, hexa("#7a4a28"), 0.85 * lisse(3.2, 0.2, T.h_ - T.t) * lisse(0.42, 0.62, bruit3(T.P, 0.8, 3403, 4))); bombe(T, [(T.w * 0.60, T.h_ * 0.66), (T.w * 0.68, T.h_ * 0.42), (T.w * 0.72, T.h_ * 0.68), (T.w * 0.80, T.h_ * 0.44), (T.w * 0.84, T.h_ * 0.62), (T.w * 0.95, T.h_ * 0.55)], 0.62, "#c9c2ae", 9); impacts(T, 3, 4, 2.0, 0.2)
    def flanc(T): v(T); T.mettre(np.abs(T.t - 0.95) - 0.08, "#1d2f25", 0.7); d = T.rect(2.6, T.h_ * 0.36, T.w - 2.6, T.h_ * 0.62, 0.2); T.mettre(d, "#2c4737", 1, haut=0.5, rond=0.2); T.mettre(np.abs(d) - 0.06, "#14211a", 0.8); T.c = mel(T.c, hexa("#7a4a28"), 0.8 * lisse(3.0, 0.2, T.h_ - T.t) * lisse(0.42, 0.62, bruit3(T.P, 0.8, 3404, 4)))
    o.plan([(x0, y1, zh), (x1, y1, zh), (x1, y0, zb), (x0, y0, zb)], face, D=4.2); fa = o.plan([(x0, y1, 0.5), (x0, y1, zh), (x0, y0, zb), (x0, y0, 0.5)], flanc, "flanc", 3.2); o.plan([(x1, y1, zh), (x1, y1, 0.5), (x1, y0, 0.5), (x1, y0, zb)], flanc, "flancd", 3.2); o.plan([(x1, y1, 0.5), (x0, y1, 0.5), (x0, y0, 0.5), (x1, y0, 0.5)], v, D=1.2)
    for s, x in ((-1, x0), (1, x1)): a, b = sorted((x, x + s * 0.8)); o.boite((a, 10.0, 3.4), (b, 12.6, 10.4), v, "ah" + ("g" if s < 0 else "d"), D=3.4, cle="poche%d" % s)
    def bord(T): v(T); T.a = np.minimum(T.a, 1 - T.m(T.rect(0.9, 0.9, T.w - 0.9, T.h_ - 0.9), 0.1))
    ajouree(o.plan([(x0 - 0.3, y1, 0.3), (x1 + 0.3, y1, 0.3), (x1 + 0.3, y1, zh + 0.3), (x0 - 0.3, y1, zh + 0.3)], bord, D=3.2)); o.boite((x0 - 0.3, y1 - 1.0, zh), (x1 + 0.3, y1, zh + 0.3), v, "agd", D=3.6)
    dedans_boite(o, x0 + 0.5, 14.6, 1.0, x1 - 0.5, y1, zh - 0.5, lambda T: (v(T), setattr(T, "c", T.c * 0.45)), 1.6)
    def ordures(T):
        T.fond("#24221e"); r = np.random.default_rng(51)
        for k in range(60): a, cx, cy, u, w = r.uniform(0, 3.1), r.uniform(0, T.w), r.uniform(0, T.h_), r.uniform(0.6, 2.0), r.uniform(0.5, 1.4); x, y = (T.s - cx) * math.cos(a) + (T.t - cy) * math.sin(a), -(T.s - cx) * math.sin(a) + (T.t - cy) * math.cos(a); d = np.maximum(np.abs(x) - u, np.abs(y) - w); T.c *= (1 - 0.4 * np.exp(-np.maximum(d, 0) / 0.3) * (d > 0))[..., None]; T.mettre(d, ("#a98357", "#c9c3b2", "#1d1f21", "#8f7a5c", "#3f6f9a", "#1d1f21", "#a8322a", "#b9bcbe")[int(r.integers(8))], 1, haut=0.35, rond=0.3)
    o.plan([(x0 + 0.5, 15.6, 1.0), (x1 - 0.5, 15.6, 1.0), (x1 - 0.5, 15.6, zh - 0.5), (x0 + 0.5, 15.6, zh - 0.5)], ordures, D=3, ao=0.5)
    sac_poubelle(o, 9.4, 7.0, 4.0, 8.4, 11, ry=20, y=14.4); sac_poubelle(o, 16.0, 6.4, 4.4, 9.6, 12, "#33383b", ry=70, y=14.6)
    with o.place(22.6, 14.8, 7.4, ry=-22, rz=-12): o.boite((-3.2, 0, -2.6), (3.2, 5.0, 2.6), avec(carton, KRAFT, 3410, 0.2), "agdhr", D=3, a=(lambda T: (carton(T, KRAFT, 3410, 0.2), T.mettre(np.abs(T.s - T.w / 2) - 0.45, "#c0a067", 0.6), T.texte("VERRE", T.w / 2, T.h_ * 0.6, 1.0, "#3a2a18", force=0.8)), {"D": 4}))
    # couvercles
    for i, (xa, xb, a) in enumerate(((x0 - 0.2, 15.7, -3), (16.1, x1 + 0.2, -6))):
        def dessous(T, i=i): plastique(T, "#2c4034", 3412 + i, 0.2, 0.3); [T.mettre(np.abs(T.s - T.w * q) - 0.35, None, haut=0.3, rond=0.3) for q in (0.2, 0.5, 0.8)]; T.mettre(np.abs(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6, 0.3)) - 0.16, "#1b2a21", 0.7); T.crasse(0.4, 3414 + i, 0.7, 0.6, (0.32, 0.28, 0.20)); T.usure("#5f7a68", 0.5, 0.14, 3416, 1.4)
        with o.place((xa + xb) / 2, y1 - 0.2, 2.2, rx=a): w = (xb - xa) / 2; o.boite((-w, 0, -0.55), (w, 14.0, 0.15), avec(plastique, "#33493c", 3417, 0.2, 0.5), "gdh", a=(dessous, {"D": 3.4}), r=(avec(plastique, "#33493c", 3417, 0.2, 0.5), {"D": 1.2}), D=3)
    # roues
    def galet(T): caoutchouc(T); T.mettre(T.disque(T.w / 2, T.h_ / 2, T.w * 0.24), "#7d7f7c", 1, haut=0.2, rond=0.1)
    for x in (6.0, 24.8):
        o.boite((x - 0.9, 1.9, 8.6), (x + 0.9, 2.4, 10.8), FERRAILLE, "agd", D=3, cle="platine"); o.cylindre((x - 0.45, 1.05, 9.7), (1, 0, 0), [(1.05, 0.9), (1.05, 0)], 7, avec(caoutchouc), cle="galet", haut=galet, bas=galet, D=4, plein=False)
    o.boite((x0 + 0.6, 0.2, 1.4), (x1 - 0.6, 2.2, 7.6), avec(uni("#15181a")), "agd", D=0.8)
    sac_poubelle(o, 29.0, 10.4, 2.9, 9.4, 13, ry=-30)
    with o.place(11.0, 0, 13.4, ry=20): boite_couchee(o, 1)


# ------------------------------------------------------------------------------------------------ pneus
def pneu_flanc(r, trou, jante=False):
    def f(T):
        c = T.w / 2; d = np.hypot(T.s - c, T.t - T.h_ / 2); T.fond("#25262a"); T.grain(0.06, 3, 3501, 3); T.mettre(np.abs(d - r * 0.93) - 0.12, "#17181a", 0.8, haut=-0.12, rond=0.1); T.mettre(np.abs(d - r * 0.76) - 0.07, "#3d3f44", 0.9, haut=0.12, rond=0.08); a = np.arctan2(T.t - T.h_ / 2, T.s - c); T.mettre(np.maximum(np.abs(d - r * 0.84) - 0.18, np.sin(a * 22) * np.cos(a * 3 + 1) * -1 + 0.35), "#4a4c50", 0.6); T.c = mel(T.c, hexa("#7d705a"), 0.35 * lisse(0.5, 0.8, bruit3(T.P, 0.5, 3503, 3))); T.a = np.minimum(T.a, 1 - T.m(d - trou, 0.1) if trou else 1)
        T.a = np.where(d < trou, 0.0, T.a)
    return f


@meuble("t1_pneus", (1, 1, 1), matiere="tissu")
def t1_pneus(o):
    """Pile de pneus usés, un autre appuyé derrière ; de l'eau croupie dedans."""
    def gomme(T, g=3511): T.fond("#303134"); T.grain(0.07, 3, g, 3); T.c = mel(T.c, hexa("#80745f"), 0.34 * lisse(0.46, 0.8, bruit3(T.P, 0.45, g + 2, 3)))
    def bande_(T):
        gomme(T); y = T.t if T.n[1] > 0.02 else T.h_ - T.t; T.mettre(np.where((T.s * 0.85 + y * 0.75) % 1.0 < 0.15, np.abs(y - T.h_ * 0.62) - T.h_ * 0.36, 1.0), "#141517", 0.8, haut=-0.2, rond=0.05); T.mettre(T.h_ - 0.10 - y, "#141517", 0.7); T.c *= (0.62 + 0.38 * lisse(0.0, 0.5, y))[..., None]
    def bande_t(T): gomme(T, 3515); T.mettre(np.where((T.s * 0.85 + T.t * 0.75) % 1.0 < 0.15, -1.0, 1.0), "#141517", 0.8, haut=-0.2, rond=0.05); T.ombre_bord(0.2, 0.4)
    r, h, N = 5.25, 2.5, 12
    for i, (dx, dz) in enumerate(((0, 0), (0.25, -0.2), (-0.2, 0.15), (0.1, 0.0))):
        o.cylindre((5.6 + dx, i * h, 9.9 + dz), (0, 1, 0), [(r * 0.955, h), (r, h * 0.5), (r * 0.955, 0)], N, bande_, cle="bande", D=4, dep=0.26 * i, garder=lambda k: k not in (6,)); q = r * 0.955 + 0.05; x, y, z = 5.6 + dx, (i + 1) * h - 0.01, 9.9 + dz
        o.plan([(x - q, y, z - q), (x + q, y, z - q), (x + q, y, z + q), (x - q, y, z + q)], polygone(pneu_flanc(r, 2.8 if i == 3 else 0), r * 0.955, N, 0.26 * i), ("fl", i == 3, i), 5 if i == 3 else 2)
    # dedans du pneu du haut, eau croupie
    C = np.array([5.7, 0, 9.9]); n = 8; pt = lambda k, y: (C[0] + 2.95 * math.sin(2 * math.pi * k / n), y, C[2] + 2.95 * math.cos(2 * math.pi * k / n)); noir = lambda T: (caoutchouc(T, "#1a1b1d"), T.ombre_bord(0.2, 0.6))
    for k in range(n): o.plan([pt(k + 1, 10.0), pt(k, 10.0), pt(k, 7.0), pt(k + 1, 7.0)], noir, "ded", 2.4, ao=0.5)
    def eau(T): T.fond("#363c2f"); T.c *= (0.8 + 0.4 * bruit3(T.P, 0.7, 3517, 3))[..., None]; T.c = mel(T.c, hexa("#8a9a92"), 0.5 * lisse(0.6, 0.7, bruit3(T.P, 0.35, 3518, 2))); T.b += 0.5; feu = np.hypot((T.s - T.w * 0.62) / 0.7, (T.t - T.h_ * 0.4) / 0.35) - 1; T.mettre(feu, "#8a6a2f", 1)
    o.plan([(2.8, 7.6, 7.0), (8.6, 7.6, 7.0), (8.6, 7.6, 12.8), (2.8, 7.6, 12.8)], eau, D=3, ao=0.4)
    # pneu dressé contre le mur
    with o.place(11.0, 4.9, 1.0, rx=-13, rz=8):
        o.cylindre((0, 0, 0), (0, 0, 1), [(4.7, 2.6), (4.95, 1.3), (4.7, 0)], N, bande_t, cle="bande2", D=3.6, avant=(0, -1, 0), garder=lambda k: k not in (0, 11)); q = 4.75; o.plan([(-q, q, 2.6), (q, q, 2.6), (q, -q, 2.6), (-q, -q, 2.6)], polygone(pneu_flanc(4.95, 2.7), 4.7, N), "fdev", 5)
        for k in range(n): a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; o.plan([(2.85 * math.sin(a0), 2.85 * math.cos(a0), 0.2), (2.85 * math.sin(a0), 2.85 * math.cos(a0), 2.58), (2.85 * math.sin(a1), 2.85 * math.cos(a1), 2.58), (2.85 * math.sin(a1), 2.85 * math.cos(a1), 0.2)], noir, "ded2", 2.2, ao=0.5)
    ajouree(o.plan([(9.6, 0.1, 6.6), (15.4, 0.1, 6.6), (15.4, 0.1, 12.0), (9.6, 0.1, 12.0)], lambda T: feuilles_mortes(T, 3520), D=4, ao=0.2))


def polygone(p, r, N, dep=0.0):
    """Garde le dessin dans le polygone à N côtés du bout d'un objet tourné."""
    def f(T):
        p(T); x, y = T.s - T.w / 2, T.t - T.h_ / 2; d = np.max([x * math.sin(dep + 2 * math.pi * k / N) + y * math.cos(dep + 2 * math.pi * k / N) for k in range(N)], 0); T.a = np.where(d > r * math.cos(math.pi / N) * 1.01 + 0.10, 0.0, T.a)
    return f


def feuilles_mortes(T, g=1, n=20):
    vide(T); a = np.random.default_rng(g); T.c[:] = hexa("#6d4a26")
    for i in range(n): x, y, t = a.uniform(0.6, T.w - 0.6), a.uniform(0.6, T.h_ - 0.6), a.uniform(0, 3.1); u, w = (T.s - x) * math.cos(t) + (T.t - y) * math.sin(t), -(T.s - x) * math.sin(t) + (T.t - y) * math.cos(t); k = np.hypot(u / 0.75, w / 0.38) < 1; T.c = np.where(k[..., None], hexa(("#6d4a26", "#84602f", "#5b5a2c", "#8a5426")[i % 4]) * a.uniform(0.8, 1.15), T.c); T.a = np.where(k, 1.0, T.a)


# ------------------------------------------------------------------------------------------------ casiers de bouteilles
def casier_bois(o, w, h, p, coul, nom, goulots=True):
    """Casier de bois peint à claire-voie, plein de bouteilles ; centre au sol."""
    b = lambda T: (peinture(T, coul, 3601, 0.0, 0.2), T.usure("#b99a6c", 0.9, 0.25, 3602, 1.2)); C = ("#3a5430", "#46301c", "#34503a", "#4f3820", "#2f4a3f")
    def paroi(T):
        n = max(2, round(T.w / 1.5)); T.fond("#17120d")
        for i in range(n): cx = (i + 0.5) * T.w / n; peindre_corps(T, T.rect(cx - 0.62, 0.2, cx + 0.62, T.h_, 0.1), C[(i * 2 + int(T.w)) % 5], cx, 1.3, 0.22); T.mettre(T.rect(cx - 0.60, T.h_ * 0.42, cx + 0.60, T.h_ * 0.72), "#d9cfb0", 0.9)
        T.a[:] = 1; [pose_planche(T, b, T.rect(-1, y, T.w + 1, y + 0.85)) for y in (0.0, T.h_ * 0.45, T.h_ - 0.85)]; [pose_planche(T, b, T.rect(x, -1, x + 0.6, T.h_ + 1)) for x in (0.0, T.w - 0.6)]
    def dessus(T):
        T.fond("#15100b"); nx, ny = max(2, round(T.w / 1.5)), max(2, round(T.h_ / 1.5)); [(T.mettre(T.disque((i + 0.5) * T.w / nx, (j + 0.5) * T.h_ / ny, 0.62), C[(i * 2 + j) % 5], 1, haut=0.3, rond=0.5), T.mettre(T.disque((i + 0.5) * T.w / nx, (j + 0.5) * T.h_ / ny, 0.24), ("#8f7630", "#6d2a24", "#5d6163")[(i + 2 * j) % 3], 1, haut=0.2, rond=0.2)) for i in range(nx) for j in range(ny)]; T.mettre(-T.rect(0.4, 0.4, T.w - 0.4, T.h_ - 0.4), coul, 1, haut=0.2)
    def cols(T, k):
        n = max(2, round(T.w / 1.5))
        for i in range(n):
            if (i * 7 + k * 3 + len(nom)) % 5 == 0: continue
            cx, c = (i + 0.5) * T.w / n, C[(i * 2 + k) % 5]; peindre_corps(T, T.poly([(cx - 0.21, 0.3), (cx + 0.21, 0.3), (cx + 0.23, T.h_ * 0.62), (cx + 0.58, T.h_), (cx - 0.58, T.h_), (cx - 0.23, T.h_ * 0.62)]), c, cx, 1.0, 0.25); peindre_corps(T, T.rect(cx - 0.25, 0.05, cx + 0.25, 0.42, 0.05), ("#8f7630", "#6d2a24", "#5d6163")[(i + k) % 3], cx, 0.5, 0.15)
    with o.piece("casier" + nom):
        pa = (paroi, {"D": 5}); o.boite((-w / 2, 0, -p / 2), (w / 2, h, p / 2), None, "", a=pa, r=(paroi, {"D": 1.5}), g=pa, d=pa); o.plan([(-w / 2, h - 0.3, -p / 2), (w / 2, h - 0.3, -p / 2), (w / 2, h - 0.3, p / 2), (-w / 2, h - 0.3, p / 2)], dessus, D=4)
        if goulots: [ajouree(o.plan([(-w / 2 + 0.3, h + 1.7, z), (w / 2 - 0.3, h + 1.7, z), (w / 2 - 0.3, h - 0.3, z), (-w / 2 + 0.3, h - 0.3, z)], (lambda T, k=k: (vide(T), cols(T, k))), D=6, double=True, ao=0.0)) for k, z in enumerate((p * 0.34, 0.0, -p * 0.34))]


@meuble("t2_caisse_bouteilles", (1, 1, 1), matiere="bois")
def t2_caisse_bouteilles(o):
    """Trois casiers de bois vert pleins de bouteilles ; une a roulé, une autre s'est brisée."""
    V = "#527a55"
    with o.place(4.7, 0, 3.5, ry=3): casier_bois(o, 6.4, 3.4, 5.4, V, "a")
    with o.place(11.4, 0, 3.4, ry=-2): casier_bois(o, 6.4, 3.4, 5.4, V, "bb")
    with o.place(7.7, 4.6 - 1.15, 3.3, ry=-5): casier_bois(o, 6.4, 3.4, 5.4, V, "ccc")
    with o.place(13.6, 0.72, 8.2, ry=24): bouteille(o, "#3f5a34", couchee=True, h=5.0)
    def tessons(T):
        vide(T); r = np.random.default_rng(17)
        for _ in range(15): x, y, a = r.uniform(0.6, T.w - 0.6), r.uniform(0.5, T.h_ - 0.5), r.uniform(0, 6.2); d = T.poly([(x + r.uniform(0.35, 0.8) * math.cos(a + q), y + r.uniform(0.25, 0.65) * math.sin(a + q)) for q in (0, 2.2, 4.1)]); k = d < 0; T.c = np.where(k[..., None], hexa("#4d6f41") * r.uniform(0.75, 1.4), T.c); T.a = np.where(k, 1.0, T.a)
    ajouree(o.plan([(3.6, 0.1, 6.6), (9.6, 0.1, 6.6), (9.6, 0.1, 10.2), (3.6, 0.1, 10.2)], tessons, D=5, ao=0.0))


# ------------------------------------------------------------------------------------------------ étal de marché
@meuble("t1_etal_marche", (2, 1, 1), matiere="bois")
def t1_etal_marche(o):
    """Étal de marché abandonné : toile rayée déchirée, cagettes de fruits pourris, ardoise, balance."""
    b = fil_bois("#9d8056", "#6f5636", 3701, 0.7, 0.65, 0.25); x0, x1, z0, z1, yh = 1.4, 30.6, 0.8, 13.6, 13.4
    def plateau(T): bois(T, "#a5875c", "#75593a", g=3702, planches=T.h_ / 4, contraste=0.6, use=0.6); T.crasse(0.3, 3703, 0.6, 0.0, (0.22, 0.18, 0.10)); poussiere(T, 0.2, 3704)
    o.boite((x0, 12.7, z0), (x1, yh, z1), b, "agdr", D=3, h=(plateau, {"D": 3.2}))
    for x, s in ((4.6, 1), (27.4, -1)):
        for za, zb in ((3.2, 0.9), (10.6, 13.0)): o.barre((x, 12.8, za), (x, 0, zb), 0.95, 0.95, b, "ahrb", haut=(1, 0, 0), D=3, cle="treteau%d" % (za > 5))
        o.barre((x, 4.4, 1.9), (x, 4.4, 12.2), 0.7, 0.7, b, "ahr", D=2.6, cle="entretoise")
    def raye(T):
        x = T.P[..., 0] if abs(T.n[0]) < 0.7 else T.P[..., 2]; T.fond("#cfc7b2"); T.c = np.where((np.abs((x / 3.0) % 1 - 0.5) < 0.25)[..., None], hexa("#4b7390"), T.c); q = bruit3(T.P, (0.5, 0.22, 0.5), 3711, 3); T.h += 0.6 * q; T.c *= (0.84 + 0.28 * q)[..., None]; T.trame(0.02); T.crasse(0.28, 3712, 0.8, 0.6, (0.32, 0.27, 0.17))
    def tombe(T):
        raye(T); x, y = T.P[..., 0], T.P[..., 1]; u = x if abs(T.n[0]) < 0.7 else T.P[..., 2] + 40; bas = 4.6 + 1.0 * np.sin(u * 0.7) + 2.6 * (bruit3(P3(u * 1.4, 0 * u, 5), 1, 3713, 3) - 0.5); T.mettre(np.abs(y - bas - 0.35) - 0.10, "#8a8370", 0.6)
        fente = np.abs(u - 22.6 + 0.6 * np.sin(y * 1.1)) - np.clip(12.0 - y, 0, 9) * 0.36 - 0.5 * (bruit3(P3(0 * y, y * 1.6, 7), 1, 3714, 2) - 0.5); T.mettre(np.abs(fente - 0.15) - 0.12, "#8a8370", 0.6); T.a = np.where((y < bas) | ((fente < 0) & (y < 12.0)), 0.0, 1.0)
    X = np.linspace(x0 - 0.3, x1 + 0.3, 8); Z = [13.9, 14.5, 13.8, 14.6, 13.9, 14.4, 13.8, 14.3]
    def pan(q, D, double=False): f = ajouree(o.plan(q, tombe, D=D, double=double, ao=0.5)); f.exact = np.array(q, float)          # coins exacts : la toile ne passe pas derrière le plateau
    for i in range(7): pan([(X[i], 13.5, z1 + 0.15), (X[i + 1], 13.5, z1 + 0.15), (X[i + 1], 3.2, Z[i + 1]), (X[i], 3.2, Z[i])], 3.4, i in (4, 5, 6))
    for x, s in ((x0 - 0.3, -1), (x1 + 0.3, 1)): q = [(x, 13.5, 0.9), (x, 13.5, z1 + 0.15), (x + s * 0.4, 3.2, Z[0 if s < 0 else 7]), (x + s * 0.3, 3.2, 0.7)]; pan(q if s < 0 else [q[1], q[0], q[3], q[2]], 3)
    # cagettes
    def fruits(T, C, g):
        T.fond("#2a2116"); r = np.random.default_rng(g)
        for j in range(int(T.h_ / 1.25) + 1):
            for i in range(int(T.w / 1.35) + 1): x, y = (i + 0.5 * (j % 2)) * 1.35 + r.uniform(-0.15, 0.15), j * 1.25 + r.uniform(-0.15, 0.15); d = T.disque(x, y, r.uniform(0.58, 0.72)); T.c *= (1 - 0.4 * np.exp(-np.maximum(d, 0) / 0.2) * (d > 0))[..., None]; T.mettre(d, C[int(r.integers(len(C)))], 1, haut=0.5, rond=0.6)
        T.c = mel(T.c, hexa("#4a3a22"), 0.55 * lisse(0.55, 0.75, bruit3(T.P, 0.7, g + 1, 3)))
    def cagette(o, w, h, p, coul, C, nom, g, plastique_=False):
        pa = avec(plastique, coul, g + 5, 0.2, 0.4) if plastique_ else fil_bois(coul, "#8a6d44", g + 5, 0.5, 0.5, 0.2)
        def lat(T): vide(T); [pose_planche(T, pa, T.rect(-1, y, T.w + 1, y + h * 0.26)) for y in (0.0, h * 0.37, h * 0.74)]; [pose_planche(T, pa, T.rect(x, -1, x + 0.6, T.h_ + 1)) for x in (0.0, T.w / 2 - 0.3, T.w - 0.6)]
        with o.piece("cagette" + nom):
            ajouree(o.plan([(-w / 2, h, p / 2), (w / 2, h, p / 2), (w / 2, 0, p / 2), (-w / 2, 0, p / 2)], lat, "av", 5)); ajouree(o.plan([(w / 2, h, -p / 2), (-w / 2, h, -p / 2), (-w / 2, 0, -p / 2), (w / 2, 0, -p / 2)], lat, "ar", 2, double=False))
            for s in (-1, 1): q = [(s * w / 2, h, -p / 2), (s * w / 2, h, p / 2), (s * w / 2, 0, p / 2), (s * w / 2, 0, -p / 2)]; ajouree(o.plan(q if s < 0 else [q[1], q[0], q[3], q[2]], lat, "co%d" % s, 4))
            o.plan([(-w / 2 + 0.1, h * 0.72, -p / 2 + 0.1), (w / 2 - 0.1, h * 0.72, -p / 2 + 0.1), (w / 2 - 0.1, h * 0.72, p / 2 - 0.1), (-w / 2 + 0.1, h * 0.72, p / 2 - 0.1)], lambda T: fruits(T, C, g), "dessus", 4.4); o.plan([(-w / 2 + 0.1, h * 0.72, p / 2 - 0.12), (w / 2 - 0.1, h * 0.72, p / 2 - 0.12), (w / 2 - 0.1, 0, p / 2 - 0.12), (-w / 2 + 0.1, 0, p / 2 - 0.12)], lambda T: fruits(T, C, g + 2), "dedans", 3)
    with o.place(6.4, yh, 6.4, ry=5): cagette(o, 8.6, 2.6, 6.4, "#c2a472", ("#b8432f", "#a03a2c", "#c4682f", "#7a5a2c"), "pommes", 3731)
    with o.place(16.4, yh, 5.6, ry=-7): cagette(o, 7.4, 2.4, 5.6, "#3f7050", ("#d9a72c", "#c98a2c", "#a8772f"), "citrons", 3741, True)
    with o.place(12.8, 0, 8.2, ry=9): cagette(o, 8.4, 3.0, 6.0, "#3f5f86", ("#6f8f3f", "#5c7a36", "#8a9a4a", "#6a5a2c"), "choux", 3751, True)
    # balance, ardoise
    ro = avec(peinture, "#a5382b", 3761, 0.6, 0.15); ino = avec(acier, "#b3b7b7", 3762, "s", 0.5)
    def cad(T): ro(T); cadran(T, T.w / 2, T.h_ * 0.52, T.w * 0.30, 0.15)
    with o.place(24.4, yh, 5.4, ry=-10): o.boite((-2.0, 0, -1.6), (2.0, 1.2, 1.6), ro, "agdhr", D=4, a=(cad, {"D": 6})) ; o.boite((-2.6, 1.7, -2.0), (2.6, 2.15, 2.0), ino, "agdhr", D=4); o.boite((-0.5, 1.2, -0.5), (0.5, 1.7, 0.5), ino, "agd", D=3)
    def ard(T): T.fond("#26302c"); T.grain(0.08, 3, 3765); T.mettre(-T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.35), "#a98a5c", 1, haut=0.1); T.texte("2 POUR 1", T.w / 2, T.h_ * 0.36, 0.72, "#dcd9cc", force=0.8, etire=0.85); T.mettre(T.trait(T.w * 0.25, T.h_ * 0.66, T.w * 0.72, T.h_ * 0.62) - 0.07, "#dcd9cc", 0.7)
    with o.place(28.0, yh, 10.6, rx=-16, ry=-14): o.boite((-2.1, 0, -0.15), (2.1, 2.5, 0.15), avec(uni("#8a6d44")), "gdhr", a=(ard, {"D": 7}), D=4)
    ajouree(o.plan([(17.0, 0.1, 13.0), (26.0, 0.1, 13.0), (26.0, 0.1, 15.9), (17.0, 0.1, 15.9)], lambda T: (feuilles_mortes(T, 3770, 9), [T.__setattr__("c", np.where((T.disque(x, y, 0.6) < 0)[..., None], hexa(c) * (0.7 + 0.5 * np.sqrt(np.clip(1 - (np.hypot(T.s - x, T.t - y) / 0.6) ** 2, 0, 1)))[..., None], T.c)) or T.__setattr__("a", np.where(T.disque(x, y, 0.6) < 0, 1.0, T.a)) for x, y, c in ((2.0, 1.2, "#a03a2c"), (4.6, 2.0, "#c98a2c"), (6.8, 1.0, "#a03a2c"))]), D=5, ao=0.2))


# ------------------------------------------------------------------------------------------------ buffet et vaisselier
def pile_assiettes(o, n=5, r=1.7, coul="#dcd8c9", g=0):
    def p(T): faience(T, coul, 3801, 0.2, 0.4); T.mettre(np.abs((T.t / T.h_ * n) % 1 - 0.95) - 0.12, "#6a6558", 0.7) if T.h_ < 3 else None
    def d(T): faience(T, coul, 3802, 0.2, 0.4); q = T.disque(T.w / 2, T.h_ / 2, 0); T.mettre(np.abs(q - T.w * 0.42) - 0.09, "#4b6f93", 0.85); T.mettre(np.abs(q - T.w * 0.30) - 0.06, "#8f8a7a", 0.6, haut=-0.1); T.mettre(np.abs(q - T.w * 0.12) - 0.10 + 0.08 * np.sin(5 * np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2)), "#4b6f93", 0.8)
    with o.piece("assiettes%d%d" % (n, g)): o.cylindre((0, 0, 0), (0, 1, 0), [(r, 0.3 * n), (r * 0.94, 0)], 8, p, haut=d, D=5, plein=False)


def assiettes_debout(T, n, C=("#4b6f93", "#8a3a32", "#4b6f93"), r=1.55):
    """Rangée d'assiettes dressées, une manquante."""
    vide(T); p = T.w / n
    for i in range(n):
        if (i * 5 + int(T.w * 3)) % 7 == 0: continue
        x, y = p * (i + 0.5), T.h_ - r - 0.05; q = np.hypot(T.s - x, T.t - y); d = q - r; k = T.m(d, 0.2); T.c = mel(T.c, hexa("#ddd9cb") * (0.92 + 0.12 * lisse(1.0, -1.0, (T.t - y) / r))[..., None], k); T.a = np.maximum(T.a, k); T.mettre(np.abs(q - r * 0.80) - 0.13, C[i % len(C)], 0.85 * 1.0); T.mettre(np.abs(q - r * 0.56) - 0.05, "#a29d8c", 0.7); a = np.arctan2(T.t - y, T.s - x); T.mettre(q - r * (0.24 + 0.08 * np.cos(a * 6)), C[(i + 1) % len(C)], 0.8); T.a = np.where((T.a > 0.5) & (d < 0.02), 1.0, np.where(k > 0.4, 1.0, T.a))
    if n > 3: T.mettre(T.poly([(p * 1.5 - 0.3, T.h_ - 3.2), (p * 1.5 + 0.5, T.h_ - 2.2), (p * 1.5 + 0.1, T.h_ - 1.3)]) + 9, "#000000", 0)


@ouvrable("t2_buffet", (2, 1, 1), matiere="bois")
def t2_buffet(o):
    """Buffet de cuisine vert amande, une porte et un tiroir ouverts ; piles d'assiettes, torchon, assiette cassée."""
    V = "#8ba287"
    def v(T): T.fond(V); voile(T, 0.12, 3811, 0.25); T.usure("#8b6b47", 0.95, 0.26, 3812, 1.1); T.c = mel(T.c, hexa("#c8c3a8"), 0.7 * lisse(0.73, 0.77, bruit3(T.P, 0.8, 3813, 4))); T.crasse(0.18, 3814, 0.5, 0.9, (0.25, 0.22, 0.14)); T.b += 0.08
    p = fil_bois("#8a6540", "#5a3d25", 3815, 0.6); n = lambda T: (bois(T, "#5a4630", "#3b2c1d", g=3816, contraste=0.4, use=0), T.ombre_bord(0.28, 1.0)); x0, x1, z0, z1, y1 = 0.7, 22.9, 0.5, 9.2, 13.4
    fl = (lambda T: (v(T), moulure(T, 1.0, 1.0, T.w - 1.0, T.h_ - 1.6, "#3d3f30")), {"D": 3.4}); o.boite((x0, 1.2, z0), (x1, y1, z1), None, "", g=fl, d=fl, r=(v, {"D": 1.2}))
    def face(T):
        v(T); T.a = np.minimum(T.a, 1 - T.m(T.rect(T.w - 14.6, 4.4, T.w - 7.9, 11.2), 0.1)); T.mettre(np.abs(T.rect(T.w - 14.6, 4.4, T.w - 7.9, 11.2)) - 0.12, "#33301f", 0.7)
        for a, b in ((0.7, 7.1), (T.w - 7.4, T.w - 0.7)): rainure(T, T.rect(a, 4.4, b, 11.2, 0.05), 0.14, 0.7); moulure(T, a + 1.0, 5.4, b - 1.0, 10.2, "#3d3f30")
        for a, b in ((0.7, 7.1), (7.8, 14.4), (T.w - 7.0, T.w - 0.7)): rainure(T, T.rect(a, 0.7, b, 3.7, 0.05), 0.14, 0.7); T.mettre(T.rect((a + b) / 2 - 0.5, 1.9, (a + b) / 2 + 0.5, 2.5, 0.25), "#a48c4e", 1, haut=0.35, rond=0.2, brillant=0.4)
        for x in (6.4, T.w - 6.8): T.mettre(T.disque(x, 7.8, 0.42), "#a48c4e", 1, haut=0.35, rond=0.3, brillant=0.4)
    ajouree(o.plan([(x0, y1, z1), (x1, y1, z1), (x1, 1.2, z1), (x0, 1.2, z1)], face, D=4))
    def plan_t(T): bois(T, "#93704a", "#664a2f", g=3818, planches=T.h_ / 4, contraste=0.55, use=0.5); poussiere(T, 0.2, 3819); T.mettre(T.disque(15.6, 5.2, 1.6) + 0.4 * (bruit3(T.P, 1.0, 5, 2) - 0.5), "#4a3521", 0.35, doux=2.0)
    o.boite((x0 - 0.5, y1, 0.3), (x1 + 0.5, y1 + 0.9, z1 + 0.7), p, "agdr", h=(plan_t, {"D": 3.6}), D=3.8)
    # case ouverte
    xa, xb = x1 - 14.6, x1 - 7.9; cavite(o, xa - 0.1, 2.0, 1.4, xb + 0.1, 9.2, z1 - 0.05, n, "rgdb", 2.4); o.boite((xa, 5.5, 1.5), (xb, 5.95, 8.0), p, "ah", D=3)
    with o.si_ferme(), o.place(xa + 2.0, 2.05, 5.4): pile_assiettes(o, 6, 1.65)
    with o.si_ferme(), o.place(xa + 3.8, 2.05, 7.0): silhouettes(o, "epices", 2.6, 2.8, lambda T, k: [peindre_corps(T, T.rect(0.1 + 1.3 * i, 0.6, 1.2 + 1.3 * i, T.h_, 0.15), c, 0.65 + 1.3 * i, 1.2, 0.25) or peindre_corps(T, T.rect(0.2 + 1.3 * i, 0.1, 1.1 + 1.3 * i, 0.8, 0.1), "#a5382b", 0.65 + 1.3 * i, 1.0) for i, c in enumerate(("#b5762f", "#6f7f36"))], ((-0.5, 0),), 7)
    with o.si_ferme(), o.place(xa + 0.4, 5.95, 7.4): bocaux_maison(o, "bocaux_c", 3, 5.8, 3.0, 5)
    with o.place(xb, 2.2, z1 + 0.05, ry=o.ouv(37, 82)):
        w = xb - xa - 0.2; o.boite((-w, 0, 0), (0, 6.8, 0.55), v, "gh", a=(lambda T: (v(T), moulure(T, 1.0, 1.0, T.w - 1.0, T.h_ - 1.0, "#3d3f30"), T.mettre(T.disque(0.75, T.h_ / 2, 0.42), "#a48c4e", 1, haut=0.35, rond=0.3)), {"D": 4}), r=(lambda T: (v(T), T.mettre(np.abs(T.rect(0.9, 0.9, T.w - 0.9, T.h_ - 0.9)) - 0.08, "#3d3f30", 0.6)), {"D": 3}), D=3.5)
    # tiroir de droite tiré
    xc, xd = x1 - 7.0, x1 - 0.7; zt = o.ouv(11.4, 13.6)
    with o.si_ouvert(): o.boite((xc + 0.2, 10.0, z1), (xd - 0.2, 12.4, zt), p, "gd", D=3.4); caisse_vide(o, xc + 0.2, xd - 0.2, z1, zt, 10.4, 12.4, p, 0.3, g=3826, bord=False, faces="agd")
    with o.si_ferme(): o.boite((xc + 0.2, 10.0, z1), (xd - 0.2, 12.4, 11.4), p, "gd", h=(lambda T: (T.fond("#2a2119"), [T.mettre(T.trait(0.6 + 0.8 * i, 0.3, 0.9 + 0.75 * i, T.h_ - 0.2, 0.22), ("#b9bcbe", "#a5784a", "#b9bcbe")[i % 3], 1, haut=0.2, rond=0.15) for i in range(7)]), {"D": 5}), D=3.4)
    o.boite((xc, 9.8, zt), (xd, 12.7, zt + 0.6), v, "gdhb", a=(lambda T: (v(T), T.mettre(T.rect(T.w / 2 - 0.6, T.h_ / 2 - 0.3, T.w / 2 + 0.6, T.h_ / 2 + 0.3, 0.25), "#a48c4e", 1, haut=0.35, rond=0.2, brillant=0.4)), {"D": 4.4}), D=3.4, b=(v, {"D": 1.4}))
    def torchon(T): tissu(T, "#d5cfbd", 3825, 0.03, 0.10, 0); [T.mettre(np.abs(T.P[..., 0] - x) - 0.18, "#a5382b", 0.85) for x in (4.2, 4.9, 7.1, 7.8)]; T.ombre_bord(0.10, 0.3); T.mettre(T.h_ - T.t - 0.3, "#a5382b", 0.7) if T.n[2] > 0.9 else None
    bande(o, [(6.0, y1 + 1.0, 6.4), (6.0, y1 + 1.05, 10.05), (6.0, y1 - 3.6, 10.2)], 4.6, torchon, 4.2)
    with o.place(2.7, y1 + 0.9, 4.2): pile_assiettes(o, 5, 1.8)
    with o.place(18.6, y1 + 0.9, 4.4, ry=14): o.coussin((-2.2, 0, -1.1), (2.2, 1.6, 1.1), lambda T: (T.fond("#b5803f"), T.grain(0.12, 3, 3827, 3), T.mettre(np.maximum(np.abs((T.s * 0.8) % 1 - 0.5) - 0.1, T.t - T.h_ * 0.9), "#d9b06c", 0.6) if T.n[1] > 0.6 else None, T.c.__imul__((0.85 + 0.3 * bruit3(T.P, 0.9, 3828, 3))[..., None])), 0.6, "agdr", D=4)
    with o.place(12.4, y1 + 0.9, 4.0): o.cylindre((0, 0, 0), (0, 1, 0), [(1.5, 1.2), (0.8, 0)], 8, avec(faience, "#4f7f86", 3829, 0.15), haut=avec(uni("#2f4f54")), D=4.5, plein=False)
    for x in (x0 + 0.1, x1 - 1.4): o.boite((x, 0, z1 - 1.4), (x + 1.3, 1.2, z1 - 0.1), p, "agd", D=3, cle="pied")
    o.boite((x0 + 0.4, 0, 1.2), (x1 - 0.4, 1.2, z1 - 1.6), avec(uni("#1b140d")), "agd", D=1)
    ajouree(o.plan([(6.4, 0.1, 10.0), (11.4, 0.1, 10.0), (11.4, 0.1, 13.0), (6.4, 0.1, 13.0)], lambda T: vaisselle_cassee(T), D=6, ao=0.1))


def vaisselle_cassee(T, C="#4b6f93"):
    vide(T); r = np.random.default_rng(23)
    for i in range(11):
        x, y, a = r.uniform(0.7, T.w - 0.7), r.uniform(0.5, T.h_ - 0.5), r.uniform(0, 6.2); d = T.poly([(x + r.uniform(0.35, 0.95) * math.cos(a + q), y + r.uniform(0.3, 0.7) * math.sin(a + q)) for q in (0, 1.7, 3.2, 4.8)]); k = d < 0; T.c = np.where(k[..., None], hexa("#dcd8c9") * r.uniform(0.85, 1.05), T.c); T.a = np.where(k, 1.0, T.a); T.mettre(np.maximum(d + 0.06, np.abs((T.s - x) * math.cos(a) + (T.t - y) * math.sin(a) - 0.3) - 0.08), C, 0.85)


@ouvrable("t2_vaisselier", (1, 2, 1), matiere="bois")
def t2_vaisselier(o):
    """Vaisselier de campagne : assiettes dressées, bols pendus, une porte entrouverte ; il en manque."""
    p = fil_bois("#7a5638", "#4a3120", 3851, 0.55); bleu = lambda T: (peinture(T, "#4f6d82", 3852, 0.0, 0.2), T.usure("#8b6b47", 0.7, 0.12, 3853, 1.4), T.ombre_bord(0.18, 0.8)); n = lambda T: (bois(T, "#4a3524", "#2e2016", g=3854, contraste=0.4, use=0), T.ombre_bord(0.25, 1.0)); x0, x1 = 0.7, 15.3; zb, zh, yb = 9.2, 4.6, 13.2
    fl = (lambda T: (p(T), moulure(T, 1.0, 1.0, T.w - 1.0, T.h_ - 1.2)), {"D": 3.2}); o.boite((x0, 0.9, 0.5), (x1, yb, zb), None, "", g=fl, d=fl, r=(p, {"D": 1.2}))
    def face(T):
        p(T)
        for a, b in ((0.7, 6.9), (7.7, 13.9)): rainure(T, T.rect(a, 0.7, b, 3.4, 0.05), 0.14, 0.8); T.mettre(T.rect((a + b) / 2 - 0.55, 1.7, (a + b) / 2 + 0.55, 2.2, 0.2), "#a48c4e", 1, haut=0.3, rond=0.2, brillant=0.4)
        rainure(T, T.rect(0.7, 4.1, 6.9, T.h_ - 0.6, 0.05), 0.14, 0.8); moulure(T, 1.7, 5.1, 5.9, T.h_ - 1.6); T.mettre(T.disque(6.3, 8.0, 0.36), "#a48c4e", 1, haut=0.3, rond=0.3); T.mettre(T.rect(7.7, 4.1, 13.9, T.h_ - 0.6), "#1d140c", 1)
    o.plan([(x0, yb, zb), (x1, yb, zb), (x1, 0.9, zb), (x0, 0.9, zb)], face, D=4.4)
    with o.place(x1 - 0.7, 1.5, zb, ry=o.ouv(9, 84)): o.boite((-6.1, 0, 0), (0, 7.5, 0.5), p, "gh", a=(lambda T: (p(T), moulure(T, 1.0, 1.0, T.w - 1.0, T.h_ - 1.0), T.mettre(T.disque(0.6, 3.9, 0.36), "#a48c4e", 1, haut=0.3, rond=0.3)), {"D": 4.4}), D=3.6)
    o.boite((x0 - 0.5, yb, 0.3), (x1 + 0.5, yb + 0.8, zb + 0.6), p, "agdr", h=(lambda T: (p(T), poussiere(T, 0.22, 3856)), {"D": 3.6}), D=3.8)
    # partie haute
    yt = yb + 0.8; c = (p, {"D": 3.2}); o.boite((x0, yt, 0.5), (x1, 29.8, zh), None, "", g=c, d=c, r=(p, {"D": 1.2})); o.plan([(x0 + 0.8, 29.4, 0.9), (x1 - 0.8, 29.4, 0.9), (x1 - 0.8, yt, 0.9), (x0 + 0.8, yt, 0.9)], bleu, D=3)
    for x in (x0, x1 - 0.8): o.plan([(x, 29.8, zh), (x + 0.8, 29.8, zh), (x + 0.8, yt, zh), (x, yt, zh)], p, "montant", 4)
    o.plan([(x0 + 0.8, 29.4, zh - 0.02), (x0 + 0.8, 29.4, 0.9), (x0 + 0.8, yt, 0.9), (x0 + 0.8, yt, zh - 0.02)], n, "joue", 2.2); o.plan([(x1 - 0.8, 29.4, 0.9), (x1 - 0.8, 29.4, zh - 0.02), (x1 - 0.8, yt, zh - 0.02), (x1 - 0.8, yt, 0.9)], n, "joue2", 2.2)
    for y in (17.6, 21.6, 25.6): o.boite((x0 + 0.8, y, 0.95), (x1 - 0.8, y + 0.5, zh - 0.15), p, "ah", D=3.6, cle="tab", b=(p, {"D": 1.6}) if y > 24 else None); o.boite((x0 + 0.8, y + 1.35, zh - 0.45), (x1 - 0.8, y + 1.6, zh - 0.2), p, "ah", D=3.4, cle="lisse")
    o.boite((x0 - 0.3, 29.4, 0.3), (x1 + 0.3, 30.3, zh + 0.5), p, "agdb", D=3.6); o.boite((x0 - 0.6, 30.3, 0.3), (x1 + 0.6, 30.95, zh + 0.9), p, "agdh", D=3.6)
    for i, y in enumerate((18.1, 22.1, 26.1)): ajouree(o.plan([(x0 + 1.0, y + 3.2, 1.5), (x1 - 1.0, y + 3.2, 1.5), (x1 - 1.0, y, 2.5), (x0 + 1.0, y, 2.5)], (lambda T, i=i: assiettes_debout(T, 4, (("#4b6f93", "#8a3a32"), ("#4b6f93", "#4b6f93"), ("#5c7a4a", "#4b6f93"))[i], 1.5)), D=6, ao=0.2))
    def bols(T):
        vide(T)
        for i, (x, c) in enumerate(((1.6, "#dcd8c9"), (4.6, "#4f7f86"), (10.4, "#a5382b"))): d = T.poly([(x - 0.95, 0.9), (x + 0.95, 0.9), (x + 0.75, 2.5), (x - 0.75, 2.5)]); peindre_corps(T, d, c, x, 1.9, 0.25); a = np.abs(T.disque(x + 1.1, 1.6, 0.42)) - 0.13; k = T.m(np.maximum(a, x + 0.85 - T.s), 0.2); T.c = mel(T.c, hexa(c) * 0.85, k); T.a = np.maximum(T.a, k); q = T.m(T.trait(x + 1.1, 1.2, x + 1.0, 0.0) - 0.07, 0.2); T.c = mel(T.c, hexa("#a48c4e"), q); T.a = np.maximum(T.a, q)
    ajouree(o.plan([(x0 + 0.8, 17.6, zh - 0.8), (x1 - 0.8, 17.6, zh - 0.8), (x1 - 0.8, 14.9, zh - 0.8), (x0 + 0.8, 14.9, zh - 0.8)], bols, D=6, ao=0.2))
    with o.si_ferme(), o.place(4.2, yt, 6.8): pile_assiettes(o, 4, 1.7)
    em = avec(faience, "#c9c0a4", 3861, 0.15)
    with o.place(11.4, yt, 6.6, ry=-30): o.cylindre((0, 0, 0), (0, 1, 0), [(0.7, 2.3), (1.45, 1.6), (1.15, 0)], 7, em, haut=em, D=4.6, plein=False); o.barre((1.2, 0.7, 0), (2.5, 1.9, 0), 0.4, 0.45, em, "ahrd", D=4.5)
    for x in (x0 + 0.1, x1 - 1.4): o.boite((x, 0, zb - 1.4), (x + 1.3, 0.9, zb - 0.1), p, "agd", D=3, cle="pied")
    o.boite((x0 + 0.4, 0, 1.2), (x1 - 0.4, 0.9, zb - 1.6), avec(uni("#1b140d")), "agd", D=1)


# ------------------------------------------------------------------------------------------------ bidons et jerricans
def bidon(o, coul, nom, w=5.6, h=6.6, p=3.2, eti="#e2ddcd", dessous=False, bouche="#1f2123", texte="", reste="#b8432f"):
    """Bidon de plastique : flancs cassés, épaule, poignée moulée, bouchon ; centre au sol."""
    c = lambda T: (plastique(T, coul, 3901, 0.25, 0.4), T.crasse(0.22, 3902, 0.7, 0.7, (0.24, 0.20, 0.13)), T.c.__imul__((0.90 + 0.22 * bruit3(T.P, 0.4, 3903, 3))[..., None]))
    def av(T):
        c(T); d = T.rect(0.5, 0.6, T.w - 0.5, T.h_ - 0.5, 0.4); T.h -= 0.16 * lisse(0.12, -0.12, d); T.mettre(np.abs(d) - 0.05, "#15171a", 0.25); T.mettre(T.rect(0.8, T.h_ * 0.38, T.w - 0.8, T.h_ * 0.78, 0.05), eti, 0.95); T.mettre(T.rect(0.8, T.h_ * 0.38, T.w - 0.8, T.h_ * 0.48), reste, 0.9); T.texte(texte, T.w / 2, T.h_ * 0.60, 0.62, "#33373b", etire=0.9) if texte else None; lignes(T, 1.0, T.h_ * 0.67, T.w - 1.0, T.h_ * 0.76, 0.3, "#5a5e64", 0.8, 4, 0.12, 0)
    co = lambda y, k, b: [(-w / 2 * k, y, p / 2 * k - b), (-w / 2 * k + b, y, p / 2 * k), (w / 2 * k - b, y, p / 2 * k), (w / 2 * k, y, p / 2 * k - b), (w / 2 * k, y, -p / 2 * k + b), (w / 2 * k - b, y, -p / 2 * k), (-w / 2 * k + b, y, -p / 2 * k), (-w / 2 * k, y, -p / 2 * k + b)]
    with o.piece("bidon" + nom):
        A_, B_, C_ = co(h, 0.80, 0.4), co(h - 0.9, 1.0, 0.6), co(0.05, 0.97, 0.6)
        def f(T): (av if T.n[2] > 0.95 and T.h_ > 3 else c)(T)
        o.gaine([A_, B_, C_], f, D=4.4); o.bouchon(A_[::-1], c, D=4)
        if dessous: o.bouchon(C_, c, D=2.5)
        def poi(T): c(T); T.a = np.minimum(T.a, 1 - T.m(T.rect(0.5, 0.5, T.w - 0.5, T.h_ + 1, 0.3), 0.1))
        o.boite((-1.7, h, -0.4), (1.0, h + 1.2, 0.4), None, "", a=(poi, {"D": 5}), r=(poi, {"D": 3}), h=(c, {"D": 4}), g=(c, {"D": 4}), d=(c, {"D": 4})); o.cylindre((1.9, h - 0.1, 0), (0.15, 1, 0), [(0.62, 1.0), (0.62, 0)], 6, avec(plastique, bouche, 3905, 0.3), haut=avec(plastique, bouche, 3905, 0.3), D=5, plein=False)


@meuble("t1_jerricans", (1, 1, 1), matiere="tissu")
def t1_jerricans(o):
    """Bidons de plastique : deux debout contre le mur, un rouge renversé, un entonnoir, une flaque."""
    with o.place(4.2, 0, 2.6, ry=4): bidon(o, "#3f6590", "bleu", reste="#3f6590")
    with o.place(10.8, 0, 2.7, ry=-6): bidon(o, "#c9bd98", "creme", 5.4, 6.8, 3.2, reste="#5c7a4a")
    with o.place(7.8, 1.6, 7.0, ry=-12, rx=90): bidon(o, "#a5382b", "rouge", 5.6, 6.0, 3.2, dessous=True)
    en = avec(plastique, "#d0a02c", 3911, 0.3, 0.3)
    with o.place(3.8, 1.15, 11.6, rz=74, ry=30): o.cylindre((0, 0, 0), (0, 1, 0), [(1.7, 1.4), (0.45, 0.2), (0.32, -1.6)], 7, en, haut=lambda T: (en(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, T.w * 0.42), "#a8812a", 0.9, haut=-0.4, rond=0.6), T.mettre(T.disque(T.w / 2, T.h_ / 2, T.w * 0.10), "#1c1608", 1)), D=4.6, plein=False)
    ajouree(o.plan([(6.4, 0.1, 9.8), (13.8, 0.1, 9.8), (13.8, 0.1, 15.2), (6.4, 0.1, 15.2)], lambda T: flaque(T, "#6d5f4a", 3915, 0.1, 0.62), D=4))


def jerrican_acier(o, coul, nom, faces_x=True, couche=False, texte=""):
    """Jerrican d'acier de 20 litres : croix emboutie, trois poignées, bouchon à levier ; centre au sol."""
    c = avec(peinture, coul, 3931, 0.8, 0.2); so = "#%02x%02x%02x" % tuple(int(q * 150) for q in hexa(coul)); w, h, p = 5.8, 7.4, 2.8
    def av(T):
        c(T); T.mettre(np.abs(T.s - 0.18) * 0 + np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)) - 0.22, None, haut=-0.1, rond=0.1); d = T.rect(0.7, 0.8, T.w - 0.7, T.h_ - 0.7, 0.3); T.h += 0.14 * lisse(0.1, -0.1, d); T.mettre(np.abs(d) - 0.05, so, 0.6)
        for a in ((1.0, 1.1, T.w - 1.0, T.h_ - 1.0), (T.w - 1.0, 1.1, 1.0, T.h_ - 1.0)): q = T.trait(*a, 0.55); T.mettre(np.abs(q) - 0.04, so, 0.5); T.h += 0.22 * lisse(0.05, -0.25, q)
        if texte: T.texte(texte, T.w / 2, T.h_ * 0.86, 0.72, "#d9d4c0", force=0.85, etire=0.9)
    def tr(T): c(T); T.mettre(np.abs(T.s - T.w / 2) - 0.07, so, 0.8, haut=0.14, rond=0.08) if T.h_ > T.w else T.mettre(np.abs(T.t - T.h_ / 2) - 0.07, so, 0.8, haut=0.14, rond=0.08)
    with o.piece("jacier" + nom):
        co = (tr, {"D": 4}); o.boite((-w / 2, 0, -p / 2), (w / 2, h, p / 2), None, "", a=(av, {"D": 5}), r=(av, {"D": 5 if couche else 2}), g=co, d=co, h=(tr, {"D": 4}), b=(tr, {"D": 3}) if couche else None)
        def an(T): c(T); T.a = np.minimum(T.a, 1 - T.m(T.rect(0.42, 0.42, T.w - 0.42, T.h_ + 1, 0.2), 0.1))
        for z in (-0.95, 0.0, 0.95): o.plan([(-1.9, h + 1.1, z), (1.3, h + 1.1, z), (1.3, h, z), (-1.9, h, z)], an, "anse", 5, double=True, ao=0.3)
        o.boite((-1.9, h + 0.8, -1.1), (1.3, h + 1.1, 1.1), c, "ahgd", D=4); ac = avec(acier, "#8f9391", 3935, "s", 0.4); o.cylindre((2.05, h - 0.1, 0), (0.35, 1, 0), [(0.72, 1.1), (0.72, 0)], 6, c, haut=ac, D=4.5, plein=False); o.boite((1.9, h + 0.95, -0.28), (3.05, h + 1.25, 0.28), ac, "agdh", D=4)


def bec_verseur(o, coul="#33373a"):
    """Bec verseur souple, posé au sol."""
    n_ = avec(caoutchouc, coul, 3941); m = avec(acier, "#8f9391", 3942, "s", 0.4); tube(o, (0, 0.55, 0), (0.9, 0.55, 0), 0.62, m, 6, 4.5, "ab"); fil(o, [(0.9, 0.5, 0), (2.2, 0.45, 0.2), (3.4, 0.45, 0.9), (4.0, 0.45, 2.0)], 0.38, n_, 5, 4)


@meuble("t3_jerricans_essence", (1, 1, 1), matiere="metal")
def t3_jerricans_essence(o):
    """Trois jerricans d'essence rouges, un couché qui goutte ; entonnoir de tôle et bec souple."""
    R_ = "#a5382b"
    with o.place(3.8, 0, 2.2, ry=5): jerrican_acier(o, R_, "essence")
    with o.place(10.2, 0, 2.2, ry=-7): jerrican_acier(o, R_, "essence")
    zi = avec(acier, "#a3a8a8", 3951, "t", 0.4)
    with o.place(12.1, 8.2, 2.4): o.cylindre((0, 0, 0), (0, 1, 0), [(1.75, 2.8), (0.5, 1.0), (0.4, 0)], 7, zi, haut=lambda T: (zi(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, T.w * 0.42), "#4b4f50", 0.9, haut=-0.4, rond=0.6), T.mettre(T.disque(T.w / 2, T.h_ / 2, T.w * 0.10), "#15171a", 1)), D=4.6, plein=False)
    with o.place(8.6, 1.42, 13.0, ry=8, rx=-90): jerrican_acier(o, R_, "couche", couche=True)
    with o.place(1.6, 0, 7.2, ry=-20): bec_verseur(o)
    ajouree(o.plan([(4.0, 0.1, 8.4), (13.8, 0.1, 8.4), (13.8, 0.1, 14.1), (4.0, 0.1, 14.1)], lambda T: flaque(T, "#2a2723", 3955, 0.1, 0.70), D=3.6))


@meuble("t4_jerricans", (1, 1, 1), matiere="metal")
def t4_jerricans(o):
    """Ravitaillement militaire : caisse de cartouches, un jerrican couché dessus, un autre debout, bec et flaque d'huile."""
    K = "#565c42"; k = avec(peinture, K, 3961, 0.6, 0.25)
    def av(T): k(T); T.mettre(np.abs(T.t - 1.0) - 0.08, "#2b2f20", 0.8, haut=-0.1, rond=0.05); pochoir_(T, "1420 CART.", T.w / 2, T.h_ * 0.60, 0.95); T.mettre(np.minimum(np.abs(T.s - 0.5), np.abs(T.w - 0.5 - T.s)) - 0.4, None, haut=0.2, rond=0.15); [T.vis(x, y, 0.16) for x in (0.5, T.w - 0.5) for y in (1.6, T.h_ - 0.6)]
    def cote(T): k(T); T.mettre(np.abs(T.t - 1.0) - 0.08, "#2b2f20", 0.8, haut=-0.1, rond=0.05); T.mettre(np.minimum(np.abs(T.s - 0.5), np.abs(T.w - 0.5 - T.s)) - 0.4, None, haut=0.2, rond=0.15); T.mettre(T.rect(T.w / 2 - 1.3, T.h_ * 0.45, T.w / 2 + 1.3, T.h_ * 0.62, 0.2), "#1d2016", 0.9, haut=-0.2, rond=0.1)
    c = (cote, {"D": 4})
    with o.place(4.9, 0, 4.9, ry=2): o.boite((-4.6, 0, -4.2), (4.6, 4.6, 4.2), None, "", a=(av, {"D": 5}), g=c, d=c, r=(k, {"D": 1.4}), h=(lambda T: (k(T), T.mettre(np.minimum(np.abs(T.t - 1.4), np.abs(T.h_ - 1.4 - T.t)) - 0.45, None, haut=0.25, rond=0.15), poussiere(T, 0.2, 3963)), {"D": 3.4}))
    def corde_(T): vide(T); L = ligne_souple(T, [(0.4, 0.3), (0.6, 1.6), (T.w / 2, 2.1), (T.w - 0.6, 1.6), (T.w - 0.4, 0.3)]); q = T.m(L - 0.32, 0.2); T.c = mel(T.c, hexa("#a88f62") * (0.7 + 0.45 * np.abs(np.sin((T.s + T.t) * 5)))[..., None], q); T.a = np.maximum(T.a, q)
    ajouree(o.plan([(0.12, 3.0, 2.9), (0.12, 3.0, 6.9), (-0.2, 0.4, 6.9), (-0.2, 0.4, 2.9)], corde_, D=5, double=True, ao=0.3))
    with o.place(8.2, 6.0, 4.9, ry=0):
        with o.place(0, 0, 0, rz=90):
            with o.place(0, 0, 0, ry=90): jerrican_acier(o, K, "mil", couche=True)
    with o.place(12.6, 0, 2.2, ry=-8): jerrican_acier(o, K, "mil2", texte="F-31")
    with o.place(10.8, 0, 9.4, ry=-24): bec_verseur(o)
    ajouree(o.plan([(8.4, 0.1, 9.4), (15.8, 0.1, 9.4), (15.8, 0.1, 12.8), (8.4, 0.1, 12.8)], lambda T: flaque(T, "#1f1d1a", 3966, 0.1, 0.70), D=3.6))


def pochoir_(T, txt, cx, cy, h, coul="#cbc5a6"): T.texte(txt, cx, cy, h, coul, force=0.8, etire=0.86)


# ------------------------------------------------------------------------------------------------ servante d'atelier
@ouvrable("t2_servante", (1, 1, 1), matiere="metal")
def t2_servante(o):
    """Servante rouge à tiroirs, un tiroir tiré plein de clés ; chiffon et douilles sur le plateau."""
    R_ = "#a8352a"; c = avec(peinture, R_, 4001, 0.5, 0.18); al = avec(acier, "#b9bdbd", 4002, "s", 0.55); x0, x1, z0, z1, y0, y1 = 2.6, 13.6, 0.9, 9.4, 1.6, 12.8; ys = (12.2, 10.4, 8.0, 6.2, 4.2, 2.0)
    def flanc(T): c(T); d = T.rect(0.8, 0.9, T.w - 0.8, T.h_ - 0.8, 0.2); T.h += 0.12 * lisse(0.1, -0.1, d); T.mettre(np.abs(d) - 0.05, "#5a1a14", 0.6)
    f = (flanc, {"D": 3.6}); o.boite((x0, y0, z0), (x1, y1, z1), None, "", g=f, d=f, r=(c, {"D": 1.3}))
    def tiroir_(T, h): T.mettre(np.abs(T.rect(0.25, 0.12, T.w - 0.25, T.h_ - 0.12, 0.05)) - 0.07, "#4a1510", 0.8, haut=-0.1); T.mettre(T.rect(0.5, 0.35, T.w - 0.5, 0.80, 0.1), "#b9bdbd", 1, haut=0.25, rond=0.15, brillant=0.5); T.mettre(T.rect(0.5, 0.80, T.w - 0.5, 0.95), "#3a0f0b", 0.8)
    def face(T):
        c(T); H = y1
        for a, b in zip(ys[:-1], ys[1:]):
            if (a, b) == (10.4, 8.0): T.mettre(T.rect(0.25, H - a, T.w - 0.25, H - b), "#140a08", 1); continue
            y = H - a; h = a - b; T.mettre(np.abs(T.rect(0.3, y + 0.12, T.w - 0.3, y + h - 0.08, 0.05)) - 0.07, "#4a1510", 0.8, haut=-0.1); T.mettre(T.rect(0.6, y + 0.38, T.w - 0.6, y + 0.85, 0.1), "#b9bdbd", 1, haut=0.25, rond=0.15, brillant=0.5); T.mettre(T.rect(0.6, y + 0.86, T.w - 0.6, y + 1.0), "#3a0f0b", 0.8)
        T.usure("#8f8b84", 0.7, 0.12, 4004, 1.8)
    o.plan([(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], face, D=5)
    # tiroir tiré
    def cles(T):
        T.fond("#24272a"); T.grain(0.05, 3, 5)
        for i in range(8): x = 0.9 + i * (T.w - 1.8) / 7; l = 2.7 - 0.18 * i; T.mettre(np.minimum(T.trait(x, 0.6, x, 0.6 + l, 0.30), np.minimum(T.disque(x, 0.6, 0.38), T.disque(x, 0.6 + l, 0.34))), "#b3b8ba", 1, haut=0.25, rond=0.15, brillant=0.5); T.mettre(T.disque(x, 0.6 + l, 0.16), "#24272a", 1)
    zt = o.ouv(12.4, 14.8)
    with o.si_ferme(): o.boite((x0 + 0.4, 8.2, z1), (x1 - 0.4, 9.6, 12.4), al, "gd", D=3.4, h=(cles, {"D": 6}), b=(c, {"D": 1.4}))
    with o.si_ouvert(): o.boite((x0 + 0.4, 8.2, z1), (x1 - 0.4, 9.6, zt), al, "gd", D=3.4, b=(c, {"D": 1.4})); caisse_vide(o, x0 + 0.4, x1 - 0.4, z1, zt, 8.5, 9.6, al, 0.25, 4, fond_fouille("#24272a", 4013, 2, "#b3b8ba"), bord=False, faces="agd")
    o.boite((x0 + 0.2, 8.1, zt), (x1 - 0.2, 10.2, zt + 0.4), c, "gdhb", a=(lambda T: (c(T), tiroir_(T, 2.1)), {"D": 5}), D=4)
    # plateau creux, douilles, chiffon
    o.boite((x0 - 0.4, y1, z0 - 0.2), (x1 + 0.4, y1 + 1.3, z1 + 0.5), c, "agdr", D=4); dedans_boite(o, x0 - 0.1, y1 + 0.4, z0 + 0.1, x1 + 0.1, y1 + 1.3, z1 + 0.2, c, 2.4)
    def bord(T): c(T); T.a = np.minimum(T.a, 1 - T.m(T.rect(0.3, 0.3, T.w - 0.3, T.h_ - 0.3), 0.1))
    ajouree(o.plan([(x0 - 0.4, y1 + 1.3, z0 - 0.2), (x1 + 0.4, y1 + 1.3, z0 - 0.2), (x1 + 0.4, y1 + 1.3, z1 + 0.5), (x0 - 0.4, y1 + 1.3, z1 + 0.5)], bord, D=4))
    def tapis_(T):
        T.fond("#1f2224"); T.mettre(np.abs((T.s * 1.6) % 1 - 0.5) - 0.12, "#2b2f32", 0.8)
        for i in range(6): T.mettre(T.disque(1.4 + 1.15 * i, 1.8, 0.48 - 0.03 * i), "#b3b8ba", 1, haut=0.4, rond=0.3, brillant=0.5); T.mettre(T.disque(1.4 + 1.15 * i, 1.8, 0.22), "#15181a", 1, haut=-0.2)
        T.mettre(np.minimum(T.trait(2.0, 5.2, 7.2, 4.2, 0.42), T.disque(2.0, 5.2, 0.55)), "#b3b8ba", 1, haut=0.35, rond=0.2, brillant=0.5); T.mettre(T.trait(5.2, 4.6, 7.2, 4.2, 0.62), "#a8352a", 1, haut=0.3, rond=0.2)
    o.plan([(x0 - 0.1, y1 + 0.42, z0 + 0.1), (x1 + 0.1, y1 + 0.42, z0 + 0.1), (x1 + 0.1, y1 + 0.42, z1 + 0.2), (x0 - 0.1, y1 + 0.42, z1 + 0.2)], tapis_, D=5, ao=0.4)
    ch = lambda T: (tissu(T, "#5f7f97", 4011, 0.03, 0.14, 0.1), T.mettre(0.42 - bruit3(T.P, 0.9, 4012, 3), "#2a2c2c", 0.6, doux=1.5)); bande(o, [(11.6, y1 + 0.6, 6.4), (11.6, y1 + 1.55, 8.4), (11.6, y1 + 1.5, 9.95), (11.5, y1 - 1.6, 10.1)], 2.6, ch, 4)
    # poignée de côté, roulettes
    o.boite((x0 - 1.0, 11.0, 2.2), (x0 - 0.6, 11.5, 8.2), al, "agdhb", D=4); [o.boite((x0 - 0.7, 11.05, z), (x0, 11.45, z + 0.4), al, "ahr", D=3, cle="patte") for z in (2.4, 7.6)]
    def galet(T): caoutchouc(T, "#212325"); T.mettre(T.disque(T.w / 2, T.h_ * 0.56, T.w * 0.44), "#17181a", 1, haut=0.2, rond=0.2); T.mettre(T.disque(T.w / 2, T.h_ * 0.56, T.w * 0.18), "#8d9091", 1, haut=0.2, rond=0.1); T.mettre(0.35 - T.h_ + T.t, "#0f1011", 0)
    for x in (x0 + 0.9, x1 - 0.9):
        for z in (z0 + 1.0, z1 - 1.0): g = (galet, {"D": 5}); o.boite((x - 0.45, 0, z - 0.75), (x + 0.45, 1.6, z + 0.75), None, "", a=(avec(caoutchouc, "#212325"), {"D": 4}), g=g, d=g)
    o.boite((x0 + 0.2, 1.3, z0 + 0.2), (x1 - 0.2, 1.6, z1 - 0.2), avec(uni("#1b1c1d")), "agd", D=1.4)


# ------------------------------------------------------------------------------------------------ casier à vin
@meuble("t2_casier_vin", (1, 1, 1), matiere="bois")
def t2_casier_vin(o):
    """Casier à vin en chêne, bouteilles couchées à demi parties ; une bougie dessus, une bouteille cassée."""
    p = fil_bois("#7a5a3c", "#4c3523", 4101, 0.6, 0.6, 0.25); x0, x1, z0, z1 = 3.2, 13.8, 0.6, 5.8; C = ("#3f5a34", "#2f4a3f", "#5a2a26", "#3f5a34", "#6b5a2c")
    for x in (x0, x1 - 1.0): o.boite((x, 0, z1 - 1.0), (x + 1.0, 13.2, z1), p, "agdr", D=3.6, cle="montant"); o.boite((x, 0, z0), (x + 1.0, 13.2, z0 + 0.9), p, "agd", D=2.6, cle="montantr")
    o.boite((x0 - 0.4, 13.2, z0 - 0.3), (x1 + 0.4, 14.0, z1 + 0.4), p, "agdr", h=(lambda T: (p(T), poussiere(T, 0.3, 4103)), {"D": 3.6}), D=3.8, b=(p, {"D": 1.4}))
    ys = (1.0, 4.1, 7.2, 10.3)
    def rang(T, k):
        vide(T); L = Copie(T); p(L)
        for i in range(4):
            if (i * 3 + k * 5) % 7 in (1,): continue
            x = 1.15 + 2.1 * i; c = C[(i + 2 * k) % 5]; q = np.hypot(T.s - x, T.t - 1.15); d = q - 0.86; m = T.m(d, 0.2); T.c = mel(T.c, hexa(c) * (0.55 + 0.75 * lisse(0.9, -0.6, (T.t - 1.15 + 0.4 * (T.s - x))))[..., None], m); T.a = np.maximum(T.a, m); T.mettre(np.abs(q - 0.62) - 0.05, "#15180f", 0.5)
        b = T.t > T.h_ - 0.75; vague = T.t > T.h_ - 0.75 - 0.42 * (np.abs(((T.s - 0.10) / 2.1) % 1 - 0.5) * 2) ** 2; T.c = np.where(vague[..., None], L.c, T.c); T.a = np.where(vague, 1.0, T.a)
    def couchees(T, k):
        T.fond("#17110b")
        for i in range(4):
            if (i * 3 + k * 5) % 7 in (1,): continue
            x = 1.15 + 2.1 * i; c = C[(i + 2 * k) % 5]; d = np.minimum(T.rect(x - 0.86, -1, x + 0.86, T.h_ * 0.62, 0.3), T.rect(x - 0.36, 0, x + 0.36, T.h_ + 1)); u = np.clip((T.s - x) / 0.9, -1, 1); T.c = mel(T.c, np.clip(hexa(c)[None, None] * (0.5 + 0.7 * np.sqrt(1 - u * u))[..., None] + 0.15 * np.exp(-((u + 0.3) / 0.15) ** 2)[..., None], 0, 1), T.m(d)); T.mettre(np.maximum(T.rect(x - 0.86, T.h_ * 0.14, x + 0.86, T.h_ * 0.44), d), "#d6ccb0", 0.9)
        poussiere(T, 0.35, 4105 + k)
    for k, y in enumerate(ys):
        ajouree(o.plan([(x0 + 1.0, y + 2.3, z1 - 0.35), (x1 - 1.0, y + 2.3, z1 - 0.35), (x1 - 1.0, y - 0.6, z1 - 0.35), (x0 + 1.0, y - 0.6, z1 - 0.35)], (lambda T, k=k: rang(T, k)), D=6, ao=0.3)); o.plan([(x0 + 0.9, y + 1.0, z0 + 0.2), (x1 - 0.9, y + 1.0, z0 + 0.2), (x1 - 0.9, y + 1.0, z1 - 0.4), (x0 + 0.9, y + 1.0, z1 - 0.4)], (lambda T, k=k: couchees(T, k)), D=4, ao=0.6)
        for i in range(4):
            if (i * 3 + k * 5) % 7 in (1,) or (i + 2 * k) % 3 != 1: continue
            x = x0 + 1.0 + 1.15 + 2.1 * i; cap = avec(plastique, ("#6d2a24", "#8f7630", "#2b2d30")[(i + k) % 3], 4110, 0.4); o.cylindre((x, y + 1.15, z1 - 0.3), (0, 0, 1), [(0.30, 1.6), (0.34, 0.6), (0.40, 0)], 5, lambda T, c=C[(i + 2 * k) % 5], cap=cap: (plastique(T, c, 4111, 0.4) if T.P[..., 2].mean() < z1 + 0.32 else cap(T)), haut=cap, D=5, plein=False)
        o.boite((x0 + 0.3, y - 0.5, z0 + 0.9), (x0 + 0.8, y, z1 - 1.0), p, "gd", D=2.6, cle="cotebas"); o.boite((x1 - 0.8, y - 0.5, z0 + 0.9), (x1 - 0.3, y, z1 - 1.0), p, "gd", D=2.6, cle="cotebas")
    cire = lambda T: (T.fond("#d9d0b4"), T.ombre_bord(0.1, 0.3), T.b.__iadd__(0.2)); o.cylindre((6.0, 14.0, 3.2), (0, 1, 0), [(0.42, 1.1), (0.5, 0)], 6, cire, haut=lambda T: (cire(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.12), "#1d1710", 1)), D=5, plein=False); o.cylindre((6.0, 14.0, 3.2), (0, 1, 0), [(1.1, 0.18), (1.0, 0)], 8, LAITON, haut=LAITON, D=4, plein=False)
    def tesson(T):
        flaque(T, "#4a1f22", 4120, 0.05, 0.55); r = np.random.default_rng(37)
        for _ in range(9): x, y, a = r.uniform(0.6, T.w - 0.6), r.uniform(0.5, T.h_ - 0.5), r.uniform(0, 6.2); d = T.poly([(x + r.uniform(0.35, 0.8) * math.cos(a + q), y + r.uniform(0.25, 0.65) * math.sin(a + q)) for q in (0, 2.2, 4.1)]); k = d < 0; T.c = np.where(k[..., None], hexa("#4d6f41") * r.uniform(0.75, 1.4), T.c); T.a = np.where(k, 1.0, T.a)
    ajouree(o.plan([(6.4, 0.1, 6.8), (11.6, 0.1, 6.8), (11.6, 0.1, 11.0), (6.4, 0.1, 11.0)], tesson, D=5, ao=0.0))


# ------------------------------------------------------------------------------------------------ brouette
@meuble("t2_brouette", (2, 1, 1), matiere="metal")
def t2_brouette(o):
    """Brouette de tôle verte, roue à gauche, brancards à droite ; terre, mauvaises herbes et une brique dedans."""
    V = avec(peinture, "#4f7350", 4201, 1.0, 0.25); R_ = avec(fonte, "#7a4a30", 4202, 0.7); cx = 6.4; H = [(1.8, 1.2), (17.6, 1.2), (17.6, 11.8), (1.8, 11.8)]; B = [(5.6, 3.2), (14.2, 3.2), (14.2, 9.8), (5.6, 9.8)]; yh, yb = 9.6, 4.6
    f = lambda i, j, y0, y1, A_, C_: [(A_[i][0], y0, A_[i][1]), (A_[j][0], y0, A_[j][1]), (C_[j][0], y1, C_[j][1]), (C_[i][0], y1, C_[i][1])]
    def tole_(T): V(T); T.mettre(T.t - 0.35, "#7a4a30", 0.85, haut=0.2, rond=0.15); T.mettre(np.abs(T.t - T.h_ * 0.5) - 0.10, None, haut=0.12, rond=0.1)
    for i, j in ((3, 2), (2, 1), (1, 0), (0, 3)): o.plan(f(i, j, yh, yb, H, B), tole_, D=4)
    o.plan([(B[0][0], yb, B[3][1]), (B[1][0], yb, B[3][1]), (B[1][0], yb, B[0][1]), (B[0][0], yb, B[0][1])], V, D=1.6)
    k = 0.975; H2 = [((x - 9.7) * k + 9.7, (z - 6.5) * k + 6.5) for x, z in H]; M_ = [((x - 9.7) * 0.84 + 9.7, (z - 6.5) * 0.84 + 6.5) for x, z in H]; ded = lambda T: (V(T), setattr(T, "c", mel(T.c * 0.8, hexa("#7a4a30"), 0.5 * lisse(0.4, 0.7, bruit3(T.P, 0.7, 4204, 3)))))
    for i, j in ((2, 3), (1, 2), (0, 1), (3, 0)): o.plan(f(i, j, yh - 0.02, 7.7, H2, M_), ded, D=3)
    def terre(T): T.fond("#4a3828"); T.grain(0.3, 2.2, 4206, 3); T.h += 0.7 * bruit3(T.P, 0.8, 4207, 3); r = np.random.default_rng(3); [T.mettre(T.disque(r.uniform(0.6, T.w - 0.6), r.uniform(0.6, T.h_ - 0.6), r.uniform(0.2, 0.5)), "#7d756a", 0.9, haut=0.3, rond=0.3) for _ in range(9)]
    o.plan([(M_[0][0], 7.8, M_[0][1]), (M_[1][0], 7.8, M_[1][1]), (M_[2][0], 7.8, M_[2][1]), (M_[3][0], 7.8, M_[3][1])], terre, D=3.6, ao=0.6)
    with o.place(12.6, 7.8, 7.6, ry=24, rz=9): o.boite((-1.7, 0, -0.85), (1.7, 1.3, 0.85), lambda T: (T.fond("#9a5238"), T.grain(0.14, 3, 4209, 3), T.crasse(0.2, 4210)), "agdhr", D=4.5)
    for x, z, a, g in ((6.2, 5.6, 15, 1), (9.0, 7.8, 100, 2), (8.4, 4.6, 60, 1)):
        with o.place(x, 7.7, z, ry=a): ajouree(o.plan([(-1.9, 2.3, 0), (1.9, 2.3, 0), (1.9, 0, 0), (-1.9, 0, 0)], lambda T, g=g: feuillage(T, 4210 + g, 15, sec=0.25, haut=0.95, large=0.2), "herbe%d" % g, 5.5, double=True, ao=0.2))
    # roue
    def pn(T): caoutchouc(T, "#1d1e20", 4221); T.mettre(np.abs((T.s * 1.3) % 1 - 0.5) - 0.12, "#0e0f10", 0.8, haut=-0.1)
    def ja(T): caoutchouc(T, "#1d1e20", 4222); q = T.disque(T.w / 2, T.h_ / 2, 0); T.mettre(q - T.w * 0.30, "#8a5a34", 1, haut=0.15, rond=0.2); T.mettre(np.maximum(np.abs(q - T.w * 0.20) - 0.28, np.cos(np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2) * 5) * -1 + 0.2), "#231a13", 0.9); T.mettre(q - 0.42, "#8d8a84", 1, haut=0.2, rond=0.2)
    o.cylindre((2.6, 2.5, 5.7), (0, 0, 1), [(2.5, 1.6), (2.5, 0)], 9, pn, haut=ja, bas=ja, D=4, plein=False, avant=(0, -1, 0))
    # brancards, pieds, entretoise
    for z, s in ((3.0, -1), (10.0, 1)):
        P_ = [(2.6, 2.5, 6.5 + s * 1.2), (6.2, 4.1, z), (15.4, 4.3, z), (22.4, 7.2, z + s * 0.7)]
        for a, b in zip(P_[:-1], P_[1:]): tube(o, a, b, 0.42, R_, 4, 3.4, cle=("br", round(a[0])))
        d = np.array(P_[3]) - np.array(P_[2]); d /= np.linalg.norm(d); tube(o, P_[3] - d * 0.4, np.array(P_[3]) + d * 1.4, 0.58, avec(caoutchouc, "#222426", 4231), 5, 4, "b", cle="manchon"); tube(o, (14.6, 4.3, z), (15.8, 0.1, z + s * 0.4), 0.38, R_, 4, 3.4, "b", cle="pied"); o.boite((15.0, 0, z + s * 0.4 - 0.7), (16.6, 0.25, z + s * 0.4 + 0.7), R_, "agdh", D=3, cle="sabot")
    ajouree(o.plan([(0.6, 0.1, 8.6), (6.0, 0.1, 8.6), (6.0, 0.1, 12.0), (0.6, 0.1, 12.0)], lambda T: flaque(T, "#4a3828", 4240, 0.12, 0.6), D=3.6))


# ------------------------------------------------------------------------------------------------ caisse de cartouches de chasse
def boite_cartouches(o, coul, v=0, ouverte=False):
    """Boîte de cartouches 3,4 x 2,2 x 3 ; ouverte : les culots de laiton."""
    c = avec(carton, coul, 4301 + v, 0.05)
    def av(T): c(T); T.mettre(T.rect(0.25, 0.25, T.w - 0.25, T.h_ * 0.42, 0.04), "#e2ddcd", 0.95); T.texte(("12", "16", "20")[v % 3], T.w * 0.26, T.h_ * 0.70, 0.62, "#ece6d2"); T.mettre(T.trait(T.w * 0.48, T.h_ * 0.75, T.w * 0.9, T.h_ * 0.62) - 0.10, "#ece6d2", 0.8); lignes(T, 0.4, 0.35, T.w - 0.4, T.h_ * 0.40, 0.28, "#4a4e52", 0.8, v, 0.1, 0)
    def culots(T): T.fond("#1b1610"); [(T.mettre(T.disque(0.42 + 0.64 * i, 0.42 + 0.66 * j, 0.28), "#c49a44", 1, haut=0.3, rond=0.15, brillant=0.5), T.mettre(T.disque(0.42 + 0.64 * i, 0.42 + 0.66 * j, 0.10), "#6d5220", 1)) for i in range(5) for j in range(4)]
    with o.piece("bcart%d%d" % (v, ouverte)):
        o.boite((-1.7, 0, -1.5), (1.7, 2.2, 1.5), c, "gd", a=(av, {"D": 7}), h=(culots, {"D": 7}) if ouverte else (av, {"D": 5}), D=4.5)
        if ouverte:
            with o.place(0, 2.2, -1.5, rx=-64): o.boite((-1.7, 0, -0.1), (1.7, 0.1, 2.9), None, "", b=(c, {"D": 4}), h=(av, {"D": 4}))


def cartouche(o, coul="#a5382b"):
    p = lambda T: (plastique(T, coul, 4311, 0.3), T.mettre(T.h_ - T.t - T.h_ * 0.30, "#c49a44", 1, haut=0.1, brillant=0.5))
    with o.piece("cartouche" + coul): o.cylindre((-0.75, 0.34, 0), (1, 0, 0), [(0.34, 1.7), (0.34, 0)], 5, p, haut=avec(plastique, coul, 4312, 0.2), bas=avec(acier, "#c49a44", 4313), D=6, plein=False)


@ouvrable("t3_caisse_cartouches", (1, 1, 1), matiere="bois")
def t3_caisse_cartouches(o):
    """Caisse de cartouches de chasse, couvercle glissé de côté ; boîtes neuves dedans, cartouches renversées devant."""
    b = fil_bois("#a08058", "#6f5434", 4321, 0.7, 0.6, 0.2); x0, x1, z0, z1, y1 = 1.2, 12.6, 0.5, 7.4, 3.9
    def av(T): bois(T, "#a08058", "#6f5434", g=4322, planches=T.h_ / 2, contraste=0.6, use=0.6); T.texte("CHASSE", T.w / 2, T.h_ * 0.52, 1.35, "#a5482b", force=0.8); [T.mettre(np.abs(T.s - x) - 0.5, "#8a6a44", 0.9, haut=0.25, rond=0.12) for x in (0.5, T.w - 0.5)]; [T.vis(x, y, 0.14) for x in (0.5, T.w - 0.5) for y in (0.6, T.h_ - 0.6)]
    c = (lambda T: (bois(T, "#a08058", "#6f5434", g=4323, planches=T.h_ / 2, contraste=0.6, use=0.6), T.mettre(T.rect(T.w / 2 - 1.1, 1.0, T.w / 2 + 1.1, 1.8, 0.35), "#1d150d", 1, haut=-0.2, rond=0.1)), {"D": 4}); o.boite((x0, 0, z0), (x1, y1, z1), None, "", a=(av, {"D": 5}), g=c, d=c, r=(b, {"D": 1.4}))
    dedans_boite(o, x0 + 0.5, 1.6, z0 + 0.5, x1 - 0.5, y1, z1 - 0.5, lambda T: (b(T), setattr(T, "c", T.c * 0.7)), 2.6)
    def bord(T): b(T); T.a = np.minimum(T.a, 1 - T.m(T.rect(0.5, 0.5, T.w - 0.5, T.h_ - 0.5), 0.1))
    ajouree(o.plan([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], bord, D=4.4)); o.plan([(x0 + 0.5, 1.8, z0 + 0.5), (x1 - 0.5, 1.8, z0 + 0.5), (x1 - 0.5, 1.8, z1 - 0.5), (x0 + 0.5, 1.8, z1 - 0.5)], lambda T: (T.fond("#b39a68"), T.grain(0.25, 2.6, 4326, 3)), D=2.6, ao=0.5)
    K = ("#a5382b", "#3f6a46", "#c79f2b")
    for i, (x, z, a, v) in enumerate(((3.6, 5.4, 2, 0), (7.1, 5.4, -3, 1), (3.5, 2.4, -2, 1), (7.0, 2.4, 3, 2), (10.4, 5.3, 4, 2))):
        with o.si_ferme(), o.place(x, 1.5, z, ry=a): boite_cartouches(o, K[v], v)
    with o.place(8.4, y1 + 0.02, 2.3, ry=-9, rz=1): o.boite((-5.8, 0, -1.9), (5.8, 0.7, 1.9), b, "agdr", h=(lambda T: (bois(T, "#a08058", "#6f5434", g=4328, planches=T.h_ / 2, contraste=0.6, use=0.6), T.texte("12", T.w * 0.5, T.h_ * 0.5, 1.6, "#a5482b", force=0.7)), {"D": 4}), D=3.6)
    with o.place(11.6, 0, 9.8, ry=-18): boite_cartouches(o, K[0], 0, True)
    for x, z, a, c_ in ((8.2, 10.6, 20, "#a5382b"), (9.6, 12.0, -40, "#a5382b"), (13.6, 12.0, 70, "#3f6a46"), (14.2, 8.0, 10, "#a5382b")):
        with o.place(x, 0, z, ry=a): cartouche(o, c_)


# ------------------------------------------------------------------------------------------------ glacière de chasse
@ouvrable("t3_glaciere_gibier", (1, 1, 1), matiere="tissu")
def t3_glaciere_gibier(o):
    """Grosse glacière de chasse kaki, couvercle camouflé, loquets de caoutchouc, poignées de corde."""
    K = lambda T: (plastique(T, "#5f6b4c", 4401, 0.2, 0.6), T.crasse(0.30, 4402, 0.7, 1.0, (0.24, 0.19, 0.12)), T.usure("#8d9678", 0.6, 0.12, 4403, 1.6))
    def camo(T): plastique(T, "#6f6a4a", 4404, 0.15, 0.4); T.mettre(0.46 - bruit3(T.P, 0.42, 4405, 3), "#46502f", 0.9, doux=0.8); T.mettre(0.37 - bruit3(T.P, 0.55, 4406, 3), "#33301f", 0.85, doux=0.8); T.mettre(0.34 - bruit3(T.P, 0.6, 4407, 3), "#8f8862", 0.8, doux=0.8); T.crasse(0.2, 4408, 0.4, 0.2)
    def coins(y, rx, rz, b): return [(8 - rx, y, 4.7 + rz - b), (8 - rx + b, y, 4.7 + rz), (8 + rx - b, y, 4.7 + rz), (8 + rx, y, 4.7 + rz - b), (8 + rx, y, 4.7 - rz + b), (8 + rx - b, y, 4.7 - rz), (8 - rx + b, y, 4.7 - rz), (8 - rx, y, 4.7 - rz + b)]
    def corps(T):
        K(T); T.mettre(np.abs(T.t - T.h_ * 0.22) - 0.10, "#2f3624", 0.7, haut=-0.12, rond=0.06)
        if T.n[2] > 0.95 and T.w > 8: T.mettre(T.rect(T.w * 0.16, T.h_ * 0.40, T.w * 0.38, T.h_ * 0.72, 0.1), "#c9c4ae", 0.9); lignes(T, T.w * 0.18, T.h_ * 0.44, T.w * 0.36, T.h_ * 0.70, 0.36, "#4a4e48", 0.85, 5, 0.14, 0)
    o.gaine([coins(5.4, 7.3, 3.9, 1.0), coins(0.4, 6.9, 3.5, 1.0)], corps, D=4.2, sauf=(5,)); o.boite((1.8, 0, 1.6), (14.2, 0.4, 7.8), avec(uni("#1b1d17")), "agd", D=1.6)
    with o.si_ouvert(): cuve_vide(o, coins(5.38, 6.8, 3.4, 0.9), coins(1.2, 6.4, 3.0, 0.9), lambda T: (T.fond("#c9c8ba"), T.grain(0.05, 3, 4421)), lambda T: (T.fond("#9a9a8c"), T.grain(0.08, 3, 4422), T.mettre(bruit3(T.P, 0.5, 4423, 3) - 0.55, "#5a4636", 0.6), T.ombre_bord(0.4, 0.9)))
    with o.place(0, 0, o.ouv(0, 1.9), rx=o.ouv(0, -72), pivot=(0, 5.4, 0.5)):
        with o.si_ouvert(): o.bouchon(coins(5.4, 7.6, 4.2, 1.0), lambda T: (T.fond("#c9c8ba"), T.grain(0.05, 3, 4424), T.mettre(np.abs(T.rect(0.9, 0.9, T.w - 0.9, T.h_ - 0.9, 0.6)) - 0.14, "#8d8f84", 0.7), setattr(T, "c", T.c * 0.7)), D=3)
        o.gaine([coins(7.4, 6.6, 3.2, 0.9), coins(6.7, 7.55, 4.15, 1.0), coins(5.4, 7.6, 4.2, 1.0)], camo, D=4, sauf=o.ouv((5,), ())); o.bouchon(coins(7.4, 6.6, 3.2, 0.9)[::-1], lambda T: (camo(T), T.mettre(np.abs(T.rect(1.0, 0.8, T.w - 1.0, T.h_ - 0.8, 0.6)) - 0.14, None, haut=-0.14, rond=0.1), poussiere(T, 0.2, 4412)), D=3.8)
    lo = avec(caoutchouc, "#1f2120", 4414)
    for x in (4.0, 12.0): o.boite((x - 0.75, 3.4, 8.55), (x + 0.75, 6.4, 9.2), lo, "agdhb", D=5, cle="loquet", a=(lambda T: (lo(T), T.mettre(T.rect(0.35, 0.4, T.w - 0.35, 1.0, 0.1), "#5a5d58", 1, haut=0.15, rond=0.1), T.mettre(np.abs(T.t - T.h_ * 0.6) - 0.08, "#0c0d0d", 0.8)), {"D": 6}))
    def corde_(T): vide(T); L = ligne_souple(T, [(0.4, 0.3), (0.6, 1.8), (T.w / 2, 2.4), (T.w - 0.6, 1.8), (T.w - 0.4, 0.3)]); q = T.m(L - 0.34, 0.2); T.c = mel(T.c, hexa("#b59a68") * (0.7 + 0.45 * np.abs(np.sin((T.s + T.t) * 5)))[..., None], q); T.a = np.maximum(T.a, q)
    for x, s in ((0.62, -1), (15.38, 1)): ajouree(o.plan([(x, 4.6, 4.7 + s * 2.2), (x, 4.6, 4.7 - s * 2.2), (x + s * 0.35, 1.8, 4.7 - s * 2.2), (x + s * 0.35, 1.8, 4.7 + s * 2.2)], corde_, "corde", 5, double=True, ao=0.3))
    ajouree(o.plan([(2.0, 0.1, 8.2), (9.0, 0.1, 8.2), (9.0, 0.1, 10.4), (2.0, 0.1, 10.4)], lambda T: feuilles_mortes(T, 4420, 12), D=4.4, ao=0.2))
