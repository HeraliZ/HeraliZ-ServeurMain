"""Conteneurs de butin refaits, T6 : laboratoire, caisses secrètes, coffres et munitions (voir conteneurs.py : même repère, mêmes règles)."""
import importlib.util as _iu
import sys as _sys
from pathlib import Path as _Path

if "rue2_conteneurs_13" not in _sys.modules: _d = _iu.spec_from_file_location("rue2_conteneurs_13", _Path(__file__).resolve().parent / "conteneurs_13.py"); _m = _iu.module_from_spec(_d); _sys.modules["rue2_conteneurs_13"] = _m; _d.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_sys.modules["rue2_conteneurs_13"]).items() if not k.startswith("_")})
from articles import danger_bio  # noqa: E402
ROUGE_F, ANTHR, ALU = "#7d2620", "#2b2f32", "#9a9fa1"


def blinde(T, coul=ANTHR, g=0, use=0.5):
    """Tôle peinte épaisse, arêtes usées et griffures."""
    tole(T, coul, 9001 + g, use, nu="#7b8184", sale=0.14); r = np.random.default_rng(9002 + g); T.ombre_bord(0.10, 0.35)
    for _ in range(int(T.w * T.h_ / 22) + 1): x, y, a, l = r.uniform(0, T.w), r.uniform(0, T.h_), r.uniform(0, 3.1), r.uniform(0.4, 1.4); T.mettre(T.trait(x - l * math.cos(a), y - l * math.sin(a), x + l * math.cos(a), y + l * math.sin(a)) - 0.035, "#8d9396", 0.45)


def bandes_dgr(T, x0, y0, x1, y1, a="#c9a22c", b="#1b1d1f", pas=1.5): k = T.rect(x0, y0, x1, y1); T.mettre(k, a, 1); T.mettre(np.maximum(k, np.abs(((T.s + T.t) / pas) % 1 - 0.5) - 0.25), b, 1)


def trefle(T, x, y, r, coul="#17191a"):
    """Signe de rayonnement."""
    a = np.arctan2(T.t - y, T.s - x); q = T.disque(x, y, 0); T.mettre(np.where((q > r * 0.32) & (q < r), np.abs(((a / (2 * math.pi)) * 3 + 0.25) % 1 - 0.5) - 0.25, 9), coul, 1); T.mettre(q - r * 0.20, coul, 1)


def digicode(T, x, y, w=2.0, h=3.4, txt="0473", coul="#8fd08a"):
    """Clavier à code encastré ; (x, y) : centre."""
    T.mettre(T.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 0.15), "#17191a", 1, haut=0.25, rond=0.12); T.mettre(T.rect(x - w / 2 + 0.2, y - h / 2 + 0.2, x + w / 2 - 0.2, y - h / 2 + 0.95), "#0f1a12", 1)
    if txt: poch(T, txt, x, y - h / 2 + 0.58, 0.62, coul, w - 0.5, 1.0)
    for i in range(3):
        for j in range(4): T.mettre(T.rect(x - w / 2 + 0.24 + i * (w - 0.4) / 3, y - h / 2 + 1.15 + j * (h - 1.35) / 4, x - w / 2 + 0.24 + i * (w - 0.4) / 3 + (w - 0.4) / 3 - 0.14, y - h / 2 + 1.15 + j * (h - 1.35) / 4 + (h - 1.35) / 4 - 0.14), "#8d9294", 0.95, haut=0.35)


def aplat(T, d, coul):
    """Papier ou cadre posé sur une mousse : couleur franche, sans les picots du dessous."""
    T.h = np.where(d < 0, 0.0, T.h); T.mettre(d, coul, 1)


def coins_acier(T, l=1.1, coul="#8d9294"):
    for x in (0, T.w):
        for y in (0, T.h_): T.mettre(np.maximum(np.abs(T.s - x) - l, np.abs(T.t - y) - l), coul, 1, haut=0.2, rond=0.1); T.mettre(T.disque(abs(x - l * 0.5), abs(y - l * 0.5), 0.14), "#4d5254", 1)


def lingots_haut(T, x0, y0, n, m, l=2.6, p=1.25):
    """Rangées de lingots vues de dessus."""
    for i in range(n):
        for j in range(m): a, b = x0 + i * (l + 0.12), y0 + j * (p + 0.12); T.mettre(T.rect(a, b, a + l, b + p, 0.06), "#c39a37", 1, haut=0.5, rond=0.25, brillant=0.6); T.mettre(T.rect(a + 0.35, b + 0.3, a + l - 0.35, b + p - 0.3), "#dcb654", 0.9); T.mettre(T.rect(a + l * 0.35, b + p * 0.4, a + l * 0.65, b + p * 0.6), "#8d6b22", 0.8)


def billets_haut(T, x0, y0, n, m, l=2.3, p=1.1):
    """Liasses de billets vues de dessus."""
    for i in range(n):
        for j in range(m): a, b = x0 + i * (l + 0.10), y0 + j * (p + 0.10); T.mettre(T.rect(a, b, a + l, b + p), "#8f9d78", 1, haut=0.4, rond=0.12); T.mettre(np.abs(T.rect(a + 0.2, b + 0.16, a + l - 0.2, b + p - 0.16)) - 0.05, "#5b6a4a", 0.8); T.mettre(np.maximum(np.abs(T.s - a - l / 2) - 0.3, T.rect(a, b, a + l, b + p)), "#d9cfa8", 1, haut=0.45)


# ------------------------------------------------------------------------------------------------ réfrigérateur de laboratoire
@ouvrable("t6_frigo_labo", (1, 2, 1), matiere="metal")
def t6_frigo_labo(o):
    """Réfrigérateur de laboratoire : porte vitrée brisée et entrouverte, poches, flacons et portoirs sur les clayettes."""
    b = lambda T: (peinture(T, "#c3c1b2", 9011, 0.5, 0.25), T.ombre_bord(0.10, 0.4)); n = avec(peinture, "#2a2e31", 9012, 0.35, 0.15); x0, x1, z0, z1, H = 3.0, 12.8, 0.6, 10.4, 29.2; it = lambda T: (peinture(T, "#a9aca6", 9013, 0.2, 0.25), T.ombre_bord(0.35, 0.9))
    c = (b, {"D": 2.6}); o.boite((x0, 0.8, z0), (x1, H, z1), None, "", g=c, d=(b, {"D": 2.6}), h=(b, {"D": 2.6})); [o.boite((x, 0, z), (x + 1.1, 0.8, z + 1.1), avec(uni("#26292b")), "agd", D=2.4, cle="pied") for x in (x0 + 0.3, x1 - 1.4) for z in (z0 + 0.3, z1 - 1.4)]
    def tab(T): b(T); T.mettre(T.rect(0.8, 0.8, 5.0, T.h_ - 0.8, 0.1), "#101c14", 1, haut=-0.1); T.texte("4.0 °C", 2.9, T.h_ / 2, 1.05, "#8fd08a", force=1); [voyant(T, 6.2 + 1.1 * i, T.h_ / 2, 0.24, c_, i != 1) for i, c_ in enumerate(("#58d060", "#c9402c", "#c9a22c"))]
    o.plan([(x0, H, z1), (x1, H, z1), (x1, H - 3.4, z1), (x0, H - 3.4, z1)], tab, D=5.6)
    with o.place((x0 + x1) / 2, 0.8, z1, rx=90): L = (x1 - x0) / 2; bord_ouvert(o, -L, L, -(H - 4.2), 0, 0, n, 0.6, 3.4)
    a, d, y0, y1, zf = x0 + 0.6, x1 - 0.6, 1.4, H - 4.0, 3.2; cavite(o, a, y0, zf, d, y1, z1, it, "gdhb", 2, 0.6)
    def fond_(T):
        it(T); r = np.random.default_rng(3); h = T.h_ / 4
        for i in range(4):
            y = h * (i + 1) - 0.4; x = 0.5
            while x < T.w - 1.1:
                k = int(r.integers(4)); l = (1.0, 0.7, 1.7, 0.8)[k]; e = (2.4, 2.9, 1.7, 2.2)[k] + r.uniform(-0.3, 0.3)
                if r.uniform() > 0.18 and x + l < T.w - 0.4: T.mettre(T.rect(x, y - e, x + l, y, 0.2), ("#8a5a2a", "#c9d6d9", "#dcd8cb", "#7d2620")[k], 1, haut=0.5, rond=0.3); T.mettre(T.rect(x + 0.1, y - e * 0.6, x + l - 0.1, y - e * 0.25), "#e6e6de", 0.9); T.mettre(T.rect(x + l * 0.25, y - e - 0.35, x + l * 0.75, y - e + 0.05), ("#3a3e42", "#3f6f9f", "#a5382b", "#8d9294")[k], 1, haut=0.5)
                x += l + 0.25
    with o.si_ferme(): o.plan([(a, y1, zf), (d, y1, zf), (d, y0, zf), (a, y0, zf)], fond_, D=4.6, ao=0.6)
    with o.si_ouvert(): o.plan([(a, y1, zf), (d, y1, zf), (d, y0, zf), (a, y0, zf)], assombri(it, 0.85), D=2.6, ao=0.6)
    gr = avec(acier, "#a9adae", 9015, "s", 0.45); h = (y1 - y0) / 4
    for i in range(1, 4): y = y0 + h * i; o.boite((a, y - 0.3, zf), (d, y, z1 - 0.5), gr, "a", D=3, cle="clay", h=(lambda T: (gr(T), T.mettre(np.abs((T.s / 0.6) % 1 - 0.5) - 0.2, "#5d6163", 0.8)), {"D": 3}))
    po = lambda T: (T.fond("#7d2620"), T.b.__iadd__(0.4), T.ombre_bord(0.25, 0.3), T.mettre(T.rect(0.25, T.h_ * 0.25, T.w - 0.25, T.h_ * 0.75), "#e6e6de", 1), T.mettre(T.rect(0.25, T.h_ * 0.25, T.w - 0.25, T.h_ * 0.42), "#3f6f9f", 1))
    for x, y, z, a_ in ((5.2, 0, 7.0, 8), (9.6, 0, 7.2, -14)):
        with o.si_ferme(), o.place(x, y0 + 0.02, z, ry=a_), o.piece("poche"): o.coussin((-1.4, 0, -1.6), (1.4, 0.9, 1.6), po, 0.4, "agd", D=4.4)
    with o.si_ferme(), o.place(9.4, y0 + h * 2, 7.6, ry=6): o.boite((-1.7, 0, -1.0), (1.7, 1.0, 1.0), avec(plastique, "#3f6f9f", 9016, 0.3), "agd", D=4, h=(lambda T: (T.fond("#2f5478"), [(T.mettre(T.disque(0.55 + 0.75 * i, 0.55 + 0.9 * j, 0.28), ("#a5382b", "#c9a22c", "#ddd8c6")[(i + j) % 3], 1, haut=0.4)) for i in range(4) for j in range(2)]), {"D": 6}))
    # porte vitrée
    def vit(T): n(T); k = T.rect(0.75, 0.75, T.w - 0.75, T.h_ - 0.75); L = Copie(T); T.a = 1 - T.m(k); r = np.random.default_rng(5); q = ((T.s - T.t * 0.45) / 5.2) % 1; T.mettre(np.maximum(k, np.minimum(np.abs(q - 0.28) - 0.05, np.abs(q - 0.42) - 0.015) * 5.2), "#c9d6d9", 1); T.a = np.where(T.m(np.maximum(k, np.minimum(np.abs(q - 0.28) - 0.05, np.abs(q - 0.42) - 0.015) * 5.2)) > 0.5, 1.0, T.a); cx, cy = T.w * 0.58, T.h_ * 0.42; [(T.mettre(np.maximum(k, T.trait(cx + 1.2 * math.cos(b_), cy + 1.2 * math.sin(b_), cx + l * math.cos(b_ + 0.2), cy + l * math.sin(b_ + 0.2)) - 0.09), "#dfe8ea", 1), T.a.__setitem__(np.maximum(k, T.trait(cx + 1.2 * math.cos(b_), cy + 1.2 * math.sin(b_), cx + l * math.cos(b_ + 0.2), cy + l * math.sin(b_ + 0.2)) - 0.09) < 0, 1.0)) for b_, l in ((0.3, 3.4), (1.4, 5.2), (2.5, 3.6), (3.6, 4.0), (4.6, 5.8), (5.5, 3.2))]; T.a = np.where(T.disque(cx, cy, 1.5) < 0.4 * bruit3(T.P, 1.6, 9017, 2), 0.0, T.a)
    with o.refait(), o.place(x1, 0.9, z1 + 0.1, ry=o.ouv(26, 84)): f = ajouree(o.plan([(-(x1 - x0), H - 4.4, 0.3), (0, H - 4.4, 0.3), (0, 0, 0.3), (-(x1 - x0), 0, 0.3)], vit, D=4.4, double=True, ao=0.1)); o.boite((-(x1 - x0) + 0.3, 11.0, 0.3), (-(x1 - x0) + 0.8, 16.0, 0.95), avec(acier, "#8d9294", 9018, "t", 0.45), "agdh", D=4)
    ajouree(o.plan([(6.4, 0.12, 11.2), (12.6, 0.12, 11.2), (12.6, 0.12, 14.6), (6.4, 0.12, 14.6)], lambda T: (vide(T), eclats_verre(T, 9019, 9)), D=5, ao=0.1))


