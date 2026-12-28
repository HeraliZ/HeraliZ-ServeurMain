"""Conteneurs de butin refaits, T4 : caisses d'armes, cuisine, camp, armurerie (voir conteneurs.py : même repère, mêmes règles)."""
import importlib.util as _iu
import sys as _sys
from pathlib import Path as _Path

if "rue2_conteneurs_10" not in _sys.modules: _d = _iu.spec_from_file_location("rue2_conteneurs_10", _Path(__file__).resolve().parent / "conteneurs_10.py"); _m = _iu.module_from_spec(_d); _sys.modules["rue2_conteneurs_10"] = _m; _d.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_sys.modules["rue2_conteneurs_10"]).items() if not k.startswith("_")})


def filet_camo(g=1, dense=0.34, bord=False):
    """Filet de camouflage : mailles de corde et bandes de toile nouées, découpé."""
    def f(T):
        vide(T); r = np.random.default_rng(g); k = np.minimum(np.abs(((T.s + T.t) / 2.0) % 1 - 0.5), np.abs(((T.s - T.t) / 2.0) % 1 - 0.5)) < 0.075; T.c = np.where(k[..., None], hexa("#55533a"), T.c); T.a = np.where(k, 1.0, 0.0)
        for i in range(int(T.w * T.h_ * dense)):
            x, y, a = r.uniform(0, T.w), r.uniform(0, T.h_), (0.785, -0.785, 0.2)[int(r.integers(3))] + r.uniform(-0.25, 0.25); u, v = (T.s - x) * math.cos(a) + (T.t - y) * math.sin(a), -(T.s - x) * math.sin(a) + (T.t - y) * math.cos(a); d = np.maximum(np.abs(u) - 1.25, np.abs(v + 0.12 * np.sin(u * 2.4)) - 0.36); T.c *= (1 - 0.35 * np.exp(-np.maximum(d, 0) / 0.2) * (d > 0))[..., None]; decoupe(T, uni(("#5a6340", "#4b5436", "#6f6a48", "#565e3c", "#66573a")[i % 5]), d)
        if bord: T.a = np.where(T.t > T.h_ - 1.8 * bruit3(P3(T.s * 0.6, 0 * T.s, g), 1, 7600 + g, 2), 0.0, T.a)
    return f


def boite_conserve(o, coul="#59603f", couche=False, rouille=False):
    """Grosse boîte de conserve de l'armée."""
    p = lambda T: ((fonte(T, "#6d5238", 7611, 0.9) if rouille else peinture(T, coul, 7612, 0.4, 0.15)), T.mettre(np.abs(T.t - T.h_ * 0.5) - T.h_ * 0.24, "#cfc9ab", 0.8) if not rouille else None, T.mettre(np.minimum(T.t, T.h_ - T.t) - 0.16, "#8d9294", 0.9)); d = lambda T: (acier(T, "#8d9294", 7613, "s", 0.4), T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 0.95)) - 0.08, "#5d6163", 0.8), T.crasse(0.25, 7614))
    with o.piece("conserveb%d%d" % (couche, rouille)):
        if couche: o.cylindre((-1.3, 1.25, 0), (1, 0, 0), [(1.25, 2.6), (1.25, 0)], 7, p, haut=d, bas=d, D=4.4)
        else: o.cylindre((0, 0, 0), (0, 1, 0), [(1.25, 2.6), (1.25, 0)], 7, p, haut=d, D=4.4)


# ------------------------------------------------------------------------------------------------ caisses sous filet
@meuble("t4_caisse_filet", (2, 1, 1), matiere="bois")
def t4_caisse_filet(o):
    """Deux grandes caisses de matériel sous un filet de camouflage à demi tiré."""
    with o.place(10.6, 0, 6.8): caisse_fermee(o, 10.8, 10.4, 11.6, bois_m("LOT 14", "", None, (0.12, 0.88), 11), 3.6, 4.4, "caissef1", "g")
    with o.place(21.2, 0, 6.6): caisse_fermee(o, 10.4, 9.8, 11.2, bois_m("LOT 27", "", None, (0.12, 0.88), 12), 3.6, 4.4, "caissef2", "d")
    a, b, h, z0, z1 = 4.9, 24.0, 10.65, 0.5, 13.2
    ajouree(o.plan([(a, h, z0), (b, h - 0.3, z0), (b, h - 0.3, z1), (a, h, z1)], filet_camo(1), D=4, ao=0.1)); ajouree(o.plan([(a, h, z1), (b, h - 0.3, z1), (b - 1.0, 2.6, z1 + 0.9), (a - 0.1, 0.4, z1 + 1.3)], filet_camo(2, 0.34, True), D=4, ao=0.1)).exact = np.array([(a, h, z1), (b, h - 0.3, z1), (b - 1.0, 2.6, z1 + 0.9), (a - 0.1, 0.4, z1 + 1.3)], float); ajouree(o.plan([(a, h, z0), (a, h, z1), (a - 0.1, 0.4, z1 + 0.4), (a - 0.1, 1.6, z0)], filet_camo(3, 0.34, True), D=4, ao=0.1))


# ------------------------------------------------------------------------------------------------ grenades
def grenade(o, couchee=False):
    """Grenade défensive : corps quadrillé, cuillère, anneau."""
    c = lambda T: (peinture(T, "#59603f", 7621, 0.4, 0.15), T.mettre(np.maximum(np.minimum(np.abs((T.s / 0.5) % 1 - 0.5), np.abs((T.t / 0.5) % 1 - 0.5)) - 0.09, 0.5 - T.h_), "#3f452c", 0.8, haut=-0.2)); a = avec(acier, "#8d9294", 7622, "s", 0.4)
    with o.piece("grenade%d" % couchee): o.cylindre((0, 0, 0), (0, 1, 0), [(0.36, 1.75), (0.8, 1.35), (0.85, 0.5), (0.42, 0)], 6, c, bas=c if couchee else None, D=5, plein=False); o.boite((-0.28, 1.75, -0.28), (0.28, 2.3, 0.28), a, "agdhr", D=5); o.barre((0.3, 2.2, 0), (0.98, 0.7, 0), 0.3, 0.14, a, "ahr", D=5)


@ouvrable("t4_caisse_grenades", (1, 1, 1), matiere="bois")
def t4_caisse_grenades(o):
    """Deux caisses de grenades, celle du dessus ouverte sur ses alvéoles, couvercle au sol, une grenade échappée."""
    P1, P2 = bois_m("GRENADES", "", (JAUNE_M, 0.14, 0.24), (), 13, JAUNE_M, 1.25, 1.75, y=0.60), bois_m("GRENADES", "", (JAUNE_M, 0.14, 0.24), (), 14, JAUNE_M, 1.25, 1.75, y=0.60)
    with o.place(7.4, 0, 3.4, ry=-2): caisse_fermee(o, 10.0, 3.5, 6.2, P1)
    def ded(T):
        T.fond("#7d6a48"); T.grain(0.08, 3, 7623); n, m = 4, 2
        for i in range(n):
            for j in range(m):
                x, y = (i + 0.5) * T.w / n, (j + 0.5) * T.h_ / m; T.mettre(T.disque(x, y, 0.98), "#17150f", 1, haut=-0.3)
                if (i, j) == (2, 1): continue
                T.mettre(T.disque(x, y, 0.80), "#59603f", 1, haut=0.35, rond=0.4); T.mettre(np.maximum(T.disque(x, y, 0.80), np.minimum(np.abs((T.s / 0.4) % 1 - 0.5), np.abs((T.t / 0.4) % 1 - 0.5)) - 0.12), "#2f3422", 0.7); T.mettre(T.disque(x, y, 0.32), "#8d9294", 1, haut=0.5); T.mettre(T.trait(x, y, x + 0.8, y + 0.3, 0.28), "#a5a98d", 1, haut=0.55); T.mettre(np.abs(T.disque(x - 0.4, y - 0.4, 0.3)) - 0.07, "#b9a45e", 1)
    with o.place(7.6, 3.5, 3.4, ry=3): caisse_ouverte(o, 9.8, 3.6, 6.0, P2, ded, 0.7, 0.45)
    cv = lambda T: bois(T, *VERT_B, g=7625, sens="s", planches=2.0, contraste=0.45, use=0.8)
    with o.place(6.4, 0, 9.6, ry=9): o.boite((-4.9, 0, -2.9), (4.9, 0.7, 2.9), cv, "agd", D=3.8, h=(P1[2], {"D": 3.6}))
    with o.place(12.4, 0, 9.6, ry=40, rz=-80, sol=0): grenade(o, True)


