"""Lignes électriques : poteau de bois (pied, fût, tête à traverse et isolateurs) et transformateur accroché."""
from outils_rue2 import *

R = 2.3                                                                                                      # rayon du poteau, le même dans chaque case


def fut(T):
    """Bois goudronné et fendu : tout dépend du tour du poteau, presque rien de la hauteur (les cases se raccordent)."""
    T.fond("#6a5540"); b = np.minimum(T.t, T.h_ - T.t); k = lisse(0.0, 3.0, b); q = bruit3(P3(T.s * 1.1, 3, 1), 1, 801, 2); T.c *= (0.88 + 0.22 * q)[..., None]; f = bruit3(P3(T.s * 4.0, 2, 7), 1, 802, 2); T.c *= (0.95 + 0.10 * f)[..., None]; T.h += 0.12 * f
    T.c *= (1 + 0.22 * k * (bruit3(P3(T.s * 1.2, T.t * 0.22, 5), 1, 803, 3) - 0.5))[..., None]; T.c = mel(T.c, hexa("#8b7a63"), 0.35 * k * lisse(0.55, 0.85, bruit3(P3(T.s * 1.4, T.t * 0.16, 9), 1, 804, 3)))
    x = T.w * 0.62 + 0.16 * np.sin(T.t * math.pi / 8); T.mettre(np.abs(T.s - x) - 0.07, "#33261a", 0.6, haut=-0.12, rond=0.08)


def bout_bois(T): T.fond("#77644c"); d = np.hypot(T.s - T.w / 2, T.t - T.h_ / 2); T.c *= (0.80 + 0.25 * np.sin(d * 7) ** 2)[..., None]; T.mettre(T.trait(T.w / 2, T.h_ / 2, T.w * 0.9, T.h_ * 0.3) - 0.10, "#1c140d", 0.8); T.crasse(0.4, 805)


galva = avec(acier, "#7f8586", 806, "s", 0.10); galva.__name__ = "galva"
cable_ = avec(caoutchouc, "#1f2123", 807)


@meuble("poteau_electrique_mat", (1, 1, 1), matiere="bois", noms=("Poteau électrique", "Utility Pole", "Столб ЛЭП"))
def poteau_electrique_mat(o):
    o.cylindre((8, 0, 8), (0, 1, 0), [(R, 16), (R, 0)], 8, fut, D=4, cle="fut"); o.solide((5.7, 0, 5.7, 10.3, 16, 10.3))


@meuble("poteau_electrique_pied", (1, 1, 1), matiere="bois", noms=("Pied de poteau électrique", "Utility Pole Base", "Основание столба ЛЭП"))
def poteau_electrique_pied(o):
    """Bas du poteau : goudron, plaque numérotée, gaine de terre, terre tassée."""
    def bas(T): fut(T); g = lisse(5.5, 1.5, T.h_ - T.t + 1.5 * bruit3(T.P, 0.7, 811, 2)); T.c = mel(T.c, hexa("#1e1a16"), 0.75 * g); T.c = mel(T.c, hexa("#4c5533"), 0.5 * lisse(0.5, 0.8, bruit3(T.P, 0.6, 812, 3)) * lisse(9, 3, T.h_ - T.t))
    o.cylindre((8, 0, 8), (0, 1, 0), [(R, 16), (R, 0)], 8, bas, D=4, avant=(-1, 0, 0))
    def terre(T): T.fond("#574b3a"); T.grain(0.18, 1.7, 813, 3); T.h += 0.6 * bruit3(T.P, 0.8, 814, 3)
    o.cylindre((8, 0, 8), (0, 1, 0), [(2.6, 1.2), (4.6, 0)], 8, terre, D=3)
    def num(T): tole(T, "#c3bfae", 815, 0.6, "#6d6f6c", 0.3); T.texte("47", T.w / 2, 0.95, 0.85, "#1c1d1f"); danger(T, T.w / 2, 2.8, 1.5); contour(T, 0.12, 0.10, 0.5)
    o.boite((6.6, 9.8, 10.1), (9.4, 14.0, 10.5), galva, "agdhb", a=(num, {"D": 7}), D=4)
    o.boite((9.9, 0, 7.3), (11.1, 16, 8.5), avec(peinture, "#6e7475", 816, 0.5, 0.25), "adr", D=3)
    o.solide((5.7, 0, 5.7, 10.3, 16, 10.3))