# ------------------------------------------------------------------------------------------------ caisse de laboratoire
@ouvrable("t6_caisse_labo", (1, 1, 1), matiere="metal")
def t6_caisse_labo(o):
    """Deux caisses d'aluminium à prélèvements, celle du dessus ouverte sur ses tubes ; éprouvette brisée au sol."""
    al = lambda T: (acier(T, "#a3a7a8", 9031, "s", 0.4), T.mettre(np.abs((T.t / 0.55) % 1 - 0.5) - 0.40, None, haut=0.08), T.crasse(0.18, 9032), T.ombre_bord(0.12, 0.35))
    def av1(T): al(T); T.mettre(T.rect(T.w * 0.12, T.h_ * 0.42, T.w * 0.88, T.h_ * 0.82, 0.05), "#c9a22c", 1); danger_bio(T, T.w * 0.26, T.h_ * 0.62, 0.95); T.texte("BIO", T.w * 0.62, T.h_ * 0.62, 1.4, ENCRE, force=1.0); coins_acier(T, 0.9, "#5d6365")
    def co(T): al(T); coins_acier(T, 0.9, "#5d6365"); T.mettre(np.abs(T.rect(T.w / 2 - 1.2, 1.2, T.w / 2 + 1.2, 2.3, 0.3)) - 0.2, "#23272b", 1, haut=0.35, rond=0.12)
    c = (co, {"D": 4})
    with o.place(7.8, 0, 4.6): o.boite((-4.3, 0, -3.8), (4.3, 5.4, 3.8), None, "", a=(av1, {"D": 5.4}), g=c, d=c, h=(al, {"D": 3.4}))
    def ded(T): mousse(T, "#2f3436", 1.0); [(creuse(T, T.disque(0.95 + 1.2 * i, 0.95 + 1.25 * j, 0.42)), T.mettre(T.disque(0.95 + 1.2 * i, 0.95 + 1.25 * j, 0.42), ("#a5382b", "#3f7f9f", "#c9a22c", "#8a5a9a")[(i + 2 * j) % 4], 1, haut=0.6, rond=0.2), T.mettre(T.disque(0.85 + 1.2 * i, 0.85 + 1.25 * j, 0.14), "#e6e2d6", 0.8)) for i in range(5) for j in range(4) if (i, j) not in ((1, 1), (4, 2), (2, 3))]
    def dv(T): al(T); coins_acier(T, 0.8, "#5d6365"); danger_bio(T, T.w / 2, T.h_ * 0.55, 1.15); [T.mettre(T.rect(T.w * q - 0.45, 0.0, T.w * q + 0.45, 1.3, 0.1), "#4d5254", 1, haut=0.35, rond=0.1) for q in (0.22, 0.78)]
    with o.place(7.8, 5.4, 4.2, ry=3): coffre(o, 7.6, 3.4, 5.4, co, ded, 0.7, 0.8, 97, dv, lambda T: (mousse(T, "#33383a", 1.2), aplat(T, T.rect(1.0, 1.0, T.w - 1.0, 3.4, 0.05), "#ddd8c6"), lignes(T, 1.3, 1.3, T.w - 1.3, 3.2, 0.5, ENCRE, 0.85, 3, 0.16, 0)), al, 0.4, 4, 5.6)
    for i, (x, z, k) in enumerate(((5.4, 5.6, "#a5382b"), (9.6, 3.8, "#3f7f9f"), (7.8, 5.9, "#c9a22c"))):
      with o.si_ferme(): o.cylindre((x, 8.0, z), (0, 1, 0), [(0.36, 1.7), (0.36, 0)], 5, lambda T, k=k: (T.fond("#c3d0d2"), T.b.__iadd__(0.4), T.mettre(T.t - 0.55, k, 1), T.mettre(T.h_ - T.t - 0.6, "#7d2620", 0.9)), haut=avec(uni(k)), D=5, plein=False, cle="tube%d" % i)
    ajouree(o.plan([(6.6, 0.11, 8.8), (11.8, 0.11, 8.8), (11.8, 0.11, 11.9), (6.6, 0.11, 11.9)], lambda T: (flaque(T, "#5d2a26", 9034, 0.14, 0.42), eclats_verre(T, 9035, 7)), D=5, ao=0.1))


# ------------------------------------------------------------------------------------------------ vase d'azote
@meuble("t6_dewar_azote", (1, 2, 1), matiere="metal")
def t6_dewar_azote(o):
    """Réservoir d'azote liquide sur socle à roulettes : col givré, manomètre, flexible, boîte de glace ouverte devant."""
    N = 10; cx, cz = 7.4, 6.6
    def al(T): acier(T, "#a9adae", 9041, "t", 0.45); T.crasse(0.16, 9042)
    def flanc(T): al(T); T.mettre(np.abs(T.t - 0.5) - 0.12, "#6d7274", 0.8, haut=0.3) if T.h_ > 6 else None; T.mettre(T.h_ - T.t - 1.8, "#3b5a4a", 1) if T.h_ > 6 else None; T.mettre(np.abs(T.h_ - T.t - 1.8) - 0.12, "#23352b", 0.9) if T.h_ > 6 else None
    def giv(T): al(T); T.c = mel(T.c, hexa("#e6eef0"), 0.85 * lisse(0.35, 0.60, bruit3(T.P, 0.8, 9043, 3) + 0.25))
    o.cylindre((cx, 1.4, cz), (0, 1, 0), [(4.6, 11.0), (4.6, 0)], N, flanc, D=3.6); o.cylindre((cx, 12.4, cz), (0, 1, 0), [(1.7, 2.8), (3.6, 1.7), (4.6, 0)], N, giv, D=3.6); o.cylindre((cx, 15.2, cz), (0, 1, 0), [(1.45, 1.8), (1.45, 0)], 7, giv, D=4); o.cylindre((cx, 17.0, cz), (0, 1, 0), [(1.9, 0.9), (1.9, 0)], 8, avec(plastique, "#26292b", 9044, 0.3), haut=avec(plastique, "#33383a", 9045, 0.3), D=4)
    o.cylindre((cx, 0.7, cz), (0, 1, 0), [(5.2, 0.8), (5.2, 0)], N, avec(peinture, "#26292b", 9046, 0.4, 0.15), haut=avec(uni("#26292b")), D=2.6); [o.boite((x - 0.5, 0, z - 0.5), (x + 0.5, 0.8, z + 0.5), avec(uni("#17191a")), "agd", D=3, cle="rou") for x, z in ((cx - 3.6, cz - 2.4), (cx + 3.6, cz - 2.4), (cx - 2.6, cz + 3.8), (cx + 2.6, cz + 3.8))]
    def eti(T): vide(T); decoupe(T, uni("#ddd8c6"), T.rect(0.1, 0.1, T.w - 0.1, T.h_ - 0.1, 0.1)); T.mettre(T.rect(0.1, 0.1, T.w - 0.1, 1.9, 0.1), "#3f6f9f", 1); poch(T, "AZOTE", T.w / 2, 1.05, 1.35, "#e6e8e2", T.w - 0.7, 1.0); d = np.abs(T.s - T.w * 0.26) + np.abs(T.t - 3.5) - 1.15; T.mettre(d, "#3f8a5a", 1); T.mettre(np.maximum(np.abs(T.s - T.w * 0.26) - 0.3, np.abs(T.t - 3.5) - 0.5), "#17191a", 1); lignes(T, T.w * 0.5, 2.5, T.w - 0.5, T.h_ - 0.5, 0.5, ENCRE, 0.85, 3, 0.16, 0)
    ajouree(o.plan([(cx - 2.6, 10.4, cz + 4.62), (cx + 2.6, 10.4, cz + 4.62), (cx + 2.6, 5.4, cz + 4.62), (cx - 2.6, 5.4, cz + 4.62)], eti, D=5.4, ao=0.2)); ac = avec(acier, "#b9bcbe", 9047, "s", 0.5)
    for s in (-1, 1): ajouree(o.plan([(cx + s * 2.6, 16.6, cz + 1.6), (cx + s * 2.6, 16.6, cz - 1.6), (cx + s * 2.6, 13.0, cz - 1.6), (cx + s * 2.6, 13.0, cz + 1.6)], lambda T: (vide(T), decoupe(T, ac, np.abs(T.rect(0.3, 0.3, T.w - 0.3, T.h_ + 1, 0.8)) - 0.28)), ("anse", s), 5, double=True, ao=0.2))
    o.cylindre((cx + 1.3, 16.2, cz + 0.9), (0.4, 0.1, 1), [(0.85, 0.7), (0.85, 0)], 7, avec(uni("#33383a")), haut=lambda T: (T.fond("#26292b"), cadran(T, T.w / 2, T.h_ / 2, 0.66, 0.7)), D=5, plein=False, avant=(0, -1, 0))
    tuyau(o, [(cx - 1.3, 16.2, cz), (cx - 3.6, 16.7, cz + 0.8), (cx - 5.3, 13.6, cz + 2.0), (cx - 5.6, 7.6, cz + 3.0), (cx - 4.8, 2.2, cz + 4.4), (cx - 3.6, 0.45, cz + 6.0)], 0.36, avec(fonte, "#8d9294", 9048, 0.05), 5, 3)
    bl = lambda T: (T.fond("#dfe2de"), T.grain(0.06, 6, 9049, 2), T.ombre_bord(0.2, 0.4))
    with o.place(11.6, 0, 13.4, ry=-12): caisse = (bl, {"D": 3.6}); o.boite((-2.1, 0, -1.6), (2.1, 2.4, 1.6), None, "", a=caisse, g=caisse, d=caisse); bord_ouvert(o, -2.1, 2.1, -1.6, 1.6, 2.4, bl, 0.4, 3.6); o.plan([(-1.7, 1.8, -1.2), (1.7, 1.8, -1.2), (1.7, 1.8, 1.2), (-1.7, 1.8, 1.2)], lambda T: (T.fond("#c3d6dc"), T.c.__imul__((0.75 + 0.5 * bruit3(T.P, 2.2, 9050, 2))[..., None]), T.mettre(T.disque(1.1, 1.2, 0.35), "#a5382b", 1, haut=0.5), T.mettre(T.disque(2.2, 1.0, 0.35), "#3f7f9f", 1, haut=0.5)), D=5, ao=0.5)