# ------------------------------------------------------------------------------------------------ conserves
@ouvrable("t4_caisse_conserves", (1, 1, 1), matiere="bois")
def t4_caisse_conserves(o):
    """Caisse de grosses conserves de l'armée, plusieurs roulées devant, une rouillée."""
    def ded(T):
        T.fond("#17150f"); n, m = 5, 3
        for i in range(n):
            for j in range(m):
                x, y = (i + 0.5) * T.w / n, (j + 0.5) * T.h_ / m
                if (i, j) in ((1, 2), (4, 0)): continue
                T.mettre(T.disque(x, y, 1.28), "#6b7352", 1, haut=0.3, rond=0.15); T.mettre(T.disque(x, y, 1.12), "#9da2a4", 1, haut=0.25); T.mettre(np.abs(T.disque(x, y, 0.8)) - 0.07, "#5d6163", 0.9); T.mettre(np.maximum(T.disque(x, y, 1.12), np.abs(T.s - x + 0.4 * (T.t - y)) - 0.22), "#c9cdcd", 0.5)
        T.ombre_bord(0.3, 0.6)
    with o.place(8.0, 0, 7.2): caisse_ouverte(o, 15.0, 4.0, 9.0, bois_m("CONSERVES", "", None, (), 15, JAUNE_M, 1.35, 2.0, y=0.52), ded, 0.8)
    for x, z, a in ((4.4, 13.2, 28), (7.8, 14.2, -16)):
        with o.place(x, 0, z, ry=a): boite_conserve(o, couche=True)
    with o.place(12.8, 0, 13.4): boite_conserve(o, rouille=True)


# ------------------------------------------------------------------------------------------------ cantine ouverte
@ouvrable("t4_cantine_ouverte", (1, 1, 1), matiere="metal")
def t4_cantine_ouverte(o):
    """Cantine de soldat ouverte, carte et photo dans le couvercle, ceinturon et vêtements ; gourde et lampe au sol."""
    m = lambda T: (peinture(T, "#566040", 7641, 0.55, 0.25), T.ombre_bord(0.1, 0.35))
    def coins(T): [T.mettre(np.maximum(np.maximum(np.abs(T.s - x) - 1.0, np.abs(T.t - y) - 1.0), np.abs(T.s - x) + np.abs(T.t - y) - 1.5), "#8d9294", 1, haut=0.2, rond=0.1) for x in (0, T.w) for y in (0, T.h_)]
    def cote(T): m(T); coins(T); T.mettre(np.abs(T.rect(T.w / 2 - 1.2, 1.4, T.w / 2 + 1.2, 2.6, 0.4)) - 0.2, "#17190f", 1, haut=0.35, rond=0.12)
    def dv(T): m(T); coins(T); MI.pochoir(T, "0712", T.w / 2, T.h_ * 0.60, 1.5, BLANC_M); [T.mettre(T.rect(x - 0.45, 0.0, x + 0.45, 1.3, 0.1), "#8d9294", 1, haut=0.3, rond=0.1) for x in (3.0, T.w - 3.0)]
    def ded(T):
        MI.camo(T, 41); T.c *= 0.9; T.mettre(T.rect(0.5, 0.6, 5.4, 4.8, 0.5), "#8a8462", 1, haut=0.4, rond=0.4); T.mettre(np.maximum(np.abs(T.t - 2.7) - 0.07, T.rect(0.5, 0.6, 5.4, 4.8)), "#4a4632", 0.9); q = np.abs(ligne_souple(T, [(6.4, 1.0), (9.4, 1.8), (12.4, 0.9), (12.6, 3.4), (9.0, 4.2), (6.6, 3.2)])) - 0.42; T.mettre(q, "#4a5134", 1, haut=0.45, rond=0.15); T.mettre(T.rect(8.4, 1.0, 9.8, 2.5, 0.1), "#a48c4e", 1, haut=0.5, rond=0.1); T.mettre(T.rect(6.8, 4.4, 9.2, 5.8, 0.5), "#8d9294", 1, haut=0.45, rond=0.3); T.mettre(T.rect(10.2, 4.0, 12.4, 5.7, 0.1), "#cfc79f", 1, haut=0.2); lignes(T, 10.4, 4.2, 12.2, 5.5, 0.36, "#3a3d42", 0.8, 3, 0.12, 0); T.ombre_bord(0.35, 0.7)
    def cv(T):
        m(T); T.c *= 0.8; x0, y0, x1, y1 = 0.9, 0.8, 8.6, 5.6; k = T.rect(x0, y0, x1, y1); L = Copie(T); papier(L, "#d6cda6", 7643, 0.2); q = bruit3(P3(T.s * 0.30, T.t * 0.30, 5.1), 1, 7644, 4); L.c = mel(L.c, hexa("#8fa36f"), 0.85 * lisse(0.50, 0.54, q)); T.c = np.where((k < 0)[..., None], L.c, T.c); [T.mettre(np.maximum(k + 0.1, np.abs(q - 0.32 - 0.06 * i) - 0.012), "#8a6b45", 0.8) for i in range(5)]; T.mettre(np.maximum(k + 0.1, ligne_souple(T, [(x0, 4.4), (4.0, 3.0), (x1, 3.8)]) - 0.13), "#5f8fa8", 0.95); T.mettre(np.abs(T.disque(5.8, 2.4, 0.7)) - 0.08, "#b0302a", 1); T.mettre(T.trait(2.2, 4.6, 5.0, 2.8) - 0.08, "#b0302a", 1)
        T.mettre(T.rect(9.8, 1.0, 12.4, 4.2, 0.05), "#d9d3c4", 1); T.mettre(T.rect(10.1, 1.3, 12.1, 3.4), "#8d9294", 1); T.mettre(T.disque(11.1, 2.1, 0.5), "#c9a585", 1); T.mettre(T.rect(10.5, 2.6, 11.7, 3.4), "#59603f", 1)
    with o.place(8.0, 0, 5.2): coffre(o, 14.0, 4.8, 6.4, cote, ded, 0.9, 0.9, 97, dv, cv, m, 0.45, 4, 5)
    with o.place(12.8, 1.15, 10.8, ry=24, rz=88, sol=0): o.cylindre((0, 0, 0), (0, 1, 0), [(0.5, 3.0), (1.15, 2.4), (1.15, 0)], 7, toile_m("#6b6a48", 9), haut=avec(uni("#17190f")), bas=toile_m("#6b6a48", 9), D=4.2)
    with o.place(6.6, 0, 10.4, ry=-12): lampe_torche(o, "#4a5134")


# ------------------------------------------------------------------------------------------------ gilets pare-balles
def gilet_pb(o, coul, g, pendu=True):
    """Gilet porte-plaques : panneau avant à trois porte-chargeurs, bretelles ; pendu, il pend devant (dos en z = 0, col en y = 0) ; sinon à plat."""
    t = lambda T: (tissu(T, coul, 7651 + g, 0.045, 0.08, 0.25), T.ombre_bord(0.12, 0.3))
    def av(T): t(T); molle(T, 0.4, T.h_ * 0.46, 0.6, T.w - 0.6, "#33391f"); T.mettre(T.rect(T.w * 0.30, 0.5, T.w * 0.70, 1.5, 0.05), "#23261b", 1, haut=0.1); T.mettre(T.rect(T.w * 0.33, 0.75, T.w * 0.67, 1.25), "#8a8f68", 0.9)
    def po(T): t(T); T.mettre(T.rect(0.1, 0.1, T.w - 0.1, T.h_ * 0.42, 0.15), coul, 1, haut=0.25, rond=0.15); T.mettre(np.abs(T.t - T.h_ * 0.42) - 0.07, "#23261b", 0.9); T.mettre(T.rect(T.w / 2 - 0.25, T.h_ * 0.30, T.w / 2 + 0.25, T.h_ * 0.58), "#23261b", 1, haut=0.3)
    with o.piece("gpb%d%d" % (g, pendu)):
        o.boite((-2.8, -5.8, 0), (2.8, 0, 0.9), t, "gdbh", D=4, a=(av, {"D": 5})); [o.boite((x - 0.8, -5.4, 0.9), (x + 0.8, -2.7, 1.6), t, "gdbh", D=4, a=(po, {"D": 5.4}), cle="pc") for x in (-1.8, 0, 1.8)]
        if pendu: [bande(o, [(x, -0.4, 0.5), (x, 0.55, 0.2), (x, 0.5, -3.4)], 1.1, t, 4, cle="bret") for x in (-1.7, 1.7)]
        else: [o.boite((x - 0.55, -0.1, 0.1), (x + 0.55, 2.0, 0.6), t, "agdh", D=4, cle="bret") for x in (-1.7, 1.7)]


