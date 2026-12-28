"""Conteneurs de butin de la maison et de la rue (heraliz_loot), refaits : mêmes identifiants, même place et mêmes collisions (conteneurs.json),
dix fois moins de faces. Dos au mur en z = 0, avant vers +z. Leurs états de bloc et leurs objets sont écrits par fabriquer_rue2.py."""
from outils_rue2 import *
import matieres as _matieres
from articles import bacs, batterie, boite_seule, cable_, chaussures, huile, linge_plie, linge_vrac, outils, pots, silhouettes, peindre_corps, croix_blanche, etiquette  # noqa: F401
from archives import face_carton, carton_ouvert, rayonnage, KRAFT  # noqa: F401
from bureau import page
from salon import dos_livres, drap, habit, livre, matelas_nu, oreiller, tranches, LIVRES  # noqa: F401


# ------------------------------------------------------------------------------------------------ petites pièces
class Copie:
    """Seconde toile de même forme, pour peindre une matière puis n'en garder qu'une partie."""
    def __init__(self, T): self.__dict__.update({k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in T.__dict__.items()})
    def __getattr__(self, k): return getattr(Toile, k).__get__(self)


def ligne_souple(T, pts, n=8):
    """Distance à une ligne souple passant par les points."""
    L = _matieres.courbe(pts, n); d = np.full(T.s.shape, 1e9)
    for (a, b), (c, e) in zip(L[:-1], L[1:]): d = np.minimum(d, T.trait(a, b, c, e))
    return d


def fil_bois(clair, fonce, g, use=0.5, contraste=0.6, sale=0.10):
    """Peintre d'un bois veiné dans le sens de la longueur de la face."""
    def p(T): bois(T, clair, fonce, g=g, sens="t" if T.h_ > T.w else "s", contraste=contraste, use=use); T.crasse(sale, g + 1, 0.4, 0.8, (0.20, 0.14, 0.08))
    return p


def cavite(o, x0, y0, z0, x1, y1, z1, p, faces="rgdb", D=2.5, ao=0.6, **k):
    """Parois vues du dedans d'une case ouverte devant : r le fond, g et d les côtés, b le bas, h le plafond."""
    Q = {"r": [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], "g": [(x0, y1, z1), (x0, y1, z0), (x0, y0, z0), (x0, y0, z1)], "d": [(x1, y1, z0), (x1, y1, z1), (x1, y0, z1), (x1, y0, z0)],
         "b": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], "h": [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)]}
    return {q: o.plan(Q[q], k.get(q, p), D=D, ao=ao) for q in faces}


def moulure(T, x0, y0, x1, y1, trait="#2b1b10", bombe=0.9):
    """Panneau de porte : filet creux, centre bombé."""
    d = T.rect(x0, y0, x1, y1, 0.05); T.h -= 0.16 * lisse(0.12, -0.12, d); T.mettre(np.abs(d) - 0.07, trait, 0.6); T.c *= np.where(d < 0, 0.95, 1.0)[..., None]
    if bombe: e = d + bombe; T.h += 0.15 * lisse(0.25, -0.25, e); T.mettre(np.abs(e) - 0.04, trait, 0.35)


def glace(T, x0, y0, x1, y1, g=1, eclat=None):
    """Miroir ancien, piqué sur les bords ; eclat : coup au point donné, morceaux manquants."""
    d = T.rect(x0, y0, x1, y1, 0.2); k = T.m(d); T.h = np.where(d < 0, -0.05, T.h); T.c = mel(T.c, hexa("#6d7c83"), k); T.c = mel(T.c, hexa("#93a3a9"), k * 0.55 * lisse(1.0, 0.0, (T.t - y0) / (y1 - y0))); q = ((T.s - x0) * 0.9 + (T.t - y0) * 0.45) / (y1 - y0)
    for a, b, f in ((0.24, 0.38, 0.40), (0.43, 0.47, 0.25), (0.72, 0.80, 0.18)): T.c = mel(T.c, hexa("#cfdadd"), f * k * lisse(a, a + 0.015, q) * lisse(b, b - 0.015, q))
    T.c = mel(T.c, hexa("#43382c"), 0.70 * k * lisse(0.70, 0.92, bruit3(T.P, 1.5, g, 4) + 0.50 * np.exp(-np.clip(-d, 0, 9) / 0.55))); T.b += 0.45 * k; T.mettre(np.abs(d) - 0.10, "#2b1b10", 0.75)
    if eclat: cx, cy = eclat; fissure(T, cx, cy, g + 1, 8, 4.6, "#d3dee1", 1); T.mettre(T.poly([(cx, cy), (cx + 1.9, cy + 0.5), (cx + 1.3, cy + 2.6), (cx + 0.2, cy + 1.5)]), "#2c1d13", 1, haut=-0.05)


def bouton(o, x, y, z, p, l=0.9, h=0.8, e=0.6, faces="agh", cle="bouton"): o.boite((x - l / 2, y - h / 2, z), (x + l / 2, y + h / 2, z + e), (p, {"ao": 0.3}), faces, D=5, cle=cle)


LAITON = avec(acier, "#a48c4e", 2003, "s", 0.5); FERRAILLE = avec(fonte, "#5a5c5b", 2004, 0.5)


def bande(o, pts, w, p, D=4.5, cle=None, double=False, **k):
    """Tissu ou papier qui suit une ligne (x, y, z du milieu), large de w le long de x."""
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])): o.plan([(a[0] - w / 2, a[1], a[2]), (a[0] + w / 2, a[1], a[2]), (b[0] + w / 2, b[1], b[2]), (b[0] - w / 2, b[1], b[2])], p, None if cle is None else (cle, i), D, double, **k)


# ------------------------------------------------------------------------------------------------ armoire ancienne
@ouvrable("t2_armoire", (1, 2, 1), matiere="bois")
def t2_armoire(o):
    """Armoire de grand-mère : un battant à miroir piqué, l'autre ouvert sur les manteaux, un drap qui a glissé jusqu'au sol."""
    p = fil_bois("#7f5839", "#4b3120", 2010, 0.6); noir = lambda T: (bois(T, "#4a3524", "#2e2016", g=2011, sens="t" if T.h_ > T.w else "s", contraste=0.4, use=0), T.ombre_bord(0.25, 1.2))
    def flanc(T): p(T); moulure(T, 1.1, 1.0, T.w - 1.0, T.h_ * 0.42); moulure(T, 1.1, T.h_ * 0.42 + 1.0, T.w - 1.0, T.h_ - 1.2)
    fl = (flanc, {"D": 3.2}); o.boite((0.7, 1.3, 0.2), (15.3, 29.0, 8.4), None, "", g=fl, d=fl, r=(p, {"D": 1.2}))
    def tiroir(T): p(T); d = T.rect(0.9, 0.8, T.w - 0.9, T.h_ - 0.7, 0.05); rainure(T, d, 0.16, 0.85); T.h += 0.10 * T.m(d); e = d + 0.7; T.mettre(np.abs(e) - 0.04, "#2b1b10", 0.35); T.mettre(T.disque(T.w / 2, 2.0, 0.42), "#a48c4e", 1, haut=0.05, rond=0.1); T.mettre(T.rect(T.w / 2 - 0.09, 1.9, T.w / 2 + 0.09, 2.5), "#140d08", 1)
    o.plan([(0.7, 7.2, 8.4), (15.3, 7.2, 8.4), (15.3, 1.3, 8.4), (0.7, 1.3, 8.4)], tiroir, D=4.2); o.plan([(0.7, 29.0, 8.4), (15.3, 29.0, 8.4), (15.3, 27.3, 8.4), (0.7, 27.3, 8.4)], p, D=3.5, ao=0.5); o.plan([(14.4, 27.3, 8.4), (15.3, 27.3, 8.4), (15.3, 7.2, 8.4), (14.4, 7.2, 8.4)], p, D=3.5)
    for x in (4.2, 11.8): bouton(o, x, 4.2, 8.4, LAITON, 1.5, 0.5, 0.5, "ahb", "tirette")
    def miroir(T): p(T); glace(T, 1.0, 1.1, T.w - 1.0, T.h_ * 0.76, 2012, (T.w * 0.62, T.h_ * 0.30)); moulure(T, 1.0, T.h_ * 0.76 + 0.9, T.w - 1.0, T.h_ - 1.0, bombe=0.7)
    o.boite((0.7, 7.3, 8.4), (8.1, 27.3, 9.0), p, "gdh", a=(miroir, {"D": 4.6}), D=3); bouton(o, 7.55, 16.4, 9.0, LAITON, 0.7, 0.9, 0.55, "agdh")
    # dedans : tringle, manteaux, tablette, linge plié
    cavite(o, 8.1, 7.2, 0.6, 14.4, 27.3, 8.4, noir, "rgdbh", 2.2); o.boite((8.1, 12.7, 0.6), (14.4, 13.3, 8.2), p, "ah", D=3); o.barre((8.1, 26.1, 4.4), (14.4, 26.1, 4.4), 0.5, 0.5, LAITON, "a", D=3)
    def penderie(T):
        vide(T)
        for x, l, b, c, g in ((0.1, 1.5, 11.6, "#5b3b30", 1), (1.5, 1.7, 9.8, "#3b4a56", 2), (3.0, 1.4, 11.9, "#6a6350", 3), (4.3, 1.6, 10.6, "#7a3a32", 4)):
            d = T.poly([(x + l * 0.36, 0.5), (x + l * 0.64, 0.5), (x + l, 2.0), (x + l, b), (x, b), (x, 2.0)]); k = T.m(d, 0.2); u = (T.s - x) / l; T.c = mel(T.c, hexa(c) * (0.55 + 0.55 * np.sin(math.pi * np.clip(u, 0, 1)) ** 0.7 * (0.86 + 0.3 * bruit3(P3(T.s * 2.2, T.t * 0.25, g), 1, g, 2)))[..., None], k); T.a = np.maximum(T.a, k); T.mettre(np.maximum(d, np.abs(T.s - x - l * 0.5 - 0.12 * np.sin(T.t)) - 0.05), "#15100c", 0.5)
            q = T.m(T.trait(x + l / 2, 0.5, x + l / 2, 0) - 0.09, 0.2); T.c = mel(T.c, hexa("#9a9ea0"), q); T.a = np.maximum(T.a, q)
    def cintres(T):
        vide(T)
        for x, a in ((1.3, 0.0), (3.7, 0.15)):
            d = np.minimum(np.minimum(T.trait(x - 1.1, 2.7, x, 1.4 + a), T.trait(x, 1.4 + a, x + 1.1, 2.7)), T.trait(x - 1.1, 2.7, x + 1.1, 2.7)) - 0.10; k = T.m(np.minimum(d, T.trait(x, 1.4 + a, x, 0.15) - 0.08), 0.2); T.c = mel(T.c, hexa("#9a9ea0"), k); T.a = np.maximum(T.a, k)
    with o.si_ferme():
        o.plan([(8.2, 26.6, 4.6), (14.3, 26.6, 4.6), (14.3, 14.2, 4.6), (8.2, 14.2, 4.6)], penderie, D=5.5, ao=0.35)
        with o.place(8.5, 7.2, 7.4): linge_plie(o, "agh", 5.6, 4.6, 5.2, ("#8a7f6a", "#6f4a3a", "#c9c0aa", "#56656b"), "linge_armoire", ep=1.15)
    with o.si_ouvert():                                                                                     # fouillée : deux cintres nus, un habit tombé au fond
        o.plan([(8.6, 26.3, 4.4), (13.9, 26.3, 4.4), (13.9, 22.6, 4.4), (8.6, 22.6, 4.4)], cintres, D=5.5, ao=0.35, double=True); habit(o, 11.2, 7.2, 4.6, "#6f4a3a", 14, 2012, 4.6, 3.4, 0.8)
    t = drap("#cbbfa5", 2013, 0.30)
    def linge(T): t(T); T.c = mel(T.c, hexa("#8d7647"), 0.35 * lisse(0.58, 0.82, bruit3(T.P, 0.35, 2014, 3))); T.ombre_bord(0.18, 0.35, "gd"); T.mettre(np.minimum(np.abs(T.s - 0.42), np.abs(T.w - 0.42 - T.s)) - 0.06, "#8a7a58", 0.45)
    bande(o, [(10.0, 13.6, 5.4), (10.0, 13.7, 8.6), (10.1, 12.2, 9.3), (10.3, 1.0, 10.3), (10.6, 0.15, 13.4)], 3.3, linge, 4.2)
    # battant ouvert vers nous
    def dehors(T): p(T); moulure(T, 1.0, 1.1, T.w - 1.0, T.h_ * 0.60); moulure(T, 1.0, T.h_ * 0.60 + 1.0, T.w - 1.0, T.h_ - 1.1)
    def dos(T): noir(T); T.c *= 1.5; moulure(T, 1.0, 1.1, T.w - 1.0, T.h_ - 1.1, bombe=0)
    with o.place(15.2, 7.3, 8.6, ry=o.ouv(55, 90)): o.boite((-6.6, 0, -0.6), (0, 20.0, 0), p, "gh", a=(dehors, {"D": 3.4}), r=(dos, {"D": 2.6}), D=3)
    # corniche à deux gradins, pieds
    o.boite((0.35, 29.0, 0.2), (15.65, 30.1, 9.2), p, "agd", D=3.6, b=(p, {"D": 1.5})); o.boite((0, 30.1, 0.2), (16, 31.5, 9.9), p, "agdhb", D=3.6, h=(lambda T: (p(T), poussiere(T, 0.35, 2015)), {"D": 2}), b=(p, {"D": 1.5}))
    for x in (0.9, 13.3): o.boite((x, 0, 6.5), (x + 1.8, 1.3, 8.4), p, "agd", D=4, cle="pied")
    o.boite((1.2, 0, 1.0), (14.8, 1.3, 6.4), avec(uni("#1b120b")), "agd", D=1.2)
    with o.place(1.0, 0, 14.0, ry=6): chaussures(o, "agdh", 0)