# ------------------------------------------------------------------------------------------------ mallette blindée
@ouvrable("t6_mallette_ouverte", (1, 1, 1), matiere="metal")
def t6_mallette_ouverte(o):
    """Mallette rouge blindée ouverte : pistolet, silencieux et chargeurs dans la mousse découpée."""
    r = lambda T: blinde(T, "#8a2a22", 1, 0.55)
    def dv(T): r(T); T.mettre(np.abs(T.t - 0.22) - 0.18, "#8d9294", 0.9, haut=0.2); [T.mettre(T.rect(x - 0.8, 0.2, x + 0.8, 1.6, 0.1), "#a9adae", 1, haut=0.35, rond=0.12) for x in (2.2, T.w - 2.2)]; [T.mettre(T.disque(x, 1.05, 0.2), "#17191a", 1) for x in (2.2, T.w - 2.2)]; T.mettre(np.abs(T.rect(T.w / 2 - 1.7, 0.6, T.w / 2 + 1.7, 1.9, 0.4)) - 0.24, "#17191a", 1, haut=0.5, rond=0.15)
    def ded(T):
        mousse(T, "#23272a", 1.0); F = [(T.rect(1.0, 1.2, 6.4, 2.5, 0.15), "#2f3335"), (T.poly([(1.0, 2.3), (2.9, 2.3), (2.5, 5.2), (0.7, 5.2)]), "#26292b"), (T.rect(6.3, 1.45, 9.4, 2.35, 0.15), "#3b4043")]; d0 = np.minimum.reduce([d for d, c in F]); creuse(T, d0)
        for d, c in F: T.mettre(d, c, 1, haut=0.6, rond=0.3, brillant=0.5)
        T.mettre(T.rect(1.2, 1.35, 6.2, 1.6), "#7b8184", 0.7); T.mettre(np.abs(T.disque(3.5, 3.1, 0.6)) - 0.14, "#2f3335", 1, haut=0.4)
        for i in range(3): d = T.rect(5.0 + 1.6 * i, 3.4, 6.0 + 1.6 * i, 6.0, 0.1); creuse(T, d); T.mettre(d, "#33383a", 1, haut=0.5, rond=0.2, brillant=0.4); T.mettre(T.rect(5.15 + 1.6 * i, 3.45, 5.85 + 1.6 * i, 3.9), LAITON_C, 1, haut=0.55)
    with o.place(8.2, 0, 5.8, ry=-1): coffre(o, 11.2, 2.2, 7.2, r, ded, 0.5, 0.9, 96, dv, lambda T: (mousse(T, "#2b2f32", 1.3), aplat(T, -T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6), "#8a2a22")), r, 0.45, 4, 5.4)
    with o.place(11.6, 0.3, 10.8, ry=30): MI.chargeur(o)


# ------------------------------------------------------------------------------------------------ caisses scellées
@ouvrable("t6_caisse_scellee", (1, 1, 1), matiere="metal")
def t6_caisse_scellee(o):
    """Deux caisses noires sous scellés rouges, bandes de danger, marquage confidentiel, cadenas à code."""
    n = lambda T: blinde(T, ANTHR, 2)
    def cote(T): n(T); coins_acier(T, 1.0, "#5d6365"); T.mettre(np.abs(T.rect(T.w / 2 - 1.4, T.h_ * 0.42, T.w / 2 + 1.4, T.h_ * 0.42 + 1.2, 0.3)) - 0.22, "#101213", 1, haut=0.4, rond=0.12)
    def dv(txt, h_):
        def f(T): n(T); T.mettre(np.abs(T.t - T.h_ * 0.24) - 0.09, "#0c0d0e", 0.95, haut=-0.2); [bandes_dgr(T, x, T.h_ * 0.30, x + 1.5, T.h_ - 0.3, "#d6d0c0", "#8a2a22", 1.7) for x in (0.3, T.w - 1.8)]; poch(T, txt, T.w / 2, T.h_ * 0.62, h_, "#b0382e", T.w - 5.0, 0.97); [(T.mettre(T.rect(T.w * q - 0.6, 0.2, T.w * q + 0.6, T.h_ * 0.44, 0.1), "#8d9294", 1, haut=0.4, rond=0.12), T.mettre(T.rect(T.w * q - 0.22, T.h_ * 0.30, T.w * q + 0.22, T.h_ * 0.30 + 0.9, 0.1), "#a5281e", 1, haut=0.6)) for q in (0.28, 0.72)]
        return f
    def des(T): n(T); [T.mettre(np.abs(T.s - T.w * q) - 0.5, "#3a3f43", 1, haut=0.3, rond=0.15) for q in (0.2, 0.8)]; poussiere(T, 0.22, 9061)
    for x, y, z, w, h, p, a, t, k in ((8.4, 0.6, 5.4, 14.2, 6.0, 8.6, 0, "CONFIDENTIEL", 1.25), (8.2, 6.6, 5.2, 11.0, 4.0, 6.4, 5, "SCELLÉ", 1.3)):
        with o.place(x, y, z, ry=a):
            c = (cote, {"D": 4}); B_ = o.boite((-w / 2, 0, -p / 2), (w / 2, h, p / 2), None, "", a=(dv(t, k), {"D": 5.4}), g=c, d=c, h=(des, {"D": 3.6}))
            if y > 1: couvercle_leve(o, B_["h"], -w / 2, w / 2, -p / 2, p / 2, h, n, -62, 3.0, fond_fouille("#17191a", 9063, 2, "#b0382e"))
    for x in (2.6, 12.0): o.boite((x, 0, 1.4), (x + 2.0, 0.6, 9.4), avec(caoutchouc, "#17191a", 9062), "agd", D=3, cle="pat")
    fil(o, [(4.6, 4.6, 9.75), (5.4, 2.6, 9.95), (5.2, 1.4, 9.9)], 0.07, avec(uni("#c9cdcd")), 3, 3)
    with o.si_ferme(): o.boite((4.7, 0.7, 9.75), (5.7, 1.5, 10.1), avec(uni("#a5281e")), "agdh", D=5)


# ------------------------------------------------------------------------------------------------ poste de sécurité
@meuble("t6_poste_securite", (2, 1, 1), matiere="metal")
def t6_poste_securite(o):
    """Bureau de surveillance : trois écrans de caméras, pupitre, talkie-walkie, tiroir forcé et dossiers."""
    n = lambda T: blinde(T, "#33383c", 3, 0.3); x0, x1, z0, z1, H = 1.0, 30.4, 0.6, 11.6, 13.0
    o.boite((x0, H, z0), (x1, H + 0.9, z1), avec(stratifie, "#3a3f43", "#2b2f32", 9071, contraste=0.2), "agdr", D=3, h=(lambda T: (stratifie(T, "#4a5054", "#3a3f43", 9071, contraste=0.25), poussiere(T, 0.2, 9072)), {"D": 2.8}), b=(avec(uni("#17191a")), {"D": 1}))
    c = (n, {"D": 2.8}); o.boite((x0 + 0.4, 0, z0 + 0.4), (x0 + 1.3, H, z1 - 0.6), None, "", a=c, g=c, d=c); o.boite((x0 + 1.3, 5.0, z0 + 0.6), (20.6, H, z0 + 1.2), n, "a", D=2.4)
    def fac(T): n(T); h = T.h_ / 3; [(T.mettre(np.abs(T.rect(0.35, h * i + 0.3, T.w - 0.35, h * (i + 1) - 0.2, 0.1)) - 0.09, "#101213", 0.9, haut=-0.2), T.mettre(T.rect(T.w / 2 - 1.4, h * i + 1.2, T.w / 2 + 1.4, h * i + 1.8, 0.1), "#8d9294", 1, haut=0.4, rond=0.12)) for i in (1, 2)]; T.mettre(T.rect(0.35, 0.3, T.w - 0.35, h - 0.2), "#0c0d0e", 1, haut=-0.3)
    o.boite((20.6, 0, z0 + 0.4), (29.8, H, z1 - 0.6), None, "", a=(fac, {"D": 4}), g=c, d=c)
    with o.place(25.2, 8.8, z1 - 0.6): o.boite((-4.1, 0, 0), (4.1, 3.4, 3.6), n, "gd", D=3, a=(lambda T: (n(T), T.mettre(T.rect(T.w / 2 - 1.4, 1.2, T.w / 2 + 1.4, 1.8, 0.1), "#8d9294", 1, haut=0.4, rond=0.12)), {"D": 4})); bord_ouvert(o, -4.1, 4.1, 0, 3.6, 3.4, n, 0.35, 3); o.plan([(-3.75, 2.6, 0.1), (3.75, 2.6, 0.1), (3.75, 2.6, 3.25), (-3.75, 2.6, 3.25)], lambda T: (T.fond("#17191a"), [T.mettre(T.rect(0.4 + 1.3 * i, 0.3, 1.5 + 1.3 * i, T.h_ - 0.3), ("#b58a4c", "#c9b77a", "#8a3a2c")[i % 3], 1, haut=0.3) for i in range(4)], T.mettre(T.rect(5.8, 0.5, 7.0, 2.4, 0.2), "#26292b", 1, haut=0.5)), D=5, ao=0.6)
    cq = avec(plastique, "#1d2022", 9073, 0.35)
    def ecr(k):
        def f(T):
            cq(T); T.mettre(T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.45, 0.05), "#0d1210", 1, haut=-0.1); u, v = (T.w - 0.9) / 2, (T.h_ - 1.0) / 2
            for i in range(2):
                for j in range(2):
                    x, y = 0.45 + u * i, 0.45 + v * j; d = T.rect(x + 0.08, y + 0.08, x + u - 0.08, y + v - 0.08); s_ = (i + 2 * j + k) % 4; T.mettre(d, "#2b3a33", 1)
                    if s_ == 3: T.c = np.where((d < 0)[..., None], T.c * (0.6 + 0.9 * bruit3(P3(T.s * 5, T.t * 5, k), 1, 9075, 1))[..., None], T.c); continue
                    T.mettre(np.maximum(d, T.poly([(x, y + v), (x + u * 0.38, y + v * 0.45), (x + u * 0.62, y + v * 0.45), (x + u, y + v)])), "#5a7263", 1); T.mettre(np.maximum(d, np.minimum(T.rect(x + u * 0.40, y + v * 0.12, x + u * 0.60, y + v * 0.45), T.rect(x + u * (0.12 + 0.3 * s_), y + v * 0.5, x + u * (0.24 + 0.3 * s_), y + v * 0.92))), "#17211c", 0.9)
            T.mettre(T.disque(T.w - 0.6, T.h_ - 0.22, 0.1), "#58d060", 1)
        return f
    for i, (x, z, a) in enumerate(((5.6, 4.0, 14), (12.4, 3.2, 0), (19.2, 4.0, -14))):
        with o.place(x, H + 0.9, z, ry=a): o.boite((-3.0, 1.0, -0.35), (3.0, 4.9, 0.35), cq, "gdhr", D=3.4, a=(ecr(i), {"D": 5.4})); o.boite((-0.4, 0.2, -0.5), (0.4, 1.0, 0.1), cq, "agd", D=3, cle="col"); o.boite((-1.4, 0, -0.9), (1.4, 0.2, 0.9), cq, "agdh", D=3, cle="soc")
    with o.place(12.2, H + 0.9, 8.0, ry=2): o.boite((-3.4, 0, -1.2), (3.4, 0.5, 1.2), cq, "agd", D=3.6, h=(lambda T: (cq(T), T.mettre(np.maximum(T.rect(0.3, 0.3, T.w - 0.3, T.h_ - 0.3), np.minimum(np.abs((T.s / 0.5) % 1 - 0.5), np.abs((T.t / 0.5) % 1 - 0.5)) * 0.5 - 0.42 * 0.5), "#6d7376", 0.95)), {"D": 6}))
    with o.place(24.6, H + 0.9, 4.0, ry=-16): o.boite((-0.7, 0, -0.45), (0.7, 2.6, 0.45), cq, "gdhr", D=4.4, a=(lambda T: (cq(T), T.mettre(T.rect(0.25, 0.3, T.w - 0.25, 0.9), "#3f5a4a", 1), [T.mettre(np.abs(T.t - 1.3 - 0.25 * i) - 0.06 + 9 * (np.abs(T.s - T.w / 2) > 0.4), "#4d5254", 1) for i in range(4)]), {"D": 7})); o.boite((-0.5, 2.6, -0.2), (-0.2, 4.4, 0.1), cq, "agdr", D=3.6)
    with o.place(27.6, H + 0.9, 7.4, ry=20): o.cylindre((0, 0, 0), (0, 1, 0), [(0.75, 1.5), (0.7, 0)], 6, avec(peinture, "#7d2620", 9077, 0.1, 0.1), haut=avec(uni("#24190f")), D=4.4, plein=False)
    with o.place(20.4, H + 0.9, 8.2, ry=-24): o.boite((-1.7, 0, -2.1), (1.7, 0.4, 2.1), avec(papier, "#b58a4c"), "agd", D=3.6, h=(lambda T: (papier(T, "#b58a4c", 9078, 0.25), T.mettre(T.rect(0.6, 0.7, T.w - 0.6, 1.9), "#ddd8c6", 1), T.mettre(np.abs(T.rect(0.7, 2.4, T.w - 0.7, 3.3)) - 0.08, "#a5281e", 0.9)), {"D": 5}))


