"""Conteneurs de butin refaits, T1 : rue, chambre, déchets (voir conteneurs.py : même repère, mêmes règles)."""
import importlib.util as _iu
import sys as _sys
from pathlib import Path as _Path

if "rue2_conteneurs_3" not in _sys.modules: _d = _iu.spec_from_file_location("rue2_conteneurs_3", _Path(__file__).resolve().parent / "conteneurs_3.py"); _m = _iu.module_from_spec(_d); _sys.modules["rue2_conteneurs_3"] = _m; _d.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_sys.modules["rue2_conteneurs_3"]).items() if not k.startswith("_")})
from archives import pile_dossiers  # noqa: E402


def nappe(o, pts, z0, z1, p, cle, D=4.0, double=True, **k):
    """Toile tendue entre des points (x, y), large de z0 à z1."""
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])): o.plan([(a[0], a[1], z1), (a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1)], p, (cle, i), D, double, **k)


def bord_ouvert(o, x0, x1, z0, z1, y, p, e, D=4.0, cle=None):
    """Tranche du dessus d'une caisse ouverte : un cadre percé."""
    def f(T): p(T); T.a = np.minimum(T.a, 1 - T.m(T.rect(e, e, T.w - e, T.h_ - e), 0.1))
    ajouree(o.plan([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], f, cle, D))


def decoupe(T, p, d):
    """Matière p gardée là où d est négatif, posée sur la toile."""
    L = Copie(T); p(L); k = T.m(d, 0.2); T.c = mel(T.c, L.c, k); T.a = np.maximum(T.a, k); T.h += 0.2 * lisse(0, 0.2, -d)


# ------------------------------------------------------------------------------------------------ poussette
@meuble("t1_poussette", (1, 1, 1), matiere="tissu")
def t1_poussette(o):
    """Poussette abandonnée, capote à demi repliée, une couverture et un lapin oubliés dessus."""
    t = avec(tissu, "#38516b", 5001, 0.035, 0.08, 0.3); al = avec(acier, "#8f9599", 5002, "s", 0.45); z0, z1 = 1.9, 7.2
    def toile(T): t(T); T.ombre_bord(0.12, 0.3); T.crasse(0.25, 5003, 0.6, 0.6, (0.3, 0.26, 0.18)); T.mettre(np.minimum(T.t, T.h_ - T.t) - 0.10, "#22313f", 0.7)
    def gaufre(T): toile(T); T.h += 0.25 * np.abs(np.sin(T.s * 2.2)); T.mettre(np.abs((T.s / 1.42) % 1 - 0.5) * 1.42 - 0.05, "#22313f", 0.6)
    for z in (z0 - 0.3, z1 + 0.3): tube(o, (1.6, 14.6, z), (11.4, 2.2, z), 0.30, al, 4, 3.4, cle="montant"); tube(o, (3.6, 1.8, z), (8.8, 9.6, z), 0.30, al, 4, 3.4, cle="montant2"); tube(o, (3.6, 1.8, z), (11.4, 2.2, z), 0.24, al, 4, 3, cle="bas")
    def roue(T):
        caoutchouc(T, "#1f2123", 5005); q = T.disque(T.w / 2, T.h_ / 2, 0); T.mettre(q - T.w * 0.33, "#a3a8a9", 1, haut=0.1, rond=0.1); [T.mettre(T.disque(T.w / 2 + T.w * 0.19 * math.cos(k * 1.2566), T.h_ / 2 + T.w * 0.19 * math.sin(k * 1.2566), T.w * 0.075), "#26282b", 1) for k in range(5)]; T.mettre(q - T.w * 0.07, "#c9cdcd", 1, haut=0.1, rond=0.1)
    for x, r in ((3.6, 1.75), (11.4, 1.55)):
        for z, s in ((z0 - 0.55, -1), (z1 + 0.55, 1)): o.cylindre((x, r, z - 0.3), (0, 0, 1), [(r, 0.6), (r, 0)], 8, avec(caoutchouc, "#1f2123", 5005), cle="roue%d" % (r * 100), haut=roue, bas=roue, D=5.5, plein=False, avant=(0, -1, 0))
    tube(o, (1.5, 14.7, z0 - 0.6), (1.5, 14.7, z1 + 0.6), 0.48, avec(caoutchouc, "#232527", 5007), 6, 4, "ab")
    nappe(o, [(4.6, 12.6), (6.4, 6.6), (10.6, 6.9), (12.6, 3.8)], z0, z1, gaufre, "siege", 4)
    def flanc(T): L = Copie(T); toile(L); vide(T); d = T.poly([(0.2, 0.2), (2.0, 5.6), (6.0, 5.3), (6.6, 3.6), (3.2, 2.8)]); k = d < 0; T.c = np.where(k[..., None], L.c, T.c); T.a = np.where(k, 1.0, 0.0); T.mettre(np.abs(d + 0.1) - 0.09, "#22313f", 0.8)
    for z in (z0, z1): ajouree(o.plan([(4.4, 12.4, z), (11.2, 12.4, z), (11.2, 6.4, z), (4.4, 6.4, z)], flanc, "flanc", 4, double=True, ao=0.4))
    # capote : trois pans entre les arceaux, deux joues
    c = (6.4, 9.6); A_ = [(c[0] + 4.6 * math.cos(math.radians(a)), c[1] + 4.8 * math.sin(math.radians(a))) for a in (168, 138, 104, 66)]; nappe(o, A_[::-1], z0 - 0.15, z1 + 0.15, toile, "capote", 4)
    def joue(T):
        L = Copie(T); toile(L); vide(T); x, y = T.s - 4.6, 4.8 - T.t; q = np.hypot(x / 4.6, y / 4.8); a = np.degrees(np.arctan2(y / 4.8, x / 4.6)); k = (q < 1.0) & (a > 66) & (a < 168); T.c = np.where(k[..., None], L.c, T.c); T.a = np.where(k, 1.0, 0.0); T.mettre(np.where(k, np.minimum(np.abs(a - 104), np.abs(a - 138)) * 0.06 - 0.08, 9), "#22313f", 0.7)
    for z in (z0 - 0.15, z1 + 0.15): ajouree(o.plan([(c[0] - 4.6, c[1] + 4.8, z), (c[0] + 4.6, c[1] + 4.8, z), (c[0] + 4.6, c[1], z), (c[0] - 4.6, c[1], z)], joue, "joue", 4, double=True, ao=0.4))
    def filet(T): vide(T); k = (np.abs((T.s / 1.0) % 1 - 0.5) < 0.13) | (np.abs((T.t / 1.0) % 1 - 0.5) < 0.13) | (np.minimum(T.t, T.h_ - T.t) < 0.25); T.c = np.where(k[..., None], hexa("#26282b"), T.c); T.a = np.where(k, 1.0, 0.0)
    ajouree(o.plan([(4.0, 2.3, z0), (11.0, 2.4, z0), (11.0, 2.4, z1), (4.0, 2.3, z1)], filet, D=4, double=True, ao=0.3))
    # couverture, lapin
    def co(T): tissu(T, "#c99f97", 5011, 0.03, 0.10, 0); [T.mettre(np.abs((q / 1.6) % 1 - 0.5) * 1.6 - 0.10, "#efe6d6", 0.6) for q in (T.s, T.t)]; T.ombre_bord(0.12, 0.3)
    o.plan([(7.6, 7.25, 2.6), (10.7, 7.35, 2.6), (10.7, 7.35, z1 + 0.2), (7.6, 7.25, z1 + 0.2)], co, D=4); o.plan([(7.6, 7.25, z1 + 0.2), (10.7, 7.35, z1 + 0.2), (10.9, 4.2, z1 + 0.65), (7.4, 4.2, z1 + 0.65)], co, D=4)
    la = avec(tissu, "#b9b0a2", 5013, 0.05, 0.12, 0)
    def tete(T): la(T); [T.mettre(T.disque(T.w / 2 + a, T.h_ * 0.45, 0.13), "#1b1512", 1) for a in (-0.35, 0.35)]; T.mettre(T.disque(T.w / 2, T.h_ * 0.68, 0.12), "#a5665f", 1)
    with o.place(7.2, 6.8, 4.2, ry=80, rx=-14): o.coussin((-0.95, 0, -0.7), (0.95, 2.0, 0.7), la, 0.45, "agdr", D=5); o.coussin((-0.8, 1.9, -0.65), (0.8, 3.3, 0.65), la, 0.4, "agd", D=6, sa=la, a=tete); [o.boite((x - 0.24, 3.2, -0.15), (x + 0.24, 5.0, 0.15), la, "agdhr", D=5, cle="oreille") for x in (-0.42, 0.42)]