# ------------------------------------------------------------------------------------------------ bacs à ordures
def bac_ordures(o, coul, couv, texte, num, dedans, g):
    """Bac roulant : cuve évasée, bourrelet, couvercle entrouvert, roues ; dedans : ce qui dépasse sous le couvercle."""
    def c(T): plastique(T, coul, g, 0.20, 0.5); T.crasse(0.30, g + 1, 0.5, 1.0, (0.20, 0.18, 0.13)); T.c *= (1 + 0.10 * (bruit3(T.P, 0.35, g + 2, 3) - 0.5))[..., None]
    def v(T): plastique(T, couv, g + 3, 0.22, 0.6); T.crasse(0.18, g + 4, 0.4, 0.2, (0.22, 0.19, 0.13))
    B, H = (4.9, 11.7, 2.2, 8.4), (3.7, 12.9, 1.0, 10.1); yb, yh = 1.0, 12.4
    def devant(T):
        c(T); T.crasse(0.25, g + 9, 0.8, 1.4, (0.18, 0.15, 0.10)); m = T.w / 2
        for x in (m - 3.2, m + 3.2): T.mettre(np.maximum(np.abs(T.s - x) - 0.22, np.maximum(1.0 - T.t, T.t - T.h_ + 0.8)), None, haut=0.22, rond=0.2)
        T.texte(texte, m, 2.9, 1.05, "#d9d8ce", etire=0.88, force=0.85); T.texte(num, m + 0.2, 7.0, 2.3, "#d6d3c4", angle=4, force=0.88); T.usure(coul, 0.7, 0.14, g + 5, 1.5)
        T.mettre(T.rect(m - 2.6, 9.4, m - 0.4, 10.7, 0.05), "#cfc8b4", 0.9); lignes(T, m - 2.4, 9.6, m - 0.6, 10.6, 0.36, "#5c6066", 0.8, 3, 0.12)
    f = lambda a, b, d, e: [(a[0], yh, a[1]), (b[0], yh, b[1]), (d[0], yb, d[1]), (e[0], yb, e[1])]
    o.plan(f((H[0], H[3]), (H[1], H[3]), (B[1], B[3]), (B[0], B[3])), devant, D=5); o.plan(f((H[0], H[2]), (H[0], H[3]), (B[0], B[3]), (B[0], B[2])), c, "flanc", D=3.4); o.plan(f((H[1], H[3]), (H[1], H[2]), (B[1], B[2]), (B[1], B[3])), c, "flancd", D=3.4); o.plan(f((H[1], H[2]), (H[0], H[2]), (B[0], B[2]), (B[1], B[2])), c, D=1.5)
    o.boite((3.2, 12.2, 0.5), (13.4, 13.2, 10.7), c, "agd", D=4, b=(c, {"D": 1.2}), cle="bourrelet"); dedans(o)
    with o.si_ouvert(): o.plan([(3.25, 13.15, 0.55), (13.35, 13.15, 0.55), (13.35, 13.15, 10.65), (3.25, 13.15, 10.65)], lambda T: (c(T), setattr(T, "c", T.c * 0.30)), D=1.5, ao=0.5)       # couvercle levé : le haut de la cuve se voit
    with o.place(8.3, 13.2, 0.6, rx=o.ouv(-9.5, -64)):
        def dessus(T): v(T); T.mettre(np.abs(T.rect(1.0, 0.8, T.w - 1.0, T.h_ - 1.0, 0.5)) - 0.12, None, haut=0.10, rond=0.1); poussiere(T, 0.25, g + 6)
        def dessous(T): v(T); T.c *= 0.45
        o.coussin((-5.3, 0.1, -0.3), (5.3, 1.1, 10.7), v, 0.55, "agdr", D=3.8, h=dessus); o.boite((-5.2, 0.05, -0.2), (5.2, 0.1, 10.6), dessous, "b", D=1.5); o.boite((-2.2, 0.2, 10.7), (2.2, 0.75, 11.3), v, "agdhb", D=4)
    def flasque(T): plastique(T, "#1e2022", g + 7, 0.2); r = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); T.mettre(np.abs(r - 1.15) - 0.08, "#0c0d0e", 0.9); T.mettre(r - 0.9, "#3b3f42", 1, haut=0.12, rond=0.15); T.mettre(r - 0.32, "#8d9194", 1, haut=0.1, rond=0.1)
    for x, a in ((4.4, -1), (12.2, 1)): o.cylindre((x, 1.75, 1.95), (a, 0, 0), [(1.75, 1.0), (1.75, 0)], 8, avec(caoutchouc, "#1a1b1d", g + 8), cle="roue", haut=flasque, D=4, plein=False, avant=(0, 1, 0))
    for x in (5.3, 10.1): o.boite((x, 0, 6.9), (x + 1.2, 1.1, 8.1), c, "agd", D=3, cle="patte")


def sac_noir(T, g=2025, coul="#1d1f21"):
    """Plastique de sac poubelle : plis brillants."""
    q = bruit3(T.P, (0.9, 0.45, 0.9), g, 4); T.fond(coul); T.h += 0.9 * q; T.c *= (0.65 + 0.75 * q)[..., None]; T.c = mel(T.c, hexa("#767c80"), 0.55 * lisse(0.60, 0.68, q) * lisse(0.76, 0.70, q)); T.b += 0.35


def glissiere(T, x0, x1, y):
    """Fermeture à glissière : ruban sombre, fil clair, tirette qui pend."""
    k = np.maximum(x0 - T.s, T.s - x1); T.mettre(np.maximum(np.abs(T.t - y) - 0.24, k), "#17181b", 1, haut=-0.05, rond=0.05); T.mettre(np.maximum(np.abs(T.t - y) - 0.06, k), "#8d8a80", 0.8); T.mettre(T.rect(x1 - 0.9, y - 0.05, x1 - 0.55, y + 0.85, 0.08), "#b9b4a6", 1, haut=0.1, rond=0.08)


def boite_couchee(o, v=0):
    with o.place(0, 0, 0, rz=90, sol=0): boite_seule(o, "", v)


def gobelet(o):
    """Gobelet de carton couché."""
    def p(T): T.fond("#ddd7c8"); T.mettre(np.abs(T.t - T.h_ * 0.55) - 0.55, "#8a5a3a", 0.95); T.mettre(T.t - 0.2, "#efece2", 1)
    with o.place(0, 0, 0, rz=82, sol=0):
        with o.piece("gobelet"): o.cylindre((0, 0, 0), (0, 1, 0), [(0.95, 2.4), (0.65, 0)], 6, p, haut=avec(uni("#4a3a2c")), bas=p, D=5, plein=False)