# ------------------------------------------------------------------------------------------------ capsule d'échantillons
@meuble("t6_capsule_echantillons", (1, 1, 1), matiere="metal")
def t6_capsule_echantillons(o):
    """Capsule d'acier boulonnée sur son berceau : hublot sur les échantillons, manomètre, signe biologique."""
    N = 10; cy, cz = 5.8, 5.6
    def corps(T): acier(T, "#a5a9a8", 9091, "s", 0.45); T.crasse(0.18, 9092); [T.mettre(np.abs(T.t - q) - 0.10, "#6d7274", 0.7, haut=0.3) for q in (1.0, T.h_ - 1.0)]
    o.cylindre((1.8, cy, cz), (1, 0, 0), [(3.6, 11.4), (3.6, 0)], N, corps, D=3.6, garder=lambda k: k != 0)
    # panneau avant : signe et texte
    def pan_(T): acier(T, "#a5a9a8", 9091, "s", 0.45); T.crasse(0.18, 9092); danger_bio(T, 2.0, T.h_ / 2, 0.95, "#17191a"); T.mettre(T.rect(3.6, T.h_ / 2 - 0.75, T.w - 1.0, T.h_ / 2 + 0.75, 0.05), "#c9a22c", 1); poch(T, "SPÉCIMEN", (3.6 + T.w - 1.0) / 2, T.h_ / 2, 1.15, ENCRE, T.w - 5.0, 1.0)
    c = math.cos(math.pi / N) * 3.6; h = 2 * math.sin(math.pi / N) * 3.6; o.plan([(1.8, cy + h / 2, cz + c), (13.2, cy + h / 2, cz + c), (13.2, cy - h / 2, cz + c), (1.8, cy - h / 2, cz + c)], pan_, D=5.6)
    ac = avec(acier, "#8d9294", 9093, "s", 0.45)
    def bout(T): ac(T); [T.mettre(T.disque(T.w / 2 + 3.6 * math.cos(k * math.pi / 5), T.h_ / 2 + 3.6 * math.sin(k * math.pi / 5), 0.34), "#4d5254", 1, haut=0.4, rond=0.15) for k in range(10)]; T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 2.6)) - 0.14, "#5d6365", 0.8, haut=0.25); T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 1.1)) - 0.24, "#33383a", 1, haut=0.5, rond=0.15)
    for x in (0.8, 13.2): o.cylindre((x, cy, cz), (1, 0, 0), [(4.3, 1.0), (4.3, 0)], N, ac, haut=bout if x > 5 else ac, bas=bout if x < 5 else ac, D=4, cle="bride%d" % (x > 5))
    # hublot
    o.boite((4.6, cy + 3.0, cz - 1.9), (10.4, cy + 4.2, cz + 1.9), avec(peinture, "#26292b", 9094, 0.35, 0.12), "agdr", D=4, h=(lambda T: (peinture(T, "#26292b", 9094, 0.35, 0.12), T.mettre(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6, 0.4), "#1d3a34", 1, haut=-0.3), [T.mettre(T.rect(1.0 + 0.85 * i, 1.0, 1.5 + 0.85 * i, T.h_ - 1.0, 0.2), ("#7fb06a", "#a5382b", "#c9a22c", "#7fb06a", "#3f7f9f")[i], 1, haut=0.2, rond=0.2) for i in range(5)], T.mettre(T.trait(1.0, T.h_ - 1.2, 2.4, 0.9, 0.24), "#c9dde2", 0.7), [T.vis(x, y, 0.2, "#8d9294") for x in (0.35, T.w - 0.35) for y in (0.35, T.h_ - 0.35)]), {"D": 6}))
    o.cylindre((12.0, cy + 3.4, cz + 0.6), (0, 0.5, 1), [(0.9, 0.8), (0.9, 0)], 7, avec(uni("#26292b")), haut=lambda T: (T.fond("#26292b"), cadran(T, T.w / 2, T.h_ / 2, 0.7, 0.85)), D=5, plein=False, avant=(0, 1, -0.5))
    be = avec(peinture, "#33383a", 9095, 0.55, 0.15)
    for x in (3.4, 10.2): o.boite((x, 0.8, 2.2), (x + 1.6, 3.0, 9.0), be, "agdh", D=3.4, cle="berc")
    for z in (2.0, 8.0): o.boite((1.6, 0, z), (13.6, 0.8, z + 1.4), be, "agdh", D=3, cle="long")


# ------------------------------------------------------------------------------------------------ station satellite
@meuble("t6_station_satellite", (1, 1, 1), matiere="metal")
def t6_station_satellite(o):
    """Station satellite de campagne : valise à écran, parabole pliante sur trépied, batterie et câble."""
    def ecr(T): noir_p(T); T.mettre(T.rect(0.9, 0.7, T.w - 0.9, T.h_ - 1.2, 0.1), "#0f1a16", 1, haut=-0.1); T.mettre(np.maximum(T.rect(1.1, 0.9, T.w - 1.1, T.h_ - 1.4), np.abs(T.t - T.h_ * 0.42 - 0.9 * np.sin(T.s * 1.1)) - 0.08), "#8fd08a", 0.9); T.mettre(np.maximum(T.rect(1.1, 0.9, T.w - 1.1, T.h_ - 1.4), np.minimum(np.abs((T.s / 1.2) % 1 - 0.5), np.abs((T.t / 1.2) % 1 - 0.5)) * 1.2 - 0.025), "#2f5a44", 0.8); fissure(T, T.w * 0.70, T.h_ * 0.35, 9101, 7, 3.0, "#9fb4b0", 1)
    def cla(T): noir_p(T); T.mettre(T.rect(0.7, 0.6, T.w - 0.7, 3.1, 0.1), "#33383a", 1); T.mettre(np.maximum(T.rect(0.8, 0.7, T.w - 0.8, 3.0), np.minimum(np.abs((T.s / 0.55) % 1 - 0.5), np.abs((T.t / 0.55) % 1 - 0.5)) * 0.55 - 0.23), "#8d9294", 0.95, haut=0.2); [T.mettre(T.disque(1.4 + 1.1 * i, 4.2, 0.36), "#17191a", 1, haut=0.5, rond=0.2) for i in range(4)]; voyant(T, T.w - 1.6, 4.2, 0.24, "#58d060"); T.mettre(T.rect(T.w - 3.4, 3.8, T.w - 2.3, 4.6), "#c9a22c", 1)
    def dv(T): noir_p(T); coins_acier(T, 0.9, "#5d6365"); T.mettre(np.abs(T.rect(T.w / 2 - 1.6, 0.9, T.w / 2 + 1.6, 2.1, 0.4)) - 0.22, "#4d5254", 1, haut=0.4, rond=0.12)
    with o.place(5.8, 0, 6.8, ry=5): coffre(o, 8.8, 3.6, 7.0, noir_p, cla, 0.35, 0.8, 101, dv, ecr, noir_p, 0.45, 4, 5.6)
    gr = avec(peinture, "#8d918c", 9103, 0.35, 0.15); n = avec(peinture, "#33383a", 9104, 0.4, 0.12); C = np.array((12.4, 5.6, 6.4))
    for q in ((10.4, 0, 4.2), (14.8, 0, 4.4), (12.8, 0, 9.4)): o.barre(q, tuple(C), 0.45, 0.45, n, "ahr", D=3.4, cle="pied")
    with o.place(12.4, 7.4, 6.8, rx=-34, ry=-14):
        def par(T): gr(T); q = T.disque(T.w / 2, T.h_ / 2, 0); T.mettre(np.where(q > 0.7, np.abs(((np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2) / (2 * math.pi)) * 8) % 1 - 0.5) * q * 0.7 - 0.10, 9), "#6d716c", 0.8, haut=-0.2); T.c *= (0.80 + 0.10 * q)[..., None]; T.mettre(np.abs(q - 3.0) - 0.14, "#5d615c", 0.9)
        o.cylindre((0, 0, -0.9), (0, 0, 1), [(3.3, 1.1), (1.2, 0)], 8, gr, D=3.4, avant=(0, -1, 0)); o.bouchon([(3.3 * math.sin(2 * math.pi * (k + 0.5) / 8), 3.3 * math.cos(2 * math.pi * (k + 0.5) / 8), 0.2) for k in range(8)], par, D=4.6); tube(o, (0, -2.6, 0.3), (0, 0.3, 2.6), 0.16, n, 4, 3.4); o.boite((-0.5, 0.0, 2.2), (0.5, 0.9, 3.2), n, "agdhb", D=4.4)
    v = lambda T: (peinture(T, "#5d6444", 9106, 0.45, 0.2), T.ombre_bord(0.12, 0.3))
    with o.place(5.6, 0, 13.2, ry=-8): o.boite((-2.2, 0, -1.4), (2.2, 2.4, 1.4), v, "gdh", D=4, a=(lambda T: (v(T), T.mettre(T.rect(0.5, 0.35, T.w - 0.5, 2.05, 0.05), "#c9b77a", 1), T.texte("28V", T.w / 2, 1.2, 1.35, ENCRE, force=1.0)), {"D": 5.6}))
    fil(o, [(7.8, 1.0, 13.0), (10.6, 0.22, 12.0), (13.2, 0.22, 9.8), (12.4, 4.4, 6.6)], 0.18, avec(caoutchouc, "#1d1f21", 9107), 3, 2.4)