# ------------------------------------------------------------------------------------------------ valise ouverte
@meuble("t1_valise_ouverte", (1, 1, 1), matiere="tissu")
def t1_valise_ouverte(o):
    """Valise grande ouverte à plat, le linge fouillé, une manche qui dépasse."""
    def v(T): plastique(T, "#6d2f33", 5021, 0.3, 0.6); T.mettre(np.abs((T.s / 1.5) % 1 - 0.5) * 1.5 - 0.10, None, haut=0.16, rond=0.12); T.crasse(0.22, 5022, 0.6, 0.6, (0.3, 0.25, 0.17)); T.usure("#a8898a", 0.6, 0.10, 5023, 1.6)
    def do(T): tissu(T, "#8f8777", 5024, 0.03, 0.05, 0); T.ombre_bord(0.2, 0.4)
    x0, x1 = 2.6, 13.6
    def coque(z0, z1, fond, dz):
        o.boite((x0, 0, z0), (x1, 1.7, z1), v, dz, D=4, cle="coque"); dedans_boite(o, x0 + 0.35, 0.4, z0 + 0.35, x1 - 0.35, 1.7, z1 - 0.35, do, 3); o.plan([(x0 + 0.35, 0.45, z0 + 0.35), (x1 - 0.35, 0.45, z0 + 0.35), (x1 - 0.35, 0.45, z1 - 0.35), (x0 + 0.35, 0.45, z1 - 0.35)], fond, D=4.4, ao=0.5)
        def liser(T): v(T); T.mettre(np.abs(T.rect(0.18, 0.18, T.w - 0.18, T.h_ - 0.18)) - 0.05, "#b9b4a6", 0.9)
        bord_ouvert(o, x0, x1, z0, z1, 1.7, liser, 0.35, 4.4, "bord")
    def filet(T): do(T); T.mettre(np.minimum(np.abs(((T.s + T.t) * 1.6) % 1 - 0.5), np.abs(((T.s - T.t) * 1.6) % 1 - 0.5)) - 0.07 + 9 * (T.t < T.h_ * 0.35), "#4a4438", 0.8); T.mettre(np.abs(T.t - T.h_ * 0.35) - 0.16, "#3a352b", 0.95, haut=0.1, rond=0.08); T.mettre(T.rect(1.2, T.h_ * 0.48, 4.0, T.h_ * 0.86, 0.1), "#3f6f8a", 0.55)
    coque(0.6, 7.0, lambda T: linge_vrac(T, 5031, ("#7a3a32", "#d2cdbd", "#3a4f6e", "#8d8570")), "gdr"); coque(7.4, 13.8, filet, "agd")
    for x in (4.2, 11.4): o.boite((x - 0.5, 0.9, 6.95), (x + 0.5, 1.75, 7.45), avec(acier, "#9da2a5", 5033, "s", 0.5), "h", D=4, cle="charniere")
    with o.place(3.2, 0.5, 6.3, ry=3): linge_plie(o, "agdh", 4.2, 1.5, 4.6, ("#8d8570", "#3a4a5e"), "linge_v1", ep=0.75)
    with o.place(8.2, 0.5, 6.2, ry=-8): linge_plie(o, "agdh", 3.9, 1.35, 4.8, ("#a8772f", "#7a3a32"), "linge_v2", ep=0.68)
    with o.place(3.4, 0.5, 13.2, ry=12): linge_plie(o, "agdh", 4.4, 0.95, 4.4, ("#c9c3b0", "#7f97a3"), "linge_v3", ep=0.48)
    with o.place(10.6, 0.5, 10.4, ry=-16): livre(o, 6, 2.6, 3.8, 0.7)
    o.boite((6.6, 0.7, 0.35), (9.6, 1.2, 0.6), avec(caoutchouc, "#26282b"), "ahgd", D=4)


# ------------------------------------------------------------------------------------------------ cartons
def carton_plat(T, p, txt="", g=1, dechire=True):
    """Carton déplié : rabats séparés par des fentes, plis marqués, mouillures, flèches de sens."""
    p(T); y = T.h_ * 0.26; P_ = [T.w * q for q in (0.31, 0.66)]; [T.mettre(np.maximum(np.abs(T.s - q) - 0.09, y - T.t), "#4a3722", 0.65, haut=-0.08, rond=0.05) for q in P_]; T.mettre(np.abs(T.t - y) - 0.09, "#4a3722", 0.55, haut=-0.08, rond=0.05); T.c *= np.where((T.t < y) & (T.s > P_[0]) & (T.s < P_[1]), 0.90, 1.0)[..., None]
    T.c = mel(T.c, hexa("#5b4329"), 0.55 * lisse(0.50, 0.72, bruit3(T.P, 0.35, 5055 + g, 3))); T.ombre_bord(0.10, 0.25)
    if txt: T.texte(txt, T.w * 0.485, T.h_ * 0.60, 1.15, "#3a2a18", force=0.75, etire=0.9)
    for k in (0, 1): x = T.w * 0.83 + 1.1 * (k - 0.5); T.mettre(np.minimum(T.rect(x - 0.13, T.h_ * 0.52, x + 0.13, T.h_ * 0.72), T.poly([(x - 0.45, T.h_ * 0.54), (x, T.h_ * 0.42), (x + 0.45, T.h_ * 0.54)])), "#3a2a18", 0.75)
    if dechire: a = np.random.default_rng(g); T.a = np.where((np.minimum(np.abs(T.s - P_[0]), np.abs(T.s - P_[1])) < 0.22) & (T.t < y - 0.1), 0.0, T.a); T.a = np.where((T.s < P_[0]) & (T.t < y * a.uniform(0.2, 0.75)) & (g % 2 == 1) | (T.s > P_[1]) & (T.t < y * a.uniform(0.2, 0.6)) & (g % 2 == 0), 0.0, T.a)


@meuble("t1_cartons_ecrases", (1, 1, 1), matiere="carton")
def t1_cartons_ecrases(o):
    """Cartons jetés contre le mur : plats, éventrés, détrempés ; un encore debout, ouvert."""
    c = avec(carton, KRAFT, 5051, 0.22); c2 = avec(carton, "#b39468", 5052, 0.18)
    for x0_, w, h, z, rx, rz, p, txt, g in ((1.0, 10.6, 9.2, 0.35, -3, 0, c, "", 1), (3.0, 11.4, 7.6, 1.5, -9, 3, c2, "MEUBLES", 2)):
        with o.place(x0_, 0, z, rx=rx, rz=rz): ajouree(o.boite((0, 0, 0), (w, h, 0.4), p, "gd", D=3, a=(lambda T, p=p, txt=txt, g=g: carton_plat(T, p, txt, g), {"D": 4}))["a"])
    with o.place(10.8, 0, 8.6, ry=-10): carton_ouvert(o, 1, 6.2, 5.8, 5.8, (28, 118, 64, 118))
    with o.place(4.4, 0, 9.6, ry=22):
        o.boite((-3.4, 0, -2.6), (3.4, 4.6, 2.6), c2, "gd", D=3.4, h=(lambda T: carton_plat(T, c2, "", 5, False), {"D": 3.4}), r=(c2, {"D": 1.4})); cavite(o, -3.2, 0.2, -2.4, 3.2, 4.4, 2.58, lambda T: (carton(T, "#8f704b", 5061, 0.1), T.ombre_bord(0.35, 1.2)), "rgdbh", 2.4, 0.6)
        o.plan([(-3.2, 6.2, 4.4), (3.2, 6.4, 4.2), (3.4, 4.6, 2.6), (-3.4, 4.6, 2.6)], lambda T: carton_plat(T, c2, "", 7), D=3.6, double=True); o.plan([(-3.4, 0.05, 2.6), (3.4, 0.05, 2.6), (3.0, 0.15, 5.0), (-3.2, 0.1, 4.8)], lambda T: carton_plat(T, c2, "", 8, False), D=3.6)
        with o.place(1.0, 0.2, -0.4, ry=30): boite_couchee(o, 1)
    with o.place(10.4, 0.05, 14.2, ry=-16): o.boite((-3.6, 0, -1.6), (3.6, 0.35, 1.6), c, "agd", D=3.6, h=(lambda T: carton_plat(T, c, "", 9, False), {"D": 4}))
    page(o, 2.6, 0.12, 14.4, 30, 0, w=2.8, h=2.6, D=5)


@meuble("t1_cartons_demenagement", (1, 1, 1), matiere="carton")
def t1_cartons_demenagement(o):
    """Cartons de déménagement marqués au feutre, celui du dessus ouvert sur la vaisselle emballée."""
    def boite_(w, h, p, nom, txt, g, faces="agdhr"):
        c = avec(carton, KRAFT, g, 0.16, apres=lambda T: T.ombre_bord(0.14, 0.35))
        def av(T): c(T); T.mettre(np.maximum(np.abs(T.s - T.w / 2) - 0.6, T.t - 1.5), "#c3a368", 0.75); T.texte(txt, T.w / 2, T.h_ * 0.58, min(1.25, 0.158 * T.w), "#24201c", angle=3, force=0.85, etire=0.9); T.mettre(T.trait(T.w * 0.2, T.h_ * 0.80, T.w * 0.8, T.h_ * 0.77) - 0.08, "#24201c", 0.7)
        def de(T): c(T); T.mettre(np.abs(T.t - T.h_ / 2) - 0.6, "#c3a368", 0.75); T.mettre(np.abs(T.t - T.h_ / 2) - 0.05, "#4c3822", 0.5); poussiere(T, 0.2, g + 3)
        with o.piece(nom): o.boite((-w / 2, 0, -p / 2), (w / 2, h, p / 2), c, "".join(q for q in faces if q not in "ahr"), D=3.4, a=(av, {"D": 4.6}), h=(de, {"D": 3}) if "h" in faces else None, r=(c, {"D": 1.4}))
    with o.place(5.6, 0, 4.4, ry=2): boite_(9.4, 6.4, 7.4, "dem1", "CHAMBRE", 5071)
    with o.place(5.4, 6.4, 4.2, ry=-7):
        ca = avec(carton, KRAFT, 5075, 0.14, apres=lambda T: T.ombre_bord(0.14, 0.35)); w, h, p = 7.8, 5.6, 6.2
        def av2(T): ca(T); T.texte("CUISINE", T.w / 2, T.h_ * 0.56, 1.15, "#24201c", angle=-2, force=0.85, etire=0.9)
        o.boite((-w / 2, 0, -p / 2), (w / 2, h, p / 2), ca, "gdr", D=3.6, a=(av2, {"D": 4.8})); dedans_boite(o, -w / 2 + 0.1, 3.2, -p / 2 + 0.1, w / 2 - 0.1, h, p / 2 - 0.1, avec(carton, "#8f704b", 5076, 0.1), 2)
        def emballe(T):
            T.fond("#5b4a34"); r = np.random.default_rng(15)
            for k in range(9): x, y, q = r.uniform(0.8, T.w - 0.8), r.uniform(0.8, T.h_ - 0.8), r.uniform(0.9, 1.4); d = np.hypot(T.s - x, T.t - y) - q + 0.25 * np.sin(6 * np.arctan2(T.t - y, T.s - x) + k); T.c *= (1 - 0.4 * np.exp(-np.maximum(d, 0) / 0.25) * (d > 0))[..., None]; T.mettre(d, ("#d6d0bf", "#cbc4b0", "#dcd8cb")[k % 3], 1, haut=0.5, rond=0.7); T.mettre(np.maximum(d + 0.2, np.abs((T.s * 0.7 + T.t * 1.9 + k) % 1 - 0.5) - 0.13), "#7d7a72", 0.5)
        o.plan([(-w / 2 + 0.1, 4.4, -p / 2 + 0.1), (w / 2 - 0.1, 4.4, -p / 2 + 0.1), (w / 2 - 0.1, 4.4, p / 2 - 0.1), (-w / 2 + 0.1, 4.4, p / 2 - 0.1)], emballe, D=4.4, ao=0.5)
        for (l, dx, dz, ry, a) in ((w, 0, p / 2, 0, 24), (p, w / 2, 0, 90, 30), (w, 0, -p / 2, 180, 12), (p, -w / 2, 0, 270, 40)):
            with o.place(dx, h, dz, ry=ry):
                with o.place(0, 0, 0, rx=a): o.plan([(-l / 2, 2.4, 0), (l / 2, 2.4, 0), (l / 2, 0, 0), (-l / 2, 0, 0)], ca, ("rabat", l > 7), 3.4, double=True)
    with o.place(12.8, 0, 3.4, ry=-5): boite_(4.4, 5.4, 5.2, "dem2", "DIVERS", 5077)
    with o.place(12.4, 0, 9.4, ry=16): boite_(5.2, 4.0, 4.4, "dem3", "PHOTOS", 5079)
    page(o, 7.6, 0.12, 10.6, 24, 0, w=2.8, h=3.6, D=5); page(o, 4.4, 0.10, 11.0, -36, 2, w=2.8, h=3.6, D=5)


