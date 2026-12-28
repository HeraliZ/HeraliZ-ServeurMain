"""Conteneurs de butin refaits, T1 : salon, cuisine, salle de bain, école, marché (voir conteneurs.py : même repère, mêmes règles)."""
import importlib.util as _iu
import sys as _sys
from pathlib import Path as _Path

if "rue2_conteneurs_4" not in _sys.modules: _d = _iu.spec_from_file_location("rue2_conteneurs_4", _Path(__file__).resolve().parent / "conteneurs_4.py"); _m = _iu.module_from_spec(_d); _sys.modules["rue2_conteneurs_4"] = _m; _d.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_sys.modules["rue2_conteneurs_4"]).items() if not k.startswith("_")})
from bureau import tasse  # noqa: E402


def assombri(p, k):
    """Le même peintre, dans l'ombre."""
    return lambda T: (p(T), setattr(T, "c", T.c * k))


def percer(T, d): T.a = np.minimum(T.a, 1 - T.m(d, 0.1))


def rond_perce(T, cx, cy, r): percer(T, T.disque(cx, cy, r))


def boule(o, r, p, cle, n=6, couche=False):
    """Fruit ou pelote : trois anneaux et un dessus (et un dessous s'il est couché)."""
    with o.piece(cle): o.cylindre((0, 0, 0), (0, 1, 0), [(r * 0.36, r * 2.5), (r * 0.88, r * 1.8), (r * 0.94, r * 0.7), (r * 0.40, 0)] if couche else [(r * 0.44, r * 1.82), (r, r * 1.22), (r * 0.94, r * 0.50), (r * 0.52, 0)], n, p, haut=p, bas=p if couche else None, D=5, plein=False)


def fruits(T, C, r=0.75, g=1, n=40, fond_="#1d1511"):
    """Fruits ronds serrés, vus de dessus."""
    a = np.random.default_rng(g); T.fond(fond_); nx, ny = max(1, int(T.w / (r * 1.7))), max(1, int(T.h_ / (r * 1.7))); P = [((i + 0.5 + a.uniform(-0.25, 0.25)) * T.w / nx, (j + 0.5 + a.uniform(-0.25, 0.25)) * T.h_ / ny) for i in range(nx) for j in range(ny)]; a.shuffle(P)
    for i, (x, y) in enumerate(P):
        q = r * a.uniform(0.85, 1.12); d = np.hypot(T.s - x, T.t - y) - q; T.c *= (1 - 0.5 * np.exp(-np.maximum(d, 0) / 0.18) * (d > 0))[..., None]; T.mettre(d, C[i % len(C)], 1); k = d < 0; T.c = np.where(k[..., None], T.c * (0.72 + 0.42 * np.clip(-d / q, 0, 1) ** 0.6)[..., None], T.c); T.mettre(T.disque(x - q * 0.3, y - q * 0.35, q * 0.16), "#efe2cf", 0.35); T.mettre(T.disque(x + q * 0.1, y, q * 0.13), "#3f4f28", 0.7)


# ------------------------------------------------------------------------------------------------ tiroir renversé
@meuble("t1_tiroir_tombe", (1, 1, 1), matiere="bois")
def t1_tiroir_tombe(o):
    """Tiroir tombé d'un meuble : piles, ficelle, ciseaux, lampe de poche, clés et factures étalés devant."""
    p = fil_bois("#8a5f3c", "#553722", 5401, 0.6); c = avec(bois, "#a98a62", "#7f6242", g=5402, contraste=0.5, use=0.3)
    def vrac(T):
        c(T); T.c *= 0.62; T.ombre_bord(0.35, 0.7); r = np.random.default_rng(8)
        for k in range(26): a, x, y, l = r.uniform(0, 3.1), r.uniform(1, T.w - 1), r.uniform(0.7, T.h_ - 0.7), r.uniform(0.5, 1.5); e, f = math.cos(a) * l, math.sin(a) * l * 0.6; d = T.trait(x - e, y - f, x + e, y + f, r.uniform(0.18, 0.55)); T.c *= (1 - 0.4 * np.exp(-np.maximum(d, 0) / 0.18) * (d > 0))[..., None]; T.mettre(d, ("#d8d2c0", "#a5382b", "#3f6f9a", "#b9bcbe", "#c9992c", "#26282b", "#4a6b46")[k % 7], 1, haut=0.2, rond=0.15)
    with o.place(7.6, 0, 5.0, ry=9, rx=0):
        w, h, q = 4.7, 2.3, 3.2; o.boite((-w, 0, -q), (w, h, q - 0.5), c, "gd", D=3.6, r=(c, {"D": 2})); dedans_boite(o, -w + 0.35, 1.5, -q + 0.35, w - 0.35, h, q - 0.5, assombri(c, 0.7), 2.4, "agdr"); o.plan([(-w + 0.35, 1.5, -q + 0.35), (w - 0.35, 1.5, -q + 0.35), (w - 0.35, 1.5, q - 0.5), (-w + 0.35, 1.5, q - 0.5)], vrac, D=5, ao=0.3); bord_ouvert(o, -w, w, -q, q - 0.5, h, c, 0.35, 3.6)
        o.boite((-w - 0.3, 0, q - 0.5), (w + 0.3, h + 0.35, q + 0.1), None, "", a=(lambda T: (p(T), moulure(T, 0.5, 0.5, T.w - 0.5, T.h_ - 0.5, bombe=0)), {"D": 4.4}), g=(p, {"D": 4}), d=(p, {"D": 4}), h=(p, {"D": 4}), r=(c, {"D": 1.6})); bouton(o, 0, 1.3, q + 0.1, LAITON, 1.3, 0.5, 0.45, "ahb", "poignee_f")
    # étalés au sol, sur deux nappes découpées
    def sol(T):
        vide(T); n = avec(acier, "#a9adb0", 5405, "s", 0.5); r_ = avec(plastique, "#a5382b", 5406, 0.3); decoupe(T, n, np.minimum(T.trait(2.0, 1.2, 4.6, 2.6, 0.34), T.trait(2.0, 2.6, 4.6, 1.2, 0.34))); decoupe(T, r_, np.minimum(np.abs(T.disque(1.2, 0.8, 0.62)), np.abs(T.disque(1.2, 3.0, 0.62))) - 0.17); T.mettre(T.disque(3.3, 1.9, 0.18), "#5d6163", 1)
        decoupe(T, n, np.abs(T.disque(7.4, 1.6, 0.62)) - 0.11); decoupe(T, avec(acier, "#b99a4e", 5407, "s", 0.5), np.minimum(np.minimum(T.disque(8.3, 1.1, 0.42), T.trait(8.3, 1.1, 9.9, 0.8, 0.22)), np.minimum(T.disque(8.2, 2.2, 0.42), T.trait(8.2, 2.2, 9.6, 2.9, 0.22))))
        decoupe(T, uni("#3f6f9a"), T.trait(5.4, 3.6, 8.9, 4.2, 0.24)); decoupe(T, uni("#e2ddcd"), T.trait(8.9, 4.2, 9.2, 4.25, 0.24)); decoupe(T, uni("#c9992c"), T.trait(1.0, 4.4, 4.4, 4.0, 0.24)); decoupe(T, uni("#2a241c"), T.trait(4.4, 4.0, 4.8, 3.95, 0.14))
    ajouree(o.plan([(3.2, 0.14, 9.4), (13.6, 0.14, 9.4), (13.6, 0.14, 14.2), (3.2, 0.14, 14.2)], sol, D=6, ao=0.2)); page(o, 11.6, 0.08, 13.4, 24, 2, w=3.0, h=4.0, D=5); page(o, 4.6, 0.08, 13.4, -14, 0, w=2.8, h=3.6, D=5)
    def pelote(T): T.fond("#b59a68"); T.c *= (0.74 + 0.3 * np.abs(np.sin((T.s * 1.3 + T.t * 2.6) * 3.2)))[..., None]; T.h += 0.2 * np.abs(np.sin((T.s * 1.3 + T.t * 2.6) * 3.2))
    with o.place(13.4, 0, 7.2): boule(o, 1.15, pelote, "pelote")
    def pile(T): T.fond("#26282b"); T.mettre(T.h_ * 0.34 - T.t, "#b5743a", 1); T.b += 0.3
    for x, z, a in ((9.6, 9.6, 30), (11.0, 10.6, -48)):
        with o.place(x, 0, z, ry=a), o.piece("pile"): o.cylindre((-0.85, 0.36, 0), (1, 0, 0), [(0.36, 1.7), (0.36, 0)], 5, pile, haut=avec(uni("#b9bcbe")), D=5, plein=False)
    def lampe_(T): plastique(T, "#8a3a2c", 5409, 0.3); T.mettre(T.t - T.h_ * 0.22, "#26282b", 1); T.mettre(T.rect(T.w * 0.3, T.h_ * 0.4, T.w * 0.7, T.h_ * 0.52), "#1a1b1d", 1)
    with o.place(4.0, 0.62, 9.8, ry=-16): o.cylindre((-1.9, 0, 0), (1, 0, 0), [(0.62, 3.6), (0.42, 2.7), (0.42, 0)], 6, lampe_, haut=lambda T: (T.fond("#c9cdbf"), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.16), "#efe9cf", 1), T.mettre(0.46 - T.disque(T.w / 2, T.h_ / 2, 0), "#26282b", 1)), D=5, plein=False)


# ------------------------------------------------------------------------------------------------ meuble de salle de bain
@ouvrable("t1_meuble_vasque", (1, 1, 1), matiere="bois")
def t1_meuble_vasque(o):
    """Meuble-vasque crème, un battant ouvert sur la tuyauterie et les produits ; savon, brosses à dents."""
    la = lambda T: laque_(T, "#c6bfa9", 5421); x0, x1, z0, z1, H = 2.4, 12.2, 0.5, 8.8, 12.6; n = lambda T: (T.fond("#6d6350"), voile(T, 0.12, 5422), T.crasse(0.4, 5423, 0.7, 0.6, (0.22, 0.2, 0.13)), T.ombre_bord(0.35, 0.9))
    f = (la, {"D": 3.4}); o.boite((x0, 1.0, z0), (x1, H, z1), None, "", g=f, d=f, r=(la, {"D": 1.2})); o.boite((x0 + 0.3, 0, 1.0), (x1 - 0.3, 1.0, z1 - 0.8), avec(uni("#2b2822")), "agd", D=2)
    m = (x0 + x1) / 2
    def face(T): la(T); percer(T, T.rect(0.5, 0.5, T.w / 2 - 0.15, T.h_ - 0.4)); T.mettre(np.abs(T.rect(T.w / 2, 0.3, T.w - 0.3, T.h_ - 0.3)) - 0.06, "#5d5546", 0.8); moulure(T, T.w / 2 + 0.8, 1.2, T.w - 1.1, T.h_ - 1.2, "#5d5546", 0.6)
    ajouree(o.plan([(x0, H, z1), (x1, H, z1), (x1, 1.0, z1), (x0, 1.0, z1)], face, D=4.6)); cavite(o, x0 + 0.4, 1.4, 1.2, m, H - 0.4, z1 - 0.03, n, "rgdb", 2.4, 0.6); bouton(o, m + 0.8, 7.2, z1, LAITON, 0.6, 0.6, 0.5, "agdh")
    with o.place(x0 + 0.1, 0, z1, ry=o.ouv(-58, -86)): o.boite((0, 1.2, 0), (m - x0 - 0.2, H - 0.2, 0.55), la, "gdh", D=3.4, a=(lambda T: (la(T), moulure(T, 0.8, 0.9, T.w - 0.8, T.h_ - 0.9, "#5d5546", 0.6)), {"D": 4.4}), r=(la, {"D": 3})); bouton(o, m - x0 - 0.9, 7.2, 0.55, LAITON, 0.6, 0.6, 0.5, "agdh")
    pv = avec(plastique, "#b9bcb8", 5425, 0.3); tube(o, (5.6, 12.4, 4.4), (5.6, 8.2, 4.4), 0.55, pv, 6, 3.6); tube(o, (5.6, 8.4, 4.4), (5.6, 8.4, 1.3), 0.5, pv, 6, 3.6)
    def prod(T, k): peindre_corps(T, T.rect(0.3, 1.4, 2.1, T.h_, 0.2), "#3f7f9a", 1.2, 1.7); peindre_corps(T, T.rect(0.8, 0.3, 1.6, 1.5, 0.1), "#a5382b", 1.2, 0.8); T.mettre(T.rect(0.45, 2.6, 1.95, 4.2), "#e2ddcd", 0.95); peindre_corps(T, T.rect(2.5, 2.2, 4.1, T.h_, 0.2), "#c9a22c", 3.3, 1.5); T.mettre(T.rect(2.65, 3.2, 3.95, 4.4), "#8a2f26", 0.95)
    with o.si_ferme(), o.place(3.0, 1.45, 8.2): silhouettes(o, "produits_sdb", 4.3, 5.4, prod, ((-0.6, 0),), 6)
    # plan, vasque ovale
    cx, cz, rx, rz = 7.6, 5.0, 3.6, 2.8; em = lambda T: faience(T, "#d6d6cf", 5427, 0.16); mar = lambda T: (T.fond("#a7a196"), T.grain(0.10, 2.2, 5428, 3), T.mettre(0.03 - np.abs(bruit3(T.P, 0.35, 5429, 4) - 0.5), "#6d675c", 0.5), T.crasse(0.12, 5430))
    def plan_(T): mar(T); percer(T, np.hypot((T.s - cx + x0 - 0.6) / rx, (T.t - cz + 0.4) / rz) * 2.8 - 2.72); poussiere(T, 0.15, 5431)
    ajouree(o.boite((x0 - 0.6, H, 0.4), (x1 + 0.6, 13.8, z1 + 0.6), mar, "agdr", D=4, h=(plan_, {"D": 4.4}))["h"])
    A_ = [ovale(cx, y, cz, a, b, 8, 0.5, 0.15) for y, a, b in ((13.85, rx + 0.25, rz + 0.25), (13.85, rx - 0.35, rz - 0.35), (11.9, rx * 0.5, rz * 0.5))]; o.gaine([A_[1], A_[0]], em, D=4.4); o.gaine([A_[1][::-1], A_[2][::-1]], em, D=4)
    def bonde(T): em(T); T.c = mel(T.c, hexa("#8a6a3c"), 0.4); T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.55), "#8f9396", 1); T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.3), "#141516", 1)
    o.bouchon(A_[2], bonde, D=4); r = avec(acier, "#b9bdc0", 5433, "t", 0.6); o.boite((7.1, 13.8, 1.0), (8.1, 15.8, 1.9), r, "agdhr", D=5); o.boite((7.25, 15.1, 1.9), (7.95, 15.7, 4.2), r, "agdhb", D=5)
    def verre_(T): T.fond("#a3b6ba"); T.c *= (0.8 + 0.3 * bruit3(T.P, 1.2, 5435, 2))[..., None]
    with o.place(3.4, 13.8, 2.0): o.cylindre((0, 0, 0), (0, 1, 0), [(0.65, 1.5), (0.55, 0)], 5, verre_, haut=avec(uni("#5f7075")), D=5, plein=False); [o.barre((0, 0.2, 0), (dx, 2.1, dz), 0.22, 0.22, avec(plastique, c, 3, 0.3), "ahrd", D=5) for dx, dz, c in ((0.55, 0.1, "#b5302a"), (-0.5, 0.3, "#2f6a9a"))]
    with o.place(11.6, 13.8, 2.6): savon_liquide(o)
    with o.place(11.4, 13.8, 7.2, ry=-20): o.boite((-1.0, 0, -0.65), (1.0, 0.55, 0.65), avec(plastique, "#c98f9a", 3, 0.3), "agdh", D=5, rond=0.2)