# ------------------------------------------------------------------------------------------------ missile
@ouvrable("t6_caisse_missiles", (2, 1, 1), matiere="metal")
def t6_caisse_missiles(o):
    """Conteneur de missile : couvercle glissé, engin blanc à bandes couché dans son berceau, sangles rouges."""
    n = lambda T: blinde(T, "#3b423c", 4, 0.45); x0, x1, z0, z1, H = 0.4, 31.6, 0.8, 9.8, 5.6
    def cote(T): n(T); coins_acier(T, 1.0, "#5d6365"); T.mettre(np.abs(T.rect(T.w / 2 - 1.5, 1.6, T.w / 2 + 1.5, 2.8, 0.4)) - 0.22, "#101213", 1, haut=0.4, rond=0.12)
    def dv(T): n(T); [T.mettre(np.abs(T.s - T.w * q) - 0.5, "#4a524b", 1, haut=0.3, rond=0.15) for q in (0.06, 0.24, 0.76, 0.94)]; bandes_dgr(T, T.w * 0.62, T.h_ - 1.4, T.w * 0.75, T.h_ - 0.4); T.texte("MISSILE", T.w * 0.44, T.h_ * 0.46, 1.9, JAUNE_M, force=0.95); T.mettre(T.rect(T.w * 0.63, 0.7, T.w * 0.74, 3.2, 0.05), "#ddd8c6", 1); T.mettre(T.rect(T.w * 0.63, 0.7, T.w * 0.74, 1.4), "#a5281e", 1); lignes(T, T.w * 0.64, 1.7, T.w * 0.73, 3.0, 0.42, ENCRE, 0.85, 3, 0.14, 0); [T.mettre(T.rect(T.w * q - 0.6, 0, T.w * q + 0.6, 1.6, 0.1), "#8d9294", 1, haut=0.35, rond=0.12) for q in (0.15, 0.85)]
    c = (cote, {"D": 3.8}); o.boite((x0, 0.6, z0), (x1, H + 0.6, z1), None, "", a=(dv, {"D": 4.4}), g=c, d=c); [o.boite((x, 0, 1.4), (x + 2.2, 0.6, 9.2), avec(uni("#17191a")), "agd", D=2.4, cle="pat") for x in (3.0, 26.8)]; y = H + 0.6; bord_ouvert(o, x0, x1, z0, z1, y, n, 0.6, 3)
    def ded(T):
        mousse(T, "#2a2e2f", 1.2); m = T.h_ / 2; d = np.minimum(T.rect(5.4, m - 1.6, T.w - 0.8, m + 1.6), T.poly([(5.5, m - 1.6), (5.5, m + 1.6), (1.6, m + 0.3), (1.6, m - 0.3)])); creuse(T, d); T.mettre(d, "#cfd0c6", 1, haut=0.9, rond=1.1, brillant=0.3); T.mettre(np.maximum(d, T.s - 3.4), "#33383a", 1); [T.mettre(np.maximum(d, np.abs(T.s - x) - 0.45), c_, 1) for x, c_ in ((7.4, "#c9a22c"), (9.0, "#7a4a2c"), (15.4, "#26292b"))]; T.texte("AM-9", 12.2, m, 1.2, "#33383a", force=0.95)
        for x in (10.6, T.w - 4.6): T.mettre(T.poly([(x, m - 1.5), (x + 2.6, m - 1.5), (x + 2.6, m - 3.0), (x + 1.4, m - 3.0)]), "#a9aca6", 1, haut=0.5); T.mettre(T.poly([(x, m + 1.5), (x + 2.6, m + 1.5), (x + 2.6, m + 3.0), (x + 1.4, m + 3.0)]), "#a9aca6", 1, haut=0.5)
        T.mettre(np.maximum(d, np.abs(T.t - m + 0.7) - 0.12), "#eceee8", 0.7); T.ombre_bord(0.3, 0.7)
    creux(o, x0 + 0.6, x1 - 0.6, z0 + 0.6, z1 - 0.6, y, 1.0, assombri(n, 0.6), ded, 4, 0.5, 2.2, lambda T: (mousse(T, "#2a2e2f", 1.2), creuse(T, T.rect(1.6, T.h_ / 2 - 1.6, T.w - 0.8, T.h_ / 2 + 1.6, 1.2)), T.ombre_bord(0.35, 0.9)))
    cv = lambda T: (n(T), [T.mettre(np.abs(T.s - T.w * q) - 0.5, "#4a524b", 1, haut=0.3, rond=0.15) for q in (0.08, 0.5, 0.92)], poussiere(T, 0.22, 9112))
    with o.place(24.4, y + 0.05, 5.0, ry=-4): o.boite((-8.6, 0, -4.3), (7.0, 0.9, 4.2), n, "agdr", D=3, h=(cv, {"D": 3}), b=(assombri(n, 0.45), {"D": 1}))
    ro = lambda T: (tissu(T, "#8a2a22", 9113, 0.03, 0.05, 0.3), T.mettre(np.abs(T.s - T.w / 2) - 0.08, "#5a1a15", 0.8))
    with o.si_ferme(): [bande(o, [(x, y + 0.06, z1 - 1.0), (x, y + 0.06, z1 + 0.1), (x + 0.2, 0.7, z1 + 0.18)], 1.1, ro, 4, cle="sangler") for x in (3.4, 14.2)]


# ------------------------------------------------------------------------------------------------ grand coffre-fort
def facade_ouverte(o, x0, x1, y0, y1, z, zf, cadre, dedans, m=0.8, D=3, etageres=0):
    """Conteneur fouillé dont la porte était close : la façade (plan z) devient un cadre de « m » de large ; derrière, le caisson vide jusqu'à zf et ses tablettes."""
    a, d, b, h = x0 + m, x1 - m, y0 + m, y1 - m
    def fr(T): cadre(T); k = T.rect(m, m, T.w - m, T.h_ - m); T.mettre(np.abs(k) - 0.14, "#101213", 0.85); T.a = np.where(k < 0, 0.0, 1.0)
    ajouree(o.plan([(x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z)], fr, D=D)); cavite(o, a, b, zf, d, h, z, dedans, "gdhb", 2, 0.6); o.plan([(a, h, zf), (d, h, zf), (d, b, zf), (a, b, zf)], assombri(dedans, 0.8), D=2.4, ao=0.65)
    for i in range(1, etageres + 1): y = b + (h - b) * i / (etageres + 1); o.boite((a, y - 0.4, zf), (d, y, z - 0.6), assombri(dedans, 0.8), "a", D=3, cle="eta_o", h=(dedans, {"D": 2.6}))


@ouvrable("t6_coffre_fort_grand", (1, 2, 1), matiere="metal")
def t6_coffre_fort_grand(o):
    """Grand coffre-fort forcé : porte épaisse entrouverte, volant et cadran, liasses, lingots et dossiers sur les étagères."""
    n = lambda T: blinde(T, "#2c3034", 5, 0.5); x0, x1, z0, z1, H = 1.2, 14.2, 0.6, 7.8, 23.6
    c = (n, {"D": 2.8}); o.boite((x0, 0, z0), (x1, H, z1), None, "", g=c, d=(n, {"D": 2.8}), h=(n, {"D": 2.6})); m = (x0 + x1) / 2
    with o.place(m, 0, z1, rx=90): bord_ouvert(o, x0 - m, x1 - m, -H, 0, 0, lambda T: (n(T), T.mettre(np.abs(T.rect(0.9, 0.9, T.w - 0.9, T.h_ - 0.9)) - 0.14, "#8d9294", 0.8)), 1.1, 3.4)
    it = lambda T: (peinture(T, "#6d5a48", 9121, 0.1, 0.2), T.ombre_bord(0.3, 0.8)); a, d, y0, y1, zf = x0 + 1.1, x1 - 1.1, 1.1, H - 1.1, 2.8; cavite(o, a, y0, zf, d, y1, z1, it, "gdhb", 2, 0.6); h = (y1 - y0) / 4
    def fond_(T):
        it(T); w = T.w
        for i in range(4):
            y = h * (i + 1) - 0.4
            if i == 0: [T.mettre(T.rect(0.4 + 1.25 * k, y - 3.2 + 0.3 * (k % 2), 1.5 + 1.25 * k, y), ("#8a3a2c", "#3f5a4a", "#b58a4c", "#33383a")[k % 4], 1, haut=0.5, rond=0.15) for k in range(7)]; [T.mettre(T.rect(0.6 + 1.25 * k, y - 2.4, 1.3 + 1.25 * k, y - 1.6), "#ddd8c6", 0.9) for k in range(7)]
            if i == 1: [(T.mettre(T.rect(0.5 + 2.4 * k, y - 0.95 * (r + 1), 2.7 + 2.4 * k, y - 0.95 * r - 0.08), "#8f9d78", 1, haut=0.4, rond=0.1), T.mettre(T.rect(1.4 + 2.4 * k, y - 0.95 * (r + 1), 1.8 + 2.4 * k, y - 0.95 * r - 0.08), "#d9cfa8", 1, haut=0.45)) for k in range(4) for r in range((3, 2, 3, 1)[k])]
            if i == 2: [(T.mettre(T.poly([(0.7 + 2.3 * k + 1.1 * (r % 2), y - 1.05 * (r + 1) + 0.1), (2.5 + 2.3 * k + 1.1 * (r % 2), y - 1.05 * (r + 1) + 0.1), (2.75 + 2.3 * k + 1.1 * (r % 2), y - 1.05 * r), (0.45 + 2.3 * k + 1.1 * (r % 2), y - 1.05 * r)]), "#c39a37", 1, haut=0.5, rond=0.2, brillant=0.7), T.mettre(T.rect(1.0 + 2.3 * k + 1.1 * (r % 2), y - 1.05 * r - 0.75, 2.2 + 2.3 * k + 1.1 * (r % 2), y - 1.05 * r - 0.45), "#e0c060", 0.9)) for r in range(3) for k in range(4 - r)]
            if i == 3: T.mettre(T.rect(0.6, y - 2.6, 5.0, y, 0.2), "#4a2c19", 1, haut=0.5, rond=0.2); T.mettre(T.rect(2.3, y - 1.8, 3.3, y - 0.9), "#b99a4e", 1, haut=0.6); T.mettre(T.rect(6.0, y - 1.6, 9.8, y, 0.1), "#8d9294", 1, haut=0.5); T.mettre(T.rect(7.4, y - 1.1, 8.4, y - 0.6), "#4d5254", 1)
    with o.si_ferme(): o.plan([(a, y1, zf), (d, y1, zf), (d, y0, zf), (a, y0, zf)], fond_, D=5, ao=0.65)
    with o.si_ouvert(): o.plan([(a, y1, zf), (d, y1, zf), (d, y0, zf), (a, y0, zf)], assombri(it, 0.8), D=2.6, ao=0.65)
    for i in range(1, 4): o.boite((a, y0 + h * i - 0.4, zf), (d, y0 + h * i, z1 - 0.6), avec(peinture, "#5a4a3a", 9122, 0.1, 0.2), "a", D=3, cle="eta", h=(it, {"D": 2.6}))
    with o.si_ferme(), o.place(6.0, y0 + h * 2, 6.2, ry=12): SE.lingots(o)
    # porte
    W_, e = x1 - x0 - 1.4, 1.9
    def po(T): n(T); T.mettre(np.abs(T.rect(0.9, 0.9, T.w - 0.9, T.h_ - 0.9, 0.2)) - 0.12, "#101213", 0.9, haut=-0.25); x, y = T.w * 0.46, T.h_ * 0.50; q = T.disque(x, y, 0); T.mettre(np.abs(q - 1.75) - 0.24, "#a9adae", 1, haut=0.6, rond=0.18); [T.mettre(T.trait(x, y, x + 1.7 * math.cos(k * 1.257), y + 1.7 * math.sin(k * 1.257), 0.32), "#a9adae", 1, haut=0.55, rond=0.12) for k in range(5)]; T.mettre(q - 0.5, "#6d7274", 1, haut=0.7); cadran(T, x, T.h_ * 0.30, 1.15, 0.4, "#ddd8c6"); T.mettre(T.rect(x - 2.4, T.h_ * 0.14, x + 2.4, T.h_ * 0.19, 0.1), "#b99a4e", 1, haut=0.2, rond=0.1); impacts(T, 3, 9123, 2.4, 0.3)
    def pi(T): it(T); T.mettre(np.abs(T.rect(1.0, 1.0, T.w - 1.0, T.h_ - 1.0, 0.1)) - 0.14, "#8d9294", 0.9); [T.mettre(np.abs(T.t - T.h_ * q) - 0.24, "#8d9294", 1, haut=0.4) for q in (0.25, 0.5, 0.75)]
    with o.refait(), o.place(x1 - 0.7, 0.8, z1 + 0.1, ry=o.ouv(37, 86)): o.boite((-W_, 0, 0), (0, H - 1.6, e), None, "", a=(po, {"D": 4}), r=(pi, {"D": 2.4}), g=(lambda T: (acier(T, "#8d9294", 9124, "s", 0.45), [T.mettre(T.disque(T.w / 2, T.h_ * (0.12 + 0.19 * i), 0.5), "#4d5254", 1, haut=0.6, rond=0.2) for i in range(5)]), {"D": 4}), h=(n, {"D": 2.6}), d=(n, {"D": 2.4}))
    ajouree(o.plan([(1.6, 0.12, 9.6), (6.8, 0.12, 9.6), (6.8, 0.12, 13.4), (1.6, 0.12, 13.4)], lambda T: (vide(T), [decoupe(T, lambda L: (L.fond("#93a07d"), L.mettre(np.abs(L.disque(x, y, 0.5)) - 0.1, "#5b6a4a", 0.8)), np.maximum(np.abs((T.s - x) * math.cos(a_) + (T.t - y) * math.sin(a_)) - 1.0, np.abs(-(T.s - x) * math.sin(a_) + (T.t - y) * math.cos(a_)) - 0.5)) for x, y, a_ in ((1.4, 0.9, 0.3), (3.6, 1.6, -0.6), (1.7, 2.9, 1.1))]), D=5, ao=0.2))