def bouteille_plastique(o, bouchon="#2f5a8f", eti="#b8433a"):
    """Bouteille d'eau vide et froissée, couchée le long de x."""
    def p(T): T.fond("#b9c6c9"); q = bruit3(T.P, (1.6, 1.0, 1.0), 2031, 3); T.h += 0.4 * q; T.c *= (0.78 + 0.42 * q)[..., None]; T.mettre(np.abs(T.t - T.h_ * 0.52) - T.h_ * 0.17, eti, 0.92); T.mettre(np.abs(T.t - T.h_ * 0.52) - T.h_ * 0.05, "#e6e2d6", 0.9); T.b += 0.3
    with o.piece("bouteille" + eti): o.cylindre((-2.2, 0.8, 0), (1, 0, 0), [(0.85, 3.2), (0.8, 0)], 6, p, bas=p, D=5, plein=False); o.cylindre((1.0, 0.8, 0), (1, 0, 0), [(0.32, 1.3), (0.85, 0)], 6, avec(uni("#c3ced1")), D=3); o.cylindre((2.25, 0.8, 0), (1, 0, 0), [(0.42, 0.5), (0.42, 0)], 4, avec(uni(bouchon)), haut=avec(uni(bouchon)), D=4)


@ouvrable("t1_bac_roulant", (1, 1, 1), matiere="metal")
def t1_bac_roulant(o):
    def dedans(o):
        o.coussin((4.2, 11.6, 3.0), (12.4, 14.3, 10.0), sac_noir, 1.0, "agd", D=3.5)
        with o.place(9.4, 13.4, 10.1, rx=30, rz=-14): o.plan([(-1.4, 1.6, 0), (1.4, 1.6, 0), (0.5, -1.9, 0), (-0.8, -1.7, 0)], sac_noir, D=4, double=True, ao=0.3)
    bac_ordures(o, "#2f5237", "#2a4831", "ORDURES", "14", dedans, 2020)
    with o.place(4.4, 0, 12.6, ry=35): boite_couchee(o, 0)
    page(o, 7.9, 0.12, 12.4, 18, 0, w=3.2, h=2.6, D=5)
    with o.place(12.0, 0, 12.4, ry=20): gobelet(o)


@ouvrable("t1_bac_recyclage", (1, 1, 1), matiere="metal")
def t1_bac_recyclage(o):
    ct = avec(carton, KRAFT, 2041, 0.12)
    def dedans(o):
        o.boite((4.2, 12.0, 2.0), (12.4, 13.3, 10.0), None, "", h=(avec(uni("#1c1d1e")), {"D": 1}))
        with o.place(6.2, 12.4, 9.2, rx=2, rz=7): o.boite((-1.9, -0.6, -4), (1.9, 1.5, 0.9), ct, "agdh", D=4)
        with o.place(10.2, 12.9, 10.0, rx=6, rz=-5): o.boite((-2.0, -0.6, -4), (2.0, 0.9, 1.4), avec(carton, "#c9c6bb", 2042, 0.1, apres=lambda T: T.mettre(T.rect(0.5, 0.4, T.w - 0.5, 0.9), "#3f6f8a", 0.8)), "agdh", D=4)
    bac_ordures(o, "#59636a", "#c79f2b", "TRI", "9", dedans, 2040)
    def aplati(T): ct(T); [T.mettre(np.abs(T.s - T.w * x) - 0.07, "#3a2a18", 0.6) for x in (0.36, 0.72)]; T.texte("HAUT", T.w * 0.54, T.h_ * 0.5, 0.9, "#4a3520", force=0.7)
    with o.place(4.4, 0.02, 12.8, ry=12): o.boite((-3.3, 0, -2.2), (3.3, 0.35, 2.2), ct, "agd", h=(aplati, {"D": 4.5}), D=4)
    with o.place(4.6, 0.35, 13.4, ry=-24): bouteille_plastique(o)
    with o.place(10.8, 0, 12.6, ry=38): bouteille_plastique(o, "#c79f2b", "#3f6f8a")


# ------------------------------------------------------------------------------------------------ sac de randonnée
@meuble("t2_sac_randonnee", (1, 1, 1), matiere="tissu")
def t2_sac_randonnee(o):
    """Grand sac à armature posé contre le mur : poche, sangles, gourde, tapis de sol roulé."""
    C, S = "#a0452f", "#2c3036"; t = avec(tissu, C, 2101, 0.035, 0.10, 0.35); s = avec(tissu, S, 2102, 0.045, 0.06, 0.4); sg = "#1b1d20"
    def corps(T):
        t(T); y = T.P[..., 1]; x = T.P[..., 0]; b = y < 2.1; T.c = np.where(b[..., None], hexa(S) * (0.9 + 0.25 * bruit3(T.P, 1.4, 2103, 3))[..., None], T.c); T.mettre(np.abs(y - 2.1) - 0.07, "#15171a", 0.7)
        T.mettre(np.where(y > 2.1, np.abs(np.abs(x - 7.5) - 2.9) - 0.05, 9), "#5f2a1d", 0.8, haut=-0.08, rond=0.05); T.crasse(0.22, 2104, 0.7, 0.8, (0.25, 0.20, 0.13))
    R = lambda y, z, rx, rz, c=0.45: ovale(7.5, y, z, rx, rz, 8, 0.5, c)
    with o.place(0, 0, 0, rx=-3, pivot=(8, 0, 0)):
        o.gaine([R(11.4, 3.7, 3.3, 2.5), R(7.6, 4.2, 3.85, 3.1), R(2.2, 4.2, 3.9, 3.15), R(0.15, 4.0, 3.2, 2.5)], corps, D=4, sauf=(5,))
        def rabat(T):
            t(T); T.mettre(np.abs(T.P[..., 1] - 11.35) - 0.10, "#5f2a1d", 0.8)
            if T.w > 2.4 and abs(T.n[2]) > 0.8: glissiere(T, 0.2, T.w - 0.2, T.h_ * 0.42)
        L = [R(13.0, 3.9, 2.6, 1.7), R(12.5, 4.0, 3.6, 2.7), R(10.9, 4.3, 3.95, 3.3)]; o.gaine(L, rabat, D=4, sauf=(5,)); o.bouchon(L[0][::-1], t, D=3)
        def poche(T): t(T); T.couture([(0.5, 0.6), (T.w - 0.5, 0.6), (T.w - 0.5, T.h_ - 0.5), (0.5, T.h_ - 0.5)], "#d6b9a4", ferme=True); glissiere(T, 0.7, T.w - 0.7, 1.5); T.mettre(T.rect(T.w / 2 - 1.0, 2.6, T.w / 2 + 1.0, 3.5, 0.1), "#d8d2c0", 0.95); lignes(T, T.w / 2 - 0.8, 2.75, T.w / 2 + 0.8, 3.4, 0.3, "#4a4e52", 0.8, 3, 0.1)
        o.coussin((4.9, 2.4, 6.3), (10.1, 7.8, 8.0), t, 0.8, "agd", D=4.2, a=poche, sa=t)
        def sangle(T): T.fond(sg); T.cotes("t", 1, 0.18); T.usure("#5c6066", 0.4, 0.05, 3)
        def clip(T): plastique(T, "#17181b", 5, 0.4); T.boucle(T.w / 2, T.h_ / 2, T.w * 0.8, T.h_ * 0.8, "#24262a", "#4a4e54", False)
        for x in (5.4, 9.6): o.barre((x, 12.4, 6.75), (x, 8.3, 7.45), 0.7, 0.16, sangle, "hag", haut=(0, 0.15, 1), D=5, cle="sangle"); o.boite((x - 0.5, 9.2, 7.2), (x + 0.5, 10.0, 7.6), clip, "agdh", D=6, cle="clip")
        def gourde(T): tole(T, "#5c7078", 2106, 0.9, "#a9adb0", 0.1, 0.3)
        o.cylindre((11.25, 2.4, 4.3), (0, 1, 0), [(0.45, 6.0), (0.95, 4.9), (0.95, 0)], 6, gourde, haut=avec(plastique, "#1d1f22", 5), D=4, plein=False); o.gaine([ovale(11.2, 5.0, 4.3, 1.15, 1.35, 6), ovale(11.0, 1.7, 4.3, 1.0, 1.2, 6)], s, D=4, sauf=(4,))
        def tapis(T): tissu(T, "#4d6f86", 2107, 0.02, 0.05, 0.2); [T.mettre(np.abs(T.t - y) - 0.36, sg, 1, haut=0.10, rond=0.1) for y in (T.h_ * 0.24, T.h_ * 0.76)]
        def bout(T): T.fond("#4d6f86"); d = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); a = np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2); T.mettre(np.abs(((d / 0.34 - a / (2 * math.pi)) % 1) - 0.5) - 0.13, "#22333f", 0.85)
        o.cylindre((3.1, 13.9, 2.9), (1, 0, 0), [(1.35, 8.9), (1.35, 0)], 8, tapis, haut=bout, bas=bout, D=4, plein=False)