def laque_(T, coul, g):
    T.fond(coul); voile(T, 0.10, g, 0.2); T.grain(0.03, 5, g + 1, 2); T.crasse(0.20, g + 2, 0.5, 0.7, (0.34, 0.27, 0.16)); T.usure("#8a7a5c", 0.6, 0.16, g + 3, 1.4); T.c = mel(T.c, hexa("#6d5a3c"), 0.35 * lisse(2.5, 0.3, T.P[..., 1]) * lisse(0.4, 0.7, bruit3(T.P, 0.8, g + 4, 3))); T.b += 0.08


def savon_liquide(o, coul="#8a5a9a"):
    def c(T): plastique(T, coul, 5437, 0.4); T.mettre(np.abs(T.t - T.h_ * 0.55) - T.h_ * 0.24, "#e2ddcd", 0.95)
    with o.piece("savonl" + coul): o.boite((-0.75, 0, -0.5), (0.75, 2.4, 0.5), c, "agdh", D=5); o.boite((-0.2, 2.4, -0.2), (0.2, 3.0, 0.2), avec(uni("#d6d2c6")), "agd", D=4); o.boite((-0.25, 2.9, -0.25), (0.25, 3.2, 0.9), avec(uni("#d6d2c6")), "agdh", D=4)


# ------------------------------------------------------------------------------------------------ chariot de ménage
@meuble("t1_chariot_menage", (1, 1, 1), matiere="metal")
def t1_chariot_menage(o):
    """Chariot de ménage : flacons, papier, grand sac jaune, seau à presse et balais."""
    g = avec(plastique, "#53595d", 5441, 0.25, 0.6); x0, x1, z0, z1 = 1.0, 10.2, 1.0, 7.4; al = avec(acier, "#9aa0a3", 5442, "t", 0.45)
    pl = lambda T: (g(T), T.ombre_bord(0.2, 0.5), poussiere(T, 0.25, 5443))
    o.boite((x0 - 0.2, 1.2, z0 - 0.2), (15.0, 2.2, z1 + 0.3), g, "agdr", D=3.6, h=(pl, {"D": 3.6}))
    for y in (6.8, 10.8): o.boite((x0, y, z0), (x1, y + 0.8, z1), g, "agdr", D=3.6, h=(pl, {"D": 3.6}), b=(assombri(g, 0.5), {"D": 1.2}), cle="plateau")
    for x in (x0 + 0.1, x1 - 0.7):
        for z in (z0 + 0.1, z1 - 0.7): o.boite((x, 2.2, z), (x + 0.6, 10.8, z + 0.6), al, "agd" if z > 3 else "gd", D=3.4, cle="montant%d" % (z > 3))
    for x in (1.8, 13.8):
        for z in (1.8, 6.4): o.boite((x - 0.3, 0, z - 0.65), (x + 0.3, 1.25, z + 0.65), avec(caoutchouc, "#1f2123"), "agd", D=4, cle="roulette")
    # sac jaune, tendu entre les montants
    def jaune(T): sac_noir(T, 5445, "#b8932c"); T.crasse(0.2, 5446, 0.7, 0.7); T.mettre(T.t - 0.35, "#7a5f1a", 0.7) if T.h_ > 4 else None
    A_ = [ovale(5.6, 6.7, 4.2, 3.9, 2.9, 8, 0.5, 0.5), anneau(5.6, 4.3, 4.2, 3.9, 3.0, 8, 81, 0.05), anneau(5.6, 2.25, 4.2, 3.2, 2.5, 8, 82, 0.05)]; o.gaine(A_, jaune, D=3.6, sauf=(5,))
    # plateau du haut : flacons, éponge, gants ; milieu : papier et serviettes
    def flac(T, k):
        for i, (c, e, h) in enumerate((("#3f6f9a", "#e2ddcd", 3.4), ("#a86a92", "#e2ddcd", 2.8), ("#5c8a4a", "#d9c24a", 3.2))): cx = 1.0 + 1.9 * i + 0.4 * k; peindre_corps(T, T.rect(cx - 0.8, T.h_ - h, cx + 0.8, T.h_, 0.25), c, cx, 1.6); peindre_corps(T, T.rect(cx - 0.35, T.h_ - h - 0.9, cx + 0.35, T.h_ - h + 0.2, 0.1), "#e2ddcd", cx, 0.7); T.mettre(T.rect(cx - 0.72, T.h_ - h * 0.72, cx + 0.72, T.h_ - h * 0.28), e, 0.95)
        q = T.rect(4.4 + 0.4 * k, T.h_ - 4.3, 5.7 + 0.4 * k, T.h_ - 3.8, 0.1); peindre_corps(T, q, "#a5382b", 5.0 + 0.4 * k, 1.2)
    with o.place(1.7, 11.6, 5.6): silhouettes(o, "flacons_menage", 6.4, 4.4, flac, ((-0.4, 0), (-2.4, 1)), 6)
    with o.place(8.6, 11.6, 5.0, ry=20): o.boite((-1.0, 0, -0.7), (1.0, 0.8, 0.7), lambda T: (T.fond("#c9a83a"), T.grain(0.2, 2.4, 5447, 2), T.mettre(T.t - 0.25, "#4a6b46", 1)), "agdh", D=5)
    def rouleau(T): papier(T, "#d6d2c6", 5449, 0.15); T.c *= (0.94 + 0.06 * np.sin(T.t * 9))[..., None]
    def bout_r(T): papier(T, "#d6d2c6", 5449, 0.15); q = T.disque(T.w / 2, T.h_ / 2, 0); T.c *= (0.9 + 0.08 * np.sin(q * 16))[..., None]; T.mettre(q - 0.36, "#6d5a42", 1)
    for x, z in ((6.4, 5.6), (8.2, 5.6), (7.3, 3.8)):
        with o.place(x, 7.6, z), o.piece("rouleau"): o.cylindre((0, 0, 0), (0, 1, 0), [(0.85, 1.7), (0.85, 0)], 6, rouleau, haut=bout_r, D=4.6, plein=False)
    with o.place(1.8, 7.6, 6.4): linge_plie(o, "agdh", 3.4, 2.4, 4.2, ("#c9c5b8", "#7f97a3"), "serviettes", ep=0.8)
    # seau à presse, balai, serpillière
    b = avec(plastique, "#2f5a86", 5451, 0.3, 0.5); S_ = [ovale(12.6, y, 4.4, a, c, 8, 0.5, 0.5) for y, a, c in ((8.2, 2.2, 2.6), (2.25, 1.6, 2.0))]; o.gaine(S_, b, D=4); o.bouchon([(p[0], 7.4, p[2]) for p in S_[0]][::-1], lambda T: (T.fond("#6d6a5a"), T.grain(0.1, 1.5, 5453, 3), T.b.__iadd__(0.5)), D=3)
    o.boite((10.9, 7.9, 2.0), (14.3, 9.6, 4.6), g, "agdhr", D=3.6)
    bo = fil_bois("#3f6f9a", "#2b4f70", 5455, 0.8, 0.3); tube(o, (12.8, 3.4, 5.4), (11.2, 15.9, 1.0), 0.28, bo, 5, 3.4, "b")
    def brosse(T): T.fond("#a5382b"); T.c *= (0.7 + 0.5 * bruit3(P3(T.s * 5, T.t * 0.4, 1), 1, 5457, 2))[..., None]; T.mettre(T.t - 0.5, "#26282b", 1)
    tube(o, (14.4, 3.6, 2.4), (14.6, 12.4, 1.2), 0.26, avec(acier, "#b99a4e", 5458, "s", 0.4), 5, 3.4, "b"); o.boite((13.2, 12.0, 0.9), (15.1, 14.0, 1.9), brosse, "agdhr", D=4.4)


# ------------------------------------------------------------------------------------------------ vestiaire
@ouvrable("t1_vestiaire", (1, 2, 1), matiere="metal")
def t1_vestiaire(o):
    """Vestiaire à deux portes, une entrouverte : veste pendue, chaussures, casquette, photo dans la porte."""
    m = avec(peinture, "#64797c", 5461, 0.5, 0.2); x0, x1, z0, z1, y0, H = 3.3, 13.1, 0.5, 8.8, 1.2, 28.6; c = (x0 + x1) / 2; n = lambda T: (T.fond("#4d5d5f"), voile(T, 0.12, 5462), T.ombre_bord(0.35, 1.0))
    f = (m, {"D": 2.6}); o.boite((x0, y0, z0), (x1, H, z1), None, "", g=f, d=f, r=(m, {"D": 1}), h=(lambda T: (m(T), poussiere(T, 0.35, 5463)), {"D": 3}))
    for x in (x0 + 0.2, x1 - 1.0): o.boite((x, 0, z1 - 1.2), (x + 0.8, y0, z1 - 0.2), avec(uni("#2c3334")), "agd", D=3, cle="pied")
    def ouies(T, x0_, x1_, y): [(T.mettre(T.rect(x0_, y + 0.7 * i, x1_, y + 0.7 * i + 0.3, 0.1), "#1c2425", 1, haut=-0.1), T.mettre(T.rect(x0_, y + 0.7 * i - 0.2, x1_, y + 0.7 * i, 0.05), "#8fa0a2", 0.6)) for i in range(4)]
    def porte_(T, num):
        T.mettre(T.rect(T.w / 2 - 1.3, 4.9, T.w / 2 + 1.3, 6.9, 0.05), "#d9d4c4", 1, haut=0.06, rond=0.05); T.texte(num, T.w / 2, 5.9, 1.45, "#2b2d30"); ouies(T, 1.0, T.w - 1.0, 1.4); ouies(T, 1.0, T.w - 1.0, T.h_ - 4.2)
    def face(T):
        m(T); q = T.w / 2; percer(T, T.rect(q + 0.2, 0.4, T.w - 0.35, T.h_ - 0.4)); T.mettre(np.abs(T.rect(0.35, 0.35, q - 0.05, T.h_ - 0.35)) - 0.07, "#26302f", 0.9, haut=-0.1); T.mettre(T.rect(q / 2 - 1.15, 4.9, q / 2 + 1.45, 6.9, 0.05), "#d9d4c4", 1, haut=0.06, rond=0.05); T.texte("07", q / 2 + 0.15, 5.9, 1.45, "#2b2d30"); ouies(T, 1.3, q - 1.0, 1.4); ouies(T, 1.3, q - 1.0, T.h_ - 4.2)
        for x, y, cc in ((1.5, 9.0, "#a5382b"), (2.9, 10.2, "#c9992c"), (1.7, 11.6, "#3f6f9a")): T.mettre(T.etoile(x, y, 0.8, 0.5, 5, y), cc, 0.9)
        T.mettre(T.rect(q - 1.15, 13.0, q - 0.55, 15.4, 0.15), "#9da2a4", 1, haut=0.16, rond=0.1); T.mettre(T.rect(q - 1.25, 15.8, q - 0.45, 17.0, 0.1), "#a48c4e", 1, haut=0.25, rond=0.15); T.usure("#a9b4b4", 0.6, 0.10, 5465, 1.8)
    ajouree(o.plan([(x0, H, z1), (x1, H, z1), (x1, y0, z1), (x0, y0, z1)], face, D=4.4)); cavite(o, c + 0.15, y0 + 0.3, 1.0, x1 - 0.3, H - 0.3, z1 - 0.03, n, "rgdbh", 2, 0.6)
    o.boite((c + 0.2, 22.4, 1.1), (x1 - 0.35, 22.8, z1 - 0.3), m, "ab", h=(m, {"D": 3}), D=3)
    # veste, casquette, chaussures
    v = avec(tissu, "#7a6446", 5467, 0.03, 0.22, 0.2)
    def veste(T): v(T); T.mettre(np.abs(T.s - T.w * 0.46) - 0.07, "#2b2218", 0.9); [T.mettre(T.disque(T.w * 0.46, y, 0.16), "#b99a4e", 1) for y in (1.6, 3.4, 5.2, 7.0)]; T.mettre(np.abs(T.rect(T.w * 0.56, T.h_ * 0.58, T.w - 0.4, T.h_ * 0.80, 0.1)) - 0.06, "#2b2218", 0.7); T.mettre(T.poly([(T.w * 0.3, 0), (T.w * 0.46, 1.6), (T.w * 0.64, 0)]), "#8a3a2c", 1)
    with o.si_ferme(): o.coussin((c + 0.5, 10.6, 3.0), (x1 - 0.7, 21.6, 6.2), v, 0.9, "agd", D=4, a=veste, sa=v, ao=0.45); o.boite((c + 2.2, 21.4, 4.2), (c + 2.5, 22.4, 4.6), avec(uni("#b9bcbe")), "a", D=4)
    for x, a in ((c + 1.3, 6), (c + 3.1, -8)):
        with o.si_ferme(), o.place(x, y0 + 0.32, 4.8, ry=a): soulier(o, "#26262a", 1, 15, "#1a1714")
    with o.si_ferme(), o.place(c + 2.4, 22.8, 5.0, ry=-20): o.coussin((-1.5, 0, -1.4), (1.5, 1.6, 1.2), avec(tissu, "#a5463a", 5469, 0.03, 0.1, 0.1), 0.6, "agd", D=4.4, ao=0.5); o.boite((-1.2, 0.05, 1.2), (1.2, 0.25, 2.4), avec(tissu, "#5b2a24", 5470, 0.03, 0.1, 0.1), "ah", D=4.4)
    with o.place(x1 - 0.15, 0, z1 + 0.05, ry=o.ouv(62, 86)):
        w = c - x0 - 0.35
        def dehors(T): m(T); porte_(T, "08"); T.mettre(T.rect(0.5, 13.0, 1.1, 15.4, 0.15), "#9da2a4", 1, haut=0.16, rond=0.1); T.mettre(np.abs(T.rect(0.12, 0.12, T.w - 0.12, T.h_ - 0.12)) - 0.06, "#3c4a4c", 0.6)
        def dedans(T): m(T); T.c *= 0.82; T.mettre(np.abs(T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.35)) - 0.10, "#2c3839", 0.7); T.mettre(T.rect(1.0, 6.6, T.w - 1.0, 11.0), "#6d7c83", 1, haut=0.05, rond=0.05); T.mettre(np.abs((T.s + T.t * 0.7) % 3.4 - 1.2) - 0.3 + 9 * (T.rect(1.1, 6.7, T.w - 1.1, 10.9) > 0), "#a5b2b6", 0.6); T.mettre(T.rect(1.2, 12.6, 3.4, 15.4), "#d8cfb4", 1); T.mettre(T.rect(1.4, 12.8, 3.2, 14.6), "#7d9aa3", 1); T.mettre(T.disque(2.3, 13.9, 0.5), "#b98f6d", 1); T.mettre(T.disque(1.4, 12.7, 0.18), "#a5382b", 1)
        o.boite((-w, y0 + 0.3, 0), (0, H - 0.3, 0.5), m, "gh", D=3, a=(dehors, {"D": 4.2}), r=(dedans, {"D": 4}))