# ------------------------------------------------------------------------------------------------ poubelles
@meuble("t1_poubelle_metal", (1, 1, 1), matiere="metal")
def t1_poubelle_metal(o):
    """Poubelle galvanisée cannelée pleine à craquer, couvercle posé contre elle."""
    def zinc(T, g=5071): fonte(T, "#939a9a", g, 0.35); T.c *= (0.86 + 0.26 * bruit3(T.P, 0.9, g + 3, 3))[..., None]
    cx, cz, N = 6.0, 5.4, 10
    def cote(T):
        zinc(T); x = np.cos(((T.s / T.w * 3) % 1 - 0.5) * 2 * math.pi); T.h += 0.09 * x; T.c *= (0.98 + 0.05 * x)[..., None]; [T.mettre(np.abs(T.t - y) - 0.28, "#a5acac", 0.8, haut=0.3, rond=0.2) for y in (0.3, T.h_ * 0.5, T.h_ - 0.4)]; T.c = mel(T.c, hexa("#6e4a2c"), 0.7 * lisse(2.8, 0.2, T.P[..., 1]) * lisse(0.4, 0.65, bruit3(T.P, 0.8, 5073, 4)))
    o.cylindre((cx, 0, cz), (0, 1, 0), [(4.75, 12.6), (3.85, 0)], N, cote, D=4, garder=lambda k: k != 5); o.cylindre((cx, 12.4, cz), (0, 1, 0), [(4.95, 0.5), (4.95, 0)], N, zinc, D=4, garder=lambda k: k != 5)
    S_ = [anneau(cx, 15.3, cz, 1.0, 1.0, 8, 61, 0.1), anneau(cx, 14.6, cz, 3.0, 3.0, 8, 62, 0.1), anneau(cx, 12.6, cz, 4.7, 4.7, 8, 63, 0.02)]; o.gaine(S_, lambda T: sac_noir(T, 5075), D=3.6); o.bouchon(S_[0][::-1], lambda T: sac_noir(T, 5075), D=3.6)
    def anse(T): vide(T); decoupe(T, zinc, np.abs(T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.35, 0.6)) - 0.24)
    for s in (-1, 1): ajouree(o.plan([(cx + s * 4.5, 10.4, cz + s * 1.5), (cx + s * 4.5, 10.4, cz - s * 1.5), (cx + s * 5.2, 8.6, cz - s * 1.5), (cx + s * 5.2, 8.6, cz + s * 1.5)], anse, "anse", 5, double=True, ao=0.3))
    def dessus(T): zinc(T); q = T.disque(T.w / 2, T.h_ / 2, 0); [T.mettre(np.abs(q - r) - 0.16, "#a9b0b0", 0.7, haut=0.25, rond=0.15) for r in (1.6, 3.0, 4.1)]
    with o.place(11.4, 4.3, 5.6, rz=-68): o.cylindre((0, 0, 0), (0, 1, 0), [(1.2, 1.1), (4.3, 0.55), (4.5, 0)], N, zinc, haut=zinc, D=3.6); o._bout_plat((0, 0, 0), (0, -1, 0), 4.5, N, lambda T: (dessus(T), setattr(T, "c", T.c * 0.7)), "dessous", 3)
    with o.place(3.8, 0, 12.0, ry=30): boite_couchee(o, 2)
    page(o, 7.6, 0.12, 11.6, 14, 1, w=3.0, h=2.6, D=5)


@ouvrable("t1_poubelle_cuisine", (1, 1, 1), matiere="metal")
def t1_poubelle_cuisine(o):
    """Poubelle à pédale, couvercle levé sur un sac plein ; un autre sac noué à côté, une brique vide."""
    ino = avec(acier, "#a9adad", 5111, "s", 0.45); noir = avec(plastique, "#26282b", 5112, 0.25, 0.4); cx, cz, N = 5.4, 4.2, 10
    def corps(T): ino(T); T.crasse(0.28, 5113, 0.7, 0.8, (0.34, 0.27, 0.16)); T.mettre(np.minimum(np.abs(T.t - 0.4), np.abs(T.t - T.h_ + 0.4)) - 0.10, "#5d6163", 0.6)
    o.cylindre((cx, 1.0, cz), (0, 1, 0), [(3.1, 6.0), (3.0, 0)], N, corps, D=4, garder=lambda k: k != 5); o.cylindre((cx, 0, cz), (0, 1, 0), [(3.3, 1.0), (3.4, 0)], N, noir, D=3.4, garder=lambda k: k != 5); o.cylindre((cx, 7.0, cz), (0, 1, 0), [(3.3, 0.7), (3.3, 0)], N, noir, D=3.4, garder=lambda k: k != 5)
    S_ = [anneau(cx, 9.0, cz, 1.4, 1.4, 7, 73, 0.12), anneau(cx, 7.6, cz, 3.0, 3.0, 7, 74, 0.04)]
    with o.si_ferme(): o.gaine(S_, lambda T: sac_noir(T, 5115), D=3.6); o.bouchon(S_[0][::-1], lambda T: sac_noir(T, 5115), D=3.6)
    with o.si_ouvert(): o.bouchon(ovale(cx, 7.5, cz, 3.0, 3.0, N, 0.5)[::-1], lambda T: (T.fond("#121314"), T.grain(0.08, 3, 5119), T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, T.w * 0.44)) - 0.25, "#3a3d3f", 0.8, doux=0.6)), D=3.4, ao=0.4)        # vidée : le seau noir, au fond
    with o.place(cx, 7.6, cz - 2.6, rx=-72): o.cylindre((0, 0, 3.2), (0, 1, 0), [(3.0, 0.9), (3.3, 0.3), (3.3, 0)], N, noir, haut=noir, D=3); o._bout_plat((0, 0, 3.2), (0, -1, 0), 3.2, N, lambda T: (noir(T), T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, T.w * 0.36)) - 0.12, "#3f4346", 0.8)), "dessous", 3)
    o.boite((cx - 1.0, 0.25, cz + 3.0), (cx + 1.0, 0.65, cz + 4.4), avec(acier, "#8d9192", 5117, "s", 0.4), "aghd", D=4.4)
    sac_poubelle(o, 12.0, 4.8, 2.9, 5.8, 21, ry=24)
    with o.place(12.4, 0, 10.0, ry=-18): o.boite((-1.9, 0, -1.2), (1.9, 1.8, 1.2), None, "", a=(lambda T: (T.fond("#d9d5c6"), T.mettre(np.abs(T.t - T.h_ * 0.55) - 0.4, "#3f7fae", 0.95), T.texte("LAIT", T.w / 2, T.h_ * 0.55, 0.5, "#efece2")), {"D": 6}), h=(lambda T: (T.fond("#dcd8ca"), T.mettre(np.abs(T.t - T.h_ * 0.5) - 0.5, "#3f7fae", 0.9)), {"D": 5}), g=(avec(uni("#c9c5b6")), {"D": 4}), d=(avec(uni("#c9c5b6")), {"D": 4}))
    with o.place(7.6, 0, 11.6, ry=40): canette(o, 1)
    page(o, 4.6, 0.12, 11.4, -24, 0, w=2.8, h=3.0, D=5)