@meuble("t4_gilets_pare_balles", (1, 1, 1), matiere="tissu")
def t4_gilets_pare_balles(o):
    """Gilets pare-balles à porte-chargeurs : un pendu devant la caisse, un autre jeté dessus, casque lourd au sol."""
    with o.place(7.6, 0, 3.7, ry=2): caisse_fermee(o, 11.4, 5.8, 6.4, bois_m("", "", (JAUNE_M, 0.16, 0.3), (0.13, 0.87), 17))
    with o.place(5.2, 5.85, 7.0, rx=-5, ry=3): gilet_pb(o, "#5f6646", 1)
    with o.place(10.4, 5.85, 2.7, rx=-90, ry=-14): gilet_pb(o, "#7a7250", 2, False)
    with o.place(12.4, 0, 9.8, ry=-20): casque_lourd(o)


# ------------------------------------------------------------------------------------------------ caisse à fusils
@ouvrable("t4_caisse_fusils", (2, 1, 1), matiere="bois")
def t4_caisse_fusils(o):
    """Longue caisse à fusils, couvercle glissé, crosses et canons rangés tête-bêche dans leurs berceaux."""
    P_ = bois_m("FUSILS", "", None, (0.28, 0.72), 19, JAUNE_M, 1.7, 2.4, y=0.52)
    def ded(T): bois(T, "#7d6a48", "#5a4a30", g=7661, contraste=0.5, use=0.1); T.c *= 0.6; [T.mettre(np.abs(T.s - T.w * q) - 0.5, "#8a7550", 1, haut=0.3) for q in (0.18, 0.5, 0.82)]; crosse(T, 0.9, 1.5, 9.0); crosse(T, T.w - 0.9, 3.3, 9.0, -1); crosse(T, 0.9, 5.1, 9.0); T.ombre_bord(0.35, 0.8)
    with o.place(16.0, 0, 4.6): caisse_ouverte(o, 21.0, 4.8, 8.0, P_, ded, 0.8, 0.5, 3.6, 4.6)
    cv = lambda T: bois(T, *VERT_B, g=7663, sens="s", planches=2.4, contraste=0.45, use=0.8)
    with o.refait(), o.place(18.2, 4.85, o.ouv(3.2, 4.0), ry=-4), o.place(rx=o.ouv(0, -80), pivot=(0, 0, -2.9)): o.boite((-8.6, 0, -2.9), (8.6, 0.75, 2.4), cv, "agdr", D=3.4, h=(P_[2], {"D": 3.6}), b=(assombri(cv, 0.45), {"D": 1}))


# ------------------------------------------------------------------------------------------------ norvégiens de cuisine
def norvegien(o, ouvert=False):
    """Conteneur isotherme : bac, couvercle bombé, sauterelles ; centre au sol, 6,6 x 5,2 x 6,2."""
    m = lambda T: (plastique(T, "#5d6446", 7671, 0.25, 0.6), T.crasse(0.2, 7672), T.ombre_bord(0.1, 0.35))
    def av(T): m(T); T.mettre(np.abs(T.t - 1.35) - 0.10, "#262a1b", 1, haut=-0.15) if not ouvert else None; [T.mettre(T.rect(x - 0.45, 0.6 if not ouvert else 0.1, x + 0.45, 2.3, 0.1), "#8d9294", 1, haut=0.35, rond=0.1) for x in (1.4, T.w - 1.4)]; T.mettre(T.rect(T.w / 2 - 2.2, 2.6, T.w / 2 + 2.2, 4.4, 0.05), "#d6cfb0", 1); poch(T, "SOUPE", T.w / 2, 3.5, 1.2, "#2b2d22", 3.8, 1.0)
    def co(T): m(T); T.mettre(np.abs(T.t - 1.35) - 0.10, "#262a1b", 1, haut=-0.15) if not ouvert else None; T.mettre(np.abs(T.rect(T.w / 2 - 1.3, 2.5, T.w / 2 + 1.3, 3.5, 0.3)) - 0.2, "#17190f", 1, haut=0.35, rond=0.12)
    def de(T): m(T); T.mettre(np.abs(T.rect(0.8, 0.8, T.w - 0.8, T.h_ - 0.8, 0.5)) - 0.14, None, haut=0.3, rond=0.15); T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.55), "#17190f", 1, haut=0.3); poussiere(T, 0.2, 7673)
    def ded(T): acier(T, "#9da2a4", 7674, "s", 0.4); T.ombre_bord(0.35, 1.0); T.mettre(T.disque(T.w / 2, T.h_ / 2, 1.9), "#6d4a26", 0.95, haut=-0.2); T.mettre(np.maximum(T.disque(T.w / 2, T.h_ / 2, 1.9), 0.52 - bruit3(T.P, 1.4, 7675, 2)), "#8a6a3a", 0.8)
    h = 5.2 if not ouvert else 4.0; f = (co, {"D": 4})
    with o.piece("norveg%d" % ouvert):
        o.boite((-3.3, 0, -3.1), (3.3, h, 3.1), None, "", a=(av, {"D": 5.4}), g=f, d=f, r=(m, {"D": 1.6}), h=None if ouvert else (de, {"D": 4}))
        if ouvert: dedans_boite(o, -2.9, h - 1.3, -2.7, 2.9, h, 2.7, avec(acier, "#8d9294", 7676, "s", 0.3), 2.4); o.plan([(-2.9, h - 1.3, -2.7), (2.9, h - 1.3, -2.7), (2.9, h - 1.3, 2.7), (-2.9, h - 1.3, 2.7)], ded, D=4.4, ao=0.4); bord_ouvert(o, -3.3, 3.3, -3.1, 3.1, h, m, 0.4, 4)


@meuble("t4_norvegiens_cuisine", (1, 1, 1), matiere="metal")
def t4_norvegiens_cuisine(o):
    """Conteneurs isothermes de la cuisine roulante, l'un ouvert avec sa louche, plateaux et gamelles devant."""
    with o.place(4.7, 0, 3.4, ry=2): norvegien(o)
    with o.place(4.8, 5.2, 3.4, ry=-5): norvegien(o)
    with o.place(11.6, 0, 3.5, ry=-3): norvegien(o, True)
    al = avec(acier, "#a9adb0", 7681, "s", 0.5)
    with o.place(12.6, 3.0, 3.4, rz=-26, rx=-8): o.barre((0, 0, 0), (0, 6.4, 0), 0.4, 0.25, al, "ahr", D=4)
    m = lambda T: (plastique(T, "#5d6446", 7671, 0.25, 0.6), T.mettre(np.abs(T.rect(0.8, 0.8, T.w - 0.8, T.h_ - 0.8, 0.5)) - 0.14, None, haut=0.3, rond=0.15) if min(T.w, T.h_) > 3 else None)
    with o.place(11.4, 4.05, 0.55, rx=-82): o.boite((-3.3, 0, 0), (3.3, 0.9, 5.6), m, "agdh", D=3.6, b=(assombri(m, 0.7), {"D": 3}))
    def plateau(T): al(T); [T.mettre(np.abs(T.rect(*q, 0.3)) - 0.10, "#5d6163", 0.9, haut=-0.15) for q in ((0.4, 0.4, T.w * 0.55, T.h_ - 0.4), (T.w * 0.62, 0.4, T.w - 0.4, T.h_ * 0.45), (T.w * 0.62, T.h_ * 0.55, T.w - 0.4, T.h_ - 0.4))]
    def tranches_(T): al(T); T.mettre(np.abs((T.t / 0.45) % 1 - 0.5) - 0.16, "#4a4d50", 0.8, haut=-0.2)
    with o.place(11.4, 0, 10.0, ry=-10): o.boite((-2.9, 0, -2.0), (2.9, 1.8, 2.0), tranches_, "agd", D=4, h=(plateau, {"D": 4.6}))
    for x, z, a in ((3.8, 11.0, 14), (7.0, 13.0, -40)):
        with o.place(x, 0, z, ry=a), o.piece("gamelle"): o.cylindre((0, 0, 0), (0, 1, 0), [(1.45, 1.7), (1.2, 0)], 7, al, haut=lambda T: (al(T), T.mettre(T.disque(T.w / 2, T.h_ / 2, 1.2), "#4a4138", 1, haut=-0.3), T.mettre(np.maximum(T.disque(T.w / 2, T.h_ / 2, 1.2), 0.52 - bruit3(T.P, 1.4, 7683, 2)), "#7a5c34", 0.8)), D=4.4); o.boite((1.3, 1.2, -0.2), (3.0, 1.5, 0.2), al, "agdh", D=4)