# ------------------------------------------------------------------------------------------------ cagettes de marché
def cagette(o, w, h, p, coul, nom, dedans):
    """Caisse de plastique ajourée, remplie ; centre au sol. dedans : peintre du contenu vu de dessus."""
    k_ = avec(plastique, coul, 5481, 0.25, 0.5)
    def paroi(T):
        k_(T); n = max(4, round(T.w / 0.95)); q = np.abs((T.s / T.w * n) % 1 - 0.5) * T.w / n; r = np.abs(T.t - T.h_ * 0.30) < T.h_ * 0.13; r2 = np.abs(T.t - T.h_ * 0.70) < T.h_ * 0.13; T.mettre(np.where((r | r2) & (np.minimum(T.s, T.w - T.s) > 0.5), q - 0.30, 9), "#14120f", 1, haut=-0.2); T.mettre(np.minimum(T.t, T.h_ - T.t) - 0.18, None, haut=0.15, rond=0.1); T.crasse(0.25, 5482, 0.7, 0.8, (0.32, 0.26, 0.16))
        if T.w > 5: T.mettre(T.rect(T.w / 2 - 1.1, 0.25, T.w / 2 + 1.1, T.h_ * 0.42, 0.25), "#14120f", 1, haut=-0.2)
    def haut(T): dedans(T); T.mettre(-T.rect(0.32, 0.32, T.w - 0.32, T.h_ - 0.32), coul, 1, haut=0.3, rond=0.1)
    with o.piece("cagette" + nom): f = (paroi, {"D": 4.6}); o.boite((-w / 2, 0, -p / 2), (w / 2, h, p / 2), None, "", a=f, g=f, d=f, r=(paroi, {"D": 1.8})); o.plan([(-w / 2, h - 0.12, -p / 2), (w / 2, h - 0.12, -p / 2), (w / 2, h - 0.12, p / 2), (-w / 2, h - 0.12, p / 2)], haut, D=4.6)


TOMATE, PATATE = ("#a8352a", "#b5432c", "#9a2d25"), ("#a5885a", "#96794c", "#b0956a")


@meuble("t1_cagettes_marche", (1, 1, 1), matiere="tissu")
def t1_cagettes_marche(o):
    """Cagettes de marché empilées, une renversée : tomates, pommes de terre et salades gâtées."""
    def salades(T):
        T.fond("#2a331c"); r = np.random.default_rng(5)
        for k in range(17): x, y, q = r.uniform(0.6, T.w - 0.6), r.uniform(0.6, T.h_ - 0.6), r.uniform(0.9, 1.3); a = np.arctan2(T.t - y, T.s - x); d = np.hypot(T.s - x, T.t - y) - q - 0.2 * np.sin(a * 7 + k); T.c *= (1 - 0.4 * np.exp(-np.maximum(d, 0) / 0.2) * (d > 0))[..., None]; T.mettre(d, ("#6c8142", "#7d9150", "#8a8a4a")[k % 3], 1, haut=0.4, rond=0.5); T.mettre(np.maximum(d + 0.1, np.abs(np.sin(a * 4 + k)) - 0.12), "#c3cc92", 0.5)
    pdt = lambda T: fruits(T, PATATE, 0.8, 7); tom = lambda T: fruits(T, TOMATE, 0.75, 3); vide_ = lambda T: (T.fond("#1a1713"), T.ombre_bord(0.3, 0.8), T.mettre(np.abs((T.s * 0.8) % 1 - 0.5) - 0.12, "#2b2a28", 0.8))
    with o.place(4.2, 0, 3.6, ry=2): cagette(o, 7.8, 3.9, 6.4, "#3f6a46", "verte", vide_)
    with o.place(4.6, 3.9, 3.7, ry=-5): cagette(o, 7.8, 3.9, 6.4, "#2f5a86", "bleue", tom)
    with o.place(12.0, 0, 3.9, ry=-4): cagette(o, 6.6, 3.7, 6.6, "#33373a", "noire", pdt)
    with o.place(6.2, 2.9, 9.4, ry=14, rx=82): cagette(o, 7.4, 3.8, 5.8, "#33373a", "noire2", salades)
    # tomates répandues
    t = lambda T: (plastique(T, "#a8352a", 5485, 0.5), T.mettre(T.etoile(T.w / 2, T.h_ / 2, 0.42, 0.4, 5, 0.3), "#4a5f2c", 1) if abs(T.n[1]) > 0.8 else None)
    for x, z in ((13.4, 11.2), (11.0, 12.2), (12.6, 14.2), (5.4, 13.6)):
        with o.place(x, 0, z, ry=x * 40): boule(o, 0.8, t, "tomate", 5)
    ajouree(o.plan([(9.6, 0.1, 9.2), (15.2, 0.1, 9.2), (15.2, 0.1, 15.4), (9.6, 0.1, 15.4)], lambda T: flaque(T, "#6d2a1c", 5487, 0.08, 0.40), D=3.6))


# ------------------------------------------------------------------------------------------------ vitrine réfrigérée
@ouvrable("t1_frigo_boissons", (1, 2, 1), matiere="metal")
def t1_frigo_boissons(o):
    """Vitrine à boissons rouge, porte de verre brisée entrebâillée, quelques canettes encore sur les grilles."""
    r = avec(peinture, "#8f2c26", 5501, 0.45, 0.2); x0, x1, z0, z1, H = 3.0, 13.0, 0.5, 9.8, 31.4; n = lambda T: (T.fond("#8f9894"), voile(T, 0.12, 5502), T.crasse(0.35, 5503, 0.6, 0.6, (0.3, 0.25, 0.14)), T.ombre_bord(0.35, 1.2))
    f = (lambda T: (r(T), T.mettre(np.abs(T.t - T.h_ * 0.5) - 1.2, "#d9d4c4", 0.85)), {"D": 2.6}); o.boite((x0, 0.8, z0), (x1, H, z1), None, "", g=f, d=f, r=(r, {"D": 1}), h=(lambda T: (r(T), poussiere(T, 0.35, 5504)), {"D": 2.4})); o.boite((x0 + 0.4, 0, 1.0), (x1 - 0.4, 0.8, z1 - 0.4), avec(uni("#101214")), "agd", D=1.6)
    def face(T):
        r(T); percer(T, T.rect(0.8, 5.4, T.w - 0.8, T.h_ - 3.6)); T.mettre(T.rect(0.5, 0.5, T.w - 0.5, 4.6, 0.2), "#d9d4c4", 1, haut=0.08, rond=0.1); T.texte("BOISSONS", T.w / 2, 1.9, 1.25, "#8f2c26", etire=0.95); T.mettre(T.rect(1.2, 3.1, T.w - 1.2, 3.9, 0.3), "#3f7f9a", 0.95); [T.mettre(T.trait(1.0, T.h_ - 2.6 + 0.55 * i, T.w - 1.0, T.h_ - 2.6 + 0.55 * i, 0.22), "#1a0f0e", 1, haut=-0.1) for i in range(3)]; T.usure("#c9a59a", 0.6, 0.10, 5505, 1.8)
    ajouree(o.plan([(x0, H, z1), (x1, H, z1), (x1, 0.8, z1), (x0, 0.8, z1)], face, D=4.4)); a, b = 4.4, H - 5.4; cavite(o, x0 + 0.7, a, 1.6, x1 - 0.7, b, z1 - 0.03, n, "rgdb", 2, 0.5)
    C = ("#a8322a", "#2f5a8f", "#c9992c", "#5c8a4a", "#d9d4c4")
    def etage(g, reste=1.0):
        def p(T):
            vide(T); q = np.random.default_rng(g)
            for i in range(6):
                if q.random() < 0.42 or (reste < 1 and np.random.default_rng(700 + 7 * g + i).random() > reste): continue
                c = C[int(q.integers(5))]; bt = q.random() < 0.4; h = 3.4 if bt else 2.2; x = 0.75 + 1.4 * i; y = T.h_ - 0.4; peindre_corps(T, T.rect(x - 0.6, y - h * (0.72 if bt else 1), x + 0.6, y, 0.15), c, x, 1.2, 0.25); T.mettre(T.rect(x - 0.55, y - h * 0.55, x + 0.55, y - h * 0.26), "#e6e0cf", 0.9)
                if bt: peindre_corps(T, T.rect(x - 0.26, y - h, x + 0.26, y - h * 0.68, 0.08), c, x, 0.5); peindre_corps(T, T.rect(x - 0.3, y - h - 0.3, x + 0.3, y - h + 0.1, 0.05), "#e2ddcd", x, 0.6)
            k = (T.t > T.h_ - 0.4) & ((np.abs((T.s / 0.7) % 1 - 0.5) < 0.2) | (np.abs(T.t - T.h_ + 0.25) < 0.14)); T.c = np.where(k[..., None], hexa("#b3b8b8"), T.c); T.a = np.where(k, 1.0, T.a)
        return p
    for k in range(5):
        y = a + 0.3 + 4.3 * k
        with o.si_ferme(): ajouree(o.plan([(x0 + 0.75, y + 3.8, 7.2), (x1 - 0.75, y + 3.8, 7.2), (x1 - 0.75, y - 0.4, 7.2), (x0 + 0.75, y - 0.4, 7.2)], etage(20 + k), D=5, ao=0.3))
        with o.si_ouvert(): ajouree(o.plan([(x0 + 0.75, y + 3.8, 7.2), (x1 - 0.75, y + 3.8, 7.2), (x1 - 0.75, y - 0.4, 7.2), (x0 + 0.75, y - 0.4, 7.2)], etage(20 + k, 0.1), D=5, ao=0.3))        # fouillée : grilles vidées
    with o.place(x0 + 0.3, 0, z1 + 0.1, ry=o.ouv(-26, -74)):
        w, y0, y1 = x1 - x0 - 0.6, a - 0.4, b + 0.4; g = avec(plastique, "#26282b", 5507, 0.3)
        def cadre(T): vitre(T, 2, 13, 0.7); L = Copie(T); g(L); d = T.rect(0.75, 0.75, T.w - 0.75, T.h_ - 0.75) > 0; T.c = np.where(d[..., None], L.c, T.c); T.a = np.where(d, 1.0, T.a)
        ajouree(o.plan([(0, y1, 0.4), (w, y1, 0.4), (w, y0, 0.4), (0, y0, 0.4)], cadre, D=4, double=True, ao=0.2)); o.boite((w - 0.7, 12.0, 0.4), (w - 0.2, 19.0, 1.1), avec(acier, "#b3b8b8", 5509, "t", 0.5), "agdh", D=4)
        for x in (0, w - 0.02): o.boite((x, y0, 0), (x + 0.02, y1, 0.4), g, "d" if x else "g", D=3)
    with o.place(9.6, 0, 11.6, ry=24): canette(o, 0)