# ------------------------------------------------------------------------------------------------ table de chevet
@ouvrable("t1_table_chevet", (1, 1, 1), matiere="bois")
def t1_table_chevet(o):
    """Table de chevet au tiroir arraché : réveil, verre, livre ; le tiroir est tombé à côté."""
    p = fil_bois("#8a5f3c", "#553722", 5091, 0.6); n = lambda T: (bois(T, "#4a3524", "#2e2016", g=5092, contraste=0.4, use=0), T.ombre_bord(0.3, 0.9)); x0, x1, z1 = 2.6, 11.2, 8.4; cl = avec(bois, "#a98a62", "#7f6242", g=5098, contraste=0.5, use=0.2)
    c = (p, {"D": 3.6}); o.boite((x0, 1.6, 0.5), (x1, 9.0, z1), None, "", g=c, d=c, r=(p, {"D": 1.3}))
    def face(T):
        p(T); T.a = np.minimum(T.a, 1 - T.m(T.rect(0.6, 0.5, T.w - 0.6, 3.0), 0.1)); T.mettre(np.abs(T.rect(0.6, 0.5, T.w - 0.6, 3.0)) - 0.10, "#1f140b", 0.8); rainure(T, T.rect(0.6, 3.6, T.w - 0.6, T.h_ - 0.5, 0.05), 0.14, 0.7); moulure(T, 1.6, 4.4, T.w - 1.6, T.h_ - 1.2, bombe=0.6)
    ajouree(o.plan([(x0, 9.0, z1), (x1, 9.0, z1), (x1, 1.6, z1), (x0, 1.6, z1)], face, D=4.6)); cavite(o, x0 + 0.4, 5.8, 1.6, x1 - 0.4, 8.7, z1 - 0.05, n, "rgdb", 2.4)
    bouton(o, x1 - 1.6, 4.2, z1, LAITON, 0.7, 0.7, 0.5, "agdh")
    def plateau(T): p(T); poussiere(T, 0.2, 5094); T.mettre(np.abs(T.disque(T.w * 0.30, T.h_ * 0.45, 0.95)) - 0.09, "#3a2616", 0.5)
    o.boite((x0 - 0.5, 9.0, 0.3), (x1 + 0.5, 9.8, z1 + 0.5), p, "agdr", h=(plateau, {"D": 4}), D=4)
    for x in (x0 + 0.1, x1 - 1.1): o.boite((x, 0, z1 - 1.1), (x + 1.0, 1.6, z1 - 0.1), p, "agdr", D=3.4, cle="pied"); o.boite((x, 0, 0.6), (x + 1.0, 1.6, 1.5), p, "agd", D=2.6, cle="piedr")
    def rev(T): plastique(T, "#a5382b", 5096, 0.3); cadran(T, T.w / 2, T.h_ * 0.54, T.w * 0.33, 0.7)
    with o.place(9.2, 9.8, 3.4, ry=-18): o.cylindre((0, 0.95, -0.4), (0, 0, 1), [(0.95, 0.9), (0.95, 0)], 8, avec(plastique, "#a5382b", 5096, 0.3), haut=rev, D=6, plein=False, avant=(0, -1, 0)); [o.boite((x - 0.3, 1.75, -0.3), (x + 0.3, 2.0, 0.3), LAITON, "agdh", D=4, cle="cloche") for x in (-0.55, 0.55)]
    with o.place(5.0, 9.8, 5.2, ry=14): livre(o, 4, 2.8, 3.8, 0.7)
    def ve(T): T.fond("#a9bcbd"); T.c *= (0.8 + 0.3 * bruit3(T.P, 1.2, 5097, 2))[..., None]; T.mettre(T.h_ - T.t - 0.5, "#7d6a4a", 0.7)
    o.cylindre((7.4, 9.8, 2.8), (0, 1, 0), [(0.62, 1.6), (0.52, 0)], 6, ve, haut=lambda T: (ve(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.42), "#5f6f70", 1)), D=5, plein=False)
    def rempli(T): linge_vrac(T, 5099, ("#d2cdbd", "#8a4a40", "#5c7282", "#b9b09a")); T.mettre(-T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.1), "#a98a62", 1, haut=0.2)
    with o.place(13.0, 0, 5.6, ry=-62):
        with o.si_ferme(): o.boite((-3.2, 0, -1.7), (3.2, 2.3, 1.6), cl, "gd", D=3.4, r=(cl, {"D": 2}), h=(rempli, {"D": 4.4}))
        with o.si_ouvert(): o.boite((-3.2, 0, -1.7), (3.2, 2.3, 1.6), cl, "gd", D=3.4, r=(cl, {"D": 2})); caisse_vide(o, -3.2, 3.2, -1.7, 1.6, 0.3, 2.3, cl, 0.3, g=5100, bord=False, faces="agdr")
        o.boite((-3.5, 0, 1.6), (3.5, 2.6, 2.1), p, "agdhr", D=4); bouton(o, 0, 1.3, 2.1, LAITON, 1.2, 0.5, 0.45, "ahb", "poignee_t")
    page(o, 5.4, 0.12, 10.0, -20, 0, w=2.6, h=2.0, D=5)


# ------------------------------------------------------------------------------------------------ casiers à bière
def casier_plastique(o, w, h, p, coul, nom, vides=0.3):
    """Casier de plastique ajouré, bouteilles debout, quelques places vides ; centre au sol."""
    k_ = avec(plastique, coul, 5101, 0.25, 0.5); C = ("#4f3218", "#3a5430", "#4f3218", "#46301c")
    def paroi(T):
        n = max(3, round(T.w / 1.3)); T.fond("#17120d")
        for i in range(n): cx = (i + 0.5) * T.w / n; peindre_corps(T, T.rect(cx - 0.52, 0.2, cx + 0.52, T.h_, 0.1), C[(i * 2 + 1) % 4], cx, 1.1, 0.2)
        T.a[:] = 1; m = T.w / 2; decoupe(T, k_, np.minimum(np.minimum(T.rect(-1, -1, T.w + 1, 0.55), T.rect(-1, T.h_ * 0.42, T.w + 1, T.h_ + 1)), np.minimum(T.rect(-1, -1, 0.5, T.h_ + 1), T.rect(T.w - 0.5, -1, T.w + 1, T.h_ + 1))))
        if T.w > 6: T.mettre(T.rect(m - 1.9, T.h_ * 0.52, m + 1.9, T.h_ * 0.86, 0.6), "#e2dccb", 0.9); T.texte("MALT", m, T.h_ * 0.695, 0.95, "#3a2a1c", force=0.95, etire=0.95)
        else: T.mettre(T.rect(m - 0.9, T.h_ * 0.52, m + 0.9, T.h_ * 0.72, 0.2), "#120e0b", 1)
        T.crasse(0.2, 5103, 0.7, 0.7)
    def dessus(T):
        a = np.random.default_rng(sum(map(ord, nom))); T.fond("#100d0a"); nx, ny = max(3, round(T.w / 1.3)), max(2, round(T.h_ / 1.3))
        for i in range(nx):
            for j in range(ny):
                x, y = (i + 0.5) * T.w / nx, (j + 0.5) * T.h_ / ny
                if a.random() > vides: T.mettre(T.disque(x, y, 0.52), C[(i + 2 * j) % 4], 1, haut=0.3, rond=0.4); T.mettre(T.disque(x, y, 0.27), ("#a8892f", "#b9bcbe", "#8a2f26")[(i * j + i) % 3], 1, haut=0.25, rond=0.15)
        for i in range(1, nx): T.mettre(np.abs(T.s - i * T.w / nx) - 0.07, coul, 0.8, haut=0.1)
        for j in range(1, ny): T.mettre(np.abs(T.t - j * T.h_ / ny) - 0.07, coul, 0.8, haut=0.1)
        T.mettre(-T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.35), coul, 1, haut=0.25)
    with o.piece("plast" + nom): pa = (paroi, {"D": 5}); o.boite((-w / 2, 0, -p / 2), (w / 2, h, p / 2), None, "", a=pa, r=(paroi, {"D": 2}), g=pa, d=pa); o.plan([(-w / 2, h - 0.05, -p / 2), (w / 2, h - 0.05, -p / 2), (w / 2, h - 0.05, p / 2), (-w / 2, h - 0.05, p / 2)], dessus, D=5)


def canette(o, v=0):
    """Canette vide couchée, un peu écrasée."""
    C = (("#a8322a", "#e2ddcd"), ("#3f6f4a", "#e2ddcd"), ("#2f5a8f", "#c9ccce"))[v % 3]; b = avec(acier, "#b9bcbe", 5111, "s", 0.4)
    def p(T): T.fond(C[0]); T.mettre(np.abs(T.t - T.h_ * 0.5) - T.h_ * 0.16, C[1], 0.95); T.mettre(np.minimum(T.t, T.h_ - T.t) - 0.12, "#b9bcbe", 1); T.b += 0.3
    with o.piece("canette%d" % (v % 3)): o.cylindre((-0.95, 0.55, 0), (1, 0, 0), [(0.55, 1.9), (0.55, 0)], 6, p, haut=b, bas=b, D=5, plein=False)


@meuble("t1_caisses_biere", (1, 1, 1), matiere="tissu")
def t1_caisses_biere(o):
    """Casiers à bière en plastique, empilés de travers, un renversé devant."""
    with o.place(4.6, 0, 3.1, ry=3): casier_plastique(o, 6.8, 4.4, 5.6, "#a5382b", "rouge")
    with o.place(11.3, 0, 3.0, ry=-4): casier_plastique(o, 6.6, 4.4, 5.6, "#3f6a46", "verte", 0.5)
    with o.place(7.9, 4.35, 3.2, ry=8): casier_plastique(o, 6.8, 4.2, 5.6, "#c79a2c", "jaune", 0.2)
    with o.place(4.6, 2.75, 9.0, ry=18, rx=80): casier_plastique(o, 6.4, 4.4, 5.4, "#3f5f86", "bleue", 0.7)
    for x, z, a, v in ((11.0, 9.0, 24, 0), (13.0, 11.6, -50, 1), (9.8, 13.6, 80, 2)):
        with o.place(x, 0, z, ry=a): canette(o, v)


# ------------------------------------------------------------------------------------------------ corbeille de rue
def fouillis_ordures(T, g=71, n=30, fond_="#242a2b"):
    T.fond(fond_); r_ = np.random.default_rng(g)
    for k in range(n): a, x0, y0, u, w = r_.uniform(0, 3.1), r_.uniform(0, T.w), r_.uniform(0, T.h_), r_.uniform(0.4, 1.1), r_.uniform(0.3, 0.8); x, y = (T.s - x0) * math.cos(a) + (T.t - y0) * math.sin(a), -(T.s - x0) * math.sin(a) + (T.t - y0) * math.cos(a); d = np.maximum(np.abs(x) - u, np.abs(y) - w); T.c *= (1 - 0.35 * np.exp(-np.maximum(d, 0) / 0.2) * (d > 0))[..., None]; T.mettre(d, ("#d6d0c0", "#a8322a", "#a98357", "#3f6f9a", "#8f9a4a", "#d9b45f", "#b9bcbe")[int(r_.integers(7))], 1, haut=0.3, rond=0.25)