# ------------------------------------------------------------------------------------------------ sac à eau
@meuble("t4_sac_eau", (1, 2, 1), matiere="tissu")
def t4_sac_eau(o):
    """Sac à eau de toile pendu à son trépied, robinets, jerrican et quarts au sol."""
    pe = fil_bois("#7a6a4a", "#4f4330", 7691, 0.6); t = toile_m("#5f6646", 11); ap = np.array((8.0, 25.2, 9.4))
    for x, z in ((3.0, 5.4), (13.0, 5.6), (7.6, 14.6)): b = np.array((x, 0, z)); u = (ap - b) / np.linalg.norm(ap - b); o.barre(tuple(b), tuple(ap + u * 0.8), 0.6, 0.6, pe, "ahr", D=2.6, cle="perche")
    co = lambda T: corde_tex(T, "#a88f62", 7692, 0.6); o.cylindre((8.0, 23.4, 9.4), (0, 1, 0), [(1.0, 1.2), (1.1, 0)], 6, co, D=4)
    N = 8
    def corps(T): t(T); T.h += 0.3 * np.sin(T.s * 2.6 + 3 * bruit3(T.P, 0.4, 7693, 2)); T.c = mel(T.c, hexa("#3f462c"), 0.6 * lisse(16.0, 11.5, T.P[..., 1] + 1.6 * bruit3(T.P, 0.5, 7694, 2))); T.mettre(T.t - 0.4, "#3a402a", 1, haut=0.2) if T.h_ > 5 else None
    A_ = [ovale(8.0, y, 8.6, a, a, N, 0.5, 0.1) for y, a in ((20.0, 2.9), (13.4, 3.2), (11.6, 1.8))]; o.gaine(A_, corps, D=4); o.bouchon([(q[0] * 0.97 + 0.24, 19.6, q[2] * 0.97 + 0.26) for q in A_[0]][::-1], lambda T: (T.fond("#4f6a70"), T.b.__iadd__(0.7), T.ombre_bord(0.3, 0.8)), D=3)
    for a in (45, 135, 225, 315): x, z = 8.0 + 2.9 * math.sin(math.radians(a)), 8.6 + 2.9 * math.cos(math.radians(a)); o.barre((x, 20.0, z), (8.0, 23.8, 9.2), 0.2, 0.2, co, "ah", D=3, cle="drisse")
    for dx in (-1.1, 1.1): o.boite((8.0 + dx - 0.25, 11.9, 10.2), (8.0 + dx + 0.25, 12.4, 11.4), LAITON, "agdhb", D=4.4, cle="robinet"); o.boite((8.0 + dx - 0.18, 11.2, 10.9), (8.0 + dx + 0.18, 11.9, 11.3), LAITON, "agdr", D=4.4, cle="bec")
    with o.place(4.2, 0, 12.4, ry=18): jerrican_acier(o, "#5f6646", "eau4")
    for x, z in ((11.6, 12.4), (12.9, 13.8)):
        with o.place(x, 0, z), o.piece("quart"): o.cylindre((0, 0, 0), (0, 1, 0), [(0.75, 1.4), (0.68, 0)], 6, avec(acier, "#8d9396", 7695, "s", 0.45), haut=avec(uni("#2b3436")), D=4.4, plein=False)
    ajouree(o.plan([(5.8, 0.08, 9.0), (10.6, 0.08, 9.0), (10.6, 0.08, 12.6), (5.8, 0.08, 12.6)], lambda T: flaque(T, "#4f5a55", 7696, 0.10, 0.62), D=3.4))


# ------------------------------------------------------------------------------------------------ sacs de sable
@meuble("t4_sacs_sable", (2, 1, 1), matiere="tissu")
def t4_sacs_sable(o):
    """Muret de sacs de sable en quinconce, un sac crevé, caisse de munitions à l'abri derrière."""
    C = ("#a08c62", "#8f7d58", "#aa986e")
    def sac(k, creve=False):
        def to(T): toile_jute(T, C[k % 3], 7701 + k); T.h += 0.3 * bruit3(T.P, 0.5, 7702 + k, 3); T.c *= (0.88 + 0.24 * bruit3(T.P, 0.5, 7703 + k, 3))[..., None]; T.crasse(0.25, 7704 + k, 0.5, 0.6, (0.30, 0.25, 0.16))
        def de(T): to(T); T.mettre(np.minimum(T.s, T.w - T.s) - 0.5, "#6d5d3c", 0.8, haut=0.1); T.mettre(np.maximum(np.abs(T.s - T.w * 0.12) - 0.12, np.abs(T.t - T.h_ / 2) - T.h_ * 0.4), "#5a4c30", 0.8)
        with o.piece("sable%d" % (k % 3)): o.coussin((-3.9, 0, -2.4), (3.9, 2.8, 2.4), to, 0.9, "agd", D=3.4, h=de, sa=to, bas=0.1)
    for j, L in enumerate(((4.2, 12.2, 20.2, 28.0), (8.0, 16.0, 24.0), (4.3, 12.2, 20.0), (8.1,))):
        for i, x in enumerate(L):
            with o.place(x, 2.75 * j, 8.8 + 0.3 * ((i + j) % 2), ry=((i * 5 + j * 3) % 7 - 3) * 1.6): sac(i + j)
    with o.place(22.6, 0, 3.2, ry=-2): caisse_fermee(o, 11.0, 7.0, 5.0, bois_m("7.62", "", None, (0.2, 0.8), 21))
    with o.place(22.0, 0, 13.6, ry=14): sac(1)
    def sable(T): T.fond("#b39c6c"); T.grain(0.2, 4, 7705, 3)
    A_ = [anneau(27.4, 1.2, 13.2, 0.8, 0.6, 7, 131, 0.1), anneau(27.4, 0.03, 13.2, 2.8, 1.9, 7, 132, 0.14)]; o.gaine(A_, sable, D=3.6); o.bouchon(A_[0][::-1], sable, D=3.6)


# ------------------------------------------------------------------------------------------------ râtelier de campagne
@meuble("t4_ratelier_campagne", (2, 1, 1), matiere="bois")
def t4_ratelier_campagne(o):
    """Râtelier de campagne en bois, deux fusils au garde-à-vous, chiffon et bretelle pendus."""
    p = lambda T: (bois(T, *VERT_B, g=7721, sens="t" if T.h_ > T.w else "s", contraste=0.45, use=0.8), T.crasse(0.22, 7722, 0.4, 0.6))
    for x in (6.6, 24.4): o.barre((x, 0.6, 8.8), (x, 14.4, 1.4), 1.0, 0.9, p, "ahrg", haut=(0, 0, 1), D=3, cle="montant"); o.boite((x - 0.6, 0, 0.8), (x + 0.6, 1.0, 9.6), p, "agdh", D=3, cle="semelle")
    o.boite((6.2, 13.4, 0.8), (25.6, 14.8, 2.4), p, "agdhr", D=3.2, h=(lambda T: (p(T), [T.mettre(T.rect(2.6 + 3.4 * i, 0.5, 3.6 + 3.4 * i, 9, 0.4), "#17190f", 1) for i in range(5)]), {"D": 4}), b=(p, {"D": 1.4})); o.boite((6.2, 1.0, 5.4), (25.6, 2.0, 9.2), p, "agdr", D=3.2, h=(lambda T: (p(T), [T.mettre(T.rect(2.2 + 3.4 * i, 0.7, 4.0 + 3.4 * i, 3.2, 0.4), "#17190f", 1, haut=-0.2) for i in range(5)], MI.pochoir(T, "LOT 7", T.w - 1.9, T.h_ / 2, 0.8, BLANC_M)), {"D": 3.6}))
    for x in (11.0, 21.2):
        with o.place(x, 1.7, 6.2, rx=-17): fusil_militaire(o)
    def bret(T): vide(T); decoupe(T, avec(tissu, "#4a5134", 7723, 0.03, 0.05, 0.2), ligne_souple(T, [(0.6, 0.2), (0.5, T.h_ * 0.6), (T.w / 2, T.h_ - 0.5), (T.w - 0.5, T.h_ * 0.6), (T.w - 0.6, 0.2)]) - 0.34); decoupe(T, uni("#8d9294"), np.abs(T.rect(T.w / 2 - 0.5, T.h_ - 1.0, T.w / 2 + 0.5, T.h_ - 0.2)) - 0.12)
    ajouree(o.plan([(14.4, 13.6, 2.5), (17.0, 13.6, 2.5), (17.0, 7.8, 2.6), (14.4, 7.8, 2.6)], bret, D=5, double=True, ao=0.2))
    with o.place(16.2, 2.0, 7.4, ry=12): boite_mun(o, "5.56")