# ------------------------------------------------------------------------------------------------ armoire forte
@ouvrable("t6_armoire_forte", (1, 2, 1), matiere="metal")
def t6_armoire_forte(o):
    """Armoire forte rouge sombre à clavier : porte griffée au pied-de-biche, consigne, voyant ; l'outil est resté au sol."""
    r = lambda T: blinde(T, ROUGE_F, 6, 0.6); x0, x1, z0, z1, H = 1.8, 15.0, 0.8, 10.2, 25.2
    def cote(T): r(T); [T.mettre(np.abs(T.rect(1.0, T.h_ * a, T.w - 1.0, T.h_ * b, 0.2)) - 0.12, "#4a1512", 0.8, haut=-0.25) for a, b in ((0.05, 0.47), (0.53, 0.95))]
    c = (cote, {"D": 3}); o.boite((x0, 0.6, z0), (x1, H, z1), None, "", a=o.ouv((r, {"D": 2}), None), g=c, d=c, h=(r, {"D": 2.6})); o.boite((x0 + 0.5, 0, z0 + 0.5), (x1 - 0.5, 0.6, z1 - 0.5), avec(uni("#17191a")), "agd", D=2)
    def po(T):
        r(T); T.mettre(np.abs(T.rect(0.8, 0.8, T.w - 0.8, T.h_ - 0.8, 0.2)) - 0.14, "#2b0d0b", 0.95, haut=-0.3); T.mettre(np.abs(T.rect(2.0, 2.0, T.w - 2.0, T.h_ * 0.30, 0.2)) - 0.10, "#4a1512", 0.8, haut=-0.2); T.mettre(T.rect(2.6, 2.6, T.w - 2.6, T.h_ * 0.30 - 0.6, 0.05), "#ddd8c6", 1); T.mettre(T.rect(2.6, 2.6, T.w - 2.6, 4.3), "#a5281e", 1); poch(T, "ACCÈS", T.w / 2, 3.45, 1.15, "#e6e6de", T.w - 6.0, 1.0); poch(T, "RÉSERVÉ", T.w / 2, 5.5, 1.2, ENCRE, T.w - 6.0, 1.0)
        digicode(T, T.w * 0.74, T.h_ * 0.46, 2.3, 3.8, "- - -", "#c9402c"); [T.mettre(T.trait(1.2 + 0.4 * i, T.h_ * (0.60 + 0.03 * i), 0.9 + 1.4 * (i % 3), T.h_ * (0.66 + 0.035 * i)) - 0.07, "#8d9396", 0.9) for i in range(5)]; [T.mettre(T.rect(0.1, T.h_ * q - 1.0, 0.75, T.h_ * q + 1.0, 0.1), "#5d6365", 1, haut=0.4, rond=0.1) for q in (0.18, 0.5, 0.82)]
    ac = avec(acier, "#a9adae", 9131, "s", 0.45); it = lambda T: (peinture(T, "#5a4a3a", 9133, 0.1, 0.2), T.ombre_bord(0.3, 0.8))
    def pi(T): it(T); T.mettre(np.abs(T.rect(1.0, 1.0, T.w - 1.0, T.h_ - 1.0, 0.1)) - 0.14, "#8d9294", 0.9); [T.mettre(np.abs(T.t - T.h_ * q) - 0.24, "#8d9294", 1, haut=0.4) for q in (0.3, 0.7)]
    with o.si_ouvert(): facade_ouverte(o, x0, x1, 0.6, H, z1, z0 + 1.0, r, it, 0.9, 3, 3)
    with o.pivote((x1 - 0.6, 0, z1), ry=82):
        o.boite((x0 + 0.6, 1.2, z1), (x1 - 0.6, H - 0.6, z1 + 0.7), r, "gdh", D=3, a=(po, {"D": 4.6}))
        with o.si_ouvert(): o.plan([(x1 - 0.6, H - 0.6, z1), (x0 + 0.6, H - 0.6, z1), (x0 + 0.6, 1.2, z1), (x1 - 0.6, 1.2, z1)], pi, D=2.6)
        with o.place(11.0, 10.4, z1 + 0.7): o.cylindre((0, 0, 0), (0, 0, 1), [(0.75, 0.7), (0.9, 0)], 7, ac, haut=ac, D=4, plein=False, avant=(0, -1, 0)); o.barre((0.2, 0, 0.9), (-3.0, -0.9, 0.9), 0.55, 0.75, ac, "ahgb", haut=(0, 0, 1), D=4)
    ro = avec(peinture, "#9a2c22", 9132, 0.5, 0.2)
    with o.place(8.6, 0.32, 13.4, ry=-10): tube(o, (-4.4, 0, 0), (3.0, 0, 0), 0.32, ro, 5, 3.6, "a"); tube(o, (3.0, 0, 0), (4.2, 0.9, 0), 0.32, ro, 5, 3.6, "b")


# ------------------------------------------------------------------------------------------------ prototype
@ouvrable("t6_caisse_prototype", (1, 1, 1), matiere="metal")
def t6_caisse_prototype(o):
    """Caisse de prototype : hublot boulonné sur l'appareil calé dans la mousse, bandes rouges et blanches, serrure à code."""
    n = lambda T: blinde(T, "#2a2e31", 7, 0.45); w, h, p = 15.4, 6.6, 8.6
    def dv(T): n(T); T.mettre(np.abs(T.t - 1.5) - 0.10, "#0c0d0e", 0.95, haut=-0.25); [bandes_dgr(T, x, 1.8, x + 1.6, T.h_ - 0.3, "#d6d0c0", "#9f2a20", 1.7) for x in (0.3, T.w - 1.9)]; poch(T, "PROTOTYPE", T.w * 0.42, T.h_ * 0.60, 1.5, "#d6d0c0", 8.2, 0.97); [T.mettre(T.rect(T.w * q - 0.7, 0.3, T.w * q + 0.7, 2.7, 0.1), "#8d9294", 1, haut=0.4, rond=0.12) for q in (0.24, 0.60)]; digicode(T, T.w * 0.79, T.h_ * 0.60, 1.9, 3.2, "0000", "#c9402c")
    def cote(T): n(T); T.mettre(np.abs(T.t - 1.5) - 0.10, "#0c0d0e", 0.95, haut=-0.25); [bandes_dgr(T, x, 1.8, x + 1.6, T.h_ - 0.3, "#d6d0c0", "#9f2a20", 1.7) for x in (0.3, T.w - 1.9)]; T.mettre(np.abs(T.rect(T.w / 2 - 1.5, 2.8, T.w / 2 + 1.5, 4.1, 0.4)) - 0.24, "#101213", 1, haut=0.45, rond=0.12)
    def des(T):
        n(T); x, y = T.w / 2, T.h_ / 2; q = T.disque(x, y, 0); T.mettre(q - 3.3, "#8d9294", 1, haut=0.4, rond=0.2); [T.mettre(T.disque(x + 2.9 * math.cos(k * math.pi / 4), y + 2.9 * math.sin(k * math.pi / 4), 0.24), "#4d5254", 1, haut=0.6, rond=0.1) for k in range(8)]; T.mettre(q - 2.5, "#15181a", 1, haut=-0.3); k = T.disque(x, y, 2.45)
        T.mettre(np.maximum(k, T.rect(x - 1.7, y - 1.0, x + 1.7, y + 1.0, 0.2)), "#8d9294", 1, haut=0.2, rond=0.3); T.mettre(np.maximum(k, np.abs(T.disque(x + 0.6, y, 0.7)) - 0.14), CUIVRE_C, 1, haut=0.3); T.mettre(np.maximum(k, T.disque(x + 0.6, y, 0.3)), "#c9402c", 1); [T.mettre(np.maximum(k, ligne_souple(T, L_) - 0.13), c_, 1, haut=0.3) for L_, c_ in (([(x - 1.6, y - 0.4), (x - 2.2, y + 0.8), (x - 0.8, y + 1.9)], "#a5281e"), ([(x - 1.6, y + 0.3), (x - 1.4, y + 1.6), (x + 1.2, y + 1.7)], "#c9a22c"))]; T.mettre(np.maximum(k, T.trait(x - 1.9, y + 0.6, x + 0.6, y - 2.0, 0.34)), "#c9dde2", 0.55); [bandes_dgr(T, a, 0.3, a + 1.5, T.h_ - 0.3, "#d6d0c0", "#9f2a20", 1.7) for a in (0.3, T.w - 1.8)]
    with o.place(8.0, 0.7, 5.0):
        c = (cote, {"D": 4}); B_ = o.boite((-w / 2, 0, -p / 2), (w / 2, h, p / 2), None, "", a=(dv, {"D": 5.4}), g=c, d=c, h=(des, {"D": 5}))
        couvercle_leve(o, B_["h"], -w / 2, w / 2, -p / 2, p / 2, h, n, -62, 3.4, lambda T: (mousse(T, "#2a2e2f", 1.2), creuse(T, T.rect(T.w / 2 - 3.4, T.h_ / 2 - 2.0, T.w / 2 + 3.4, T.h_ / 2 + 2.0, 0.8)), T.ombre_bord(0.35, 0.9)))
    for x in (1.4, 12.6): o.boite((x, 0, 1.2), (x + 2.0, 0.7, 8.8), avec(caoutchouc, "#17191a", 9142), "agd", D=3, cle="pat")


# ------------------------------------------------------------------------------------------------ caisson de plomb
@meuble("t6_caisson_plomb", (1, 1, 1), matiere="metal")
def t6_caisson_plomb(o):
    """Caisson de plomb boulonné sur son chariot : bande jaune, signe de rayonnement, anneau de levage."""
    N = 10; pl = lambda T: (fonte(T, "#5a6065", 9151, 0.12), T.crasse(0.18, 9152)); cx, cz = 7.6, 6.6
    def flanc(T): pl(T); [T.mettre(np.abs(T.t - y) - 0.14, "#3f4448", 0.8, haut=0.35, rond=0.12) for y in (0.8, T.h_ - 0.8)]; T.mettre(np.abs(T.t - T.h_ * 0.54) - 1.75, "#c49a22", 0.97); [T.mettre(np.abs(T.t - T.h_ * 0.54 - s * 1.95) - 0.16, "#17191a", 0.95) for s in (-1, 1)]
    r, y0, H = 4.5, 1.9, 7.6; o.cylindre((cx, y0, cz), (0, 1, 0), [(r, H), (r, 0)], N, flanc, D=3.8, garder=lambda k: k not in (0, 2, 8))
    for k in (0, 2, 8): b = [2 * math.pi * (k + s) / N for s in (-0.5, 0.5)]; q = lambda t, y: (cx + r * math.sin(t), y, cz + r * math.cos(t)); o.plan([q(b[0], y0 + H), q(b[1], y0 + H), q(b[1], y0), q(b[0], y0)], lambda T: (flanc(T), trefle(T, T.w / 2, T.h_ * 0.54, 1.25)), "trefles", 5)
    def cv(T): pl(T); [T.mettre(T.disque(T.w / 2 + 3.9 * math.cos(k * math.pi / 4), T.h_ / 2 + 3.9 * math.sin(k * math.pi / 4), 0.42), "#8d9294", 1, haut=0.5, rond=0.15) for k in range(8)]; T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 2.6)) - 0.14, "#3f4448", 0.8, haut=-0.2); poussiere(T, 0.2, 9153)
    o.cylindre((cx, y0 + H, cz), (0, 1, 0), [(4.6, 1.3), (4.9, 1.0), (4.9, 0)], N, pl, haut=cv, D=3.8); ac = avec(acier, "#8d9294", 9154, "s", 0.45)
    ajouree(o.plan([(cx - 1.4, y0 + H + 3.1, cz), (cx + 1.4, y0 + H + 3.1, cz), (cx + 1.4, y0 + H + 1.2, cz), (cx - 1.4, y0 + H + 1.2, cz)], lambda T: (vide(T), decoupe(T, ac, np.abs(np.hypot((T.s - T.w / 2) / 1.1, (T.t - T.h_ * 0.62) / 1.0) - 0.9) - 0.24)), D=5, double=True, ao=0.2))
    be = avec(peinture, "#33383a", 9155, 0.55, 0.15); o.boite((cx - 4.8, 1.1, cz - 5.0), (cx + 4.8, 1.9, cz + 5.4), be, "agdh", D=3); [o.boite((cx + s * 4.0 - 0.5, 0, cz + z - 0.7), (cx + s * 4.0 + 0.5, 1.4, cz + z + 0.7), avec(caoutchouc, "#17191a", 9156), "agdh", D=3, cle="roue") for s in (-1, 1) for z in (-3.6, 4.2)]
    ajouree(o.plan([(cx + 5.5, 11.6, cz + 4.6), (cx + 5.5, 11.6, cz - 4.6), (cx + 5.2, 1.6, cz - 4.6), (cx + 5.2, 1.6, cz + 4.6)], lambda T: (vide(T), decoupe(T, be, np.minimum(np.abs(T.rect(1.6, 0.35, T.w - 1.6, T.h_ + 2, 0.8)) - 0.34, np.maximum(np.abs(T.t - T.h_ * 0.45) - 0.3, np.abs(T.s - T.w / 2) - T.w / 2 + 1.6)))), D=3.6, double=True, ao=0.2))