# ------------------------------------------------------------------------------------------------ sacs de courses
def sac_courses(o, w, h, p, coul, nom, g, motif=None, anses=True):
    """Sac de courses debout, plein, bouche ouverte ; centre au sol."""
    def m(T):
        plastique(T, coul, 5520 + g, 0.3); q = bruit3(T.P, (0.5, 0.25, 0.5), 5530 + g, 3); T.h += 0.22 * q; T.c *= (0.90 + 0.18 * q)[..., None]; T.crasse(0.14, 5540 + g, 0.5, 0.7)
        if motif and T.w > w * 0.55 and T.n[2] > 0.7: motif(T)
    with o.piece("sacc" + nom):
        A_ = [ovale(0, y, 0, w / 2 * a, p / 2 * b, 8, 0.5, 0.7) for y, a, b in (((h, 1.0, 0.92), (h * 0.45, 1.06, 1.1), (0.02, 0.86, 0.86)) if anses else ((h, 1.0, 0.95), (0.02, 0.92, 0.95)))]; o.gaine(A_, m, D=4, sauf=(5,)); o.bouchon([(q[0] * 0.96, h * 0.90, q[2] * 0.96) for q in A_[0]][::-1], lambda T: (T.fond("#2b2822"), T.ombre_bord(0.3, 0.8)), D=2.4)
        if anses:
            def an(T): vide(T); decoupe(T, avec(plastique, coul, 5520 + g, 0.3), ligne_souple(T, [(0.3, T.h_), (0.6, T.h_ * 0.35), (T.w / 2, 0.3), (T.w - 0.6, T.h_ * 0.35), (T.w - 0.3, T.h_)]) - 0.28)
            for z, s in ((p * 0.44, 12), (-p * 0.44, -14)): ajouree(o.plan([(-w * 0.26, h + 2.0, z + s * 0.03), (w * 0.26, h + 2.0, z + s * 0.03), (w * 0.26, h - 0.05, z), (-w * 0.26, h - 0.05, z)], an, "anse", 5, double=True, ao=0.2))


def pain(o):
    """Baguette."""
    def p(T): T.fond("#b07a3c"); T.c *= (0.8 + 0.35 * bruit3(T.P, 0.8, 5551, 3))[..., None]; u = T.t if T.h_ > T.w else T.s; v = T.s if T.h_ > T.w else T.t; T.mettre(np.abs(((u + v * 0.8) / 1.7) % 1 - 0.5) * 1.7 - 0.24, "#dcbf8c", 0.9)
    with o.piece("pain"): o.cylindre((0, 0, 0), (0, 1, 0), [(0.35, 7.6), (0.72, 6.8), (0.72, 0)], 6, p, haut=p, D=4.6, plein=False)


@meuble("t1_sacs_courses", (1, 1, 1), matiere="tissu")
def t1_sacs_courses(o):
    """Sacs de courses abandonnés, un renversé : conserves, pommes et bouteille ont roulé."""
    def feuille_(T): T.mettre(T.disque(T.w / 2, T.h_ * 0.46, 1.5), "#4a7a3f", 0.95); T.mettre(T.poly([(T.w / 2 - 0.9, T.h_ * 0.46 + 0.8), (T.w / 2 - 0.5, T.h_ * 0.46 - 0.6), (T.w / 2 + 0.9, T.h_ * 0.46 - 0.9), (T.w / 2 + 0.5, T.h_ * 0.46 + 0.5)]), "#e2ddcd", 1)
    with o.place(4.0, 0, 3.6, ry=8): sac_courses(o, 6.2, 5.8, 4.8, "#d2cfc4", "blanc", 1, feuille_)
    with o.place(3.0, 2.2, 3.0, rz=8, rx=-4): pain(o)
    with o.place(5.4, 3.0, 2.6, rz=-9): o.boite((-0.9, 0, -0.7), (0.9, 5.2, 0.7), None, "", a=(brique_lait, {"D": 5}), g=(brique_lait, {"D": 4}), d=(brique_lait, {"D": 4}), h=(avec(uni("#c9c5b6")), {"D": 4}))
    def kraft_(T): T.mettre(np.abs(T.t - T.h_ * 0.62) - 0.7, "#8a2f26", 0.8)
    with o.place(11.4, 0, 3.8, ry=-10): sac_courses(o, 5.4, 5.0, 4.2, "#a98357", "kraft", 2, kraft_, False)
    with o.place(10.2, 3.0, 4.6, ry=-6, rz=6): petit_carton(o, 2.8, 4.0, 1.2, "riz", "RIZ", "#b5562c", 5561, "agdhr")
    # sac couché, bouche vers nous
    with o.place(5.6, 2.0, 10.0, rx=96, ry=-30, sol=0): sac_courses(o, 5.0, 4.6, 3.8, "#c9b98a", "beige", 3, None, True)
    with o.place(9.8, 0, 12.0, ry=30): boite_couchee(o, 0)
    with o.place(11.8, 0, 9.6, ry=-24): boite_seule(o, "", 2)
    with o.place(13.0, 0, 13.6, ry=70): bouteille_plastique(o, "#a5382b", "#c9992c")
    pm = lambda T: (plastique(T, "#9a3a2a", 5565, 0.4), setattr(T, "c", mel(T.c, hexa("#c9a04a"), 0.7 * lisse(0.5, 0.7, bruit3(T.P, 1.0, 5566, 2)))))
    with o.place(8.0, 0, 14.4): boule(o, 0.75, pm, "pomme_r", 5)


def brique_lait(T): T.fond("#d9d5c6"); T.mettre(np.abs(T.t - T.h_ * 0.45) - T.h_ * 0.2, "#3f7fae", 0.95); T.mettre(np.abs(T.t - T.h_ * 0.45) - 0.2, "#e9e5d8", 0.9)


# ------------------------------------------------------------------------------------------------ cartable
def crayons(T, n=4, g=3):
    """Crayons, règle et gomme éparpillés, découpés."""
    vide(T); r = np.random.default_rng(g); C = ("#c9992c", "#3f6f9a", "#a5382b", "#4a7a3f", "#26282b")
    for k in range(n):
        x, y, a, l = r.uniform(1.6, T.w - 1.6), r.uniform(0.8, T.h_ - 0.8), r.uniform(-0.6, 0.6), 1.5; e, f = math.cos(a), math.sin(a); decoupe(T, uni(C[k % 5]), T.trait(x - e * l, y - f * l, x + e * l * 0.8, y + f * l * 0.8, 0.26)); decoupe(T, uni("#d9bf8c"), T.trait(x + e * l * 0.8, y + f * l * 0.8, x + e * l, y + f * l, 0.20)); decoupe(T, uni("#2a241c"), T.trait(x + e * l, y + f * l, x + e * l * 1.1, y + f * l * 1.1, 0.12))


def cahier(o, coul, g=0, w=3.4, h=4.6):
    """Cahier à couverture unie, étiquette."""
    def c(T): plastique(T, coul, 5571, 0.15); T.mettre(T.rect(T.w * 0.42, 0.7, T.w - 0.4, 1.9, 0.05), "#e6e0cf", 1); lignes(T, T.w * 0.46, 0.9, T.w - 0.6, 1.8, 0.4, "#4a4e58", 0.8, g, 0.12, 0); T.mettre(T.s - 0.35, "#1d1f22", 0.5); T.ombre_bord(0.1, 0.3)
    with o.piece("cahier" + coul): o.boite((-w / 2, 0, -h / 2), (w / 2, 0.28, h / 2), avec(papier, "#d6d0bd"), "agd", D=4, h=(c, {"D": 5.4}))


@meuble("t1_cartable", (1, 1, 1), matiere="tissu")
def t1_cartable(o):
    """Cartable d'écolier bleu et orange, trousse, cahiers et crayons éparpillés."""
    b, r = avec(tissu, "#34597f", 5581, 0.03, 0.08, 0.3), avec(tissu, "#b5622b", 5582, 0.03, 0.08, 0.3)
    def rabat(T): r(T); T.couture([(0.3, 0), (0.3, T.h_ - 0.3), (T.w - 0.3, T.h_ - 0.3), (T.w - 0.3, 0)], "#efd9b4"); T.mettre(T.rect(0.3, T.h_ - 1.5, T.w - 0.3, T.h_ - 0.9, 0.1), "#d9dccb", 0.95) if T.h_ > 2 else None
    def poche(T): b(T); T.mettre(np.abs(T.t - 1.0) - 0.20, "#17181b", 1, haut=-0.05); T.mettre(np.abs(T.t - 1.0) - 0.06, "#b9b4a6", 0.9); T.mettre(np.abs(T.t - T.h_ * 0.62) - 0.3, "#d9dccb", 0.95); T.ombre_bord(0.15, 0.3)
    with o.place(5.2, 0, 2.7, ry=6, rx=-5):
        o.coussin((-3.0, 0, -1.5), (3.0, 6.3, 1.4), b, 0.5, "agdr", D=4, h=r, sa=r); o.plan([(-3.05, 5.9, 1.48), (3.05, 5.9, 1.48), (3.0, 3.1, 1.62), (-3.0, 3.1, 1.62)], rabat, D=5); o.coussin((-2.6, 0.2, 1.4), (2.6, 3.0, 2.3), b, 0.35, "agd", D=4.4, a=poche)
        for x in (-1.7, 1.7): o.boite((x - 0.35, 2.4, 1.6), (x + 0.35, 4.3, 2.45), avec(uni("#26282b")), "agdh", D=4.4, a=(lambda T: (T.fond("#26282b"), T.mettre(np.abs(T.rect(0.06, 0.9, T.w - 0.06, 1.7, 0.05)) - 0.12, "#b9bcbe", 1)), {"D": 6}), cle="boucle")
        def anse(T): vide(T); decoupe(T, uni("#26282b"), ligne_souple(T, [(0.3, T.h_), (0.6, 0.35), (T.w - 0.6, 0.35), (T.w - 0.3, T.h_)]) - 0.28)
        ajouree(o.plan([(-1.3, 7.5, 0), (1.3, 7.5, 0), (1.3, 6.2, 0), (-1.3, 6.2, 0)], anse, D=6, double=True, ao=0.2))
    tr = avec(tissu, "#6b2a30", 5585, 0.03, 0.06, 0.2)
    with o.place(11.4, 0, 3.4, ry=-14): o.coussin((-2.2, 0, -0.9), (2.2, 1.5, 0.9), tr, 0.45, "agd", D=5, h=lambda T: (tr(T), glissiere(T, 0.3, T.w - 0.3, T.h_ / 2)))
    with o.place(5.0, 0, 6.6, ry=14): cahier(o, "#8a2f2a", 1, 3.0, 3.6)
    with o.place(8.4, 0, 6.6, ry=-24): cahier(o, "#2f5a86", 2, 3.0, 3.6)
    ajouree(o.plan([(9.6, 0.14, 5.2), (14.4, 0.14, 5.2), (14.4, 0.14, 8.6), (9.6, 0.14, 8.6)], lambda T: crayons(T, 5), D=6.4, ao=0.2))


# ------------------------------------------------------------------------------------------------ grand cabas
@meuble("t1_grand_cabas", (1, 1, 1), matiere="tissu")
def t1_grand_cabas(o):
    """Grand cabas tressé bleu plein de linge, anses rabattues, une manche qui pend."""
    def t(T): plastique(T, "#2f558a", 5591, 0.35); T.trame(0.06, 0.35); q = bruit3(T.P, (0.4, 0.3, 0.4), 5592, 3); T.h += 0.8 * q; T.c *= (0.8 + 0.36 * q)[..., None]; T.crasse(0.2, 5593, 0.7, 0.7); T.mettre(np.abs(T.t - 0.4) - 0.24, "#c9a22c", 0.85) if T.h_ > 3 else None
    A_ = [ovale(8, y, 3.8, a, b, 8, 0.5, 0.75) for y, a, b in ((7.0, 4.3, 3.0), (3.2, 4.4, 3.2), (0.02, 3.8, 2.7))]; o.gaine(A_, t, D=4, sauf=(5,))
    lv = lambda T: linge_vrac(T, 5595, ("#d2cdbd", "#7a3a32", "#5f7f9a", "#a8772f")); o.bouchon([(p[0] * 0.98 + 0.16, 6.6, p[2] * 0.98 + 0.08) for p in A_[0]][::-1], lv, D=3.6)
    chiffon(o, 6.6, 6.4, 3.6, 5.6, 4.8, 2.6, "#c9c0a6", 41, 10, carreaux("#7a3a32")); chiffon(o, 10.0, 6.3, 3.4, 4.6, 4.4, 2.0, "#5a6f86", 42, 40)
    bande(o, [(10.4, 7.6, 5.4), (10.4, 7.5, 6.85), (10.6, 3.6, 7.2)], 1.8, avec(tissu, "#5a6f86", 5597, 0.03, 0.12, 0), 4.4)
    def anse(T): vide(T); decoupe(T, avec(plastique, "#26466f", 5598, 0.3), ligne_souple(T, [(0.4, T.h_), (0.9, 1.4), (T.w / 2, 0.4), (T.w - 0.9, 1.4), (T.w - 0.4, T.h_)]) - 0.32)
    ajouree(o.plan([(5.8, 9.9, 5.4), (10.2, 9.9, 5.4), (10.2, 5.6, 7.1), (5.8, 5.6, 7.1)], anse, "anse", 4.6, double=True, ao=0.2)); ajouree(o.plan([(5.8, 9.8, 1.4), (10.2, 9.8, 1.4), (10.2, 6.2, 0.7), (5.8, 6.2, 0.7)], anse, "anse2", 4.6, double=True, ao=0.2))