def fusil_militaire(o):
    """Fusil d'assaut à crosse de bois, debout, crosse en bas ; plaqué contre z = 0, 15 de haut."""
    bo = avec(bois, "#7a5230", "#553619", 7731, "t", 0, 0.6, 0.5); ac = avec(tole, "#2b2e30", 7732, 0.6, nu="#6f7478", brille=0.3)
    with o.piece("fusilm"):
        o.plan([(-0.4, 4.4, 0.8), (0.7, 4.4, 0.8), (1.4, 0, 0.8), (-0.8, 0, 0.8)], bo, D=5); o.plan([(0.7, 4.4, 0.8), (0.7, 4.4, 0), (1.4, 0, 0), (1.4, 0, 0.8)], bo, D=4); o.plan([(-0.4, 4.4, 0), (-0.4, 4.4, 0.8), (-0.8, 0, 0.8), (-0.8, 0, 0)], bo, D=4)
        o.boite((-0.6, 4.4, 0), (0.75, 8.2, 0.9), ac, "agd", D=5); o.boite((-0.5, 8.2, 0.1), (0.55, 11.4, 0.95), bo, "agdh", D=4.6); o.boite((-0.2, 11.4, 0.3), (0.2, 15.0, 0.65), ac, "agdh", D=4)
        with o.place(0.75, 7.4, 0.2, rz=-22): o.boite((0, -0.9, 0), (2.4, 0.1, 0.6), ac, "ahdb", D=5)
        with o.place(-0.6, 5.6, 0.2, rz=24): o.boite((-1.0, -0.4, 0), (0, 0.3, 0.55), bo, "ahgb", D=5)


# ------------------------------------------------------------------------------------------------ table d'armurier
@meuble("t4_table_armurier", (1, 2, 1), matiere="bois")
def t4_table_armurier(o):
    """Table d'armurier : fusil démonté sur un tapis, burette, trousse d'outils ; planche éclatée affichée au mur."""
    p = lambda T: (bois(T, *VERT_B, g=7741, sens="t" if T.h_ > T.w else "s", contraste=0.45, use=0.8), T.crasse(0.22, 7742, 0.4, 0.6)); H = 11.4
    o.boite((1.4, H, 0.8), (14.8, H + 0.8, 8.6), p, "agdr", D=3.8, h=(p, {"D": 3.4}), b=(assombri(p, 0.5), {"D": 1.2})); o.boite((2.0, 3.6, 1.4), (14.2, 4.2, 8.0), p, "a", D=3.4, h=(p, {"D": 3}))
    for x in (1.8, 13.4): o.boite((x, 0, 7.2), (x + 1.0, H, 8.2), p, "agdr", D=3, cle="pied"); o.boite((x, 0, 1.2), (x + 1.0, H, 2.2), p, "agd", D=2.4, cle="piedr")
    def tapis(T):
        tissu(T, "#7a3a2c", 7743, 0.03, 0.05, 0.2); T.ombre_bord(0.14, 0.3); T.mettre(np.abs(T.rect(0.3, 0.3, T.w - 0.3, T.h_ - 0.3)) - 0.07, "#c9a24a", 0.8); f, b = "#26292b", "#7a5230"
        T.mettre(T.trait(4.6, 1.2, 10.4, 1.2, 0.34), f, 1, haut=0.4, rond=0.12); T.mettre(T.rect(1.0, 1.8, 5.2, 2.9, 0.1), f, 1, haut=0.45, rond=0.15); T.mettre(T.rect(5.8, 2.0, 9.4, 2.9, 0.2), b, 1, haut=0.4, rond=0.2); T.mettre(T.poly([(1.0, 3.7), (4.6, 3.9), (4.6, 4.8), (1.0, 5.4)]), b, 1, haut=0.45, rond=0.25); T.mettre(T.poly([(5.6, 3.6), (6.8, 3.6), (7.4, 5.4), (6.4, 5.5)]), f, 1, haut=0.4, rond=0.15); [T.mettre(T.rect(8.2 + 0.7 * i, 4.4, 8.6 + 0.7 * i, 5.4, 0.1), "#8d9294", 1, haut=0.35) for i in range(3)]; T.mettre(np.maximum(T.trait(7.9, 3.8, 10.5, 3.8, 0.5), np.abs((T.s * 3) % 1 - 0.5) - 0.3), "#8d9294", 1, haut=0.35)
    o.plan([(2.4, H + 0.86, 1.4), (13.6, H + 0.86, 1.4), (13.6, H + 0.86, 7.8), (2.4, H + 0.86, 7.8)], tapis, D=5.6, ao=0.4)
    with o.place(12.4, H + 0.8, 2.6): o.cylindre((0, 0, 0), (0, 1, 0), [(0.12, 2.6), (0.75, 1.3), (0.8, 0)], 6, avec(acier, "#a48c4e", 7745, "s", 0.5), D=4.4)
    with o.place(4.0, H + 0.8, 2.2, ry=18): MI.boite_cart(o, 1, "agdh")
    with o.place(5.4, 4.2, 4.6, ry=6): boite_mun(o, "7.62")
    with o.place(9.2, 4.2, 6.6, ry=-10): linge_plie(o, "agdh", 4.0, 2.2, 3.8, ("#8a8462", "#6b6f4c"), "chiffons4", ep=0.7)
    def pl(T):
        papier(T, "#d6cda6", 7747, 0.35); T.crasse(0.25, 7748, 0.5, 0.6, (0.3, 0.24, 0.14)); T.mettre(T.rect(0.3, 0.3, T.w - 0.3, 1.8), "#4a5a3c", 0.95); T.texte("FUSIL", T.w / 2, 1.08, 1.1, "#d6cda6", force=1.0); q = lambda d: T.mettre(d, "#2b2d22", 0.9)
        q(T.trait(1.0, 2.4, 5.4, 2.2, 0.2)); q(np.abs(T.rect(2.0, 2.9, 4.6, 3.8, 0.1)) - 0.09); q(np.abs(T.poly([(0.8, 4.4), (2.8, 4.2), (2.8, 5.0), (0.8, 5.4)])) - 0.09); q(np.abs(T.poly([(3.4, 4.3), (4.2, 4.3), (4.7, 5.6), (3.9, 5.7)])) - 0.09); [q(T.trait(*a, 0.07)) for a in ((3.2, 2.3, 3.2, 2.9), (2.6, 3.8, 2.0, 4.3), (3.8, 3.8, 3.9, 4.3))]; lignes(T, 0.7, 6.0, T.w - 0.7, T.h_ - 0.4, 0.42, "#2b2d22", 0.8, 5, 0.13, 0)
    o.boite((7.6, 16.2, 0.1), (13.6, 23.6, 0.25), None, "", a=(pl, {"D": 6.4})) ; [o.boite((x - 0.2, 23.0, 0.25), (x + 0.2, 23.4, 0.45), avec(uni("#a5382b")), "aghd", D=4, cle="punaise") for x in (8.0, 13.2)]


# ------------------------------------------------------------------------------------------------ obus
def obus(o):
    """Obus de mortier couché le long de x : fusée de laiton, corps vert, ceinture jaune, empennage."""
    v = lambda T: (peinture(T, "#5d6541", 7761, 0.35, 0.15), T.mettre(np.abs(T.t - 0.5) - 0.26, "#c9a22c", 1) if T.h_ > 3 else None); a, l = avec(acier, "#8d9294", 7762, "s", 0.4), avec(acier, "#a48c4e", 7763, "s", 0.5)
    with o.piece("obus"):
        o.cylindre((-2.4, 1.35, 0), (1, 0, 0), [(0.55, 6.2), (1.1, 5.2), (1.35, 4.2), (1.35, 1.2), (0.5, 0)], 7, v, D=4.2); o.cylindre((3.8, 1.35, 0), (1, 0, 0), [(0.22, 1.4), (0.5, 0.6), (0.5, 0)], 6, l, haut=l, D=4.4); o.cylindre((-4.6, 1.35, 0), (1, 0, 0), [(0.45, 2.3), (0.45, 0)], 6, a, D=4)
        for r in (0, 90):
            with o.place(-4.6, 1.35, 0, rx=r + 45): o.plan([(0, 1.3, 0), (1.5, 1.3, 0), (1.5, -1.3, 0), (0, -1.3, 0)], a, "ailettes", 5, double=True, ao=0.2)