# ------------------------------------------------------------------------------------------------ commode peinte
@ouvrable("t2_commode", (1, 1, 1), matiere="bois")
def t2_commode(o):
    """Commode peinte vert d'eau, vidée à la hâte : un tiroir tiré, un arraché et posé devant, le linge qui déborde."""
    V = "#7f9a86"
    def v(T):
        T.fond(V); voile(T, 0.12, 2201, 0.25); q = bruit3(P3(T.s * 0.35, T.t * 3.0, 2) if T.w > T.h_ else P3(T.t * 0.35, T.s * 3.0, 2), 1, 2202, 3); T.c *= (0.95 + 0.10 * q)[..., None]; T.usure("#8b6b47", 0.95, 0.24, 2203, 1.1)
        T.c = mel(T.c, hexa("#8b6b47"), 0.9 * lisse(0.74, 0.78, bruit3(T.P, 0.9, 2204, 4))); T.crasse(0.14, 2205, 0.5, 0.8, (0.25, 0.22, 0.14)); T.b += 0.08
    n = lambda T: (bois(T, "#4b3a29", "#33261a", g=2206, contraste=0.4, use=0), T.ombre_bord(0.25, 1.0)); bl = avec(bois, "#a98a62", "#7f6242", g=2207, contraste=0.5, use=0.2)
    def flanc(T): v(T); moulure(T, 1.0, 1.0, T.w - 1.0, T.h_ - 1.2, "#3d3a2c")
    fl = (flanc, {"D": 3.4}); o.boite((1.0, 0.9, 0.5), (15.0, 13.2, 9.8), None, "", g=fl, d=fl, r=(v, {"D": 1.2}))
    def face(T):
        v(T); T.a = np.minimum(T.a, 1 - np.maximum(T.m(T.rect(0.8, 0.6, T.w - 0.8, 3.7), 0.1), T.m(T.rect(0.8, 4.4, T.w - 0.8, 7.6), 0.1)))
        for y0, y1 in ((0.6, 3.7), (4.4, 7.6)): T.mettre(np.abs(T.rect(0.8, y0, T.w - 0.8, y1)) - 0.10, "#33281b", 0.7)
    ajouree(o.plan([(1.0, 13.2, 9.8), (15.0, 13.2, 9.8), (15.0, 0.9, 9.8), (1.0, 0.9, 9.8)], face, D=4))
    dessus = fil_bois("#80603f", "#553b26", 2208, 0.6)
    def plateau(T):
        dessus(T); poussiere(T, 0.22, 2209); d = np.hypot((T.s - T.w * 0.38) / 3.0, (T.t - T.h_ * 0.5) / 2.5); a = np.arctan2(T.t - T.h_ * 0.5, T.s - T.w * 0.38); r = 1 + 0.06 * np.cos(a * 14); k = lisse(r + 0.02, r - 0.02, d); T.c = mel(T.c, hexa("#d5cdb8"), 0.92 * k * (0.72 + 0.28 * (np.sin(d * 26) * np.cos(a * 14) > -0.3)))
    o.boite((0.6, 13.1, 0.4), (15.4, 13.9, 10.3), dessus, "agd", h=(plateau, {"D": 4}), D=4)
    # tiroir du haut, tiré
    def fac(T): v(T); d = T.rect(0.5, 0.45, T.w - 0.5, T.h_ - 0.45, 0.05); T.mettre(np.abs(d) - 0.06, "#3d3a2c", 0.5, haut=-0.05); T.ombre_bord(0.06, 0.3)
    porcelaine = avec(faience, "#ddd8c8", 2210, 0.2)
    def linge(T): linge_vrac(T, 2211, ("#b9b09a", "#8a4a40", "#5c7282", "#cfc7b2", "#7d7a5c"))
    zt = o.ouv(11.5, 14.4)                                                                                 # fouillée : le tiroir du haut tiré à fond, vide
    with o.si_ferme(): o.boite((1.9, 9.6, 9.8), (14.1, 12.5, 11.5), bl, "gd", h=(linge, {"D": 4}), D=3)
    with o.si_ouvert(): o.boite((1.9, 9.6, 9.8), (14.1, 12.5, zt), bl, "gd", D=3); caisse_vide(o, 1.9, 14.1, 9.8, zt, 10.0, 12.5, bl, 0.3, g=2213, bord=False, faces="agd")
    o.boite((1.7, 9.5, zt), (14.3, 12.7, zt + 0.6), v, "gdhb", a=(fac, {"D": 4.4}), D=3.5, b=(v, {"D": 1.5}))
    for x in (4.6, 11.4): bouton(o, x, 11.1, zt + 0.6, porcelaine)
    with o.si_ferme(): ch = drap("#c3b9a2", 2212, 0.35); bande(o, [(7.6, 12.3, 10.4), (7.7, 13.0, 11.7), (7.9, 12.4, 12.45), (8.2, 7.6, 12.6)], 3.0, ch, 4.2)
    # trou du tiroir arraché, tiroir du bas fermé
    cavite(o, 1.5, 5.4, 3.0, 14.5, 9.1, 9.75, n, "rgdb", 2.0); o.plan([(1.5, 12.9, 9.5), (14.5, 12.9, 9.5), (14.5, 9.2, 9.5), (1.5, 9.2, 9.5)], avec(uni("#1d150e")), D=1); o.boite((1.7, 1.5, 9.8), (14.3, 4.8, 10.3), v, "gdh", a=(fac, {"D": 4.4}), D=3.5)
    for x in (4.6, 11.4): bouton(o, x, 3.2, 10.3, porcelaine)
    # tiroir posé devant
    def rempli(T): linge(T); T.mettre(-T.rect(0.35, 0.35, T.w - 0.35, T.h_ - 0.1), "#a98a62", 1, haut=0.2)
    with o.place(8.9, 0, 13.0, ry=-5):
        o.boite((-6.2, 0, -1.9), (6.2, 3.1, 1.5), bl, "gd", h=o.ouv((rempli, {"D": 4}), None), D=3, r=(bl, {"D": 1.5}))
        with o.si_ouvert(): caisse_vide(o, -6.2, 6.2, -1.9, 1.5, 0.4, 3.1, bl, 0.3, g=2214, bord=False)
        o.boite((-6.4, 0, 1.5), (6.4, 3.3, 2.0), v, "gdh", a=(fac, {"D": 4.4}), D=3.5)
        for x in (-3.4, 3.4): bouton(o, x, 1.7, 2.0, porcelaine)
    with o.si_ferme(): habit(o, 5.0, 2.9, 12.4, "#8a4a40", 11, 10, 4.6, 3.0, 0.9)
    for x in (1.1, 13.7): o.boite((x, 0, 8.4), (x + 1.2, 0.9, 9.6), dessus, "agd", D=3, cle="pied")
    o.boite((1.3, 0, 1.0), (14.7, 0.9, 8.3), avec(uni("#1b140d")), "agd", D=1.2)


# ------------------------------------------------------------------------------------------------ matelas contre le mur
@meuble("t1_matelas", (1, 2, 1), matiere="tissu")
def t1_matelas(o):
    """Matelas de coutil rayé affaissé contre le mur, auréolé et déchiré ; un oreiller et une couverture au pied."""
    def raye(T):
        T.fond("#d2cab6"); x = T.P[..., 0] if abs(T.n[0]) < 0.9 else T.s * 1.0; r = np.abs((x / 2.0) % 1 - 0.5) * 2.0; T.mettre(r - 0.24, "#7890a3", 0.62); T.mettre(np.abs(r - 0.55) - 0.05, "#7890a3", 0.50); T.trame(0.02); T.grain(0.03, 3, 2301)
        Y = T.P[..., 1]; q = bruit3(T.P, 0.17, 2302, 3); T.c = mel(T.c, hexa("#a8935f"), 0.40 * lisse(0.50, 0.66, q)); T.c = mel(T.c, hexa("#7f693d"), 0.16 * lisse(0.50, 0.54, q) * lisse(0.62, 0.54, q)); T.c = mel(T.c, hexa("#5f5238"), 0.55 * lisse(8.0, 0.0, Y + 3 * (q - 0.5)))
    def face(T):
        raye(T); X, Y = T.P[..., 0], T.P[..., 1]
        for i, x in enumerate((3.6, 8.0, 12.4)):
            for j in range(4):
                y = 4.6 + 7.2 * j + (3.6 if i == 1 else 0)
                if y > 29: continue
                dx, dy = X - x, Y - y; d = np.hypot(dx, dy); T.h -= 0.30 * np.exp(-(d / 1.3) ** 2); pli = np.exp(-np.minimum(np.abs(dx - dy), np.abs(dx + dy)) / 0.16) * np.exp(-d / 1.3); T.c *= (1 - 0.16 * np.exp(-d / 0.8) - 0.20 * pli)[..., None]; T.mettre(d - 0.26, "#8f8a78", 1, haut=0.14, rond=0.2)
        T.mettre(T.rect(T.w - 2.6, T.h_ - 2.2, T.w - 0.9, T.h_ - 0.9, 0.05), "#e3ddcc", 0.95) if T.P[..., 1].mean() < 6 else None
    def cote(T):
        T.fond("#c9c1ad"); T.trame(0.02); T.grain(0.04, 3, 2308); T.c = mel(T.c, hexa("#6b5d40"), 0.55 * lisse(9.0, 0.0, T.P[..., 1])); r = np.abs((T.s / 1.15) % 1 - 0.5) * 1.15; T.mettre(r - 0.10, "#7890a3", 0.45); T.mettre(np.minimum(T.s, T.w - T.s) - 0.15, "#5f7384", 0.9, haut=0.15, rond=0.12); T.ombre_bord(0.10, 0.4, "gd")
    L = [(30.0, 3.5, 0.3), (23.5, 3.1, 0.4), (15.5, 4.3, 1.0), (7.5, 6.7, 3.0), (0.0, 9.3, 5.4)]; x0, x1, b, e = 1.0, 15.0, 1.5, 1.1
    A_ = [[(x0, y, zb), (x0, y, zf - e), (x0 + b, y, zf), (x1 - b, y, zf), (x1, y, zf - e), (x1, y, zb)] for y, zf, zb in L]
    for h, q in zip(A_[:-1], A_[1:]):
        for i, pe in enumerate((cote, raye, face, raye, cote)): o.plan([h[i], h[i + 1], q[i + 1], q[i]], pe, D=4 if i == 2 else 3.4)
    h = A_[0]; o.plan([h[0], h[5], h[4], h[1]], cote, D=3); o.plan([h[1], h[4], h[3], h[2]], raye, D=3)
    oreiller(o, 10.0, 0.1, 11.0, 10, 8.0, 4.4, 0, "#cfc7b2", 7, 2.1); habit(o, 4.4, 0, 11.0, "#6c4a3a", 12, -14, 6.4, 4.4, 1.7)