# ------------------------------------------------------------------------------------------------ fauteuil et canapé
MOUSSE = "#c9a85a"


def dechire(T, pts, g=1, coul=MOUSSE):
    """Accroc dans un coussin : bords effilochés, mousse jaune dessous."""
    d = T.poly(pts) + 0.5 * (bruit3(T.P, 1.6, 5600 + g, 3) - 0.5); T.c *= (1 - 0.45 * np.exp(-np.maximum(d, 0) / 0.25) * (d > 0))[..., None]; k = d < 0; L = Copie(T); L.fond(coul); L.grain(0.28, 2.6, 5610 + g, 3); L.ombre_bord(0, 0); T.c = np.where(k[..., None], L.c * (0.72 + 0.4 * lisse(0, -0.7, d))[..., None], T.c); T.h = np.where(k, T.h - 0.5 + 0.4 * bruit3(T.P, 2, 5620 + g, 2), T.h); T.mettre(np.abs(d) - 0.07, "#e2d9c0", 0.55)


@meuble("t1_fauteuil", (1, 1, 1), matiere="tissu")
def t1_fauteuil(o):
    """Vieux fauteuil vert à fleurs passées, accoudoirs de bois, assise crevée."""
    def t(T):
        tissu(T, "#6b6d42", 5631, 0.022, 0.08, 0.2); T.mettre(np.abs((T.s / 1.9) % 1 - 0.5) * 1.9 - 0.34, "#565a38", 0.6); r = np.random.default_rng(6)
        for k in range(int(T.w * T.h_ / 9) + 1): T.mettre(T.etoile(r.uniform(0, T.w), r.uniform(0, T.h_), 0.55, 0.55, 5, k), ("#a89a62", "#8f6a4a")[k % 2], 0.55)
        T.crasse(0.22, 5633, 0.5, 0.6, (0.28, 0.24, 0.14)); T.ombre_bord(0.14, 0.4)
    p = fil_bois("#7a5232", "#4a301c", 5635, 0.8); x0, x1 = 1.8, 14.2; b = 2.4
    o.boite((x0 + b, 1.6, 1.4), (x1 - b, 5.2, 12.2), t, "ab", D=3.6, b=(avec(uni("#241f16")), {"D": 1})); o.boite((x0 + 0.2, 1.6, 0.8), (x1 - 0.2, 13.4, 1.0), t, "r", D=1.4)
    for s, x in ((0, x0), (1, x1 - b)): o.coussin((x, 1.6, 0.8), (x + b, 8.6, 12.6), t, 0.6, "agd", D=3.8, cle="acc%d" % s, ao=0.6); o.boite((x - 0.15, 8.6, 2.4), (x + b + 0.15, 9.5, 13.0), p, "agdh", D=4, cle="accoudoir")
    o.coussin((x0 + b - 0.4, 4.4, 0.9), (x1 - b + 0.4, 14.3, 4.0), t, 1.0, "agdr", D=3.8, ao=0.4)
    def ass(T): t(T); dechire(T, [(T.w * 0.34, T.h_ * 0.30), (T.w * 0.62, T.h_ * 0.24), (T.w * 0.72, T.h_ * 0.56), (T.w * 0.44, T.h_ * 0.68)], 1)
    with o.place(8, 5.1, 3.4, rx=3, ry=1): o.coussin((-3.75, 0, 0), (3.75, 2.9, 9.4), t, 0.8, "agd", D=4, h=ass)
    def dos(T): t(T); dechire(T, [(T.w * 0.62, 0.5), (T.w * 0.86, 0.4), (T.w * 0.80, 2.4), (T.w * 0.66, 1.9)], 2)
    with o.place(8, 7.6, 4.2, rx=-10, rz=2): o.coussin((-3.5, 0, -0.6), (3.5, 5.6, 1.5), t, 0.7, "agd", D=4, a=dos)
    for x in (x0 + 0.4, x1 - 1.5): o.boite((x, 0, 10.8), (x + 1.1, 1.6, 11.9), p, "agd", D=3.6, cle="pied"); o.boite((x, 0, 1.2), (x + 1.1, 1.6, 2.2), p, "gd", D=2.4, cle="piedr")


@meuble("t1_canape", (2, 1, 1), matiere="tissu")
def t1_canape(o):
    """Canapé rayé éventré, un coussin arraché, un ressort et la mousse à l'air, plaid sur l'accoudoir."""
    def t(T): tissu(T, "#6d5338", 5651, 0.022, 0.08, 0.2); q = (T.s if T.h_ < 9 or T.w > 9 else T.s) / 3.2; T.mettre(np.abs(q % 1 - 0.5) * 3.2 - 0.62, "#8f7a56", 0.65); T.mettre(np.abs(q % 1 - 0.5) * 3.2 - 0.14, "#54262a", 0.7); T.mettre(np.abs((q + 0.5) % 1 - 0.5) * 3.2 - 0.22, "#46331f", 0.6); T.crasse(0.24, 5653, 0.5, 0.6, (0.24, 0.2, 0.13)); T.ombre_bord(0.14, 0.4)
    p = fil_bois("#5b3d26", "#33210f", 5655, 0.7); x0, x1, b = 2.6, 29.4, 3.0
    o.boite((x0 + b - 0.2, 1.4, 1.2), (x1 - b + 0.2, 4.8, 12.8), t, "a", D=3.4); o.boite((x0 + 0.2, 1.4, 0.5), (x1 - 0.2, 12.2, 0.6), t, "r", D=1.2)
    for s, x in ((0, x0), (1, x1 - b)): o.coussin((x, 1.4, 0.5), (x + b, 9.6, 13.4), t, 0.8, "agd", D=3.6, cle="acc%d" % s, ao=0.6)
    def dossier(T): t(T); dechire(T, [(T.w * 0.10, T.h_ * 0.2), (T.w * 0.24, T.h_ * 0.12), (T.w * 0.26, T.h_ * 0.5), (T.w * 0.14, T.h_ * 0.6)], 3) if T.h_ > 3 else None
    o.coussin((x0 + b - 0.4, 4.0, 0.6), (x1 - b + 0.4, 13.0, 3.8), t, 0.9, "ar", D=3.4, ao=0.4, a=dossier, sa=t); l = (x1 - x0 - 2 * b) / 2
    # fond de l'assise de droite, coussin parti : sangles, ressort
    def sangles(T): T.fond("#2b241a"); T.grain(0.2, 2, 5657, 3); [T.mettre(np.abs((q / 2.2) % 1 - 0.5) * 2.2 - 0.55, "#8a7a58", 1, haut=0.1, rond=0.1) for q in (T.s, T.t)]; T.ombre_bord(0.35, 1.2)
    o.plan([(x0 + b + l, 4.8, 3.6), (x1 - b, 4.8, 3.6), (x1 - b, 4.8, 12.8), (x0 + b + l, 4.8, 12.8)], sangles, D=3.6, ao=0.5)
    def ressort(T): vide(T); y = T.t / T.h_ * 5; decoupe(T, avec(acier, "#8d8a80", 5659, "s", 0.4), np.abs(T.s - T.w / 2 - T.w * 0.36 * np.sin(y * 2 * math.pi)) - 0.17)
    for a in (0, 90):
        with o.place(x0 + b + l * 1.42, 4.8, 9.6, ry=a + 20): ajouree(o.plan([(-0.8, 2.6, 0), (0.8, 2.6, 0), (0.8, 0, 0), (-0.8, 0, 0)], ressort, "ressort", 6, double=True, ao=0.2))
    def ass(T): t(T); dechire(T, [(T.w * 0.5, T.h_ * 0.28), (T.w * 0.82, T.h_ * 0.34), (T.w * 0.74, T.h_ * 0.7), (T.w * 0.52, T.h_ * 0.58)], 5)
    with o.place(x0 + b, 4.7, 3.4, rx=2): o.coussin((0.06, 0, 0), (l - 0.06, 2.8, 9.8), t, 0.8, "agd", D=3.8, h=ass)
    with o.place(x0 + b + l * 1.50, 5.0, 6.7, rx=-74, ry=-4, rz=5): o.boite((-l / 2 + 0.6, 0, 0), (l / 2 - 0.6, 2.4, 8.0), t, "gdab", D=3.8, rond=0.5, b=(t, {"D": 3.8}))
    for x in (x0 + 0.5, x1 - 1.7): o.boite((x, 0, 11.4), (x + 1.2, 1.4, 12.6), p, "agd", D=3.6, cle="pied")
    e = 0.13; P_ = [(x0 - e, 4.0), (x0 - e, 9.0), (x0 + 0.8, 9.6 + e), (x0 + b - 0.8, 9.6 + e), (x0 + b + e, 8.6), (x0 + b + e, 7.7)]
    for a, c in zip(P_[:-1], P_[1:]): o.plan([(c[0], c[1], 5.0), (c[0], c[1], 11.4), (a[0], a[1], 11.4), (a[0], a[1], 5.0)], plaid_vert, D=4)


def plaid_vert(T): tissu(T, "#46604f", 5661, 0.02, 0.08, 0.05); [(T.mettre(np.abs((q / 2.4) % 1 - 0.5) * 2.4 - 0.4, "#2b3a32", 0.5), T.mettre(np.abs((q / 2.4 + 0.5) % 1 - 0.5) * 2.4 - 0.1, "#c9b98a", 0.6)) for q in (T.s, T.t)]


# ------------------------------------------------------------------------------------------------ lave-linge
@ouvrable("t1_lave_linge", (1, 1, 1), matiere="metal")
def t1_lave_linge(o):
    """Lave-linge au hublot grand ouvert, un jean à moitié sorti ; baril de lessive dessus."""
    em = lambda T: (tole(T, "#cfccc0", 5671, 0.4, "#8a7a5c", 0.18, 0.25), setattr(T, "c", mel(T.c, hexa("#7a5a3c"), 0.6 * lisse(3.0, 0.2, T.P[..., 1]) * lisse(0.45, 0.62, bruit3(T.P, 0.9, 5672, 4))))); x0, x1, z0, z1, H = 2.4, 13.8, 0.6, 9.8, 13.4; cx, cy, R = 8.1, 6.2, 3.1
    f = (em, {"D": 3.4}); o.boite((x0, 0.4, z0), (x1, H, z1), None, "", g=f, d=f, r=(em, {"D": 1.2}), h=(lambda T: (em(T), poussiere(T, 0.22, 5673)), {"D": 3.4})); o.boite((x0 + 0.4, 0, 1), (x1 - 0.4, 0.4, z1 - 0.4), avec(uni("#17181a")), "a", D=2)
    def face(T):
        em(T); px, py = cx - x0, H - cy; q = T.disque(px, py, 0); rond_perce(T, px, py, R); T.mettre(np.abs(q - R - 0.45) - 0.45, "#a5a8a6", 1, haut=0.18, rond=0.2, brillant=0.4); T.mettre(np.abs(T.t - 2.9) - 0.06, "#5d5c55", 0.8); T.mettre(T.rect(0.5, 0.6, 4.2, 2.4, 0.1), "#bdbab0", 1, haut=0.06, rond=0.06); T.mettre(np.abs(T.rect(0.5, 0.6, 4.2, 2.4, 0.1)) - 0.06, "#5d5c55", 0.7); T.mettre(T.rect(1.6, 1.9, 3.1, 2.2, 0.1), "#4a4a45", 1)
        cadran(T, T.w - 2.0, 1.5, 0.95, 0.5, "#d9d6c9"); [T.mettre(T.rect(5.2 + 0.95 * i, 1.2, 5.85 + 0.95 * i, 1.85, 0.08), "#e2dfd2", 1, haut=0.12, rond=0.08) for i in range(3)]; T.mettre(T.disque(5.5, 0.8, 0.16), "#a5382b", 1); T.mettre(T.rect(T.w - 3.6, T.h_ - 1.6, T.w - 0.8, T.h_ - 0.5, 0.1), "#b3b0a5", 1, haut=-0.05); T.mettre(np.abs(T.rect(T.w - 3.6, T.h_ - 1.6, T.w - 0.8, T.h_ - 0.5, 0.1)) - 0.06, "#5d5c55", 0.7)
    ajouree(o.plan([(x0, H, z1), (x1, H, z1), (x1, 0.4, z1), (x0, 0.4, z1)], face, D=4.6))
    inox = lambda T: (acier(T, "#8f9496", 5675, "s", 0.4), T.mettre(np.maximum(np.abs((T.s * 1.1) % 1 - 0.5), np.abs((T.t * 1.1) % 1 - 0.5)) - 0.12, "#2b2d2e", 0.9), T.ombre_bord(0.3, 0.8))
    V = lambda r, z: [(cx + r * math.cos(2 * math.pi * (k + 0.5) / 8), cy + r * math.sin(2 * math.pi * (k + 0.5) / 8), z) for k in range(8)]; o.gaine([V(R * 1.04, z1 - 0.02)[::-1], V(R * 1.04, 5.4)[::-1]], inox, D=2.4, ao=0.6); o.bouchon(V(R * 1.04, 5.4)[::-1], assombri(inox, 0.55), D=2.2, ao=0.6)
    # hublot ouvert vers la gauche
    with o.place(cx - R - 0.5, cy, z1 + 0.25, ry=-118):
        def verre_(T): T.fond("#9fa3a2"); q = T.disque(T.w / 2, T.h_ / 2, 0); T.mettre(q - 2.4, "#5d6d72", 1, haut=0.35, rond=0.8); T.mettre(np.abs((T.s + T.t * 0.8) % 5 - 2.2) - 0.35 + 9 * (q > 2.2), "#a9babe", 0.5); T.mettre(np.abs(q - 2.45) - 0.12, "#4a4d4e", 0.9)
        o.cylindre((R + 0.6, 0, 0), (0, 0, 1), [(R + 0.45, 0.8), (R + 0.45, 0)], 8, avec(acier, "#b3b7b6", 5677, "s", 0.5), haut=lambda T: (verre_(T), setattr(T, "c", T.c * 1.04)), bas=verre_, D=4, plein=False, avant=(0, 1, 0), dep=math.pi / 8)
    je = avec(tissu, "#3a4f6e", 5679, 0.04, 0.16, 0.3)
    def jean(T): je(T); T.mettre(np.abs(T.s - T.w / 2) - 0.06, "#c99a4a", 0.6); T.ombre_bord(0.2, 0.3)
    for x, dx, y in ((7.0, -0.5, 0.15), (9.4, 0.6, 1.4)):
      with o.si_ferme(): bande(o, [(x + 0.4, 4.7, 8.4), (x + 0.2, 4.2, z1 + 0.35), (x + dx * 0.6, y + 1.4, z1 + 1.1), (x + dx * 1.4, y, z1 + (2.6 if y < 1 else 1.2))], 2.2, jean, 4.4)
    with o.si_ferme(): chiffon(o, 8.2, 3.2, 8.2, 5.0, 4.0, 1.9, "#8a7f6a", 51, 0)
    def baril(T): T.fond("#2f6a9a"); T.mettre(np.abs(T.t - T.h_ * 0.52) - T.h_ * 0.24, "#e2ddcd", 0.95); T.mettre(T.etoile(T.w / 2, T.h_ * 0.52, 0.7, 0.5, 7, 0), "#c9a22c", 1) if T.w > 1.4 else None; T.crasse(0.15, 5681)
    def bourrelet(T): T.fond("#6d6a62"); T.grain(0.1, 3, 5683)
    tube(o, (14.3, 1.6, 3.6), (14.3, 10.4, 2.2), 0.42, bourrelet, 5, 3, "a"); ajouree(o.plan([(8.6, 0.08, 11.4), (15.4, 0.08, 11.4), (15.4, 0.08, 15.8), (8.6, 0.08, 15.8)], lambda T: flaque(T, "#5f6a6b", 5685, 0.10, 0.62), D=3))