# ------------------------------------------------------------------------------------------------ cage à munitions
@meuble("t6_cage_munitions", (1, 2, 1), matiere="metal")
def t6_cage_munitions(o):
    """Cage grillagée rouge sombre : trois étages de boîtes de munitions, porte entrouverte, plaque et chaîne."""
    r = avec(peinture, "#7d2620", 9161, 0.6, 0.18); x0, x1, z0, z1, H = 1.2, 14.8, 0.6, 10.6, 26.6
    for x in (x0, x1 - 0.8):
        for z in (z0, z1 - 0.8): o.boite((x, 0, z), (x + 0.8, H, z + 0.8), r, "agd", D=2.2, cle="mont")
    for y in (0.5, H - 0.8): o.boite((x0, y, z1 - 0.8), (x1, y + 0.8, z1), r, "ahb", D=2.6, cle="trav")
    def gril(T): r(T); k = T.rect(0.3, 0.3, T.w - 0.3, T.h_ - 0.3); m = np.minimum(np.abs((T.s / 1.05) % 1 - 0.5), np.abs((T.t / 1.05) % 1 - 0.5)) * 1.05 - 0.13; T.mettre(k, "#7b8184", 1); T.c *= (0.85 + 0.3 * bruit3(T.P, 0.8, 9162, 2))[..., None]; T.a = np.where((k < 0) & (m > 0), 0.0, 1.0)
    ajouree(o.plan([(x0 + 0.4, H, z0), (x0 + 0.4, H, z1), (x0 + 0.4, 0.6, z1), (x0 + 0.4, 0.6, z0)], gril, "gc", 3.4, double=True, ao=0.2)); ajouree(o.plan([(x1 - 0.4, H, z1), (x1 - 0.4, H, z0), (x1 - 0.4, 0.6, z0), (x1 - 0.4, 0.6, z1)], gril, "gc", 3.4, double=True, ao=0.2)); ajouree(o.plan([(x0, H - 0.1, z0), (x1, H - 0.1, z0), (x1, H - 0.1, z1), (x0, H - 0.1, z1)], gril, D=3.4, double=True, ao=0.2))
    e = avec(tole, "#5d6163", 9163, 0.5)
    for y in (0.8, 9.0, 17.6): o.boite((x0 + 0.6, y, z0 + 0.4), (x1 - 0.6, y + 0.5, z1 - 1.0), e, "a", D=2.6, cle="tab", h=(e, {"D": 2.4}), b=(assombri(e, 0.5), {"D": 1}) if y > 5 else None)
    for y, L in ((1.3, ((4.2, 3.0, 3, "7.62"), (9.6, 3.2, -4, "7.62"), (6.6, 7.2, 8, "12.7"), (11.4, 7.6, -10, "5.56"))), (4.6, ((4.4, 3.0, -3, "5.56"), (9.4, 3.2, 5, "7.62"))), (9.5, ((4.2, 3.2, 2, "5.56"), (9.4, 3.0, -3, "5.56"), (10.6, 7.4, 6, "7.62"))), (18.1, ((4.6, 3.4, -5, "12.7"), (10.0, 3.6, 4, "7.62")))):
        for x, z, a, t in L:
            with o.place(x, y, z, ry=a): boite_mun(o, t)
    W_ = x1 - x0 - 1.8
    def po(T): gril(T); d = T.rect(T.w * 0.22, T.h_ * 0.30, T.w * 0.78, T.h_ * 0.43, 0.05); T.mettre(d, "#c9a22c", 1, haut=0.2); T.a = np.where(d < 0, 1.0, T.a); poch(T, "DANGER", T.w / 2, T.h_ * 0.365, 1.35, ENCRE, T.w * 0.5, 1.0); T.mettre(T.rect(0.2, T.h_ * 0.50, 1.4, T.h_ * 0.58, 0.1), "#4d5254", 1, haut=0.4); T.a = np.where(T.rect(0.2, T.h_ * 0.50, 1.4, T.h_ * 0.58, 0.1) < 0, 1.0, T.a); T.a = np.where(np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)) < 0.62, 1.0, T.a); T.mettre(np.minimum(np.minimum(T.s, T.w - T.s), np.minimum(T.t, T.h_ - T.t)) - 0.62, "#7d2620", 1, haut=0.2)
    with o.place(x1 - 0.9, 1.3, z1 + 0.05, ry=26): ajouree(o.plan([(-W_, H - 2.2, 0), (0, H - 2.2, 0), (0, 0, 0), (-W_, 0, 0)], po, D=4.2, double=True, ao=0.2))


# ------------------------------------------------------------------------------------------------ boîte noire
@meuble("t6_boite_noire", (1, 1, 1), matiere="metal")
def t6_boite_noire(o):
    """Enregistreur de vol orange arraché avec sa platine : bandes réfléchissantes, suie, faisceau de fils coupé."""
    r = lambda T: (peinture(T, "#c4541f", 9171, 0.5, 0.2), T.c.__setitem__(slice(None), mel(T.c, hexa("#1d1a17"), 0.75 * lisse(0.55, 0.75, bruit3(T.P, 0.45, 9172, 3)))))
    pt = lambda T: (tole(T, "#6d7376", 9173, 0.6), T.crasse(0.3, 9174, 0.4, 0.7, (0.12, 0.10, 0.08)), [T.vis(x, y, 0.24, "#3a3e41") for x in (0.7, T.w - 0.7) for y in (0.7, T.h_ - 0.7)])
    with o.place(8.4, 0, 7.0, ry=-8):
        o.boite((-6.0, 0, -4.2), (4.6, 0.5, 4.2), pt, "agd", D=3.2, h=(pt, {"D": 3.6})); o.plan([(4.6, 0.5, -4.2), (6.2, 1.7, -4.2), (6.2, 1.7, 4.2), (4.6, 0.5, 4.2)], pt, D=3.4, double=True)
        def fl(T): r(T); [T.mettre(np.abs(T.t - q) - 0.42, "#d6d6cb", 0.95) for q in (1.1, T.h_ - 1.1)]
        o.cylindre((-4.6, 3.3, 0), (1, 0, 0), [(2.7, 6.2), (2.7, 0)], 9, fl, haut=r, bas=lambda T: (r(T), T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 1.9)) - 0.14, "#5a2410", 0.9), [T.vis(T.w / 2 + 2.2 * math.cos(k * 1.047), T.h_ / 2 + 2.2 * math.sin(k * 1.047), 0.24) for k in range(6)]), D=4)
        def bx(T): r(T); T.ombre_bord(0.12, 0.35); T.mettre(np.maximum(np.abs(T.t - T.h_ * 0.5) - 1.05, np.abs(T.s - T.w / 2) - T.w * 0.44), "#e0dccb", 1) if T.w > 4 else None; T.texte("VOL", T.w / 2, T.h_ * 0.5, 1.5, "#17191a", force=1.0) if T.w > 4 else None
        o.boite((1.2, 0.5, -2.6), (4.2, 4.4, 2.6), r, "gh", D=4, d=(bx, {"D": 5}), a=(lambda T: (r(T), T.ombre_bord(0.12, 0.35), T.mettre(T.rect(0.5, 0.9, T.w - 0.5, 2.6, 0.1), "#1d2022", 1, haut=0.3), [T.mettre(T.disque(0.95 + 0.55 * i, 1.75, 0.18), "#b99a4e", 1, haut=0.4) for i in range(3)]), {"D": 5.4}))
        ajouree(o.plan([(-3.4, 4.3, 2.42), (0.8, 4.3, 2.42), (0.8, 2.3, 2.84), (-3.4, 2.3, 2.84)], lambda T: (vide(T), decoupe(T, uni("#ddd8c6"), T.rect(0.05, 0.05, T.w - 0.05, T.h_ - 0.05, 0.1)), T.mettre(T.rect(0.05, 0.05, T.w - 0.05, 0.55, 0.1), "#a5281e", 1), T.texte("714", T.w * 0.36, T.h_ * 0.62, 1.2, "#17191a", force=1.0), lignes(T, T.w * 0.66, 0.8, T.w - 0.3, T.h_ - 0.2, 0.4, "#17191a", 0.85, 3, 0.14, 0)), D=6, ao=0.2))
        for k, (c_, P) in enumerate((("#a5281e", [(2.2, 2.6, 2.7), (3.2, 1.2, 4.0), (4.6, 0.75, 4.6)]), ("#c9a22c", [(2.8, 2.6, 2.7), (4.0, 1.4, 3.6), (5.6, 1.6, 4.4)]), ("#33383a", [(3.4, 2.6, 2.7), (4.0, 0.9, 3.4), (3.0, 0.7, 4.8)]))): fil(o, P, 0.13, avec(uni(c_)), 3, 2.4)


# ------------------------------------------------------------------------------------------------ coffre rouge à code
@ouvrable("t6_coffre_code", (1, 1, 1), matiere="metal")
def t6_coffre_code(o):
    """Petit coffre rouge sombre : clavier à code allumé, poignée, charnières, impacts de balles et griffures."""
    r = lambda T: blinde(T, "#8a2a22", 8, 0.6); x0, x1, z0, z1, H = 2.8, 13.2, 0.8, 9.6, 12.8
    c = (lambda T: (r(T), T.mettre(np.abs(T.rect(0.9, 0.9, T.w - 0.9, T.h_ - 0.9, 0.2)) - 0.12, "#4a1512", 0.8, haut=-0.25)), {"D": 4}); o.boite((x0, 0.8, z0), (x1, H, z1), None, "", a=o.ouv((lambda T: (r(T), T.c.__imul__(0.8)), {"D": 3}), None), g=c, d=c, h=(lambda T: (r(T), poussiere(T, 0.2, 9181)), {"D": 4})); [o.boite((x, 0, z), (x + 1.2, 0.8, z + 1.2), avec(uni("#17191a")), "agd", D=3, cle="pied") for x in (x0 + 0.3, x1 - 1.5) for z in (z0 + 0.3, z1 - 1.5)]
    def po(T):
        r(T); T.mettre(np.abs(T.rect(0.6, 0.6, T.w - 0.6, T.h_ - 0.6, 0.2)) - 0.10, "#4a1512", 0.8, haut=-0.25); digicode(T, T.w * 0.72, T.h_ * 0.36, 2.9, 4.8, "0473", "#8fd08a"); r_ = np.random.default_rng(9182)
        for x, y in ((2.0, 3.0), (2.9, 4.4), (1.8, 5.2), (4.4, 3.6)): T.mettre(T.disque(x, y, 0.62), "#8d9396", 0.9); T.mettre(T.disque(x, y, 0.36), "#101112", 1, haut=-0.4); [T.mettre(T.trait(x, y, x + r_.uniform(0.7, 1.1) * math.cos(a), y + r_.uniform(0.7, 1.1) * math.sin(a)) - 0.04, "#8d9396", 0.7) for a in r_.uniform(0, 6.28, 4)]
        T.mettre(T.rect(1.0, T.h_ - 2.6, 4.4, T.h_ - 1.3, 0.05), "#b99a4e", 1, haut=0.15, rond=0.08); lignes(T, 1.2, T.h_ - 2.4, 4.2, T.h_ - 1.5, 0.4, "#3a2a10", 0.8, 2, 0.14, 0)
    ac = avec(acier, "#a9adae", 9183, "s", 0.5); it = lambda T: (peinture(T, "#5a4a3a", 9185, 0.1, 0.2), T.ombre_bord(0.3, 0.8))
    with o.si_ouvert(): facade_ouverte(o, x0, x1, 0.8, H, z1, z0 + 1.0, r, it, 0.9, 4, 1)
    with o.pivote((x0 + 0.7, 0, z1), ry=-82):
        o.boite((x0 + 0.7, 1.5, z1), (x1 - 0.7, H - 0.7, z1 + 0.6), r, "gdhb", D=4, a=(po, {"D": 6}))
        with o.si_ouvert(): o.plan([(x1 - 0.7, H - 0.7, z1), (x0 + 0.7, H - 0.7, z1), (x0 + 0.7, 1.5, z1), (x1 - 0.7, 1.5, z1)], lambda T: (it(T), T.mettre(np.abs(T.rect(0.8, 0.8, T.w - 0.8, T.h_ - 0.8, 0.1)) - 0.14, "#8d9294", 0.9)), D=3)
        with o.place(9.4, 4.4, z1 + 0.6): o.cylindre((0, 0, 0), (0, 0, 1), [(0.7, 0.6), (0.85, 0)], 7, ac, haut=ac, D=4.4, plein=False, avant=(0, -1, 0)); o.barre((-0.3, 0, 0.7), (2.8, -0.2, 0.7), 0.5, 0.7, ac, "ahdb", haut=(0, 0, 1), D=4.4)
    [o.boite((x0 + 0.2, y, z1), (x0 + 0.9, y + 2.0, z1 + 0.9), avec(acier, "#5d6365", 9184, "t", 0.4), "agdh", D=4, cle="gond") for y in (2.6, 8.8)]