# ------------------------------------------------------------------------------------------------ trousse de premiers secours sur son tabouret
@ouvrable("t2_trousse_secours", (1, 1, 1), matiere="metal")
def t2_trousse_secours(o):
    """Boîte de secours en tôle, ouverte sur un tabouret : bandes, flacons, compresses ; un rouleau a filé jusqu'au sol."""
    b = fil_bois("#8a6540", "#5a3d25", 2401, 0.7); t = avec(tole, "#d3d2c6", 2402, 0.9, "#7d6a4e", 0.18, 0.2); X, Z = 8.4, 5.5
    def assise(T): b(T); T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, T.w * 0.36)) - 0.07, "#3a2616", 0.4)
    o.cylindre((X, 4.9, Z), (0, 1, 0), [(3.0, 0.9), (2.9, 0)], 8, b, haut=assise, D=4)
    for sx in (-1, 1):
        for sz in (-1, 1): o.barre((X + sx * 1.7, 5.0, Z + sz * 1.6), (X + sx * 2.7, 0, Z + sz * 2.5), 0.75, 0.75, b, "ahrb", haut=(0, 0, 1), D=3, cle="pied")
        o.barre((X + sx * 2.2, 2.2, Z - 2.1), (X + sx * 2.2, 2.2, Z + 2.1), 0.45, 0.45, b, "ahr", D=2.5, cle="barreau")
    o.barre((X - 2.3, 2.9, Z + 2.0), (X + 2.3, 2.9, Z + 2.0), 0.45, 0.45, b, "ah", D=2.5, cle="barreau2")
    x0, x1, y0, y1, z0, z1 = 5.5, 11.3, 5.8, 8.5, 3.3, 7.3
    def av(T): t(T); T.mettre(T.rect(T.w / 2 - 0.95, 0.5, T.w / 2 + 0.95, 2.3, 0.10), "#2f7a4f", 1, haut=0.03, rond=0.05); T.mettre(T.croix(T.w / 2, 1.4, 0.66, 0.44), "#efeee6", 1); T.mettre(T.t - 0.16, "#8d8c80", 0.7); [T.mettre(T.rect(x - 0.35, 0.0, x + 0.35, 0.75, 0.06), "#a9adb0", 1, haut=0.12, rond=0.1) for x in (1.1, T.w - 1.1)]
    o.boite((x0, y0, z0), (x1, y1, z1), t, "gdr", a=(av, {"D": 6.5}), D=4)
    def fouillis(T):
        T.fond("#2b2c2a")
        for x, y, q, c in ((1.1, 1.1, 0.85, "#e4e0d2"), (1.2, 2.9, 0.75, "#ded9ca"), (2.9, 0.9, 0.62, "#7a4a22"), (4.6, 1.2, 0.80, "#e4e0d2")): T.mettre(T.disque(x, y, q), c, 1, haut=0.3, rond=0.4); T.mettre(np.abs(T.disque(x, y, q * 0.5)) - 0.05, "#8d8775", 0.7)
        T.mettre(T.rect(2.1, 2.0, 5.3, 3.6, 0.05), "#d9dcd6", 1, haut=0.2, rond=0.1); T.mettre(T.rect(2.4, 2.3, 3.4, 2.7), "#2f7a4f", 0.9); lignes(T, 3.6, 2.3, 5.1, 3.3, 0.32, "#7f868b", 0.8, 4, 0.12)
    with o.si_ferme(): o.plan([(x0 + 0.1, y1 - 0.5, z0 + 0.1), (x1 - 0.1, y1 - 0.5, z0 + 0.1), (x1 - 0.1, y1 - 0.5, z1 - 0.1), (x0 + 0.1, y1 - 0.5, z1 - 0.1)], fouillis, D=6, ao=0.5)
    with o.si_ouvert(): caisse_vide(o, x0, x1, z0, z1, y0 + 0.5, y1, t, 0.15, 4, fond_fouille("#3a3b38", 2408, 2, "#dcd7c6"), bord=False)       # vidée : le fond de tôle, un bout de gaze
    def ded(T): t(T); T.c *= 0.86; T.mettre(np.abs(T.rect(0.4, 0.4, T.w - 0.4, T.h_ - 0.4, 0.1)) - 0.06, "#7d7c70", 0.6); T.mettre(T.rect(1.0, 0.8, T.w - 1.0, T.h_ - 0.8, 0.02), "#e6e1d2", 1); T.mettre(T.rect(1.3, 1.0, T.w - 1.3, 1.35), "#2f7a4f", 0.9); lignes(T, 1.3, 1.55, T.w - 1.3, T.h_ - 0.95, 0.32, "#4a4e52", 0.8, 6, 0.12)
    with o.place((x0 + x1) / 2, y1, z0, rx=-12): o.boite((-2.9, 0, -0.5), (2.9, 3.5, 0), t, "gdh", a=(ded, {"D": 6}), r=(t, {"D": 2}), D=4)
    def gaze(T): T.fond("#dcd7c6"); T.trame(0.035); T.grain(0.04, 3, 2405); T.ombre_bord(0.16, 0.2, "gd"); T.c = mel(T.c, hexa("#8a3a2c"), 0.55 * lisse(0.70, 0.80, bruit3(T.P, 0.9, 2406, 3)))
    bande(o, [(7.0, 8.2, 6.4), (7.0, 8.62, 7.3), (6.9, 7.6, 7.75), (6.6, 1.2, 8.6), (6.5, 0.15, 10.0), (6.3, 0.12, 12.2)], 1.3, gaze, 5.5)
    def rouleau(T): gaze(T); T.mettre(np.abs(T.disque(T.w / 2, T.h_ / 2, 0.3)) - 0.06, "#8d8775", 0.8)
    o.cylindre((5.7, 0.62, 12.5), (1, 0, 0), [(0.62, 1.3), (0.62, 0)], 6, gaze, haut=rouleau, bas=rouleau, D=5, plein=False)
    def ambre(T): plastique(T, "#7a4a22", 2407, 0.45); T.mettre(np.abs(T.t - T.h_ * 0.55) - T.h_ * 0.28, "#e2ddcd", 0.95); T.mettre(np.abs(T.t - T.h_ * 0.40) - 0.12, "#2f7a4f", 0.9)
    with o.place(9.6, 0.75, 11.4, ry=-30): o.cylindre((0, 0, 0), (1, 0, 0), [(0.75, 1.9), (0.75, 0)], 6, ambre, bas=ambre, D=5, plein=False); o.cylindre((1.9, 0, 0), (1, 0, 0), [(0.4, 0.9), (0.45, 0)], 6, avec(plastique, "#1d1f22", 5), haut=avec(plastique, "#1d1f22", 5), D=4, plein=False)
    page(o, 9.0, 0.12, 13.0, 16, 2, w=2.6, h=1.8, D=6)


# ------------------------------------------------------------------------------------------------ malle de voyage
@ouvrable("t2_malle", (1, 1, 1), matiere="bois")
def t2_malle(o):
    """Malle de voyage au couvercle bombé, lattes et cornières de laiton, entrouverte sur une couverture."""
    CUIR, LAT = "#5c3a26", ("#93704a", "#664a2f"); x0, x1, z0, z1, y1 = 0.5, 15.5, 0.7, 8.3, 5.5
    def toile(T, g=2501): T.fond("#6f6047"); T.trame(0.05); voile(T, 0.16, g, 0.3); T.grain(0.05, 4, g + 1, 2); T.crasse(0.20, g + 2, 0.5, 0.6, (0.22, 0.17, 0.10)); T.usure("#a08a62", 0.55, 0.25, g + 3, 1.2)
    def latte(T, d, sens): q = T.m(d); L = Copie(T); bois(L, *LAT, g=2505, sens=sens, contraste=0.6, use=0); T.c = mel(T.c, L.c, q); T.h += 0.22 * lisse(0.0, 0.18, -d); T.mettre(np.abs(d) - 0.05, "#22170d", 0.5)
    def coin(T, x, y, r=1.5):
        d = np.maximum(np.abs(T.s - x) - r, np.abs(T.t - y) - r); T.mettre(d, "#9c8248", 1, haut=0.16, rond=0.12, brillant=0.4); T.mettre(np.abs(d) - 0.05, "#3d3018", 0.6); [T.mettre(T.disque(x + a * r * 0.55, y + b * r * 0.55, 0.15), "#c9b074", 1, haut=0.06, rond=0.1) for a in (-1, 1) for b in (-1, 1)]
    def ceinture(T, x):
        d = np.abs(T.s - x) - 0.62; T.mettre(d, CUIR, 1, haut=0.20, rond=0.12); k = T.m(d); T.c *= (1 - k * 0.12 * (bruit3(T.P, 1.4, 2506, 3) - 0.5) * 4)[..., None]; T.couture([(x - 0.42, 0), (x - 0.42, T.h_)], "#c9a97c"); T.couture([(x + 0.42, 0), (x + 0.42, T.h_)], "#c9a97c")
    def etiq(T, x, y, w, h, c, g): T.mettre(T.rect(x, y, x + w, y + h, 0.12), "#d2c7a6", 0.92, haut=0.02); T.mettre(np.abs(T.rect(x + 0.2, y + 0.2, x + w - 0.2, y + h - 0.2, 0.08)) - 0.05, c, 0.8); lignes(T, x + 0.4, y + 0.45, x + w - 0.4, y + h - 0.35, 0.40, c, 0.8, g, 0.14, 0)
    def av(T):
        toile(T); [latte(T, np.abs(T.t - y) - 0.42, "s") for y in (0.45, T.h_ - 0.45)]; latte(T, np.abs(T.s - 7.5) - 0.42, "t")
        [ceinture(T, x) for x in (3.6, 11.4)]; [coin(T, x, y) for x in (0, T.w) for y in (0, T.h_)]; etiq(T, 8.7, 1.5, 2.0, 1.5, "#7d3a2e", 3); etiq(T, 5.0, 2.6, 1.7, 1.3, "#3b5668", 5)
    def cote(T): toile(T); [latte(T, np.abs(T.t - y) - 0.42, "s") for y in (0.45, T.h_ - 0.45)]; [coin(T, x, y) for x in (0, T.w) for y in (0, T.h_)]; [T.mettre(T.rect(T.w / 2 + a - 0.45, 1.9, T.w / 2 + a + 0.45, 2.9, 0.1), "#9c8248", 1, haut=0.14, rond=0.1) for a in (-1.9, 1.9)]
    ct = (cote, {"D": 4}); o.boite((x0, 0, z0), (x1, y1, z1), None, "", a=(av, {"D": 5}), g=ct, d=ct, r=(toile, {"D": 1.4}))
    def poignee(T): vide(T); L = ligne_souple(T, [(0.4, 0.4), (0.7, 1.5), (T.w / 2, 1.9), (T.w - 0.7, 1.5), (T.w - 0.4, 0.4)]); k = T.m(L - 0.34, 0.2); T.c = mel(T.c, hexa(CUIR), k); T.a = np.maximum(T.a, k); T.h += 0.2 * lisse(0.34, 0.0, L)
    for x, s in ((x0, -1), (x1, 1)): z = (z0 + z1) / 2; ajouree(o.plan([(x + s * 0.12, 3.9, z + s * 2.4), (x + s * 0.12, 3.9, z - s * 2.4), (x + s * 0.62, 1.4, z - s * 2.4), (x + s * 0.62, 1.4, z + s * 2.4)], poignee, "poignee", 5, double=True, ao=0.3))
    def dedans(T): linge_vrac(T, 2508, ("#7a3a32", "#a89a78", "#4f6470", "#6b6a49")); T.ombre_bord(0.35, 0.8)
    with o.si_ferme(): o.plan([(x0 + 0.3, y1 - 0.2, z0 + 0.3), (x1 - 0.3, y1 - 0.2, z0 + 0.3), (x1 - 0.3, y1 - 0.2, z1 - 0.1), (x0 + 0.3, y1 - 0.2, z1 - 0.1)], dedans, D=3)
    with o.si_ouvert(): caisse_vide(o, x0, x1, z0, z1, 0.9, y1, lambda T: (T.fond("#8a6f5a"), T.trame(0.04), T.grain(0.05, 4, 2516, 2)), 0.35, g=2517)
    # couvercle bombé
    prof = [(z0 - 0.15, 0.0), (z0 + 0.1, 1.2)] + [((z0 + z1) / 2 - 3.55 * math.cos(math.pi * k / 4), 1.2 + 1.75 * math.sin(math.pi * k / 4)) for k in (1, 2, 3)] + [(z1 - 0.1, 1.2), (z1 + 0.15, 0.0)]
    def dessus(T):
        toile(T, 2510); [latte(T, np.abs(T.t - y) - 0.36, "s") for y in ((T.h_ - 0.36,) if abs(T.n[2]) > 0.9 else (T.h_ * 0.5,) if T.n[1] > 0.95 else ())]; [ceinture(T, x + 0.15) for x in (3.6, 11.4)]
        if abs(T.n[2]) > 0.9: [T.mettre(np.abs(T.s - x) - 1.3, "#9c8248", 1, haut=0.12, rond=0.1, brillant=0.4) for x in (0, T.w)]
        if T.n[1] > 0.5: poussiere(T, 0.22, 2511)
    with o.place(0, y1, z0 + o.ouv(0, 0.9), rx=o.ouv(-9.5, -58)):
        X0, X1 = x0 - 0.15, x1 + 0.15
        for (za, ya), (zb, yb) in zip(prof[1:-1], prof[2:]): o.plan([(X0, ya, za - z0), (X1, ya, za - z0), (X1, yb, zb - z0), (X0, yb, zb - z0)], dessus, D=4)
        o.bouchon([(X0, y, z - z0) for z, y in prof], toile, "joue", D=3.5); o.bouchon([(X1, y, z - z0) for z, y in prof[::-1]], toile, "joued", D=3.5)
        def dessous(T): toile(T, 2512); T.c *= 0.45
        o.plan([(X0, 0, z1 - z0 + 0.15), (X1, 0, z1 - z0 + 0.15), (X1, 0, -0.1), (X0, 0, -0.1)], dessous, D=1.5)
        def fermoir(T): acier(T, "#a48c4e", 2513, "t", 0.5); T.mettre(T.disque(T.w / 2, T.h_ * 0.62, 0.28), "#17110a", 1)
        o.boite((7.0, -1.7, z1 - z0 + 0.15), (9.0, 1.0, z1 - z0 + 0.45), fermoir, "agdh", D=5)
    def couv(T): tissu(T, "#7a3a32", 2515, 0.03, 0.10, 0.1); [T.mettre(np.abs((q / 1.5) % 1 - 0.5) * 1.5 - 0.10, "#2b2b2e", 0.5) for q in (T.s, T.t)]; T.ombre_bord(0.15, 0.3)
    bande(o, [(5.9, 5.6, 7.2), (5.9, 5.75, 8.45), (5.9, 3.6, 8.62)], 3.4, couv, 4.5)