# ------------------------------------------------------------------------------------------------ bureau d'écolier
@ouvrable("t1_bureau_ecolier", (1, 1, 1), matiere="bois")
def t1_bureau_ecolier(o):
    """Bureau d'enfant : lampe verte, pot à crayons, atlas ouvert, tiroir tiré, cartable de cuir au pied."""
    p = fil_bois("#a5703f", "#7a4c26", 5701, 0.6); x0, x1, z0, z1, H = 1.0, 15.0, 0.5, 9.4, 12.6
    def plateau(T): stratifie(T, "#b99a6a", "#96764a", 5703); T.ombre_bord(0.12, 0.4); poussiere(T, 0.18, 5704); T.mettre(np.minimum(T.trait(9.0, 6.4, 10.8, 7.2), np.minimum(T.trait(9.6, 7.4, 10.2, 6.0), np.abs(T.disque(12.0, 6.9, 0.5)))) - 0.07, "#4a3420", 0.7)
    o.boite((x0, H, z0), (x1, H + 0.9, z1), p, "agdr", D=4, h=(plateau, {"D": 4.4}), b=(assombri(p, 0.6), {"D": 1}))
    for x in (x0 + 0.4, x1 - 1.4): o.boite((x, 0, z1 - 1.5), (x + 1.0, H, z1 - 0.5), p, "agd", D=3.4, cle="pied"); o.boite((x, 0, z0 + 0.4), (x + 1.0, H, z0 + 1.4), p, "agd", D=2.4, cle="piedr"); o.boite((x + 0.2, 2.2, z0 + 1.4), (x + 0.8, 3.1, z1 - 1.5), p, "gdh", D=2.6, cle="barreau")
    # caisson et tiroir tiré
    ca = (assombri(p, 0.85), {"D": 2.6}); o.boite((8.6, 9.4, z0 + 0.4), (x1 - 1.6, H, z1 - 0.8), None, "", g=ca, d=ca, b=(assombri(p, 0.5), {"D": 1.4})); cavite(o, 8.8, 9.6, 5.0, x1 - 1.8, H, z1 - 0.82, avec(uni("#1c130b")), "r", 1.4)
    with o.si_ferme(): o.boite((8.9, 9.8, z1 - 3.4), (x1 - 1.9, 11.6, 12.0), avec(bois, "#c2a273", "#96794c", g=5705, contraste=0.5, use=0.2), "gd", D=3, b=(p, {"D": 1.2}), h=(lambda T: (fouillis_ecole(T), T.mettre(np.minimum(T.s, T.w - T.s) - 0.25, "#a98a5f", 1)), {"D": 5}))
    zt = o.ouv(12.0, 14.9)                                                                          # fouillé : le tiroir tiré à fond
    o.boite((8.5, 9.4, zt), (x1 - 1.5, 12.3, zt + 0.6), avec(peinture, "#b5622b", 5706, 0.4, 0.15), "agdhr", D=4.4); bouton(o, 11.0, 10.9, zt + 0.6, avec(acier, "#8fa3a8", 5707, "s", 0.5), 1.8, 0.5, 0.45, "ahb", "tire_e")
    with o.si_ouvert(): tb = avec(bois, "#c2a273", "#96794c", g=5705, contraste=0.5, use=0.2); o.boite((8.9, 9.8, zt - 6.2), (x1 - 1.9, 11.6, zt), tb, "gd", D=3, b=(p, {"D": 1.2})); caisse_vide(o, 8.9, x1 - 1.9, z1 - 0.6, zt, 10.1, 11.6, tb, 0.25, g=5708, bord=False, faces="agd")        # tiroir vidé
    m = avec(tole, "#3d6a52", 5709, 0.4, brille=0.25)                                               # lampe
    with o.place(3.0, H + 0.9, 3.0, ry=-24):
        o.cylindre((0, 0, 0), (0, 1, 0), [(1.3, 0.4), (1.4, 0)], 7, m, haut=m, D=4.4, plein=False); tube(o, (0, 0.3, 0), (-0.8, 2.0, 0), 0.16, m, 4, 4); tube(o, (-0.8, 1.9, 0), (1.6, 2.6, 0), 0.16, m, 4, 4)
        with o.place(1.9, 2.4, 0, rz=36): o.cylindre((0, -0.9, 0), (0, 1, 0), [(0.45, 1.5), (1.25, 0)], 6, m, haut=m, bas=lambda T: (T.fond("#8a8468"), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.5), "#e2ddc0", 1)), D=4.4, plein=False)
    def pot(T): plastique(T, "#a5382b", 5711, 0.3); T.mettre(T.t - 0.25, "#d9b04a", 0.9)
    def pointes(T, k): [(T.mettre(T.trait(0.7 + 0.5 * i, T.h_, 0.3 + 0.75 * i, 0.4 + 0.5 * (i % 2), 0.24), c, 1), setattr(T, "a", np.maximum(T.a, T.m(T.trait(0.7 + 0.5 * i, T.h_, 0.3 + 0.75 * i, 0.4 + 0.5 * (i % 2), 0.24), 0.15)))) for i, c in enumerate(("#c9992c", "#3f6f9a", "#4a7a3f"))]
    with o.place(6.4, H + 0.9, 2.8): o.cylindre((0, 0, 0), (0, 1, 0), [(0.72, 1.6), (0.66, 0)], 6, pot, haut=avec(uni("#241512")), D=5, plein=False); ajouree(o.plan([(-1.1, 3.4, 0), (1.1, 3.4, 0), (1.1, 1.2, 0), (-1.1, 1.2, 0)], lambda T: (vide(T), pointes(T, 0)), D=6, double=True, ao=0.2))
    def atlas(T): papier(T, "#d8d2be", 5713, 0.2); T.mettre(np.abs(T.s - T.w / 2) - 0.06, "#8a8068", 0.8); L = Copie(T); [T.mettre(np.maximum(T.rect(0.4 + a, 0.4, T.w / 2 - 0.4 + a, T.h_ - 0.4), 0.52 - bruit3(T.P, 0.8, 5715 + int(a), 3)), c, 0.8) for a, c in ((0, "#7f9a5c"), (T.w / 2, "#b59a5c"))]; [T.mettre(np.maximum(T.rect(0.4 + a, 0.4, T.w / 2 - 0.4 + a, T.h_ - 0.4), bruit3(T.P, 0.8, 5715 + int(a), 3) - 0.5), "#7fa3b5", 0.7) for a in (0, T.w / 2)]
    with o.si_ferme(), o.place(8.6, H + 0.9, 5.6, ry=8): o.boite((-2.7, 0, -1.9), (2.7, 0.35, 1.9), avec(papier, "#cfc6ae"), "agd", D=4, h=(atlas, {"D": 5.4}))
    with o.place(13.0, H + 0.9, 3.2, ry=-18): cahier(o, "#2f5a4a", 4, 2.8, 3.8)
    cu = lambda T: (plastique(T, "#5b2f20", 5717, 0.3, 0.7), T.grain(0.06, 3, 5718, 3), T.ombre_bord(0.15, 0.4))
    def rab(T): cu(T); T.couture([(0.3, 0), (0.3, T.h_ - 0.3), (T.w - 0.3, T.h_ - 0.3), (T.w - 0.3, 0)], "#c99a6a"); [T.mettre(T.rect(T.w * q - 0.35, T.h_ - 1.3, T.w * q + 0.35, T.h_ - 0.1, 0.05), "#b99a4e", 1, haut=0.15, rond=0.1) for q in (0.27, 0.73)]
    with o.place(5.4, 0, 12.2, ry=-16): o.coussin((-2.9, 0, -1.3), (2.9, 3.9, 1.3), cu, 0.4, "agdr", D=4.4); o.plan([(-2.8, 3.92, 0.9), (2.8, 3.92, 0.9), (2.8, 1.6, 1.42), (-2.8, 1.6, 1.42)], rab, D=5); o.boite((-1.1, 3.9, -0.3), (1.1, 4.6, 0.3), cu, "agdh", D=5)


def fouillis_ecole(T):
    T.fond("#6d5638"); r = np.random.default_rng(17)
    for k in range(18): a, x, y, l = r.uniform(0, 3.1), r.uniform(0.6, T.w - 0.6), r.uniform(0.4, T.h_ - 0.4), r.uniform(0.3, 1.2); e, f = math.cos(a) * l, math.sin(a) * l; d = T.trait(x - e, y - f, x + e, y + f, r.uniform(0.18, 0.6)); T.c *= (1 - 0.4 * np.exp(-np.maximum(d, 0) / 0.18) * (d > 0))[..., None]; T.mettre(d, ("#e2ddcd", "#a5382b", "#3f6f9a", "#c9992c", "#4a7a3f", "#26282b")[k % 6], 1, haut=0.2, rond=0.12)


# ------------------------------------------------------------------------------------------------ paquets de journaux
def paquet(o, w, h, p, g, ficelle="#a08a5c"):
    """Pile de journaux ficelée ; centre au sol."""
    def tr(T): papier(T, "#c3bca6", 5731 + g, 0.3); T.c *= (0.70 + 0.42 * bruit3(P3(T.s * 0.22, T.t * 7, g), 1, 5735, 2))[..., None]; T.mettre(np.abs(T.s - T.w / 2) - 0.12, ficelle, 1, haut=0.2, rond=0.1); T.ombre_bord(0.15, 0.4)
    def de(T): une_journal(T, ("LE MATIN", "LA GAZETTE")[g % 2]); T.crasse(0.25, 5737 + g, 0.5, 0.6); [T.mettre(np.abs(q) - 0.13, ficelle, 1, haut=0.25, rond=0.12) for q in (T.s - T.w / 2, T.t - T.h_ / 2)]; T.mettre(np.minimum(T.disque(T.w / 2, T.h_ / 2, 0.32), np.minimum(np.abs(T.disque(T.w / 2 - 0.6, T.h_ / 2 - 0.35, 0.5)), np.abs(T.disque(T.w / 2 + 0.6, T.h_ / 2 - 0.35, 0.5))) - 0.09), ficelle, 1, haut=0.3, rond=0.1)
    with o.piece("paquet%d" % g): f = (tr, {"D": 4}); o.boite((-w / 2, 0, -p / 2), (w / 2, h, p / 2), None, "", a=f, g=f, d=f, r=(tr, {"D": 1.6}), h=(de, {"D": 4.8}))


@meuble("t1_paquets_journaux", (1, 1, 1), matiere="tissu")
def t1_paquets_journaux(o):
    """Paquets de journaux ficelés, empilés ; l'un a lâché, ses pages s'étalent."""
    with o.place(3.8, 0, 3.4, ry=4): paquet(o, 6.6, 3.7, 5.4, 0)
    with o.place(11.4, 0, 3.4, ry=-6): paquet(o, 6.4, 3.5, 5.4, 1, "#8a3a30")
    with o.place(7.6, 3.65, 3.4, ry=12): paquet(o, 6.6, 3.3, 5.2, 2)
    with o.place(4.2, 0, 9.0, ry=-12): paquet(o, 6.4, 2.6, 5.0, 3)
    with o.place(11.6, 0, 9.0, ry=22, rz=0):
        for i, (dx, a) in enumerate(((0, 0), (0.5, 7), (1.1, 15))):
            with o.place(dx, 0.42 * i, dx * 0.4, ry=-a), o.piece("journal%d" % (i % 2)): o.boite((-2.7, 0, -2.1), (2.7, 0.42, 2.1), avec(papier, "#c3bca6", 5741, 0.3), "agd", D=4, h=(lambda T, i=i: une_journal(T, ("LE MATIN", "LA GAZETTE")[i % 2]), {"D": 4.8}))
    for x, z, a in ((8.0, 11.4, 34), (13.0, 12.0, -20)):
        with o.place(x, 0.1, z, ry=a): o.plan([(-2.5, 0, -1.6), (2.5, 0, -1.6), (2.5, 0, 1.6), (-2.5, 0, 1.6)], une_journal, "volant", 4.8, ao=0.15)