@meuble("t1_corbeille_rue", (1, 1, 1), matiere="metal")
def t1_corbeille_rue(o):
    """Corbeille de rue en lames de bois et fonte, débordante, papiers au pied."""
    b = fil_bois("#8a6a47", "#5a432c", 5131, 0.8, 0.65, 0.25); f = avec(peinture, "#2f4238", 5132, 0.5, 0.2); cx, cz, N, r = 7.2, 5.0, 10, 4.0
    def lames(T): b(T); k = (T.s / T.w * 2) % 1; T.a = np.where((k > 0.13) & (k < 0.87), 1.0, 0.0); L = Copie(T); f(L); q = np.minimum(np.abs(T.t - 1.2), np.abs(T.t - T.h_ + 1.2)) < 0.34; T.c = np.where(q[..., None], L.c, T.c); T.a = np.where(q, 1.0, T.a); T.h += np.where(q, 0.25, 0)
    n0 = len(o.faces)
    with o.piece("lames"): o.cylindre((cx, 1.2, cz), (0, 1, 0), [(r, 11.8), (r * 0.92, 0)], N, lames, D=4, garder=lambda k: k != 5)
    [ajouree(q) for q in o.faces[n0:]]
    o.cylindre((cx, 1.2, cz), (0, 1, 0), [(r * 0.90, 11.8), (r * 0.82, 0)], 8, lambda T: (sac_noir(T, 5134, "#2b3a3f"), setattr(T, "c", T.c * 0.8)), D=2.4, garder=lambda k: k != 4); o.cylindre((cx, 12.7, cz), (0, 1, 0), [(r + 0.25, 0.9), (r + 0.25, 0)], N, f, D=4, garder=lambda k: k != 5)
    def haut(T): fouillis_ordures(T); L = Copie(T); f(L); T.c = np.where((T.disque(T.w / 2, T.h_ / 2, r - 0.2) > 0)[..., None], L.c, T.c)
    o._bout_plat((cx, 13.5, cz), (0, 1, 0), r + 0.2, N, haut, "haut", 5)
    def picto(T): f(T); b_ = lambda *q: T.mettre(np.minimum.reduce(q), "#e2ddcd", 0.95); b_(T.disque(1.0, 0.75, 0.3), T.trait(1.0, 1.2, 1.0, 2.1, 0.46), T.trait(1.0, 1.35, 1.75, 1.7, 0.24), T.trait(0.95, 2.1, 0.7, 3.0, 0.26), T.trait(1.05, 2.1, 1.3, 3.0, 0.26), T.poly([(1.75, 2.2), (2.5, 2.2), (2.35, 3.0), (1.9, 3.0)]), T.rect(2.0, 1.55, 2.2, 1.75))
    o.boite((cx - 1.5, 6.6, cz + r - 0.35), (cx + 1.5, 10.0, cz + r + 0.12), f, "agdh", D=4, a=(picto, {"D": 6}))
    def pizza(T): T.fond("#d2ccba"); T.mettre(np.abs(T.t - T.h_ / 2) - 0.5, "#a8322a", 0.9)
    q = (avec(uni("#c0b9a6")), {"D": 3})
    with o.place(cx - 0.8, 13.2, cz + 0.6, ry=30, rz=16): o.boite((-1.5, 0, -1.2), (1.5, 1.6, 1.2), None, "", h=(pizza, {"D": 5}), a=(pizza, {"D": 5}), g=q, d=q)
    with o.place(cx + 1.8, 13.3, cz - 0.6, rz=30, ry=-20): gobelet(o)
    o.cylindre((cx, 0, cz), (0, 1, 0), [(1.4, 1.3), (2.2, 0.3)], 8, f, D=3.6)
    with o.place(9.8, 0, 11.8, ry=-30): canette(o, 0)
    page(o, 5.2, 0.12, 12.4, 26, 0, w=3.4, h=4.4, D=5); page(o, 8.0, 0.16, 14.0, -50, 1, w=2.6, h=2.6, D=5)


# ------------------------------------------------------------------------------------------------ fût brûle-tout
@meuble("t1_fut_brule", (1, 1, 1), matiere="metal")
def t1_fut_brule(o):
    """Fût percé où l'on s'est chauffé : tôle bleue brûlée, planches calcinées, cendres au pied."""
    cx, cz, N = 7.4, 5.2, 10; cer = lambda y, r_: [(cx + r_ * math.sin(2 * math.pi * (k - 0.5) / N), y, cz + r_ * math.cos(2 * math.pi * (k - 0.5) / N)) for k in range(N)]
    def tole_(T):
        fonte(T, "#6d4a32", 5151, 0.6); y = T.P[..., 1]; q = bruit3(T.P, 0.55, 5152, 4); T.c = mel(T.c, hexa("#3f6078"), 0.9 * lisse(0.50, 0.56, q + 0.05 * (7 - np.abs(y - 6)) / 7)); T.c = mel(T.c, hexa("#1d1a18"), 0.85 * lisse(9.5, 13.0, y + 3.5 * (q - 0.5))); T.c = mel(T.c, hexa("#c2a58c"), 0.35 * lisse(0.62, 0.8, bruit3(T.P, 0.8, 5153, 3)) * lisse(6, 10, y))
        [T.mettre(np.abs(y - yy) - 0.30, "#7a5236", 0.7, haut=0.45, rond=0.3) for yy in (4.2, 8.7)]
        if int(round(math.degrees(math.atan2(T.n[0], T.n[2])) / 36)) % 2: T.mettre(np.hypot(T.s - T.w / 2, y - 6.4) - 0.42, "#0d0b0a", 1, haut=-0.2, rond=0.1); T.mettre(np.abs(np.hypot(T.s - T.w / 2, y - 6.4) - 0.5) - 0.08, "#8a5a34", 0.8)
    o.gaine([cer(13.0, 4.45), cer(0, 4.4)], tole_, D=4, sauf=(5,))
    for k in range(8): a0, a1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8; q = lambda a, y: (cx + 4.2 * math.sin(a), y, cz + 4.2 * math.cos(a)); o.plan([q(a1, 13.0), q(a0, 13.0), q(a0, 10.2), q(a1, 10.2)], avec(fonte, "#1f1b18", 5156, 0.2), "ded", 2.2, ao=0.5)
    def cendres(T): T.fond("#4a4642"); T.grain(0.35, 1.8, 5157, 3); T.h += 0.6 * bruit3(T.P, 1.2, 5158, 3); T.c = mel(T.c, hexa("#16130f"), 0.8 * lisse(0.5, 0.6, bruit3(T.P, 0.8, 5159, 3)))
    o._bout_plat((cx, 11.0, cz), (0, 1, 0), 4.3, 8, cendres, "cendres", 3.6)
    def char(T): bois(T, "#4a3a2c", "#241a12", g=5161, contraste=0.6, use=0); u = T.s / T.w if T.w > T.h_ else T.t / T.h_; T.c *= (0.55 + 0.7 * np.abs(u * 2 - 1))[..., None]; T.mettre(np.minimum(np.abs((T.s * 0.8) % 1 - 0.5), np.abs((T.t * 0.8) % 1 - 0.5)) - 0.04, "#0c0a08", 0.6)
    for a, b, w in (((4.4, 11.2, 6.6), (9.6, 14.0, 2.2), 1.1), ((10.6, 11.0, 7.0), (6.0, 14.1, 5.2), 0.9), ((7.6, 11.0, 2.2), (8.0, 14.2, 7.8), 0.8)): o.barre(a, b, w, 0.7, char, "ahrgd", D=3.6)
    ajouree(o.plan([(7.4, 0.1, 9.4), (14.6, 0.1, 9.4), (14.6, 0.1, 14.8), (7.4, 0.1, 14.8)], lambda T: flaque(T, "#3b3734", 5163, 0.14, 0.62), D=3.6))
    with o.place(12.2, 0, 12.2, ry=38): o.boite((-2.6, 0, -0.6), (2.6, 0.7, 0.6), char, "agdh", D=3.6)
    def brique(T): T.fond("#8a4a34"); T.grain(0.14, 3, 5165, 3); T.crasse(0.3, 5166)
    with o.place(12.9, 0, 8.4, ry=-20): o.boite((-1.5, 0, -0.75), (1.5, 1.3, 0.75), brique, "agdh", D=4.4)


# ------------------------------------------------------------------------------------------------ vêtements
def cintre(o):
    def f(T): vide(T); d = np.minimum(T.trait(0.4, T.h_ - 0.4, T.w - 0.4, T.h_ - 0.4), np.minimum(T.trait(0.4, T.h_ - 0.4, T.w / 2, 1.5), T.trait(T.w - 0.4, T.h_ - 0.4, T.w / 2, 1.5))); decoupe(T, avec(bois, "#a5784a", "#7a5430", g=5201, contraste=0.4, use=0.3), np.minimum(d, np.where(T.t < 1.3, np.abs(T.disque(T.w / 2, 0.8, 0.5)), 9)) - 0.17)
    ajouree(o.plan([(-2.8, 0, -1.6), (2.8, 0, -1.6), (2.8, 0, 1.6), (-2.8, 0, 1.6)], f, ("cintre",), 5.5, ao=0.2))


def froisse(coul, g, cx=0.0, cz=0.0, motif=None, n=4):
    """Peintre d'un tissu en tas : plis souples qui rayonnent du milieu."""
    def t(T):
        T.fond(coul); X, Z = T.P[..., 0] - cx, T.P[..., 2] - cz; q = bruit3(T.P, 0.30, 5200 + g, 2); s = np.sin(np.arctan2(X, Z) * n + 4.5 * q + 0.45 * np.hypot(X, Z) + g)
        if motif: motif(T)
        T.h += 0.14 * s; T.c *= (0.95 + 0.09 * s + 0.35 * (q - 0.5) - 0.12 * lisse(-0.72, -1.0, s))[..., None]; T.trame(0.03); T.crasse(0.12, 5210 + g, 0.5, 0.5, (0.3, 0.26, 0.18))
    return t


def chiffon(o, x, y, z, w, p, h, coul, g, ry=0, motif=None):
    """Vêtement jeté en tas : dessus plat, flancs en vagues, bords étalés."""
    a = np.random.default_rng(g); t = froisse(coul, g, x, z, motif); n = 8; v = [(1 if k % 2 else -1) * a.uniform(0.4, 1.0) for k in range(n)]
    def R(yy, k_, amp, dy): return [(math.sin(2 * math.pi * (k + 0.5) / n - math.pi / 2) * w * k_ * (1 + amp * v[k]), yy + dy * v[(k + 1) % n], math.cos(2 * math.pi * (k + 0.5) / n - math.pi / 2) * p * k_ * (1 + amp * v[k])) for k in range(n)]
    with o.place(x, y, z, ry=ry):
        with o.piece("chiffon%d" % g): A_, B_, C_ = R(h, 0.20, 0.25, 0), R(h * 0.58, 0.37, 0.16, h * 0.13), R(0.03, 0.47, 0.12, 0); o.gaine([A_, B_, C_], t, D=4, ao=0.35); o.bouchon(A_[::-1], t, D=4, ao=0.3)


def carreaux(c): return lambda T: [T.mettre(np.abs((q * 0.8) % 1 - 0.5) - 0.14, c, 0.55) for q in (T.P[..., 0], T.P[..., 2])]