# ------------------------------------------------------------------------------------------------ étagères de garage et de cave
def petit_carton(o, w, h, p, nom, texte="", coul=KRAFT, g=2601, faces="agdh"):
    c = avec(carton, coul, g, 0.12, apres=lambda T: T.ombre_bord(0.14, 0.3))
    def av(T):
        c(T); T.mettre(np.abs(T.s - T.w * 0.5) - 0.45, "#c0a067", 0.5)
        if texte: T.texte(texte, T.w / 2, T.h_ * 0.55, min(1.0, T.h_ * 0.28), "#33291c", etire=0.9)
    def de(T): c(T); T.mettre(np.abs(T.t - T.h_ / 2) - 0.45, "#c0a067", 0.7); T.mettre(np.abs(T.t - T.h_ / 2) - 0.05, "#4c3822", 0.6)
    with o.piece("pcarton" + nom): o.boite((0, 0, -p), (w, h, 0), c, "".join(q for q in faces if q not in "ah"), D=3.5, a=(av, {"D": 5}), h=(de, {"D": 3}))


def aerosols(o, n=3, g=0):
    """Bombes de peinture et burettes, découpées sur deux rangs."""
    C = ("#a8322a", "#2f5a8f", "#d0a02c", "#3f6f4a", "#2b2d30")
    def f(T, k):
        for i in range(n):
            cx, b, c = 0.85 + 1.75 * i + 0.3 * k, T.h_, C[(i * 2 + k + g) % 5]; h = 3.9 - 0.5 * ((i + k) % 2); peindre_corps(T, T.rect(cx - 0.72, b - h + 0.7, cx + 0.72, b, 0.12), c, cx, 1.5); peindre_corps(T, T.poly([(cx - 0.72, b - h + 0.8), (cx - 0.40, b - h + 0.35), (cx + 0.40, b - h + 0.35), (cx + 0.72, b - h + 0.8)]), "#b9bcbe", cx, 1.4, 0.25); peindre_corps(T, T.rect(cx - 0.42, b - h - 0.45, cx + 0.42, b - h + 0.4, 0.12), c, cx, 0.9)
            T.mettre(T.rect(cx - 0.70, b - h * 0.55, cx + 0.70, b - h * 0.22), "#e2ddcd", 0.92); T.mettre(T.rect(cx - 0.45, b - h * 0.46, cx + 0.45, b - h * 0.40), "#4a4e52", 0.8)
    silhouettes(o, "aerosols%d%d" % (n, g), 1.75 * n + 0.3, 4.6, f, ((-0.8, 0), (-2.6, 1)), 6)


def marteau(o):
    """Marteau posé à plat, manche le long de x."""
    m = avec(bois, "#a5784a", "#7a5430", g=2611, contraste=0.5, use=0.6); f = avec(acier, "#8b9094", 2612, "s", 0.5)
    with o.piece("marteau"): o.boite((-2.6, 0.15, -0.28), (1.6, 0.7, 0.28), m, "agdh", D=4.5); o.boite((1.5, 0, -1.25), (2.5, 0.95, 1.25), f, "agdhr", D=4.5)


def flaque(T, coul, g, bord=0.12, reste=0.75):
    """Liquide répandu : contour irrégulier, reflet."""
    d = np.hypot((T.s - T.w / 2) / (T.w / 2), (T.t - T.h_ / 2) / (T.h_ / 2)) + 0.55 * (bruit3(T.P, 0.5, g, 3) - 0.5); T.fond(coul); T.c *= (0.86 + 0.24 * bruit3(T.P, 0.8, g + 1, 2))[..., None]; k = d < reste + bord; T.c = np.where((np.abs(d - reste) < 0.05)[..., None], T.c * 1.18, T.c); T.a = np.where(k, 1.0, 0.0); T.b += 0.4


@meuble("t1_etagere_garage", (1, 2, 1), matiere="metal")
def t1_etagere_garage(o):
    """Étagère étroite de garage : caisse à outils, casiers de vis, huiles, batterie, câble ; un pot de peinture renversé au pied."""
    with o.place(0.8, 0, 8.0):
        ys = (1.4, 8.9, 15.4, 21.3, 26.9); rayonnage(o, 14.9, 29.7, 7.4, ys, 24.0, "plein", "ar", "#6d7a84", 2.6)
        for x, y, ry, fn in ((1.7, 0, 3, lambda: outils(o, "ahgd", 0)), (10.9, 0, 0, lambda: boite_seule(o, "", 2)), (1.5, 1, 0, lambda: bacs(o, "ahgd", 0)), (11.2, 1, 0, lambda: boite_seule(o, "", 1)), (1.5, 2, 0, lambda: huile(o, "")), (9.6, 2, -4, lambda: petit_carton(o, 3.8, 3.4, 4.2, "vis", "VIS", "#b8a27c", 2621, "ahgd")),
                            (1.6, 3, 4, lambda: batterie(o, "ahgd", 0)), (7.3, 3, 0, lambda: cable_(o, "", 0)), (2.6, 4, -5, lambda: petit_carton(o, 8.4, 2.6, 5.2, "divers", "DIVERS", KRAFT, 2622, "ahgd"))):
            with o.place(x, ys[y], -1.0, ry=ry): fn()
    ajouree(o.plan([(1.4, 0.1, 9.0), (9.4, 0.1, 9.0), (9.4, 0.1, 13.8), (1.4, 0.1, 13.8)], lambda T: flaque(T, "#c9c3b2", 2623), D=4))
    with o.place(3.2, 1.45, 10.4, ry=-20): pot_peinture(o, 0, 0, 1.45, 2.9, "#8f9599", "", couche=True)
    with o.place(11.6, 0, 11.4, ry=24): marteau(o)


def bocaux_maison(o, nom, n, w, h, g):
    """Bocaux de conserves faites à la maison : couvercles à joint, étiquettes manuscrites, sur deux rangs."""
    C = ("#b5442c", "#c9822c", "#6f7f36", "#7a2638", "#d0a94a", "#8a5a34", "#4f6a35")
    def f(T, k):
        p = w / n
        for i in range(n):
            cx, b, c = p * (i + 0.5) + 0.2 * k, T.h_, C[(i * 3 + 2 * k + g) % 7]; l = p * 0.44; q = h * (0.80 + 0.2 * ((i * 2 + k + g) % 3) / 2); peindre_corps(T, T.rect(cx - l, b - q + 0.7, cx + l, b, 0.35), "#aebbb6", cx, 2 * l, 0.25); d = T.rect(cx - l + 0.10, b - q + 1.15, cx + l - 0.10, b - 0.12, 0.3); peindre_corps(T, d, c, cx, 2 * l, 0.20); r = np.random.default_rng(i + 9 * k + g)
            for _ in range(9): T.mettre(np.maximum(T.disque(cx + r.uniform(-0.75, 0.75) * l, b - r.uniform(0.3, q - 1.5), r.uniform(0.18, 0.36)), d), "#%02x%02x%02x" % tuple(int(min(1, x * r.uniform(0.72, 1.3)) * 255) for x in hexa(c)), 0.7)
            peindre_corps(T, T.rect(cx - l * 0.92, b - q, cx + l * 0.92, b - q + 0.75, 0.10), ("#b8bcbe", "#c8a24a", "#9a3a30")[(i + k + g) % 3], cx, 2 * l, 0.25); T.mettre(T.rect(cx - l * 0.66, b - q * 0.55, cx + l * 0.66, b - q * 0.26, 0.04), "#e6dfc9", 0.95); T.mettre(T.trait(cx - l * 0.45, b - q * 0.42, cx + l * 0.4, b - q * 0.44, 0.10), "#4a3a5a", 0.85); T.mettre(T.trait(cx - l * 0.45, b - q * 0.34, cx + l * 0.1, b - q * 0.35, 0.10), "#4a3a5a", 0.7)
    silhouettes(o, nom, w, h + 0.1, f, ((-0.7, 0), (-2.9, 1)), 6)