# ------------------------------------------------------------------------------------------------ micro-ondes
@ouvrable("t1_micro_ondes", (1, 1, 1), matiere="metal")
def t1_micro_ondes(o):
    """Micro-ondes posé sur un carton, porte ouverte sur un bol moisi, le fil arraché."""
    with o.place(7.4, 0, 4.4, ry=3): carton_plein(o, 10.0, 5.6, 7.4, "CUISINE")
    m = avec(peinture, "#a9a493", 5761, 0.35, 0.2); x0, x1, y0, y1, z0, z1 = 3.2, 12.8, 5.6, 10.6, 0.9, 6.8
    f = (lambda T: (m(T), [T.mettre(T.rect(1.0, 1.0 + 0.6 * i, 3.4, 1.25 + 0.6 * i, 0.1), "#26241f", 1, haut=-0.08) for i in range(4)]), {"D": 4}); o.boite((x0, y0, z0), (x1, y1, z1), None, "", g=f, d=f, r=(m, {"D": 1.2}), h=(lambda T: (m(T), poussiere(T, 0.3, 5763)), {"D": 3.6}))
    def face(T):
        T.fond("#26282a"); T.grain(0.03, 4, 5765); percer(T, T.rect(0.6, 0.7, 6.6, T.h_ - 0.7, 0.2)); x = T.w - 1.25; T.mettre(T.rect(x - 0.85, 0.5, x + 0.85, 1.3, 0.05), "#0b120e", 1, haut=-0.05); T.texte("0:00", x, 0.9, 0.5, "#4a8a5a"); [T.mettre(T.rect(x - 0.8 + 0.58 * (i % 3), 1.6 + 0.5 * (i // 3), x - 0.36 + 0.58 * (i % 3), 1.95 + 0.5 * (i // 3), 0.05), "#b9b4a4", 0.95) for i in range(9)]; T.mettre(T.disque(x, 3.9, 0.55), "#b9b4a4", 1, haut=0.2, rond=0.15); T.mettre(T.trait(x, 3.9, x + 0.3, 3.5) - 0.07, "#26282a", 1); T.mettre(np.abs(T.rect(0.1, 0.1, T.w - 0.1, T.h_ - 0.1, 0.1)) - 0.12, "#a9a493", 1)
    ajouree(o.plan([(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], face, D=5.4)); n = lambda T: (T.fond("#a5a294"), voile(T, 0.12, 5767), T.crasse(0.5, 5768, 0.7, 0.6, (0.32, 0.22, 0.11)), T.ombre_bord(0.35, 0.9)); cavite(o, x0 + 0.5, y0 + 0.6, 1.8, x0 + 6.7, y1 - 0.6, z1 - 0.03, n, "rgdbh", 3, 0.5)
    def plat(T): T.fond("#8fa0a3"); q = T.disque(T.w / 2, T.h_ / 2, 0); T.mettre(np.abs(q - 1.9) - 0.07, "#c3cfd1", 0.8); T.c = mel(T.c, hexa("#6d4a2a"), 0.6 * lisse(0.55, 0.65, bruit3(T.P, 0.9, 5769, 3)))
    with o.si_ferme(): o._bout_plat((x0 + 3.6, y0 + 0.85, 4.3), (0, 1, 0), 2.3, 8, plat, "plateau", 4.4)
    def moisi(T): T.fond("#6d6a42"); T.grain(0.3, 2.2, 5771, 3); T.mettre(0.5 - bruit3(T.P, 1.4, 5772, 3), "#b9c0a5", 0.8)
    with o.si_ferme(), o.place(x0 + 3.5, y0 + 0.85, 4.4): o.cylindre((0, 0, 0), (0, 1, 0), [(1.35, 1.4), (0.75, 0)], 7, lambda T: (faience(T, "#c9b48a", 5773, 0.1), T.mettre(np.abs(T.t - 0.35) - 0.12, "#8a3a2c", 0.9)), haut=moisi, D=5, plein=False)
    with o.refait(), o.place(x0, 0, z1 + 0.05, ry=o.ouv(-78, -104)):
        def dehors(T): T.fond("#1b1d1f"); T.mettre(T.rect(0.7, 0.7, T.w - 1.5, T.h_ - 0.7, 0.2), "#3a4448", 1); T.mettre(np.maximum(T.rect(0.7, 0.7, T.w - 1.5, T.h_ - 0.7, 0.2), np.abs((T.s + T.t) % 4 - 1.6) - 0.3), "#6d7c80", 0.7); T.mettre(np.abs(T.rect(0.06, 0.06, T.w - 0.06, T.h_ - 0.06)) - 0.12, "#a9a493", 1)
        o.boite((0, y0 + 0.1, 0), (6.6, y1 - 0.1, 0.6), m, "dhg", D=4, a=(dehors, {"D": 4.4}), r=(lambda T: (T.fond("#a5a294"), T.crasse(0.35, 5775), T.mettre(T.rect(0.7, 0.7, T.w - 0.7, T.h_ - 0.7, 0.2), "#2b3032", 1), T.mettre(np.maximum(T.rect(0.8, 0.8, T.w - 0.8, T.h_ - 0.8, 0.2), 0.20 - np.maximum(np.abs((T.s * 2.4) % 1 - 0.5), np.abs((T.t * 2.4) % 1 - 0.5))), "#4a5254", 0.8)), {"D": 4})); o.boite((5.7, y0 + 0.9, 0.6), (6.2, y1 - 0.9, 1.1), avec(plastique, "#26282b", 5777, 0.3), "agdh", D=4)
    k = avec(caoutchouc, "#1d1e20"); fil(o, [(12.7, 6.4, 2.0), (13.6, 3.0, 2.4), (13.4, 0.3, 4.2), (13.8, 0.3, 5.6)], 0.2, k, 4, 3); o.boite((13.3, 0, 5.4), (14.4, 0.8, 6.8), k, "agdh", D=4)


def carton_plein(o, w, h, p, txt, g=5781):
    """Carton de déménagement fermé, marqué au feutre ; centre au sol."""
    c = avec(carton, KRAFT, g, 0.16, apres=lambda T: T.ombre_bord(0.14, 0.35))
    def av(T): c(T); T.mettre(np.maximum(np.abs(T.s - T.w / 2) - 0.6, T.t - 1.2), "#c3a368", 0.75); T.texte(txt, T.w / 2, T.h_ * 0.60, 1.15, "#24201c", angle=3, force=0.85, etire=0.9)
    def de(T): c(T); T.mettre(np.abs(T.t - T.h_ / 2) - 0.6, "#c3a368", 0.75); T.mettre(np.abs(T.t - T.h_ / 2) - 0.05, "#4c3822", 0.5); poussiere(T, 0.2, g + 3)
    f = (c, {"D": 3.4}); o.boite((-w / 2, 0, -p / 2), (w / 2, h, p / 2), None, "", a=(av, {"D": 4.6}), g=f, d=f, r=(c, {"D": 1.2}), h=(de, {"D": 3}))


# ------------------------------------------------------------------------------------------------ élément de cuisine
@ouvrable("t1_element_cuisine", (1, 1, 1), matiere="bois")
def t1_element_cuisine(o):
    """Élément de cuisine en bois, un battant arraché posé contre lui ; provisions sur l'étagère, bouilloire dessus."""
    p = fil_bois("#7d5434", "#4c311c", 5801, 0.6); x0, x1, z0, z1, H = 1.8, 14.2, 0.5, 10.2, 12.8; n = lambda T: (bois(T, "#6d5236", "#46331f", g=5802, contraste=0.4, use=0), T.crasse(0.3, 5803), T.ombre_bord(0.35, 1.0))
    f = (p, {"D": 3.2}); o.boite((x0, 1.2, z0), (x1, H, z1), None, "", g=f, d=f, r=(p, {"D": 1.2})); o.boite((x0 + 0.2, 0, 1.0), (x1 - 0.2, 1.2, z1 - 1.0), avec(uni("#1f1a14")), "agd", D=2)
    def face(T): p(T); percer(T, T.rect(0.6, 0.5, T.w - 0.6, T.h_ - 0.5)); T.mettre(np.abs(T.rect(0.6, 0.5, T.w - 0.6, T.h_ - 0.5)) - 0.08, "#23160b", 0.8)
    ajouree(o.plan([(x0, H, z1), (x1, H, z1), (x1, 1.2, z1), (x0, 1.2, z1)], face, D=4)); cavite(o, x0 + 0.5, 1.7, 1.2, x1 - 0.5, H - 0.4, z1 - 0.03, n, "rgdb", 2.6, 0.6); o.boite((x0 + 0.5, 6.8, 1.3), (x1 - 0.5, 7.3, z1 - 0.6), p, "ab", h=(p, {"D": 3}), D=3.4)
    def travail_(T): stratifie(T, "#8d8a7c", "#76736a", 5805, contraste=0.3); T.grain(0.12, 4, 5806, 2); poussiere(T, 0.2, 5807); T.mettre(np.abs(T.disque(T.w * 0.68, T.h_ * 0.6, 1.1)) - 0.12, "#4a4238", 0.4); T.mettre(np.minimum(np.minimum(T.s, T.w - T.s), T.h_ - T.t) - 0.12, "#b9b4a4", 0.7)
    o.boite((x0 - 0.4, H, 0.4), (x1 + 0.4, 14.0, z1 + 0.6), avec(stratifie, "#7d7a6e", "#66645b", 5809), "agdr", D=4, h=(travail_, {"D": 4.4}))
    with o.si_ferme(), o.place(7.4, 1.75, 8.4): conserves_(o)
    with o.si_ferme(), o.place(3.0, 7.35, 8.0): petit_carton(o, 2.6, 3.8, 1.8, "sucre", "SEL", "#4f7391", 5811, "agdhr")
    with o.si_ferme(), o.place(6.2, 7.35, 8.2): bocaux_maison(o, "bm_cuisine", 3, 5.0, 3.6, 21)
    with o.si_ferme(), o.place(10.6, 7.35, 7.2, ry=-14): boite_seule(o, "", 1)
    def battant(T): p(T); moulure(T, 1.0, 1.0, T.w - 1.0, T.h_ - 1.0); T.usure("#a5784a", 0.6, 0.12, 5815, 1.6); T.mettre(T.rect(0.35, 4.4, 0.75, 6.8, 0.1), "#a48c4e", 1, haut=0.15, rond=0.1)
    with o.place(3.6, 0, 13.4, rx=-15, rz=5, ry=-3, sol=0): o.boite((-1.6, 0, -0.65), (4.2, 11.0, 0), p, "gdh", D=3.4, a=(battant, {"D": 4.4}))
    with o.place(4.6, 14.0, 4.4, ry=-30): bouilloire(o)
    with o.place(11.4, 14.0, 5.0, ry=30): tasse(o, "#3f6a7a")


def conserves_(o):
    """Conserves et boîte renversée au fond du placard."""
    C = (("#a8322a", "#e0c04a"), ("#3f6f3f", "#e0dccb"), ("#c49a2c", "#8a2f26"))
    def f(T, k):
        for i in range(3): x, h = 0.95 + 1.9 * i + 0.4 * k, 2.5 - 0.3 * ((i + k) % 2); peindre_corps(T, T.rect(x - 0.85, T.h_ - h, x + 0.85, T.h_, 0.1), C[(i + k) % 3][0], x, 1.7); T.mettre(T.rect(x - 0.8, T.h_ - h * 0.72, x + 0.8, T.h_ - h * 0.3), C[(i + k) % 3][1], 0.95); T.mettre(np.minimum(T.rect(x - 0.85, T.h_ - h, x + 0.85, T.h_ - h + 0.2), T.rect(x - 0.85, T.h_ - 0.2, x + 0.85, T.h_)), "#b9bcbe", 0.95)
    silhouettes(o, "conserves_p", 6.4, 2.7, f, ((-0.4, 0), (-2.4, 1)), 5.6)


def bouilloire(o):
    """Bouilloire d'acier cabossée."""
    a = lambda T: (acier(T, "#8f9599", 5821, "s", 0.5), T.crasse(0.25, 5822, 0.7, 0.7, (0.2, 0.15, 0.1)))
    with o.piece("bouilloire"):
        o.cylindre((0, 0, 0), (0, 1, 0), [(0.7, 1.9), (1.4, 1.5), (1.55, 0)], 7, a, haut=lambda T: (a(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.24), "#1d1e20", 1)), D=4.4, plein=False); o.barre((1.2, 0.7, 0), (2.5, 1.8, 0), 0.5, 0.5, a, "ahrd", D=4)
        def an(T): vide(T); decoupe(T, avec(uni("#1d1e20")), ligne_souple(T, [(0.4, T.h_), (0.3, 0.8), (T.w / 2, 0.3), (T.w - 0.3, 0.8), (T.w - 0.4, T.h_)]) - 0.22)
        ajouree(o.plan([(-1.3, 3.2, 0), (1.3, 3.2, 0), (1.3, 1.4, 0), (-1.3, 1.4, 0)], an, D=6, double=True, ao=0.2))


# ------------------------------------------------------------------------------------------------ meuble télé
@ouvrable("t1_meuble_tv", (2, 2, 1), matiere="bois")
def t1_meuble_tv(o):
    """Meuble télé : vieux poste à l'écran étoilé, antenne, magnétoscope, cassettes, porte vitrée brisée."""
    p = fil_bois("#6b4329", "#3f2616", 5841, 0.6); x0, x1, z0, z1, H = 1.4, 20.6, 0.5, 8.6, 9.0; n = lambda T: (bois(T, "#4a3020", "#2b1a0f", g=5842, contraste=0.4, use=0), T.ombre_bord(0.35, 0.9))
    f = (p, {"D": 3.4}); o.boite((x0, 0.8, z0), (x1, H, z1), None, "", g=f, d=f, r=(p, {"D": 1})); o.boite((x0 + 0.3, 0, 1.0), (x1 - 0.3, 0.8, z1 - 0.7), avec(uni("#1d130b")), "agd", D=2)
    o.boite((x0 - 0.2, H, 0.4), (x1 + 0.2, 9.9, z1 + 0.4), p, "agdr", D=4, h=(lambda T: (p(T), poussiere(T, 0.28, 5843)), {"D": 3.6})); c = 13.4
    def face(T): p(T); percer(T, T.rect(0.6, 0.4, c - x0 - 0.3, 3.8)); percer(T, T.rect(0.6, 4.4, c - x0 - 0.3, T.h_ - 0.5)); percer(T, T.rect(c - x0 + 0.3, 0.4, T.w - 0.6, T.h_ - 0.5))
    ajouree(o.plan([(x0, H, z1), (x1, H, z1), (x1, 0.8, z1), (x0, 0.8, z1)], face, D=4)); cavite(o, x0 + 0.5, 1.3, 1.6, c - 0.2, H - 0.3, z1 - 0.03, n, "rgdb", 2, 0.6); cavite(o, c + 0.2, 1.3, 1.6, x1 - 0.5, H - 0.3, z1 - 0.03, n, "rgdb", 2, 0.6); o.boite((x0 + 0.5, 4.6, 1.7), (c - 0.2, 5.2, z1 - 0.4), p, "", h=(p, {"D": 2.4}), D=3)
    def scope(T): plastique(T, "#1f2124", 5845, 0.3); T.mettre(T.rect(0.6, 0.35, 4.6, 0.95, 0.05), "#090a0b", 1); T.mettre(T.rect(5.2, 0.4, 7.0, 0.95), "#13291b", 1); [T.mettre(T.disque(7.6 + 0.5 * i, 0.7, 0.16), "#8d9297", 0.9) for i in range(2)]
    with o.place(6.6, 1.32, 7.6, ry=3): o.boite((-4.4, 0, -4.6), (4.4, 1.6, 0), avec(plastique, "#26282b", 5846), "agd", a=(scope, {"D": 5.4}), D=3, h=(avec(plastique, "#26282b", 5847), {"D": 2}))
    def cassettes(T):
        T.fond("#120c07"); C = ("#26282b", "#7a2f2a", "#26282b", "#2f4258", "#8a7f6a", "#26282b"); x = 0.1; i = 0
        while x < T.w - 0.7: T.mettre(T.rect(x, 0.15, x + 0.66, T.h_ + 0.1, 0.03), C[i % 6], 1, haut=0.08, rond=0.08); T.mettre(T.rect(x + 0.14, 0.5, x + 0.52, T.h_ * 0.72), "#d9d2be", 0.85); x += 0.7; i += 1
    o.boite((3.0, 5.2, 4.2), (8.9, 7.7, 7.8), cassettes, "a", D=6, h=(avec(uni("#26241f")), {"D": 2}), d=(avec(uni("#26282b")), {"D": 2}))
    with o.si_ferme(): o.boite((c + 0.8, 1.3, 3.0), (c + 4.6, 6.6, 7.4), dos_livres(31), "a", D=5.4, h=(tranches, {"D": 2.4}), g=(avec(uni("#3a2a1c")), {"D": 2}), d=(avec(uni("#3a2a1c")), {"D": 2}))
    with o.place(x1 - 0.2, 0, z1 + 0.05, ry=o.ouv(26, 84)):
        w = x1 - c - 0.4
        def vp(T): p(T); L = Copie(T); vitre(L, 2, 5, 0.4); d = T.rect(0.9, 0.9, T.w - 0.9, T.h_ - 0.9) < 0; T.c = np.where(d[..., None], L.c, T.c); T.a = np.where(d, L.a, 1.0)
        ajouree(o.plan([(-w, H - 0.1, 0.4), (0, H - 0.1, 0.4), (0, 1.0, 0.4), (-w, 1.0, 0.4)], vp, D=4.4, double=True, ao=0.3))
    # vieux poste, antenne
    nb = avec(plastique, "#33312f", 5849, 0.25, 0.4)
    with o.place(10.6, 9.9, 4.6, ry=-5):
        def ecr(T):
            nb(T); d = T.rect(0.8, 0.7, T.w - 2.6, T.h_ - 0.8, 0.8); T.mettre(d, "#3b4641", 1, haut=0.12, rond=0.6); T.mettre(np.maximum(d + 0.3, np.abs((T.s + T.t * 0.8) % 9 - 3.0) - 0.7), "#5f6f69", 0.6); T.mettre(np.abs(d) - 0.10, "#101211", 1); L = Copie(T); fissure(T, 4.4, 3.4, 5, 9, 3.0, "#c3cfca", 2); k = d > -0.1; T.c = np.where(k[..., None], L.c, T.c); T.mettre(T.disque(4.4, 3.4, 0.5), "#0d0f0e", 1)
            [T.mettre(T.disque(T.w - 1.3, y, 0.55), "#8d8a80", 1, haut=0.2, rond=0.12) for y in (1.4, 3.0)]; [T.mettre(T.trait(T.w - 2.0, y, T.w - 0.6, y, 0.16), "#121110", 1, haut=-0.08) for y in np.arange(4.4, T.h_ - 0.9, 0.5)]
        o.boite((-4.8, 0.5, -0.4), (4.8, 8.4, 3.2), nb, "gdhr", D=3.4, a=(ecr, {"D": 5})); o.coussin((-3.6, 1.0, -3.8), (3.6, 7.2, -0.4), nb, 0.9, "gdr", D=2.4); o.boite((-3.6, 0, -2.4), (3.6, 0.5, 2.4), avec(uni("#17181a")), "agd", D=2)
        o.boite((-0.9, 8.4, 0.2), (0.9, 8.9, 1.4), avec(uni("#17181a")), "agdh", D=4); al = avec(acier, "#a9adb0", 5851, "s", 0.5); tube(o, (0, 8.7, 0.8), (-3.0, 11.0, 0.4), 0.19, al, 3, 3); tube(o, (0, 8.7, 0.8), (2.5, 10.6, 1.2), 0.19, al, 3, 3)
    with o.place(3.4, 9.9, 4.2): plante_morte(o)
    ajouree(o.plan([(13.0, 0.1, 9.4), (19.4, 0.1, 9.4), (19.4, 0.1, 12.0), (13.0, 0.1, 12.0)], lambda T: eclats_verre(T, 7), D=4))


def eclats_verre(T, g=1, n=14):
    vide(T); r = np.random.default_rng(g)
    for k in range(n):
        x, y, a, q = r.uniform(0.6, T.w - 0.6), r.uniform(0.5, T.h_ - 0.5), r.uniform(0, 6), r.uniform(0.25, 0.7); decoupe(T, uni(("#b3c4c0", "#dce7e3", "#8fa3a0")[k % 3]), T.poly([(x + q * math.cos(a + b) * m, y + q * math.sin(a + b) * m) for b, m in ((0, 1.3), (2.2, 0.7), (3.9, 1.0))]))


def plante_morte(o):
    t = lambda T: (T.fond("#8f5236"), T.grain(0.12, 3, 5861, 3), T.crasse(0.2, 5862), T.mettre(T.t - 0.55, "#7a4229", 0.6))
    def tiges(T):
        vide(T); r = np.random.default_rng(4)
        for k in range(8):
            x = T.w / 2 + r.uniform(-0.4, 0.4); u, v = x + r.uniform(-1.8, 1.8), r.uniform(0.2, T.h_ * 0.6); decoupe(T, uni("#6d5a34"), ligne_souple(T, [(x, T.h_), ((x + u) / 2, T.h_ * 0.5), (u, v)]) - 0.09); decoupe(T, uni(("#8a7a44", "#7a5f34")[k % 2]), T.trait(u, v, u + r.uniform(-0.8, 0.8), v + 0.9, 0.34))
    with o.piece("plante_morte"):
        o.cylindre((0, 0, 0), (0, 1, 0), [(1.35, 2.2), (0.95, 0)], 7, t, haut=lambda T: (T.fond("#3a2c1f"), T.grain(0.3, 2, 5863, 3)), D=4.4, plein=False)
        for a in (20, 110):
            with o.place(0, 2.0, 0, ry=a): ajouree(o.plan([(-2.2, 4.0, 0), (2.2, 4.0, 0), (2.2, 0, 0), (-2.2, 0, 0)], tiges, "tiges", 5, double=True, ao=0.2))


# ------------------------------------------------------------------------------------------------ boîtes à pizza
def pizza(T):
    T.fond("#b99a6a"); T.grain(0.08, 3, 5881); q = T.disque(T.w / 2, T.h_ / 2, 0); a = np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2); R = min(T.w, T.h_) * 0.44; T.mettre(np.maximum(q - R * 1.04, 0) + 0.2 * (bruit3(T.P, 0.8, 5882, 2) - 0.5), "#96764a", 0.6); k = ~((a > 0.2) & (a < 1.7)); d = np.where(k, q - R, 9); T.mettre(d, "#b57a35", 1, haut=0.35, rond=0.3); T.mettre(d + 0.42, "#c9992c", 1, haut=-0.08); T.c = np.where((d < -0.42)[..., None], T.c * (0.8 + 0.4 * bruit3(T.P, 1.6, 5883, 3))[..., None], T.c); r = np.random.default_rng(3)
    for i in range(11): b, c = r.uniform(-3.1, 3.1), r.uniform(0.5, R - 0.8); x, y = T.w / 2 + c * math.cos(b), T.h_ / 2 + c * math.sin(b); T.mettre(np.maximum(T.disque(x, y, 0.42), d + 0.4), ("#9a3324", "#3a2a1c", "#5f7a3a")[i % 3], 0.95, haut=0.12, rond=0.1)
    T.mettre(np.where(k, np.abs(np.sin((a + 0.2) * 3.4)) * q - 0.07, 9) + 9 * (q > R), "#6d4a22", 0.7)


@meuble("t1_boites_pizza", (1, 1, 1), matiere="tissu")
def t1_boites_pizza(o):
    """Boîtes à pizza empilées, la dernière ouverte sur une moitié oubliée ; gobelet et serviettes."""
    c = lambda T: (carton(T, "#cfc4a8", 5891, 0.12), T.ombre_bord(0.12, 0.3))
    def dessus(T): c(T); T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 2.45)) - 0.16, "#8f2c26", 0.9); T.texte("PIZZA", T.w / 2, T.h_ / 2, 1.15, "#8f2c26", angle=-6, etire=0.92); T.mettre(np.abs(T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.35)) - 0.09, "#4a6b3f", 0.9); T.c = mel(T.c, hexa("#8a6a3c"), 0.4 * lisse(0.58, 0.7, bruit3(T.P, 0.5, 5892, 3)))
    def boite_(ry, x, y, z, nom, ouverte=False):
        with o.place(x, y, z, ry=ry):
            with o.piece("pizza" + nom): o.boite((-3.1, 0, -3.1), (3.1, 1.0, 3.1), c, "agd", D=4, h=(pizza if ouverte else dessus, {"D": 5}), r=(c, {"D": 1.6}))
            if ouverte:
                with o.place(0, 1.0, -3.1, rx=-22): o.plan([(-3.1, 6.2, 0), (3.1, 6.2, 0), (3.1, 0, 0), (-3.1, 0, 0)], lambda T: (c(T), T.mettre(0.44 - bruit3(T.P, 0.6, 5893, 3), "#96764a", 0.35), T.mettre(np.abs(T.t - T.h_ + 0.9) - 0.07, "#7a6442", 0.6)), D=3.6); o.plan([(3.1, 6.2, 0), (-3.1, 6.2, 0), (-3.1, 0, 0), (3.1, 0, 0)], dessus, D=2)
    boite_(4, 5.0, 0, 3.8, "a"); boite_(-9, 5.2, 1.0, 3.8, "a"); boite_(12, 4.9, 2.0, 3.9, "a"); boite_(-5, 11.4, 0, 6.0, "b", True)
    with o.place(3.2, 0, 8.6, ry=30): gobelet(o)
    with o.place(12.6, 0, 9.9, ry=-24): canette(o, 0)
    def serv(T): papier(T, "#d2ccba", 5895, 0.2); T.mettre(np.abs(T.rect(0.3, 0.3, T.w - 0.3, T.h_ - 0.3)) - 0.08, "#8f2c26", 0.7); T.c = mel(T.c, hexa("#a5622c"), 0.6 * lisse(0.6, 0.7, bruit3(T.P, 0.9, 5896, 3)))
    for x, z, a in ((7.0, 8.8, 20), (5.4, 8.9, -34)):
        with o.place(x, 0.1, z, ry=a): o.plan([(-1.4, 0, -1.3), (1.4, 0, -1.3), (1.4, 0, 1.3), (-1.4, 0, 1.3)], serv, "serviette", 5)