@meuble("t1_tas_vetements", (1, 1, 1), matiere="tissu")
def t1_tas_vetements(o):
    """Tas de vêtements jetés d'une armoire : chemise à carreaux, jean, pull, cintre et basket."""
    ray = lambda T: T.mettre(np.abs((T.P[..., 0] * 0.7 + T.P[..., 1]) % 1 - 0.5) - 0.2, "#d8d2c0", 0.7)
    chiffon(o, 5.2, 0, 4.6, 10.4, 8.4, 3.6, "#3a4f6e", 1, 10); chiffon(o, 10.4, 0, 5.2, 9.4, 8.6, 2.6, "#7a3a32", 2, -20, carreaux("#2b2b2e")); chiffon(o, 6.6, 2.2, 5.4, 7.4, 6.2, 2.4, "#8d8570", 3, 40); chiffon(o, 9.6, 1.6, 3.6, 6.6, 5.4, 2.6, "#4a5a46", 4, 70, ray)
    with o.place(10.4, 0, 13.6, ry=20): linge_plie(o, "agdhr", 4.4, 1.9, 4.0, ("#c9c3b0", "#a8772f"), "linge_t", ep=0.95)
    with o.place(3.6, 3.75, 5.0, ry=24, rx=6): cintre(o)
    with o.place(7.4, 0, 11.6, ry=-30): soulier(o, "#d8d3c4", 0, 13, "#a5382b")


@meuble("t1_panier_linge", (1, 1, 1), matiere="tissu")
def t1_panier_linge(o):
    """Panier à linge en osier bleu, débordant ; couvercle contre le flanc, une chaussette au sol."""
    def osier(T): y = T.t / 0.75; j = np.floor(y); x = T.s / 1.05 + 0.5 * (j % 2); T.fond("#5f8193"); T.c *= (0.84 + 0.22 * np.abs(np.sin(math.pi * x)) * np.sin(math.pi * (y % 1)))[..., None]; T.h += 0.07 * np.abs(np.sin(math.pi * x)); T.mettre(np.minimum(np.abs(T.t - 0.45), np.abs(T.t - T.h_ + 0.45)) - 0.42, "#4d6d7f", 0.9, haut=0.16, rond=0.2); T.crasse(0.2, 5221, 0.6, 0.7, (0.3, 0.25, 0.16)); T.usure("#a5b4b8", 0.5, 0.12, 5222, 1.6)
    x0, x1, z0, z1, H = 2.8, 11.4, 0.9, 7.7, 8.8; e = 0.5
    o.plan([(x0 - e, H, z1 + e), (x1 + e, H, z1 + e), (x1, 0, z1), (x0, 0, z1)], osier, D=4.2); o.plan([(x0 - e, H, z0 - 0.3), (x0 - e, H, z1 + e), (x0, 0, z1), (x0, 0, z0)], osier, "fl", D=4); o.plan([(x1 + e, H, z1 + e), (x1 + e, H, z0 - 0.3), (x1, 0, z0), (x1, 0, z1)], osier, "fl2", D=4); o.plan([(x1 + e, H, z0 - 0.3), (x0 - e, H, z0 - 0.3), (x0, 0, z0), (x1, 0, z0)], osier, D=1.4)
    o.plan([(x0 - e, H - 0.1, z0 - 0.3), (x1 + e, H - 0.1, z0 - 0.3), (x1 + e, H - 0.1, z1 + e), (x0 - e, H - 0.1, z1 + e)], lambda T: (linge_vrac(T, 5225, ("#7a3a32", "#c9b98a", "#6f7f5a", "#d2cdbd")), T.mettre(-T.rect(0.45, 0.45, T.w - 0.45, T.h_ - 0.45), "#4d6d7f", 1, haut=0.2)), D=3.6)
    chiffon(o, 6.0, H - 0.3, 4.6, 7.4, 6.4, 2.6, "#6f7f5a", 31, 10, carreaux("#d2cdbd")); chiffon(o, 9.2, H - 0.2, 4.0, 5.0, 5.4, 1.9, "#b98a3a", 32, 60)
    ro = drap("#8a3f36", 5227, 0.35); bande(o, [(6.6, H + 0.9, 6.6), (6.6, H + 0.5, z1 + e + 0.2), (6.5, 5.0, z1 + 0.65)], 2.4, ro, 4.2); cr = drap("#c9bf9c", 5228, 0.35); o.plan([(x0 - e - 0.12, H + 0.3, 3.4), (x0 - e - 0.12, H + 0.3, 5.8), (x0 - 0.42, 3.6, 5.6), (x0 - 0.42, 3.8, 3.6)], cr, D=4.2)
    with o.place(12.8, 0, 4.6, rz=14): o.boite((0, 0, -3.6), (0.7, 7.8, 3.6), osier, "agdhr", D=3.6)
    def sock(T): vide(T); decoupe(T, avec(tissu, "#c9c3b0", 5229, 0.05, 0.08, 0), np.minimum(T.trait(0.8, 0.8, T.w - 1.4, 0.9, 1.1), T.trait(T.w - 1.4, 0.9, T.w - 0.9, T.h_ - 0.8, 1.1))); T.mettre(T.s - 0.9, "#a5382b", 0.8)
    with o.place(5.0, 0.15, 10.2, ry=-20): ajouree(o.plan([(-1.8, 0, -1.2), (1.8, 0, -1.2), (1.8, 0, 1.2), (-1.8, 0, 1.2)], sock, D=5.5, ao=0.2))
    chiffon(o, 10.4, 0, 9.8, 4.4, 3.6, 1.3, "#4a5a6e", 33, 30)


# ------------------------------------------------------------------------------------------------ sac à main
@meuble("t1_sac_a_main", (1, 1, 1), matiere="tissu")
def t1_sac_a_main(o):
    """Sac à main de cuir rouge renversé : portefeuille, papiers, rouge à lèvres, clés, téléphone éparpillés."""
    cu = lambda T: (plastique(T, "#7d2f2b", 5241, 0.3, 0.7), T.grain(0.06, 3, 5242, 3), T.crasse(0.2, 5243, 0.6, 0.6, (0.2, 0.14, 0.1)))
    def av(T): cu(T); T.couture([(0.35, 0.35), (T.w - 0.35, 0.35), (T.w - 0.35, T.h_ - 0.35), (0.35, T.h_ - 0.35)], "#c99a86", ferme=True); T.mettre(T.rect(T.w / 2 - 0.6, 0.5, T.w / 2 + 0.6, 1.5, 0.15), "#b99a4e", 1, haut=0.2, rond=0.12, brillant=0.6)
    with o.place(5.4, 1.35, 3.6, ry=14, rx=90):                                              # sur le dos, l'ouverture vers nous
        o.coussin((-3.2, 0, -1.35), (3.2, 4.4, 1.35), cu, 0.6, "rgd", D=4.6, r=av, sr=cu, h=lambda T: (cu(T), T.mettre(T.rect(0.25, 0.3, T.w - 0.25, T.h_ - 0.3, 0.2), "#1c1210", 1, haut=-0.3), T.mettre(np.abs(T.rect(0.25, 0.3, T.w - 0.25, T.h_ - 0.3, 0.2)) - 0.10, "#b99a4e", 0.8)))
        def anse(T): vide(T); decoupe(T, cu, ligne_souple(T, [(0.5, T.h_), (0.6, 1.6), (T.w / 2, 0.4), (T.w - 0.6, 1.6), (T.w - 0.5, T.h_)]) - 0.32)
        ajouree(o.plan([(-2.2, 7.6, 0.9), (2.2, 7.6, 0.9), (2.2, 4.3, 0.5), (-2.2, 4.3, 0.5)], anse, "anse", 5, double=True, ao=0.3))
    def tel(T): plastique(T, "#1b1d20", 5247, 0.4); fissure(T, T.w * 0.4, T.h_ * 0.4, 3, 8, 1.4, "#8f9aa0", 2)
    with o.place(10.8, 0, 4.4, ry=-32): o.boite((-0.85, 0, -1.6), (0.85, 0.35, 1.6), avec(plastique, "#26282b", 5246), "agd", D=5, h=(tel, {"D": 7}))
    def porte(T): cu(T); T.c *= np.array([0.62, 0.9, 1.1]); T.mettre(np.abs(T.s - T.w / 2) - 0.06, "#1b1210", 0.7); T.couture([(0.25, 0.25), (T.w - 0.25, 0.25), (T.w - 0.25, T.h_ - 0.25), (0.25, T.h_ - 0.25)], "#d2c4a8", ferme=True)
    with o.place(9.2, 0, 8.4, ry=24): o.boite((-1.8, 0, -1.2), (1.8, 0.5, 1.2), cu, "agd", D=5, h=(porte, {"D": 6}))
    def billet(T): papier(T, "#a9b79a", 5249, 0.3); T.mettre(np.abs(T.rect(0.2, 0.2, T.w - 0.2, T.h_ - 0.2)) - 0.06, "#5d6f52", 0.8); T.mettre(T.disque(T.w * 0.5, T.h_ * 0.5, 0.45), "#6f8263", 0.8)
    for x, z, a in ((12.2, 8.6, 40), (5.4, 11.4, -20)):
        with o.place(x, 0.12, z, ry=a): o.plan([(-1.4, 0, -0.7), (1.4, 0, -0.7), (1.4, 0, 0.7), (-1.4, 0, 0.7)], billet, "billet", 6)
    page(o, 13.0, 0.1, 4.8, 16, 2, w=2.4, h=3.0, D=5.5)
    with o.place(11.6, 0.32, 10.8, ry=30): tube(o, (0, 0, 0), (1.0, 0, 0), 0.32, avec(plastique, "#b99a4e", 5251, 0.5), 6, 5, "a"); tube(o, (1.0, 0, 0), (1.7, 0, 0), 0.24, avec(uni("#a5263a")), 5, 5, "b")
    def cles_(T): vide(T); m = avec(acier, "#b9a45e", 5253, "s", 0.5); decoupe(T, avec(acier, "#a9adb0", 5254, "s", 0.5), np.abs(T.disque(1.1, T.h_ / 2, 0.75)) - 0.13); decoupe(T, m, np.minimum(np.minimum(T.disque(2.0, 0.8, 0.5), T.trait(2.0, 0.8, 3.8, 0.5, 0.24)), np.minimum(T.disque(2.0, 1.8, 0.5), T.trait(2.0, 1.8, 3.6, 2.3, 0.24))))
    with o.place(3.4, 0.14, 9.2, ry=14): ajouree(o.plan([(-2.0, 0, -1.3), (2.0, 0, -1.3), (2.0, 0, 1.3), (-2.0, 0, 1.3)], cles_, D=7, ao=0.2))