@ouvrable("t4_caisse_obus", (1, 1, 1), matiere="bois")
def t4_caisse_obus(o):
    """Caisse d'obus de mortier ouverte, consignes dans le couvercle, un obus sorti devant."""
    P_ = bois_m("OBUS 81", "", None, (0.16, 0.84), 23, JAUNE_M, 1.4, 2.0, y=0.52)
    def ded(T):
        paille_m(T, 7); T.c *= 0.7
        for i in range(3):
            y = 1.15 + 2.15 * i; s = 1 if i % 2 == 0 else -1; x0 = 1.0 if s > 0 else T.w - 1.0; X = lambda u: x0 + s * u; T.mettre(T.rect(min(X(2.4), X(8.6)), y - 0.85, max(X(2.4), X(8.6)), y + 0.85, 0.5), "#59603f", 1, haut=0.7, rond=0.7); T.mettre(T.poly([(X(8.4), y - 0.75), (X(10.8), y - 0.25), (X(10.8), y + 0.25), (X(8.4), y + 0.75)]), "#59603f", 1, haut=0.55, rond=0.4); T.mettre(T.rect(min(X(10.6), X(11.4)), y - 0.25, max(X(10.6), X(11.4)), y + 0.25), "#a48c4e", 1, haut=0.5); T.mettre(np.maximum(np.abs(T.s - X(7.4)) - 0.3, np.abs(T.t - y) - 0.83), "#c9a22c", 1, haut=0.72); T.mettre(T.rect(min(X(0.2), X(2.4)), y - 0.3, max(X(0.2), X(2.4)), y + 0.3), "#8d9294", 1, haut=0.4); T.mettre(np.maximum(np.abs(T.s - X(0.8)) - 0.6, np.abs(T.t - y) - 0.8), "#8d9294", 1, haut=0.35)
        T.ombre_bord(0.35, 0.7)
    def cv(T): P_[2](T); T.c *= 0.75; T.mettre(T.rect(T.w / 2 - 2.4, 1.0, T.w / 2 + 2.4, 5.8, 0.05), "#d6cfb0", 1); T.mettre(T.rect(T.w / 2 - 2.4, 1.0, T.w / 2 + 2.4, 1.9), "#8f2c26", 1); lignes(T, T.w / 2 - 2.0, 2.3, T.w / 2 + 2.0, 5.5, 0.6, "#2b2d22", 0.85, 7, 0.18, 0)
    with o.place(8.0, 0, 5.4): coffre(o, 13.6, 3.9, 6.9, P_[0], ded, 0.7, 0.7, 96, P_[1], cv, P_[2], 0.45, 4, 5)
    with o.place(8.6, 0, 10.6, ry=9): obus(o)


# ------------------------------------------------------------------------------------------------ paquetage de tente
@meuble("t4_paquetage_tente", (1, 1, 1), matiere="tissu")
def t4_paquetage_tente(o):
    """Tente roulée sur sa bâche pliée, pelle appuyée au mur, maillet et piquets."""
    b = toile_m("#6b6f4c", 13); r_ = toile_m("#565d3c", 14)
    with o.place(0.7, 0, 6.8, ry=2): linge_plie(o, "agdhr", 11.6, 2.0, 6.2, ("#6b6f4c", "#5f6446"), "bache4", ep=0.68)
    def ro(T): r_(T); [T.mettre(np.abs(T.t - T.h_ * q) - 0.36, "#2f3422", 1, haut=0.15) for q in (0.18, 0.82)]; T.h += 0.25 * np.abs(np.sin(T.t * 1.4))
    def spi(T): r_(T); q = T.disque(T.w / 2, T.h_ / 2, 0); a = np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2); u = (q / 0.55 + a / (2 * math.pi)) % 1; T.c *= (1 - 0.5 * lisse(0.24, 0.06, np.abs(u - 0.5)))[..., None]
    with o.place(0, 0, 0, ry=0): o.cylindre((1.4, 4.0, 3.5), (1, 0, 0), [(2.0, 10.2), (2.0, 0)], 9, ro, haut=spi, bas=spi, D=4)
    def eti(T): vide(T); decoupe(T, uni("#cfc9ab"), T.rect(0.1, 0.1, T.w - 0.1, T.h_ - 0.1)); T.texte("TENTE", T.w / 2, T.h_ / 2, 1.4, "#2b2d22", force=1.0)
    ajouree(o.plan([(3.4, 4.9, 5.52), (9.6, 4.9, 5.52), (9.6, 2.9, 5.52), (3.4, 2.9, 5.52)], eti, D=5.4, ao=0.2))
    m = fil_bois("#8a6238", "#5a3d20", 7781, 0.6); fe = avec(fonte, "#4a4f52", 7782, 0.4)
    with o.place(13.8, 0, 3.4, rx=-14, rz=-4): o.boite((-1.2, 0, -0.2), (1.2, 3.4, 0.2), fe, "agdhr", D=4.4); o.barre((0, 3.0, 0), (0, 8.4, 0), 0.55, 0.55, m, "ahr", D=3.8); o.boite((-0.9, 8.2, -0.3), (0.9, 8.9, 0.3), m, "agdhr", D=4)
    def pik(T): vide(T); [decoupe(T, fe, np.minimum(T.trait(0.4, y, T.w - 0.6, y + d, 0.34), T.trait(0.5, y - 0.4, 0.5, y + 0.3, 0.26))) for y, d in ((0.8, 0.3), (1.9, -0.2), (3.0, 0.4))]
    ajouree(o.plan([(2.0, 0.14, 7.0), (7.4, 0.14, 7.0), (7.4, 0.14, 10.6), (2.0, 0.14, 10.6)], pik, D=5, ao=0.2))
    with o.place(11.4, 0, 8.6, ry=24): o.barre((-2.4, 0.4, 0), (1.4, 0.4, 0), 0.5, 0.5, m, "agdh", D=4); o.boite((1.0, 0, -1.1), (2.6, 1.5, 1.1), m, "agdhr", D=4.4)


# ------------------------------------------------------------------------------------------------ filet roulé
@meuble("t4_filet_camouflage", (2, 1, 1), matiere="tissu")
def t4_filet_camouflage(o):
    """Filet de camouflage roulé et sanglé, un pan déroulé au sol, piquets et sac de haubans."""
    def ro(T): MI.camo(T, 51); T.h += 0.5 * bruit3(T.P, 1.4, 7801, 3); T.c *= (0.72 + 0.5 * bruit3(T.P, 1.4, 7801, 3))[..., None]; [T.mettre(np.abs(T.t - T.h_ * q) - 0.36, "#23261b", 1, haut=0.2) for q in (0.12, 0.5, 0.88)]
    def spi(T): MI.camo(T, 52); q = T.disque(T.w / 2, T.h_ / 2, 0); a = np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2); u = (q / 0.60 + a / (2 * math.pi)) % 1; T.c *= (1 - 0.6 * lisse(0.26, 0.06, np.abs(u - 0.5)))[..., None]
    o.cylindre((1.8, 2.45, 6.2), (1, 0, 0), [(2.45, 27.6), (2.45, 0)], 10, ro, haut=spi, bas=spi, D=3.6, plein=False)
    ajouree(o.plan([(4.0, 0.14, 8.0), (25.0, 0.14, 8.0), (24.4, 0.14, 13.2), (4.6, 0.14, 13.6)], filet_camo(5, 0.34, True), D=3.6, ao=0.1))
    t = toile_m("#5d6443", 15)
    with o.place(27.6, 0, 11.4, ry=-20): o.coussin((-2.2, 0, -1.7), (2.2, 3.0, 1.7), t, 0.6, "agdr", D=4, a=lambda T: (t(T), T.mettre(np.abs(T.t - 0.9) - 0.2, "#a88f62", 1, haut=0.15)))


# ------------------------------------------------------------------------------------------------ fumigènes
FUMEES = ("#9f2a20", "#3f8a46", "#c9a22c", "#6d3f8a", "#d6d0be")


def fumigene(o, c="#6d3f8a"):
    """Pot fumigène couché, tête de couleur."""
    p = lambda T: (peinture(T, "#59603f", 7811, 0.3, 0.12), T.mettre(np.abs(T.t - T.h_ * 0.24) - 0.4, c, 1), T.mettre(T.rect(T.w * 0.1, T.h_ * 0.45, T.w * 0.9, T.h_ * 0.75), "#cfc9ab", 0.6)); d = lambda T: (peinture(T, c, 7812, 0.2, 0.12), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.35), "#8d9294", 1, haut=0.3))
    with o.piece("fumi" + c): o.cylindre((-1.9, 0.95, 0), (1, 0, 0), [(0.95, 3.8), (0.95, 0)], 7, p, haut=d, bas=lambda T: peinture(T, "#59603f", 7811, 0.3, 0.12), D=4.6, plein=False)