@meuble("t2_etagere_conserves", (1, 2, 1), matiere="bois")
def t2_etagere_conserves(o):
    """Étagère de cave en bois brut : bocaux maison, conserves, pommes de terre ; un bocal cassé au pied, une tresse d'ail."""
    b = fil_bois("#86694a", "#5b4430", 2650, 0.7, 0.65, 0.25); x0, x1, p = 0.9, 15.1, 5.7; ys = (1.7, 8.3, 14.6, 20.4, 26.2)
    for x in (x0, x1 - 1.1):
        o.boite((x, 0, p - 1.0), (x + 1.1, 29.9, p), b, "agdr", D=3.6, cle="montant"); o.boite((x, 0, 0.1), (x + 1.1, 29.9, 0.9), b, "agd", D=2.6, cle="montant2")
    def tab(T): b(T); T.mettre(np.minimum(np.abs(T.t - T.h_ / 3), np.abs(T.t - T.h_ * 2 / 3)) - 0.07, "#1c130b", 0.8, haut=-0.1); poussiere(T, 0.28, 2652)
    for i, y in enumerate(ys): o.boite((x0 + 0.05, y - 0.85, 0.15), (x1 - 0.05, y, p + 0.15), None, "", a=(b, {"D": 4}), h=(tab, {"D": 2.6, "ao": 0.6}), D=4, cle="tab", b=(b, {"D": 1.4}) if i > 2 else None)
    def cagette(T): vide(T); [pose_planche(T, b, T.rect(0, y, T.w, y + 0.95)) for y in (0.1, 1.35, 2.6)]; [pose_planche(T, b, T.rect(x, 0, x + 0.7, T.h_)) for x in (0.0, T.w - 0.7)]
    def patates(T):
        T.fond("#2a1f14"); r = np.random.default_rng(9)
        for _ in range(46): x, y, a, l = r.uniform(0.2, T.w - 0.2), r.uniform(0.2, T.h_ - 0.2), r.uniform(0, 3.1), r.uniform(0.65, 1.0); u, v = (T.s - x) * math.cos(a) + (T.t - y) * math.sin(a), -(T.s - x) * math.sin(a) + (T.t - y) * math.cos(a); d = (np.hypot(u / l, v / (l * 0.72)) - 1) * l; T.c *= (1 - 0.4 * np.exp(-np.maximum(d, 0) / 0.2) * (d > 0))[..., None]; T.mettre(d, ("#a98a56", "#9a7a48", "#b59662")[int(r.integers(3))], 1, haut=0.4, rond=0.6)
        T.grain(0.08, 5, 4)
    with o.place(2.3, ys[0], 5.2, ry=2):
        ajouree(o.plan([(0, 3.6, 0), (7.4, 3.6, 0), (7.4, 0, 0), (0, 0, 0)], cagette, D=5)); ajouree(o.plan([(7.4, 3.6, 0), (7.4, 3.6, -4.8), (7.4, 0, -4.8), (7.4, 0, 0)], cagette, D=4)); o.plan([(0.1, 3.0, -4.8), (7.3, 3.0, -4.8), (7.3, 3.0, -0.1), (0.1, 3.0, -0.1)], patates, D=4.5)
        o.plan([(0.1, 3.0, -0.15), (7.3, 3.0, -0.15), (7.3, 0, -0.15), (0.1, 0, -0.15)], lambda T: patates(T), D=3)
    def gres(T): faience(T, "#8f7a5c", 2655, 0.2, 0.35); T.mettre(np.abs(T.t - T.h_ * 0.30) - 0.09, "#4b5f78", 0.8); T.mettre(np.abs(T.t - T.h_ * 0.38) - 0.05, "#4b5f78", 0.8)
    o.cylindre((12.1, ys[0], 3.2), (0, 1, 0), [(1.45, 5.0), (1.75, 3.9), (1.5, 0)], 8, gres, haut=avec(bois, "#a08058", "#6f5434", g=2656, contraste=0.5, use=0.4), D=4, plein=False)
    with o.place(2.2, ys[1], 5.3): bocaux_maison(o, "bocaux_a", 5, 11.6, 5.0, 0)
    with o.place(2.3, ys[2], 5.4):
        with o.place(0, 0, 0, ry=-2): from_articles("conserves_v")(o, "ahgd")
    with o.place(11.7, ys[2], 4.6): boite_seule(o, "", 0)
    with o.place(2.1, ys[3], 5.2): bocaux_maison(o, "bocaux_b", 4, 8.4, 4.6, 3)
    with o.place(10.9, ys[3], 5.0, ry=-6): petit_carton(o, 3.0, 3.6, 4.0, "sel", "SEL", "#c9b48a", 2657, "ahg")
    with o.place(3.0, ys[4], 5.2, ry=4): petit_carton(o, 7.6, 3.3, 4.8, "bocaux", "BOCAUX", KRAFT, 2658, "ahgd")
    def ail(T):
        vide(T); r = np.random.default_rng(4); q = T.m(np.abs(T.s - T.w / 2 - 0.12 * np.sin(T.t * 2.2)) - 0.30, 0.2); T.c = mel(T.c, hexa("#a8905c") * (0.7 + 0.5 * np.abs(np.sin(T.t * 4)))[..., None], q); T.a = np.maximum(T.a, q)
        for i in range(12):
            x, y = T.w / 2 + (-1) ** i * r.uniform(0.45, 0.62), T.h_ - 0.8 - i * 0.58; d = np.hypot((T.s - x) / 0.78, (T.t - y) / 0.70) - 1; k = T.m(d * 0.7, 0.2); T.c *= (1 - 0.35 * np.exp(-np.maximum(d, 0) / 0.2) * (d > 0))[..., None]; T.c = mel(T.c, hexa(("#e6dccb", "#dccfc0", "#e2d3cc")[i % 3]) * (0.74 + 0.26 * np.sqrt(np.clip(1 - (d + 1) ** 2, 0, 1)) + 0.05 * np.cos((T.s - x) * 10))[..., None], k); T.a = np.maximum(T.a, k)
    ajouree(o.plan([(13.2, 23.6, p + 0.35), (15.9, 23.6, p + 0.35), (15.9, 14.6, p + 0.35), (13.2, 14.6, p + 0.35)], ail, D=5.5, ao=0.2))
    ajouree(o.plan([(5.0, 0.1, 5.4), (10.4, 0.1, 5.4), (10.4, 0.1, 8.0), (5.0, 0.1, 8.0)], lambda T: confiture(T), D=5))


def confiture(T):
    """Confiture répandue et verre cassé."""
    flaque(T, "#6d1f1c", 2661, 0.05, 0.62); r = np.random.default_rng(7)
    for _ in range(9): x, y, a = r.uniform(0.5, T.w - 0.5), r.uniform(0.3, T.h_ - 0.3), r.uniform(0, 6.2); d = T.poly([(x + r.uniform(0.3, 0.75) * math.cos(a + q), y + r.uniform(0.25, 0.6) * math.sin(a + q)) for q in (0, 2.2, 4.1)]); k = d < 0; T.c = np.where(k[..., None], hexa("#c3d0cb") * r.uniform(0.8, 1.1), T.c); T.a = np.where(k, 1.0, T.a)


def pose_planche(T, p, d):
    """Planche découpée dans une face à jour."""
    q = T.m(d, 0.2); L = Copie(T); p(L); T.c = mel(T.c, L.c, q); T.a = np.maximum(T.a, q); T.h += 0.16 * lisse(0.0, 0.15, -d)


def from_articles(nom):
    import articles
    return articles.ARTICLES[nom][3]