# ------------------------------------------------------------------------------------------------ présentoir à journaux
def une_journal(T, titre="LE MATIN"):
    papier(T, "#d8d2be", 5235, 0.3); T.texte(titre, T.w / 2, 0.75, 0.75, "#1d1f22", etire=0.95); T.mettre(np.abs(T.t - 1.35) - 0.05, "#3a3d42", 0.9); T.mettre(T.rect(0.4, 1.7, T.w * 0.55, 3.6), "#7d8388", 1); T.mettre(T.poly([(0.6, 3.5), (1.4, 2.3), (2.2, 3.0), (2.9, 2.2), (3.2, 3.5)]), "#4a5055", 1); lignes(T, T.w * 0.60, 1.7, T.w - 0.4, 3.6, 0.34, "#4a4e54", 0.85, 3, 0.13, 0); lignes(T, 0.4, 3.9, T.w - 0.4, T.h_ - 0.2, 0.34, "#4a4e54", 0.85, 5, 0.13, 0)


@meuble("t1_presentoir_journaux", (1, 1, 1), matiere="metal")
def t1_presentoir_journaux(o):
    """Distributeur de journaux bleu sur pied, vitre brisée, la dernière édition encore dedans."""
    b = avec(peinture, "#35597f", 5231, 0.9, 0.2); x0, x1, y0, y1, z0, z1 = 4.4, 12.4, 4.4, 13.8, 0.6, 7.6
    def flanc(T): b(T); T.mettre(T.rect(0.8, 1.0, T.w - 0.8, 4.2, 0.1), "#d9d4c4", 0.9); T.texte("PRESSE", T.w / 2, 2.6, 1.0, "#8a2f26", etire=0.9); T.mettre(np.abs(T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.35, 0.2)) - 0.06, "#1f3650", 0.6)
    o.boite((x0, y0, z0), (x1, y1, z1), None, "", g=(flanc, {"D": 4.4}), d=(flanc, {"D": 4.4}), r=(b, {"D": 1.4}))
    def face(T): b(T); T.a = np.minimum(T.a, 1 - T.m(T.rect(0.9, 1.0, T.w - 0.9, 6.2, 0.15), 0.1)); T.mettre(np.abs(T.rect(0.9, 1.0, T.w - 0.9, 6.2, 0.15)) - 0.14, "#1f3650", 0.8); T.mettre(T.rect(T.w / 2 - 1.6, 7.0, T.w / 2 + 1.6, 7.6, 0.2), "#b9bdbd", 1, haut=0.3, rond=0.15, brillant=0.5); T.mettre(T.rect(T.w - 1.9, 7.9, T.w - 0.9, 8.9, 0.1), "#8d9294", 1, haut=0.15, rond=0.1); T.mettre(T.rect(T.w - 1.5, 8.1, T.w - 1.3, 8.5), "#101214", 1)
    ajouree(o.plan([(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], face, D=5)); cavite(o, x0 + 0.6, 7.2, 1.2, x1 - 0.6, 13.0, z1 - 0.03, lambda T: (b(T), setattr(T, "c", T.c * 0.45)), "rgdb", 2.2, 0.6)
    o.plan([(x0 + 1.1, 12.4, 6.6), (x1 - 1.1, 12.4, 6.6), (x1 - 1.1, 7.3, 6.9), (x0 + 1.1, 7.3, 6.9)], une_journal, D=6, ao=0.4); ajouree(o.plan([(x0 + 0.9, y1 - 1.0, z1 + 0.02), (x1 - 0.9, y1 - 1.0, z1 + 0.02), (x1 - 0.9, y1 - 6.2, z1 + 0.02), (x0 + 0.9, y1 - 6.2, z1 + 0.02)], lambda T: vitre(T, 2, 7, 0.2), D=5, ao=0.0))
    o.boite((x0 - 0.3, y1, z0 - 0.1), (x1 + 0.3, y1 + 0.8, z1 + 0.5), b, "agdr", h=(lambda T: (b(T), poussiere(T, 0.25, 5237)), {"D": 4}), D=4)
    def tranche(T): papier(T, "#cfc8b4", 5239); T.mettre(np.abs((T.t * 5) % 1 - 0.5) - 0.2, "#8f897a", 0.5)
    with o.place(8.6, y1 + 0.8, 4.0, ry=-14): o.boite((-2.6, 0, -2.0), (2.6, 0.7, 2.0), tranche, "agd", D=4.4, h=(une_journal, {"D": 5}))
    pi = avec(fonte, "#3a3f43", 5241, 0.4); o.boite((7.2, 0.5, 3.2), (9.6, y0, 5.2), pi, "agdr", D=3.4); o.boite((5.4, 0, 1.6), (11.4, 0.55, 6.8), pi, "agdh", D=3); o.boite((x0 + 0.4, y0 - 0.02, z0 + 0.4), (x1 - 0.4, y0, z1 - 0.4), avec(uni("#17202b")), "b", D=1)


# ------------------------------------------------------------------------------------------------ armoire à dossiers
@ouvrable("t1_classeur_metal", (1, 2, 1), matiere="metal")
def t1_classeur_metal(o):
    """Armoire à dossiers beige à quatre tiroirs, l'un tiré à fond, bourré de chemises suspendues."""
    m = avec(peinture, "#9a9684", 5251, 0.45, 0.2); x0, x1, z0, z1, H = 4.2, 11.8, 0.6, 9.6, 20.8; al = avec(acier, "#b3b6b2", 5252, "s", 0.5); h = (H - 0.9) / 4
    f = (m, {"D": 3}); o.boite((x0, 0, z0), (x1, H, z1), None, "", g=f, d=f, r=(m, {"D": 1.2}), h=(lambda T: (m(T), poussiere(T, 0.3, 5253)), {"D": 3.4}))
    def etiq(T, y, g): T.mettre(T.rect(T.w / 2 - 1.2, y + 0.8, T.w / 2 + 1.2, y + 1.7, 0.05), "#8d8f88", 1, haut=0.08, rond=0.08); T.mettre(T.rect(T.w / 2 - 1.05, y + 0.92, T.w / 2 + 1.05, y + 1.58), "#e2ddcb", 1); lignes(T, T.w / 2 - 0.9, y + 1.0, T.w / 2 + 0.9, y + 1.5, 0.26, "#4a4e52", 0.85, g, 0.11, 0)
    def face(T):
        m(T)
        for i in range(4):
            y = 0.35 + i * h
            if i == 1: T.mettre(T.rect(0.35, y, T.w - 0.35, y + h - 0.15), "#15140f", 1); continue
            T.mettre(np.abs(T.rect(0.35, y, T.w - 0.35, y + h - 0.15, 0.08)) - 0.08, "#45433a", 0.85, haut=-0.12, rond=0.05); etiq(T, y, i)
        T.mettre(T.disque(T.w - 0.75, 1.0, 0.24), "#b9bcb8", 1, haut=0.1, rond=0.1); T.usure("#7d6a4e", 0.7, 0.10, 5255, 1.6)
    o.plan([(x0, H, z1), (x1, H, z1), (x1, 0, z1), (x0, 0, z1)], face, D=4.6)
    for i in (0, 2, 3): y = H - 0.35 - i * h - 2.6; o.boite((6.6, y - 0.25, z1), (9.4, y + 0.25, z1 + 0.55), al, "ahb", D=5, cle="tire")
    y1 = H - 0.35 - h; yb = y1 - h + 0.15; zt = 15.6; o.boite((x0 + 0.5, yb + 0.2, z1), (x1 - 0.5, y1 - 0.9, zt), m, "gd", D=3, b=(m, {"D": 1.4})); o.boite((x0 + 0.35, yb, zt), (x1 - 0.35, y1, zt + 0.4), m, "gdhbr", a=(lambda T: (m(T), T.mettre(np.abs(T.rect(0.14, 0.14, T.w - 0.14, T.h_ - 0.14, 0.1)) - 0.06, "#5a5748", 0.7), etiq(T, 0, 7)), {"D": 5}), D=3.4); y = y1 - 2.6; o.boite((6.6, y - 0.25, zt + 0.4), (9.4, y + 0.25, zt + 0.95), al, "ahb", D=5, cle="tire")
    def chemises(T):
        T.fond("#2a261c"); r = np.random.default_rng(9); y = 0.1; C = ("#c3ad79", "#b97f5e", "#a4b19a", "#cfc6ae", "#c3ad79", "#8fa0ae")
        while y < T.h_ - 0.2: e = r.uniform(0.18, 0.34); T.mettre(T.rect(0.15, y, T.w - 0.15, y + e), C[int(r.integers(6))], 1, haut=0.2, rond=0.1); q = r.uniform(0.5, T.w - 1.9); T.mettre(T.rect(q, y - 0.05, q + 1.2, y + 0.16), "#e8e2d0", 0.95); y += e + 0.05
        T.mettre(np.minimum(T.s, T.w - T.s) - 0.16, "#6d6a5c", 1)
    with o.si_ferme(): o.plan([(x0 + 0.5, y1 - 0.9, z1), (x1 - 0.5, y1 - 0.9, z1), (x1 - 0.5, y1 - 0.9, zt), (x0 + 0.5, y1 - 0.9, zt)], chemises, D=5, ao=0.4)
    with o.si_ouvert(): caisse_vide(o, x0 + 0.5, x1 - 0.5, z1, zt, yb + 0.5, y1 - 0.9, m, 0.2, 2.6, fond_fouille("#2a261c", 5257, 3, "#cfc6ae"), bord=False, faces="agd")       # vidé : deux feuilles au fond
    with o.si_ferme(), o.place(8.2, y1 - 0.4, 13.0, ry=18, rx=-10, rz=4): o.plan([(-2.0, 0, -1.5), (2.0, 0, -1.5), (2.0, 0, 1.5), (-2.0, 0, 1.5)], lambda T: feuille(T, 2, 4), D=6)
    with o.place(7.6, H, 5.0, ry=12): pile_dossiers(o, 1.1, 2, 4.2)


# ------------------------------------------------------------------------------------------------ distributeur automatique
@ouvrable("t1_distributeur_snacks", (1, 2, 1), matiere="metal")
def t1_distributeur_snacks(o):
    """Distributeur de friandises éteint, vitre étoilée, étages à moitié vides."""
    n = avec(peinture, "#2a3138", 5271, 0.5, 0.2); x0, x1, z0, z1, H = 1.2, 14.8, 0.6, 13.4, 28.8
    f = (lambda T: (n(T), T.mettre(np.abs(T.t - T.h_ * 0.5) - 1.1, "#8a2f26", 0.85), T.mettre(np.abs(T.t - T.h_ * 0.5) - 0.2, "#d9b34a", 0.85)), {"D": 3}); o.boite((x0, 0.6, z0), (x1, H, z1), None, "", g=f, d=f, r=(n, {"D": 1}), h=(lambda T: (n(T), poussiere(T, 0.3, 5272)), {"D": 2})); o.boite((x0 + 0.4, 0, 1.2), (x1 - 0.4, 0.6, z1 - 0.4), avec(uni("#101214")), "agd", D=1.6)
    vx0, vx1, vy0, vy1 = x0 + 0.9, x0 + 9.7, 7.6, 24.8
    def face(T):
        n(T); H_ = H; T.mettre(T.rect(0.4, 0.4, T.w - 0.4, 3.2, 0.15), "#8a2f26", 1, haut=0.06, rond=0.1); T.texte("PAUSE", T.w * 0.36, 1.85, 1.6, "#e8dcae", etire=1.0); T.mettre(T.etoile(T.w * 0.80, 1.8, 1.0, 0.45, 5, 0.1), "#d9b34a", 1)
        d = T.rect(vx0 - x0, H_ - vy1, vx1 - x0, H_ - vy0, 0.1); T.a = np.minimum(T.a, 1 - T.m(d, 0.1)); T.mettre(np.abs(d) - 0.22, "#8d9294", 0.95, haut=0.15, rond=0.15)
        cx = (vx1 - x0 + T.w) / 2; T.mettre(T.rect(cx - 1.2, 5.2, cx + 1.2, 6.8, 0.08), "#0d1512", 1, haut=-0.08); T.texte("--:--", cx, 6.0, 0.55, "#2f5a3a")
        for i in range(12): x, y = cx - 0.8 + 0.8 * (i % 3), 8.0 + 0.85 * (i // 3); T.mettre(T.rect(x - 0.28, y - 0.28, x + 0.28, y + 0.28, 0.06), "#9da2a4", 1, haut=0.12, rond=0.08)
        T.mettre(T.rect(cx - 0.9, 12.6, cx + 0.9, 13.4, 0.1), "#0b0c0d", 1, haut=-0.15); T.mettre(T.rect(cx - 0.16, 14.4, cx + 0.16, 15.8, 0.05), "#0b0c0d", 1, haut=-0.15); T.mettre(np.abs(T.rect(cx - 0.6, 14.0, cx + 0.6, 16.2, 0.15)) - 0.08, "#8d9294", 0.9); T.mettre(T.rect(cx - 0.9, 18.2, cx + 0.9, 19.8, 0.2), "#0b0c0d", 1, haut=-0.2)
        T.mettre(T.rect(1.2, H_ - 6.6, 9.0, H_ - 3.4, 0.2), "#0b0c0d", 1, haut=-0.2, rond=0.1); T.mettre(T.rect(1.4, H_ - 6.4, 8.8, H_ - 4.4, 0.1), "#1f262b", 1, haut=0.1, rond=0.1); T.usure("#7d8387", 0.6, 0.10, 5273, 1.8)
    ajouree(o.plan([(x0, H, z1), (x1, H, z1), (x1, 0.6, z1), (x0, 0.6, z1)], face, D=4.4)); cavite(o, vx0 - 0.1, vy0 - 0.1, 6.4, vx1 + 0.1, vy1 + 0.1, z1 - 0.03, lambda T: (T.fond("#3d464b"), voile(T, 0.12, 5274), T.ombre_bord(0.35, 1.2)), "rgdb", 2, 0.5)
    C = ("#a8322a", "#c9992c", "#3f6f9a", "#5c8a4a", "#8a5a8a", "#d9d2be", "#b5622b")
    def etage(k, reste=1.0):
        def g(T):
            vide(T); r = np.random.default_rng(80 + k); p = T.w / 6
            for i in range(6):
                if r.random() < 0.34 or (reste < 1 and np.random.default_rng(900 + 7 * k + i).random() > reste): continue
                x = p * (i + 0.5); c = C[int(r.integers(7))]; h_ = T.h_ - 0.7 - r.uniform(0, 0.5); d = T.rect(x - p * 0.40, T.h_ - 0.45 - h_, x + p * 0.40, T.h_ - 0.45, 0.12); T.mettre(d, c, 1, haut=0.2, rond=0.2); T.a = np.maximum(T.a, T.m(d, 0.2)); T.mettre(np.maximum(d + 0.1, np.abs(T.t - T.h_ + 0.45 + h_ * 0.5) - 0.35), "#efe9d8", 0.85); T.mettre(T.disque(x, T.h_ - 0.45 - h_ * 0.22, 0.22), C[(k + i) % 7], 0.9)
            q = T.t > T.h_ - 0.45; T.c = np.where(q[..., None], hexa("#7d8386"), T.c); T.a = np.where(q, 1.0, T.a); [T.mettre(T.rect(p * (i + 0.5) - 0.35, T.h_ - 0.42, p * (i + 0.5) + 0.35, T.h_ - 0.08), "#e2ddcb", 0.95) for i in range(6)]
        return g
    for k in range(5):
        y = vy0 + 0.5 + 3.4 * k
        with o.si_ferme(): ajouree(o.plan([(vx0, y + 2.9, 11.4), (vx1, y + 2.9, 11.4), (vx1, y - 0.4, 11.4), (vx0, y - 0.4, 11.4)], etage(k), D=5, ao=0.3))
        with o.si_ouvert(): ajouree(o.plan([(vx0, y + 2.9, 11.4), (vx1, y + 2.9, 11.4), (vx1, y - 0.4, 11.4), (vx0, y - 0.4, 11.4)], etage(k, 0.08), D=5, ao=0.3))       # fouillé : les étages vidés, il reste un paquet ou deux
    ajouree(o.plan([(vx0, vy1, z1 + 0.02), (vx1, vy1, z1 + 0.02), (vx1, vy0, z1 + 0.02), (vx0, vy0, z1 + 0.02)], lambda T: vitre(T, 1, 11, 0.1), D=4, ao=0.0))
    with o.place(4.4, 0, 14.8, ry=14): canette(o, 2)


# ------------------------------------------------------------------------------------------------ caddie renversé
@meuble("t1_caddie_renverse", (1, 1, 1), matiere="metal")
def t1_caddie_renverse(o):
    """Caddie couché sur le flanc, ses courses répandues."""
    fil_ = avec(acier, "#a3a9ab", 5281, "s", 0.5); L0, L1, l0, l1 = 1.6, 14.6, 0.4, 8.2
    def maille(T, px=0.95, py=1.9): fil_(T); k = (np.abs((T.s / px) % 1 - 0.5) * px < 0.12) | (np.abs((T.t / py) % 1 - 0.5) * py < 0.12) | (np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)) < 0.26); T.a = np.where(k, 1.0, 0.0); T.c = mel(T.c, hexa("#7a4f30"), 0.6 * lisse(0.55, 0.75, bruit3(T.P, 0.6, 5282, 3)))
    P = lambda x, haut, larg: (x, larg, 15.4 - haut)                                          # caddie debout (longueur, hauteur, largeur) -> couché, le haut vers nous
    def F(*q): f = ajouree(o.plan(q, maille, D=4.4, double=True, ao=0.3)); f.exact = np.array(q, float)
    a, b, c, d = lambda y: P(L0, 14.6, y), lambda y: P(L1, 13.6, y), lambda y: P(L1 - 1.4, 8.0, y), lambda y: P(L0 + 0.4, 6.6, y); i0, i1 = l0 + 0.6, l1 - 0.6
    F(a(l0), b(l0), c(i0), d(i0)); F(a(l1), b(l1), c(i1), d(i1)); F(d(i1), c(i1), c(i0), d(i0)); F(b(l1), b(l0), c(i0), c(i1))
    for y in (l0 + 0.4, l1 - 0.4): tube(o, P(L0 + 0.6, 6.4, y), P(L0 + 2.0, 1.6, y), 0.34, fil_, 4, 3, cle="pied"); tube(o, P(L0 + 2.0, 1.6, y), P(L1 - 0.6, 1.6, y), 0.34, fil_, 4, 3, cle="longeron"); tube(o, P(L1 - 0.8, 1.6, y), P(L1 - 2.0, 7.8, y), 0.34, fil_, 4, 3, cle="pied2")
    tube(o, P(L0 - 0.4, 14.9, l0), P(L0 - 0.4, 14.9, l1), 0.45, avec(plastique, "#a5382b", 5285, 0.3, 0.4), 6, 4, "ab")
    def flasque(T): caoutchouc(T, "#232527", 5287); T.mettre(T.disque(T.w / 2, T.h_ / 2, T.w * 0.26), "#8d9294", 1, haut=0.15, rond=0.1)
    for x in (L0 + 2.2, L1 - 1.0):
        for y in (l0 + 0.1, l1 - 0.9): o.cylindre(P(x, 0.9, y), (0, 1, 0), [(0.95, 0.8), (0.95, 0)], 6, avec(caoutchouc, "#232527", 5287), cle="roue", haut=flasque, D=4, plein=False)
    with o.place(4.4, 0, 12.6, ry=25): boite_couchee(o, 0)
    with o.place(8.6, 0, 7.4, ry=-14): petit_carton(o, 3.4, 4.4, 1.8, "cereales", "BLÉ", "#c9992c", 5291, "agdhr")
    with o.place(11.6, 0.72, 4.4, ry=50): bouteille(o, "#3a5430", True)
    with o.place(12.8, 0, 13.6, ry=-35): bouteille_plastique(o)