# ------------------------------------------------------------------------------------------------ coffres de banque
@ouvrable("t6_coffres_banque", (1, 2, 1), matiere="metal")
def t6_coffres_banque(o):
    """Mur de coffres individuels numérotés, plusieurs forcés et vidés, tiroirs renversés au sol avec leur contenu."""
    ac = lambda T: (acier(T, "#8d9290", 9191, "s", 0.35), T.crasse(0.2, 9192), T.ombre_bord(0.10, 0.35)); x0, x1, z0, z1, H = 0.6, 15.4, 0.6, 10.0, 28.6; n, m = 4, 9; VIDES = {(0, 2), (2, 1), (3, 3), (1, 5), (2, 6), (0, 7), (3, 7)}
    PLUS = {(0, 4), (2, 3), (1, 1), (3, 0), (1, 8), (0, 0), (3, 5), (2, 8), (1, 3), (0, 6)}
    def av(T, V=VIDES):
        ac(T); X, Y = (T.w - 0.8) / n, (T.h_ - 1.4) / m
        for i in range(n):
            for j in range(m):
                a, b = 0.4 + X * i, 0.8 + Y * j; d = T.rect(a + 0.12, b + 0.12, a + X - 0.12, b + Y - 0.12, 0.05)
                if (i, j) in V: T.mettre(d, "#0b0c0d", 1, haut=-0.8); T.mettre(np.maximum(d, b + Y - 0.9 - T.t), "#26292b", 0.9); continue
                T.mettre(d, "#a5a99f" if (i * 3 + j) % 4 else "#999d93", 1, haut=0.3, rond=0.12); T.mettre(np.abs(d + 0.14) - 0.05, "#6d7168", 0.7); T.mettre(T.rect(a + 0.35, b + 0.45, a + 1.75, b + 1.35, 0.05), "#ddd6b8", 1, haut=0.35); T.texte(str(101 + i + n * j), a + 1.05, b + 0.92, 0.62, ENCRE, force=1.0, etire=0.9); [(T.mettre(T.disque(a + X - 0.55 - 0.75 * k, b + 1.55, 0.27), "#b99a4e", 1, haut=0.45, rond=0.1), T.mettre(T.rect(a + X - 0.60 - 0.75 * k, b + 1.38, a + X - 0.50 - 0.75 * k, b + 1.72), "#17191a", 1)) for k in range(2)]
    with o.si_ouvert(): o.plan([(x0, H, z1), (x1, H, z1), (x1, 0.8, z1), (x0, 0.8, z1)], lambda T: av(T, VIDES | PLUS), D=6)
    c = (ac, {"D": 2.4}); o.boite((x0, 0.8, z0), (x1, H, z1), None, "", a=o.ouv((av, {"D": 6}), None), g=c, d=(ac, {"D": 2.4}), h=(ac, {"D": 2.4})); o.boite((x0 + 0.3, 0, z0 + 0.3), (x1 - 0.3, 0.8, z1 - 0.4), avec(uni("#26292b")), "agd", D=2)
    X, Y = (x1 - x0 - 0.8) / n, (H - 0.8 - 1.4) / m; f = lambda T: (acier(T, "#a5a99f", 9193, "s", 0.35), T.mettre(np.abs(T.rect(0.14, 0.14, T.w - 0.14, T.h_ - 0.14)) - 0.05, "#6d7168", 0.7))
    for i, j, a in ((2, 1, 74), (1, 5, 62), (3, 7, 84)) + o.ouv((), ((0, 4, 70), (2, 3, 80), (3, 0, 66))):
        with o.place(x0 + 0.4 + X * (i + 1) - 0.1, H - 0.8 - Y * (j + 1) + 0.12, z1 + 0.05, ry=a), o.piece("volet"): o.boite((-(X - 0.24), 0, 0), (0, Y - 0.24, 0.3), f, "arhg", D=4.4)
    ti = lambda T: (tole(T, "#7d827f", 9194, 0.5), T.ombre_bord(0.12, 0.3))
    def bij(T): T.fond("#4a1a24"); T.ombre_bord(0.35, 0.5); T.mettre(np.abs(ligne_souple(T, [(0.8, 0.9), (2.0, 1.8), (3.4, 1.0), (4.4, 1.8)])) - 0.2, "#d6b25a", 1, haut=0.4, rond=0.15, brillant=0.7); [T.mettre(T.disque(1.0 + 1.1 * i, 2.1 - 0.5 * (i % 2), 0.3), c_, 1, haut=0.5, rond=0.2, brillant=0.7) for i, c_ in enumerate(("#c9dde2", "#a5281e", "#3f8a5a", "#d6b25a"))]
    def pap(T): T.fond("#26292b"); billets_haut(T, 0.4, 0.4, 2, 2, 2.2, 1.0); T.ombre_bord(0.3, 0.4)
    for x, z, a, d in ((5.6, 13.4, 14, bij), (11.0, 13.0, -20, pap)):
        with o.place(x, 0, z, ry=a):
            c = (ti, {"D": 4}); o.boite((-2.7, 0, -1.5), (2.7, 1.7, 1.5), None, "", a=c, g=c, d=c); bord_ouvert(o, -2.7, 2.7, -1.5, 1.5, 1.7, ti, 0.25, 4.4)
            with o.si_ferme(): o.plan([(-2.45, 1.2, -1.25), (2.45, 1.2, -1.25), (2.45, 1.2, 1.25), (-2.45, 1.2, 1.25)], d, D=5.6, ao=0.5)
            with o.si_ouvert(): o.plan([(-2.45, 0.5, -1.25), (2.45, 0.5, -1.25), (2.45, 0.5, 1.25), (-2.45, 0.5, 1.25)], fond_fouille("#26292b", 9195, 1), D=3, ao=0.6)


# ------------------------------------------------------------------------------------------------ fût biologique
@meuble("t6_fut_biologique", (1, 1, 1), matiere="metal")
def t6_fut_biologique(o):
    """Fût jaune de déchets biologiques, bandeau rouge et couvercle cerclé ; petit fût rouge renversé qui fuit, gants posés dessus."""
    N = 10; cx, cz, r, H = 5.9, 5.6, 4.8, 13.4; ja = lambda T: (peinture(T, "#c49a22", 9195, 0.6, 0.25), T.b.__iadd__(0.06)); ro = lambda T: (peinture(T, "#9a2c22", 9196, 0.5, 0.2), T.ombre_bord(0.08, 0.3))
    def flanc(T): ja(T); [T.mettre(np.abs(T.t - T.h_ * q) - 0.30, "#d0a832", 0.7, haut=0.5, rond=0.25) for q in (0.36, 0.70)]; T.mettre(np.abs(T.t - T.h_ * 0.53) - 1.05, "#8a2a22", 0.95); [T.mettre(np.abs(T.t - q) - 0.24, "#8d7a3a", 0.8, haut=0.35, rond=0.15) for q in (0.25, T.h_ - 0.25)]
    a = [2 * math.pi * (k - 0.5) / N for k in (0, 1)]; o.cylindre((cx, 0, cz), (0, 1, 0), [(r, H), (r, 0)], N, flanc, D=3.8, garder=lambda k: k not in (0, 9, 1))
    for k in (9, 0, 1): b = [2 * math.pi * (k + s) / N for s in (-0.5, 0.5)]; q = lambda t, y: (cx + r * math.sin(t), y, cz + r * math.cos(t)); o.plan([q(b[0], H), q(b[1], H), q(b[1], 0), q(b[0], 0)], (lambda T: (flanc(T), danger_bio(T, T.w / 2, T.h_ * 0.19, 1.35), T.mettre(T.rect(0.35, T.h_ * 0.76, T.w - 0.35, T.h_ * 0.93, 0.05), "#ddd8c6", 1), lignes(T, 0.55, T.h_ * 0.78, T.w - 0.55, T.h_ * 0.92, 0.45, ENCRE, 0.85, 3, 0.15, 0), poch(T, "BIO", T.w / 2, T.h_ * 0.53, 1.35, "#e6e6de", T.w - 0.5, 1.0))) if k == 0 else flanc, "ff%d" % (k == 0), 5 if k == 0 else 3.8)
    def cv(T): peinture(T, "#8d9294", 9197, 0.35, 0.15); q = T.disque(T.w / 2, T.h_ / 2, 0); T.mettre(q - 4.4, "#c49a22", 1, haut=-0.2); T.mettre(np.abs(q - 3.2) - 0.12, "#8f6f1c", 0.8, haut=0.25); [T.mettre(T.disque(T.w / 2 + x, T.h_ / 2 + y, 0.7), "#5d6163", 1, haut=0.4, rond=0.2) for x, y in ((-2.0, -1.0), (1.8, 1.4))]; poussiere(T, 0.18, 9198)
    o.cylindre((cx, H, cz), (0, 1, 0), [(5.0, 0.5), (5.0, 0)], N, avec(acier, "#8d9294", 9199, "s", 0.4), haut=cv, D=4)
    def rf(T): ro(T); T.mettre(np.abs(T.t - T.h_ * 0.5) - 1.3, "#c9a22c", 0.97); [T.mettre(np.abs(T.t - q) - 0.2, "#7d2019", 0.8, haut=0.3) for q in (0.3, T.h_ - 0.3)]
    def rb(T): ro(T); danger_bio(T, T.w / 2, T.h_ / 2, 1.5, "#17191a"); T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 2.2)) - 0.16, "#7d2019", 0.9, haut=0.3)
    with o.place(11.4, 0, 13.0, ry=-9): o.cylindre((-3.4, 2.5, 0), (1, 0, 0), [(2.5, 7.0), (2.5, 0)], 8, rf, haut=rb, bas=rb, D=4.2)
    ajouree(o.plan([(8.8, 0.10, 13.0), (15.8, 0.10, 13.0), (15.8, 0.10, 16.4), (8.8, 0.10, 16.4)], lambda T: flaque(T, "#4a5a2a", 9200, 0.16, 0.56), D=3.4)); ga = lambda T: (caoutchouc(T, "#3f7f9f", 9194), T.h.__iadd__(0.4 * bruit3(T.P, 1.2, 9193, 2)))
    for x, z, k in ((4.6, 7.2, 24), (7.2, 6.8, -30)):
        with o.place(x, H + 0.5, z, ry=k), o.piece("gant"): o.coussin((-0.8, 0, -1.6), (0.8, 0.7, 1.0), ga, 0.3, "agd", D=4.4); [o.boite((-0.75 + 0.42 * i, 0.05, 0.9), (-0.42 + 0.42 * i, 0.5, 2.1 - 0.25 * abs(i - 1.5)), ga, "ah", D=4.4, cle="doigt") for i in range(4)]