@meuble("poteau_electrique_tete", (3, 1, 1), matiere="bois", noms=("Tête de poteau électrique", "Utility Pole Top", "Верхушка столба ЛЭП"))
def poteau_electrique_tete(o):
    """Haut du poteau et sa traverse : isolateurs, un brisé, un bout de fil coupé qui pend."""
    o.cylindre((24, 0, 8), (0, 1, 0), [(R, 14.6), (R, 0)], 8, lambda T: fut(T), D=4, haut=bout_bois, avant=(0, 0, -1))
    tr = avec(bois, "#6f5a43", "#4a3a2a", 821, "s", 0, 0.6, 0.6)
    o.boite((2.4, 7.4, 10.0), (45.6, 9.8, 12.0), tr, "agdrhb", D=3)
    for x in (12.5, 35.5): o.barre((x, 7.6, 11.0), (24 + (1.6 if x > 24 else -1.6), 1.4, 10.2), 1.0, 0.4, galva, "ahrb", D=3, cle="jambe")
    o.boite((21.4, 7.9, 9.6), (26.6, 9.3, 12.4), galva, "adgh", D=3)
    def po(T): faience(T, "#5a2f22", 822, 0.05, 0.5); q = (T.P[..., 1] - 9.8) % 1.5; T.c *= (0.74 + 0.36 * lisse(0.2, 0.9, q))[..., None]
    for i, x in enumerate((5.0, 14.0, 34.0, 43.0)):
        if i != 2: o.cylindre((x, 9.8, 11), (0, 1, 0), [(0.8, 4.4), (1.6, 2.9), (1.2, 0)], 6, po, D=5, haut=po, cle="iso")
        else: o.cylindre((x, 9.8, 11), (0, 1, 0), [(1.4, 1.5), (1.2, 0)], 6, po, D=5, haut=avec(faience, "#d3ccbd", 823), cle="isocasse")
    fil(o, [(43.0, 13.6, 11.0), (43.6, 13.4, 12.6), (44.6, 9.4, 13.4), (44.2, 3.2, 13.6), (45.4, 0.4, 14.0)], 0.22, cable_, 3, 3); fil(o, [(14.0, 13.6, 11.0), (13.0, 13.2, 12.4), (12.4, 11.2, 13.0)], 0.22, cable_, 3, 3)
    fil(o, [(5.0, 13.8, 11.0), (12.0, 12.6, 8.6), (21.8, 12.9, 7.6)], 0.22, cable_, 3, 3)
    o.solide((21.7, 0, 5.7, 26.3, 14.6, 10.3), (2.4, 7.4, 9.8, 45.6, 9.8, 12.2))


@meuble("transformateur_poteau", (1, 1, 1), matiere="metal", noms=("Transformateur de poteau", "Pole Transformer", "Столбовой трансформатор"))
def transformateur_poteau(o):
    """Cuve accrochée au poteau, qui est dans la case de derrière."""
    gr = avec(peinture, "#848b88", 831, 0.7, 0.25)
    def cuve(T): gr(T); [T.mettre(np.abs(T.t - q) - 0.22, "#6c7371", 0.8, haut=0.25, rond=0.15) for q in (1.0, T.h_ - 1.2)]
    cv = avec(peinture, "#7d8481", 834, 0.12, 0.3); N = 8; C = (8, 1.4, 8.4); o.cylindre(C, (0, 1, 0), [(5.5, 10.6), (5.5, 0)], N, cuve, D=4, avant=(1, 0, 0), bas=gr); o.cylindre(C, (0, 1, 0), [(5.0, 11.7), (6.0, 11.0), (6.0, 10.3)], N, cv, D=4, haut=cv, avant=(1, 0, 0))
    for a in (-56, -45, -34, 34, 45, 56):
        with o.place(8, 0, 8.4, ry=a): o.boite((-0.25, 2.6, 5.0), (0.25, 10.4, 7.2), avec(tole, "#6e7573", 832, 0.5), "agdhb", D=2.5, cle="ailette")
    def po(T): faience(T, "#5a2f22", 822, 0.05, 0.5); q = (T.P[..., 1] - 13.0) % 1.1; T.c *= (0.74 + 0.36 * lisse(0.15, 0.7, q))[..., None]
    for x in (5.6, 10.4): o.cylindre((x, 13.0, 8.4), (0, 1, 0), [(0.5, 2.8), (1.15, 1.6), (1.2, 0)], 6, po, D=5, haut=galva, cle="borne")
    def fiche(T): plaque(T, 0.1, 0.1, T.w - 0.1, T.h_ - 0.1, 833); danger(T, T.w / 2, T.h_ * 0.34, 1.7)
    zf = 8.4 + 5.5 * math.cos(math.pi / N); o.plan([(6.4, 9.6, zf + 0.12), (9.6, 9.6, zf + 0.12), (9.6, 5.4, zf + 0.12), (6.4, 5.4, zf + 0.12)], fiche, D=6)
    for y in (3.4, 9.2): o.boite((6.6, y, -6.0), (9.4, y + 1.4, 3.6), galva, "gdhb", D=2.5, cle="console"); o.boite((5.0, y - 0.3, -6.4), (11.0, y + 1.7, -5.4), galva, "rgdhb", D=2.5, cle="collier")
    fil(o, [(5.6, 15.7, 8.4), (3.6, 15.4, 4.0), (4.6, 13.0, -4.0), (6.0, 9.0, -6.2)], 0.22, cable_, 3, 3); fil(o, [(10.4, 15.7, 8.4), (13.0, 14.6, 9.6), (13.8, 9.0, 10.6), (13.4, 4.6, 11.4)], 0.22, cable_, 3, 3)
    o.solide((2.6, 1.4, 3.0, 13.4, 13.0, 13.8), (5.0, 3.0, 0, 11.0, 11.0, 3.0))