# ------------------------------------------------------------------------------------------------ pots de peinture
def pot_peinture(o, x, z, r, h, coul, nom, y=0.0, N=10, ry=0, ouvert=None, couche=False):
    """Pot de métal, étiquette continue sur le devant ; ouvert : couleur de la peinture restée dedans ; couche : renversé, couvercle parti."""
    lar = 2 * r * math.sin(math.pi / N); vu = N // 2 - 1; tour_ = lar * vu
    def paroi(T, u0=None):
        acier(T, "#a3a8ab", 2701, "s", 0.35); T.c *= (0.90 + 0.2 * bruit3(T.P, 0.8, 2702, 3))[..., None]
        if u0 is not None:
            u = T.s + u0; m = tour_ / 2; k = (T.t > h * 0.17) & (T.t < h * 0.90); T.c = np.where(k[..., None], hexa("#dedaca") * (0.94 + 0.10 * bruit3(T.P, 1.2, 2703, 2))[..., None], T.c); b = k & (T.t < h * 0.44); T.c = np.where(b[..., None], hexa(coul), T.c)
            goutte = np.minimum(np.hypot(u - m, T.t - h * 0.63) - h * 0.10, np.maximum(np.abs(u - m) - (T.t - h * 0.44) * 0.42, np.maximum(h * 0.44 - T.t, T.t - h * 0.63))); T.mettre(goutte, coul, 1); T.mettre(np.hypot(u - m, T.t - h * 0.30) - h * 0.075, "#e6e2d4", 0.95)
            T.mettre(np.where(k, np.abs(T.t - h * 0.78) - h * 0.018, 9), "#7d8286", 0.8); T.mettre(np.where(k, np.abs(T.t - h * 0.84) - h * 0.014, 9), "#a4a8a8", 0.8)
            for c in ((0.30, 0.55, 0.22), (0.72, 0.30, 0.10)): q = np.maximum(np.abs(u - tour_ * c[0]) - 0.16 - 0.10 * np.sin(T.t * 2.4), T.t - h * c[1]); T.mettre(q, coul, 0.95, haut=0.08, rond=0.1)
        T.mettre(np.minimum(np.abs(T.t - h * 0.08), np.abs(T.t - h * 0.95)) - 0.07, "#5d6165", 0.7, haut=0.10, rond=0.1); T.mettre(T.h_ - T.t - 0.12, "#4b4f52", 0.7)
    def couv(T): acier(T, "#adb2b4", 2704, "s", 0.45); d = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); T.mettre(np.abs(d - r * 0.88) - 0.10, "#5d6165", 0.8, haut=-0.1, rond=0.1); T.mettre(np.abs(d - r * 0.70) - 0.05, "#7d8286", 0.7); T.mettre(np.maximum(np.abs(d - r * 0.88) - 0.3, np.sin(3 * np.arctan2(T.t - T.h_ / 2, T.s - T.w / 2) + 1) * -1 + 0.4), coul, 0.8)
    def dedans(T): d = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); T.fond(ouvert or "#2a2c2e"); T.c *= (0.86 + 0.25 * bruit3(T.P, 1.1, 2705, 3))[..., None]; T.b += 0.3; T.mettre(r * 0.80 - d, "#6a6e70", 1, haut=0.2, rond=0.15); T.mettre(np.abs(d - r * 0.93) - 0.09, "#c0c4c6", 1)
    def cercle(k, y_): a = 2 * math.pi * (k - 0.5) / N; return np.array([r * math.sin(a), y_, r * math.cos(a)])
    with o.place(x, y, z, ry=ry):
        with o.place(0, 0, 0, rz=90 if couche else 0, sol=None):
            with o.piece("pot%d%d%s%s%d" % (round(r * 100), round(h * 10), coul, ouvert, couche)):
                for k in range(N):
                    j = (k + vu // 2) % N; u0 = j * lar if j < vu and nom else None; o.plan([cercle(k, h), cercle(k + 1, h), cercle(k + 1, 0), cercle(k, 0)], (lambda T, u0=u0: paroi(T, u0)), ("p", j if u0 is not None else "dos"), 4.5)
                o._bout_plat((0, h, 0), (0, 1, 0), r, N, dedans if ouvert or couche else couv, "haut", 4.5)
                if couche: o._bout_plat((0, 0, 0), (0, -1, 0), r, N, couv, "bas", 3)


@meuble("t1_pots_peinture", (1, 1, 1), matiere="metal")
def t1_pots_peinture(o):
    """Pots empilés, un ouvert avec son pinceau, un autre renversé ; bac et rouleau devant."""
    pot_peinture(o, 3.5, 3.7, 2.35, 4.6, "#3f6a86", "PEINTURE", ry=8); pot_peinture(o, 8.6, 3.5, 2.35, 4.6, "#b8b2a0", "ENDUIT", ry=-14); pot_peinture(o, 3.7, 3.5, 1.65, 3.2, "#a03a2c", "LAQUE", 4.6, 8, 20); pot_peinture(o, 12.9, 4.0, 1.65, 3.2, "#c49a34", "VERNIS", 0, 8, -20, ouvert="#a03a2c")
    man = avec(bois, "#b08a58", "#8a6638", g=2711, contraste=0.4, use=0.5); poils = lambda T: (T.fond("#b9a27c"), T.c.__imul__((0.75 + 0.4 * bruit3(P3(T.s * 5, T.t * 0.4, 1), 1, 3, 2))[..., None]), T.mettre(T.h_ - T.t - T.h_ * 0.45, "#a03a2c", 0.9))
    with o.place(12.6, 3.75, 4.2, ry=28, rz=-6): o.boite((-2.6, 0, -0.3), (0.4, 0.35, 0.3), man, "agdh", D=5); o.boite((0.4, -0.05, -0.55), (1.2, 0.4, 0.55), avec(acier, "#a9adb0", 5), "agdh", D=5); o.boite((1.2, 0, -0.55), (2.6, 0.35, 0.55), poils, "agdh", D=5)
    noir = avec(plastique, "#26282b", 2712, 0.25, 0.4)
    def fond_(T): plastique(T, "#26282b", 2713, 0.25); q = np.abs(((T.s + T.t) * 0.8) % 1 - 0.5); T.mettre(q - 0.12, "#3a3d41", 0.8, haut=0.08, rond=0.1); d = T.h_ * 0.52 - T.t + 0.6 * np.sin(T.s * 1.3); T.mettre(d, "#c9c3b2", 1, haut=0.1, rond=0.2); T.b += 0.2
    with o.place(4.4, 0, 10.0, ry=10):
        o.boite((-3.0, 0, -2.3), (3.0, 1.3, 2.3), noir, "agdr", D=4); ax = o.boite((-2.8, 0.2, -2.1), (2.8, 1.3, 2.1), (noir, {"ao": 0.5}), "agdr", D=2)
        for f in ax.values(): f.tl = f.tl + f.eu * f.w; f.eu = -f.eu; f.n = -f.n
        o.plan([(-2.8, 1.05, -2.1), (2.8, 1.05, -2.1), (2.8, 0.25, 2.1), (-2.8, 0.25, 2.1)], fond_, D=5, ao=0.5)
        def laine(T): T.fond("#d8d2c0"); T.grain(0.16, 4, 2715, 2); T.c = mel(T.c, hexa("#b8b2a0"), 0.5 * lisse(0.4, 0.7, bruit3(T.P, 0.9, 2716, 2)))
        o.cylindre((-1.9, 1.6, -0.3), (1, 0, 0), [(0.75, 3.6), (0.75, 0)], 6, laine, haut=laine, bas=laine, D=4, plein=False); o.barre((1.7, 1.6, -0.3), (2.6, 1.8, 0.5), 0.22, 0.22, FERRAILLE, "ah", D=3); o.barre((2.6, 1.8, 0.5), (1.4, 1.5, 3.6), 0.6, 0.6, avec(plastique, "#a03a2c", 5), "ahrd", D=4)
    with o.place(10.2, 1.65, 11.0, ry=205): pot_peinture(o, 0, 0, 1.65, 3.2, "#5d7a4e", "LASURE", 0, 8, 0, couche=True)
    ajouree(o.plan([(8.4, 0.1, 8.6), (14.8, 0.1, 8.6), (14.8, 0.1, 13.9), (8.4, 0.1, 13.9)], lambda T: flaque(T, "#5d7a4e", 2720, 0.1, 0.72), D=4))


# ------------------------------------------------------------------------------------------------ palette de cartons
@meuble("t1_palette_cartons", (2, 1, 1), matiere="carton")
def t1_palette_cartons(o):
    """Palette de livraison abandonnée : cartons fermés, un ouvert sur ses boîtes, film déchiré ; des conserves ont roulé."""
    b = fil_bois("#a88c62", "#7d6442", 2750, 0.6, 0.6, 0.25); X0, X1, Z0, Z1 = 6.2, 26.0, 0.8, 15.4
    def pont(T):
        b(T); p = (T.h_ if T.h_ < T.w else T.w); q = (T.t if T.h_ < T.w else T.s) / p * 5.4; k = q % 1.1; T.a = np.where(k < 0.92, 1.0, 0.0); T.h = np.where(k < 0.92, T.h - 0.12 * np.exp(-np.minimum(k, 0.92 - k) / 0.05), 0); T.mettre(np.where(k < 0.92, 9, 9), None)
        for x in (0.6, T.w / 2, T.w - 0.6):
            for i in range(5): T.vis(x, (i * 1.1 + 0.46) / 5.4 * p, 0.16, "#5d5a54") if T.h_ < T.w else None
    ajouree(o.plan([(X0, 2.6, Z0), (X1, 2.6, Z0), (X1, 2.6, Z1), (X0, 2.6, Z1)], pont, D=3.4)); o.boite((X0, 1.9, Z1 - 0.7), (X1, 2.6, Z1), b, "a", D=4)
    for x, s in ((X0, "g"), (X1, "d")): ajouree(o.boite((x - 0.01, 1.9, Z0), (x + 0.01, 2.6, Z1), pont, s, D=3.4)[s])
    for x in (X0, (X0 + X1) / 2 - 1.3, X1 - 2.6): o.boite((x, 0.5, Z1 - 2.4), (x + 2.6, 1.9, Z1), b, "agd", D=4, cle="de")
    for z in (Z0, (Z0 + Z1) / 2 - 1.2): o.boite((X0, 0.5, z), (X0 + 2.6, 1.9, z + 2.4), b, "ga", D=3, cle="deg"); o.boite((X1 - 2.6, 0.5, z), (X1, 1.9, z + 2.4), b, "da", D=3, cle="ded")
    o.boite((X0, 0, Z1 - 2.4), (X1, 0.5, Z1), b, "agdh", D=3.4); o.boite((X0 + 0.2, 0, Z0), (X1 - 0.2, 1.8, Z1 - 3.0), avec(uni("#17120c")), "a", D=1)
    def scotch(T, axe):
        q = (T.s - T.w / 2) if axe == "t" else (T.t - T.h_ / 2); T.mettre(np.abs(q) - 0.62, "#c3a368", 0.75); T.mettre(np.abs(np.abs(q) - 0.62) - 0.04, "#8a6d3e", 0.5)
    def caisse(o, w, h, p, nom, g, texte, faces="agdh"):
        c = avec(carton, KRAFT, g, 0.14, apres=lambda T: T.ombre_bord(0.14, 0.35))
        def av(T):
            c(T); T.mettre(np.maximum(np.abs(T.s - T.w / 2) - 0.62, T.t - 1.6), "#c3a368", 0.75); T.texte(texte, T.w * 0.5, T.h_ * 0.68, 1.05, "#3a2a18", etire=0.86, force=0.85)
            x, y = T.w - 2.4, T.h_ * 0.30; [T.mettre(np.minimum(T.trait(x + a, y + 0.9, x + a, y - 0.4, 0.22), T.poly([(x + a - 0.42, y - 0.3), (x + a + 0.42, y - 0.3), (x + a, y - 1.0)])), "#3a2a18", 0.85) for a in (0, 1.15)]
            T.mettre(T.rect(0.7, T.h_ * 0.14, 3.3, T.h_ * 0.44, 0.04), "#e2ddcd", 0.95); [T.mettre(T.rect(1.0 + 0.24 * i, T.h_ * 0.19, 1.0 + 0.24 * i + (0.07 if i % 3 else 0.14), T.h_ * 0.31), "#22252a", 0.9) for i in range(10)]; lignes(T, 1.0, T.h_ * 0.33, 3.4, T.h_ * 0.41, 0.28, "#4a4e52", 0.8, g, 0.1, 0)
        def de(T): c(T); scotch(T, "s"); T.mettre(np.abs(T.t - T.h_ / 2) - 0.05, "#4c3822", 0.5); poussiere(T, 0.2, g + 3)
        with o.piece(nom): o.boite((0, 0, -p), (w, h, 0), c, "".join(q for q in faces if q not in "ah"), D=3.4, a=(av, {"D": 4.6}), h=(de, {"D": 3}) if "h" in faces else None)
    with o.place(16.4, 2.6, 11.4, ry=2): caisse(o, 8.8, 7.2, 8.6, "cg", 2760, "FRAGILE")
    with o.place(17.6, 9.8, 10.2, ry=-9): caisse(o, 6.0, 4.0, 5.6, "cp", 2764, "LOT 7")
    with o.place(11.0, 2.6, 7.6, ry=-3): carton_ouvert(o, 1, 8.4, 6.6, 8.6, (38, 118, 70, 142))
    with o.place(4.4, 0, 13.2, ry=30): boite_couchee(o, 0)
    with o.place(5.4, 0, 8.4): boite_seule(o, "", 1)
    page(o, 3.9, 0.12, 9.4, 40, 1, w=2.4, h=3.2, D=5)