@ouvrable("t4_caisse_fumigenes", (1, 1, 1), matiere="bois")
def t4_caisse_fumigenes(o):
    """Caisse de pots fumigènes à têtes de couleur, deux échappés, poudre violette au sol."""
    def ded(T):
        T.fond("#17150f"); n, m = 6, 4
        for i in range(n):
            for j in range(m):
                if (i * 5 + j * 3) % 11 == 0: continue
                x, y = (i + 0.5) * T.w / n, (j + 0.5) * T.h_ / m; c = FUMEES[(i * 2 + j * 3) % 5]; T.mettre(T.disque(x, y, 0.96), "#59603f", 1, haut=0.3, rond=0.15); T.mettre(T.disque(x, y, 0.80), c, 1, haut=0.35, rond=0.2); T.mettre(T.disque(x, y, 0.28), "#a9adb0", 1, haut=0.4); T.mettre(np.abs(T.disque(x + 0.36, y - 0.36, 0.24)) - 0.06, "#c9b06a", 1)
        T.ombre_bord(0.3, 0.6)
    with o.place(8.0, 0, 7.0): caisse_ouverte(o, 15.0, 4.6, 9.0, bois_m("FUMIGÈNES", "", None, (), 25, JAUNE_M, 1.45, 2.3, y=0.52), ded, 0.8)
    with o.place(6.2, 0, 13.2, ry=8): fumigene(o, "#c9a22c")
    with o.place(10.4, 0, 13.4, ry=-34): fumigene(o, "#6d3f8a")
    ajouree(o.plan([(10.6, 0.09, 11.8), (15.6, 0.09, 11.8), (15.6, 0.09, 15.2), (10.6, 0.09, 15.2)], lambda T: flaque(T, "#5d3a78", 7815, 0.16, 0.56), D=3.6))


# ------------------------------------------------------------------------------------------------ rangers
@ouvrable("t4_caisse_rangers", (1, 1, 1), matiere="carton")
def t4_caisse_rangers(o):
    """Grand carton de rangers neuves, rabats ouverts, une paire essayée devant."""
    c = avec(carton, "#8f7850", 7821, 0.18, apres=lambda T: T.ombre_bord(0.14, 0.35))
    def av(T): c(T); T.texte("RANGERS", T.w * 0.47, T.h_ * 0.70, 1.6, "#2b2d22", force=0.95, etire=0.92)
    f = (c, {"D": 3.4}); w, h, p = 11.0, 5.8, 8.6
    def ded(T): T.fond("#2b2014"); [(T.mettre(T.rect(x - 0.75, y - 1.3, x + 0.75, y + 1.4, 0.4), "#2b2722", 1, haut=0.5, rond=0.5), T.mettre(T.rect(x - 0.45, y - 1.0, x + 0.45, y + 0.1, 0.3), "#0f0d0b", 1), [T.mettre(T.trait(x - 0.4, y + 0.3 + 0.3 * k, x + 0.4, y + 0.3 + 0.3 * k, 0.12), "#8a8062", 1) for k in range(3)]) for x in (1.2, 3.0, 5.2, 7.0, 9.3) for y in (2.0, 5.6) if (x, y) != (5.2, 5.6)]; T.ombre_bord(0.3, 0.7)
    with o.place(8.0, 0, 5.6, ry=1):
        o.boite((-w / 2, 0, -p / 2), (w / 2, h, p / 2), None, "", a=(av, {"D": 5}), g=f, d=f, r=(c, {"D": 1.4})); i, k = w / 2 - 0.1, p / 2 - 0.1; cr = o.ouv(1.2, 4.4); dedans_boite(o, -i, h - cr, -k, i, h, k, assombri(c, 0.7), 2)
        with o.si_ferme(): o.plan([(-i, h - 1.2, -k), (i, h - 1.2, -k), (i, h - 1.2, k), (-i, h - 1.2, k)], ded, D=4.6, ao=0.4)
        with o.si_ouvert(): o.plan([(-i, h - cr, -k), (i, h - cr, -k), (i, h - cr, k), (-i, h - cr, k)], fond_fouille("#3a2c1a", 7823, 3, "#c9bfa6"), D=3.2, ao=0.5)
        for (l, dx, dz, ry, a) in ((w, 0, p / 2, 0, 164), (p, w / 2, 0, 90, 112), (w, 0, -p / 2, 180, 6), (p, -w / 2, 0, 270, 100)):
            with o.place(dx, h, dz, ry=ry):
                with o.place(0, 0, 0, rx=a): o.plan([(-l / 2, 2.8, 0), (l / 2, 2.8, 0), (l / 2, 0, 0), (-l / 2, 0, 0)], c, ("rabat", l == w), 3.4, double=True)
        with o.si_ferme(), o.place(1.4, h - 0.9, 0.6, ry=24): soulier(o, "#26221d", 1, 21, "#14120f")
    for x, z, a in ((9.4, 12.4, 14), (12.0, 12.2, -12)):
        with o.place(x, 0, z - 0.4, ry=a): soulier(o, "#26221d", 1, 21, "#14120f")


# ------------------------------------------------------------------------------------------------ lampes
def lanterne(o, coul="#59603f"):
    """Lampe-tempête : réservoir, globe, chapeau, anse."""
    r = avec(peinture, coul, 7831, 0.45, 0.15)
    with o.piece("lanterne" + coul):
        o.cylindre((0, 0, 0), (0, 1, 0), [(1.2, 1.1), (1.3, 0)], 7, r, haut=r, D=4.6, plein=False); o.cylindre((0, 1.1, 0), (0, 1, 0), [(0.75, 2.0), (0.92, 0)], 7, lambda T: (T.fond("#c9c4a4"), T.c.__imul__((0.75 + 0.4 * lisse(0.6, 0.0, np.abs(T.s - T.w / 2)))[..., None]), T.mettre(np.abs(T.s) - 0.10, coul, 1)), D=5); o.cylindre((0, 3.1, 0), (0, 1, 0), [(0.45, 0.9), (1.15, 0)], 7, r, haut=r, D=4.6, plein=False)
        def anse(T): vide(T); decoupe(T, uni("#8d9092"), ligne_souple(T, [(0.2, T.h_), (0.3, 1.2), (T.w / 2, 0.25), (T.w - 0.3, 1.2), (T.w - 0.2, T.h_)]) - 0.13)
        ajouree(o.plan([(-1.35, 5.2, 0), (1.35, 5.2, 0), (1.35, 1.0, 0), (-1.35, 1.0, 0)], anse, "anse", 6, double=True, ao=0.1))


@ouvrable("t4_caisse_lampes", (1, 1, 1), matiere="bois")
def t4_caisse_lampes(o):
    """Caisse de lampes de campagne dans la paille, lampes-tempête et torches, l'une posée devant."""
    def ded(T):
        paille_m(T, 9); T.c *= 0.8
        for x, y in ((2.2, 2.4), (5.4, 5.6), (12.0, 2.6)): T.mettre(T.disque(x, y, 1.35), "#59603f", 1, haut=0.5, rond=0.5); T.mettre(np.abs(T.disque(x, y, 0.85)) - 0.12, "#2f3422", 0.9); T.mettre(T.disque(x, y, 0.45), "#2b2d22", 1)
        for x, y, a in ((5.6, 1.8, 0.2), (9.0, 6.0, -0.3), (12.0, 6.4, 0.5)): u, v = math.cos(a), math.sin(a); T.mettre(T.trait(x - 1.4 * u, y - 1.4 * v, x + 0.8 * u, y + 0.8 * v, 0.7), "#4a5134", 1, haut=0.5, rond=0.3); T.mettre(T.trait(x + 0.8 * u, y + 0.8 * v, x + 1.6 * u, y + 1.6 * v, 1.1), "#2b2e22", 1, haut=0.55, rond=0.3)
        T.ombre_bord(0.35, 0.7)
    with o.place(8.0, 0, 7.0): caisse_ouverte(o, 15.0, 3.8, 9.0, bois_m("LAMPES", "", None, (), 27, JAUNE_M, 1.4, 1.9, y=0.52), ded, 0.8)
    with o.si_ferme(), o.place(10.6, 3.7, 5.4, ry=14, rz=90): lanterne(o)
    with o.place(12.4, 0, 13.6, ry=-20): lanterne(o)
    with o.place(6.0, 0, 13.4, ry=20): lampe_torche(o, "#4a5134")


# ------------------------------------------------------------------------------------------------ mines à effet dirigé
def mine_dirigee(o):
    """Mine cintrée sur ses pieds, « FACE ENNEMI »."""
    m = lambda T: (plastique(T, "#59603f", 7851, 0.25, 0.5), T.crasse(0.15, 7852)); X, Z = (-2.9, -1.0, 1.0, 2.9), (-0.5, 0.2, 0.2, -0.5)
    with o.piece("mined"):
        for i in range(3):
            q = np.array([(X[i], 4.0, Z[i]), (X[i + 1], 4.0, Z[i + 1]), (X[i + 1], 1.2, Z[i + 1]), (X[i], 1.2, Z[i])]); o.plan(q, m, ("fa", i), 5); e = q.copy(); e[:, 2] -= 0.8; o.plan(e[[1, 0, 3, 2]], m, ("ar", i), 3); o.plan([q[0] - (0, 0, 0.8), q[1] - (0, 0, 0.8), q[1], q[0]], m, ("hm", i), 4)
        o.plan([(-2.9, 4.0, -1.3), (-2.9, 4.0, -0.5), (-2.9, 1.2, -0.5), (-2.9, 1.2, -1.3)], m, "bg", 4); o.plan([(2.9, 4.0, -0.5), (2.9, 4.0, -1.3), (2.9, 1.2, -1.3), (2.9, 1.2, -0.5)], m, "bd", 4)
        def tx(T): vide(T); T.texte("FACE", T.w / 2, 0.55, 0.85, "#d6cfb0", force=1.0); T.texte("ENNEMI", T.w / 2, 1.65, 0.85, "#d6cfb0", force=1.0, etire=0.95); T.a = np.where(np.abs(T.c - hexa("#d6cfb0")).sum(-1) < 0.35, 1.0, 0.0)
        ajouree(o.plan([(-2.3, 3.8, 0.26), (2.3, 3.8, 0.26), (2.3, 1.5, 0.26), (-2.3, 1.5, 0.26)], tx, D=6.4, ao=0.0))
        a = avec(acier, "#6b7352", 7853, "s", 0.3)
        for x in (-1.9, 1.9): [o.barre((x, 1.4, -0.3), (x + s * 0.9, 0, 0.5 * s - 0.3), 0.18, 0.3, a, "ahr", D=4, cle="pied") for s in (-1, 1)]


@ouvrable("t4_caisse_claymore", (1, 1, 1), matiere="bois")
def t4_caisse_claymore(o):
    """Caisse de mines à effet dirigé, l'une dressée devant, dévidoir de fil et poignée de mise à feu."""
    def ded(T):
        paille_m(T, 11); T.c *= 0.75
        for i in range(3):
            x, y = 2.6 + 4.4 * i, 2.4 + 0.5 * (i % 2); q = T.t + 0.12 * (T.s - x) ** 2 * 0.5; T.mettre(np.maximum(np.abs(T.s - x) - 1.9, np.abs(q - y) - 0.75), "#59603f", 1, haut=0.55, rond=0.25); T.mettre(np.maximum(np.abs(T.s - x) - 1.5, np.abs(q - y) - 0.10), "#3a402a", 0.9); T.mettre(np.minimum(T.disque(x - 0.6, y - 0.3, 0.2), T.disque(x + 0.6, y - 0.3, 0.2)), "#17190f", 1)
        for x, y in ((3.0, 6.0), (7.0, 6.2), (11.4, 5.8)): T.mettre(T.disque(x, y, 1.25), "#4a5134", 1, haut=0.45, rond=0.3); T.mettre(np.maximum(np.abs((T.disque(x, y, 0) / 0.28) % 1 - 0.5) - 0.2, T.disque(x, y, 1.05)), "#23251f", 0.8); T.mettre(T.disque(x, y, 0.35), "#17190f", 1)
        T.ombre_bord(0.35, 0.7)
    with o.place(8.0, 0, 7.0): caisse_ouverte(o, 15.0, 4.2, 9.0, bois_m("MINES", "", ("#8f2c26", 0.12, 0.26), (), 29, JAUNE_M, 1.5, 2.1, y=0.58), ded, 0.8)
    with o.place(5.4, 0, 13.6, ry=10): mine_dirigee(o)
    ve = toile_m("#4a5134", 17); fi = lambda T: (caoutchouc(T, "#23251f", 7855), T.mettre(np.abs((T.t / 0.3) % 1 - 0.5) - 0.18, "#0f110d", 0.8))
    with o.place(12.0, 0, 13.2, ry=30): o.cylindre((0, 0, 0), (0, 1, 0), [(1.4, 1.5), (1.4, 1.2), (0.9, 1.2), (0.9, 0.3), (1.4, 0.3), (1.4, 0)], 7, fi, haut=lambda T: (plastique(T, "#4a5134", 7856, 0.25), T.mettre(T.disque(T.w / 2, T.h_ / 2, 0.35), "#17190f", 1)), D=4.2, plein=False)
    fil(o, [(11.0, 0.3, 13.0), (9.4, 0.12, 14.2), (7.6, 0.12, 13.0), (6.0, 1.8, 13.0)], 0.12, avec(uni("#17190f")), 3, 2.4)


# ------------------------------------------------------------------------------------------------ portant à brelages
@meuble("t4_portant_brelages", (2, 2, 1), matiere="metal")
def t4_portant_brelages(o):
    """Portant de caserne : quatre brelages complets pendus, casque au bout, ceinturon tombé."""
    al = avec(peinture, "#566040", 7871, 0.5, 0.2); y = 23.4
    for x in (1.0, 31.0): o.boite((x - 0.45, 0.6, 2.6), (x + 0.45, y + 0.8, 3.5), al, "agdhr", D=2.4, cle="mont"); o.boite((x - 0.9, 0, 0.6), (x + 0.9, 0.6, 6.4), al, "agdh", D=3, cle="pied")
    tube(o, (1.0, y, 3.05), (31.0, y, 3.05), 0.42, avec(acier, "#8d9294", 7872, "s", 0.45), 6, 2.6)
    C = ("#5f6646", "#6b6a48", "#565d3c", "#6b7250")
    def brel(k):
        t = avec(tissu, C[k], 7873 + k, 0.045, 0.10, 0.3)
        def av(T):
            t(T); T.ombre_bord(0.14, 0.4); [T.mettre(np.abs(T.s - T.w * q) - 0.42, "#2f3422", 1, haut=0.2) for q in (0.22, 0.78)]; e = (T.w - 0.6) / 3; y0 = T.h_ * 0.48
            for i in range(3): x = 0.3 + e * i; T.mettre(T.rect(x + 0.1, y0, x + e - 0.1, T.h_ - 1.0, 0.2), C[k], 1, haut=0.5, rond=0.2); T.mettre(np.abs(T.rect(x + 0.1, y0, x + e - 0.1, T.h_ - 1.0, 0.2)) - 0.08, "#23261b", 0.9); T.mettre(T.rect(x + 0.2, y0 + 0.1, x + e - 0.2, y0 + 1.1, 0.15), "#3a402a", 1, haut=0.55, rond=0.1); T.mettre(T.disque(x + e / 2, y0 + 0.85, 0.2), "#8d9294", 1, haut=0.6)
            T.mettre(T.rect(T.w * 0.34, 1.0, T.w * 0.66, 3.2, 0.15), "#4a5134", 1, haut=0.35, rond=0.15); T.mettre(np.abs(T.t - T.h_ + 0.5) - 0.42, "#2f3422", 1, haut=0.3); T.mettre(np.abs(T.rect(T.w / 2 - 0.6, T.h_ - 1.0, T.w / 2 + 0.6, T.h_ - 0.05, 0.1)) - 0.14, "#8d9294", 1, haut=0.4)
        with o.piece("brel%d" % k):
            o.boite((-2.6, -9.4, -1.1), (2.6, 0, 1.1), t, "gdh", D=3.6, a=(av, {"D": 4.6}), r=(t, {"D": 1.4}), b=(t, {"D": 1.6}))
            def ban(T): vide(T); [decoupe(T, avec(tissu, "#2f3422", 7879, 0.03, 0.05, 0.2), T.trait(T.w * (0.22 if s < 0 else 0.78), T.h_, T.w / 2 + s * 0.3, 0.5, 0.75)) for s in (-1, 1)]; decoupe(T, avec(acier, "#8d9294", 7880, "s", 0.4), np.abs(T.disque(T.w / 2, 0.6, 0.5)) - 0.14)
            ajouree(o.plan([(-2.6, 3.6, 0.0), (2.6, 3.6, 0.0), (2.6, -0.1, 0.4), (-2.6, -0.1, 0.4)], ban, "bretelles", 4.6, double=True, ao=0.1))
    for i, x in enumerate((5.4, 12.0, 18.6, 25.2)):
        with o.place(x, y - 3.2, 3.2, ry=(4, -5, 3, -4)[i]): brel(i)
    with o.place(29.6, y + 0.4, 3.2, ry=-30, rz=9): casque_lourd(o)
    def cein(T): vide(T); decoupe(T, avec(tissu, "#3a402a", 7881, 0.03, 0.05, 0.2), np.abs(np.hypot((T.s - T.w / 2) / (T.w / 2 - 0.5), (T.t - T.h_ / 2) / (T.h_ / 2 - 0.5)) - 0.85) * 2.4 - 0.34); decoupe(T, uni("#a48c4e"), T.rect(T.w / 2 - 0.7, T.h_ - 1.5, T.w / 2 + 0.7, T.h_ - 0.3, 0.1))
    ajouree(o.plan([(13.4, 0.14, 4.0), (20.0, 0.14, 4.0), (20.0, 0.14, 7.8), (13.4, 0.14, 7.8)], cein, D=4.6, ao=0.2))
